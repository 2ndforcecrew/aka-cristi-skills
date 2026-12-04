"""One-key entry for the remaining CHEF acceptance items (Issue #100,
plan section 10).

Subcommands: canary, timeout, natural-trigger, windows-interrupt,
mac-smoke; ``--all`` runs the platform's set. This module only does
preflight checks (plan section 10.2, in order) and dispatch -- it
contains no verdict logic of its own.

* Exit codes follow ``verify_four_agents.main``: PASS = 0, FAIL = 1,
  NOT_RUN / INCONCLUSIVE = 2. ``--all`` is 0 only when every item
  passes, 1 when any item fails, else 2; it prints a summary table.
* No retries: a timed-out item is never re-run by this entry (plan
  section 10.3); a fresh timeout run needs a new token/run_id, and
  ``--previous-run-id`` is recorded on the verdict for traceability.
* Tool modules are imported lazily inside each handler: if an
  implementer A/B module is not ready yet, that subcommand reports
  NOT_RUN (MODULE_NOT_AVAILABLE) instead of crashing the entry.
* On Linux (this VM) there is no live Codex: the live items
  (canary / timeout / natural-trigger) are recorded NOT_RUN with
  reason NO_LIVE_CODEX_ON_VM and never dispatched. windows-interrupt
  and mac-smoke dispatch to their tools, which carry their own
  platform guards.
"""
import argparse
import inspect
import json
import os
import re
import shutil
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

# Script-form bootstrap (same pattern as tools/verify_mac_final_sha.py):
# when run as ``py tools/remaining_acceptance.py`` the repo root is not
# on sys.path, so ``tools.*`` imports fail with ModuleNotFoundError --
# the import chain here reaches four_role_preflight ->
# codex_subagents -> tools.fs_safety, which has no script-form
# fallback (2026-12-02 Windows crash on ``--all``). Insert the repo
# root first; harmless under ``python -m tools.remaining_acceptance``
# or package import, where the root is already on the path.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

REPO_ROOT = Path(__file__).resolve().parents[1]
MIN_CODEX_VERSION = (0, 138, 0)
LIVE_ITEMS = ("canary", "timeout", "natural-trigger")
ALL_ITEMS_WINDOWS = ("canary", "timeout", "natural-trigger",
                     "windows-interrupt")
ALL_ITEMS_MACOS = ("canary", "timeout", "natural-trigger", "mac-smoke")

_TOOL_MODULES = {
    "canary": "tools.verify_canary_isolation",
    "timeout": "tools.verify_timeout_descendants",
    "natural-trigger": "tools.verify_natural_trigger",
    "windows-interrupt": "tools.verify_windows_interrupt_recovery",
    "mac-smoke": "tools.verify_mac_final_sha",
}

_VERSION_RE = re.compile(
    r"codex-cli\s+(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?"
    r"(?:\+[0-9A-Za-z.-]+)?")


def parse_codex_version(text):
    """Parse ``codex-cli <semver>``; return (core, prerelease) or None.

    *core* is a (major, minor, patch) int tuple; *prerelease* is a
    tuple of identifiers (or None for a release). ``0.164.0-alpha.9``
    and ``0.167.0`` both parse; anything else returns None.
    """
    if not isinstance(text, str):
        return None
    match = _VERSION_RE.fullmatch(text.strip())
    if not match:
        return None
    core = tuple(int(match.group(i)) for i in (1, 2, 3))
    raw_pre = match.group(4)
    if raw_pre is None:
        return core, None
    return core, tuple(raw_pre.split("."))


def _prerelease_key(prerelease):
    """Semver prerelease comparison key (numeric < alphanumeric)."""
    key = []
    for ident in prerelease:
        if ident.isdigit():
            key.append((0, int(ident), ""))
        else:
            key.append((1, 0, ident))
    return tuple(key)


def version_meets_minimum(text, minimum=MIN_CODEX_VERSION):
    """True when *text* parses as codex-cli >= *minimum*.

    Core versions compare numerically; a prerelease of the minimum
    core (e.g. ``0.138.0-alpha.1``) is below the ``0.138.0`` release,
    while ``0.164.0-alpha.9`` passes because its core is higher.
    Unparseable text fails closed.
    """
    parsed = parse_codex_version(text)
    if parsed is None:
        return False
    core, prerelease = parsed
    if core != tuple(minimum):
        return core > tuple(minimum)
    return prerelease is None


def _repo_sha():
    try:
        return subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            text=True, stdin=subprocess.DEVNULL, timeout=30).strip()
    except (OSError, subprocess.SubprocessError):
        return "UNKNOWN"


# --- Preflight steps (plan section 10.2, in order; each short-circuits) ---

def _check_probe_home(workspace, codex_home_arg):
    """Step 1: AKA_CODEX_PROBE_HOME set, exists, != host home.

    Returns (ok, base_or_None, reason_or_None, probe_env_or_None).
    """
    try:
        from tools.codex_probe_isolation import IsolationError, probe_environment
    except ModuleNotFoundError:
        from codex_probe_isolation import IsolationError, probe_environment
    try:
        base, probe_env = probe_environment(Path(workspace).resolve())
    except IsolationError as exc:
        return False, None, str(exc), None
    if (codex_home_arg is not None
            and Path(codex_home_arg).expanduser().resolve() != base):
        return False, base, ("CODEX_HOME_MISMATCH: --codex-home does not "
                             "match AKA_CODEX_PROBE_HOME"), probe_env
    return True, base, None, probe_env


def _check_profile(probe_home):
    """Step 2: minimal.config.toml passes validate_minimal_profile.

    The validator deliberately does NOT pin a per-run workspace path
    (a profile lives in the probe home and is reused across runs);
    any problem it reports fails this step. When the profile file
    does not exist yet, the operator creates it first -- e.g. via
    ``tools.codex_permission_profiles.write_minimal_profile`` -- or
    by running the canary tool directly. Note: running the canary item
    through this entry cannot create it, because this precheck requires
    the profile to exist before dispatch.
    """
    try:
        from tools.codex_permission_profiles import validate_minimal_profile
    except ImportError:
        try:
            from codex_permission_profiles import validate_minimal_profile
        except ImportError:
            return False, "PROFILE_MODULE_NOT_AVAILABLE"
    path = Path(probe_home) / "minimal.config.toml"
    try:
        problems = validate_minimal_profile(path, workspace=probe_home)
    except Exception as exc:
        return False, "PROFILE_VALIDATION_ERROR:%s" % type(exc).__name__
    if problems:
        return False, "PROFILE_INVALID: %s" % "; ".join(problems)
    return True, None


def _check_codex_version(codex_bin, probe_env):
    """Step 3: codex --version parses and is >= 0.138.0."""
    try:
        from tools.verify_four_agents import decode_output
    except ModuleNotFoundError:
        from verify_four_agents import decode_output
    exe = shutil.which(codex_bin)
    if not exe:
        return False, "UNKNOWN", "CODE_BINARY_MISSING"
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True,
                              timeout=10, check=False, env=probe_env,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return False, "UNKNOWN", "CODE_VERSION_UNKNOWN"
    text = decode_output(proc.stdout).strip()
    if proc.returncode != 0 or parse_codex_version(text) is None:
        return False, "UNKNOWN", "CODE_VERSION_UNKNOWN"
    if not version_meets_minimum(text):
        return False, text, "CODE_VERSION_TOO_OLD"
    return True, text, None


def _check_login(exe, probe_env):
    """Step 4: codex login status exits 0 (scrubbed env)."""
    if exe is None:
        return False, "LOGIN_MISSING"
    try:
        proc = subprocess.run([exe, "login", "status"], capture_output=True,
                              timeout=20, check=False, env=probe_env,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return False, "LOGIN_MISSING"
    return (proc.returncode == 0,
            None if proc.returncode == 0 else "LOGIN_MISSING")


def _check_roles(probe_home, codex_bin):
    """Step 5: four role TOMLs installed and valid (preflight READY)."""
    try:
        from tools.four_role_preflight import run as preflight_run
    except ModuleNotFoundError:
        from four_role_preflight import run as preflight_run
    try:
        result = preflight_run(codex_home=probe_home, codex_bin=codex_bin)
    except Exception as exc:
        return False, "PREFLIGHT_ERROR:%s" % type(exc).__name__, []
    if result.get("status") != "READY":
        return False, ("PREFLIGHT_BLOCKED: %s"
                       % ", ".join(result.get("failed_checks", []))), \
            result.get("failed_checks", [])
    return True, None, []


def _check_item_extras(item, args):
    """Step 6: per-item extras (fixture / --previous presence)."""
    if item == "timeout":
        fixture = (REPO_ROOT / "tools" / "fixtures"
                   / "synthetic_descendant.py")
        if not fixture.is_file():
            return False, "TIMEOUT_FIXTURE_MISSING: %s" % fixture
        try:
            import py_compile
            py_compile.compile(str(fixture), doraise=True)
        except (OSError, py_compile.PyCompileError) as exc:
            return False, "TIMEOUT_FIXTURE_INVALID: %s" % exc
    if item == "windows-interrupt":
        if args.previous is None:
            return False, "PREVIOUS_REQUIRED: --previous <previous checkout> is required"
        if not Path(args.previous).expanduser().is_dir():
            return False, "PREVIOUS_PATH_INVALID: %s" % args.previous
    return True, None


def preflight_checks(item, *, codex_bin="codex", codex_home_arg=None,
                     args=None):
    """Run plan section 10.2 steps in order; short-circuit on failure.

    Returns {"status": "READY"|"NOT_RUN", "reason", "failed_step",
    "probe_home", "codex_version"}.
    """
    out = {"status": "READY", "reason": None, "failed_step": None,
           "probe_home": None, "codex_version": None}
    ok, base, reason, probe_env = _check_probe_home(
        Path.cwd(), codex_home_arg)
    if not ok:
        return {**out, "status": "NOT_RUN", "reason": reason,
                "failed_step": "probe_home"}
    out["probe_home"] = str(base)
    ok, reason = _check_profile(base)
    if not ok:
        return {**out, "status": "NOT_RUN", "reason": reason,
                "failed_step": "profile"}
    exe = shutil.which(codex_bin)
    ok, version, reason = _check_codex_version(codex_bin, probe_env)
    out["codex_version"] = version
    if not ok:
        return {**out, "status": "NOT_RUN", "reason": reason,
                "failed_step": "codex_version"}
    ok, reason = _check_login(exe, probe_env)
    if not ok:
        return {**out, "status": "NOT_RUN", "reason": reason,
                "failed_step": "login"}
    ok, reason, _failed = _check_roles(base, codex_bin)
    if not ok:
        return {**out, "status": "NOT_RUN", "reason": reason,
                "failed_step": "roles"}
    if args is not None:
        ok, reason = _check_item_extras(item, args)
        if not ok:
            return {**out, "status": "NOT_RUN", "reason": reason,
                    "failed_step": "item_extras"}
    return out


# --- Dispatch ---

def _import_tool(item):
    """Lazy import of the item's tool module (None when not ready)."""
    name = _TOOL_MODULES[item]
    try:
        return __import__(name, fromlist=["run"])
    except ImportError:
        short = name.split(".")[-1]
        try:
            return __import__(short, fromlist=["run"])
        except ImportError:
            return None


def _call_with_offered(fn, offered):
    """Call *fn* with the subset of *offered* kwargs it accepts."""
    try:
        params = inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return fn(**offered)
    if any(p.kind == inspect.Parameter.VAR_KEYWORD
           for p in params.values()):
        return fn(**offered)
    return fn(**{k: v for k, v in offered.items() if k in params})


def _run_item(item, args, out_dir):
    """Run one item; return its verdict dict (and write its file)."""
    sha = _repo_sha()
    stamp = uuid.uuid4().hex[:8]
    verdict_path = Path(out_dir) / ("%s-%s-%s.json" % (item, sha, stamp))
    events_path = Path(out_dir) / ("%s-%s-%s.events.jsonl" % (item, sha, stamp))
    verdict = {"tool": "remaining_acceptance", "item": item,
               "checked_at": datetime.now(timezone.utc).isoformat(),
               "repo_sha": sha, "status": "NOT_RUN",
               "verdict_file": str(verdict_path),
               "events_file": str(events_path)}
    # Linux VM: no live Codex -- record NOT_RUN, never dispatch.
    if item in LIVE_ITEMS and not (os.name == "nt"
                                   or sys.platform == "darwin"):
        verdict["reason"] = ("NO_LIVE_CODEX_ON_VM: live Codex runs are "
                             "not available on this Linux VM")
        return _write_verdict(verdict, verdict_path)
    preflight = preflight_checks(
        item, codex_bin=args.codex_bin, codex_home_arg=args.codex_home,
        args=args)
    verdict["preflight"] = {k: preflight[k] for k in
                            ("status", "reason", "failed_step",
                             "codex_version")}
    if preflight["status"] != "READY":
        verdict["reason"] = preflight["reason"]
        return _write_verdict(verdict, verdict_path)
    module = _import_tool(item)
    if module is None or not hasattr(module, "run"):
        verdict["reason"] = ("MODULE_NOT_AVAILABLE: %s (implementer "
                             "module not ready yet)" % _TOOL_MODULES[item])
        return _write_verdict(verdict, verdict_path)
    probe_home = Path(preflight["probe_home"])
    offered = {"timeout": args.timeout, "codex_bin": args.codex_bin,
               "codex_home": probe_home, "role_source": args.role_source,
               "events_file": events_path}
    offered = {k: v for k, v in offered.items() if v is not None}
    try:
        if item == "windows-interrupt":
            result = module.run(args.previous)
        elif item == "mac-smoke":
            result = _call_with_offered(module.run, offered)
        else:
            result = _call_with_offered(module.run, offered)
    except TypeError as exc:
        verdict["reason"] = ("TOOL_SIGNATURE_MISMATCH: %s.%s does not "
                             "accept the offered arguments (%s)"
                             % (_TOOL_MODULES[item], "run",
                                type(exc).__name__))
        return _write_verdict(verdict, verdict_path)
    except Exception as exc:  # Tool blew up: FAIL, type name only.
        verdict["status"] = "FAIL"
        verdict["reason"] = "TOOL_ERROR:%s" % type(exc).__name__
        return _write_verdict(verdict, verdict_path)
    if not isinstance(result, dict) or "status" not in result:
        verdict["status"] = "FAIL"
        verdict["reason"] = "TOOL_ERROR: tool returned no verdict dict"
        return _write_verdict(verdict, verdict_path)
    verdict = {**verdict, **result, "item": item,
               "verdict_file": str(verdict_path)}
    if "events_file" not in result or result.get("events_file") is None:
        verdict["events_file"] = (str(events_path)
                                  if item != "windows-interrupt" else None)
    if item == "timeout":
        verdict["previous_run_id"] = args.previous_run_id
    return _write_verdict(verdict, verdict_path)


def _write_verdict(verdict, path):
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps(verdict, indent=2,
                                        ensure_ascii=False) + "\n",
                              encoding="utf-8")
    except OSError as exc:
        print("warning: verdict file could not be written: %s: %s"
              % (path, exc), file=sys.stderr)
    return verdict


def _exit_for(status):
    if status == "PASS":
        return 0
    if status in ("NOT_RUN", "INCONCLUSIVE"):
        return 2
    return 1


def _print_summary(results):
    print("\n%-18s %-14s %s" % ("item", "status", "verdict"))
    for item, verdict in results:
        print("%-18s %-14s %s" % (item, verdict.get("status"),
                                  verdict.get("verdict_file")))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="One-key entry for the remaining CHEF acceptance "
                    "items (Issue #100). Runs preflight checks, then "
                    "dispatches each item to its tool.")
    parser.add_argument("--all", action="store_true",
                        help="run the platform's item set")
    parser.add_argument("--out", type=Path,
                        default=REPO_ROOT / "docs" / "four-role-e2e",
                        help="directory for verdict + events files "
                             "(default: docs/four-role-e2e/)")
    parser.add_argument("--timeout", type=int, default=None,
                        help="per-item timeout in seconds (default: each "
                             "tool's own default)")
    parser.add_argument("--codex-bin", default="codex")
    parser.add_argument("--codex-home", type=Path,
                        help="must equal AKA_CODEX_PROBE_HOME")
    parser.add_argument("--role-source", type=Path)
    parser.add_argument("--previous", type=Path,
                        help="previous-release checkout (windows-interrupt)")
    parser.add_argument("--previous-run-id", default=None,
                        help="previous timeout run id, for traceability "
                             "(timeout item only; no retry is offered)")
    parser.add_argument("item", nargs="?",
                        choices=list(_TOOL_MODULES))
    args = parser.parse_args(argv)
    if args.all and args.item:
        parser.error("--all and a single item are mutually exclusive")
    if not args.all and not args.item:
        parser.error("give --all or one item: %s"
                     % ", ".join(_TOOL_MODULES))
    if args.timeout is not None and not 30 <= args.timeout <= 1800:
        parser.error("--timeout outside allowed 30..1800 seconds")
    out_dir = Path(args.out)
    if args.all:
        if os.name == "nt":
            items = ALL_ITEMS_WINDOWS
        elif sys.platform == "darwin":
            items = ALL_ITEMS_MACOS
        else:
            items = LIVE_ITEMS
        results = []
        for item in items:
            results.append((item, _run_item(item, args, out_dir)))
        _print_summary(results)
        if all(v.get("status") == "PASS" for _, v in results):
            return 0
        if any(v.get("status") == "FAIL" for _, v in results):
            return 1
        return 2
    verdict = _run_item(args.item, args, out_dir)
    print(json.dumps(verdict, indent=2, ensure_ascii=False) + "\n", end="")
    return _exit_for(verdict.get("status"))


if __name__ == "__main__":
    raise SystemExit(main())
