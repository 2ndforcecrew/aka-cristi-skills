"""Stage an independently pinned installer release without replacing running code.

The returned source directory is a side-by-side installer candidate. No code
from the archive is executed here, and the existing installer is unchanged.
"""
import json
from pathlib import Path
from tools import verify_release, install_transaction as txn
from tools.managed_update import source_version


def stage(archive, commit, digest, root, *, current, apply=False, bundle=None):
    root = txn._safe(root)
    txn.release_identity({"version": current, "source_commit": commit, "sha256": digest})
    verified = verify_release.verify_archive(archive, commit, digest, bundle=bundle)
    if verified.get("status") != "PASS":
        raise ValueError("Unverified installer release")
    destination = root / commit
    report = {"status": "PREVIEW", "source_commit": commit, "sha256": digest,
              "destination": str(destination), "activation": "NOT_RUN"}
    if not apply:
        return report
    import tempfile
    import os
    with tempfile.TemporaryDirectory(prefix="chef-installer-") as tmp:
        source = verify_release.extract_archive(archive, commit, Path(tmp).resolve() / "source", digest)
        version = source_version(source)
        if txn.version_key(version) <= txn.version_key(current):
            raise ValueError("Installer candidate is not newer")
        if not (source / "tools" / "smart_install.py").is_file():
            raise ValueError("Missing installer entry")
        root.mkdir(parents=True, exist_ok=True)
        with txn.installation_lock(root):
            if destination.exists():
                raise ValueError("Installer candidate already exists")
            # Reverify and extract directly on destination volume; never overwrite.
            verify_release.extract_archive(archive, commit, destination, digest)
    report.update(status="INSTALLER_STAGED", version=version,
                  next_command=["python", "-m", "tools.smart_install"],
                  working_directory=str(destination))
    return report
