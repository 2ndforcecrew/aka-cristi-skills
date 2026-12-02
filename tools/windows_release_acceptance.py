"""Windows hosted-runner acceptance: actual files and OS process termination.

No live Skill execution, Codex login, credentials, sandbox changes or host
installation. This is supporting evidence, not physical-PC acceptance.
Run from a reviewed candidate checkout with a pinned v1.0.0 checkout.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from tools import install_transaction as txn, quick_install, skill_installer

PREVIOUS = "3b5d4383daa7ba10bd3497f6fc4666f0d2710b19"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def git_sha(path):
    return subprocess.check_output(["git", "-C", str(path), "rev-parse", "HEAD"],
                                   text=True, stdin=subprocess.DEVNULL, timeout=30).strip()


def verify(report, count):
    require(report["status"] == "FILES_VERIFIED", "file install failed")
    require(len(report["skills"]) == count and set(report["skills"].values()) == {"PASS"},
            "skill verification incomplete")
    require(len(report["roles"]) == 4 and set(report["roles"].values()) == {"PASS"},
            "role verification incomplete")
    require(report["rules"] == "PASS" and report["agent_activation"] == "NOT_RUN",
            "rules or activation status unexpected")


def old_install(source, home, skills):
    cp = subprocess.run([sys.executable, "-B", "-m", "tools.quick_install", "--apply",
                         "--codex-home", str(home), "--skills-root", str(skills)],
                        cwd=source, stdin=subprocess.DEVNULL, capture_output=True,
                        timeout=180, check=True)
    verify(json.loads(cp.stdout), 33)


def kill_at_checkpoint(source, home, skills, marker, event, *, uncheckpointed=False):
    # The child parks at a checkpoint or an actual uncheckpointed mutation. The
    # parent terminates that OS process, not an injected Python exception.
    script = """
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
    with subprocess.Popen([sys.executable, "-B", "-c", script, str(source),
                           str(home), str(skills), str(marker), event,
                           "uncheckpointed" if uncheckpointed else "checkpointed"],
                          cwd=source, stdin=subprocess.DEVNULL) as child:
        try:
            deadline = time.monotonic() + 240
            while not marker.is_file():
                require(child.poll() is None, "update exited before checkpoint")
                require(time.monotonic() < deadline, "checkpoint not reached")
                time.sleep(0.1)
            require(marker.read_text(encoding="utf-8") == event, "wrong checkpoint")
            require(child.poll() is None, "child already exited")
            child.kill()
            require(child.wait(timeout=15) != 0, "child was not interrupted")
        finally:
            if child.poll() is None:
                child.kill()
                child.wait(timeout=15)


def run(previous):
    require(os.name == "nt", "Windows acceptance requires Windows")
    source = Path(__file__).resolve().parents[1]
    previous = previous.resolve(strict=True)
    require(git_sha(previous) == PREVIOUS, "wrong previous release")
    require(len(quick_install.SKILLS) == 34, "candidate catalog changed; review test")
    results = {"candidate": git_sha(source), "previous": PREVIOUS,
               "scope": "WINDOWS_HOSTED_RUNNER_FILE_OPERATIONS_ONLY",
               "live_activation": "NOT_RUN", "live_role_isolation": "NOT_RUN"}
    with tempfile.TemporaryDirectory(prefix="chef-windows-accept-") as tmp:
        root = Path(tmp).resolve()
        home, skills = root / "codex", root / "skills"
        # Phase 1: fresh isolated installation with real source files.
        preview = quick_install.execute(codex_home=home, skills_root=skills)
        require(preview["status"] == "PREVIEW" and not home.exists() and not skills.exists(),
                "preview wrote files")
        verify(quick_install.execute(apply=True, codex_home=home, skills_root=skills), 34)
        verify(quick_install.execute(apply=True, codex_home=home, skills_root=skills), 34)
        results["clean_install_and_repeat"] = "PASS"

        # Phase 2: an independent previous-version installation; no user
        # files are copied into or read from the actual machine profile.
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
        user_before = [hashlib.sha256(p.read_bytes()).hexdigest() for p in (foreign, marker_file)]
        require(personal.read_bytes().startswith(private_rules), "private rules changed")
        plan = txn.preview(source, home, skills, names=quick_install.SKILLS)
        changes = [p["name"] for p in plan["additions"]
                   if p.get("name") in quick_install.SKILLS
                   and p.get("action") in ("install", "upgrade")]
        require(bool(changes), "no genuine release upgrade detected")
        event = "skill_installed:" + changes[0]
        kill_at_checkpoint(source, home, skills, root / "checkpoint.txt", event)
        require(txn._snapshot(roots) != before, "no actual file change before kill")
        require(len(txn.pending(home)) == 1, "interrupted journal missing")
        recovered = txn.recover_pending(home, skills, consent=True)
        require(recovered["status"] == "RECOVERED_ROLLED_BACK", "checkpoint recovery failed")
        require(txn._snapshot(roots) == before and not txn.pending(home),
                "previous version not restored exactly")
        results["external_process_kill_and_checkpoint_recovery"] = "PASS"

        plan = txn.preview(source, home, skills, names=quick_install.SKILLS)
        installed = txn.install(plan, consent=True)
        require(installed["status"] == "FILES_VERIFIED", "retry upgrade failed")
        for name in quick_install.SKILLS:
            require(skill_installer.verify(name, "directory", skills)["sha256"] ==
                    skill_installer.package(quick_install.skill_source(name))["sha256"],
                    "upgraded skill differs from candidate")
        require(personal.read_bytes().startswith(private_rules), "private rules changed")
        results["old_release_to_candidate_upgrade"] = "PASS"
        require(txn.rollback(installed["journal"], consent=True)["status"] == "ROLLED_BACK",
                "explicit rollback failed")
        require(txn._snapshot(roots) == before, "rollback differs from previous version")
        require([hashlib.sha256(p.read_bytes()).hexdigest() for p in (foreign, marker_file)] ==
                user_before, "unrelated user files changed")
        results["rollback_and_unrelated_file_preservation"] = "PASS"
        # Phase 3: terminate after a managed Skill mutation and before the
        # transaction checkpoint. The pre-publish intent must be sufficient.
        kill_at_checkpoint(source, home, skills, root / "uncheckpointed.txt",
                           event, uncheckpointed=True)
        pending = txn.pending(home)
        require(len(pending) == 1, "uncheckpointed journal missing")
        journal = json.loads(Path(pending[0]).read_text(encoding="utf-8"))
        interrupted = txn._snapshot(roots)
        require(journal["status"] == "INSTALLING", "wrong interrupted status")
        require(interrupted != journal["after"], "did not reach uncheckpointed mutation")
        require("skill_intent" in journal, "pre-publish intent missing")
        recovery = txn.recover_pending(home, skills, consent=True)
        require(recovery["status"] == "RECOVERED_ROLLED_BACK",
                "uncheckpointed automatic rollback failed")
        require(txn._snapshot(roots) == before and not txn.pending(home),
                "uncheckpointed rollback did not restore the previous snapshot")
        require([hashlib.sha256(p.read_bytes()).hexdigest() for p in (foreign, marker_file)] ==
                user_before, "uncheckpointed recovery modified unrelated files")
        results["uncheckpointed_automatic_recovery"] = "PASS"

        # The same crash must still fail closed if an external writer intervenes.
        kill_at_checkpoint(source, home, skills, root / "uncheckpointed-conflict.txt",
                           event, uncheckpointed=True)
        personal.write_bytes(personal.read_bytes() + b"Concurrent user fixture\r\n")
        edited = txn._snapshot(roots)
        recovery = txn.recover_pending(home, skills, consent=True)
        require(recovery["status"] == "BLOCKED_ROLLBACK_REQUIRED",
                "unrecognized concurrent changes should require manual recovery")
        require(txn._snapshot(roots) == edited and len(txn.pending(home)) == 1,
                "blocked recovery modified or lost the pending managed snapshot")
        require([hashlib.sha256(p.read_bytes()).hexdigest() for p in (foreign, marker_file)] ==
                user_before, "blocked recovery modified unrelated files")
        results["uncheckpointed_interruption_fail_closed"] = "PASS"
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--previous", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.previous), indent=2), flush=True)
