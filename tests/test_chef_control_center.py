"""Tests for CHEF Control Center journal inspection and privacy boundaries."""
import importlib.util
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

EVENTS_PATH = Path(__file__).resolve().parents[1] / "skills" / "chef-control-center" / "scripts" / "events.py"
SPEC = importlib.util.spec_from_file_location("chef_control_center_events", EVENTS_PATH)
EVENTS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(EVENTS)
inspect_dual_engine = EVENTS.inspect_dual_engine


class DualEngineInspectionTests(unittest.TestCase):
    def _database(self, root):
        path = root / "dual-engine.sqlite3"
        db = sqlite3.connect(path)
        db.executescript(
            """
            CREATE TABLE tasks (task_id TEXT PRIMARY KEY, config TEXT, status TEXT);
            CREATE TABLE events (task_id TEXT, role TEXT, status TEXT, timestamp REAL, evidence TEXT);
            CREATE TABLE attempts (task_id TEXT, role TEXT, attempt INTEGER, result TEXT,
                                   PRIMARY KEY(task_id, role, attempt));
            """
        )
        config = {
            "kind": "hybrid",
            "head": "abcdef1234567890",
            "prompt": "PRIVATE PROMPT MUST NOT LEAK",
            "workspace": "/private/customer/project",
        }
        db.execute("INSERT INTO tasks VALUES (?,?,?)", ("task-001", json.dumps(config), "BLOCKED"))
        db.execute(
            "INSERT INTO events VALUES (?,?,?,?,?)",
            ("task-001", "factory", "STARTED", 100.0, '{"workspace":"/private/private-path","prompt":"PRIVATE EVENT"}'),
        )
        db.execute(
            "INSERT INTO events VALUES (?,?,?,?,?)",
            ("task-001", "factory", "FAILED", 110.0, '{"secret":"PRIVATE SECRET"}'),
        )
        db.execute(
            "INSERT INTO attempts VALUES (?,?,?,?)",
            ("task-001", "factory", 1, json.dumps({
                "status": "FAILED", "output": "PRIVATE OUTPUT",
                "workspace": "/private/attempt-path",
            })),
        )
        db.commit()
        db.close()
        return path

    def test_inspection_reports_real_state_without_private_payloads(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._database(Path(tmp))
            result = inspect_dual_engine(path)
            self.assertEqual(result["source"], "chef_dual_engine_sqlite_read_only")
            self.assertEqual(len(result["tasks"]), 1)
            task = result["tasks"][0]
            self.assertEqual(task["task_id"], "task-001")
            self.assertEqual(task["status"], "BLOCKED")
            self.assertEqual(task["engine"], "hybrid")
            self.assertEqual(task["source_commit"], "abcdef123456")
            self.assertEqual(task["created_at"], 100.0)
            self.assertEqual(task["updated_at"], 110.0)
            self.assertEqual(task["event_status_counts"], {"STARTED": 1, "FAILED": 1})
            self.assertEqual(task["roles"]["factory"], {
                "attempt_count": 1, "latest_attempt": 1, "latest_status": "FAILED",
            })
            serialized = json.dumps(result)
            for private_value in (
                "PRIVATE PROMPT", "PRIVATE EVENT", "PRIVATE SECRET",
                "PRIVATE OUTPUT", "/private/",
            ):
                self.assertNotIn(private_value, serialized)

            db = sqlite3.connect(path)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM tasks").fetchone()[0], 1)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM events").fetchone()[0], 2)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM attempts").fetchone()[0], 1)
            db.close()

    def test_inspection_can_filter_task_and_returns_empty_for_unknown_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._database(Path(tmp))
            self.assertEqual(len(inspect_dual_engine(path, task="task-001")["tasks"]), 1)
            self.assertEqual(inspect_dual_engine(path, task="missing")["tasks"], [])

    def test_inspection_rejects_standalone_or_unknown_schema(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "other.sqlite3"
            db = sqlite3.connect(path)
            db.execute("CREATE TABLE unrelated (value TEXT)")
            db.commit()
            db.close()
            with self.assertRaises(ValueError):
                inspect_dual_engine(path)

    def test_inspection_rejects_invalid_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = self._database(Path(tmp))
            with self.assertRaises(ValueError):
                inspect_dual_engine(path, limit=101)


if __name__ == "__main__":
    unittest.main()
