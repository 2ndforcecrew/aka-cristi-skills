"""Synthetic Codex descendant fixture for the C-02/C-03 timeout probe.

stdlib only, three platforms, no network, no reads or writes outside
the workspace. A run starts one process; it appends its own record to
the marker file, spawns the next role down the chain with the same
script, then sleeps so the timeout run can observe the whole tree
alive and afterwards verify it is gone.

Roles: ``root`` (started by the caller) -> ``child`` -> ``grandchild``.

Usage (the caller is ``tools/verify_timeout_descendants.py``)::

    python3 synthetic_descendant.py --token aka-chef-descendant-<uuid> \\
        --marker <workspace>/descendants.jsonl [--role child|grandchild]

    # Windows: py synthetic_descendant.py ...

Each process appends one JSON line to the marker file::

    {"token": ..., "role": ..., "pid": ..., "ppid": ..., "started_at": ...}

The token is ``aka-chef-descendant-<uuid>`` so all three processes
carry the same tag in their command lines and are identifiable in a
process listing. The process also prints its PID line to stdout for
the caller to report.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

NEXT_ROLE = {"root": "child", "child": "grandchild", "grandchild": None}
SLEEP_SECONDS = 600


def _write_marker(marker, token, role):
    """Append this process's record to the marker file; return the row."""
    row = {"token": token, "role": role, "pid": os.getpid(),
           "ppid": os.getppid(),
           "started_at": datetime.now(timezone.utc).isoformat()}
    with open(marker, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(row) + "\n")
        handle.flush()
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Synthetic descendant fixture: spawn one child role "
                    "down the chain, then sleep so a timeout probe can "
                    "observe and clean up the tree.")
    parser.add_argument("--token", required=True,
                        help="per-run tag, aka-chef-descendant-<uuid>")
    parser.add_argument("--marker", required=True, type=Path,
                        help="marker JSONL file inside the workspace")
    parser.add_argument("--role", choices=("root", "child", "grandchild"),
                        default="root",
                        help="this process's role in the tree")
    args = parser.parse_args(argv)

    row = _write_marker(args.marker, args.token, args.role)
    print("aka-chef-descendant %s role=%s pid=%d ppid=%d"
          % (args.token, args.role, row["pid"], row["ppid"]), flush=True)

    next_role = NEXT_ROLE[args.role]
    if next_role is not None:
        # Same script, next role down. The child inherits stdout/stderr
        # so its PID line reaches the caller; stdin is /dev/null so no
        # child ever blocks on input.
        child_cmd = [sys.executable,
                     str(Path(__file__).resolve()),
                     "--token", args.token,
                     "--marker", str(args.marker),
                     "--role", next_role]
        subprocess.Popen(child_cmd, stdin=subprocess.DEVNULL)

    # Long blocking sleep: the timeout run's fixed timeout must fire
    # while all three processes are still alive. Chunked so a spurious
    # wakeup cannot end the sleep early.
    deadline = time.monotonic() + SLEEP_SECONDS
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(10.0, remaining))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
