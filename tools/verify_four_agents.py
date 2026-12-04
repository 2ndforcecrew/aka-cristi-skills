"""Real four-role Codex subagent acceptance probe.

Strictly refuses to call a prose claim proof of spawning. Requires a
signed-in Codex CLI and attributable rollout thread evidence.
This code does not simulate or impersonate Codex agents.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tomllib
import uuid
from datetime import datetime, timezone
from pathlib import Path

ROLES = ("aka_research", "aka_coding", "aka_qa", "aka_automation")
ROLE_FILES = ("research", "coding", "qa", "automation")
# CLI 0.164.0-alpha.9 spawn output shape: {"task_name": "/root/<role-file>"}.
# The spawn *call* uses the bare role file name ("research"); the successful
# *output* prefixes it with "/root/". No agent_id is emitted.
ROLE_TASK_NAMES = {role: "/root/" + filename
                   for role, filename in zip(ROLES, ROLE_FILES)}
UUID_RE = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I)


def decode_output(raw):
    """Codex JSONL is UTF-8, not the Windows console ANSI code page."""
    if raw is None:
        return ""
    if isinstance(raw, bytes):
        return raw.decode("utf-8", errors="replace")
    return raw


def json_lines(raw):
    records = []
    for line in decode_output(raw).splitlines():
        try:
            x = json.loads(line)
            if isinstance(x, dict):
                records.append(x)
        except (TypeError, ValueError):
            pass
    return records


def find_role_tomls(codex_home, role_source=None):
    found = {}
    for filename, role in zip(ROLE_FILES, ROLES):
        path = (Path(role_source) if role_source else codex_home / "agents") / (filename + ".toml")
        if not path.is_file() or path.is_symlink():
            found[role] = "NOT_INSTALLED"
            continue
        try:
            data = tomllib.loads(path.read_text(encoding="utf-8"))
            found[role] = "PASS" if (data.get("name") == role
                and data.get("description") and data.get("developer_instructions")
                ) else "FAIL"
        except (OSError, ValueError, UnicodeError):
            found[role] = "FAIL"
    return found


def rooted_sessions(codex_home, thread_id, started):
    """Read only specifically matching current-session rollout files.

    This requires persisted Codex session logs; do not run --ephemeral.
    """
    folder = codex_home / "sessions"
    if not folder.exists() or not UUID_RE.fullmatch(thread_id or ""):
        return []
    candidates = []
    for path in folder.rglob("*.jsonl"):
        if thread_id not in path.name:
            continue
        try:
            if path.stat().st_mtime >= started - 120:
                candidates.append(path)
        except OSError:
            pass
    return candidates


def object_value(raw):
    """Decode only structured JSON objects; never mine IDs from prose."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return None
    return raw if isinstance(raw, dict) else None


def spawn_evidence(events, parent_thread=None):
    """Pair spawn_agent calls with their structured outputs.

    Output shapes that prove a spawn (all structured, never prose):

    - legacy: {"agent_id": "<uuid>"} -- child_thread_id is the UUID.
    - CLI 0.164.0-alpha.9 activity trace: {"task_name": "/root/<role-file>"}
      with no agent_id, resolved through the matching SubAgentActivity
      "started" item (same call id) when parent_thread is given; the
      proof carries the activity's agent_thread_id plus agent_path and
      parent_turn_id. A failed activity check fails closed.
    - CLI 0.164.0-alpha.9 task_name only: {"task_name": "/root/<role-file>"}
      -- the proof carries child_thread_id None plus the task_name, and
      evaluate() recovers the child id from the child rollout's own
      session_meta (reverse claim) or disk_spawn_proof. A
      present-but-malformed agent_id is rejected outright and never falls
      through to the task_name shape.
    """
    calls, outputs, activities = {}, {}, {}
    ambiguous = set()
    for event in events:
        payload = event.get("payload", event)
        if not isinstance(payload, dict):
            continue
        item = payload.get("item")
        if (parent_thread and event.get("type") == "event_msg" and payload.get("type") == "item_completed"
                and payload.get("thread_id") == parent_thread and isinstance(item, dict)
                and item.get("type") == "SubAgentActivity" and item.get("kind") == "started"):
            activity_id = item.get("id")
            if isinstance(activity_id, str):
                if activity_id in activities:
                    ambiguous.add(activity_id)
                activities[activity_id] = (item, payload.get("turn_id"))
        if event.get("type") == "response_item" and isinstance(payload.get("payload"), dict):
            payload = payload["payload"]
        call_id = payload.get("call_id")
        if not isinstance(call_id, str) or not call_id:
            continue
        if payload.get("type") == "function_call" and str(payload.get("name", "")).split(".")[-1] == "spawn_agent":
            args = object_value(payload.get("arguments"))
            if not args:
                continue
            role = args.get("agent_type")
            if role not in ROLES:
                continue
            if call_id in calls:
                ambiguous.add(call_id)
            calls[call_id] = role
        elif payload.get("type") == "function_call_output":
            if call_id in outputs:
                ambiguous.add(call_id)
            outputs[call_id] = object_value(payload.get("output"))
    attempts = {role: False for role in ROLES}
    proof = {}
    for call_id, role in calls.items():
        attempts[role] = True
        if call_id in ambiguous:
            continue
        output = outputs.get(call_id)
        if not output or output.get("error") or output.get("success") is False or output.get("status") not in (None, "success", "completed"):
            continue
        child = output.get("agent_id")
        identity = {"parent_call_id": call_id}
        if "agent_id" not in output and call_id in activities:
            # Newer Codex returns the task path. Its activity supplies the UUID
            # through the same call ID, independently of the model's reply.
            item, turn = activities[call_id]
            task = output.get("task_name")
            if (not isinstance(task, str) or not task.startswith("/root/") or task != item.get("agent_path")
                    or not isinstance(turn, str) or not UUID_RE.fullmatch(turn)):
                continue
            child = item.get("agent_thread_id")
            identity.update(agent_path=task, parent_turn_id=turn)
        if isinstance(child, str) and UUID_RE.fullmatch(child):
            if role in proof:
                # More than one successful child for a requested role is ambiguous.
                proof[role] = None
            else:
                proof[role] = {**identity, "child_thread_id": child}
            continue
        if "agent_id" in output:
            continue
        if output.get("task_name") == ROLE_TASK_NAMES[role]:
            if role in proof:
                proof[role] = None
            else:
                proof[role] = {"child_thread_id": None, "parent_call_id": call_id,
                               "task_name": output["task_name"]}
    proof = {role: info for role, info in proof.items() if info is not None}
    counts = {}
    for info in proof.values():
        child = info.get("child_thread_id")
        if child is not None:
            counts[child] = counts.get(child, 0) + 1
    # One child id claimed by several roles is ambiguous; task_name claims
    # carry no child id yet, so they never trip this filter.
    proof = {role: info for role, info in proof.items()
             if info.get("child_thread_id") is None
             or counts[info["child_thread_id"]] == 1}
    return attempts, proof


def claimed_spawns(events):
    """Spawn claims from this build's output shape (issue #97 item 3).

    This build's ``spawn_agent`` returns ``{"task_name": "/root/<task>"}``
    with no ``success`` field and no ``agent_id``, so spawn_evidence
    cannot prove it from the events alone. A claim is only a lead: it
    becomes proof when disk_spawn_proof finds exactly one matching
    child rollout on disk. Failed spawns (string error outputs) and
    error outputs never produce a claim.
    """
    calls, outputs = {}, {}
    for event in events:
        payload = event.get("payload", event)
        if not isinstance(payload, dict):
            continue
        if event.get("type") == "response_item" and isinstance(payload.get("payload"), dict):
            payload = payload["payload"]
        call_id = payload.get("call_id")
        if not isinstance(call_id, str) or not call_id:
            continue
        if payload.get("type") == "function_call" and str(payload.get("name", "")).split(".")[-1] == "spawn_agent":
            args = object_value(payload.get("arguments"))
            if not args:
                continue
            role = args.get("agent_type")
            if role not in ROLES:
                continue
            calls[call_id] = role
        elif payload.get("type") == "function_call_output":
            outputs[call_id] = object_value(payload.get("output"))
    claimed = {}
    for call_id, role in calls.items():
        output = outputs.get(call_id)
        if not output or output.get("error") or output.get("success") is False or output.get("status") not in (None, "success", "completed"):
            continue
        if output.get("agent_id"):
            continue  # old schema: spawn_evidence already proves it
        task_name = output.get("task_name")
        if isinstance(task_name, str) and task_name:
            # The CLI returns "/root/<task>"; store the bare task name
            # so disk_spawn_proof can match it against agent_path.
            claimed.setdefault(role, []).append(
                {"task_name": task_name.removeprefix("/root/"),
                 "parent_call_id": call_id})
    return claimed


def disk_spawn_proof(codex_home, root_thread, started, claimed):
    """Match claimed spawns to real child rollouts on disk (issue #97 item 3).

    A claim is proven only when exactly one child rollout in the
    session window has parent_thread_id == root_thread, agent_role ==
    role, and agent_path == "/root/<task_name>". Any ambiguity fails
    closed: no proof for that role.
    """
    if not claimed or not UUID_RE.fullmatch(root_thread or ""):
        return {}
    folder = Path(codex_home) / "sessions"
    if not folder.exists():
        return {}
    children = []
    for path in folder.rglob("*.jsonl"):
        try:
            if path.stat().st_mtime < started - 120:
                continue
        except OSError:
            continue
        try:
            records = json_lines(path.read_bytes())
        except OSError:
            continue
        # A child rollout carries TWO session_meta records: its own
        # (ordinal 0) and its parent's (ordinal 1, embedded as
        # subagent-history context). The old code required exactly one
        # meta per file, so every real child rollout was rejected and
        # no disk proof could ever fire (attempt-6). Select the meta
        # that actually carries a thread_spawn block; require exactly
        # one such candidate per file, else skip it (fail closed).
        candidates = []
        for record in records:
            if not isinstance(record, dict) or record.get("type") != "session_meta":
                continue
            meta = record.get("payload")
            if not isinstance(meta, dict):
                continue
            child_id = meta.get("id")
            if not isinstance(child_id, str) or not UUID_RE.fullmatch(child_id):
                continue
            source = meta.get("source")
            source = source.get("subagent") if isinstance(source, dict) else None
            spawn = source.get("thread_spawn") if isinstance(source, dict) else None
            if not isinstance(spawn, dict):
                continue
            candidates.append((child_id, spawn.get("parent_thread_id"),
                               spawn.get("agent_role", spawn.get("agent_type")),
                               spawn.get("agent_path")))
        if len(candidates) != 1:
            continue
        children.append(candidates[0])
    proof = {}
    for role, claims in claimed.items():
        for claim in claims:
            task_name = claim.get("task_name")
            matches = [c for c in children
                       if c[1] == root_thread and c[2] == role
                       and (task_name is None
                            or c[3] == "/root/" + task_name)]
            if len(matches) != 1:
                continue
            proof[role] = {"child_thread_id": matches[0][0],
                           "parent_call_id": claim["parent_call_id"],
                           "evidence": "disk"}
            break
    counts = {}
    for info in proof.values():
        counts[info["child_thread_id"]] = counts.get(info["child_thread_id"], 0) + 1
    return {role: info for role, info in proof.items()
            if counts[info["child_thread_id"]] == 1}


def parse_spawn_calls(events):
    """Exact named role, paired call ID and structured successful output.

    A proof entry carries a UUID child_thread_id (legacy agent_id shape)
    or child_thread_id None plus task_name (CLI 0.164.0-alpha.9 shape);
    see spawn_evidence for both shapes.
    """
    return spawn_evidence(events)[1]


def claim_child_by_parent(codex_home, role, parent_thread, started):
    """Reverse-claim a child thread id from its own session_meta.

    CLI 0.164.0-alpha.9 spawn outputs carry no agent_id, so the child id
    is recovered from the child rollout's session_meta (parent_thread_id
    + agent_role), never from prose. Exactly one recent candidate is
    required; anything else fails closed with None. The caller still runs
    child_assessment on the claimed id, so the spawn dict and the
    completion evidence are re-validated there.
    """
    folder = codex_home / "sessions"
    if not folder.exists():
        return None
    candidates = set()
    for path in folder.rglob("*.jsonl"):
        try:
            if path.stat().st_mtime < started - 120:
                continue
        except OSError:
            continue
        try:
            records = json_lines(path.read_bytes())
        except OSError:
            continue
        for record in records:
            if record.get("type") != "session_meta":
                continue
            meta = record.get("payload")
            if not isinstance(meta, dict):
                continue
            child_id = meta.get("id")
            if not isinstance(child_id, str) or not UUID_RE.fullmatch(child_id):
                continue
            if child_id == parent_thread:
                continue
            parents = [meta.get("parent_thread_id")]
            roles = [meta.get("agent_role"), meta.get("agent_type")]
            source = meta.get("source")
            spawn = source.get("subagent") if isinstance(source, dict) else None
            spawn = spawn.get("thread_spawn") if isinstance(spawn, dict) else None
            if isinstance(spawn, dict):
                parents.append(spawn.get("parent_thread_id"))
                roles.append(spawn.get("agent_role"))
                roles.append(spawn.get("agent_type"))
            if parent_thread not in parents:
                continue
            if not all(value == parent_thread for value in parents
                       if value is not None):
                continue
            if role not in roles:
                continue
            if not recent_metadata(meta, started):
                continue
            candidates.add(child_id)
    return candidates.pop() if len(candidates) == 1 else None


def recent_metadata(meta, started):
    if not started:
        return True  # Offline diagnostics: age is not asserted.
    try:
        stamp = datetime.fromisoformat(meta["timestamp"].replace("Z", "+00:00")).timestamp()
        return started - 120 <= stamp <= time.time() + 120
    except (KeyError, ValueError, TypeError, AttributeError):
        return False


def child_assessment(codex_home, role, child_id, started, parent_thread, *, agent_path=None, parent_turn_id=None):
    stages = {"ROLE_SELECTED": False, "CHILD_COMPLETED": False}
    files = rooted_sessions(codex_home, child_id, started)
    if len(files) != 1:
        return stages
    try:
        records = json_lines(files[0].read_bytes())
    except OSError:
        return stages
    metadata = [x.get("payload") for x in records if x.get("type") == "session_meta"]
    # CLI 0.164.0-alpha.9 writes two session_meta entries into a child
    # rollout (the child's own, then a duplicate of the root's). Pick the
    # child's own entry by id instead of requiring exactly one entry;
    # zero or several matches fail closed.
    own = [m for m in metadata if isinstance(m, dict) and m.get("id") == child_id]
    if len(own) != 1:
        return stages
    meta = own[0]
    if meta.get("id") != child_id or not recent_metadata(meta, started):
        return stages
    # Forked children (2b35f71): when the child's own meta carries a
    # fork record, the second entry must be the parent's and the
    # activity binding (agent_path + parent_turn_id) must be present,
    # or the forked-history turn check below could not run and the
    # role fails closed. A plain two-meta rollout with no fork record
    # (#114 shape) is governed by the own-filter above alone, so
    # disk/reverse-claim paths keep verifying it without activity.
    if len(metadata) != 1 and meta.get("forked_from_id") is not None and not (
        agent_path and len(metadata) == 2 and meta.get("forked_from_id") == parent_thread
        and metadata[1].get("id") == parent_thread and recent_metadata(metadata[1], started)
    ):
        return stages
    source = meta.get("source")
    source = source.get("subagent") if isinstance(source, dict) else None
    spawn = source.get("thread_spawn") if isinstance(source, dict) else None
    if not isinstance(spawn, dict):
        return stages
    # Optional top-level duplicates must agree; role aliases mirror Codex serde.
    parents = [spawn.get("parent_thread_id")]
    roles = [spawn.get("agent_role", spawn.get("agent_type"))]
    if "parent_thread_id" in meta:
        parents.append(meta["parent_thread_id"])
    for key in ("agent_role", "agent_type"):
        if key in meta:
            roles.append(meta[key])
        if key in spawn:
            roles.append(spawn[key])
    if not all(value == parent_thread for value in parents) or not all(value == role for value in roles):
        return stages
    if agent_path and (spawn.get("agent_path") != agent_path or meta.get("agent_path") != agent_path):
        return stages
    stages["ROLE_SELECTED"] = True
    # The terminal event is required. A tool-call preamble is not completion.
    messages = [row["payload"] for row in records
                if row.get("type") == "event_msg" and isinstance(row.get("payload"), dict)]
    completions = [message for message in messages
                   if message.get("type") in ("task_complete", "turn_complete")]
    if completions:
        last = completions[-1]
        reply = last.get("last_agent_message")
        turn_id = last.get("turn_id")
        if parent_turn_id:
            # Forked children inherit the parent's history. Require a child
            # turn of this invocation, even when the inherited turn finished.
            child_started = any(message.get("type") in ("task_started", "turn_started")
                                and message.get("turn_id") == turn_id
                                and message.get("root_turn_id") == parent_turn_id for message in messages)
            if (last.get("root_turn_id") != parent_turn_id or turn_id == parent_turn_id
                    or not isinstance(turn_id, str) or not UUID_RE.fullmatch(turn_id) or not child_started):
                return stages
        stages["CHILD_COMPLETED"] = bool(turn_id and not last.get("error")
                                         and isinstance(reply, str) and reply.strip())
    return stages


def inspect_child(codex_home, role, child_id, started, parent_thread=None):
    """Compatibility wrapper; missing parent evidence always fails closed."""
    stages = child_assessment(codex_home, role, child_id, started, parent_thread)
    return all(stages.values())


def evaluate(rollout, codex_home, started, root_thread, exit_code, completed):
    empty = {role: {"SPAWN_ATTEMPT": False, "SPAWN_SUCCESS": False,
                   "ROLE_SELECTED": False, "CHILD_COMPLETED": False, "ROLE_PASS": False}
             for role in ROLES}
    result = {"status": "INCONCLUSIVE", "roles": {role: "NOT_VERIFIED" for role in ROLES},
              "role_stages": empty, "confirmed_child_threads": {}}
    root_files = rooted_sessions(codex_home, root_thread, started)
    if len(root_files) != 1:
        return {**result, "reason": "Missing or ambiguous attributable root rollout"}
    try:
        records = json_lines(root_files[0].read_bytes())
    except OSError:
        return {**result, "reason": "Cannot read attributable root rollout"}
    metas = [x.get("payload") for x in records if x.get("type") == "session_meta"]
    if len(metas) != 1 or not isinstance(metas[0], dict) or metas[0].get("id") != root_thread:
        return {**result, "reason": "Root metadata does not identify requested thread"}
    # Integrated (#86 + #98): #86's activity-aware spawn evidence
    # (SubAgentActivity keyed by call_id, with agent_path/parent_turn_id)
    # is the proof channel; #98's disk proof corroborates it and vetoes
    # on disagreement. Disk proof never promotes a role on its own: a
    # task_name-shaped spawn with no matching activity leaves
    # parent_turn_id unknown, so child_assessment could not run the
    # forked-history turn check and the role must fail closed. Real
    # rollouts carry one activity per spawn, keyed by call_id
    # (attempt-7 root: 4 started activities, ids == call_ids), so
    # corroboration is expected, not exceptional. A task_name claim
    # with child_thread_id None is resolved by the reverse claim below
    # (main #114), never from prose.
    attempts, calls = spawn_evidence(records, root_thread)
    claimed = claimed_spawns(records)
    disk = disk_spawn_proof(codex_home, root_thread, started, claimed)
    merged = dict(calls)
    for role, info in disk.items():
        call_child = merged[role].get("child_thread_id") if role in merged else None
        if call_child is not None and call_child != info["child_thread_id"]:
            # Events and disk evidence name different children: fail closed.
            # An unresolved (None) event claim is not a disagreement --
            # disk evidence resolving it is corroboration, and the
            # reverse claim below recovers the child id.
            del merged[role]
    for role in ROLES:
        stages = empty[role]
        stages["SPAWN_ATTEMPT"] = attempts[role]
        info = merged.get(role)
        child_id = None
        if info:
            child_id = info.get("child_thread_id")
            if child_id is None and info.get("task_name"):
                # CLI 0.164.0-alpha.9 spawn outputs carry no agent_id;
                # recover the child id from the child rollout's own
                # session_meta (parent + role), never from prose.
                child_id = claim_child_by_parent(codex_home, role, root_thread, started)
        stages["SPAWN_SUCCESS"] = child_id is not None
        if child_id:
            stages.update(child_assessment(codex_home, role, child_id, started, root_thread,
                                           agent_path=info.get("agent_path"),
                                           parent_turn_id=info.get("parent_turn_id")))
        stages["ROLE_PASS"] = all(stages[key] for key in
            ("SPAWN_ATTEMPT", "SPAWN_SUCCESS", "ROLE_SELECTED", "CHILD_COMPLETED"))
        if stages["ROLE_PASS"]:
            result["roles"][role] = "PASS"
            result["confirmed_child_threads"][role] = child_id
    ok = completed and exit_code == 0 and all(x == "PASS" for x in result["roles"].values())
    result["status"] = "PASS" if ok else "INCONCLUSIVE"
    result["reason"] = "All 4 exact-role child threads and completed replies verified" if ok else "Named-role parent/child/completion evidence incomplete"
    return result


def blocking_stage(events, proof=None):
    """Where the session was when evidence stopped (issue #97).

    PRE_SPAWN: no spawn_agent call yet. SPAWNING: spawn calls made, none
    succeeded yet. CHILD_RUNNING: at least one child spawned successfully.
    AWAITING_COMPLETION: all four roles spawned, session still running.
    DONE: a turn.completed event was observed.

    ``proof`` (optional) is a merged spawn proof dict, e.g. including
    disk-proven spawns from disk_spawn_proof; when omitted it is derived
    from the events alone (the heartbeat path uses events only, so its
    stage is a lower bound).
    """
    attempts, derived = spawn_evidence(events)
    if proof is None:
        proof = derived
    if any(x.get("type") == "turn.completed" for x in events):
        return "DONE"
    if len(proof) >= len(ROLES):
        return "AWAITING_COMPLETION"
    if proof:
        return "CHILD_RUNNING"
    if any(attempts.values()):
        return "SPAWNING"
    return "PRE_SPAWN"


def partial_timeout_verdict(result, events, codex_home, started, *,
                            events_file, descendants_verified_terminated,
                            alive_pids, stderr_text="", heartbeats=None,
                            events_write_errors=None, timeout_note=None):
    """FAIL verdict that keeps everything observed before a timeout (issue #97).

    Fail-closed: ROLE_SELECTED / CHILD_COMPLETED are only set when the child
    rollout on disk actually proves them; otherwise they stay False.
    ``timeout_note`` names the runner that timed out (default: the POSIX
    process-group wording). ``events_write_errors`` (list of str) is
    reported, never silently dropped (item 5).
    """
    attempts, proof = spawn_evidence(events)
    root_thread = next((x.get("thread_id") for x in events
                        if x.get("type") == "thread.started"), None)
    if root_thread is not None:
        disk = disk_spawn_proof(codex_home, root_thread, started,
                                claimed_spawns(events))
        merged = dict(disk)
        for role, info in proof.items():
            if role in merged:
                call_child = info.get("child_thread_id")
                if call_child is not None and call_child != merged[role]["child_thread_id"]:
                    # Events and disk evidence name different children:
                    # fail closed.
                    del merged[role]
                    continue
                if call_child is None:
                    # Unresolved task_name claim: disk evidence resolves
                    # it -- keep the disk entry, do not overwrite it
                    # with None (same rule as evaluate()).
                    continue
            merged[role] = info
        proof = merged
    stamps = [x.get("timestamp") for x in events
              if isinstance(x.get("timestamp"), str)]
    stage = blocking_stage(events, proof=proof)
    stages = {}
    for role in ROLES:
        stages[role] = {"SPAWN_ATTEMPT": attempts[role],
                        "SPAWN_SUCCESS": role in proof,
                        "ROLE_SELECTED": False,
                        "CHILD_COMPLETED": False,
                        "ROLE_PASS": False}
    if root_thread is not None:
        for role, info in proof.items():
            child = child_assessment(codex_home, role,
                                     info["child_thread_id"], started,
                                     root_thread)
            stages[role].update(child)
            stages[role]["ROLE_PASS"] = all(
                stages[role][key] for key in
                ("SPAWN_ATTEMPT", "SPAWN_SUCCESS", "ROLE_SELECTED",
                 "CHILD_COMPLETED"))
    if timeout_note is None:
        timeout_note = ("POSIX process group killed; descendants verified "
                        "terminated" if descendants_verified_terminated else
                        "POSIX tree unverified")
    verdict = {**result, "status": "FAIL",
               "reason": ("Codex session timed out (%s; blocking stage: %s)"
                          % (timeout_note, stage)),
               "blocking_stage": stage,
               "descendants_verified_terminated": bool(
                   descendants_verified_terminated),
               "alive_pids": list(alive_pids),
               "root_thread_id": root_thread,
               "events_observed": len(events),
               "last_event_at": max(stamps) if stamps else None,
               "events_file": str(events_file),
               "rollout_dir": str(Path(codex_home) / "sessions"),
               "spawn_attempts": attempts,
               "spawn_successes": {role: info["child_thread_id"]
                                   for role, info in proof.items()},
               "role_stages": stages}
    if stderr_text:
        verdict["failure_category"] = failure_category(stderr_text)
        verdict.update(stderr_tail(stderr_text))
    if heartbeats:
        verdict["last_heartbeat"] = heartbeats[-1]
    if events_write_errors:
        verdict["events_write_errors"] = {
            "count": len(events_write_errors),
            "first": events_write_errors[0]}
    return verdict


def failure_category(stderr):
    """Only fixed diagnostic categories may leave local process memory."""
    text = decode_output(stderr).lower()
    for needles, category in (
        (("unexpected argument", "unrecognized option"), "CLI_OPTION_REJECTED"),
        (("failed to load config", "error loading config", "invalid config", "unknown field"), "CONFIGURATION_REJECTED"),
        (("not logged in", "unauthorized", "authentication"), "AUTHORIZATION_FAILED"),
        (("connection refused", "network", "dns", "timed out"), "NETWORK_FAILURE"),
        (("permission denied", "operation not permitted"), "PERMISSION_DENIED"),
    ):
        if any(needle in text for needle in needles):
            return category
    return "CLI_NONZERO_UNCLASSIFIED"


STDERR_TAIL_LIMIT = 2000


def stderr_tail(stderr, limit=STDERR_TAIL_LIMIT):
    """Bounded tail of CLI stderr for verdicts.

    A fast exit-1 with zero stdout events is otherwise undiagnosable:
    the CLI's reason lives on stderr only (2026-12-02: canary, timeout
    and natural-trigger all exited 1 with 0 events on Windows while the
    same CLI exited 0 when run directly in a terminal). The tail is
    bounded so a runaway log cannot bloat the verdict. Codex stderr
    carries log lines (ERROR/WARN), not credentials, and verdicts
    already record full command lines with local paths.
    """
    text = decode_output(stderr)
    if not text:
        return {"stderr_bytes": 0, "stderr_tail": ""}
    return {"stderr_bytes": len(text.encode("utf-8", errors="replace")),
            "stderr_tail": text[-limit:]}


def run(timeout=600, codex_bin="codex", codex_home=None, role_source=None,
        events_file=None):
    result = {"checked_at": datetime.now(timezone.utc).isoformat(),
              "status": "NOT_RUN", "invoked": False,
              "verification_scope": "NATIVE_ROLE_IDENTITY_AND_TURN_COMPLETION",
              "roles": {x: "NOT_RUN" for x in ROLES}}
    try:
        from tools.codex_probe_isolation import IsolationError, probe_environment
    except ModuleNotFoundError:
        from codex_probe_isolation import IsolationError, probe_environment
    try:
        base, probe_env = probe_environment(Path.cwd().resolve())
    except IsolationError as exc:
        result["reason"] = str(exc)
        return result
    if codex_home is not None and Path(codex_home).expanduser().resolve() != base:
        result["reason"] = "Requested CODEX_HOME does not match isolated probe home"
        return result
    result["mcp_isolation_preflight"] = "DEDICATED_HOME_NO_LOCAL_REGISTRATIONS"
    exe = shutil.which(codex_bin)
    if not exe:
        result["reason"] = "Codex CLI missing on this machine"
        return result
    try:
        version = subprocess.run([exe, "--version"], capture_output=True, timeout=10, check=False, env=probe_env,
                                 stdin=subprocess.DEVNULL)
        match = re.fullmatch(r"codex-cli [0-9A-Za-z.+_-]+", decode_output(version.stdout).strip())
        result["codex_cli_version"] = match.group(0) if version.returncode == 0 and match else "UNKNOWN"
    except (OSError, subprocess.TimeoutExpired):
        result["codex_cli_version"] = "UNKNOWN"
    found = find_role_tomls(base, role_source)
    result["installed_roles"] = found
    if not all(x == "PASS" for x in found.values()):
        result["reason"] = "Install all 4 validated native role definitions first"
        return result
    try:
        auth = subprocess.run([exe, "login", "status"], capture_output=True,
                              timeout=20, check=False, env=probe_env,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        result["reason"] = "Cannot inspect Codex CLI authentication"
        return result
    if auth.returncode:
        result["reason"] = "Codex CLI not logged in on this machine"
        return result
    with tempfile.TemporaryDirectory(prefix="aka-chef-4agents-") as temp:
        wd = Path(temp).resolve()
        overrides = []
        if role_source:
            staged = wd / "role-profiles"
            staged.mkdir()
            for filename, role in zip(ROLE_FILES, ROLES):
                source = Path(role_source) / (filename + ".toml")
                target = staged / source.name
                target.write_bytes(source.read_bytes())
                overrides += ["-c", "agents." + role + ".config_file=" + json.dumps(str(target))]
            result["role_configuration"] = "TEMPORARY_PER_PROCESS_OVERRIDES"
        else:
            result["role_configuration"] = "EXISTING_HOST_INSTALLATION"
        token = "CHEF-" + uuid.uuid4().hex[:10]
        (wd / "CASE.md").write_text(
            "# Synthetic project - " + token + "\n\n"
            "The dashboard intermittently shows an empty state after sign-in. "
            "No real app or credentials exist. An example utility adds duplicate "
            "event listeners, and a planned webhook requires safe retries. "
            "Do not modify files, invoke external APIs, or claim a live defect was reproduced.",
            encoding="utf-8")
        prompt = (
            "Run a real native multi-agent handoff. Spawn exactly one of EACH "
            "named custom Codex role aka_research, aka_coding, aka_qa, aka_automation, "
            "not generic workers and not role-label-only tasks. "
            "Have aka_research inspect CASE.md and summarize evidence; "
            "aka_coding propose a minimal reversible fix WITHOUT editing files; "
            "aka_qa independently review those findings and classify missing "
            "verification NOT_RUN; aka_automation draft an idempotent safe retry "
            "plan. Wait for all four actual spawned threads. "
            "In your final response report the actual worker/thread IDs. "
            "If native named role selection is unavailable, say BLOCKED "
            "and do not substitute generic agents. No external access.")
        started = time.time()
        command = [exe, "exec", "--json", "--sandbox", "read-only",
                   "--skip-git-repo-check", "-C", str(wd),
                   "-c", "features.multi_agent=true",
                   "-c", "features.unified_exec=false", *overrides, prompt]
        result["invoked"] = True
        # Issue #97: stream every --json event line to disk as it arrives,
        # so a timeout kill keeps the evidence instead of discarding the
        # whole stream. Heartbeats report progress (elapsed time, events
        # seen, blocking stage) while it runs. Both runners stream.
        events_path = (Path(events_file) if events_file is not None
                       else Path(tempfile.gettempdir()) / (
                           "aka-chef-4agents-%s.events.jsonl"
                           % uuid.uuid4().hex[:12]))
        # QA follow-up item 5 (2026-12-01): a mkdir failure used to
        # raise a bare exception out of run(). Like an unopenable
        # events file, it is a FAIL verdict, not a crash — evidence
        # cannot be recorded, so no runtime PASS is possible.
        try:
            events_path.parent.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            return {**result, "status": "FAIL",
                    "reason": "events directory could not be created: %s: %s"
                              % (events_path.parent, exc),
                    "events_file": str(events_path)}
        seen_events = []
        heartbeats = []
        sink_errors = []
        sink_lock = threading.Lock()
        try:
            # Item 4: the path is unique per run (main() adds a uuid
            # suffix); "w" guarantees no stale lines from an earlier
            # run ever mix into this one. Item 5: an unopenable events
            # file is a FAIL, not a silent loss of evidence.
            events_handle = open(events_path, "w", encoding="utf-8")
        except OSError as exc:
            return {**result, "status": "FAIL",
                    "reason": "events file could not be opened: %s: %s"
                              % (events_path, exc),
                    "events_file": str(events_path)}

        def _sink(line, stream):
            if stream != "stdout":
                return
            with sink_lock:
                seen_events.extend(json_lines(line))
                try:
                    events_handle.write(line if line.endswith("\n")
                                        else line + "\n")
                    events_handle.flush()
                except OSError as exc:
                    # Item 5: never silently drop a write failure; record
                    # it for the verdict (the runner's reader thread must
                    # not die on a sink error, so it is recorded, not raised).
                    sink_errors.append(str(exc))

        def _heartbeat(elapsed, out_lines, err_lines):
            record = {"type": "_heartbeat",
                      "elapsed_s": round(elapsed, 1),
                      "events_observed": len(seen_events),
                      "blocking_stage": blocking_stage(
                          list(seen_events)),
                      "at": datetime.now(timezone.utc).isoformat()}
            heartbeats.append(record)
            print(json.dumps(record), file=sys.stderr, flush=True)

        if os.name == "nt":
            try:
                try:
                    from tools.aka_windows_job_runner import JobError, JobTimeout, run_in_job
                except ModuleNotFoundError:
                    from aka_windows_job_runner import JobError, JobTimeout, run_in_job
                proc = run_in_job(command, wd, timeout, env=probe_env,
                                  line_sink=_sink, heartbeat_interval=60.0,
                                  on_heartbeat=_heartbeat)
                events_handle.close()
            except JobTimeout as exc:
                # WP-C: pass WP-B's verification through verbatim. The
                # field is True only when run_in_job confirmed the job
                # empty; a mock/older JobTimeout without the attribute
                # (or a failed verification) reports False, never True.
                events_handle.close()
                verified = bool(getattr(
                    exc, "descendants_verified_terminated", False))
                return partial_timeout_verdict(
                    result, list(seen_events), base, started,
                    events_file=events_path,
                    descendants_verified_terminated=verified,
                    alive_pids=list(getattr(exc, "alive_pids", None) or []),
                    stderr_text=decode_output(
                        getattr(exc, "partial_stderr", b"")),
                    heartbeats=heartbeats,
                    events_write_errors=sink_errors,
                    timeout_note=("Windows Job Object closed; descendants "
                                  "verified terminated" if verified else
                                  "Windows Job Object closed; tree unverified"))
            except (OSError, JobError) as exc:
                events_handle.close()
                return {**result, "status": "FAIL",
                        "reason": "Windows Job Object setup or process launch failed",
                        "failure_type": type(exc).__name__}
        else:
            try:
                try:
                    from tools.chef_dual_engine import (
                        ProcessGroupTimeout, run_in_process_group)
                except ModuleNotFoundError:
                    from chef_dual_engine import (
                        ProcessGroupTimeout, run_in_process_group)
            except ModuleNotFoundError:
                # Both import fallbacks failed. ModuleNotFoundError is NOT
                # an OSError, and ProcessGroupTimeout would be unbound in
                # the except clause below, so the import gets its own try:
                # a double failure returns FAIL here instead of escaping
                # run() (or surfacing as UnboundLocalError).
                events_handle.close()
                return {**result, "status": "FAIL", "reason": "Codex failed to start"}
            try:
                proc = run_in_process_group(
                    command, wd, timeout, env=probe_env,
                    line_sink=_sink, heartbeat_interval=60.0,
                    on_heartbeat=_heartbeat)
            except ProcessGroupTimeout as exc:
                # WP-C: the process group was SIGKILLed; report whether
                # the group was actually observed empty. The tree is
                # "unverified" only when that verification failed.
                # Issue #97: keep everything observed before the kill.
                events_handle.close()
                return partial_timeout_verdict(
                    result, list(seen_events), base, started,
                    events_file=events_path,
                    descendants_verified_terminated=(
                        exc.descendants_verified_terminated),
                    alive_pids=exc.alive_pids,
                    stderr_text=decode_output(exc.partial_stderr),
                    heartbeats=heartbeats,
                    events_write_errors=sink_errors)
            except OSError:
                events_handle.close()
                return {**result, "status": "FAIL", "reason": "Codex failed to start"}
            events_handle.close()
        events = json_lines(proc.stdout)
        root_thread = next((x.get("thread_id") for x in events
                            if x.get("type") == "thread.started"), None)
        completed = any(x.get("type") == "turn.completed" for x in events)
        assessment = evaluate(events, base, started, root_thread,
                              proc.returncode, completed)
        if proc.returncode != 0:
            assessment["status"] = "FAIL"
            assessment["failure_category"] = failure_category(proc.stderr)
            assessment["reason"] = "Codex CLI exited unsuccessfully; no runtime PASS is possible"
        final = {**result, **assessment, "invoked": True,
                 "root_thread_id": root_thread, "exit_code": proc.returncode,
                 "agent_completion_observed": completed,
                 "privacy": "No raw rollout or authentication contents copied into report"}
        if sink_errors:
            final["events_write_errors"] = {
                "count": len(sink_errors), "first": sink_errors[0]}
        return final


def main(argv=None):
    parser = argparse.ArgumentParser(description="Strict 4-native-Agent Codex E2E")
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--role-source", type=Path, help="stage validated public role TOMLs in a temporary workspace; no host install")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args(argv)
    if not 30 <= args.timeout <= 1800:
        parser.error("--timeout outside allowed 30..1800 seconds")
    events_path = None
    if args.out:
        # Item 4: a fresh uuid suffix per run, so two runs with the same
        # --out never share (or append into) one events file.
        events_path = args.out.parent / (
            args.out.stem + "-" + uuid.uuid4().hex[:8] + ".events.jsonl")
    result = run(args.timeout, args.codex_bin, args.codex_home, args.role_source,
                 events_file=events_path)
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    print(rendered, end="")
    if args.out:
        # Same QA item 5 class as run()'s events mkdir: an uncreatable
        # output directory must not crash the verdict out of main()
        # with a bare traceback. The verdict is already on stdout; a
        # failed file write is a warning, not a lost result.
        try:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(rendered, encoding="utf-8")
        except OSError as exc:
            print("warning: verdict file could not be written: %s: %s"
                  % (args.out, exc), file=sys.stderr)
    return 0 if result["status"] == "PASS" else 2 if result["status"] in (
        "NOT_RUN", "INCONCLUSIVE") else 1


if __name__ == "__main__":
    raise SystemExit(main())
