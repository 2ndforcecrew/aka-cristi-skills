"""PR fast gate: run the fast subset of the unittest suite.

Excludes a test if its method carries __slow__ (the inline @slow
decorator defined in the test file) or its id is listed in
tests/slow_tests.txt (generated from per-test timing data, threshold
>1s; see docs/test-gates.md). The full suite -- the nightly gate --
is still `python -m unittest discover -s tests`.

Usage (from the repo root):
    python tests/run_fast_gate.py            # run the fast gate
    python tests/run_fast_gate.py --list-slow
"""
import os
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

SLOW_LIST = ROOT / "tests" / "slow_tests.txt"


def load_slow_ids():
    ids = set()
    if SLOW_LIST.is_file():
        for line in SLOW_LIST.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                ids.add(line)
    return ids


def flat(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flat(test)
        else:
            yield test


def slow_reason(test, slow_ids):
    method = getattr(test, test._testMethodName, None)
    if method is not None and getattr(method, "__slow__", False):
        return "slow-decorator"
    if test.id() in slow_ids:
        return "slow-list"
    return None


def main(argv):
    slow_ids = load_slow_ids()
    loader = unittest.TestLoader()
    tests = list(flat(loader.discover("tests")))
    fast = []
    slow = []
    for test in tests:
        reason = slow_reason(test, slow_ids)
        if reason is None:
            fast.append(test)
        else:
            slow.append((test, reason))
    if "--list-slow" in argv:
        for test, reason in slow:
            print("%s: %s" % (reason, test.id()))
        print("slow: %d / total %d" % (len(slow), len(tests)))
        return 0
    suite = unittest.TestSuite(fast)
    started = time.perf_counter()
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    elapsed = time.perf_counter() - started
    print("FAST GATE: %d fast tests in %.1fs "
          "(%d slow excluded, %d total)"
          % (result.testsRun, elapsed, len(slow), len(tests)))
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
