"""Read-only verifier preflight and explicitly authorized missing-tool repair."""
import platform
import re
import shutil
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


def ensure(*, repair=False):
    initial = inspect()
    if initial["status"] != "VERIFIER_MISSING" or not repair:
        return initial
    result = system_dependencies.provision(platform.system(), ["gh"], apply=True)
    if result["status"] != "COMMANDS_COMPLETED_RECHECK_REQUIRED":
        return {"status": result["status"], "diagnosis": initial["status"], "repair": result}
    verified = inspect()
    return {**verified, "diagnosis": initial["status"], "repair": result}
