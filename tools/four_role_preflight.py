"""Offline readiness preflight for the four native Codex roles.

Runs in seconds, reads only, and never starts a model call. It checks
that the Codex CLI exists and reports a parseable version, that the four
role TOMLs are installed and byte-identical to the repo sources, that the
CLI reports a login, and that docs/skill-index.json parses and lists the
orchestration skills.

READY means only that this machine has the prerequisites to *attempt* a
real four-role probe. It does NOT mean the four roles have been verified;
live acceptance still requires tools/verify_four_agents.py with a
logged-in Codex CLI. See docs/four-role-e2e/preflight.md.

Only ever runs `codex --version` and `codex login status` as
subprocesses, both with a scrubbed environment (allowlist mirroring
tools/codex_probe_isolation.py). Output is a single JSON document and
never contains environment values, credentials, or session contents.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

try:
    from tools.codex_subagents import AgentInstallError, digest, verify as verify_role
    from tools.verify_four_agents import ROLES, ROLE_FILES, decode_output, find_role_tomls
except ModuleNotFoundError:  # Direct script execution outside the package.
    from codex_subagents import AgentInstallError, digest, verify as verify_role
    from verify_four_agents import ROLES, ROLE_FILES, decode_output, find_role_tomls

REPO_ROOT = Path(__file__).resolve().parents[1]
VERSION_RE = re.compile(r"codex-cli [0-9A-Za-z.+_-]+")
REQUIRED_SKILLS = ("chef-orchestrator", "dual-engine-routing")

# Env allowlist for subprocesses; mirrors tools/codex_probe_isolation.py
# (and tests/test_four_agents.py::_ALLOWED_PROBE_ENV_KEYS). Only these
# keys are ever passed to a child process.
_PROBE_ENV_ALLOWLIST = frozenset({
    "CODEX_HOME", "PATH", "Path", "SystemRoot", "SYSTEMROOT", "WINDIR",
    "TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE", "APPDATA",
    "LOCALAPPDATA", "COMSPEC", "PATHEXT",
})

DISCLAIMER = (
    "READY means this machine has the prerequisites to attempt a real "
    "four-role probe. It does NOT mean the four roles have been verified; "
    "live acceptance still requires tools/verify_four_agents.py with a "
    "logged-in Codex CLI."
)

_NEXT_STEPS = {
    "CODE_BINARY_MISSING": (
        "Install the Codex CLI and make sure `codex` is on PATH, "
        "then re-run this preflight."
    ),
    "CODE_VERSION_UNKNOWN": (
        "Run `codex --version` and confirm it prints `codex-cli <version>`; "
        "reinstall or repair the Codex CLI if it does not."
    ),
    "ROLE_MISSING": (
        "Install the missing role(s) ({roles}) with "
        "`python3 -m tools.codex_subagents install --role all --apply`, "
        "then re-run this preflight."
    ),
    "ROLE_INVALID": (
        "Remove the damaged installed file(s) ({roles}) and reinstall with "
        "`python3 -m tools.codex_subagents install --role all --apply`, "
        "then re-run this preflight."
    ),
    "ROLE_MODIFIED": (
        "Reinstall the modified role(s) ({roles}) with "
        "`python3 -m tools.codex_subagents install --role all --apply` "
        "(remove the edited file first if the installer refuses), "
        "then re-run this preflight."
    ),
    "LOGIN_MISSING": "需 owner 在本机登录 Codex 并另行授权额度。",
    "SKILL_INDEX_INVALID": (
        "Regenerate docs/skill-index.json with "
        "`python3 tools/generate_skill_index.py` and confirm it parses, "
        "then re-run this preflight."
    ),
}

# Role failure severity: missing is most fundamental, then invalid, then modified.
_ROLE_SEVERITY = {"ROLE_MISSING": 0, "ROLE_INVALID": 1, "ROLE_MODIFIED": 2}


class ToolError(RuntimeError):
    """The preflight itself cannot run (bad paths, unwritable output)."""


def _scrubbed_env(codex_home, environ):
    """Minimal subprocess environment: allowlist keys only, plus CODEX_HOME."""
    safe = {"CODEX_HOME": str(Path(codex_home).expanduser().resolve())}
    for name in _PROBE_ENV_ALLOWLIST:
        if name == "CODEX_HOME":
            continue
        if environ.get(name):
            safe[name] = environ[name]
    return safe


def _resolve_codex_home(codex_home, environ):
    if codex_home is not None:
        home = Path(codex_home).expanduser().resolve()
    else:
        raw = environ.get("CODEX_HOME") or str(Path.home() / ".codex")
        home = Path(raw).expanduser().resolve()
    if home.exists() and not home.is_dir():
        raise ToolError("CODEX_HOME is not a directory: %s" % home)
    return home


def _resolve_role_source(role_source):
    source = (Path(role_source).expanduser().resolve() if role_source is not None
              else REPO_ROOT / "agents")
    if not source.is_dir():
        raise ToolError("role source directory not found: %s" % source)
    for filename in ROLE_FILES:
        if not (source / (filename + ".toml")).is_file():
            raise ToolError("role source missing: %s" % (source / (filename + ".toml")))
    return source


def _check_binary(exe, env):
    if exe is None:
        return {"status": "fail", "reason_code": "CODE_BINARY_MISSING",
                "detail": "codex binary not found on PATH"}, [("CODE_BINARY_MISSING", "")]
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True,
                              timeout=10, check=False, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return {"status": "fail", "reason_code": "CODE_VERSION_UNKNOWN",
                "detail": "codex --version could not be run"}, [("CODE_VERSION_UNKNOWN", "")]
    match = VERSION_RE.fullmatch(decode_output(proc.stdout).strip())
    if proc.returncode == 0 and match:
        return {"status": "pass", "reason_code": None,
                "detail": "codex %s at %s" % (match.group(0), exe)}, []
    return {"status": "fail", "reason_code": "CODE_VERSION_UNKNOWN",
            "detail": "codex --version output did not match 'codex-cli <version>'"}, [("CODE_VERSION_UNKNOWN", "")]


def _check_role_tomls(codex_home, role_source):
    problems = {}  # role -> reason code, in ROLES order
    # NOTE: find_role_tomls checks the *source* dir when role_source is
    # given, so it must be called without it here: the preflight validates
    # the files actually installed in codex_home/agents. The repo source
    # is only the comparison reference, passed to verify() below.
    found = find_role_tomls(codex_home)
    for role in ROLES:
        if found[role] == "NOT_INSTALLED":
            problems[role] = "ROLE_MISSING"
        elif found[role] == "FAIL":
            problems[role] = "ROLE_INVALID"
    for filename, role in zip(ROLE_FILES, ROLES):
        if role in problems:
            continue
        try:
            result = verify_role(filename, home=codex_home, root=role_source)
        except AgentInstallError:
            # Installer refused verification (damaged state or source);
            # fail closed: the role is not demonstrably valid.
            problems[role] = "ROLE_INVALID"
            continue
        if result.get("integrity") == "PASS":
            continue
        if result.get("integrity") == "NOT_INSTALLED":
            problems[role] = "ROLE_MISSING"
            continue
        if result.get("action") == "CONFLICT_UNMANAGED":
            # Installed but untracked: decide on content, not bookkeeping.
            # Byte-identical to the repo source counts as ready.
            try:
                installed = Path(result["target"]).read_text(encoding="utf-8")
                if digest(installed) == result.get("expected_sha256"):
                    continue
            except (OSError, UnicodeError):
                pass
        problems[role] = "ROLE_MODIFIED"
    if not problems:
        return {"status": "pass", "reason_code": None,
                "detail": "4/4 roles installed, valid, and matching repo sources"}, []
    primary = min(problems.values(), key=lambda code: _ROLE_SEVERITY[code])
    detail = "; ".join("%s: %s" % (role, code) for role, code in problems.items())
    steps = []
    for code in sorted(set(problems.values()), key=lambda c: _ROLE_SEVERITY[c]):
        names = ", ".join(name for name, role in zip(ROLE_FILES, ROLES)
                          if problems.get(role) == code)
        steps.append((code, names))
    return {"status": "fail", "reason_code": primary, "detail": detail}, steps


def _check_login(exe, env):
    if exe is None:
        return {"status": "fail", "reason_code": "LOGIN_MISSING",
                "detail": "codex binary unavailable; login status cannot be checked"}, [("LOGIN_MISSING", "")]
    try:
        proc = subprocess.run([exe, "login", "status"], capture_output=True,
                              timeout=20, check=False, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return {"status": "fail", "reason_code": "LOGIN_MISSING",
                "detail": "codex login status could not be inspected"}, [("LOGIN_MISSING", "")]
    if proc.returncode == 0:
        return {"status": "pass", "reason_code": None,
                "detail": "codex login status exited 0"}, []
    return {"status": "fail", "reason_code": "LOGIN_MISSING",
            "detail": "codex login status exited %d" % proc.returncode}, [("LOGIN_MISSING", "")]


def _check_skill_index(index_path):
    if not index_path.is_file():
        return {"status": "fail", "reason_code": "SKILL_INDEX_INVALID",
                "detail": "skill-index.json not found: %s" % index_path}, [("SKILL_INDEX_INVALID", "")]
    try:
        data = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        return {"status": "fail", "reason_code": "SKILL_INDEX_INVALID",
                "detail": "skill-index.json is not valid JSON"}, [("SKILL_INDEX_INVALID", "")]
    if not isinstance(data, dict) or not isinstance(data.get("skills"), list):
        return {"status": "fail", "reason_code": "SKILL_INDEX_INVALID",
                "detail": "skill-index.json has an unexpected structure"}, [("SKILL_INDEX_INVALID", "")]
    names = {entry.get("name") for entry in data["skills"]
             if isinstance(entry, dict)}
    missing = [skill for skill in REQUIRED_SKILLS if skill not in names]
    if missing:
        return {"status": "fail", "reason_code": "SKILL_INDEX_INVALID",
                "detail": "skill-index.json missing entries: %s" % ", ".join(missing)}, [("SKILL_INDEX_INVALID", "")]
    return {"status": "pass", "reason_code": None,
            "detail": "skill-index.json parsed; chef-orchestrator and "
                      "dual-engine-routing present"}, []


def run(codex_home=None, role_source=None, skill_index_path=None,
        codex_bin="codex", environ=None):
    """Run all preflight checks; return the verdict dict (no I/O)."""
    effective = os.environ if environ is None else environ
    home = _resolve_codex_home(codex_home, effective)
    source = _resolve_role_source(role_source)
    index_path = (Path(skill_index_path).expanduser().resolve()
                  if skill_index_path is not None
                  else REPO_ROOT / "docs" / "skill-index.json")
    env = _scrubbed_env(home, effective)
    exe = shutil.which(codex_bin, path=env.get("PATH", ""))
    checks = {}
    all_steps = []
    checks["codex_binary"], steps = _check_binary(exe, env)
    all_steps.extend(steps)
    checks["role_tomls"], steps = _check_role_tomls(home, source)
    all_steps.extend(steps)
    checks["codex_login"], steps = _check_login(exe, env)
    all_steps.extend(steps)
    checks["skill_index"], steps = _check_skill_index(index_path)
    all_steps.extend(steps)
    failed = [name for name, check in checks.items() if check["status"] != "pass"]
    next_step = {}
    for code, roles in all_steps:
        template = _NEXT_STEPS[code]
        next_step[code] = template.format(roles=roles) if "{roles}" in template else template
    return {
        "tool": "four_role_preflight",
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "codex_home": str(home),
        "role_source": str(source),
        "status": "READY" if not failed else "BLOCKED",
        "checks": checks,
        "failed_checks": failed,
        "next_step": next_step,
        "disclaimer": DISCLAIMER,
    }


def exit_code_for(result):
    if result["status"] == "READY":
        return 0
    if result["status"] == "BLOCKED":
        return 2
    return 1


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Offline readiness preflight for the four native Codex roles.",
        epilog="READY means this machine has the prerequisites to attempt a "
               "real four-role probe. It does NOT mean the four roles have "
               "been verified; live acceptance still requires "
               "tools/verify_four_agents.py with a logged-in Codex CLI.")
    parser.add_argument("--codex-home", type=Path,
                        help="CODEX_HOME to check (default: $CODEX_HOME or ~/.codex)")
    parser.add_argument("--role-source", type=Path,
                        help="directory holding the repo agents/*.toml sources "
                             "(default: <repo>/agents)")
    parser.add_argument("--out", type=Path,
                        help="also write the JSON verdict to this file")
    args = parser.parse_args(argv)
    try:
        result = run(codex_home=args.codex_home, role_source=args.role_source)
    except ToolError as exc:
        result = {"tool": "four_role_preflight",
                  "checked_at": datetime.now(timezone.utc).isoformat(),
                  "status": "ERROR", "reason_code": "TOOL_ERROR",
                  "detail": str(exc), "disclaimer": DISCLAIMER}
        rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        print(rendered, end="")
        return 1
    except Exception as exc:  # Fail closed; never leak internals.
        result = {"tool": "four_role_preflight",
                  "checked_at": datetime.now(timezone.utc).isoformat(),
                  "status": "ERROR", "reason_code": "TOOL_ERROR",
                  "detail": "preflight failed unexpectedly: %s" % type(exc).__name__,
                  "disclaimer": DISCLAIMER}
        rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
        print(rendered, end="")
        return 1
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            error = {"tool": "four_role_preflight",
                     "checked_at": datetime.now(timezone.utc).isoformat(),
                     "status": "ERROR", "reason_code": "TOOL_ERROR",
                     "detail": "cannot write --out file: %s" % args.out,
                     "disclaimer": DISCLAIMER}
            print(json.dumps(error, indent=2, ensure_ascii=False) + "\n", end="")
            return 1
    print(rendered, end="")
    return exit_code_for(result)


if __name__ == "__main__":
    raise SystemExit(main())
