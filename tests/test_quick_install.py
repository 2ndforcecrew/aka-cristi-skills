"""统一安装器的真实临时文件系统测试，不运行 Codex 或模型。"""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.quick_install import (
    NATIVE_SKILLS,
    SKILLS,
    VENDOR_SKILLS,
    execute,
    main,
    skill_source,
)

REPO_ROOT = Path(__file__).resolve().parents[1]

# Mock 点：tools.quick_install.check_all（前置检测）。只在 main() 层 mock，
# 绝不 mock execute() 的文件校验；所有安装断言都走真实临时目录。
PREREQ_PATCH = "tools.quick_install.check_all"


def _fake_prereq(*, codex="OK", login="OK", git="OK", python="OK"):
    """构造一份 PrereqReport 桩：默认全部通过；按需改某一项。"""
    from tools.prereq_check import CheckResult, PrereqReport, platform_guidance
    python_r = CheckResult(name="python", status=python, ok=python == "OK",
                           detail=f"Python {python}", version="3.12.0")
    git_r = CheckResult(name="git", status=git, ok=True,
                        detail="git 可用" if git == "OK" else "未在 PATH 找到 git",
                        path="/usr/bin/git" if git == "OK" else None,
                        guidance="" if git == "OK" else platform_guidance("linux", "git"))
    codex_r = CheckResult(name="codex", status=codex,
                          ok=codex == "OK",
                          detail="codex 可用" if codex == "OK" else "未在 PATH 找到 codex",
                          path="/usr/bin/codex" if codex == "OK" else None,
                          guidance="" if codex == "OK" else platform_guidance("linux", "codex"))
    login_r = CheckResult(name="codex_login", status=login,
                          ok=login == "OK",
                          detail="Codex 已登录" if login == "OK" else "Codex 未登录",
                          path="/usr/bin/codex" if codex == "OK" else None,
                          guidance="" if login == "OK" else platform_guidance("linux", "login"))
    warnings = []
    if git == "WARN":
        warnings.append(git_r.detail)
    if login == "UNKNOWN":
        warnings.append(login_r.detail)
    return PrereqReport(
        python=python_r, git=git_r, codex=codex_r, login=login_r,
        can_run_runtime=codex == "OK" and login in ("OK", "UNKNOWN"),
        hard_fail=python != "OK",
        warnings=warnings)

# Mock 点：tools.quick_install.run_runtime_verification（B 的包装层，内部再调
# implementer A 的 tools.verify_runtime_install.run）。按计划 §7.1，mock 只在
# main() 层，绝不 mock 掉 execute() 的文件校验；所有安装断言都走真实临时目录。
VERIFY_PATCH = "tools.quick_install.run_runtime_verification"


def _parse_json_objects(text):
    """从 main() 的 stdout 里逐个抠出 JSON 对象（跳过交互确认等纯文本行）。"""
    decoder = json.JSONDecoder()
    objs, idx = [], 0
    while idx < len(text):
        while idx < len(text) and text[idx].isspace():
            idx += 1
        if idx >= len(text):
            break
        try:
            obj, end = decoder.raw_decode(text, idx)
        except json.JSONDecodeError:
            nl = text.find("\n", idx)
            idx = len(text) if nl == -1 else nl + 1
            continue
        objs.append(obj)
        idx = end
    return objs


def _run_main(argv):
    """跑 main()，返回 (退出码, stdout 里所有 JSON 对象按打印顺序)。"""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = main(argv)
    return code, _parse_json_objects(buf.getvalue())


class QuickInstallTests(unittest.TestCase):
    def test_preview_has_no_writes(self):
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            result = execute(codex_home=home, skills_root=skills)
            self.assertEqual(result["status"], "PREVIEW")
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())

    def test_install_verify_reinstall_preserves_existing_rules(self):
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            home.mkdir()
            original = "# 私有规则，禁止覆盖\r\n\r\n"
            (home / "AGENTS.md").write_bytes(original.encode("utf-8"))
            result = execute(apply=True, codex_home=home, skills_root=skills)
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(len(result["roles"]), 4)
            self.assertEqual(len(result["skills"]), len(SKILLS))
            self.assertEqual(result["agent_activation"], "NOT_RUN")
            self.assertTrue((home / "AGENTS.md").read_bytes().startswith(original.encode("utf-8")))
            self.assertEqual(execute(apply=True, codex_home=home,
                                     skills_root=skills)["status"], "FILES_VERIFIED")

    def test_interactive_cancel_never_writes(self):
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch("builtins.input", return_value="no"):
                code = main(["--interactive", "--codex-home", str(home),
                             "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())

    def test_interactive_cancel_prints_chinese_on_non_utf8_stdout(self):
        """回归：Windows 控制台默认非 UTF-8（如 cp1252）时，交互中文提示
        不能抛 UnicodeEncodeError（PR #114 曾因此红 Windows CI）。
        用 cp1252 的 TextIOWrapper 模拟该控制台：取消仍返回 0、不写文件，
        且输出为合法 UTF-8 中文（提示完整保留，不是 ? 或转义）。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            raw = io.BytesIO()
            non_utf8 = io.TextIOWrapper(raw, encoding="cp1252", errors="strict")
            with contextlib.redirect_stdout(non_utf8), \
                 patch("builtins.input", return_value="no"):
                code = main(["--interactive", "--codex-home", str(home),
                             "--skills-root", str(skills)])
            non_utf8.flush()
            self.assertEqual(code, 0)
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())
            text = raw.getvalue().decode("utf-8")
            self.assertIn("安装完成后将自动运行运行时验证", text)
            self.assertIn("输入 INSTALL 表示同意安装并验证", text)

    def test_conflict_rejects_all_writes(self):
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            role_folder = home / "agents"
            role_folder.mkdir(parents=True)
            untouched = role_folder / "research.toml"
            untouched.write_text("private content", encoding="utf-8")
            with self.assertRaises(ValueError):
                execute(apply=True, codex_home=home, skills_root=skills)
            self.assertEqual(untouched.read_text(encoding="utf-8"), "private content")
            self.assertFalse((home / "AGENTS.md").exists())
            self.assertFalse(skills.exists())

    def test_skills_match_skill_index(self):
        # The generated index (tools/generate_skill_index.py) is the source
        # of truth for the installable set; the installer literals must
        # match it exactly, or the two drift apart silently.
        index = json.loads((REPO_ROOT / "docs" / "skill-index.json").read_text(encoding="utf-8"))
        installable = {s["name"] for s in index["skills"] if s["installable"]}
        self.assertEqual(set(SKILLS), installable)
        self.assertEqual(len(NATIVE_SKILLS), 9)
        self.assertEqual(len(VENDOR_SKILLS), 25)
        self.assertEqual(len(SKILLS), 34)
        for skill in SKILLS:
            source = skill_source(skill)
            self.assertTrue((source / "SKILL.md").is_file(), skill)
        # Vendored interview-me is reference-only: the name resolves to
        # the NATIVE skill, and the vendor tuple never contains it.
        self.assertNotIn("interview-me", VENDOR_SKILLS)
        self.assertEqual(
            skill_source("interview-me"),
            REPO_ROOT / "skills" / "interview-me")
        with self.assertRaises(ValueError):
            skill_source("no-such-skill")

    def test_install_writes_no_symlinks(self):
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            result = execute(apply=True, codex_home=home, skills_root=skills)
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(len(result["skills"]), 34)
            links = [p for p in skills.rglob("*") if p.is_symlink()]
            self.assertEqual(links, [])

    def test_apply_runs_runtime_verification_by_default(self):
        """默认 --apply 就调验证（新语义，替代旧 opt-in 测试）。
        以下 6 个探针接线测试把 check_all mock 为全过：它们测的是探针
        调用、退出码与人文案，不是前置检测；真实前置检测在隔离
        --codex-home 下会报 NOT_LOGGED_IN 并跳过探针（见新增的隔离
        home 测试 test_isolated_codex_home_without_auth_skips_verification）。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH,
                       return_value={"status": "PASS", "invoked": True}) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq()):
                code, objs = _run_main(["--apply", "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_called_once_with(codex_home=home, skills_root=skills,
                                          timeout=900)
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "PASS")
            self.assertEqual(result["runtime_verification"]["status"], "PASS")
            self.assertTrue((home / "AGENTS.md").is_file())

    def test_execute_does_not_run_runtime_verification(self):
        """execute() 本身是纯文件安装 + 文件校验，绝不调验证（不花额度）。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH) as probe:
                result = execute(apply=True, codex_home=home, skills_root=skills)
            self.assertEqual(result["status"], "FILES_VERIFIED")
            probe.assert_not_called()

    def test_interactive_install_runs_runtime_probe_by_default(self):
        """交互确认后同样默认调验证（一次确认覆盖安装 + 验证）。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH,
                       return_value={"status": "PASS", "invoked": True}) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq()), \
                 patch("builtins.input", return_value="INSTALL"):
                code, objs = _run_main(["--interactive", "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_called_once_with(codex_home=home, skills_root=skills,
                                          timeout=900)
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "PASS")
            self.assertTrue((home / "AGENTS.md").is_file())
            installed = {p.name for p in skills.iterdir() if p.is_dir()}
            self.assertEqual(installed & set(SKILLS), set(SKILLS))

    def test_verify_fail_keeps_files_verified_status_but_exits_1(self):
        """验证 FAIL：status 仍为 FILES_VERIFIED（文件已装好），退出码 1。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH, return_value={
                    "status": "FAIL", "invoked": True,
                    "reason": "探针 A：全局规则复述缺一句"}) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq()):
                code, objs = _run_main(["--apply", "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 1)
            probe.assert_called_once()
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "FAIL")
            self.assertEqual(result["runtime_verification"]["status"], "FAIL")
            self.assertTrue((home / "AGENTS.md").is_file())

    def test_verify_fail_prints_human_retry_command(self):
        """验证 FAIL：stdout 人类文案置顶，给单独重跑验证的命令，写明不要重装。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH, return_value={
                    "status": "FAIL", "invoked": True,
                    "probe_statuses": {"global_rules": "PASS", "skills": "PASS",
                                       "agents": "FAIL"},
                    "probes": {"agents": {"status": "FAIL",
                                          "reason": "子 thread 证据不完整"}},
                    "reason": "Runtime verification failed"}), \
                 patch(PREREQ_PATCH, return_value=_fake_prereq()):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = main(["--apply", "--codex-home", str(home),
                                 "--skills-root", str(skills)])
            self.assertEqual(code, 1)
            text = buf.getvalue()
            self.assertIn("不要重装", text)
            self.assertIn("python3 -m tools.verify_runtime_install", text)
            self.assertIn(str(home), text)
            self.assertIn(str(skills), text)
            self.assertIn("agents", text)
            # JSON 结果仍在 stdout 里，可解析。
            self.assertEqual(_parse_json_objects(text)[-1]["runtime_status"], "FAIL")

    def test_verify_not_run_prints_human_retry_command(self):
        """验证 NOT_RUN：同样给人类文案 + 重跑命令，不提示重装。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH, return_value={
                    "status": "NOT_RUN", "invoked": False,
                    "reason": "Codex CLI 未登录"}), \
                 patch(PREREQ_PATCH, return_value=_fake_prereq()):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = main(["--apply", "--codex-home", str(home),
                                 "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            text = buf.getvalue()
            self.assertIn("不要重装", text)
            self.assertIn("python3 -m tools.verify_runtime_install", text)
            self.assertIn("Codex CLI 未登录", text)
            self.assertEqual(_parse_json_objects(text)[-1]["runtime_status"], "NOT_RUN")

    def test_verify_not_run_exits_2(self):
        """验证 NOT_RUN（CLI 未装 / 未登录 / 超时无法判定）：退出码 2。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH, return_value={
                    "status": "NOT_RUN", "invoked": False,
                    "reason": "Codex CLI 未登录"}) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq()):
                code, objs = _run_main(["--apply", "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            probe.assert_called_once()
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")

    def test_no_verify_runtime_exits_0_and_marks_not_run(self):
        """显式 --no-verify-runtime：不调验证，退出码 0，标记 NOT_RUN。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH) as probe:
                code, objs = _run_main(["--apply", "--no-verify-runtime",
                                        "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_not_called()
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")
            self.assertEqual(result["runtime_verification"]["status"], "NOT_RUN")

    def test_preview_never_runs_runtime_probe(self):
        """预览模式（无 --apply/--interactive）：不调验证，也不写文件。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH) as probe:
                code, objs = _run_main(["--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_not_called()
            result = objs[-1]
            self.assertEqual(result["status"], "PREVIEW")
            self.assertEqual(result["runtime_status"], "NOT_RUN")
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())

    # ---- 前置条件检测（feat/quick-install-prereq-check）----

    def test_prereq_python_below_311_exits_2_before_install(self):
        """Python < 3.11：硬失败 exit 2，安装前就停，不写任何文件。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch("tools.quick_install.check_python",
                       return_value=_fake_prereq(python="FAIL").python):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = main(["--apply", "--codex-home", str(home),
                                 "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            self.assertFalse(home.exists())
            self.assertFalse(skills.exists())
            result = _parse_json_objects(buf.getvalue())[-1]
            self.assertEqual(result["status"], "PREREQ_FAILED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")
            self.assertEqual(result["runtime_verification"]["status"], "NOT_RUN")

    def test_prereq_python_below_311_exits_2_in_preview(self):
        """预览模式同样硬失败：安装器本身需要 Python >= 3.11。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch("tools.quick_install.check_python",
                       return_value=_fake_prereq(python="FAIL").python):
                code, objs = _run_main(["--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            self.assertEqual(objs[-1]["status"], "PREREQ_FAILED")
            self.assertFalse(home.exists())

    def test_codex_missing_skips_verification(self):
        """Codex 找不到：仍装到 FILES_VERIFIED，不调探针，exit 2。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq(codex="MISSING")):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = main(["--apply", "--codex-home", str(home),
                                 "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            probe.assert_not_called()
            text = buf.getvalue()
            self.assertIn("已跳过运行时验证", text)
            self.assertIn("python3 -m tools.verify_runtime_install", text)
            result = _parse_json_objects(text)[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")
            self.assertTrue(result["runtime_verification"]["prereq_skipped"])
            self.assertEqual(result["prereq"]["codex"]["status"], "MISSING")
            self.assertTrue((home / "AGENTS.md").is_file())

    def test_codex_not_logged_in_skips_verification(self):
        """Codex 未登录：同上，不调探针，给登录指引 + 重跑命令。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH) as probe, \
                 patch(PREREQ_PATCH,
                       return_value=_fake_prereq(login="NOT_LOGGED_IN")):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = main(["--apply", "--codex-home", str(home),
                                 "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            probe.assert_not_called()
            text = buf.getvalue()
            self.assertIn("已跳过运行时验证", text)
            self.assertIn("codex login", text)
            self.assertIn("python3 -m tools.verify_runtime_install", text)
            result = _parse_json_objects(text)[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")
            self.assertEqual(result["prereq"]["login"]["status"], "NOT_LOGGED_IN")

    def test_isolated_codex_home_without_auth_skips_verification(self):
        """非 mock 前置检测（repair 第 1 轮补缺口）：--codex-home 指向
        空目录时，登录检测看的是该隔离 home（无 auth），不是默认环境
        （本机默认环境已登录）。不 mock check_all，只 mock
        run_runtime_verification；探针必须不被调用，exit 2。无 codex
        的环境（CI）下跳过，不是失败。"""
        from tools.prereq_check import resolve_codex_bin
        if resolve_codex_bin("codex") is None:
            self.skipTest("本机无 codex binary")
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH) as probe:
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    code = main(["--apply", "--codex-home", str(home),
                                 "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            probe.assert_not_called()
            text = buf.getvalue()
            self.assertIn("已跳过运行时验证", text)
            self.assertIn("codex login", text)
            self.assertIn("python3 -m tools.verify_runtime_install", text)
            result = _parse_json_objects(text)[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")
            self.assertTrue(result["runtime_verification"]["prereq_skipped"])
            self.assertEqual(result["prereq"]["login"]["status"], "NOT_LOGGED_IN")
            self.assertFalse(result["prereq"]["can_run_runtime"])
            self.assertTrue((home / "AGENTS.md").is_file())

    def test_all_prereq_ok_runs_verification(self):
        """前置全过：按现有逻辑调验证。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH,
                       return_value={"status": "PASS", "invoked": True}) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq()):
                code, objs = _run_main(["--apply", "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_called_once_with(codex_home=home, skills_root=skills,
                                          timeout=900)
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "PASS")
            self.assertTrue(result["prereq"]["can_run_runtime"])

    def test_skip_prereq_check_runs_verification_despite_missing_codex(self):
        """--skip-prereq-check：即使 Codex 缺失仍调探针（探针自行判 NOT_RUN）。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH, return_value={
                    "status": "NOT_RUN", "invoked": False,
                    "reason": "Codex CLI 未登录"}) as probe, \
                 patch(PREREQ_PATCH) as prereq_mock:
                code, objs = _run_main(["--apply", "--skip-prereq-check",
                                        "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            probe.assert_called_once()
            prereq_mock.assert_not_called()
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")

    def test_skip_prereq_check_does_not_bypass_python_hard_fail(self):
        """--skip-prereq-check 不能绕过 Python < 3.11 硬失败。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch("tools.quick_install.check_python",
                       return_value=_fake_prereq(python="FAIL").python):
                code, objs = _run_main(["--apply", "--skip-prereq-check",
                                        "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 2)
            self.assertEqual(objs[-1]["status"], "PREREQ_FAILED")
            self.assertFalse(home.exists())

    def test_git_missing_only_warns_and_still_verifies(self):
        """Git 缺失仅警告：照常安装并调验证，退出码不变。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH,
                       return_value={"status": "PASS", "invoked": True}) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq(git="WARN")):
                code, objs = _run_main(["--apply", "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_called_once()
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "PASS")
            self.assertEqual(result["prereq"]["git"]["status"], "WARN")
            self.assertTrue(result["prereq"]["warnings"])

    def test_login_unknown_still_runs_verification(self):
        """登录状态 UNKNOWN：警告后仍尝试验证，探针自行判定。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH,
                       return_value={"status": "PASS", "invoked": True}) as probe, \
                 patch(PREREQ_PATCH,
                       return_value=_fake_prereq(login="UNKNOWN")):
                code, objs = _run_main(["--apply", "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_called_once()
            self.assertEqual(objs[-1]["runtime_status"], "PASS")

    def test_no_verify_runtime_ignores_missing_codex(self):
        """--no-verify-runtime：保持现有语义，Codex 缺失也不影响退出码 0。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills = Path(d).resolve() / "codex", Path(d).resolve() / "skills"
            with patch(VERIFY_PATCH) as probe, \
                 patch(PREREQ_PATCH, return_value=_fake_prereq(codex="MISSING")):
                code, objs = _run_main(["--apply", "--no-verify-runtime",
                                        "--codex-home", str(home),
                                        "--skills-root", str(skills)])
            self.assertEqual(code, 0)
            probe.assert_not_called()
            result = objs[-1]
            self.assertEqual(result["status"], "FILES_VERIFIED")
            self.assertEqual(result["runtime_status"], "NOT_RUN")


if __name__ == "__main__":
    unittest.main()
