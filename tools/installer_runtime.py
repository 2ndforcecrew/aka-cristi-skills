"""Manage private optional runtimes without relocating virtual environments."""
import json
import re
import shutil
import uuid
from contextlib import contextmanager

from tools import install_transaction as txn

RUNTIME_NAME = re.compile(r"runtime-[a-f0-9]{32}")
CREATING = {"schema": 1, "status": "CREATING"}
READY = {"schema": 1, "status": "READY"}
REMOVING = {"schema": 1, "status": "REMOVING"}


def _remove(path):
    path = txn._safe(path)
    if path.exists():
        if not path.is_dir():
            raise txn.TransactionError("Unexpected file in CHEF runtime storage")
        shutil.rmtree(path)


def _recover(root):
    recovered = 0
    for receipt in sorted(root.glob("runtime-*.json")):
        if not RUNTIME_NAME.fullmatch(receipt.stem):
            continue
        receipt = txn._safe(receipt)
        state = json.loads(receipt.read_text(encoding="utf-8"))
        if state in (CREATING, REMOVING):
            _remove(root / receipt.stem)
            receipt.unlink()
            recovered += 1
        elif state != READY:
            raise txn.TransactionError("Unrecognized CHEF runtime receipt")
    return recovered


@contextmanager
def provision(home):
    """Reap interrupted attempts, then create an isolated runtime at its final path."""
    root = txn._safe(home / ".aka-chef-runtimes")
    with txn.installation_lock(root):
        recovered = _recover(root)
        runtime = root / ("runtime-" + uuid.uuid4().hex)
        receipt = runtime.with_suffix(".json")
        txn._save(receipt, CREATING)
        runtime.mkdir()
        ready = False

        def retain():
            nonlocal ready
            txn._save(receipt, READY)
            ready = True

        try:
            yield runtime, retain, recovered
        finally:
            if not ready:
                _remove(runtime)
                receipt.unlink()


def remove(home, name, *, apply=False):
    """Preview or explicitly remove one installer-owned optional runtime."""
    if not RUNTIME_NAME.fullmatch(name):
        raise txn.TransactionError("Use the exact runtime name shown by CHEF")
    root = txn._safe(home / ".aka-chef-runtimes")
    runtime = txn._safe(root / name)
    receipt = txn._safe(runtime.with_suffix(".json"))

    def verify():
        if not receipt.is_file() or json.loads(receipt.read_text(encoding="utf-8")) not in (READY, REMOVING):
            raise txn.TransactionError("Runtime has no verified CHEF ownership receipt")

    verify()
    result = {"status": "RUNTIME_REMOVAL_PREVIEW", "runtime": str(runtime),
              "scope": "ENTIRE_SELECTED_PYTHON_RUNTIME"}
    if apply:
        with txn.installation_lock(root):
            verify()
            txn._save(receipt, REMOVING)
            _remove(runtime)
            receipt.unlink()
        result["status"] = "RUNTIME_REMOVED"
    return result
