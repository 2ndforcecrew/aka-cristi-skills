"""Stage an independently pinned installer release without replacing running code.

The returned source directory is a side-by-side installer candidate. No code
from the archive is executed here, and the existing installer is unchanged.
"""
import json
import hashlib
import subprocess
import sys
from pathlib import Path
from tools import verify_release, install_transaction as txn
from tools.managed_update import source_version


def stage(archive, commit, digest, root, *, current, apply=False, bundle=None, activate=False):
    root = txn._safe(root)
    txn.release_identity({"version": current, "source_commit": commit, "sha256": digest})
    verified = verify_release.verify_archive(archive, commit, digest, bundle=bundle)
    if verified.get("status") != "PASS":
        raise ValueError("Unverified installer release")
    destination = root / commit
    report = {"status": "PREVIEW", "source_commit": commit, "sha256": digest,
              "destination": str(destination), "activation": "NOT_RUN"}
    if activate and not apply:
        raise ValueError("Activation requires apply")
    import tempfile
    with tempfile.TemporaryDirectory(prefix="chef-installer-") as tmp:
        source = verify_release.extract_archive(archive, commit, Path(tmp).resolve() / "source", digest)
        version = source_version(source)
        if txn.version_key(version) <= txn.version_key(current):
            raise ValueError("Installer candidate is not newer")
        if not (source / "tools" / "smart_install.py").is_file():
            raise ValueError("Missing installer entry")
        report["version"] = version
        if not apply:
            return report
        root.mkdir(parents=True, exist_ok=True)
        with txn.installation_lock(root):
            if destination.exists():
                raise ValueError("Installer candidate already exists")
            # Reverify and extract directly on destination volume; never overwrite.
            verify_release.extract_archive(archive, commit, destination, digest)
            if activate:
                return _activate_locked(root, destination, version, commit, digest, current, report)
    report.update(status="INSTALLER_STAGED", version=version,
                  next_command=["python", "-m", "tools.smart_install"],
                  working_directory=str(destination))
    return report


def tree_digest(root):
    """Hash all regular candidate files, rejecting links and special entries."""
    root = txn._safe(root)
    h = hashlib.sha256()
    for path in sorted(root.rglob("*"), key=lambda p: p.relative_to(root).as_posix()):
        txn._safe(path)
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError("Invalid installer tree")
        h.update(path.relative_to(root).as_posix().encode("utf-8") + b"\\0")
        h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def _read_active(root):
    path = txn._safe(root / "active.json")
    if not path.exists():
        return None
    record = json.loads(path.read_text(encoding="utf-8"))
    txn.release_identity({k: record[k] for k in ("version", "source_commit", "sha256")})
    if not verify_release.DIGEST.fullmatch(record["tree_sha256"]):
        raise ValueError("Invalid active installer record")
    return record


def _activate_locked(root, destination, version, commit, digest, current, report):
    previous = _read_active(root)
    floor = max(txn.version_key(current),
                txn.version_key(previous["version"]) if previous else (0, 0, 0))
    if txn.version_key(version) <= floor:
        raise ValueError("Installer activation would downgrade or reuse version")
    tree = tree_digest(destination)
    # Only the just-verified archive is executed, in its own process. No apply.
    try:
        cp = subprocess.run([sys.executable, "-I", "-B", "-c",
            "import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('tools.smart_install',run_name='__main__')",
            str(destination), "--help"], cwd=destination, capture_output=True,
            timeout=30, check=False)
        if cp.returncode or tree_digest(destination) != tree:
            raise ValueError("Candidate smoke test failed")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return {**report, "status": "INSTALLER_SMOKE_FAILED", "previous_preserved": True}
    record = {"version": version, "source_commit": commit, "sha256": digest,
              "tree_sha256": tree, "previous": previous}
    txn._save(root / "active.json", record)
    return {**report, "status": "INSTALLER_ACTIVATED", "version": version,
            "activation": "CLI_SMOKE_ONLY", "previous_preserved": True}


def active_source(root):
    """Resolve the selected installer for a stable launcher; fail on modification."""
    root = txn._safe(root)
    record = _read_active(root)
    if record is None:
        return None
    source = txn._safe(root / record["source_commit"])
    if not source.is_dir() or tree_digest(source) != record["tree_sha256"]:
        raise ValueError("Active installer tree changed")
    return source
