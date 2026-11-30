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


def _key(path, roots):
    for name in ("home", "skills"):
        root = roots[name]
        if path.is_relative_to(root):
            return name + "/" + path.relative_to(root).as_posix()
    raise TransactionError("Unexpected transaction path")


def _snapshot(roots):
    files = {}
    total = 0
    for scope in _scopes(roots):
        _safe(scope)
        if not scope.exists():
            continue
        paths = itertools.chain((scope,), scope.rglob("*") if scope.is_dir() else ())
        for path in paths:
            _safe(path)
            if len(files) >= MAX_FILES:
                raise TransactionError("Configuration backup exceeds safe size limits")
            if path.is_dir():
                files[_key(path, roots)] = {"directory": True, "mode": stat.S_IMODE(path.stat().st_mode)}
                continue
            if not path.is_file() or path.stat().st_size > MAX_BYTES:
                raise TransactionError("Unsupported or oversized configuration file")
            data = path.read_bytes()
            total += len(data)
            if total > MAX_BYTES or len(files) >= MAX_FILES:
                raise TransactionError("Configuration backup exceeds safe size limits")
            files[_key(path, roots)] = {
                "data": base64.b64encode(data).decode("ascii"),
                "mode": stat.S_IMODE(path.stat().st_mode),
            }
    return files


def _fingerprint(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def _skill_source(source, name):
    native = source / "skills" / name
    return native if native.is_dir() else source / "vendor" / "addy-agent-skills" / "skills" / name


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
        if os.name != "nt":
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def _restore(roots, before, after):
    if _snapshot(roots) != after:
        raise TransactionError("Rollback blocked: installed files changed; preserve edits and inspect local backup")
    allowed_scopes = _scopes(roots)
    resolved = {}
    for key in set(before) | set(after):
        label, relative = key.split("/", 1)
        if label not in roots or Path(relative).is_absolute() or ".." in Path(relative).parts:
            raise TransactionError("Invalid rollback path")
        path = _safe(roots[label] / relative)
        if not any(path == s or s in path.parents for s in allowed_scopes):
            raise TransactionError("Unexpected rollback path")
        resolved[key] = path
    # Validate/decode the complete backup before making any restoration changes.
    decoded = {}
    for key, entry in before.items():
        if not isinstance(entry, dict) or not isinstance(entry.get("mode"), int):
            raise TransactionError("Invalid rollback entry")
        if not entry.get("directory"):
            decoded[key] = base64.b64decode(entry["data"], validate=True)
    # Remove only files the installation created. Directories are removed only
    # when absent from the pre-install snapshot and empty.
    for key, path in resolved.items():
        if key not in before and not after[key].get("directory"):
            path.unlink()
    for key, path in sorted(resolved.items(), key=lambda pair: len(pair[1].parts), reverse=True):
        if key not in before and after[key].get("directory"):
            path.rmdir()
    for key, entry in sorted(before.items(), key=lambda pair: len(resolved[pair[0]].parts)):
        path = resolved[key]
        if entry.get("directory"):
            path.mkdir(parents=True, exist_ok=True)
            os.chmod(path, entry["mode"])
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(".aka-gui-restore-" + uuid.uuid4().hex)
            tmp.write_bytes(decoded[key])
            os.chmod(tmp, entry["mode"])
            os.replace(tmp, path)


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
        _guard_step(known_after, observed, kind, name, result, source, current, roots)
        known_after = observed
        record["after"] = known_after
        _save(journal, record)
    try:
        checkpoint()
        result = chef_global_rules.apply("install", source / "templates" / "AGENTS.global.md",
                                        roots["home"], confirmed=True)
        commit_step("rules", "", result)
        emit("rules_installed")
        for name in roots["names"]:
            checkpoint()
            result = skill_installer.install(_skill_source(source, name),
                                             "directory", roots["skills"], apply=True)
            commit_step("skill", name, result)
            emit("skill_installed:" + name)
        for name in codex_subagents.ROLE_NAMES:
            checkpoint()
            result = codex_subagents.install(name, roots["home"], source / "agents", apply=True)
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
        _save(journal, record)
        emit("files_verified_activation_not_run")
        return {"status": record["status"], "activation": "NOT_RUN", "journal": str(journal)}
    except Exception as exc:
        record["after"] = known_after
        record["status"] = "ROLLBACK_REQUIRED"
        _save(journal, record)
        try:
            if _snapshot(roots) != known_after:
                raise TransactionError("Unrecognized changes; preserve local backup")
            _restore(roots, before, known_after)
        except (ValueError, OSError):
            emit("blocked_rollback_required")
            return {"status": "BLOCKED_ROLLBACK_REQUIRED", "activation": "NOT_RUN",
                    "journal": str(journal), "error_type": type(exc).__name__}
        record["status"] = "CANCELLED_ROLLED_BACK" if isinstance(exc, Cancelled) else "FAILED_ROLLED_BACK"
        _save(journal, record)
        emit(record["status"].lower())
        return {"status": record["status"], "activation": "NOT_RUN", "journal": str(journal),
                "error_type": type(exc).__name__}


def _rollback_locked(journal, consent=False):
    if not consent:
        raise TransactionError("Explicit rollback consent is required")
    journal = _safe(journal)
    record = json.loads(journal.read_text(encoding="utf-8"))
    if record.get("version") != 1 or record.get("status") != "FILES_VERIFIED":
        raise TransactionError("Journal is not a completed, reversible installation")
    roots = _roots(record["home"], record["skills"])
    roots["names"] = _names(record.get("names", SKILLS))
    if journal.parent.parent != roots["home"] / ".aka-chef-gui" or journal.name != "journal.json":
        raise TransactionError("Unexpected journal location")
    _restore(roots, record["before"], record["after"])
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
    """Recover a checkpointed interruption, only when no installer is running.

    Never infer ownership of uncheckpointed edits or partially restored files.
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
    current = _snapshot(roots)
    if current == record["before"]:
        pass
    elif current == record["after"]:
        record["status"] = "RECOVERING"
        _save(journal, record)
        _restore(roots, record["before"], record["after"])
    else:
        return {"status": "BLOCKED_ROLLBACK_REQUIRED", "journal": str(journal), "activation": "NOT_RUN"}
    if _snapshot(roots) != record["before"]:
        raise TransactionError("Recovery verification failed")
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
        if (record.get("status") == "FILES_VERIFIED" and "release" in record
                and record.get("home") == str(roots["home"])
                and record.get("skills") == str(roots["skills"])):
            history.append(release_identity(record["release"]))
    return sorted(history, key=lambda item: version_key(item["version"]))


def check_release(home, skills, release):
    candidate = release_identity(release)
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
