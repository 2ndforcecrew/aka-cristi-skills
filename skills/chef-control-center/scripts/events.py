"""Portable CHEF event journal and read-only Dual-Engine task inspector.

Python stdlib only. This module records local journal events but does not dispatch agents.
"""
import argparse
import json
import sqlite3
import time
from pathlib import Path

STATUSES = {"PLANNED", "STARTED", "COMPLETED", "FAILED", "BLOCKED", "REVIEW_REQUIRED", "VERIFIED"}
MAX_TEXT = 128


def _safe(value):
    if not value or len(value) > MAX_TEXT or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-.: " for c in value):
        raise ValueError("invalid event metadata")
    return value


def _connect(path, create=False):
    p = Path(path).expanduser()
    if p.is_symlink() or (p.exists() and not p.is_file()):
        raise ValueError("unsafe database path")
    if not create and not p.is_file():
        raise FileNotFoundError("journal does not exist")
    if create:
        p.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(p) if create else p.resolve().as_uri() + "?mode=ro", uri=not create)
    if create:
        db.execute("CREATE TABLE IF NOT EXISTS chef_events (id INTEGER PRIMARY KEY, task_id TEXT NOT NULL, actor TEXT NOT NULL, status TEXT NOT NULL, stage TEXT NOT NULL, timestamp REAL NOT NULL, evidence_ref TEXT, note TEXT)")
        db.commit()
    else:
        db.execute("PRAGMA query_only=ON")
    return db


def record(path, task, actor, status, stage, evidence_ref=None, note=None):
    task, actor, stage = (_safe(x) for x in (task, actor, stage))
    if status not in STATUSES:
        raise ValueError("invalid status")
    if evidence_ref is not None:
        _safe(evidence_ref)
    if note is not None:
        _safe(note)
    db = _connect(path, create=True)
    try:
        db.execute("INSERT INTO chef_events(task_id,actor,status,stage,timestamp,evidence_ref,note) VALUES (?,?,?,?,?,?,?)",
                   (task, actor, status, stage, time.time(), evidence_ref, note))
        db.commit()
    finally:
        db.close()


def read(path, task=None, limit=100):
    if not 1 <= limit <= 100:
        raise ValueError("limit must be 1..100")
    db = _connect(path)
    try:
        if task:
            _safe(task)
            rows = db.execute("SELECT task_id,actor,status,stage,timestamp,evidence_ref,note FROM chef_events WHERE task_id=? ORDER BY id DESC LIMIT ?", (task, limit))
        else:
            rows = db.execute("SELECT task_id,actor,status,stage,timestamp,evidence_ref,note FROM chef_events ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(zip(("task_id", "actor", "status", "stage", "timestamp", "evidence_ref", "note"), row)) for row in rows]
    finally:
        db.close()


def inspect_dual_engine(path, task=None, limit=100):
    """Summarize the real Dual-Engine SQLite state without exposing prompts or paths."""
    if not 1 <= limit <= 100:
        raise ValueError("limit must be 1..100")
    if task:
        _safe(task)
    db = _connect(path)
    try:
        tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        required = {"tasks", "events", "attempts"}
        if not required.issubset(tables):
            raise ValueError("database is not a supported CHEF Dual-Engine journal")
        if task:
            task_rows = db.execute(
                "SELECT task_id, config, status FROM tasks WHERE task_id=? ORDER BY rowid DESC LIMIT ?",
                (task, limit),
            ).fetchall()
        else:
            task_rows = db.execute(
                "SELECT task_id, config, status FROM tasks ORDER BY rowid DESC LIMIT ?",
                (limit,),
            ).fetchall()

        summaries = []
        for task_id, raw_config, task_status in task_rows:
            try:
                config = json.loads(raw_config)
                if not isinstance(config, dict):
                    config = {}
            except (TypeError, json.JSONDecodeError):
                config = {}
            event_rows = db.execute(
                "SELECT role, status, timestamp FROM events WHERE task_id=? ORDER BY timestamp",
                (task_id,),
            ).fetchall()
            event_counts = {}
            for _, status, _ in event_rows:
                event_counts[status] = event_counts.get(status, 0) + 1

            attempt_rows = db.execute(
                "SELECT role, attempt, result FROM attempts WHERE task_id=? ORDER BY role, attempt",
                (task_id,),
            ).fetchall()
            roles = {}
            for role, attempt, raw_result in attempt_rows:
                try:
                    result = json.loads(raw_result)
                    result_status = result.get("status", "UNKNOWN") if isinstance(result, dict) else "UNKNOWN"
                except (TypeError, json.JSONDecodeError):
                    result_status = "INVALID_RESULT"
                item = roles.setdefault(role, {"attempt_count": 0, "latest_attempt": 0, "latest_status": "NOT_RUN"})
                item["attempt_count"] += 1
                if attempt >= item["latest_attempt"]:
                    item["latest_attempt"] = attempt
                    item["latest_status"] = result_status

            timestamps = [row[2] for row in event_rows]
            summaries.append({
                "task_id": task_id,
                "status": task_status,
                "engine": config.get("kind", "UNKNOWN"),
                "source_commit": (config.get("head", "")[:12] or None),
                "created_at": min(timestamps) if timestamps else None,
                "updated_at": max(timestamps) if timestamps else None,
                "event_count": len(event_rows),
                "event_status_counts": event_counts,
                "roles": roles,
            })
        return {"source": "chef_dual_engine_sqlite_read_only", "tasks": summaries}
    except sqlite3.OperationalError as exc:
        raise ValueError("unsupported CHEF Dual-Engine database schema") from exc
    finally:
        db.close()


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--db", required=True)
    sub = p.add_subparsers(dest="action", required=True)
    r = sub.add_parser("record")
    for name in ("task", "actor", "status", "stage"):
        r.add_argument("--" + name, required=True)
    r.add_argument("--evidence-ref")
    r.add_argument("--note")
    l = sub.add_parser("list", help="read events from the standalone CHEF event journal")
    l.add_argument("--limit", type=int, default=100)
    t = sub.add_parser("timeline", help="read one task from the standalone CHEF event journal")
    t.add_argument("--task", required=True)
    t.add_argument("--limit", type=int, default=100)
    i = sub.add_parser("inspect", help="read-only summary of a CHEF Dual-Engine database")
    i.add_argument("--task")
    i.add_argument("--limit", type=int, default=100)
    args = p.parse_args(argv)
    if args.action == "record":
        record(args.db, args.task, args.actor, args.status, args.stage, args.evidence_ref, args.note)
        result = {"status": "RECORDED", "agent_execution": "NOT_RUN"}
    elif args.action == "inspect":
        result = inspect_dual_engine(args.db, args.task, args.limit)
    else:
        result = {"events": read(args.db, args.task if args.action == "timeline" else None, args.limit)}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
