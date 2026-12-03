import unittest

from tools.verify_codex_global_rules import EXPECTED, assess, parse_events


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


if __name__ == "__main__":
    unittest.main()
