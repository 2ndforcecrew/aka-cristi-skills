import tempfile
import unittest
from pathlib import Path

from tools.verify_codex_global_rules import EXPECTED, assess, parse_events, run


class GlobalAutoloadProbeTests(unittest.TestCase):
    def test_pass_requires_completed_turn_and_all_exact_global_rules(self):
        events = [
            {"type": "turn.completed"},
            {"type": "item.completed", "item": {
                "type": "agent_message", "text": "\n".join(EXPECTED)
            }},
        ]
        result = assess(events, 0)
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(all(result["checks"].values()))

    def test_no_turn_completion_is_not_pass(self):
        events = [{"type": "item.completed", "item": {
            "type": "agent_message", "text": "\n".join(EXPECTED)
        }}]
        self.assertEqual(assess(events, 0)["status"], "FAIL")

    def test_any_file_or_tool_read_invalidates_autoload_proof(self):
        events = [
            {"type": "turn.completed"},
            {"type": "item.completed", "item": {
                "type": "agent_message", "text": "\n".join(EXPECTED)
            }},
            {"type": "item.completed", "item": {
                "type": "command_execution", "command": "Get-Content AGENTS.md"
            }},
        ]
        result = assess(events, 0)
        self.assertEqual(result["status"], "FAIL")
        self.assertFalse(result["checks"]["no_tool_or_file_read_used"])

    def test_nonzero_exit_invalidates_proof(self):
        events = [
            {"type": "turn.completed"},
            {"type": "item.completed", "item": {
                "type": "agent_message", "text": "\n".join(EXPECTED)
            }},
        ]
        self.assertEqual(assess(events, 1)["status"], "FAIL")

    def test_jsonl_parser_ignores_non_json_lines(self):
        events = parse_events('{"type":"turn.completed"}\nnot-json\n')
        self.assertEqual(events, [{"type": "turn.completed"}])

    def test_missing_agents_file_is_fail_not_not_run(self):
        # 安装没写好全局规则是 FAIL（文件缺失），不是 NOT_RUN（环境问题）：
        # 缺文件时 run() 在碰 CLI 之前就返回，不调模型、不依赖登录。
        with tempfile.TemporaryDirectory() as d:
            result = run(home=Path(d) / "empty-home")
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("missing", result["reason"].lower())


if __name__ == "__main__":
    unittest.main()
