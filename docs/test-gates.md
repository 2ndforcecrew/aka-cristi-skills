# Test gates: PR fast gate + nightly full suite (S5)

## The two gates

| Gate | What runs | When | Measured (2026-12-10, this box) |
|---|---|---|---|
| PR fast gate | 1,036 fast tests (`python tests/run_fast_gate.py`) | every pull request | 41.7s (2026-12-10 rebase re-run; prior runs 246.9s / 91.5s, avg **169.2s** under load) |
| Nightly full suite | all 1,163 tests (`python -m unittest discover -s tests`) | 03:00 UTC daily + every push to main + every pull request | 629.5s (2026-12-10 rebase re-run, 0 failures, 33 skipped; prior 3-run avg **~876s**) |

The fast gate is a *subset*, not a replacement: the nightly runs
everything, including the 127 slow tests.

## What counts as slow

Two mechanisms, applied as a union (a test is slow if EITHER applies):

1. **Marked `@slow` in its file** — slow *by design*. Currently exactly
   two tests, both deliberately kept as proofs:
   - `test_verify_timeout_descendants...test_timeout_with_descendants_is_pass_nightly_60s`
     (the 60s real-time descendant-kill proof; the 2s mechanism test
     runs in the fast gate).
   - `test_repo_update...test_apply_pull_updated` (the one true-git
     end-to-end; the other repo_update tests share the class fixture).
   Add the marker when a test is slow by design, not by accident.
   The marker is a plain attribute (`fn.__slow__ = True`), set by an
   inline decorator in the test file — no shared import, so files stay
   runnable under both unittest and pytest.
2. **`tests/slow_tests.txt`** — every test that took >1.0s in the
   latest per-test timing run. Currently 128 tests, 636.4s of the
   715.8s timing-run total. Generated data, not hand-edited.

## Regenerating the slow list

After any S1–S3-scale speed change, re-run the timing and regenerate:

    python tools/suite_timing.py /tmp/perf-suite-timing.json
    python tools/gen_slow_list.py /tmp/perf-suite-timing.json 2026-12-10

(The timing runner measures per-test time with a `TestResult`
subclass so `setUpClass`/`tearDownClass` run correctly; a naive
per-test `TestCase.run()` loop skips `setUpClass` and errors every
test that relies on a class fixture — that bit the S5 timing run
once before the runner was fixed.)
Commit the regenerated `tests/slow_tests.txt` with the change that
caused the timing shift.

## The anti-rot rule

A red nightly **blocks the next PR merge until it is triaged**.
Slow tests are not allowed to rot silently in the nightly-only set:
the nightly failure is the signal, and the on-call/maintainer must
either fix the test or (with a written reason) move it to the fast
gate by making it fast. A test that is slow *and* red is not a
nightly problem — it is a merge blocker.

## CI wiring (`.github/workflows/tests.yml`)

- `on:` gains `schedule: cron '0 3 * * *'` (nightly) and
  `workflow_dispatch` (manual run).
- New `fast-gate` job (ubuntu-latest, PR + push): checks out, sets up
  Python 3.11, runs `python tests/run_fast_gate.py`.
- The `test` job's "Python regression suite" step runs on every pull
  request, on schedule, and on pushes to main. It used to be gated
  with `if: github.event_name != 'pull_request'`; that skip meant
  Windows/macOS-only failures surfaced only after merge (PR #125's
  CI was red on main for exactly this reason). The fast-gate job
  still gives the ~40s early signal on PRs.
- The artifact-upload step is gated with `if: always()` — the suite
  now produces `test-results.txt` on PRs too, so it is uploaded for
  the record on every run.
- Releases still require a green nightly plus the existing CI
  release checks.

## Parallel lane

pytest-xdist is an optional developer lane for faster local
feedback, not a CI switch: see `docs/parallel-testing.md`
(~2.5x wall on this box, `-n 4`, 1,163 tests). unittest remains the
CI authority.
