"""Regenerate tests/slow_tests.txt from a per-test timing JSON.

Input: the JSON written by the per-test timing runner (same shape as
/tmp/perf-suite.json: {"all_durations": {"test_x (mod.Class.test_x)": seconds}}).
Output: tests/slow_tests.txt -- one test id per line (id form:
mod.Class.test_x), threshold >1s, sorted slowest first.

Usage (from the repo root, after a fresh timing run):
    python tools/gen_slow_list.py <timing.json> <date>
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THRESHOLD = 1.0


def to_id(key):
    # "test_x (mod.Class.test_x)" -> "mod.Class.test_x"
    if key.endswith(")") and " (" in key:
        return key[key.rindex(" (") + 2:-1]
    return key


def main():
    timing_path, date = sys.argv[1], sys.argv[2]
    data = json.loads(Path(timing_path).read_text(encoding="utf-8"))
    slow = sorted(
        ((seconds, to_id(name))
         for name, seconds in data["all_durations"].items()
         if seconds > THRESHOLD),
        reverse=True)
    lines = [
        "# Generated slow-test list for the PR fast gate (S5).",
        "# Source: per-test timing run %s, threshold >%.1fs." % (date, THRESHOLD),
        "# Regenerate after S1-S3-scale changes with the timing runner,",
        "# then: python tools/gen_slow_list.py <timing.json> <date>",
        "# Tests marked @slow in their file are excluded by attribute,",
        "# not by this list (slow by design, e.g. the 60s nightly test).",
        "# Do not hand-edit this list: it is data, regenerated from timing.",
        "#",
        "# %d slow tests, %.1fs of %.1fs total in the source run." % (
            len(slow), sum(s for s, _ in slow), data["total_seconds"]),
        "",
    ]
    for seconds, test_id in slow:
        lines.append("# %.2fs" % seconds)
        lines.append(test_id)
    out = ROOT / "tests" / "slow_tests.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote %s: %d slow tests" % (out, len(slow)))


if __name__ == "__main__":
    main()
