"""tools/prereq_check.py 的单元测试：不联网、不读凭证；除一个真实 codex
binary 测试外均 mock subprocess，不调真实 Codex。"""
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tools.prereq_check import (  # noqa: E402
    check_all,
    check_codex,
    check_codex_login,
    check_git,
    check_python,
    format_guidance,
    platform_guidance,
    resolve_codex_bin,
)


class CheckPythonTests(unittest.TestCase):
    def test_python_below_311_is_fail(self):
        result = check_python(version=(3, 10, 0))
        self.assertEqual(result.status, "FAIL")
        self.assertFalse(result.ok)
        self.assertIn("3.10", result.detail)

    def test_python_311_ok(self):
        result = check_python(version=(3, 11, 0))
        self.assertEqual(result.status, "OK")
        self.assertTrue(result.ok)

    def test_python_current_is_ok(self):
        # 本机 Python >= 3.11（CI 环境亦然）；不注入 version 走 sys.version_info。
        result = check_python()
        self.assertEqual(result.status, "OK")
        self.assertTrue(result.ok)


class CheckGitTests(unittest.TestCase):
    def test_git_missing_is_warn_only(self):
        with patch("tools.prereq_check.shutil.which", return_value=None):
            result = check_git()
        self.assertEqual(result.status, "WARN")
        self.assertTrue(result.ok)  # 警告不是失败：安装本身不需要 Git

    def test_git_present_ok(self):
        proc = MagicMock()
        proc.stdout = "git version 2.40.0\n"
        with patch("tools.prereq_check.shutil.which", return_value="/usr/bin/git"), \
             patch("tools.prereq_check.subprocess.run", return_value=proc):
            result = check_git()
        self.assertEqual(result.status, "OK")
        self.assertEqual(result.version, "git version 2.40.0")


class ResolveCodexBinTests(unittest.TestCase):
    def test_explicit_path_returned_as_is(self):
        self.assertEqual(resolve_codex_bin("/opt/codex/bin/codex"),
                         "/opt/codex/bin/codex")

    def test_missing_returns_none(self):
        with patch.dict("os.environ", {"PATH": "/nonexistent-dir"}):
            self.assertIsNone(resolve_codex_bin("codex"))

    def test_resolve_prefers_packaged_host(self):
        """与 verify_runtime_install 同规则：同目录含 codex-code-mode-host
        的候选优先于更早的裸拷贝。"""
        import os
        import tempfile

        with tempfile.TemporaryDirectory() as d:
            bare_dir = Path(d) / "bare"
            pkg_dir = Path(d) / "pkg"
            bare_dir.mkdir()
            pkg_dir.mkdir()
            bare = bare_dir / "codex"
            pkg = pkg_dir / "codex"
            bare.write_text("#!/bin/sh\n")
            pkg.write_text("#!/bin/sh\n")
            os.chmod(bare, 0o755)
            os.chmod(pkg, 0o755)
            (pkg_dir / "codex-code-mode-host").write_text("")
            path = os.pathsep.join([str(bare_dir), str(pkg_dir)])
            with patch.dict("os.environ", {"PATH": path}):
                self.assertEqual(resolve_codex_bin("codex"), str(pkg))


class CheckCodexTests(unittest.TestCase):
    def test_codex_missing(self):
        with patch("tools.prereq_check.resolve_codex_bin", return_value=None):
            result = check_codex()
        self.assertEqual(result.status, "MISSING")
        self.assertFalse(result.ok)
        self.assertTrue(result.guidance)  # 缺失要给安装指引

    def test_codex_present_ok(self):
        proc = MagicMock()
        proc.stdout = "codex-cli 0.164.0\n"
        with patch("tools.prereq_check.resolve_codex_bin",
                   return_value="/usr/bin/codex"), \
             patch("tools.prereq_check.subprocess.run", return_value=proc) as run:
            result = check_codex()
        run.assert_called_once()
        self.assertEqual(result.status, "OK")
        self.assertEqual(result.path, "/usr/bin/codex")
        self.assertEqual(result.version, "codex-cli 0.164.0")


class CheckCodexLoginTests(unittest.TestCase):
    def test_codex_not_logged_in(self):
        proc = MagicMock()
        proc.returncode = 1
        with patch("tools.prereq_check.subprocess.run", return_value=proc) as run:
            result = check_codex_login("/usr/bin/codex")
        run.assert_called_once()
        args = run.call_args.args[0]
        self.assertEqual(args, ["/usr/bin/codex", "login", "status"])
        self.assertEqual(run.call_args.kwargs["timeout"], 15)
        self.assertEqual(result.status, "NOT_LOGGED_IN")
        self.assertFalse(result.ok)

    def test_codex_logged_in(self):
        proc = MagicMock()
        proc.returncode = 0
        with patch("tools.prereq_check.subprocess.run", return_value=proc):
            result = check_codex_login("/usr/bin/codex")
        self.assertEqual(result.status, "OK")
        self.assertTrue(result.ok)

    def test_login_timeout_is_unknown(self):
        with patch("tools.prereq_check.subprocess.run",
                   side_effect=subprocess.TimeoutExpired(cmd="codex", timeout=15)):
            result = check_codex_login("/usr/bin/codex")
        self.assertEqual(result.status, "UNKNOWN")
        self.assertFalse(result.ok)

    def test_isolated_codex_home_without_auth_is_not_logged_in(self):
        """非 mock 真实测试（repair 第 1 轮补缺口）：CODEX_HOME 指向空
        临时目录时返回 NOT_LOGGED_IN，不 mock subprocess.run，用真实
        codex binary。本机无 codex 时跳过。本机默认环境已登录（codex
        login status 退出码 0），所以该结果只可能来自隔离 home 的环境
        传入正确——旧实现（不看 codex_home）会在此误报 OK。"""
        import os
        import tempfile

        codex_bin = resolve_codex_bin("codex")
        if codex_bin is None:
            self.skipTest("本机无 codex binary")
        # 先查默认环境登录状态：该测试的判别力依赖“默认环境已登录”，
        # 否则隔离 home 的 NOT_LOGGED_IN 无法证明 codex_home 接线正确，
        # 测试会空洞通过。在未登录的 runner 上明确 skip 而非虚假 pass。
        default_login = check_codex_login(codex_bin)
        if default_login.status != "OK":
            self.skipTest("默认环境未登录，无法证明 codex_home 接线")
        before = os.environ.get("CODEX_HOME")
        with tempfile.TemporaryDirectory() as d:
            result = check_codex_login(codex_bin, codex_home=d)
            self.assertEqual(result.status, "NOT_LOGGED_IN")
            self.assertFalse(result.ok)
            # 只改子进程环境，不改本进程环境变量。
            self.assertEqual(os.environ.get("CODEX_HOME"), before)
            # check_all 透传 codex_home：同样 NOT_LOGGED_IN，不可运行。
            report = check_all(codex_home=d)
            self.assertEqual(report.login.status, "NOT_LOGGED_IN")
            self.assertFalse(report.can_run_runtime)


class CheckAllTests(unittest.TestCase):
    def _all_ok(self, mock_run):
        """codex --version 与 login status 均返回 0 的 subprocess 桩。"""
        def fake_run(args, **kwargs):
            proc = MagicMock()
            proc.returncode = 0
            proc.stdout = "ok\n"
            return proc
        mock_run.side_effect = fake_run

    def test_all_present_can_run_runtime(self):
        # resolve_codex_bin 直接扫 PATH（不用 shutil.which），必须 mock 它
        # 这一层；shutil.which 的 mock 只覆盖 check_git。
        with patch("tools.prereq_check.shutil.which",
                   side_effect=lambda name: f"/usr/bin/{name}"), \
             patch("tools.prereq_check.resolve_codex_bin",
                   return_value="/usr/bin/codex"), \
             patch("tools.prereq_check.subprocess.run") as run:
            self._all_ok(run)
            report = check_all()
        self.assertTrue(report.can_run_runtime)
        self.assertFalse(report.hard_fail)
        self.assertEqual(report.codex.status, "OK")
        self.assertEqual(report.login.status, "OK")
        self.assertEqual(report.warnings, [])

    def test_login_timeout_is_unknown_and_can_run(self):
        """登录状态 UNKNOWN（超时）时 can_run_runtime=True，让探针自己判定。"""
        def fake_run(args, **kwargs):
            if args[1:] == ["login", "status"]:
                raise subprocess.TimeoutExpired(cmd=args, timeout=15)
            proc = MagicMock()
            proc.returncode = 0
            proc.stdout = "codex-cli 0.164.0\n"
            return proc
        with patch("tools.prereq_check.shutil.which",
                   side_effect=lambda name: f"/usr/bin/{name}"), \
             patch("tools.prereq_check.resolve_codex_bin",
                   return_value="/usr/bin/codex"), \
             patch("tools.prereq_check.subprocess.run", side_effect=fake_run):
            report = check_all()
        self.assertEqual(report.login.status, "UNKNOWN")
        self.assertTrue(report.can_run_runtime)
        self.assertIn(report.login.detail, report.warnings)

    def test_codex_missing_cannot_run_runtime(self):
        with patch("tools.prereq_check.resolve_codex_bin", return_value=None):
            report = check_all()
        self.assertEqual(report.codex.status, "MISSING")
        self.assertEqual(report.login.status, "MISSING")
        self.assertFalse(report.can_run_runtime)

    def test_to_dict_round_trip(self):
        with patch("tools.prereq_check.resolve_codex_bin", return_value=None):
            report = check_all()
        data = report.to_dict()
        self.assertEqual(data["codex"]["status"], "MISSING")
        self.assertFalse(data["can_run_runtime"])
        self.assertFalse(data["hard_fail"])
        self.assertIn("warnings", data)


class GuidanceTests(unittest.TestCase):
    def test_format_guidance_covers_missing_codex(self):
        with patch("tools.prereq_check.resolve_codex_bin", return_value=None):
            report = check_all()
        text = format_guidance(report)
        self.assertIn("未找到 Codex CLI", text)
        # win32 指引只有 install.ps1，没有 install.sh；按实际指引断言。
        if sys.platform == "win32":
            self.assertIn("install.ps1", text)
        else:
            self.assertIn("https://chatgpt.com/codex/install.sh", text)

    def test_platform_guidance_branches(self):
        darwin = platform_guidance("darwin", "codex")
        self.assertIn("brew install --cask codex", darwin)
        win = platform_guidance("win32", "codex")
        self.assertIn("install.ps1", win)
        self.assertNotIn("OpenAI.Codex", win)  # winget 说法冲突，不作主推
        linux = platform_guidance("linux", "python")
        self.assertIn("按发行版调整", linux)
        login = platform_guidance("linux", "login")
        self.assertIn("codex login --device-auth", login)
        self.assertIn("codex login status", login)

    def test_all_platforms_mention_login_self_check(self):
        for platform in ("darwin", "win32", "linux"):
            self.assertIn("codex login status",
                          platform_guidance(platform, "login"))


if __name__ == "__main__":
    unittest.main()
