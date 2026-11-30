"""Read-only verifier preflight and explicitly authorized missing-tool repair."""
import platform
import re
import shutil
import subprocess
import os
from tools import system_dependencies, verify_release


def inspect():
    gh = shutil.which("gh")
    if not gh:
        return {"status": "VERIFIER_MISSING"}
    try:
        output = verify_release.run_process([gh, "--version"], 10)
    except ValueError:
        return {"status": "VERIFIER_PROBE_FAILED"}
    matched = re.search(r"gh version (\d+)\.(\d+)\.(\d+)", output)
    if not matched or tuple(map(int, matched.groups())) < verify_release.MIN_GH:
        return {"status": "VERIFIER_UPGRADE_REQUIRED"}
    return {"status": "VERIFIER_READY", "version": matched.group(0)}


def upgrade_verifier(system, *, which=shutil.which, runner=subprocess.run):
    """Only upgrade the fixed verifier package through an existing manager."""
    argv = None
    if system == "Windows" and which("winget"):
        argv = [which("winget"), "upgrade", "--id", "GitHub.cli", "--exact",
                "--source", "winget", "--scope", "user", "--accept-source-agreements", "--accept-package-agreements"]
    elif system in ("Darwin", "Linux") and which("brew"):
        argv = [which("brew"), "upgrade", "gh"]
    elif system == "Linux" and hasattr(os, "geteuid") and os.geteuid() == 0 and which("apt-get"):
        argv = [which("apt-get"), "install", "--only-upgrade", "-y", "gh"]
    if not argv:
        return {"status": "MANUAL_PREREQUISITE_REQUIRED"}
    try:
        cp = runner(argv, timeout=900, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return {"status": "SYSTEM_UPGRADE_FAILED"}
    return {"status": "COMMANDS_COMPLETED_RECHECK_REQUIRED" if cp.returncode == 0 else "SYSTEM_UPGRADE_FAILED"}


def ensure(*, repair=False):
    system_dependencies.refresh_search_path()
    initial = inspect()
    if not repair or initial["status"] not in ("VERIFIER_MISSING", "VERIFIER_UPGRADE_REQUIRED"):
        return initial
    if initial["status"] == "VERIFIER_UPGRADE_REQUIRED":
        result = upgrade_verifier(platform.system())
    else:
        result = system_dependencies.provision(platform.system(), ["gh"], apply=True)
    if result["status"] != "COMMANDS_COMPLETED_RECHECK_REQUIRED":
        return {"status": result["status"], "diagnosis": initial["status"], "repair": result}
    system_dependencies.refresh_search_path()
    verified = inspect()
    return {**verified, "diagnosis": initial["status"], "repair": result}
