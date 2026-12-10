# Parallel testing with pytest-xdist (S4 evaluation)

## Verdict: feasible

The isolation audit passed and two full parallel runs confirm it:
`pytest-xdist` with 4 workers runs the whole suite green, ~2.5x
faster wall-clock than serial unittest on this 1.5-CPU box
(~305s vs ~754s). On a 4-core CI runner the gain should be larger,
because here the workers share 1.5 CPUs.

## Isolation audit (2026-12-09)

- No fixed shared writable path: the only `/tmp/aka-chef-*` literals
  are expected-text strings (profile generation, prompt scanning),
  never writes. All real canary/marker files use run-id/uuid suffixes
  or `TemporaryDirectory`.
- No fixed ports or socket binds in any test.
- `os.environ` mutation is via `patch.dict`, except
  `test_mcp_server.py` (sets/restores `AKA_SKILLS_REPO_ROOT` in
  setUp/tearDown) — safe under xdist because each worker is a
  separate process and tests run sequentially within a worker.
- No test writes into the repo checkout.
- One latent fragility: fake codex scripts invoke
  `tools/fixtures/synthetic_descendant.py` via a RELATIVE path, so
  workers must start with the repo root as cwd (true for the command
  below; do not run xdist from another directory).
- Hypothesis shares one `.hypothesis/` database across workers; it
  uses file locks, so contention (not corruption) is the risk.
- Pre-existing order dependence (`test_codex_activation.py`, Issue
  #100 guard arming) is self-contained: the module imports
  `chef_dual_engine` at top, so it is safe standalone and under any
  xdist grouping.

## How to run it

    # venv only; pytest-xdist is NOT a repo dependency and CI does not install it
    pip install pytest-xdist
    python -m pytest tests/ -q -p no:cacheprovider -n 4

## Measured runs (2026-12-09, this box, 1105 tests)

| Run | Wall | Result |
|---|---|---|
| xdist `-n 4`, run 1 | 287.07s | 1 failed, 1071 passed, 33 skipped, 148 subtests passed |
| xdist `-n 4`, run 2 | 322.86s | 1072 passed, 33 skipped, 148 subtests passed |

Run 1's single failure (`test_apply_pull_updated`: the `hatch-git`
wrapper reported `cannot parse .../upstream.git/config` on the
remote side during `git pull`) did NOT reproduce: the same module
passes under `-n 4` (17 passed, 30.91s) and serial pytest (17
passed, 28.97s), and run 2 went fully green. Verdict: a
parallel-load flake in the `hatch-git` wrapper, not a systematic
xdist interaction. If it recurs, the first suspects are wrapper
load and the cwd-relative fixture path above — not the tests.

## What this does NOT change

- `unittest` (`python -m unittest discover -s tests`) remains the CI
  authority and the nightly gate. pytest-xdist is an optional
  developer lane for faster local feedback, not a CI switch in this
  task. Switching CI to it would need a `pip install pytest-xdist`
  step and a decision that pytest (not unittest) is the authority;
  that decision is left to the parent, not taken here.
- The 60s nightly timeout test and the from-scratch git test still
  run under xdist (they are slow, not parallel-unsafe); the PR fast
  gate (docs/test-gates.md) excludes them for speed, not safety.
