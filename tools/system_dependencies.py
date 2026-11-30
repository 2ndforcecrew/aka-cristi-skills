"""Explicit, bounded system dependency provisioning for reviewed checkouts.

Only fixed package identities and existing OS package managers are used.
No bootstrap curl-pipe, shell interpolation, sudo, or signature bypass.
"""
import ntpath
import os
import shutil
import subprocess
import sys

PREREQUISITES = {
    "codex": "Install and open the Codex CLI from https://developers.openai.com/codex/cli.",
    "git": "Install Git from your distribution or https://git-scm.com/install/.",
    "node": "Install Node.js LTS from your distribution or https://nodejs.org/.",
    "python": "Install Python 3.11+ with TLS and venv support from your distribution or https://python.org/.",
    "gh": "Install or update GitHub CLI from https://cli.github.com/.",
}


def _merge_windows_path(current, additions):
    """Append fully qualified search directories without replacing existing entries."""
    entries = current.split(";") if current else []
    seen = {ntpath.normcase(ntpath.normpath(entry)) for entry in entries}
    for entry in additions:
        path = ntpath.expandvars(entry.strip().strip('"'))
        if not ntpath.splitdrive(path)[0] or not ntpath.isabs(path) or "%" in path:
            continue
        key = ntpath.normcase(ntpath.normpath(path))
        if key not in seen:
            entries.append(path)
            seen.add(key)
    return ";".join(entries)


def refresh_search_path():
    """Rediscover package-manager changes in this Windows process only."""
    if os.name != "nt":
        return
    import winreg

    additions = []
    for hive, key in (
        (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
        (winreg.HKEY_CURRENT_USER, "Environment"),
    ):
        try:
            with winreg.OpenKey(hive, key) as environment:
                value, kind = winreg.QueryValueEx(environment, "Path")
        except OSError:
            continue
        if kind in (winreg.REG_SZ, winreg.REG_EXPAND_SZ) and isinstance(value, str):
            additions.extend(value.split(";"))
    for variable, suffix in (("LOCALAPPDATA", r"Microsoft\WinGet\Links"),
                             ("ProgramFiles", r"WinGet\Links")):
        base = os.environ.get(variable)
        if base:
            directory = ntpath.join(base, suffix)
            if os.path.isdir(directory):
                additions.append(directory)
    os.environ["PATH"] = _merge_windows_path(os.environ.get("PATH", ""), additions)


def commands(system, missing, which=shutil.which):
    wanted = set(missing)
    if wanted - PREREQUISITES.keys():
        raise ValueError("unknown system dependency")
    result = []
    if system == "Windows":
        manager = which("winget")
        ids = {"git": "Git.Git",
               "python": "Python.Python.3.13", "codex": "OpenAI.Codex", "gh": "GitHub.cli"}
        if manager:
            for item in ("python", "git", "codex", "gh"):
                if item in wanted:
                    result.append((item, [manager, "install", "--id", ids[item],
                                         "--exact", "--source", "winget", "--scope", "user",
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
    if unsupported:
        report["prerequisites"] = {name: PREREQUISITES[name] for name in unsupported}
    if not apply:
        return report
    if unsupported:
        report["status"] = "MANUAL_PREREQUISITE_REQUIRED"
        return report
    for name, argv in steps:
        print("[CHEF] installing " + name, file=sys.stderr, flush=True)
        try:
            cp = runner(argv, check=False, timeout=900, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if cp.returncode != 0:
                report.update(status="SYSTEM_INSTALL_FAILED", failed=name)
                return report
        except (OSError, subprocess.TimeoutExpired):
            report.update(status="SYSTEM_INSTALL_FAILED", failed=name)
            return report
        report["installed"].append(name)
    report["status"] = "COMMANDS_COMPLETED_RECHECK_REQUIRED"
    return report
