"""Per-test timing runner (measurement only). v2: times via a
TestResult subclass so setUpClass/tearDownClass run correctly
(v1 called TestCase.run() directly, which skips setUpClass -- that
broke test_repo_update after S3 added a class-level fixture).

Run: python tools/suite_timing.py <out.json>   (from the repo root)
Writes <out.json>. Uses loader.discover("tests") exactly like
`python -m unittest discover -s tests` (tests/ has no __init__.py,
so top_level_dir must NOT be set to the repo root).
"""
import json
import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1])  # required: where to write the timing JSON
sys.path.insert(0, str(ROOT))


class TimingResult(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.dur = {}
        self._started = {}

    def startTest(self, test):
        super().startTest(test)
        self._started[str(test)] = time.perf_counter()

    def stopTest(self, test):
        started = self._started.pop(str(test), None)
        if started is not None:
            self.dur[str(test)] = time.perf_counter() - started
        super().stopTest(test)


loader = unittest.TestLoader()
suite = loader.discover("tests")  # run with cwd=ROOT
t0 = time.perf_counter()
res = TimingResult()
suite.run(res)
total = time.perf_counter() - t0
dur = res.dur
print(f"COLLECTED {res.testsRun}", flush=True)
slow = sorted(dur.items(), key=lambda kv: -kv[1])[:30]
bymod = {}
for k, v in dur.items():
    mod = k[k.rfind("(") + 1:k.rfind(")")] if "(" in k else k
    bymod[mod] = bymod.get(mod, 0.0) + v
bymod_s = sorted(bymod.items(), key=lambda kv: -kv[1])[:25]
out = {
    "collected": res.testsRun, "ran": res.testsRun,
    "failures": len(res.failures), "errors": len(res.errors),
    "skipped": len(res.skipped),
    "unexpected_successes": len(res.unexpectedSuccesses),
    "expected_failures": len(res.expectedFailures),
    "total_seconds": round(total, 2),
    "slowest_30": [[k, round(v, 3)] for k, v in slow],
    "slowest_modules_25": [[k, round(v, 2)] for k, v in bymod_s],
    "failure_ids": [str(t) for t, _ in res.failures],
    "error_ids": [str(t) for t, _ in res.errors],
    "skipped_ids": [str(t) for t, _ in res.skipped][:40],
    "all_durations": {k: round(v, 3) for k, v in dur.items()},
}
OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps({k: v for k, v in out.items() if k != "all_durations"}, indent=2, ensure_ascii=False))
print("WROTE %s" % OUT, flush=True)
