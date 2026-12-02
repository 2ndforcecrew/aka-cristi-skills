"""B-05 Windows physical-machine interrupt + recovery (Issue #100, plan section 8).

Same six checks as the hosted-runner evidence
(``tools/windows_release_acceptance.py::run``), driven on a PHYSICAL
Windows machine -- the one item the hosted runner cannot substitute.

U-8 resolution (recorded, not silently deviated): ``run(previous)``
cannot be reused as the driver, because its ``kill_at_checkpoint``
interrupts the installer with an in-process ``child.kill()`` -- that
would only repeat the offline simulation, not physical-machine
evidence. This module therefore reuses ``run``'s primitives
(``PREVIOUS`` / ``git_sha`` / ``verify`` / ``old_install``,
``install_transaction``, ``quick_install``, ``skill_installer``)
and replicates its six checks step for step, with exactly one change:
the interrupt is an EXTERNAL kill -- a separate ``taskkill /PID
<pid> /F`` process (``Stop-Process`` fallback) -- never
``child.kill()``. The kill command and the checkpoint it hit are
recorded in the verdict.

No Codex run is involved here: the verdict records ``codex_version``
as NOT_APPLICABLE and ``events_file`` as null (with the reason).
Platform guard: non-Windows returns NOT_RUN immediately.
"""
import sys
from pathlib import Path

# Script-form bootstrap (F2): when run as ``python3 tools/<tool>.py``
# the repo root is not on sys.path, so ``tools.*`` imports -- and the
# top-level ``aka_skills`` package imported by install_transaction --
# fail with ModuleNotFoundError. Insert the repo root first;
# harmless under ``python -m tools.<tool>`` or package import, where
# the root is already on the path. (No other repo tool had a reusable
# bootstrap to copy: the only sys.path.insert uses are runpy shims in
# installer_launcher / installer_update.)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import argparse
import hashlib
import json
import os
import platform
import subprocess
import tempfile
import time
import uuid
from datetime import datetime, timezone

try:
    from tools import install_transaction as txn, quick_install, skill_installer
    from tools.windows_release_acceptance import (
        PREVIOUS, git_sha, old_install, verify)
except ModuleNotFoundError:  # Direct script execution outside the package.
    import install_transaction as txn
    import quick_install
    import skill_installer
    from windows_release_acceptance import PREVIOUS, git_sha, old_install, verify

REPO_ROOT = Path(__file__).resolve().parents[1]

# Check names identical to the hosted-runner evidence
# (windows_release_acceptance.run result keys).
CHECKS = (
    "clean_install_and_repeat",
    "external_process_kill_and_checkpoint_recovery",
    "old_release_to_candidate_upgrade",
    "rollback_and_unrelated_file_preservation",
    "uncheckpointed_automatic_recovery",
    "uncheckpointed_interruption_fail_closed",
)

# Parking script: identical behaviour to
# windows_release_acceptance.kill_at_checkpoint's child -- the child
# parks at a checkpoint (or an uncheckpointed mutation) and waits.
# Only the parent's kill step differs (external taskkill, below).
_PARK_SCRIPT = """
import sys, time
from pathlib import Path
from tools import install_transaction as txn, quick_install, skill_installer
import os
source, home, skills, marker, expected, window = sys.argv[1:]
def park(event):
    path = Path(marker)
    stage = path.with_suffix(".tmp")
    stage.write_text(event, encoding="utf-8")
    os.replace(stage, path)
    while True:
        time.sleep(1)
def progress(event):
    if window == "checkpointed" and event == expected:
        park(event)
real_install = skill_installer.install
def interrupted_install(src, *args, **kwargs):
    result = real_install(src, *args, **kwargs)
    event = "skill_installed:" + Path(src).name
    if window == "uncheckpointed" and event == expected:
        if not result.get("applied"):
            raise RuntimeError("target did not change")
        park(event)
    return result
if window == "uncheckpointed":
    skill_installer.install = interrupted_install
txn.install(txn.preview(source, home, skills, names=quick_install.SKILLS),
            consent=True, progress=progress)
"""


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def _external_kill(pid, *, runner=None):
    """Kill *pid* with a separate OS process. Never child.kill().

    Returns {"method", "command", "returncode"}. ``runner`` is an
    injectable ``subprocess.run``-shaped callable (tests pass a fake);
    the default runs a real ``taskkill /PID <pid> /F``, falling back
    to PowerShell ``Stop-Process`` when taskkill itself fails.
    """
    run = runner if runner is not None else subprocess.run
    command = ["taskkill", "/PID", str(pid), "/F"]
    proc = run(command, capture_output=True, timeout=30,
               stdin=subprocess.DEVNULL)
    if proc.returncode == 0:
        return {"method": "taskkill", "command": command,
                "returncode": proc.returncode}
    fallback = ["powershell", "-NoProfile", "-Command",
                "Stop-Process -Id %d -Force" % pid]
    proc = run(fallback, capture_output=True, timeout=30,
               stdin=subprocess.DEVNULL)
    return {"method": "stop-process", "command": fallback,
            "returncode": proc.returncode}


def kill_at_checkpoint(source, home, skills, marker, event, *,
                       uncheckpointed=False, runner=None):
    """Park an installer child at *event*, then kill it externally.

    Returns {"checkpoint", "kill", "cleanup_child_kill"}. The child
    is never killed from inside this process for evidence purposes:
    the only kill that counts is the recorded external command. If
    the external kill fails, the child is still reaped in the
    ``finally`` for process hygiene and that cleanup is recorded
    separately (``cleanup_child_kill: true``) -- it is not evidence.
    """
    with subprocess.Popen(
            [sys.executable, "-B", "-c", _PARK_SCRIPT, str(source),
             str(home), str(skills), str(marker), event,
             "uncheckpointed" if uncheckpointed else "checkpointed"],
            cwd=source, stdin=subprocess.DEVNULL) as child:
        cleanup = False
        try:
            deadline = time.monotonic() + 240
            while not marker.is_file():
                require(child.poll() is None, "update exited before checkpoint")
                require(time.monotonic() < deadline, "checkpoint not reached")
                time.sleep(0.1)
            require(marker.read_text(encoding="utf-8") == event,
                    "wrong checkpoint")
            require(child.poll() is None, "child already exited")
            kill = _external_kill(child.pid, runner=runner)
            require(kill["returncode"] == 0,
                    "external kill failed: %s" % (kill,))
            try:
                waited = child.wait(timeout=15)
            except subprocess.TimeoutExpired:
                raise RuntimeError("child did not die after external kill")
            require(waited != 0, "child was not interrupted")
            return {"checkpoint": event, "kill": kill,
                    "cleanup_child_kill": False}
        finally:
            if child.poll() is None:
                # Hygiene only: the evidence kill above already failed
                # (or an earlier require raised); never counted as the
                # external kill.
                child.kill()
                child.wait(timeout=15)
                cleanup = True
        # Reached only if the with-block fell through without returning
        # (defensive; the normal paths return above or raise).
        return {"checkpoint": event,
                "kill": {"method": "NONE", "command": [],
                         "returncode": None},
                "cleanup_child_kill": cleanup}


def default_output_path(sha):
    """docs/four-role-e2e/windows-interrupt-recovery-<sha>-<uuid>.json"""
    return (REPO_ROOT / "docs" / "four-role-e2e" /
            ("windows-interrupt-recovery-%s-%s.json"
             % (sha, uuid.uuid4().hex[:8])))


def _windows_build():
    try:
        version = sys.getwindowsversion()
        return "%s (build %s.%s.%s)" % (platform.version(), version.major,
                                        version.minor, version.build)
    except AttributeError:
        return platform.version()


def run(previous, *, out=None, kill_runner=None):
    """Drive the six B-05 checks on this physical Windows machine.

    *previous*: path to a checkout of the previous release (its git
    HEAD must equal ``windows_release_acceptance.PREVIOUS``).
    Returns the verdict dict; when *out* is given the verdict is
    also written there. ``kill_runner`` injects the external-kill
    subprocess (tests only).
    """
    started_at = datetime.now(timezone.utc).isoformat()
    verdict = {"tool": "verify_windows_interrupt_recovery",
               "checked_at": started_at,
               "status": "NOT_RUN",
               "host_class": "PHYSICAL",
               "windows_build": _windows_build() if os.name == "nt" else None,
               "python_version": sys.version.split()[0],
               "codex_version": "NOT_APPLICABLE",
               "codex_version_reason": "B-05 involves no Codex run",
               "events_file": None,
               "events_file_reason": ("B-05 has no Codex events; evidence "
                                      "is file-operation results"),
               "checks": {},
               "kill_log": []}
    if os.name != "nt":
        verdict["reason"] = "NOT_WINDOWS: B-05 requires a physical Windows machine"
        return _finish(verdict, started_at, out)
    try:
        previous = Path(previous).resolve(strict=True)
    except (OSError, RuntimeError):
        verdict["reason"] = "PREVIOUS_PATH_INVALID: %s" % previous
        return _finish(verdict, started_at, out)
    try:
        previous_sha = git_sha(previous)
    except (OSError, subprocess.SubprocessError):
        verdict["reason"] = "PREVIOUS_SHA_UNREADABLE: %s" % previous
        return _finish(verdict, started_at, out)
    verdict["previous_sha"] = previous_sha
    if previous_sha != PREVIOUS:
        verdict["reason"] = ("PREVIOUS_SHA_MISMATCH: expected %s, got %s"
                             % (PREVIOUS, previous_sha))
        return _finish(verdict, started_at, out)
    source = REPO_ROOT
    try:
        candidate_sha = git_sha(source)
    except (OSError, subprocess.SubprocessError):
        candidate_sha = "UNKNOWN"
    verdict["repo_sha"] = candidate_sha
    verdict["candidate_sha"] = candidate_sha
    if len(quick_install.SKILLS) != 34:
        verdict["status"] = "FAIL"
        verdict["reason"] = ("candidate catalog changed; review test "
                             "(expected 34 skills)")
        return _finish(verdict, started_at, out)
    results = verdict["checks"]
    kill_log = verdict["kill_log"]
    try:
        with tempfile.TemporaryDirectory(prefix="chef-windows-accept-") as tmp:
            root = Path(tmp).resolve()
            home, skills = root / "codex", root / "skills"
            # Phase 1: fresh isolated installation with real source files.
            preview = quick_install.execute(codex_home=home, skills_root=skills)
            require(preview["status"] == "PREVIEW"
                    and not home.exists() and not skills.exists(),
                    "preview wrote files")
            verify(quick_install.execute(apply=True, codex_home=home,
                                         skills_root=skills), 34)
            verify(quick_install.execute(apply=True, codex_home=home,
                                         skills_root=skills), 34)
            results["clean_install_and_repeat"] = "PASS"

            # Phase 2: an independent previous-version installation.
            home, skills = root / "upgrade-codex", root / "upgrade-skills"
            home.mkdir()
            skills.mkdir()
            personal = home / "AGENTS.md"
            private_rules = b"Personal rules fixture\r\n"
            personal.write_bytes(private_rules)
            sentinel = skills / "unrelated-skill"
            sentinel.mkdir()
            foreign = sentinel / "SKILL.md"
            foreign.write_bytes(b"unrelated fixture")
            marker_file = home / "private-fixture.txt"
            marker_file.write_bytes(b"private fixture")
            old_install(previous, home, skills)
            roots = txn._roots(home, skills)
            roots["names"] = quick_install.SKILLS
            before = txn._snapshot(roots)
            user_before = [hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in (foreign, marker_file)]
            require(personal.read_bytes().startswith(private_rules),
                    "private rules changed")
            plan = txn.preview(source, home, skills, names=quick_install.SKILLS)
            changes = [p["name"] for p in plan["additions"]
                       if p.get("name") in quick_install.SKILLS
                       and p.get("action") in ("install", "upgrade")]
            require(bool(changes), "no genuine release upgrade detected")
            event = "skill_installed:" + changes[0]
            kill = kill_at_checkpoint(source, home, skills,
                                      root / "checkpoint.txt", event,
                                      runner=kill_runner)
            kill_log.append(kill)
            require(txn._snapshot(roots) != before,
                    "no actual file change before kill")
            require(len(txn.pending(home)) == 1,
                    "interrupted journal missing")
            recovered = txn.recover_pending(home, skills, consent=True)
            require(recovered["status"] == "RECOVERED_ROLLED_BACK",
                    "checkpoint recovery failed")
            require(txn._snapshot(roots) == before and not txn.pending(home),
                    "previous version not restored exactly")
            results["external_process_kill_and_checkpoint_recovery"] = "PASS"

            plan = txn.preview(source, home, skills, names=quick_install.SKILLS)
            installed = txn.install(plan, consent=True)
            require(installed["status"] == "FILES_VERIFIED",
                    "retry upgrade failed")
            for name in quick_install.SKILLS:
                require(skill_installer.verify(name, "directory", skills)["sha256"] ==
                        skill_installer.package(
                            quick_install.skill_source(name))["sha256"],
                        "upgraded skill differs from candidate")
            require(personal.read_bytes().startswith(private_rules),
                    "private rules changed")
            results["old_release_to_candidate_upgrade"] = "PASS"
            require(txn.rollback(installed["journal"], consent=True)["status"]
                    == "ROLLED_BACK", "explicit rollback failed")
            require(txn._snapshot(roots) == before,
                    "rollback differs from previous version")
            require([hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (foreign, marker_file)] == user_before,
                    "unrelated user files changed")
            results["rollback_and_unrelated_file_preservation"] = "PASS"

            # Phase 3: terminate after a managed Skill mutation and
            # before the transaction checkpoint.
            kill = kill_at_checkpoint(source, home, skills,
                                      root / "uncheckpointed.txt", event,
                                      uncheckpointed=True,
                                      runner=kill_runner)
            kill_log.append(kill)
            pending = txn.pending(home)
            require(len(pending) == 1, "uncheckpointed journal missing")
            journal = json.loads(Path(pending[0]).read_text(encoding="utf-8"))
            interrupted = txn._snapshot(roots)
            require(journal["status"] == "INSTALLING",
                    "wrong interrupted status")
            require(interrupted != journal["after"],
                    "did not reach uncheckpointed mutation")
            require("skill_intent" in journal, "pre-publish intent missing")
            recovery = txn.recover_pending(home, skills, consent=True)
            require(recovery["status"] == "RECOVERED_ROLLED_BACK",
                    "uncheckpointed automatic rollback failed")
            require(txn._snapshot(roots) == before and not txn.pending(home),
                    "uncheckpointed rollback did not restore the previous snapshot")
            require([hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (foreign, marker_file)] == user_before,
                    "uncheckpointed recovery modified unrelated files")
            results["uncheckpointed_automatic_recovery"] = "PASS"

            # The same crash must still fail closed if an external
            # writer intervenes.
            kill = kill_at_checkpoint(source, home, skills,
                                      root / "uncheckpointed-conflict.txt",
                                      event, uncheckpointed=True,
                                      runner=kill_runner)
            kill_log.append(kill)
            personal.write_bytes(personal.read_bytes()
                                 + b"Concurrent user fixture\r\n")
            edited = txn._snapshot(roots)
            recovery = txn.recover_pending(home, skills, consent=True)
            require(recovery["status"] == "BLOCKED_ROLLBACK_REQUIRED",
                    "unrecognized concurrent changes should require manual recovery")
            require(txn._snapshot(roots) == edited
                    and len(txn.pending(home)) == 1,
                    "blocked recovery modified or lost the pending managed snapshot")
            require([hashlib.sha256(p.read_bytes()).hexdigest()
                     for p in (foreign, marker_file)] == user_before,
                    "blocked recovery modified unrelated files")
            results["uncheckpointed_interruption_fail_closed"] = "PASS"
    except (RuntimeError, OSError) as exc:
        verdict["status"] = "FAIL"
        verdict["reason"] = "%s: %s" % (type(exc).__name__, exc)
        for name in CHECKS:
            results.setdefault(name, "NOT_RUN")
        return _finish(verdict, started_at, out)
    verdict["status"] = ("PASS" if all(results.get(name) == "PASS"
                                       for name in CHECKS) else "FAIL")
    verdict["reason"] = ("All six checks passed on physical Windows"
                         if verdict["status"] == "PASS"
                         else "One or more checks did not pass")
    return _finish(verdict, started_at, out)


def _finish(verdict, started_at, out):
    verdict["started_at"] = started_at
    verdict["ended_at"] = datetime.now(timezone.utc).isoformat()
    if out is not None:
        out = Path(out)
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(json.dumps(verdict, indent=2,
                                      ensure_ascii=False) + "\n",
                           encoding="utf-8")
            verdict["verdict_file"] = str(out)
        except OSError as exc:
            print("warning: verdict file could not be written: %s: %s"
                  % (out, exc), file=sys.stderr)
    return verdict


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="B-05 Windows physical-machine interrupt + recovery: "
                    "the six hosted-runner checks, with every interrupt "
                    "done by an external taskkill (never child.kill()).")
    parser.add_argument("--previous", type=Path, required=True,
                        help="checkout of the previous release "
                             "(git HEAD must be %s)" % PREVIOUS)
    parser.add_argument("--out", type=Path,
                        help="verdict file, or a directory (then the "
                             "name is generated); default: "
                             "docs/four-role-e2e/windows-interrupt-"
                             "recovery-<sha>-<uuid>.json")
    args = parser.parse_args(argv)
    if args.out is None:
        out = default_output_path(_repo_sha_for_name())
    elif args.out.is_dir():
        out = args.out / default_output_path(
            _repo_sha_for_name()).name
    else:
        out = args.out
    result = run(args.previous, out=out)
    print(json.dumps(result, indent=2, ensure_ascii=False) + "\n", end="")
    if result["status"] == "PASS":
        return 0
    if result["status"] == "NOT_RUN":
        return 2
    return 1


def _repo_sha_for_name():
    try:
        return git_sha(REPO_ROOT)
    except (OSError, subprocess.SubprocessError):
        return "UNKNOWN"


if __name__ == "__main__":
    raise SystemExit(main())
