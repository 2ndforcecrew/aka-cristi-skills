"""Unified CLI for release discovery, configuration updates and installer staging."""
import argparse
import json
from pathlib import Path
import urllib.error
import zipfile
from aka_skills import __version__
from tools import release_discovery, managed_update, installer_update, update_repair, update_dependencies


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    check = sub.add_parser("check")
    check.add_argument("--current", default=__version__)
    for action in ("configuration", "installer"):
        p = sub.add_parser(action)
        p.add_argument("archive", type=Path)
        p.add_argument("--expected-commit", required=True)
        p.add_argument("--expected-sha256", required=True)
        p.add_argument("--bundle", type=Path)
        p.add_argument("--apply", action="store_true")
        p.add_argument("--install-dependencies", action="store_true", help="authorize missing verifier installation")
        if action == "configuration":
            p.add_argument("--codex-home", type=Path, required=True)
            p.add_argument("--skills-root", type=Path, required=True)
        else:
            p.add_argument("--versions-root", type=Path, required=True)
            p.add_argument("--current", default=__version__)
            p.add_argument("--activate", action="store_true", help="select verified candidate after CLI smoke test")
    launch = sub.add_parser("select-installer", help="validate active installer and recover previous selection if needed")
    launch.add_argument("--versions-root", type=Path, required=True)
    a = parser.parse_args(argv)
    if a.action in ("configuration", "installer") and a.install_dependencies and not a.apply:
        parser.error("--install-dependencies requires --apply")
    try:
        if a.action in ("configuration", "installer"):
            dependency = update_dependencies.ensure(repair=a.install_dependencies)
            if dependency["status"] != "VERIFIER_READY":
                print(json.dumps(dependency, indent=2))
                return 1
        if a.action == "select-installer":
            result = installer_update.select_for_launch(a.versions_root)
        elif a.action == "check":
            def check_release():
                try:
                    return release_discovery.discover(a.current)
                except urllib.error.HTTPError as exc:
                    if exc.code == 404:
                        return {"status": "NO_PUBLIC_RELEASE"}
                    raise
            result = update_repair.read_with_retry(check_release)
        elif a.action == "configuration":
            result = managed_update.update(a.archive, a.expected_commit, a.expected_sha256,
                a.codex_home, a.skills_root, apply=a.apply, bundle=a.bundle)
        else:
            result = installer_update.stage(a.archive, a.expected_commit, a.expected_sha256,
                a.versions_root, current=a.current, apply=a.apply, bundle=a.bundle, activate=a.activate)
    except urllib.error.HTTPError as exc:
        result = {"status": "NO_PUBLIC_RELEASE" if a.action == "check" and exc.code == 404 else "BLOCKED"}
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, zipfile.BadZipFile):
        result = {"status": "BLOCKED"}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("UPDATE_AVAILABLE", "NO_NEWER_RELEASE",
        "NO_PUBLIC_RELEASE", "PREVIEW", "FILES_VERIFIED", "INSTALLER_STAGED", "INSTALLER_ACTIVATED", "INSTALLER_READY", "INSTALLER_ROLLED_BACK") else 1


if __name__ == "__main__":
    raise SystemExit(main())
