"""Contract tests for tools/four_role_preflight.py.

Synthetic fixtures only: a fake `codex` executable and temporary homes.
Nothing here is a live Codex invocation, and no test depends on the
real login state of this machine.
"""
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from tools.codex_subagents import install as install_role
from tools.four_role_preflight import (
    _PROBE_ENV_ALLOWLIST, _scrubbed_env, exit_code_for, main, run,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
ROLE_FILES = ("research", "coding", "qa", "automation")

# Fake Codex CLI: answers --version and login status only. It never
# starts a model call and never touches the network. The login outcome
# is baked into the script at write time.
_FAKE_CODEX_SCRIPT = """#!/usr/bin/env python3
import sys

if sys.argv[1:2] == ["--version"]:
    print("__VERSION__")
    raise SystemExit(0)
if sys.argv[1:3] == ["login", "status"]:
    raise SystemExit(__LOGIN_CODE__)
raise SystemExit(2)
"""

# Env allowlist the preflight must pass to child processes (mirrors
# tools/codex_probe_isolation.py and tests/test_four_agents.py).
_SECRET_SENTINELS = ("SECRET_TOKEN", "GH_TOKEN", "OPENAI_API_KEY")


def _write_fake_codex(bin_dir, version="codex-cli 0.0.0-test", login_code=0):
    script = (_FAKE_CODEX_SCRIPT.replace("__VERSION__", version)
              .replace("__LOGIN_CODE__", str(login_code)))
    # Use a native launcher on each platform. Windows does not execute a
    # POSIX shebang and shutil.which("codex") requires a PATHEXT suffix.
    # Pin the interpreter, so PATH need contain only the fixture directory.
    bin_dir = Path(bin_dir)
    source = bin_dir / "fake_codex.py"
    source.write_text(script, encoding="utf-8")
    if os.name == "nt":
        fake = bin_dir / "codex.cmd"
        python = sys.executable.replace("%", "%%")
        script_path = str(source).replace("%", "%%")
        launcher = (
            '@echo off\r\nsetlocal DisableDelayedExpansion\r\n'
            f'"{python}" "{script_path}" %*\r\n'
            'exit /b %errorlevel%\r\n'
        )
        fake.write_bytes(launcher.encode("utf-8"))
    else:
        fake = bin_dir / "codex"
        launcher = f'#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(source))} "$@"\n'
        fake.write_text(launcher, encoding="utf-8")
        fake.chmod(0o700)
    return fake


def _run_main(argv):
    """Run main() capturing stdout; return (exit code, parsed JSON)."""
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(argv)
    return code, json.loads(buffer.getvalue())


class FourRolePreflightTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.home = self.root / "codex-home"
        self.home.mkdir()
        self.bin_dir = self.root / "bin"
        self.bin_dir.mkdir()
        self.source = REPO_ROOT / "agents"
        # Never fall through to a real installed Codex during synthetic tests.
        self.path_env = {"PATH": str(self.bin_dir)}
        if os.name == "nt":
            self.path_env["PATHEXT"] = ".COM;.EXE;.BAT;.CMD"

    def _install_roles(self, names=ROLE_FILES):
        for name in names:
            install_role(name, home=self.home, apply=True)

    def _base_argv(self):
        return ["--codex-home", str(self.home), "--role-source", str(self.source)]

    def test_fixture_discovery_and_native_launch(self):
        fake = _write_fake_codex(self.bin_dir)
        with patch.dict("os.environ", self.path_env):
            env = _scrubbed_env(self.home, os.environ)
            resolved = shutil.which("codex", path=env["PATH"])
            self.assertIsNotNone(resolved)
            self.assertEqual(Path(resolved).resolve(), fake.resolve())
            proc = subprocess.run([resolved, "--version"], env=env,
                                  stdin=subprocess.DEVNULL, capture_output=True,
                                  timeout=10, check=False)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout.decode("utf-8").strip(), "codex-cli 0.0.0-test")

    def test_ready_all_pass(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 0)
        self.assertEqual(exit_code_for(result), 0)
        self.assertEqual(result["status"], "READY")
        self.assertEqual(result["failed_checks"], [])
        self.assertEqual(result["next_step"], {})
        self.assertTrue(all(check["status"] == "pass"
                            for check in result["checks"].values()))
        self.assertIsNone(result["checks"]["codex_binary"]["reason_code"])
        self.assertIn("codex-cli 0.0.0-test",
                      result["checks"]["codex_binary"]["detail"])
        self.assertIn("does NOT mean the four roles have been verified",
                      result["disclaimer"])

    def test_codex_binary_missing(self):
        empty_bin = self.root / "empty-bin"
        empty_bin.mkdir()
        self._install_roles()
        with patch.dict("os.environ", {"PATH": str(empty_bin)}):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["checks"]["codex_binary"]["reason_code"],
                         "CODE_BINARY_MISSING")
        self.assertIn("codex_binary", result["failed_checks"])
        self.assertIn("CODE_BINARY_MISSING", result["next_step"])

    def test_codex_version_unknown(self):
        _write_fake_codex(self.bin_dir, version="not a codex version string",
                          login_code=0)
        self._install_roles()
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 2)
        self.assertEqual(result["checks"]["codex_binary"]["reason_code"],
                         "CODE_VERSION_UNKNOWN")
        self.assertIn("CODE_VERSION_UNKNOWN", result["next_step"])

    def test_role_missing(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles(names=("research", "coding", "automation"))
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 2)
        self.assertEqual(result["checks"]["role_tomls"]["reason_code"],
                         "ROLE_MISSING")
        self.assertIn("aka_qa: ROLE_MISSING",
                      result["checks"]["role_tomls"]["detail"])
        self.assertIn("qa", result["next_step"]["ROLE_MISSING"])

    def test_role_invalid(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        (self.home / "agents" / "qa.toml").write_text(
            "this is [not valid toml", encoding="utf-8")
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 2)
        self.assertEqual(result["checks"]["role_tomls"]["reason_code"],
                         "ROLE_INVALID")
        self.assertIn("aka_qa: ROLE_INVALID",
                      result["checks"]["role_tomls"]["detail"])

    def test_role_modified(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        target = self.home / "agents" / "coding.toml"
        target.write_text(target.read_text(encoding="utf-8").replace(
            "tightly scoped", "loosely scoped"), encoding="utf-8")
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 2)
        self.assertEqual(result["checks"]["role_tomls"]["reason_code"],
                         "ROLE_MODIFIED")
        self.assertIn("aka_coding: ROLE_MODIFIED",
                      result["checks"]["role_tomls"]["detail"])
        self.assertIn("coding", result["next_step"]["ROLE_MODIFIED"])

    def test_unmanaged_identical_role_passes(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        agents = self.home / "agents"
        agents.mkdir()
        for name in ROLE_FILES:
            (agents / (name + ".toml")).write_bytes(
                (self.source / (name + ".toml")).read_bytes())
        # No state.json: the installer does not track these files, but
        # their content is byte-identical to the repo sources.
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 0)
        self.assertEqual(result["checks"]["role_tomls"]["status"], "pass")

    def test_login_missing(self):
        _write_fake_codex(self.bin_dir, login_code=1)
        self._install_roles()
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv())
        self.assertEqual(code, 2)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["checks"]["codex_login"]["reason_code"],
                         "LOGIN_MISSING")
        self.assertIn("codex_login", result["failed_checks"])
        self.assertEqual(result["next_step"]["LOGIN_MISSING"],
                         "需 owner 在本机登录 Codex 并另行授权额度。")
        self.assertEqual(result["checks"]["codex_binary"]["status"], "pass")
        self.assertEqual(result["checks"]["role_tomls"]["status"], "pass")

    def test_skill_index_missing_file(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        with patch.dict("os.environ", self.path_env):
            result = run(codex_home=self.home, role_source=self.source,
                         skill_index_path=self.root / "no-such-index.json")
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["checks"]["skill_index"]["reason_code"],
                         "SKILL_INDEX_INVALID")

    def test_skill_index_unparseable(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        broken = self.root / "broken-index.json"
        broken.write_text("{not json", encoding="utf-8")
        with patch.dict("os.environ", self.path_env):
            result = run(codex_home=self.home, role_source=self.source,
                         skill_index_path=broken)
        self.assertEqual(result["checks"]["skill_index"]["reason_code"],
                         "SKILL_INDEX_INVALID")

    def test_skill_index_missing_entries(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        partial = self.root / "partial-index.json"
        partial.write_text(json.dumps({"skills": [
            {"name": "chef-orchestrator"},
            {"name": "visual-design"},
        ]}), encoding="utf-8")
        with patch.dict("os.environ", self.path_env):
            result = run(codex_home=self.home, role_source=self.source,
                         skill_index_path=partial)
        self.assertEqual(result["checks"]["skill_index"]["reason_code"],
                         "SKILL_INDEX_INVALID")
        self.assertIn("dual-engine-routing",
                      result["checks"]["skill_index"]["detail"])

    def test_subprocess_env_is_allowlist_only(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        real_run = subprocess.run
        seen_envs = []

        def recording_run(cmd, **kwargs):
            seen_envs.append(kwargs.get("env"))
            return real_run(cmd, **kwargs)

        polluted = dict(self.path_env)
        for secret in _SECRET_SENTINELS:
            polluted[secret] = "sentinel-value"
        with patch.dict("os.environ", polluted), \
             patch("tools.four_role_preflight.subprocess.run",
                   side_effect=recording_run):
            result = run(codex_home=self.home, role_source=self.source)
        self.assertEqual(result["status"], "READY")
        self.assertTrue(seen_envs, "no subprocess was invoked")
        for env in seen_envs:
            self.assertIsNotNone(env, "child invoked without an env")
            self.assertTrue(set(env) <= _PROBE_ENV_ALLOWLIST,
                            "child env leaked non-allowlist keys: %s"
                            % sorted(set(env) - _PROBE_ENV_ALLOWLIST))
            self.assertEqual(env.get("CODEX_HOME"), str(self.home))
            for secret in _SECRET_SENTINELS:
                self.assertNotIn(secret, env)

    def test_scrubbed_env_unit(self):
        environ = {"PATH": "/usr/bin", "HOME": "/home/someone",
                   "SECRET_TOKEN": "sentinel", "GH_TOKEN": "sentinel",
                   "OPENAI_API_KEY": "sentinel", "JUNK_VAR": "junk",
                   "CODEX_HOME": "/should/be/overridden"}
        safe = _scrubbed_env(self.home, environ)
        self.assertTrue(set(safe) <= _PROBE_ENV_ALLOWLIST)
        self.assertEqual(safe["CODEX_HOME"], str(self.home))
        for secret in _SECRET_SENTINELS:
            self.assertNotIn(secret, safe)
        self.assertNotIn("JUNK_VAR", safe)

    def test_help_states_ready_disclaimer(self):
        buffer = io.StringIO()
        with redirect_stdout(buffer), self.assertRaises(SystemExit) as caught:
            main(["--help"])
        self.assertEqual(caught.exception.code, 0)
        self.assertIn("does NOT mean the four roles have been verified",
                      buffer.getvalue())

    def test_tool_error_missing_role_source(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(["--codex-home", str(self.home),
                                      "--role-source", str(self.root / "no-such-dir")])
        self.assertEqual(code, 1)
        self.assertEqual(result["status"], "ERROR")
        self.assertEqual(result["reason_code"], "TOOL_ERROR")

    def test_out_file_written(self):
        _write_fake_codex(self.bin_dir, login_code=0)
        self._install_roles()
        out_path = self.root / "out" / "verdict.json"
        with patch.dict("os.environ", self.path_env):
            code, result = _run_main(self._base_argv() + ["--out", str(out_path)])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out_path.read_text(encoding="utf-8")), result)


if __name__ == "__main__":
    unittest.main()
