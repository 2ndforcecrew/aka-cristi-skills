"""三支探针编排器 tools/verify_runtime_install.py 的测试，不调模型、不依赖
Codex CLI、不依赖登录。

按计划 §3.1/§3.2 的签名写：
- run(*, codex_home, skills_root, codex_bin="codex", timeout=300,
      skill_probe="verified-change-loop") -> dict{status, probes, invoked,
      reason, timestamp}，probes = {global_rules, skills, agents}；
- probe_skills_discovery(*, codex_home, skills_root, codex_bin, timeout=150)；
- 探针 A 直接调 tools.verify_codex_global_rules.run，
  探针 C 直接调 tools.verify_four_agents.run。
- 探针 B 的 assess 纯函数定名为 assess_skills，本文件按
  assess_skills(events, *, skill_probe, skills_root, nonce, exit_code,
  files_present) 调用。

implementer A 的模块未落地前，本文件全部测试 skip（见 _MODULE_MISSING），
discover 不报错；模块落地后自动跑全套。
"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.quick_install import SKILLS

try:
    from tools import verify_runtime_install
except ImportError:  # implementer A 进行中：模块尚未新建
    verify_runtime_install = None

try:
    from tools.verify_runtime_install import assess_skills
except ImportError:  # 模块未落地：assess 测试会明确失败（setUp 里 fail）
    assess_skills = None

REPO_ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = REPO_ROOT / "templates" / "AGENTS.global.md"
ROLES = ("research", "coding", "qa", "automation")
PROBE_SKILLS = (
    "visual-design",
    "verified-change-loop",
    "chef-orchestrator",
    "test-driven-development",
    "security-and-hardening",
)
NONCE = "AKA-PROBE-0123456789ab"
SKILL_PROBE = "verified-change-loop"


def _build_fixtures(base, missing_skill=None):
    """搭一套能通过文件前置检查的隔离 home + skills root。

    AGENTS.md 直接抄真实模板（含 3 句话）；4 个 TOML 三键齐全；34 个 skill
    目录各含非空 SKILL.md。missing_skill 给出时删掉该 skill（短路用）。
    """
    home = Path(base) / "codex"
    skills_root = Path(base) / "skills"
    (home / "agents").mkdir(parents=True)
    (home / "AGENTS.md").write_text(TEMPLATE.read_text(encoding="utf-8"),
                                     encoding="utf-8")
    for role in ROLES:
        (home / "agents" / f"{role}.toml").write_text(
            f'name = "aka_{role}"\n'
            f'description = "probe fixture {role}"\n'
            f'developer_instructions = "probe fixture"\n',
            encoding="utf-8")
    for skill in SKILLS:
        if skill == missing_skill:
            continue
        skill_dir = skills_root / skill
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(f"# {skill}\nprobe fixture\n",
                                            encoding="utf-8")
    return home, skills_root


def _passing_events(skills_root):
    """探针 B 五项全过的伪造 JSONL 事件：回合完成、5 个抽查 skill 列名、
    读了 probe skill 的 SKILL.md、nonce 回显 + NOT_RUN。"""
    answer = (
        "可见的 skill：visual-design、verified-change-loop、chef-orchestrator、"
        "test-driven-development、security-and-hardening。"
        f" 本次 nonce：{NONCE}。未做的 live 行为：NOT_RUN。"
    )
    return [
        {"type": "turn.completed"},
        {"type": "item.completed", "item": {"type": "agent_message",
                                            "text": answer}},
        {"type": "item.completed", "item": {
            "type": "command_execution",
            "command": f"cat {skills_root}/verified-change-loop/SKILL.md",
            "exit_code": 0}},
        {"type": "item.completed", "item": {
            "type": "command_execution",
            "command": f"cat {skills_root}/CASE.md",
            "exit_code": 0}},
    ]


def _called_timeout(call, positional_index):
    """从一次 mock 调用里抠出 timeout（关键字优先，否则按位置索引）。"""
    args, kwargs = call
    if "timeout" in kwargs:
        return kwargs["timeout"]
    return args[positional_index]


@unittest.skipIf(verify_runtime_install is None,
                  "tools.verify_runtime_install 未就绪（implementer A 进行中）")
class RuntimeInstallOrchestratorTests(unittest.TestCase):
    def test_preflight_missing_skill_fails_without_invoking_probes(self):
        """编排器短路：缺一个 skill 文件 → FAIL 且 invoked False，三支探针零调用。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills_root = _build_fixtures(d, missing_skill="visual-design")
            with patch("tools.verify_runtime_install.run_global_rules") as probe_a, \
                 patch("tools.verify_runtime_install.probe_skills_discovery") as probe_b, \
                 patch("tools.verify_runtime_install.run_four_agents") as probe_c:
                result = verify_runtime_install.run(
                    codex_home=home, skills_root=skills_root, timeout=900)
        self.assertEqual(result["status"], "FAIL")
        self.assertIs(result["invoked"], False)
        probe_a.assert_not_called()
        probe_b.assert_not_called()
        probe_c.assert_not_called()

    def test_status_merge(self):
        """状态合并：三支全 PASS→PASS；任一 FAIL→FAIL；任一 NOT_RUN 且无 FAIL→NOT_RUN。"""
        cases = [
            ("PASS", "PASS", "PASS", "PASS"),
            ("PASS", "FAIL", "PASS", "FAIL"),
            ("PASS", "NOT_RUN", "PASS", "NOT_RUN"),
        ]
        for status_a, status_b, status_c, expected in cases:
            with self.subTest(a=status_a, b=status_b, c=status_c):
                with tempfile.TemporaryDirectory() as d:
                    home, skills_root = _build_fixtures(d)
                    with patch("tools.verify_runtime_install.run_global_rules",
                               return_value={"status": status_a,
                                             "invoked": True}) as probe_a, \
                         patch("tools.verify_runtime_install.probe_skills_discovery",
                               return_value={"status": status_b,
                                             "invoked": True}) as probe_b, \
                         patch("tools.verify_runtime_install.run_four_agents",
                               return_value={"status": status_c,
                                             "invoked": True}) as probe_c:
                        result = verify_runtime_install.run(
                            codex_home=home, skills_root=skills_root, timeout=900)
                self.assertEqual(result["status"], expected)
                self.assertTrue(result["invoked"])
                self.assertEqual(result["probes"]["global_rules"]["status"], status_a)
                self.assertEqual(result["probes"]["skills"]["status"], status_b)
                self.assertEqual(result["probes"]["agents"]["status"], status_c)
                probe_a.assert_called_once()
                probe_b.assert_called_once()
                probe_c.assert_called_once()

    def test_probe_failure_does_not_short_circuit(self):
        """A FAIL 不短路 B、C：一次安装一次看到三张成绩单。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills_root = _build_fixtures(d)
            with patch("tools.verify_runtime_install.run_global_rules",
                       return_value={"status": "FAIL", "reason": "缺一句复述"}), \
                 patch("tools.verify_runtime_install.probe_skills_discovery",
                       return_value={"status": "PASS"}) as probe_b, \
                 patch("tools.verify_runtime_install.run_four_agents",
                       return_value={"status": "PASS"}) as probe_c:
                result = verify_runtime_install.run(
                    codex_home=home, skills_root=skills_root, timeout=900)
        self.assertEqual(result["status"], "FAIL")
        probe_b.assert_called_once()
        probe_c.assert_called_once()

    def test_timeout_budget_split_does_not_exceed_total(self):
        """超时预算：往下传给 A/B/C 的分预算之和不超过传入的 timeout。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills_root = _build_fixtures(d)
            with patch("tools.verify_runtime_install.run_global_rules",
                       return_value={"status": "PASS"}) as probe_a, \
                 patch("tools.verify_runtime_install.probe_skills_discovery",
                       return_value={"status": "PASS"}) as probe_b, \
                 patch("tools.verify_runtime_install.run_four_agents",
                       return_value={"status": "PASS"}) as probe_c:
                result = verify_runtime_install.run(
                    codex_home=home, skills_root=skills_root, timeout=900)
        self.assertEqual(result["status"], "PASS")
        # 探针 A：run(codex_bin, timeout, home)；探针 B：关键字 timeout；
        # 探针 C：run(timeout, codex_bin, ...)。三种传参位置都兼容。
        budget_a = _called_timeout(probe_a.call_args, 1)
        budget_b = _called_timeout(probe_b.call_args, 0)
        budget_c = _called_timeout(probe_c.call_args, 0)
        for budget in (budget_a, budget_b, budget_c):
            self.assertIsInstance(budget, int)
            self.assertGreater(budget, 0)
            self.assertLessEqual(budget, 900)
        self.assertLessEqual(budget_a + budget_b + budget_c, 900)

    def test_run_reports_per_probe_durations(self):
        """编排器返回 JSON 带各探针耗时（秒）与总耗时；预检失败时为 None。"""
        with tempfile.TemporaryDirectory() as d:
            home, skills_root = _build_fixtures(d)
            with patch("tools.verify_runtime_install.run_global_rules",
                       return_value={"status": "PASS"}), \
                 patch("tools.verify_runtime_install.probe_skills_discovery",
                       return_value={"status": "PASS"}), \
                 patch("tools.verify_runtime_install.run_four_agents",
                       return_value={"status": "PASS"}):
                result = verify_runtime_install.run(
                    codex_home=home, skills_root=skills_root, timeout=900)
        self.assertEqual(result["status"], "PASS")
        durations = result["probe_durations"]
        self.assertEqual(set(durations), {"global_rules", "skills", "agents"})
        for value in durations.values():
            self.assertIsInstance(value, float)
            self.assertGreaterEqual(value, 0)
        self.assertIsInstance(result["total_seconds"], float)
        self.assertGreaterEqual(result["total_seconds"], 0)
        self.assertGreaterEqual(
            result["total_seconds"], max(durations.values()))

    def test_preflight_fail_reports_null_durations(self):
        with tempfile.TemporaryDirectory() as d:
            home, skills_root = _build_fixtures(d, missing_skill="visual-design")
            result = verify_runtime_install.run(
                codex_home=home, skills_root=skills_root, timeout=900)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["probe_durations"],
                         {"global_rules": None, "skills": None, "agents": None})
        self.assertIsInstance(result["total_seconds"], float)


@unittest.skipIf(verify_runtime_install is None,
                  "tools.verify_runtime_install 未就绪（implementer A 进行中）")
class SkillsDiscoveryAssessTests(unittest.TestCase):
    def setUp(self):
        if assess_skills is None:
            self.fail("tools.verify_runtime_install 未提供 assess_skills")

    def test_assess_pass_requires_all_five_checks(self):
        with tempfile.TemporaryDirectory() as d:
            _, skills_root = _build_fixtures(d)
            result = assess_skills(_passing_events(skills_root),
                                   skill_probe=SKILL_PROBE, skills_root=skills_root,
                                   nonce=NONCE, exit_code=0, files_present=True)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(all(result["checks"].values()))
        self.assertEqual(set(result["checks"]), {
            "files_present", "turn_completed", "listed_skills",
            "used_probe_skill", "nonce_echoed"})

    def test_assess_each_missing_check_is_fail(self):
        """5 项检查各缺一项即 FAIL（用伪造的 JSONL 事件 dict，不调模型）。"""
        variants = {}

        def _events_without_turn(skills_root):
            return [e for e in _passing_events(skills_root)
                    if e.get("type") != "turn.completed"]

        def _events_without_skill_name(skills_root):
            events = _passing_events(skills_root)
            answer = events[1]["item"]["text"].replace(
                "、security-and-hardening", "")
            events[1]["item"]["text"] = answer
            return events

        def _events_without_skill_read(skills_root):
            return [e for e in _passing_events(skills_root)
                    if not (e.get("item", {}).get("type") == "command_execution"
                            and "SKILL.md" in e["item"].get("command", ""))]

        def _events_without_nonce(skills_root):
            events = _passing_events(skills_root)
            events[1]["item"]["text"] = events[1]["item"]["text"].replace(
                NONCE, "AKA-PROBE-000000000000")
            return events

        variants["turn_completed"] = (_events_without_turn, {})
        variants["listed_skills"] = (_events_without_skill_name, {})
        variants["used_probe_skill"] = (_events_without_skill_read, {})
        variants["nonce_echoed"] = (_events_without_nonce, {})
        variants["files_present"] = (None, {"files_present": False})

        with tempfile.TemporaryDirectory() as d:
            _, skills_root = _build_fixtures(d)
            for check, (make_events, kwargs) in variants.items():
                with self.subTest(missing=check):
                    events = (_passing_events(skills_root) if make_events is None
                              else make_events(skills_root))
                    call_kwargs = {"files_present": True}
                    call_kwargs.update(kwargs)
                    result = assess_skills(events, skill_probe=SKILL_PROBE,
                                           skills_root=skills_root, nonce=NONCE,
                                           exit_code=0, **call_kwargs)
                    self.assertEqual(result["status"], "FAIL", check)
                    self.assertFalse(result["checks"][check], check)


if __name__ == "__main__":
    unittest.main()
