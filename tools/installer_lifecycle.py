"""Preview and remove CHEF configuration or a selected optional Python runtime."""
import argparse
import json
from pathlib import Path

from tools import install_transaction, installer_runtime


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    uninstall = actions.add_parser("uninstall", help="restore the configuration recorded before installation")
    uninstall.add_argument("--journal", required=True, type=Path, help="receipt shown by the installer")
    uninstall.add_argument("--apply", action="store_true", help="explicitly authorize the previewed restoration")
    runtime = actions.add_parser("remove-runtime", help="remove the entire selected CHEF Python environment")
    runtime.add_argument("name", help="runtime directory name shown by the installer")
    runtime.add_argument("--apply", action="store_true", help="explicitly authorize the previewed removal")
    args = parser.parse_args(argv)
    try:
        if args.action == "uninstall":
            result = install_transaction.rollback_preview(args.journal)
            if args.apply:
                result.update(install_transaction.rollback(args.journal, consent=True))
        else:
            result = installer_runtime.remove(Path.home(), args.name, apply=args.apply)
    except install_transaction.TransactionError as exc:
        result = {"status": "BLOCKED", "reason": str(exc)}
    except (OSError, ValueError, TypeError, KeyError):
        result = {"status": "BLOCKED", "reason": "Unable to verify the local CHEF installation receipt"}
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "BLOCKED" else 0


if __name__ == "__main__":
    raise SystemExit(main())
