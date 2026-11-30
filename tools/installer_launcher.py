"""Stable launcher from a reviewed checkout; never replay an applied operation."""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from tools import installer_update, install_transaction as txn

BUNDLED = Path(__file__).resolve().parents[1]


def launch(root, args, *, runner=subprocess.run):
    root = txn._safe(root)
    selection = installer_update.select_for_launch(root)
    if selection["status"] == "NO_ACTIVE_INSTALLER":
        source = BUNDLED
    elif selection["status"] in ("INSTALLER_READY", "INSTALLER_ROLLED_BACK"):
        source = Path(selection["source"])
    else:
        return {**selection, "exit_code": 1}
    # Serialize the actual dispatch with activation. Recheck selection under lock.
    with txn.installation_lock(root):
        active = installer_update.active_source(root)
        if (active is None and source != BUNDLED) or (active is not None and active != source):
            return {"status": "SELECTION_CHANGED", "exit_code": 1}
        command = [sys.executable, "-I", "-B", "-c",
                   "import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('tools.smart_install',run_name='__main__')",
                   str(source), *args]
        try:
            cp = runner(command, cwd=source, check=False)
        except OSError:
            return {"status": "INSTALLER_DISPATCH_FAILED", "exit_code": 1, "selection": selection}
        return {"status": "INSTALLER_EXITED", "exit_code": cp.returncode, "selection": selection}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--versions-root", type=Path, required=True)
    parser.add_argument("installer_args", nargs=argparse.REMAINDER)
    a = parser.parse_args(argv)
    args = a.installer_args
    if args and args[0] == "--":
        args = args[1:]
    try:
        result = launch(a.versions_root, args)
    except (OSError, ValueError, KeyError, TypeError):
        result = {"status": "BLOCKED", "exit_code": 1}
    print(json.dumps(result), file=sys.stderr)
    return result["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
