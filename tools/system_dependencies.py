"""Explicit, bounded system dependency provisioning for reviewed checkouts.

Only fixed package identities and existing OS package managers are used.
No bootstrap curl-pipe, shell interpolation, sudo, or signature bypass.
"""
import os
from pathlib import Path
import shutil
import subprocess
import sys


def commands(system, missing, which=shutil.which):
    wanted = set(missing)
    if wanted - {"git", "node", "codex", "python", "gh"}:
        raise ValueError("unknown system dependency")
    result = []
    if system == "Windows":
        manager = which("winget")
        ids = {"git": "Git.Git", "node": "OpenJS.NodeJS.LTS",
               "python": "Python.Python.3.13", "codex": "OpenAI.Codex", "gh": "GitHub.cli"}
        if manager:
            for item in ("python", "git", "node", "codex", "gh"):
                if item in wanted:
                    result.append((item, [manager, "install", "--id", ids[item],
                                         "--exact", "--source", "winget",
                                         "--accept-source-agreements",
                                         "--accept-package-agreements"]))
    elif system in ("Darwin", "Linux"):
        manager = which("brew")
        if manager:
            names = {"git": "git", "node": "node", "python": "python@3.13", "gh": "gh"}
            for item in ("python", "git", "node", "gh"):
                if item in wanted:
                    result.append((item, [manager, "install", names[item]]))
            if "codex" in wanted and system == "Darwin":
                result.append(("codex", [manager, "install", "--cask", "codex"]))
        elif system == "Linux" and hasattr(os, "geteuid") and os.geteuid() == 0:
            manager = which("apt-get")
            if manager:
                names = {"git": "git", "node": "nodejs", "python": "python3", "gh": "gh"}
                for item in ("python", "git", "node", "gh"):
                    if item in wanted:
                        result.append((item, [manager, "install", "-y", names[item]]))
    return result


def provision(system, missing, *, apply=False, runner=subprocess.run, which=shutil.which):
    steps = commands(system, missing, which)
    unsupported = sorted(set(missing) - {name for name, _ in steps})
    report = {"status": "PREVIEW", "steps": steps, "unsupported": unsupported,
              "installed": []}
    if not apply:
        return report
    if unsupported:
        report["status"] = "MANUAL_PREREQUISITE_REQUIRED"
        return report
    for name, argv in steps:
        print("[CHEF] installing " + name, file=sys.stderr, flush=True)
        try:
            cp = runner(argv, check=False, timeout=900)
            if cp.returncode != 0:
                report.update(status="SYSTEM_INSTALL_FAILED", failed=name)
                return report
        except (OSError, subprocess.TimeoutExpired):
            report.update(status="SYSTEM_INSTALL_FAILED", failed=name)
            return report
        report["installed"].append(name)
    report["status"] = "COMMANDS_COMPLETED_RECHECK_REQUIRED"
    return report
