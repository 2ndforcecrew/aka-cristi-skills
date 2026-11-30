"""Manage private optional runtimes without relocating virtual environments."""
import json
import re
import shutil
import uuid
from contextlib import contextmanager

from tools import install_transaction as txn


def _remove(path):
    path = txn._safe(path)
    if path.exists():
        if not path.is_dir():
            raise txn.TransactionError("Unexpected file in CHEF runtime storage")
        shutil.rmtree(path)


def _recover(root):
    recovered = 0
    for receipt in sorted(root.glob("runtime-*.json")):
        if not re.fullmatch(r"runtime-[a-f0-9]{32}", receipt.stem):
            continue
        receipt = txn._safe(receipt)
        state = json.loads(receipt.read_text(encoding="utf-8"))
        if state == {"schema": 1, "status": "CREATING"}:
            _remove(root / receipt.stem)
            receipt.unlink()
            recovered += 1
        elif state != {"schema": 1, "status": "READY"}:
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
        txn._save(receipt, {"schema": 1, "status": "CREATING"})
        runtime.mkdir()
        ready = False

        def retain():
            nonlocal ready
            txn._save(receipt, {"schema": 1, "status": "READY"})
            ready = True

        try:
            yield runtime, retain, recovered
        finally:
            if not ready:
                _remove(runtime)
                receipt.unlink()
