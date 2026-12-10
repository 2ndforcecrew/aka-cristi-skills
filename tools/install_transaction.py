"""Consent-first local GUI transaction. No downloads, dependencies or live calls.

Journals contain private local configuration backups. Never publish a journal.
Rollback refuses if managed paths changed after installation. It cannot lock out
other programs editing configuration concurrently; close other installers first.
"""
import base64
import difflib
import hashlib
import json
import itertools
import os
import re
import stat
import tempfile
from contextlib import contextmanager
import uuid
from pathlib import Path

from aka_skills import __version__
from tools import chef_global_rules, codex_subagents, skill_installer

SKILLS = ("chef-orchestrator", "verified-change-loop", "feature-journey-map", "skill-evaluation-gate")
MAX_BYTES = 32 * 1024 * 1024
MAX_FILES = 2000


class TransactionError(ValueError):
    pass


class Cancelled(Exception):
    pass


def _safe(path):
    p = Path(path).expanduser().absolute()
    for parent in (p, *p.parents):
        if parent.is_symlink() or (hasattr(parent, "is_junction") and parent.is_junction()):
            raise TransactionError("Linked filesystem paths are not supported")
        if parent.exists():
            info = parent.lstat()
            if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
                raise TransactionError("Linked filesystem paths are not supported")
    return p


def _roots(home, skills):
    home, skills = _safe(home), _safe(skills)
    if home == skills or home in skills.parents or skills in home.parents:
        raise TransactionError("Codex and Skills roots must be separate directories")
    return {"home": home, "skills": skills}


def _scopes(roots):
    names = roots.get("names", SKILLS)
    return [roots["home"] / "AGENTS.md", roots["home"] / ".aka-chef-backups",
            roots["home"] / ".aka-chef-subagents",
            *(roots["home"] / "agents" / (x + ".toml") for x in codex_subagents.ROLE_NAMES),
            roots["skills"] / skill_installer.STATE,
            *(roots["skills"] / x for x in names)]


def _config_stage_parents(roots):
    home = roots["home"]
    return ((home, ".aka-chef-rule-stage-"), (home / "agents", ".aka-chef-role-stage-"))


def _is_config_stage(path, roots):
    return any(path.parent == parent and re.fullmatch(re.escape(prefix) + r"[a-z0-9_]{8}", path.name)
               for parent, prefix in _config_stage_parents(roots))


def _key(path, roots):
    for name in ("home", "skills"):
        root = roots[name]
        if path.is_relative_to(root):
            return name + "/" + path.relative_to(root).as_posix()
    raise TransactionError("Unexpected transaction path")


def _snapshot_entry(path, _scope_root=None):
    """Snapshot one path (bytes + mode, or a directory marker).

    When _scope_root is given, it is the absolute scope directory this
    entry was found under, already fully verified by _snapshot(). On
    POSIX the entry is then checked with a single lstat instead of the
    full _safe() parent walk: rglob never descends into symlinked
    directories (verified on CPython 3.12; a symlinked directory is
    yielded as its own entry), so any link on the path from the scope
    root to the entry is either the entry itself or an intermediate
    directory yielded as its own entry -- both are caught by the
    entry's own lstat, raising the same TransactionError for the same
    conditions. lstat == stat for non-links, so mode/size/bytes are
    identical, and a vanished entry still returns (None, 0). Windows
    keeps the full _safe() walk (junction semantics under rglob are
    not verified on this box). Any path outside the scope root falls
    back to _safe(). Only redundant syscalls are removed; the check
    itself is unchanged.
    """
    if _scope_root is None or os.name == "nt":
        _safe(path)
        try:
            info = path.stat()
        except FileNotFoundError:
            return None, 0
    else:
        text = os.fspath(path)
        root_text = os.fspath(_scope_root)
        if root_text == os.sep or (text != root_text
                                   and not text.startswith(root_text + os.sep)):
            _safe(path)
            try:
                info = path.stat()
            except FileNotFoundError:
                return None, 0
        else:
            try:
                info = path.lstat()
            except FileNotFoundError:
                return None, 0
            if stat.S_ISLNK(info.st_mode) or getattr(
                    info, "st_file_attributes", 0) & 0x400:
                raise TransactionError(
                    "Linked filesystem paths are not supported")
    mode = stat.S_IMODE(info.st_mode)
    if stat.S_ISDIR(info.st_mode):
        return {"directory": True, "mode": mode}, 0
    if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_BYTES:
        raise TransactionError("Unsupported or oversized configuration file")
    with path.open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise TransactionError("Oversized configuration file")
    return {"data": base64.b64encode(data).decode("ascii"), "mode": mode}, len(data)


def _snapshot(roots):
    files = {}
    total = 0
    # S2 (perf): the journal key for an entry is computed from its
    # root by string slicing instead of _key()'s is_relative_to /
    # relative_to loop -- exact for absolute normalized paths (roots
    # are absolute via _safe(), entries come from rglob under them).
    # Anything without a matching root falls back to _key(),
    # preserving its TransactionError for unexpected paths.
    root_texts = {name: os.fspath(roots[name]) for name in ("home", "skills")}

    def _fast_key(path):
        text = os.fspath(path)
        for name in ("home", "skills"):
            root = root_texts[name]
            if text == root:
                return name + "/."
            if root != os.sep and text.startswith(root + os.sep):
                return name + text[len(root):].replace(os.sep, "/")
        return _key(path, roots)

    stages = (path for parent, prefix in _config_stage_parents(roots)
              for path in _safe(parent).glob(prefix + "*") if _is_config_stage(path, roots))
    for scope in itertools.chain(_scopes(roots), stages):
        _safe(scope)
        if not scope.exists():
            continue
        paths = itertools.chain((scope,), scope.rglob("*") if scope.is_dir() else ())
        for path in paths:
            entry, size = _snapshot_entry(path, _scope_root=scope)
            total += size
            if total > MAX_BYTES or len(files) >= MAX_FILES:
                raise TransactionError("Configuration backup exceeds safe size limits")
            if entry is None:
                raise TransactionError("Configuration disappeared during snapshot")
            if path == scope and _is_config_stage(path, roots) and entry.get("directory"):
                raise TransactionError("Configuration staging path is not a file")
            files[_fast_key(path)] = entry
    return files


def _fingerprint(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def _skill_source(source, name):
    return source / "skills" / name


def _names(names):
    from tools.quick_install import SKILLS as FULL_SKILLS
    names = tuple(names)
    if not names or len(set(names)) != len(names) or not set(names) <= set(FULL_SKILLS):
        raise TransactionError("Invalid managed skill scope")
    return names


def _source_fingerprint(source, names=SKILLS):
    paths = [source / "templates" / "AGENTS.global.md",
             *(source / "agents" / (x + ".toml") for x in codex_subagents.ROLE_NAMES)]
    for name in names:
        folder = _skill_source(source, name)
        if not (folder / "SKILL.md").is_file():
            raise TransactionError("Missing skill source")
        paths.extend(sorted(folder.rglob("*")))
    h = hashlib.sha256()
    for path in paths:
        _safe(path)
        if path.is_dir():
            continue
        if not path.is_file():
            raise TransactionError("Local source is incomplete; obtain a complete verified release")
        h.update(path.relative_to(source).as_posix().encode() + b"\0" + path.read_bytes())
    return h.hexdigest()


def preview(source, home, skills, names=SKILLS):
    source = _safe(source)
    roots = _roots(home, skills)
    template = source / "templates" / "AGENTS.global.md"
    roots["names"] = _names(names)
    source_hash = _source_fingerprint(source, roots["names"])
    global_plan = chef_global_rules.plan("install", template, roots["home"])
    role_plans = [codex_subagents.plan(x, roots["home"], source / "agents")
                  for x in codex_subagents.ROLE_NAMES]
    skill_plans = [skill_installer.inspect(_skill_source(source, x), "directory", roots["skills"])
                   for x in roots["names"]]
    if global_plan["state"] == "conflict_modified" or any(
            str(p.get("action", "")).lower().startswith("conflict")
            for p in role_plans + skill_plans):
        raise TransactionError("Existing edited or unmanaged configuration conflicts; nothing was changed")
    old = chef_global_rules.read_old(roots["home"] / "AGENTS.md")
    block = chef_global_rules.managed_block(template)
    new = old if global_plan["state"] == "already_installed" else (
        chef_global_rules.append_block(old, block))
    diff = "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True),
                                     fromfile="AGENTS.md before", tofile="AGENTS.md after"))
    return {"source": str(source), "home": str(roots["home"]), "skills": str(roots["skills"]),
            "fingerprint": _fingerprint(_snapshot(roots)), "source_fingerprint": source_hash,
            "names": list(roots["names"]),
            "rules_diff": diff or "No AGENTS.md change required.\n", "rules_after": new,
            "additions": role_plans + skill_plans, "activation": "NOT_RUN"}


def _sync_directory(path):
    if os.name != "nt":
        fd = os.open(path, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def _save(path, value):
    _safe(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp = tempfile.mkstemp(prefix=".journal-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(value, f, indent=2, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, path)
        _sync_directory(path.parent)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def _restore_steps(roots, before, after):
    allowed_scopes = _scopes(roots)
    resolved = {}
    for key in sorted(set(before) | set(after)):
        label, relative = key.split("/", 1)
        if (label not in ("home", "skills") or "\\" in relative or ":" in relative
                or any(part in ("", ".", "..") for part in relative.split("/"))):
            raise TransactionError("Invalid rollback path")
        path = _safe(roots[label] / relative)
        in_managed_scope = any(path == scope or scope in path.parents for scope in allowed_scopes)
        if not in_managed_scope and not _is_config_stage(path, roots):
            raise TransactionError("Unexpected rollback path")
        if not in_managed_scope and any(snapshot.get(key, {}).get("directory") for snapshot in (before, after)):
            raise TransactionError("Configuration staging path is not a file")
        resolved[key] = (path, roots[label])
    for snapshot in (before, after):
        if any(not isinstance(entry, dict) or type(entry.get("mode")) is not int
               or not 0 <= entry["mode"] <= 0o7777 for entry in snapshot.values()):
            raise TransactionError("Invalid rollback entry")
    decoded = {}
    for key, entry in before.items():
        if key in after and bool(entry.get("directory")) != bool(after[key].get("directory")):
            raise TransactionError("Rollback refuses changes of file type")
        if not entry.get("directory"):
            decoded[key] = base64.b64decode(entry["data"], validate=True)
    removed = sorted(after.keys() - before.keys(),
                     key=lambda key: (bool(after[key].get("directory")), -key.count("/"), key))
    restored = sorted((key for key in before if before[key] != after.get(key)),
                      key=lambda key: (not before[key].get("directory"), key.count("/"), key))
    return [(key, *resolved[key], before.get(key), decoded.get(key)) for key in removed + restored]


def _restore_step(path, stage, previous, entry, data):
    if _snapshot_entry(path)[0] != previous:
        raise TransactionError("Configuration changed during rollback")
    if entry is None:
        if previous.get("directory"):
            path.rmdir()
        else:
            path.unlink()
    elif entry.get("directory"):
        path.mkdir(exist_ok=True)
        os.chmod(path, entry["mode"])
    else:
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(_safe(stage), flags, 0o600)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.chmod(stage, entry["mode"])
                os.fsync(handle.fileno())
            if _snapshot_entry(path)[0] != previous:
                raise TransactionError("Configuration changed during rollback")
            os.replace(_safe(stage), path)
            _sync_directory(stage.parent)
        finally:
            _remove_restore_stage(stage)
    _sync_directory(path.parent)
    if _snapshot_entry(path)[0] != entry:
        raise TransactionError("Rollback operation failed verification")


def _remove_restore_stage(stage):
    stage = _safe(stage)
    if stage.exists():
        if os.name == "nt":
            stage.chmod(stat.S_IREAD | stat.S_IWRITE)
        stage.unlink()


def _restore(roots, record, journal):
    before, after = record["before"], record["after"]
    steps = _restore_steps(roots, before, after)
    progress = _safe(journal.with_name("restore.json"))
    if not re.fullmatch(r"[a-f0-9]{32}", journal.parent.name):
        raise TransactionError("Invalid rollback journal identity")
    stage_name = ".aka-chef-restore-" + journal.parent.name
    index = 0
    if record["status"] == "RECOVERING" and progress.exists():
        index = json.loads(progress.read_text(encoding="utf-8"))["next"]
    if type(index) is not int or not 0 <= index <= len(steps):
        raise TransactionError("Invalid rollback checkpoint")
    expected = dict(after)

    def advance(step):
        key, _, _, entry, _ = step
        if entry is None:
            expected.pop(key)
        else:
            expected[key] = entry

    for step in steps[:index]:
        advance(step)
    current = _snapshot(roots)
    if current != expected:
        if record["status"] != "RECOVERING" or index == len(steps):
            raise TransactionError("Rollback blocked: configuration differs from the saved checkpoint")
        # A process can exit after one atomic change and before saving its index.
        advance(steps[index])
        if current != expected:
            raise TransactionError("Rollback blocked: configuration differs from the saved checkpoint")
        index += 1
        _save(progress, {"next": index})
    for root in (roots["home"], roots["skills"]):
        stage = _safe(root / stage_name)
        if not stage.exists():
            continue
        next_step = steps[index] if index < len(steps) else None
        if (record["status"] != "RECOVERING" or next_step is None or next_step[2] != root
                or next_step[4] is None or not stage.is_file()):
            raise TransactionError("Unexpected rollback staging file")
        data = next_step[4]
        with stage.open("rb") as handle:
            if not data.startswith(handle.read(len(data) + 1)):
                raise TransactionError("Rollback staging file changed")
        _remove_restore_stage(stage)
        _sync_directory(root)
    if record["status"] != "RECOVERING":
        if record["status"] == "FILES_VERIFIED" and "release" in record:
            record["release_verified"] = True
        record["status"] = "RECOVERING"
        _save(journal, record)
        _save(progress, {"next": index})
    for offset, step in enumerate(steps[index:], start=index + 1):
        key, path, root, entry, data = step
        _restore_step(path, root / stage_name, expected.get(key), entry, data)
        advance(step)
        _save(progress, {"next": offset})
    if _snapshot(roots) != before:
        raise TransactionError("Recovery verification failed")


def _bytes(entry):
    return base64.b64decode(entry["data"], validate=True)


def _expect_file(expected, after, key, data):
    actual = after.get(key)
    if not isinstance(actual, dict) or actual.get("directory") or _bytes(actual) != data:
        raise TransactionError("Step output differs from expected contents")
    expected[key] = {"data": base64.b64encode(data).decode("ascii"), "mode": actual["mode"]}


def _expect_dir(expected, after, key):
    if key not in expected:
        if not after.get(key, {}).get("directory"):
            raise TransactionError("Expected managed directory missing")
        expected[key] = after[key]


def _guard_step(before, after, kind, name, result, source, plan, roots):
    """Allow only this operation's known outputs; unrelated edits block recovery."""
    if not result.get("applied"):
        if before != after:
            raise TransactionError("Unexpected concurrent configuration changes")
        return
    expected = dict(before)
    if kind == "rules":
        _expect_file(expected, after, "home/AGENTS.md", plan["rules_after"].encode("utf-8"))
        if "home/.aka-chef-backups" in after:
            _expect_dir(expected, after, "home/.aka-chef-backups")
        if result.get("backup"):
            key = _key(Path(result["backup"]), roots)
            if not key.startswith("home/.aka-chef-backups/AGENTS-"):
                raise TransactionError("Unexpected backup location")
            _expect_dir(expected, after, "home/.aka-chef-backups")
            _expect_file(expected, after, key, _bytes(before["home/AGENTS.md"]))
    elif kind == "skill":
        prefix = "skills/" + name
        old_tree = {key: value for key, value in before.items() if key == prefix or key.startswith(prefix + "/")}
        for key in old_tree:
            expected.pop(key)
        src = _skill_source(source, name)
        _expect_dir(expected, after, prefix)
        for path in src.rglob("*"):
            key = prefix + "/" + path.relative_to(src).as_posix()
            if path.is_dir():
                _expect_dir(expected, after, key)
            else:
                _expect_file(expected, after, key, path.read_bytes())
        state_dir = "skills/" + skill_installer.STATE
        _expect_dir(expected, after, state_dir)
        _expect_dir(expected, after, state_dir + "/backups")
        state_key = state_dir + "/state.json"
        state = json.loads(_bytes(before[state_key])) if state_key in before else {"version": 1, "installed": {}}
        backup = result.get("backup")
        if backup:
            if not re.fullmatch(re.escape(name) + r"-[a-f0-9]{32}", backup):
                raise TransactionError("Unexpected backup name")
            for key, entry in old_tree.items():
                backup_key = state_dir + "/backups/" + backup + key[len(prefix):]
                if entry.get("directory"):
                    _expect_dir(expected, after, backup_key)
                else:
                    _expect_file(expected, after, backup_key, _bytes(entry))
        state["installed"][name] = {"sha256": result["sha256"], "backup": backup}
        if json.loads(_bytes(after[state_key])) != state:
            raise TransactionError("Unexpected installer state change")
        _expect_file(expected, after, state_key, _bytes(after[state_key]))
    else:
        target = "home/agents/" + name + ".toml"
        raw = codex_subagents.source_for(name, source / "agents")
        _expect_file(expected, after, target, raw.replace("\n", os.linesep).encode("utf-8"))
        state_dir = "home/" + codex_subagents.STATE
        _expect_dir(expected, after, state_dir)
        state_key = state_dir + "/state.json"
        state = json.loads(_bytes(before[state_key])) if state_key in before else {"version": 1, "installed": {}}
        state["installed"][name] = codex_subagents.digest(raw)
        if json.loads(_bytes(after[state_key])) != state:
            raise TransactionError("Unexpected role state change")
        _expect_file(expected, after, state_key, _bytes(after[state_key]))
        if result.get("backup"):
            key = _key(Path(result["backup"]), roots)
            if not re.fullmatch(re.escape(state_dir + "/" + name + "-") + r"[a-f0-9]{32}\.toml", key):
                raise TransactionError("Unexpected role backup")
            _expect_file(expected, after, key, _bytes(before[target]))
    if expected != after:
        raise TransactionError("Unrecognized concurrent change; rollback requires manual review")


def _skill_intent(roots, checkpoint, name, source, stage, backup, sha256):
    """Capture only installer-owned staging paths, before any publication."""
    state = "skills/" + skill_installer.STATE
    stage_key = _key(stage, roots)
    if not re.fullmatch(re.escape(state) + r"/stage-[a-z0-9_]{8}", stage_key):
        raise TransactionError("Unexpected skill staging directory")
    target = "skills/" + name
    backup_key = None if backup is None else _key(backup, roots)
    if (backup_key is not None) != (target in checkpoint):
        raise TransactionError("Skill backup differs from the checkpoint")
    if backup_key is not None and not re.fullmatch(
            re.escape(state + "/backups/" + name) + r"-[a-f0-9]{32}", backup_key):
        raise TransactionError("Unexpected skill backup")

    staged_key = stage_key + "/" + name
    staged_state = stage_key + "/prepared-state.json"
    state_key = state + "/state.json"
    observed = _snapshot(roots)
    if backup_key is not None and backup_key in observed:
        raise TransactionError("Skill backup already exists")
    layout = {}
    for path in itertools.chain((source,), source.rglob("*")):
        relative = path.relative_to(source).as_posix()
        key = staged_key if relative == "." else staged_key + "/" + relative
        entry, _ = _snapshot_entry(path)
        if entry is None or observed.get(key) != entry:
            raise TransactionError("Staged skill differs from the source")
        layout[key] = entry
    digest = hashlib.sha256()
    files = [(key[len(staged_key) + 1:], entry) for key, entry in layout.items()
             if not entry.get("directory")]
    # Match the installer's sorted, top-down walk (files before subdirectories).
    for relative, entry in sorted(files, key=lambda item: (
            item[0].split("/")[:-1], item[0].split("/")[-1])):
        digest.update(relative.encode() + b"\0" + hashlib.sha256(_bytes(entry)).digest())
    if digest.hexdigest() != sha256:
        raise TransactionError("Staged skill differs from the preview")
    expected_state = (json.loads(_bytes(checkpoint[state_key])) if state_key in checkpoint
                      else {"version": 1, "installed": {}})
    expected_state["installed"][name] = {
        "sha256": sha256, "backup": backup.name if backup is not None else None,
    }
    state_bytes = (json.dumps(expected_state, indent=2, sort_keys=True) + "\n")
    if _bytes(observed[staged_state]) != state_bytes.replace("\n", os.linesep).encode("utf-8"):
        raise TransactionError("Staged installer state differs from the preview")

    added = {}
    for key in (state, state + "/backups", stage_key):
        _expect_dir(added, observed, key)
        if key in checkpoint:
            del added[key]
    added.update(layout)
    added[staged_state] = observed[staged_state]
    if checkpoint.keys() & added.keys() or {**checkpoint, **added} != observed:
        raise TransactionError("Configuration changed while staging a skill")
    return {"checkpoint": _fingerprint(checkpoint), "added": added, "stage": stage_key,
            "target": target, "staged": staged_key, "staged_state": staged_state,
            "state": state_key, "backup": backup_key}


def _skill_intent_states(checkpoint, intent):
    """Yield exact snapshots for the sequence of atomic moves and cleanup."""
    if intent["checkpoint"] != _fingerprint(checkpoint) or checkpoint.keys() & intent["added"].keys():
        raise TransactionError("Skill intent does not match its checkpoint")
    expected = {**checkpoint, **intent["added"]}
    yield "initial", checkpoint

    def move_tree(source, destination):
        for key in tuple(expected):
            if key == source or key.startswith(source + "/"):
                expected[destination + key[len(source):]] = expected.pop(key)

    if intent["backup"] is not None:
        yield "backup", dict(expected)
        move_tree(intent["target"], intent["backup"])
    yield "publish", dict(expected)
    move_tree(intent["staged"], intent["target"])
    yield "state", dict(expected)
    expected[intent["state"]] = expected.pop(intent["staged_state"])
    yield "cleanup", dict(expected)
    expected.pop(intent["stage"])
    yield "committed", expected


def _file_intent(roots, checkpoint, kind, name, source, plan, stage, backup, auxiliary):
    """Bind a rules or role operation to its exact staging and target files."""
    rules = kind == "rules"
    folder = "home/.aka-chef-backups" if rules else "home/" + codex_subagents.STATE
    staged = _key(stage, roots)
    stage_prefix = "home/.aka-chef-rule-stage-" if rules else "home/agents/.aka-chef-role-stage-"
    if not re.fullmatch(re.escape(stage_prefix) + r"[a-z0-9_]{8}", staged):
        raise TransactionError("Unexpected configuration staging file")
    extra = None if auxiliary is None else _key(auxiliary, roots)
    extra_prefix = folder + ("/original-stage-" if rules else "/roles-stage-")
    if extra is not None and not re.fullmatch(re.escape(extra_prefix) + r"[a-z0-9_]{8}", extra):
        raise TransactionError("Unexpected auxiliary configuration staging file")
    target = "home/AGENTS.md" if rules else "home/agents/" + name + ".toml"
    backup_key = None if backup is None else _key(backup, roots)
    if (backup_key is not None) != (target in checkpoint):
        raise TransactionError("Configuration backup differs from checkpoint")
    if (rules and (backup_key is None) != (extra is None)) or (not rules and extra is None):
        raise TransactionError("Publication staging is incomplete")
    pattern = (r"AGENTS-\d{8}T\d{6}-[a-f0-9]{8}\.md" if rules
               else re.escape(name) + r"-[a-f0-9]{32}\.toml")
    if backup_key is not None and (backup_key in checkpoint or not re.fullmatch(
            re.escape(folder + "/") + pattern, backup_key)):
        raise TransactionError("Unexpected configuration backup")
    observed = _snapshot(roots)
    added = {}
    if folder not in checkpoint:
        _expect_dir(added, observed, folder)
    moves = []
    if backup_key is not None:
        backup_source = extra if rules else target
        if rules:
            _expect_file(added, observed, backup_source, _bytes(checkpoint[target]))
            if added[backup_source] != checkpoint[target]:
                raise TransactionError("Staged rules backup differs from the original")
        moves.append((backup_source, backup_key))
    moves.append((staged, target))
    if rules:
        _expect_file(added, observed, staged, plan["rules_after"].encode("utf-8"))
    else:
        raw = codex_subagents.source_for(name, source / "agents")
        role_hash = codex_subagents.digest(raw)
        planned = next(item for item in plan["additions"] if item.get("role") == name)
        if role_hash != planned["expected_sha256"]:
            raise TransactionError("Role source differs from the preview")
        _expect_file(added, observed, staged, raw.replace("\n", os.linesep).encode("utf-8"))
        state_key = folder + "/state.json"
        state = (json.loads(_bytes(checkpoint[state_key])) if state_key in checkpoint
                 else {"version": 1, "installed": {}})
        state["installed"][name] = role_hash
        state_bytes = json.dumps(state, sort_keys=True, indent=2).replace("\n", os.linesep)
        _expect_file(added, observed, extra, state_bytes.encode("utf-8"))
        moves.append((extra, state_key))
    if checkpoint.keys() & added.keys() or {**checkpoint, **added} != observed:
        raise TransactionError("Configuration changed while staging publication")
    return {"checkpoint": _fingerprint(checkpoint), "added": added, "moves": moves}


def _file_intent_states(checkpoint, intent):
    if intent["checkpoint"] != _fingerprint(checkpoint) or checkpoint.keys() & intent["added"].keys():
        raise TransactionError("Configuration intent does not match its checkpoint")
    expected = {**checkpoint, **intent["added"]}
    yield "initial", checkpoint
    for index, (src, dest) in enumerate(intent["moves"]):
        yield index, dict(expected)
        expected[dest] = expected.pop(src)
    yield "committed", expected


def _pending_intent(record):
    fields = [key for key in ("skill_intent", "file_intent") if key in record]
    if len(fields) > 1:
        raise TransactionError("Multiple pending publication intents")
    return fields[0] if fields else None


def _intent_states(field, checkpoint, intent):
    states = _skill_intent_states if field == "skill_intent" else _file_intent_states
    return dict(states(checkpoint, intent))


def _reconcile_publish_intent(roots, record, journal):
    field = _pending_intent(record)
    if field is None:
        return
    observed = _snapshot(roots)
    for expected in _intent_states(field, record["after"], record[field]).values():
        if observed == expected:
            # Use the journal's prediction, never adopt an arbitrary disk state.
            _restore_steps(roots, record["before"], expected)
            reconciled = {**record, "after": expected}
            del reconciled[field]
            _save(journal, reconciled)
            record.update(reconciled)
            del record[field]
            return
    raise TransactionError("Unrecognized interrupted publication; recovery refused")


def _install_locked(plan, consent=False, cancel=None, progress=None, release=None):
    if not consent:
        raise TransactionError("Explicit consent is required")
    current = preview(plan["source"], plan["home"], plan["skills"], plan.get("names", SKILLS))
    if current["fingerprint"] != plan["fingerprint"] or current["source_fingerprint"] != plan["source_fingerprint"]:
        raise TransactionError("Source or configuration changed since preview; preview again")
    roots = _roots(plan["home"], plan["skills"])
    roots["names"] = _names(current["names"])
    before = _snapshot(roots)
    journal = roots["home"] / ".aka-chef-gui" / uuid.uuid4().hex / "journal.json"
    record = {"version": 1, "home": str(roots["home"]), "skills": str(roots["skills"]),
              "before": before, "after": before, "status": "INSTALLING", "names": list(roots["names"])}
    if release is not None:
        record["release"] = dict(release)
    def emit(event):
        if progress:
            progress(event)
    def checkpoint():
        if cancel is not None and cancel.is_set():
            raise Cancelled()
    _save(journal, record)
    source = Path(plan["source"])
    known_after = before
    def commit_step(kind, name, result):
        nonlocal known_after
        observed = _snapshot(roots)
        field = _pending_intent(record)
        if field is not None:
            expected = _intent_states(field, known_after, record[field])
            if observed != expected["committed"]:
                raise TransactionError("Publication differs from the journal")
        _guard_step(known_after, observed, kind, name, result, source, current, roots)
        updated = {**record, "after": observed}
        if field is not None:
            del updated[field]
        _save(journal, updated)
        known_after = observed
        record.update(updated)
        if field is not None:
            del record[field]
    skill_hashes = {item["name"]: item["sha256"] for item in current["additions"] if "sha256" in item}
    def prepare_publish(kind, name, stage, backup, auxiliary=None):
        if kind == "skill":
            field = "skill_intent"
            intent = _skill_intent(roots, known_after, name, _skill_source(source, name),
                                   stage, backup, skill_hashes[name])
        else:
            field = "file_intent"
            intent = _file_intent(roots, known_after, kind, name, source, current,
                                  stage, backup, auxiliary)
        states = _intent_states(field, known_after, intent)
        updated = {**record, field: intent}
        _save(journal, updated)
        record.update(updated)
        def validate(step):
            if _snapshot(roots) != states[step]:
                raise TransactionError("Configuration changed before publication")
        return validate
    try:
        checkpoint()
        result = chef_global_rules.apply("install", source / "templates" / "AGENTS.global.md",
                                        roots["home"], confirmed=True,
                                        prepare=lambda stage, backup, extra: prepare_publish(
                                            "rules", "", stage, backup, extra))
        commit_step("rules", "", result)
        emit("rules_installed")
        for name in roots["names"]:
            checkpoint()
            result = skill_installer.install(_skill_source(source, name),
                                             "directory", roots["skills"], apply=True,
                                             prepare=lambda stage, backup: prepare_publish("skill", name, stage, backup))
            commit_step("skill", name, result)
            emit("skill_installed:" + name)
        for name in codex_subagents.ROLE_NAMES:
            checkpoint()
            result = codex_subagents.install(
                name, roots["home"], source / "agents", apply=True,
                prepare=lambda stage, backup, extra: prepare_publish("role", name, stage, backup, extra))
            commit_step("role", name, result)
            emit("role_installed:" + name)
        checkpoint()
        if chef_global_rules.plan("verify", Path(plan["source"]) / "templates" / "AGENTS.global.md",
                                  roots["home"])["state"] != "PASS":
            raise TransactionError("Global rules verification failed")
        for name in roots["names"]:
            skill_installer.verify(name, "directory", roots["skills"])
        for name in codex_subagents.ROLE_NAMES:
            if codex_subagents.verify(name, roots["home"], Path(plan["source"]) / "agents")["integrity"] != "PASS":
                raise TransactionError("Role verification failed")
        if _snapshot(roots) != known_after:
            raise TransactionError("Configuration changed during verification")
        record["after"] = known_after
        record["status"] = "FILES_VERIFIED"
        if release is not None:
            record["release_verified"] = True
        _save(journal, record)
        emit("files_verified_activation_not_run")
        return {"status": record["status"], "activation": "NOT_RUN", "journal": str(journal)}
    except Exception as exc:
        record["after"] = known_after
        record["status"] = "ROLLBACK_REQUIRED"
        _save(journal, record)
        try:
            _reconcile_publish_intent(roots, record, journal)
            _restore(roots, record, journal)
        except (ValueError, OSError):
            emit("blocked_rollback_required")
            return {"status": "BLOCKED_ROLLBACK_REQUIRED", "activation": "NOT_RUN",
                    "journal": str(journal), "error_type": type(exc).__name__}
        record["status"] = "CANCELLED_ROLLED_BACK" if isinstance(exc, Cancelled) else "FAILED_ROLLED_BACK"
        _save(journal, record)
        emit(record["status"].lower())
        return {"status": record["status"], "activation": "NOT_RUN", "journal": str(journal),
                "error_type": type(exc).__name__}


def _rollback_target(journal):
    journal = _safe(journal)
    record = json.loads(journal.read_text(encoding="utf-8"))
    if record.get("version") != 1 or record.get("status") != "FILES_VERIFIED":
        raise TransactionError("Journal is not a completed, reversible installation")
    roots = _roots(record["home"], record["skills"])
    roots["names"] = _names(record.get("names", SKILLS))
    if journal.parent.parent != roots["home"] / ".aka-chef-gui" or journal.name != "journal.json":
        raise TransactionError("Unexpected journal location")
    return journal, record, roots


def rollback_preview(journal):
    journal, record, roots = _rollback_target(journal)
    if pending(roots["home"]):
        raise TransactionError("Recover the pending installation before uninstalling")
    if _snapshot(roots) != record["after"]:
        raise TransactionError("Installed configuration differs from the receipt")
    steps = _restore_steps(roots, record["before"], record["after"])
    return {"status": "UNINSTALL_PREVIEW", "journal": str(journal),
            "skill_scope": list(roots["names"]), "changed_paths": len(steps),
            "codex_home": str(roots["home"]), "skills_root": str(roots["skills"]), "activation": "NOT_RUN"}


def _rollback_locked(journal, consent=False):
    if not consent:
        raise TransactionError("Explicit rollback consent is required")
    journal, record, roots = _rollback_target(journal)
    if pending(roots["home"]):
        raise TransactionError("Recover the pending installation before uninstalling")
    _restore(roots, record, journal)
    record["status"] = "ROLLED_BACK"
    _save(journal, record)
    return {"status": "ROLLED_BACK", "activation": "NOT_RUN", "journal": str(journal)}


class InstallerBusy(TransactionError):
    pass


@contextmanager
def installation_lock(home):
    """OS-held lock released on process exit; never unlink the lock file."""
    folder = _safe(Path(home) / ".aka-chef-gui")
    folder.mkdir(parents=True, exist_ok=True)
    path = _safe(folder / "install.lock")
    flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags, 0o600)
    locked = False
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise TransactionError("Invalid installer lock")
        if os.name == "nt":
            import msvcrt
            if os.fstat(fd).st_size == 0:
                os.write(fd, b"0")
            os.lseek(fd, 0, os.SEEK_SET)
            try:
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            except OSError as exc:
                raise InstallerBusy("Another installer is active") from exc
        else:
            import fcntl
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise InstallerBusy("Another installer is active") from exc
        locked = True
        yield
    finally:
        try:
            if locked:
                if os.name == "nt":
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def pending(home):
    """Read-only discovery of interrupted local transactions."""
    folder = _safe(Path(home) / ".aka-chef-gui")
    if not folder.is_dir():
        return []
    found = []
    for entry in sorted(folder.iterdir()):
        if not re.fullmatch(r"[a-f0-9]{32}", entry.name):
            continue
        journal = _safe(entry / "journal.json")
        if not journal.is_file():
            continue
        record = json.loads(journal.read_text(encoding="utf-8"))
        if record.get("status") in ("INSTALLING", "ROLLBACK_REQUIRED", "RECOVERING"):
            found.append(str(journal))
    return found


def _recover_locked(journal, consent=False):
    """Recover a known interrupted state while no installer is running.

    Unknown or externally modified state still requires manual review.
    """
    if not consent:
        raise TransactionError("Close other installers and explicitly authorize recovery")
    journal = _safe(journal)
    record = json.loads(journal.read_text(encoding="utf-8"))
    if record.get("version") != 1 or record.get("status") not in ("INSTALLING", "ROLLBACK_REQUIRED", "RECOVERING"):
        raise TransactionError("Not a pending installation")
    roots = _roots(record["home"], record["skills"])
    roots["names"] = _names(record.get("names", SKILLS))
    if journal.parent.parent != roots["home"] / ".aka-chef-gui" or journal.name != "journal.json":
        raise TransactionError("Unexpected journal location")
    try:
        _reconcile_publish_intent(roots, record, journal)
        if (_snapshot(roots) != record["before"] or
                (record["status"] == "RECOVERING" and _safe(journal.with_name("restore.json")).exists())):
            _restore(roots, record, journal)
    except (OSError, ValueError, KeyError, TypeError):
        return {"status": "BLOCKED_ROLLBACK_REQUIRED", "journal": str(journal), "activation": "NOT_RUN"}
    record["status"] = "RECOVERED_ROLLED_BACK"
    _save(journal, record)
    return {"status": record["status"], "journal": str(journal), "activation": "NOT_RUN"}


def release_identity(value):
    if not isinstance(value, dict) or set(value) != {"version", "source_commit", "sha256"}:
        raise TransactionError("Invalid release identity")
    patterns = {"version": r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)",
                "source_commit": r"[0-9a-f]{40}", "sha256": r"[0-9a-f]{64}"}
    for key, pattern in patterns.items():
        if not isinstance(value[key], str) or not re.fullmatch(pattern, value[key]):
            raise TransactionError("Invalid release identity")
    return dict(value)


def version_key(version):
    return tuple(map(int, version.split(".")))


def release_history(home, skills):
    roots = _roots(home, skills)
    folder = _safe(roots["home"] / ".aka-chef-gui")
    if not folder.is_dir():
        return []
    history = []
    for entry in sorted(folder.iterdir()):
        if not re.fullmatch(r"[a-f0-9]{32}", entry.name):
            continue
        journal = _safe(entry / "journal.json")
        if not journal.is_file():
            continue
        record = json.loads(journal.read_text(encoding="utf-8"))
        if ((record.get("status") in ("FILES_VERIFIED", "ROLLED_BACK") or record.get("release_verified") is True)
                and "release" in record
                and record.get("home") == str(roots["home"])
                and record.get("skills") == str(roots["skills"])):
            history.append(release_identity(record["release"]))
    return sorted(history, key=lambda item: version_key(item["version"]))


def check_release(home, skills, release):
    candidate = release_identity(release)
    if version_key(candidate["version"]) < version_key(__version__):
        raise TransactionError("Release is older than the running CHEF version")
    history = release_history(home, skills)
    if history:
        highest = history[-1]
        if version_key(candidate["version"]) < version_key(highest["version"]):
            raise TransactionError("Release downgrade refused")
        if any(item["version"] == candidate["version"] and item != candidate for item in history):
            raise TransactionError("Release version reused with different provenance")
    return candidate


def install(plan, consent=False, cancel=None, progress=None, release=None):
    if not consent:
        raise TransactionError("Explicit consent is required")
    with installation_lock(plan["home"]):
        if pending(plan["home"]):
            raise TransactionError("Pending installation; recover before installing")
        if release is not None:
            release = check_release(plan["home"], plan["skills"], release)
        return _install_locked(plan, consent=True, cancel=cancel, progress=progress, release=release)


def _journal_home(journal):
    path = _safe(journal)
    if path.name != "journal.json" or path.parent.parent.name != ".aka-chef-gui":
        raise TransactionError("Unexpected journal location")
    return path.parent.parent.parent


def recover(journal, consent=False):
    if not consent:
        raise TransactionError("Explicit recovery consent is required")
    with installation_lock(_journal_home(journal)):
        return _recover_locked(journal, consent=True)


def rollback(journal, consent=False):
    if not consent:
        raise TransactionError("Explicit rollback consent is required")
    with installation_lock(_journal_home(journal)):
        return _rollback_locked(journal, consent=True)


def recover_pending(home, skills, consent=False):
    """Recover one interrupted transaction for the requested roots only."""
    if not consent:
        raise TransactionError("Explicit recovery consent is required")
    roots = _roots(home, skills)
    with installation_lock(roots["home"]):
        journals = pending(roots["home"])
        if not journals:
            return {"status": "NO_PENDING_TRANSACTION"}
        if len(journals) != 1:
            return {"status": "BLOCKED_MULTIPLE_PENDING_TRANSACTIONS"}
        record = json.loads(Path(journals[0]).read_text(encoding="utf-8"))
        if record.get("home") != str(roots["home"]) or record.get("skills") != str(roots["skills"]):
            return {"status": "BLOCKED_RECOVERY_ROOT_MISMATCH"}
        return _recover_locked(journals[0], consent=True)
