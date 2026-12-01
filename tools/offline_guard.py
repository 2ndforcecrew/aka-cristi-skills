"""Forced offline isolation for test processes.

Regression guard for the 2026-12-01 incident: a runner refactor renamed
the function the tests mocked, so two tests executed the real Codex CLI
live and consumed model quota. Under a unittest process (and only
there), any attempt to spawn ``codex exec`` — the only model-consuming
subcommand the tools invoke — raises loudly instead of running it.
Read-only probes (``--version``, ``login status``) stay allowed: the
install CLI's tests legitimately exercise them against the real binary.
Fake ``codex`` scripts (temp dirs) and every other binary are
unaffected, and mocked tests never reach a real spawn at all.

Opt out with ``AKA_ALLOW_LIVE_CODEX=1`` for an explicitly live-marked
test run. The live probe (``python -m tools.verify_four_agents``) never
runs under unittest, so it is never guarded.
"""

import os
import shlex
import shutil
import subprocess

_MARKER = "_aka_offline_guard"
_REAL_CODEX = None


def _resolve(argv0):
    """Resolve *argv0* to a real path, or None if it cannot resolve."""
    if not isinstance(argv0, str) or not argv0:
        return None
    if os.sep in argv0 or (os.altsep and os.altsep in argv0):
        candidate = os.path.realpath(argv0)
    else:
        found = _REAL_WHICH(argv0)
        candidate = os.path.realpath(found) if found else None
    return candidate


# The real `which`, captured at import time so a test that patches
# shutil.which cannot redirect the guard's resolution.
_REAL_WHICH = shutil.which


def _strip_env_prefix(tokens):
    """Drop a leading ``env`` command and VAR=value assignments.

    Shell-string form only: ``FOO=1 codex exec`` and
    ``env FOO=1 codex exec`` would otherwise hide the binary behind
    the assignments. List form cannot carry shell env assignments, so
    it is never stripped.
    """
    i = 0
    if tokens and tokens[0] == "env":
        i = 1
    while i < len(tokens):
        name, sep, _ = tokens[i].partition("=")
        if sep and name and name.isidentifier():
            i += 1
        else:
            break
    return tokens[i:]


def _is_real_codex_exec(args):
    """True only for a real-``codex`` invocation whose subcommand is exec.

    ``codex exec`` is the only model-consuming subcommand the tools
    invoke; read-only probes (--version, login status) stay allowed so
    the install CLI's tests can keep exercising them.
    """
    if isinstance(args, (list, tuple)):
        tokens = list(args)
    elif isinstance(args, str):
        try:
            tokens = _strip_env_prefix(shlex.split(args))
        except ValueError:
            return False
    else:
        return False
    if len(tokens) < 2 or tokens[1] != "exec":
        return False
    if _REAL_CODEX is None:
        return False
    return _resolve(tokens[0]) == _REAL_CODEX


def install():
    """Arm the guard for this process. Idempotent; no-op outside unittest.

    Call at module import time from each runner module so the guard is
    armed whichever runner a test imports first.
    """
    global _REAL_CODEX
    if getattr(subprocess.Popen, _MARKER, False):
        return
    if os.environ.get("AKA_ALLOW_LIVE_CODEX") == "1":
        return
    import sys
    if "unittest" not in sys.modules:
        return
    real = _REAL_WHICH("codex")
    # Arm even when no real codex binary exists (CI runners): the
    # wrapper is a no-op then (_REAL_CODEX None never matches), but
    # the guard must not silently disarm on a host without the CLI
    # installed — test_guard_is_armed asserts the guard is armed, and
    # CI failed on exactly this (run 46685582674) because install()
    # returned early here.
    _REAL_CODEX = os.path.realpath(real) if real else None
    original_popen = subprocess.Popen
    original_run = subprocess.run

    def _guarded_popen(args, *popen_args, **popen_kwargs):
        if _is_real_codex_exec(args):
            raise RuntimeError(
                "refusing to execute the real Codex CLI (codex exec) in "
                "a test process (set AKA_ALLOW_LIVE_CODEX=1 to override)")
        return original_popen(args, *popen_args, **popen_kwargs)

    def _guarded_run(args, *run_args, **run_kwargs):
        if _is_real_codex_exec(args):
            raise RuntimeError(
                "refusing to execute the real Codex CLI (codex exec) in "
                "a test process (set AKA_ALLOW_LIVE_CODEX=1 to override)")
        return original_run(args, *run_args, **run_kwargs)

    _guarded_popen._aka_offline_guard = True
    _guarded_run._aka_offline_guard = True
    subprocess.Popen = _guarded_popen
    subprocess.run = _guarded_run
