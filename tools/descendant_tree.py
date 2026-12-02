"""POSIX/macOS descendant enumeration and PID liveness checks.

Used by the C-02/C-03 timeout probe (``tools/verify_timeout_descendants.py``)
as the second, per-PID verification layer: after the runner kills the
process group / job, every PID recorded in the marker file is checked
individually here, so a descendant that escaped the group cannot hide.

stdlib only. No psutil: the repository has no psutil dependency, and
``/proc`` (Linux) plus ``ps`` (macOS) already cover both platforms.

Linux: ``/proc/*/stat`` supplies the ppid field; a zombie (state ``Z``)
counts as dead even though ``kill(pid, 0)`` still succeeds until it is
reaped. macOS has no ``/proc`` and no ``pgrep`` by default, so the tree
is built from ``ps -ax -o pid,ppid,command``.

``pid_alive`` is fail-closed: a process that exists but cannot be
signalled (``EPERM``) is reported alive, never dead. The tri-state
distinction lives in ``pid_status`` (``ALIVE`` / ``DEAD`` / ``UNKNOWN``);
callers that must tell "alive" apart from "unknown" use that.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

__all__ = ["enumerate_descendants", "pid_alive", "pid_status"]


def _parse_proc_stat(text):
    """Return ``(pid, ppid, state)`` from one ``/proc/<pid>/stat`` line.

    The comm field is parenthesised and may itself contain spaces or
    parentheses, so the split point is the *last* ``)``. Returns None
    when the line cannot be parsed.
    """
    rparen = text.rfind(")")
    if rparen < 0:
        return None
    try:
        pid = int(text[:rparen].split(None, 1)[0])
    except (ValueError, IndexError):
        return None
    fields = text[rparen + 2:].split()
    if len(fields) < 2:
        return None
    try:
        ppid = int(fields[1])
    except ValueError:
        return None
    return pid, ppid, fields[0]


def _read_proc_tree():
    """Children map ``{ppid: [pid, ...]}`` from ``/proc/*/stat``.

    Zombies are excluded: they are dead processes awaiting reap, not
    live descendants.
    """
    children = {}
    try:
        entries = list(Path("/proc").iterdir())
    except OSError:
        return children
    for entry in entries:
        if not entry.name.isdigit():
            continue
        try:
            text = (entry / "stat").read_text(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            continue
        parsed = _parse_proc_stat(text)
        if parsed is None:
            continue
        pid, ppid, state = parsed
        if state == "Z":
            continue
        children.setdefault(ppid, []).append(pid)
    return children


def _parse_ps_output(text):
    """Parse ``ps -ax -o pid,ppid,command`` output into ``{pid: ppid}``.

    The header line (``PID PPID COMMAND``) and any malformed line are
    skipped; only lines whose first two fields parse as integers count.
    """
    mapping = {}
    for line in text.splitlines():
        parts = line.split(None, 2)
        if len(parts) < 2:
            continue
        try:
            pid = int(parts[0])
            ppid = int(parts[1])
        except ValueError:
            continue
        mapping[pid] = ppid
    return mapping


def _read_ps_tree():
    """Children map ``{ppid: [pid, ...]}`` from ``ps`` (macOS path)."""
    try:
        proc = subprocess.run(["ps", "-ax", "-o", "pid,ppid,command"],
                              capture_output=True, timeout=10,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return {}
    if proc.returncode != 0:
        return {}
    mapping = _parse_ps_output(proc.stdout.decode("utf-8", errors="replace"))
    children = {}
    for pid, ppid in mapping.items():
        children.setdefault(ppid, []).append(pid)
    return children


def _descendants(children, root_pid):
    """Breadth-first walk of a ``{ppid: [pid, ...]}`` children map."""
    seen = []
    visited = {root_pid}
    stack = [root_pid]
    while stack:
        current = stack.pop()
        for child in children.get(current, ()):
            if child in visited:
                continue
            visited.add(child)
            seen.append(child)
            stack.append(child)
    return seen


def enumerate_descendants(root_pid):
    """All live descendant PIDs of *root_pid* (children, grandchildren, ...).

    Linux reads ``/proc``; any other POSIX platform (macOS) parses
    ``ps -ax -o pid,ppid,command``. Returns ``[]`` when the tree cannot
    be read or the root has no live descendants.
    """
    if Path("/proc").is_dir():
        children = _read_proc_tree()
    else:
        children = _read_ps_tree()
    return _descendants(children, int(root_pid))


def _kill_probe(pid):
    """One ``os.kill(pid, 0)`` probe: ``ALIVE``, ``DEAD`` or ``UNKNOWN``.

    ``ESRCH`` (``ProcessLookupError``) means dead. ``EPERM``
    (``PermissionError``) means the process exists but cannot be
    signalled: ``UNKNOWN``, never dead. Any other ``OSError`` is also
    ``UNKNOWN`` (fail closed).
    """
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return "DEAD"
    except PermissionError:
        return "UNKNOWN"
    except OSError:
        return "UNKNOWN"
    return "ALIVE"


def pid_status(pid):
    """Tri-state liveness of *pid*: ``"ALIVE"``, ``"DEAD"`` or ``"UNKNOWN"``.

    On Linux ``/proc/<pid>/stat`` is authoritative: a zombie (state
    ``Z``) is ``DEAD`` even though ``kill(pid, 0)`` still succeeds
    until it is reaped, and a missing ``/proc`` entry is ``DEAD``.
    Elsewhere the ``kill(pid, 0)`` probe decides.
    """
    pid = int(pid)
    if Path("/proc").is_dir():
        try:
            text = Path("/proc/%d/stat" % pid).read_text(
                encoding="utf-8", errors="replace")
        except FileNotFoundError:
            return "DEAD"
        except OSError:
            return _kill_probe(pid)
        parsed = _parse_proc_stat(text)
        if parsed is None:
            return _kill_probe(pid)
        return "DEAD" if parsed[2] == "Z" else "ALIVE"
    return _kill_probe(pid)


def pid_alive(pid):
    """True when *pid* is known alive; ``UNKNOWN`` counts as alive.

    Fail-closed: a live-but-unsignallable process must never be
    reported dead by this helper. Callers that need the distinction
    use :func:`pid_status`.
    """
    return pid_status(pid) in ("ALIVE", "UNKNOWN")
