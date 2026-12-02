"""CHEF V0.3 dual-engine runtime: real subprocess adapters, not simulated agents."""
import argparse
import hashlib
import json
import os
import shutil
import signal
import sqlite3
import stat
import subprocess
import sys
import threading
import time
import uuid
from pathlib import Path

from tools import host_runtime
from tools import offline_guard

# Forced offline isolation (item 1, 2026-12-01 incident): under a
# unittest process, spawning the real Codex CLI raises instead of
# running live and consuming quota. No-op outside unittest.
offline_guard.install()

ROLES = {"factory": "Implement and test the requested change.", "studio": "Review user journey, visual quality and product intent.", "qa": "Independently audit the actual outputs and report concrete evidence."}


def _normalize_crlf(data):
    """CRLF -> LF for a runner's public stream: Windows children emit
    CRLF, but the returned stdout/stderr and the events stream are
    LF-terminated on every platform. Only \r\n pairs are touched; a
    lone \r (e.g. progress output) stays."""
    return data.replace(b"\r\n", b"\n")

def route(kind):
    if kind not in ("factory", "studio", "hybrid"):
        raise ValueError("unknown task kind")
    return ["factory", "studio"] if kind == "hybrid" else [kind]

def private_log_file(path):
    """Create new logs privately; reject unsafe existing files without chmod."""
    path = Path(path)
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or (os.name == "posix" and info.st_mode & 0o077):
            raise ValueError("log must be a private regular file")
    else:
        os.close(fd)


def init_db(path):
    private_log_file(path)
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS events (task_id TEXT, role TEXT, status TEXT, timestamp REAL, evidence TEXT)")
    db.commit()
    return db

def record(db, task_id, role, status, evidence=""):
    db.execute("INSERT INTO events VALUES (?,?,?,?,?)", (task_id, role, status, time.time(), evidence))
    db.commit()

def codex_available():
    return shutil.which("codex") is not None

class ProcessGroupTimeout(subprocess.TimeoutExpired):
    """TimeoutExpired carrying POSIX descendant verification (WP-C).

    ``descendants_verified_terminated`` is True only when the whole
    process group was observed empty after SIGKILL (two consecutive
    empty polls, mirroring WP-B's wait_for_job_empty on Windows);
    ``alive_pids`` lists PIDs still observed at the end of the
    verification window (best effort: the direct child pid when it is
    still alive -- individual grandchild PIDs are not enumerated
    without psutil).
    """

    def __init__(self, cmd, timeout, *, descendants_verified_terminated=False, alive_pids=(), partial_stdout=b"", partial_stderr=b""):
        super().__init__(cmd, timeout)
        self.descendants_verified_terminated = bool(descendants_verified_terminated)
        self.alive_pids = list(alive_pids)
        # Issue #97: bytes captured before a timeout kill, so the event
        # stream survives the kill instead of being discarded with it.
        self.partial_stdout = bytes(partial_stdout or b"")
        self.partial_stderr = bytes(partial_stderr or b"")

def _process_group_empty(pgid):
    """True when no live process remains in *pgid*.

    On Linux /proc is consulted so a zombie awaiting reaping does not
    count as alive; elsewhere killpg(pgid, 0) is the check (ESRCH
    means the group is gone).
    """
    procfs = Path("/proc")
    if procfs.is_dir():
        try:
            entries = list(procfs.iterdir())
        except OSError:
            return False
        for entry in entries:
            if not entry.name.isdigit():
                continue
            try:
                text = (entry / "stat").read_text(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                continue
            rparen = text.rfind(")")
            fields = text[rparen + 2:].split()
            if len(fields) < 3:
                continue
            try:
                pgrp = int(fields[2])
            except ValueError:
                continue
            if pgrp == pgid and fields[0] != "Z":
                return False
        return True
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return True
    except PermissionError:
        return False
    return False

def _alive_pids(proc):
    try:
        return [] if proc.poll() is not None else [proc.pid]
    except OSError:
        return [proc.pid]

def _kill_and_verify_process_group(proc, *, verify_timeout=5.0, poll_interval=0.05):
    """SIGKILL *proc*'s process group and verify it emptied.

    Returns (verified, alive_pids). verified is True only after two
    consecutive empty polls (mirroring WP-B wait_for_job_empty); a
    failed poll counts as not-verified, never as empty. Never raises.
    """
    pgid = proc.pid  # start_new_session=True makes pgid == child pid
    try:
        os.killpg(pgid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    except PermissionError:
        pass  # Group exists but is not ours; polls below report alive.
    deadline = time.monotonic() + verify_timeout
    empty_streak = 0
    while True:
        try:
            reaped = proc.poll() is not None
            empty = _process_group_empty(pgid)
        except OSError:
            return False, _alive_pids(proc)
        if reaped and empty:
            empty_streak += 1
            if empty_streak >= 2:
                return True, []
        else:
            empty_streak = 0
        if time.monotonic() >= deadline:
            return False, _alive_pids(proc)
        time.sleep(poll_interval)

def _start_pipe_readers(proc, line_sink=None):
    """Drain proc.stdout/stderr on daemon reader threads (POSIX mirror
    of aka_windows_job_runner._start_pipe_readers).

    Returns (out_buf, err_buf, out_lines, err_lines, lock, threads).
    The reader catches OSError/ValueError itself: after a process-group
    kill the pipes close while a reader may be mid-read, and the
    exception must end the thread quietly. CPython's communicate()
    reader threads do NOT catch it — that is where the "ValueError:
    read of closed file" noise in CI logs came from (Issue #100).
    No communicate() call in this module may race with a kill; all
    draining goes through these threads.
    """
    out_buf = bytearray()
    err_buf = bytearray()
    out_lines = []
    err_lines = []
    lock = threading.Lock()

    def _reader(stream, buf, lines, name):
        try:
            for raw in iter(stream.readline, b""):
                with lock:
                    buf.extend(raw)
                    lines.append(raw)
                if line_sink is not None:
                    try:
                        # Normalize CRLF to LF at the sink: on Windows
                        # the child emits \r\n, but the events stream
                        # is \n-terminated on every platform. Raw bytes
                        # in buf/lines stay verbatim for partial
                        # stdout/stderr.
                        text = raw.decode("utf-8", errors="replace")
                        if text.endswith("\r\n"):
                            text = text[:-2] + "\n"
                        line_sink(text, name)
                    except Exception:
                        pass
        except (OSError, ValueError):
            pass
        finally:
            try:
                stream.close()
            except Exception:
                pass

    threads = [
        threading.Thread(target=_reader,
                         args=(proc.stdout, out_buf, out_lines, "stdout"),
                         daemon=True),
        threading.Thread(target=_reader,
                         args=(proc.stderr, err_buf, err_lines, "stderr"),
                         daemon=True),
    ]
    for t in threads:
        t.start()
    return out_buf, err_buf, out_lines, err_lines, lock, threads


def _join_readers(threads, timeout):
    for t in threads:
        t.join(timeout=timeout)


def run_in_process_group(command, cwd, timeout, env=None, *, text=False,
                         encoding=None, errors=None, verify_timeout=5.0,
                         poll_interval=0.05, line_sink=None,
                         heartbeat_interval=60.0, on_heartbeat=None):
    """Run *command* in its own POSIX process group; return CompletedProcess.

    POSIX counterpart of WP-B's run_in_job: the child gets a fresh
    session (start_new_session=True), so its process-group id equals
    its pid. On timeout the whole group is SIGKILLed and polled until
    empty, then a ProcessGroupTimeout is raised carrying
    descendants_verified_terminated (True only when the group was
    observed empty) and alive_pids. Raises OSError if the child
    cannot start. POSIX only; Windows callers must use run_in_job.

    Issue #97 (optional streaming): when ``line_sink`` or
    ``on_heartbeat`` is given, stdout/stderr are drained incrementally
    by reader threads: every line is decoded (UTF-8, replace) and
    passed to ``line_sink(line, stream)`` as it arrives, and
    ``on_heartbeat(elapsed_s, out_lines, err_lines)`` fires every
    ``heartbeat_interval`` seconds, so a timeout kill never loses the
    event stream. The raised ProcessGroupTimeout carries
    ``partial_stdout`` / ``partial_stderr`` (bytes captured so far).
    Streaming mode always returns bytes. With no streaming requested
    the same reader threads drain the pipes and the result is returned
    the same way (bytes).

    Issue #100: no path uses communicate() any more. communicate()
    leaves CPython reader threads blocked on the pipes, and a
    process-group kill closes them mid-read, printing "ValueError:
    read of closed file" to stderr. All draining goes through
    _start_pipe_readers, whose threads catch OSError/ValueError
    themselves.
    """
    if os.name != "posix":
        raise ValueError("run_in_process_group is POSIX-only")
    proc = subprocess.Popen(command, cwd=cwd, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=text, encoding=encoding,
                            errors=errors, env=env, start_new_session=True,
                            # Never inherit stdin: `codex exec` reads stdin
                            # for additional input, so an inherited open
                            # pipe stalls the session before any event
                            # (attempt 1/2/L4 all stalled this way; the
                            # identical prompt with stdin=/dev/null
                            # completed in 53 s, see layer-L4-stdin).
                            stdin=subprocess.DEVNULL)
    # Both paths drain through _start_pipe_readers, never through
    # communicate(): communicate() leaves CPython reader threads
    # blocked on the pipes, and a process-group kill closes them
    # mid-read, printing "ValueError: read of closed file" (Issue
    # #100).
    out_buf, err_buf, out_lines, err_lines, lock, readers = (
        _start_pipe_readers(proc, line_sink))
    if line_sink is None and on_heartbeat is None:
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            verified, alive = _kill_and_verify_process_group(
                proc, verify_timeout=verify_timeout, poll_interval=poll_interval)
            _join_readers(readers, 2.0)
            raise ProcessGroupTimeout(
                command, timeout,
                descendants_verified_terminated=verified,
                alive_pids=alive,
                partial_stdout=_normalize_crlf(bytes(out_buf)),
                partial_stderr=_normalize_crlf(bytes(err_buf))) from None
        _join_readers(readers, 5.0)
        return subprocess.CompletedProcess(command, proc.returncode,
                                           _normalize_crlf(bytes(out_buf)),
                                           _normalize_crlf(bytes(err_buf)))
    started = time.monotonic()
    next_beat = started + heartbeat_interval
    timed_out = False
    while True:
        remaining = timeout - (time.monotonic() - started)
        if remaining <= 0:
            timed_out = True
            break
        try:
            proc.wait(timeout=min(1.0, remaining,
                                  max(0.05, next_beat - time.monotonic())))
        except subprocess.TimeoutExpired:
            pass
        else:
            break
        now = time.monotonic()
        if on_heartbeat is not None and now >= next_beat:
            with lock:
                n_out, n_err = len(out_lines), len(err_lines)
            try:
                on_heartbeat(now - started, n_out, n_err)
            except Exception:
                pass
            next_beat = now + heartbeat_interval
    if timed_out:
        verified, alive = _kill_and_verify_process_group(
            proc, verify_timeout=verify_timeout, poll_interval=poll_interval)
        _join_readers(readers, 2.0)
        raise ProcessGroupTimeout(
            command, timeout,
            descendants_verified_terminated=verified,
            alive_pids=alive,
            partial_stdout=_normalize_crlf(bytes(out_buf)),
            partial_stderr=_normalize_crlf(bytes(err_buf)))
    _join_readers(readers, 5.0)
    return subprocess.CompletedProcess(command, proc.returncode,
                                       _normalize_crlf(bytes(out_buf)),
                                       _normalize_crlf(bytes(err_buf)))

# Only transport-specific error records qualify; agent prose and ordinary
# command failures never earn extra attempts.
NETWORK_MARKERS = ("transport channel closed", "workspace routing discovery failed",
                   "connection failed", "connection reset", "connection refused",
                   "network is unreachable", "temporary failure in name resolution",
                   "failed to connect", "error sending request", "reconnecting",
                   "failed to refresh available models")
BUSINESS_ATTEMPTS = 3
NETWORK_ATTEMPTS = 2


def _network_failure(events, stderr):
    messages = [str(e.get("message", "")) + " " + str(e.get("error", ""))
                for e in events if e.get("type") in ("error", "turn.failed")]
    messages.append(stderr or "")
    return any(marker in message.lower()
               for message in messages for marker in NETWORK_MARKERS)


def _attempt_budget(rows):
    network = sum(json.loads(row[1]).get("failure_class") == "NETWORK"
                  and json.loads(row[1]).get("status") == "FAILED" for row in rows)
    return len(rows) - min(network, NETWORK_ATTEMPTS), network


def _can_attempt(rows):
    business, network = _attempt_budget(rows)
    return business < BUSINESS_ATTEMPTS and len(rows) < BUSINESS_ATTEMPTS + NETWORK_ATTEMPTS


def codex_preflight(workspace, timeout):
    """A real read-only model turn; no task artifacts or business attempt."""
    result = run_codex("qa", "Connection check only. Reply exactly CHEF_CONNECTION_OK. "
                       "Do not inspect or modify files.", workspace,
                       min(timeout, 90), sandbox="read-only")
    return {"status": "PASS" if result.get("status") == "COMPLETED"
            and result.get("output", "").strip() == "CHEF_CONNECTION_OK" else "FAILED",
            "reason": result.get("reason"), "failure_class": result.get("failure_class"),
            "exit_code": result.get("exit_code")}


def run_codex(role, prompt, workspace, timeout=300, *, sandbox="read-only"):
    if role not in ROLES:
        raise ValueError("unknown role")
    if not codex_available():
        return {"status": "NOT_RUN", "reason": "Codex CLI not installed"}
    if sandbox not in ("read-only", "workspace-write") or (role == "qa" and sandbox != "read-only"):
        raise ValueError("invalid role sandbox")
    # Read-only sandbox by default. Real modifications require a separately authorized workflow.
    cmd = ["codex", "exec", "--json", "--sandbox", sandbox, "-c", 'approval_policy="never"', "-c", "sandbox_workspace_write.network_access=false", "--skip-git-repo-check", "-C", str(workspace), ROLES[role] + "\n\nTask: " + prompt]
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    process = None
    readers = None
    def terminate_tree():
        if process is None:
            return
        if os.name == "posix":
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        else:
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                           capture_output=True, timeout=10, check=False,
                           stdin=subprocess.DEVNULL)
        try:
            process.kill()
        except Exception:
            pass
        # wait() only: no communicate() and no stream close here. The
        # pipes are drained by _start_pipe_readers, whose threads catch
        # the close-mid-read themselves; communicate() leaves CPython
        # reader threads blocked on the pipes, and the kill above closes
        # them mid-read, printing "ValueError: read of closed file"
        # (Issue #100; final QA 2026-12-02 found this function was
        # never actually migrated in 02916bf).
        try:
            process.wait(timeout=10)
        except Exception:
            pass
    try:
        process = subprocess.Popen(cmd, cwd=workspace, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE,
                                   stdin=subprocess.DEVNULL,
                                   start_new_session=os.name == "posix",
                                   creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0)
        out_buf, err_buf, _out_lines, _err_lines, _lock, readers = (
            _start_pipe_readers(process))
        # Integrated (#86 + #98): #98's reader-thread drain (no communicate())
        # with #86's 15 s progress prints and its timeout result shape
        # (failure_class TIMEOUT + output tails). The tails matter: #86's
        # retry accounting reads failure_class off run_codex results, and a
        # bare {"status": "FAILED", "reason": "timeout"} would silently
        # consume the business budget instead of the network budget.
        started = time.monotonic()
        timed_out = False
        while True:
            remaining = timeout - (time.monotonic() - started)
            if remaining <= 0:
                timed_out = True
                break
            try:
                process.wait(timeout=min(remaining, 15))
                break
            except subprocess.TimeoutExpired:
                if time.monotonic() - started >= timeout:
                    timed_out = True
                    break
                print(f"[CHEF] {role}: running ({int(time.monotonic()-started)}s, pid={process.pid})",
                      file=sys.stderr, flush=True)
        if timed_out:
            terminate_tree()
            _join_readers(readers, 2.0)
            def tail(buf):
                return bytes(buf).decode("utf-8", errors="replace").replace("\r\n", "\n")[-4000:]
            return {"status": "FAILED", "reason": "timeout", "failure_class": "TIMEOUT",
                    "timeout": timeout, "stdout_tail": tail(out_buf),
                    "stderr_tail": tail(err_buf)}
        _join_readers(readers, 5.0)
        stdout = bytes(out_buf).decode("utf-8", errors="replace").replace("\r\n", "\n")
        stderr = bytes(err_buf).decode("utf-8", errors="replace").replace("\r\n", "\n")
        result = subprocess.CompletedProcess(cmd, process.returncode, stdout, stderr)
    except OSError as exc:
        return {"status": "FAILED", "reason": type(exc).__name__}
    except BaseException:
        if process is not None:
            terminate_tree()
            if readers is not None:
                _join_readers(readers, 2.0)
        raise
    events = []
    for line in result.stdout.splitlines():
        try:
            event = json.loads(line)
            if isinstance(event, dict):
                events.append(event)
        except ValueError:
            continue
    output = "\n".join(e.get("item", {}).get("text", "") for e in events
                       if e.get("type") == "item.completed" and
                       e.get("item", {}).get("type") == "agent_message")
    completed = any(e.get("type") == "turn.completed" for e in events)
    reason = failure_class = None
    for event in events:
        item = event.get("item")
        if (event.get("type") == "item.completed" and isinstance(item, dict) and item.get("type") == "command_execution"
                and item.get("exit_code") == 1 and str(item.get("aggregated_output", "")).startswith(
                    "error building bubblewrap command: app-server socket directory must be a user-owned directory with mode 0700")):
            reason = "Codex cannot start sandboxed commands on this host"
            failure_class = "SANDBOX_UNAVAILABLE"
            break
    if failure_class is None and (result.returncode != 0 or not completed):
        if _network_failure(events, result.stderr):
            reason, failure_class = "network transport failure", "NETWORK"
        else:
            reason, failure_class = "incomplete Codex turn", "EXECUTION"
    return {"status": "COMPLETED" if failure_class is None else "FAILED",
            "reason": reason, "failure_class": failure_class,
            "exit_code": result.returncode, "event_count": len(events), "output": output,
            "events": events, "sandbox": sandbox,
            "thread_ids": [e.get("thread_id") for e in events if e.get("type") == "thread.started" and e.get("thread_id")],
            "stderr_tail": result.stderr[-500:]}

def execute(kind, prompt, workspace, db_path, timeout=300):
    workspace = Path(workspace).resolve()
    if not workspace.is_dir():
        raise ValueError("workspace must exist")
    task_id = str(uuid.uuid4())
    db = init_db(db_path)
    try:
        results = {}
        for role in route(kind):
            record(db, task_id, role, "STARTED")
            result = run_codex(role, prompt, workspace, timeout)
            results[role] = result
            record(db, task_id, role, result["status"], json.dumps(result))
            if result["status"] != "COMPLETED":
                return {"task_id": task_id, "status": "BLOCKED", "results": results, "qa": "NOT_RUN"}
        # QA is a separate invocation, not a self-reported pass.
        record(db, task_id, "qa", "STARTED")
        qa = run_codex("qa", prompt + "\nReview the prior task deliverables in this workspace; report missing evidence.", workspace, timeout)
        record(db, task_id, "qa", qa["status"], json.dumps(qa))
        # Invocation success alone does NOT constitute independent acceptance.
        return {"task_id": task_id, "status": "REVIEW_REQUIRED", "results": results, "qa": qa}
    finally:
        db.close()

def _git(workspace, *args):
    return subprocess.run(["git", "-C", str(workspace), *args], check=True,
                          capture_output=True, timeout=60,
                          stdin=subprocess.DEVNULL).stdout


def orchestrate(kind, prompt, workspace, db_path, timeout=300, *, task_id=None,
                host="codex", authorize_inference=False, studio_host=None,
                qa_host=None, consent_live=False, allow_host_permissions=False,
                auto_recover=False, deliver_unittest=False, preflight=False,
                delivery_profile=None):
    """Durable isolated proposals; never grants release or QA acceptance.

    Recovery starts failed attempts from committed snapshots. Each role has three
    business attempts and a separate two-failure network budget. A DB write lock
    prevents duplicate workers. Preflight is opt-in and consumes neither budget.
    Artifact directories are private; callers must retain them with the database.

    Two calling styles, merged in the #45/#48 rebase:

    * Single-host style: ``host`` + ``authorize_inference`` (merged #45).
      One non-Codex host runs every non-Codex role via ``host_runtime.run``.
    * Cross-host style: ``studio_host``/``qa_host`` + ``consent_live`` (#48).
      Studio and QA may each use a different host CLI via
      ``host_runtime.dispatch``; Factory always stays on Codex.
    """
    if deliver_unittest and delivery_profile not in (None, "unittest"):
        raise ValueError("conflicting delivery profiles")
    delivery_profile = "unittest" if deliver_unittest else delivery_profile
    if delivery_profile not in (None, "unittest", "pytest", "node-test"):
        raise ValueError("unsupported delivery profile")
    deliver_unittest = delivery_profile is not None
    if delivery_profile is not None and kind != "hybrid":
        raise ValueError("local delivery requires hybrid independent review")
    roles = route(kind) + ["qa"]
    # Cross-host style keeps Factory on the guarded Codex workspace-write
    # implementation; Studio/QA may use separate authorized host CLI sessions
    # in isolated clones. Single-host style runs every role on the one host.
    cross_host = (studio_host is not None or qa_host is not None
                  or consent_live or allow_host_permissions)
    studio = studio_host if studio_host is not None else host
    qa = qa_host if qa_host is not None else host
    # Single-host style runs every role (including Factory, as a read-only
    # patch proposal) on the one host; cross-host style keeps Factory on
    # Codex and only Studio/QA move to other host CLIs.
    host_map = ({"factory": "codex", "studio": studio, "qa": qa} if cross_host
                else {"factory": host, "studio": host, "qa": host})
    if cross_host:
        if studio not in ("codex", *host_runtime.HOSTS) or qa not in (
            "codex", *host_runtime.HOSTS
        ):
            raise ValueError("Unknown host; no unsafe fallback")
        if (studio != "codex" or qa != "codex") and not consent_live:
            return {"status": "NOT_RUN", "reason": "EXPLICIT_LIVE_HOST_CONSENT_REQUIRED",
                    "qa": "NOT_RUN", "release": "BLOCKED"}
    else:
        if host != "codex":
            if host not in host_runtime.HOST_BIN:
                raise ValueError("No verified host runtime adapter")
            if not authorize_inference:
                raise ValueError("Explicit --authorize-inference required for non-Codex hosts")
            if timeout > 1800:
                raise ValueError("Non-Codex host runtime timeout must not exceed 1800 seconds")
    if not 1 <= timeout <= 3600:
        raise ValueError("timeout must be 1..3600")
    workspace = Path(workspace).resolve(strict=True)
    head = _git(workspace, "rev-parse", "HEAD").decode().strip()
    if _git(workspace, "status", "--porcelain"):
        raise ValueError("commit or preserve workspace changes before isolated execution")
    if Path(db_path).is_symlink():
        raise ValueError("database symlink is not allowed")
    db_path = Path(db_path).resolve()
    if db_path.is_relative_to(workspace):
        raise ValueError("database and artifacts must be outside the source workspace")
    db = init_db(db_path)
    db.execute("CREATE TABLE IF NOT EXISTS tasks (task_id TEXT PRIMARY KEY, config TEXT, status TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS attempts (task_id TEXT, role TEXT, attempt INTEGER, result TEXT, PRIMARY KEY(task_id, role, attempt))")
    db.commit()
    details = dict(kind=kind, prompt=prompt, workspace=str(workspace),
                   head=head, timeout=timeout)
    if cross_host:
        # Keep legacy Codex task fingerprints exactly stable for existing resume IDs.
        if studio != "codex" or qa != "codex":
            details.update(studio_host=studio, qa_host=qa,
                           allow_host_permissions=bool(allow_host_permissions))
    elif host != "codex":
        details["host"] = host
    config = json.dumps(details, sort_keys=True)
    # Separate SQLite mutex permits durable checkpoints without duplicate dispatch.
    lock = None
    try:
        private_log_file(str(db_path) + ".lock")
        lock = sqlite3.connect(str(db_path) + ".lock", timeout=1)
        lock.execute("BEGIN EXCLUSIVE")
        if task_id is None:
            task_id = str(uuid.uuid4())
            db.execute("INSERT INTO tasks VALUES (?,?,?)", (task_id, config, "IN_PROGRESS"))
        else:
            old = db.execute("SELECT config FROM tasks WHERE task_id=?", (task_id,)).fetchone()
            if old is None:
                raise ValueError("resume task ID not found")
            stored = json.loads(old[0])
            changed = sorted(k for k in set(stored) | set(details)
                             if stored.get(k) != details.get(k))
            # Timeout is an execution budget, not a source or authority change.
            if any(k != "timeout" for k in changed):
                raise ValueError("resume configuration or source commit mismatch: " + ", ".join(changed))
            if changed:
                db.execute("UPDATE tasks SET config=? WHERE task_id=?", (config, task_id))
                record(db, task_id, "orchestrator", "RESUME_TIMEOUT_CHANGED",
                       json.dumps({"previous": stored.get("timeout"), "current": timeout}))
        db.commit()
        root = db_path.parent / (db_path.name + ".runs") / task_id
        root.mkdir(parents=True, exist_ok=True, mode=0o700)
        results = {}
        previous = workspace
        status = "REVIEW_REQUIRED"
        role_index = 0
        while role_index < len(roles):
            role = roles[role_index]
            rows = db.execute("SELECT attempt, result FROM attempts WHERE task_id=? AND role=? ORDER BY attempt", (task_id, role)).fetchall()
            if rows and json.loads(rows[-1][1])["status"] == "COMPLETED":
                result = json.loads(rows[-1][1])
                saved = Path(result["workspace"])
                artifact = Path(result["patch"])
                if (not saved.is_dir() or _git(saved, "status", "--porcelain") or
                        _git(saved, "rev-parse", "HEAD").decode().strip() != result["snapshot"] or
                        not artifact.is_file() or hashlib.sha256(artifact.read_bytes()).hexdigest() != result["patch_sha256"]):
                    raise ValueError("resume artifact missing or modified")
                # A completed legacy QA turn may predate the delivery contract.
                # Re-audit from the verified Studio snapshot, never synthesize PASS.
                if (role == "qa" and deliver_unittest and _can_attempt(rows)
                        and not _qa_verdict_lines(result)):
                    record(db, task_id, role, "QA_REAUDIT_REQUIRED",
                           json.dumps({"previous_attempt": rows[-1][0],
                                       "reason": "missing explicit delivery verdict"}))
                else:
                    print(f"[CHEF] {role}: verified checkpoint reused", file=sys.stderr, flush=True)
                    results[role] = result
                    previous = Path(result["workspace"])
                    role_index += 1
                    continue
            if not _can_attempt(rows):
                record(db, task_id, role, "RETRY_BUDGET_EXHAUSTED", json.dumps(_attempt_budget(rows)))
                status = "BLOCKED"
                break
            if preflight and host_map[role] == "codex":
                print(f"[CHEF] {role}: checking connection", file=sys.stderr, flush=True)
                probe = codex_preflight(previous, timeout)
                record(db, task_id, role, "PREFLIGHT_" + probe["status"], json.dumps(probe))
                if probe["status"] != "PASS":
                    results[role] = {"status": "NOT_RUN", "reason": "Codex preflight failed", "preflight": probe}
                    status = "BLOCKED"
                    break
            attempt = len(rows) + 1
            print(f"[CHEF] {role}: attempt {attempt} started", file=sys.stderr, flush=True)
            # A crash before durable result leaves an orphan directory, never reused.
            target = root / (role + "-" + str(attempt) + "-" + uuid.uuid4().hex)
            selected_host = host_map[role]
            handoff = dict(task_id=task_id, engine=kind, role=role, objective=prompt,
                           scope=str(target), allowed_tools=(
                               "local sandbox tools" if selected_host == "codex"
                               else "read-only plan mode; text proposals only"),
                           prohibited_actions="No network, publishing, credential changes, merge, release, paid calls or sandbox escalation",
                           acceptance_criteria="Report commands, results and concrete evidence; never self-certify release",
                           timeout=timeout, retry_policy="maximum 3 business attempts and 2 network failures; bounded auto-recovery if authorized",
                           input_artifacts={k: dict(workspace=v["workspace"], output=v.get("output", "")) for k,v in results.items()},
                           escalation="Return BLOCKED with missing evidence")
            db.execute("INSERT INTO events VALUES (?,?,?,?,?)", (task_id, role, "STARTED", time.time(), json.dumps(handoff)))
            db.execute("INSERT INTO attempts VALUES (?,?,?,?)", (task_id, role, attempt,
                       json.dumps(dict(status="INTERRUPTED", workspace=str(target)))))
            db.commit()
            try:
                _git(workspace, "clone", "--quiet", "--no-hardlinks", str(previous), str(target))
                _git(target, "checkout", "--detach", "--quiet")
                baseline = _git(target, "rev-parse", "HEAD").decode().strip()
                text = json.dumps(handoff, ensure_ascii=False) + "\nInspect prior deliverables. " + prompt
                if role == "qa" and deliver_unittest:
                    text += ("\nMANDATORY DELIVERY CONTRACT: after your evidence report, end the final answer "
                             "with exactly one plain-text line, no Markdown or backticks: "
                             "CHEF_QA_VERDICT: PASS or CHEF_QA_VERDICT: FAIL. "
                             "Choose only one. PASS requires actual independent tests and diff inspection; "
                             "uncertain evidence is FAIL. This verdict is required for the local delivery gate. "
                             "Authorized test profile: " + delivery_profile)
                if selected_host == "codex":
                    result = run_codex(role, text, target, timeout,
                                       sandbox="workspace-write" if role == "factory" else "read-only")
                elif cross_host:
                    probe = host_runtime.dispatch(
                        selected_host, role, text, target,
                        consent=consent_live,
                        allow_risky_host=allow_host_permissions,
                        timeout=min(timeout, 900),
                    )
                    session_id = probe.get("session_id")
                    result = {
                        "status": probe["status"],
                        "output": probe.get("output", ""),
                        "thread_ids": [session_id] if session_id else [],
                        "host": selected_host,
                        "evidence_kind": "INDEPENDENT_HOST_CLI_SESSION_NOT_NATIVE_SUBAGENT",
                        "reason": probe.get("reason"),
                        "runtime_evidence": probe.get("runtime_evidence"),
                    }
                else:
                    result = host_runtime.run(selected_host, role, text, target,
                                              timeout, authorized=authorize_inference)
                result["workspace"] = str(target)
                # Preserve untracked files and modifications in this private proposal clone.
                _git(target, "add", "--all")
                patch = _git(target, "diff", "--cached", "--binary", baseline)
                artifact = root / (target.name + ".patch")
                artifact.write_bytes(patch)
                result["patch"] = str(artifact)
                result["patch_sha256"] = hashlib.sha256(patch).hexdigest()
                if (selected_host != "codex" or role != "factory") and patch:
                    result.update(status="FAILED", reason="read-only role modified deliverables")
                if result["status"] == "COMPLETED":
                    ids = result.get("thread_ids", [])
                    used = [i for v in results.values() for i in v.get("thread_ids", [])]
                    if len(ids) != 1 or ids[0] in used or not result.get("output", "").strip():
                        result.update(status="FAILED", reason="missing output or independent thread identity")
                    else:
                        _git(target, "-c", "user.name=CHEF proposal", "-c", "user.email=chef@example.invalid",
                             "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgSign=false", "commit", "--quiet", "--allow-empty", "-m", "CHEF isolated proposal")
                        result["snapshot"] = _git(target, "rev-parse", "HEAD").decode().strip()
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                result = dict(status="FAILED", reason=type(exc).__name__, workspace=str(target))
            results[role] = result
            db.execute("UPDATE attempts SET result=? WHERE task_id=? AND role=? AND attempt=?", (json.dumps(result), task_id, role, attempt))
            db.execute("INSERT INTO events VALUES (?,?,?,?,?)", (task_id, role, result["status"], time.time(), json.dumps(result)))
            db.commit()
            print(f"[CHEF] {role}: {result['status']}", file=sys.stderr, flush=True)
            if result["status"] != "COMPLETED":
                current_rows = rows + [(attempt, json.dumps(result))]
                network_retry = (result.get("failure_class") == "NETWORK"
                                 and _attempt_budget(current_rows)[1] < NETWORK_ATTEMPTS)
                if (auto_recover and _can_attempt(current_rows) and selected_host == "codex"
                        and (result.get("reason") == "timeout" or network_retry)):
                    record(db, task_id, role, "AUTO_RETRY", json.dumps({"attempt": attempt, "reason": result.get("reason"), "failure_class": result.get("failure_class")}))
                    results.pop(role, None)
                    continue
                status = "BLOCKED"
                break
            if (role == "qa" and deliver_unittest and auto_recover and _can_attempt(rows + [(attempt, json.dumps(result))])
                    and not _qa_verdict_lines(result)):
                record(db, task_id, role, "QA_REAUDIT_REQUIRED",
                       json.dumps({"previous_attempt": attempt, "reason": "missing explicit delivery verdict"}))
                results.pop(role, None)
                continue
            previous = target
            role_index += 1
        delivery = {"status": "NOT_REQUESTED"}
        if deliver_unittest and status == "REVIEW_REQUIRED":
            print("[CHEF] verifying and staging delivery", file=sys.stderr, flush=True)
            delivery = deliver_verified_unittest(workspace, head, results, timeout, profile=delivery_profile)
            print(f"[CHEF] delivery: {delivery['status']}", file=sys.stderr, flush=True)
            record(db, task_id, "delivery", delivery["status"], json.dumps(delivery))
        db.execute("UPDATE tasks SET status=? WHERE task_id=?", (status, task_id))
        db.commit()
        return dict(task_id=task_id, status=status, results=results,
                    qa=results.get("qa", "NOT_RUN"), release="BLOCKED", delivery=delivery,
                    host=(host if not cross_host else
                          (studio if studio == qa else "multi-host")),
                    native_child_agents=(
                        "NOT_VERIFIED" if (studio != "codex" or qa != "codex")
                        else "HOST_EVIDENCE_REQUIRED"),
                    evidence_kind=(
                        "independent_sequential_host_sessions_NOT_native_subagents"
                        if cross_host and (studio != "codex" or qa != "codex") else
                        "independent_host_turns_not_native_agent_spawns"
                        if not cross_host and host != "codex" else
                        "agent_invocation_requires_independent_acceptance"))
    except BaseException:
        db.rollback()
        raise
    finally:
        db.close()
        if lock is not None:
            lock.close()


def _qa_verdict_lines(result):
    # Only the final agent message may issue the verdict, not tool output or
    # preliminary progress messages. Older adapters provide output only.
    messages = [e.get("item", {}).get("text", "") for e in result.get("events", [])
                if e.get("type") == "item.completed" and e.get("item", {}).get("type") == "agent_message"]
    output = messages[-1] if messages else result.get("output", "")
    return [line.strip() for line in output.splitlines()
            if line.strip().startswith("CHEF_QA_VERDICT:")]


def deliver_verified_unittest(workspace, head, results, timeout, *, profile="unittest"):
    """Opt-in local delivery using fixed test profiles; never publishes or grants release."""
    factory = results.get("factory", {})
    qa = results.get("qa", {})
    studio = results.get("studio", {})
    if (factory.get("status") != "COMPLETED" or studio.get("status") != "COMPLETED"
            or qa.get("status") != "COMPLETED"):
        return {"status": "BLOCKED", "reason": "required independent roles incomplete"}
    identities = [r.get("thread_ids", []) for r in (factory, studio, qa)]
    if any(len(ids) != 1 or not ids[0] for ids in identities) or len({ids[0] for ids in identities}) != 3:
        return {"status": "BLOCKED", "reason": "independent role identity missing or duplicated"}
    verdicts = _qa_verdict_lines(qa)
    if verdicts != ["CHEF_QA_VERDICT: PASS"]:
        return {"status": "BLOCKED", "reason": "explicit independent QA verdict missing"}
    try:
        artifact = Path(factory["patch"])
        patch = artifact.read_bytes()
        if not patch or hashlib.sha256(patch).hexdigest() != factory["patch_sha256"]:
            return {"status": "BLOCKED", "reason": "missing or changed factory patch"}
        snapshot = Path(qa["workspace"])
        if (_git(snapshot, "status", "--porcelain")
                or _git(snapshot, "rev-parse", "HEAD").decode().strip() != qa["snapshot"]
                or _git(snapshot, "diff", "--binary", head, "HEAD") != patch):
            return {"status": "BLOCKED", "reason": "QA snapshot does not match factory patch"}
        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        # Only explicit fixed profiles are supported; no model-generated shell.
        # The caller authorizes execution of project test code outside the model sandbox.
        profiles = {
            "unittest": ([sys.executable, "-B", "-m", "unittest", "discover", "-v"],
                         r"Ran (\d+) tests? in"),
            "pytest": ([sys.executable, "-B", "-m", "pytest", "-p", "no:cacheprovider", "-q"],
                       r"(\d+) passed\b"),
            "node-test": (["node", "--test", "--test-reporter=tap"], r"(?m)^# pass (\d+)[ \t]*\r?$"),
        }
        if profile not in profiles:
            return {"status": "BLOCKED", "reason": "unsupported delivery profile"}
        command, pattern = profiles[profile]
        test = subprocess.run(command, cwd=snapshot, env=env, capture_output=True,
                              text=True, timeout=timeout)
        evidence = (test.stdout + "\n" + test.stderr)[-4000:]
        import re
        count = re.search(pattern, evidence)
        if test.returncode or not count or int(count.group(1)) == 0:
            return {"status": "BLOCKED", "reason": "local test verification failed", "output": evidence,
                    "profile": profile}
        if (_git(snapshot, "status", "--porcelain")
                or _git(snapshot, "rev-parse", "HEAD").decode().strip() != qa["snapshot"]
                or _git(workspace, "status", "--porcelain")
                or _git(workspace, "rev-parse", "HEAD").decode().strip() != head):
            return {"status": "BLOCKED", "reason": "workspace or QA snapshot changed"}
        # Git apply is all-or-nothing without --reject; stage for explicit human review.
        cmd = ["git", "-C", str(workspace), "apply", "--index"]
        subprocess.run(cmd + ["--check", "-"], input=patch, capture_output=True, check=True, timeout=60)
        subprocess.run(cmd + ["-"], input=patch, capture_output=True, check=True, timeout=60)
        actual = _git(workspace, "diff", "--cached", "--binary", head)
        return {"status": "DELIVERED" if actual == patch else "BLOCKED",
                "reason": "local staged patch verified" if actual == patch else "post-apply diff mismatch",
                "test_output": evidence, "profile": profile, "committed": False, "published": False}
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        return {"status": "BLOCKED", "reason": type(exc).__name__}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--kind", choices=["factory", "studio", "hybrid"], required=True)
    parser.add_argument("--host", choices=["codex", *host_runtime.HOST_BIN], default="codex")
    parser.add_argument("--authorize-inference", action="store_true",
                        help="required for non-Codex model usage; may consume credits")
    parser.add_argument("--studio-host", default=None,
                        choices=("codex", "workbuddy", "claude", "gemini", "opencode", "hermes"))
    parser.add_argument("--qa-host", default=None,
                        choices=("codex", "workbuddy", "claude", "gemini", "opencode", "hermes"))
    parser.add_argument("--allow-live", action="store_true",
                        help="authorize cross-provider model usage for this invocation")
    parser.add_argument("--allow-host-permissions", action="store_true",
                        help="separate high-risk host permission authorization for WorkBuddy/Hermes")
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--workspace", type=Path, default=Path.cwd())
    parser.add_argument("--db", type=Path, default=None)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--resume", help="Explicitly retry a durable task ID (3 business attempts and 2 network failures per role)")
    parser.add_argument("--auto-recover", action="store_true", help="Retry Codex timeouts and classified transport failures within bounded budgets")
    parser.add_argument("--preflight", action="store_true", help="Run a real read-only Codex connection check before each new role attempt")
    delivery_group = parser.add_mutually_exclusive_group()
    delivery_group.add_argument("--deliver-unittest", action="store_true", help="Authorize local unittest execution and staged delivery after independent QA PASS")
    delivery_group.add_argument("--deliver-profile", choices=("unittest", "pytest", "node-test"),
                                help="Authorize local project test execution outside the model sandbox and staged delivery; no install or publish")
    args = parser.parse_args()
    if not 1 <= args.timeout <= 3600:
        parser.error("timeout must be 1..3600")
    cross_host = (args.studio_host is not None or args.qa_host is not None
                  or args.allow_live or args.allow_host_permissions)
    if not cross_host and args.host != "codex" and not args.authorize_inference:
        parser.error("Non-Codex runtime requires --authorize-inference")
    db_path = args.db or args.workspace.resolve().parent / (args.workspace.resolve().name + ".chef-runtime.sqlite3")
    result = orchestrate(args.kind, args.prompt, args.workspace, db_path,
                         args.timeout, task_id=args.resume, host=args.host,
                         authorize_inference=args.authorize_inference,
                         studio_host=args.studio_host, qa_host=args.qa_host,
                         consent_live=args.allow_live,
                         allow_host_permissions=args.allow_host_permissions,
                         auto_recover=args.auto_recover, deliver_unittest=args.deliver_unittest,
                         preflight=args.preflight, delivery_profile=args.deliver_profile)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if (args.deliver_unittest or args.deliver_profile) and result.get("delivery", {}).get("status") != "DELIVERED":
        return 2
    return 0 if result["status"] == "REVIEW_REQUIRED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
