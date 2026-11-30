"""Unified CLI for release discovery, configuration updates and installer staging."""
import argparse
import json
from pathlib import Path
import urllib.error
import zipfile
from aka_skills import __version__
from tools import installer_update, managed_update, release_discovery, release_download, update_dependencies


def _apply_release(args, archive):
    options = {"apply": args.apply, "bundle": args.bundle}
    if args.download is not None:
        options["expected_version"] = args.download
    if args.action == "configuration":
        return managed_update.update(archive, args.expected_commit, args.expected_sha256,
                                     args.codex_home, args.skills_root, **options)
    if args.seed_baseline:
        options["seed_baseline"] = True
    return installer_update.stage(archive, args.expected_commit, args.expected_sha256,
                                  args.versions_root, current=args.current, activate=args.activate, **options)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    check = sub.add_parser("check")
    check.add_argument("--current", default=__version__)
    for action in ("configuration", "installer"):
        p = sub.add_parser(action)
        source = p.add_mutually_exclusive_group(required=True)
        source.add_argument("archive", type=Path, nargs="?")
        source.add_argument("--download", metavar="VERSION",
                            help="download the exact independently reviewed stable version")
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
            selection = p.add_mutually_exclusive_group()
            selection.add_argument("--activate", action="store_true", help="select a verified update with rollback")
            selection.add_argument("--seed-baseline", action="store_true",
                                   help="select an independently verified copy of the current version first")
    launch = sub.add_parser("select-installer", help="validate active installer and recover previous selection if needed")
    launch.add_argument("--versions-root", type=Path, required=True)
    a = parser.parse_args(argv)
    if a.action in ("configuration", "installer") and a.install_dependencies and not a.apply:
        parser.error("--install-dependencies requires --apply")
    if a.action == "installer" and (a.activate or a.seed_baseline) and not a.apply:
        parser.error("--activate and --seed-baseline require --apply")
    download = None
    try:
        if a.action in ("configuration", "installer"):
            if a.download is not None:
                release_download.validate_pins(a.download, a.expected_commit, a.expected_sha256)
            dependency = update_dependencies.ensure(repair=a.install_dependencies)
            if dependency["status"] != "VERIFIER_READY":
                print(json.dumps(dependency, indent=2))
                return 1
        if a.action == "select-installer":
            result = installer_update.select_for_launch(a.versions_root)
        elif a.action == "check":
            result = release_discovery.discover(a.current)
        elif a.download is None:
            result = _apply_release(a, a.archive)
        else:
            with release_download.pinned_archive(a.download, a.expected_commit, a.expected_sha256) as (archive, download):
                result = _apply_release(a, archive) if archive is not None else download
    except urllib.error.HTTPError as exc:
        result = {"status": "NO_PUBLIC_RELEASE" if a.action == "check" and exc.code == 404 else "BLOCKED"}
    except installer_update.InstallerSelectionError as exc:
        result = {"status": "BLOCKED", "reason": str(exc)}
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, zipfile.BadZipFile):
        result = {"status": "BLOCKED"}
    if download is not None and result is not download:
        result["download"] = download
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("UPDATE_AVAILABLE", "NO_NEWER_RELEASE",
        "NO_PUBLIC_RELEASE", "PREVIEW", "FILES_VERIFIED", "INSTALLER_STAGED", "INSTALLER_ACTIVATED",
        "INSTALLER_BASELINE_SELECTED", "INSTALLER_READY", "INSTALLER_ROLLED_BACK") else 1


if __name__ == "__main__":
    raise SystemExit(main())
