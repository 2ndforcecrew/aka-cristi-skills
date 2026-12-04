"""Safe, stdlib-only local Skill installer (preview-by-default).

Supports Codex user skills and explicitly supplied local skills roots.
Never installs from network, runs source scripts or changes host configuration.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import tempfile
import uuid
from pathlib import Path
from tools.fs_safety import checked_path

NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
STATE = ".aka-skill-installer"
LIMIT_BYTES = 12 * 1024 * 1024


class InstallError(ValueError):
    pass


def checked(path):
    return checked_path(path, InstallError)


def package(source, expected_name=None):
    src = checked(source)
    if not src.is_dir() or not (src / "SKILL.md").is_file():
        raise InstallError("expected local directory with SKILL.md")
    metadata_file = checked(src / "SKILL.md")
    if metadata_file.stat().st_size > 2 * 1024 * 1024:
        raise InstallError("oversized SKILL.md")
    data = metadata_file.read_text(encoding="utf-8")
    if not data.startswith("---\n") or "\n---\n" not in data[4:]:
        raise InstallError("invalid SKILL.md frontmatter")
    header = data[4:].split("\n---\n", 1)[0]
    meta = {}
    for line in header.splitlines():
        if not line.strip():
            continue
        if ":" not in line or line[0].isspace():
            raise InstallError("unsupported frontmatter")
        key, val = line.split(":", 1)
        if key in meta:
            raise InstallError("duplicate metadata")
        meta[key] = val.strip().strip("'\"")
    name = meta.get("name", "")
    if not NAME.fullmatch(name) or len(name) > 64 or name != (expected_name or src.name):
        raise InstallError("skill name must match directory")
    if not meta.get("description"):
        raise InstallError("skill description required")
    digest = hashlib.sha256()
    size = 0
    count = 0
    for folder, dirs, files in os.walk(src, followlinks=False):
        dirs.sort()
        for dirname in dirs:
            p = checked(Path(folder) / dirname)
            if p.is_symlink() or dirname in (".git", "__pycache__", STATE):
                raise InstallError("unsafe directory in package")
        for filename in sorted(files):
            p = checked(Path(folder) / filename)
            if p.is_symlink() or not p.is_file() or any(ord(c)<32 for c in filename):
                raise InstallError("unsafe file in package")
            count += 1
            if count > 100 or p.stat().st_size > 2*1024*1024:
                raise InstallError("too many or oversized files")
            size += p.stat().st_size
            if size > LIMIT_BYTES:
                raise InstallError("oversized package")
            rel = p.relative_to(src).as_posix()
            digest.update(rel.encode() + b"\0" + hashlib.sha256(p.read_bytes()).digest())
    return {"source": src, "name": name, "sha256": digest.hexdigest(), "files": count}


def root_for(target, root=None):
    if target == "codex":
        if root is not None:
            raise InstallError("codex target uses user skills directory; use directory for explicit path")
        return checked(Path.home() / ".agents" / "skills")
    if target == "directory" and root is not None:
        return checked(root)
    raise InstallError("directory target needs --root")


def load_state(root):
    p = checked(root / STATE / "state.json")
    if not p.exists():
        return {"version": 1, "installed": {}}
    obj = json.loads(p.read_text(encoding="utf-8"))
    if (not isinstance(obj, dict) or obj.get("version") != 1
            or not isinstance(obj.get("installed"), dict)):
        raise InstallError("unrecognized state")
    return obj


def _write_state(handle, state):
    json.dump(state, handle, indent=2, sort_keys=True)
    handle.write("\n")


def persist(root, state):
    folder = checked(root / STATE)
    folder.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix="state-", dir=folder)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            _write_state(f, state)
        os.replace(tmp,folder/"state.json")
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def inspect(source, target="directory", root=None):
    info = package(source)
    destination = root_for(target,root)
    state = load_state(destination)
    name = info["name"]
    managed = state["installed"].get(name)
    installed = destination / name
    if installed.is_symlink():
        raise InstallError("symlink installed skill")
    if installed.exists():
        if not managed:
            action = "conflict_unmanaged"
        else:
            # A directory whose SKILL.md is gone (or unreadable) is
            # conflict_missing, not a crash: the diagnostic itself must
            # survive the broken state it is meant to report.
            try:
                installed_sha = package(installed)["sha256"]
            except InstallError:
                installed_sha = None
            if installed_sha is None:
                action = "conflict_missing"
            elif installed_sha != managed["sha256"]:
                action = "conflict_modified"
            elif managed["sha256"] == info["sha256"]:
                action = "already_installed"
            else:
                action = "upgrade"
    elif managed:
        action = "conflict_missing"
    else:
        action = "install"
    return {"action":action,"name":name,"root":str(destination),
            "sha256":info["sha256"],"files":info["files"]}


def install(source, target="directory", root=None, apply=False, *, prepare=None):
    """Install a skill; a transaction may journal the stashed files before publishing."""
    plan=inspect(source,target,root)
    if not apply or plan["action"]=="already_installed":
        return {**plan,"applied":False}
    if plan["action"].startswith("conflict"):
        raise InstallError("existing files unmanaged or modified; refusing overwrite")
    info=package(source)
    destination=root_for(target,root)
    destination.mkdir(parents=True,exist_ok=True)
    folder=checked(destination/STATE)
    folder.mkdir(exist_ok=True)
    backup_dir=checked(folder/"backups")
    backup_dir.mkdir(exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix="stage-",dir=folder))
    saved=None
    target_path=destination/info["name"]
    state=load_state(destination)
    try:
        shutil.copytree(info["source"],stage/info["name"])
        if package(stage/info["name"])["sha256"] != info["sha256"]:
            raise InstallError("source changed during copy")
        if target_path.exists():
            saved=backup_dir/(info["name"]+"-"+uuid.uuid4().hex)
        state["installed"][info["name"]] = {
            "sha256": info["sha256"], "backup": saved.name if saved else None,
        }
        if prepare is not None:
            state_stage = stage / "prepared-state.json"
            with os.fdopen(os.open(state_stage, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600),
                           "w", encoding="utf-8") as handle:
                _write_state(handle, state)
                handle.flush()
                os.fsync(handle.fileno())
            validate = prepare(stage, saved)
            if not callable(validate):
                raise InstallError("Invalid skill transaction validator")
            if saved is not None:
                validate("backup")
                os.replace(target_path, saved)
            validate("publish")
            os.replace(stage / info["name"], target_path)
            validate("state")
            os.replace(state_stage, folder / "state.json")
            stage.rmdir()
            return {**plan, "applied": True, "backup": saved.name if saved else None,
                    "activation": "NOT_RUN"}
        if saved is not None:
            os.replace(target_path,saved)
        try:
            os.replace(stage/info["name"],target_path)
            persist(destination,state)
        except Exception:
            if target_path.exists():
                shutil.rmtree(target_path)
            if saved and saved.exists():
                os.replace(saved,target_path)
            raise
    finally:
        if prepare is None:
            shutil.rmtree(stage,ignore_errors=True)
    return {**plan,"applied":True,"backup":saved.name if saved else None,
            "activation":"NOT_RUN"}


def adopt(source, root=None):
    """Adopt an already-present skill directory as managed content.

    When a skill directory exists under ``root`` with exactly the same
    content hash as ``source`` but no state record (e.g. it was copied
    there by hand), record it in the installer state so later
    ``inspect`` calls treat it as ``already_installed`` / ``upgrade``
    instead of ``conflict_unmanaged``. Writes state only; never touches
    the skill files. Content that differs is refused (returns the
    ``conflict_unmanaged`` action instead of adopting).
    """
    info = package(source)
    destination = root_for("directory", root)
    state = load_state(destination)
    name = info["name"]
    installed = destination / name
    if installed.is_symlink():
        raise InstallError("symlink installed skill")
    if not installed.exists():
        return {"action": "install", "name": name, "adopted": False}
    if state["installed"].get(name):
        return {"action": "already_installed", "name": name, "adopted": False}
    if package(installed)["sha256"] != info["sha256"]:
        return {"action": "conflict_unmanaged", "name": name, "adopted": False}
    state["installed"][name] = {"sha256": info["sha256"], "backup": None}
    persist(destination, state)
    return {"action": "adopted", "name": name, "adopted": True, "sha256": info["sha256"]}


def _state_record(name, target, root):
    """Name validation + state lookup, without reading the installed files.

    Split out of managed() so remove()/rollback() can recover a skill
    whose files were deleted after install (inspect() reports
    conflict_missing for it, and the old code then refused every
    recovery path — install, uninstall and rollback all failed —
    leaving hand-editing state.json as the only way out).
    """
    if not NAME.fullmatch(name):
        raise InstallError("invalid skill name")
    dest = root_for(target, root)
    rec = load_state(dest)["installed"].get(name)
    if rec is None:
        raise InstallError("skill not installed by this tool")
    return dest, rec


def managed(name,target,root):
    dest, rec = _state_record(name, target, root)
    if package(dest/name)["sha256"] != rec["sha256"]:
        raise InstallError("installed skill externally modified")
    return dest,rec


def verify(name,target="directory",root=None):
    _,rec=managed(name,target,root)
    return {"name":name,"integrity":"PASS","activation":"NOT_RUN",
            "sha256":rec["sha256"]}


def _installed_state(path, rec):
    """Classify an installed skill directory for recovery decisions.

    missing — directory gone (conflict_missing); ok — valid package,
    hash matches state; modified — SKILL.md present but the package no
    longer matches state, whether by hash or by an unreadable edit
    (external edit: still blocked, the user's content may be valuable);
    broken — directory present but SKILL.md itself is gone, so there is
    no hand-edited content to protect; the remains are archived, not
    refused.
    """
    if not path.exists():
        return "missing"
    if not (path / "SKILL.md").is_file():
        return "broken"
    try:
        current = package(path)["sha256"]
    except InstallError:
        return "modified"
    return "ok" if current == rec["sha256"] else "modified"


def remove(name,target="directory",root=None,apply=False):
    # A skill whose files were deleted after install (conflict_missing)
    # has nothing to archive: dropping its state entry is the recovery.
    # A partially deleted directory (broken package, e.g. SKILL.md
    # gone) is archived like a normal uninstall, not refused. Files
    # present, valid, but modified still stay blocked
    # (test_external_edit_blocks_removal).
    dest, rec = _state_record(name, target, root)
    status = _installed_state(dest / name, rec)
    if status == "modified":
        raise InstallError("installed skill externally modified")
    result={"name":name,"action":"uninstall","applied":False}
    if not apply:
        return result
    if status == "missing":
        state = load_state(dest)
        del state["installed"][name]
        persist(dest, state)
        return {**result, "applied": True, "archive": None,
                "note": "files already missing; state entry removed"}
    archive=checked(dest/STATE/"backups"/(name+"-"+uuid.uuid4().hex))
    os.replace(dest/name,archive)
    state=load_state(dest)
    del state["installed"][name]
    try:
        persist(dest,state)
    except Exception:
        os.replace(archive,dest/name)
        raise
    return {**result,"applied":True,"archive":str(archive)}


def rollback(name,target="directory",root=None,apply=False):
    # Same missing/broken-files recovery as remove(): when the
    # installed directory is gone there is nothing to swap out, so the
    # backup is restored directly and the state backup pointer is
    # cleared. A broken directory is archived first, like an
    # uninstall. A valid package with a changed hash stays blocked.
    dest, rec = _state_record(name, target, root)
    status = _installed_state(dest / name, rec)
    if status == "modified":
        raise InstallError("installed skill externally modified")
    backup=rec.get("backup")
    if not isinstance(backup,str) or not re.fullmatch(re.escape(name)+r"-[a-f0-9]{32}",backup):
        raise InstallError("no prior backup")
    previous=checked(dest/STATE/"backups"/backup)
    if not previous.is_dir():
        raise InstallError("previous version backup missing")
    old=package(previous, expected_name=name)
    result={"name":name,"action":"rollback","applied":False,"sha256":old["sha256"]}
    if not apply:
        return result
    if status == "missing":
        os.replace(previous, dest / name)
        state = load_state(dest)
        state["installed"][name] = {"sha256": old["sha256"], "backup": None}
        persist(dest, state)
        return {**result, "applied": True,
                "note": "installed files were missing; backup restored directly"}
    swap=checked(dest/STATE/"backups"/(name+"-"+uuid.uuid4().hex))
    os.replace(dest/name,swap)
    try:
        os.replace(previous,dest/name)
        state=load_state(dest)
        state["installed"][name]={"sha256":old["sha256"],"backup":swap.name}
        persist(dest,state)
    except Exception:
        if (dest/name).exists():
            os.replace(dest/name,previous)
        os.replace(swap,dest/name)
        raise
    return {**result,"applied":True}


def main(argv=None):
    parser=argparse.ArgumentParser(description="AKA.CRISTI safe local Skill installer")
    parser.add_argument("action",choices=["preview","install","verify","uninstall","rollback"])
    parser.add_argument("value",help="source path for preview/install, skill name otherwise")
    parser.add_argument("--target",choices=["codex","directory"],default="directory")
    parser.add_argument("--root",type=Path)
    parser.add_argument("--apply",action="store_true",help="explicitly authorize filesystem edits")
    args=parser.parse_args(argv)
    try:
        if args.action=="preview":
            result=inspect(args.value,args.target,args.root)
        elif args.action=="install":
            result=install(args.value,args.target,args.root,args.apply)
        elif args.action=="verify":
            result=verify(args.value,args.target,args.root)
        elif args.action=="uninstall":
            result=remove(args.value,args.target,args.root,args.apply)
        else:
            result=rollback(args.value,args.target,args.root,args.apply)
        print(json.dumps(result,indent=2))
        return 0
    except (InstallError,OSError,ValueError,UnicodeError) as exc:
        # The reason is part of the result: a bare FAIL with no message
        # made every recovery failure undiagnosable from the CLI.
        print(json.dumps({"error_type":type(exc).__name__,"status":"FAIL",
                          "message":str(exc)}))
        return 1


if __name__=="__main__":
    raise SystemExit(main())
