"""Stage an independently pinned installer release without replacing running code.

The candidate is staged side by side. Explicit activation permits a bounded
CLI smoke test; the running installer is never overwritten.
"""
import json
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path
from aka_skills import __version__
from tools import verify_release, install_transaction as txn
from tools.managed_update import source_version


class InstallerSelectionError(ValueError):
    pass


def stage(archive, commit, digest, root, *, current, apply=False, bundle=None, activate=False,
          expected_version=None, seed_baseline=False):
    root = txn._safe(root)
    txn.release_identity({"version": current, "source_commit": commit, "sha256": digest})
    verified = verify_release.verify_archive(archive, commit, digest, bundle=bundle)
    if verified.get("status") != "PASS":
        raise ValueError("Unverified installer release")
    destination = root / commit
    report = {"status": "PREVIEW", "source_commit": commit, "sha256": digest,
              "destination": str(destination), "activation": "NOT_RUN"}
    if (activate and seed_baseline) or ((activate or seed_baseline) and not apply):
        raise ValueError("Choose one installer selection operation with apply")
    with tempfile.TemporaryDirectory(prefix="chef-installer-") as tmp:
        source = verify_release.extract_archive(archive, commit, Path(tmp).resolve() / "source", digest)
        version = source_version(source)
        if expected_version is not None and version != expected_version:
            raise ValueError("Verified release version does not match the reviewed version")
        _check_candidate(version, current, _read_active(root), activate, seed_baseline)
        if not (source / "tools" / "smart_install.py").is_file():
            raise ValueError("Missing installer entry")
        report["version"] = version
        if not apply:
            return report
        root.mkdir(parents=True, exist_ok=True)
        with txn.installation_lock(root):
            previous = _read_active(root)
            _check_candidate(version, current, previous, activate, seed_baseline)
            if activate:
                prior = _record_source(root, previous)
                if smoke(prior, previous["tree_sha256"]) != "PASS":
                    raise InstallerSelectionError("The previous installer did not pass startup verification")
            if destination.exists():
                if tree_digest(destination) != tree_digest(source):
                    raise ValueError("Existing installer candidate differs from verified release")
            else:
                verify_release.extract_archive(archive, commit, destination, digest)
            if tree_digest(destination) != tree_digest(source):
                raise ValueError("Staged installer differs from verified release")
            if activate or seed_baseline:
                return _activate_locked(root, destination, version, commit, digest, previous, report)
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
    highest = record.get("highest_version", record["version"])
    txn.release_identity({"version": highest, "source_commit": record["source_commit"],
                          "sha256": record["sha256"]})
    if txn.version_key(highest) < txn.version_key(record["version"]):
        raise ValueError("Invalid installer version floor")
    return record


def _require_newer(version, current, previous):
    floor = max(txn.version_key(current), txn.version_key(__version__),
                txn.version_key(previous.get("highest_version", previous["version"])) if previous else (0, 0, 0))
    if txn.version_key(version) <= floor:
        raise ValueError("Installer update would downgrade or reuse version")


def _check_candidate(version, current, previous, activate, seed_baseline):
    if seed_baseline:
        if previous is not None or version != current or txn.version_key(version) < txn.version_key(__version__):
            raise InstallerSelectionError("Baseline must match the current verified version and use an uninitialized selection")
        return
    _require_newer(version, current, previous)
    if activate and previous is None:
        raise InstallerSelectionError("Select an independently verified baseline before upgrading")


def _activate_locked(root, destination, version, commit, digest, previous, report):
    tree = tree_digest(destination)
    diagnosis = smoke(destination, tree)
    if diagnosis != "PASS":
        return {**report, "status": "INSTALLER_SMOKE_FAILED", "diagnosis": diagnosis,
                "previous_preserved": previous is not None}
    record = {"version": version, "source_commit": commit, "sha256": digest,
              "tree_sha256": tree, "previous": previous, "highest_version": version}
    txn._save(root / "active.json", record)
    return {**report, "status": "INSTALLER_ACTIVATED" if previous else "INSTALLER_BASELINE_SELECTED",
            "version": version, "activation": "CLI_SMOKE_ONLY", "previous_preserved": previous is not None}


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


def smoke(source, expected):
    """Read-only startup probe; no replay of a mutating installer."""
    try:
        if tree_digest(source) != expected:
            return "TREE_CHANGED"
        cp = subprocess.run([sys.executable, "-I", "-B", "-c",
            "import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('tools.smart_install',run_name='__main__')",
            str(source), "--help"], cwd=source, capture_output=True,
            timeout=30, check=False)
        if tree_digest(source) != expected:
            return "TREE_CHANGED"
        return "PASS" if cp.returncode == 0 else "STARTUP_EXIT_NONZERO"
    except subprocess.TimeoutExpired:
        return "STARTUP_TIMEOUT"
    except (OSError, ValueError):
        return "STARTUP_OR_INTEGRITY_ERROR"


def _record_source(root, record):
    txn.release_identity({k: record[k] for k in ("version", "source_commit", "sha256")})
    if not verify_release.DIGEST.fullmatch(record["tree_sha256"]):
        raise ValueError("Invalid installer tree receipt")
    source = txn._safe(root / record["source_commit"])
    if not source.is_dir() or tree_digest(source) != record["tree_sha256"]:
        raise ValueError("Installer tree changed")
    return source


def select_for_launch(root):
    """Check selected installer and restore a previously verified pointer if safe.

    Local receipts assume a trusted local user and are not a new remote
    attestation. Only startup probes are retried, never an applied operation.
    """
    root = txn._safe(root)
    with txn.installation_lock(root):
        active = _read_active(root)
        if active is None:
            return {"status": "NO_ACTIVE_INSTALLER"}
        try:
            source = _record_source(root, active)
            diagnosis = smoke(source, active["tree_sha256"])
        except (OSError, ValueError, KeyError, TypeError):
            diagnosis = "ACTIVE_INTEGRITY_FAILED"
        if diagnosis == "PASS":
            return {"status": "INSTALLER_READY", "source": str(source),
                    "version": active["version"]}
        if diagnosis == "STARTUP_TIMEOUT":
            diagnosis = smoke(source, active["tree_sha256"])
            if diagnosis == "PASS":
                return {"status": "INSTALLER_READY", "source": str(source),
                        "version": active["version"], "repair": "STARTUP_RETRY"}
        previous = active.get("previous")
        if not isinstance(previous, dict):
            return {"status": "ROLLBACK_BLOCKED", "diagnosis": diagnosis,
                    "reason": "NO_PREVIOUS_VERIFIED_INSTALLER"}
        try:
            prior = _record_source(root, previous)
            if smoke(prior, previous["tree_sha256"]) != "PASS":
                raise ValueError("Previous installer failed startup")
        except (OSError, ValueError, KeyError, TypeError):
            return {"status": "ROLLBACK_BLOCKED", "diagnosis": diagnosis,
                    "reason": "PREVIOUS_INSTALLER_UNVERIFIED"}
        restored = dict(previous)
        restored["highest_version"] = max(
            active.get("highest_version", active["version"]),
            previous.get("highest_version", previous["version"]),
            key=txn.version_key)
        restored["last_rollback"] = {"failed_commit": active["source_commit"],
                                     "diagnosis": diagnosis}
        txn._save(root / "active.json", restored)
        return {"status": "INSTALLER_ROLLED_BACK", "diagnosis": diagnosis,
                "source": str(prior), "version": restored["version"]}
