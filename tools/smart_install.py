"""Preview-first CHEF dependency and installation coordinator.

Run from a reviewed source checkout. No system-wide Python changes, no TLS
bypass, no model quota, no account changes. OS bootstrap is a separate layer.
"""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import platform
import shutil
import ssl
import subprocess
import sys

from tools import quick_install, system_dependencies, install_transaction, installer_runtime, update_repair

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ("core", "pytest", "node-test", "mcp", "all")


def python_in(root):
    return root / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def locate_codex():
    found = shutil.which("codex")
    if found:
        return found
    if sys.platform == "darwin":
        bundled = Path("/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex")
        if bundled.is_file() and os.access(bundled, os.X_OK):
            return str(bundled)
    return None


def plan(profile):
    if profile not in PROFILES:
        raise ValueError("unknown profile")
    paths = ssl.get_default_verify_paths()
    return {
        "os": platform.system(), "arch": platform.machine(),
        "python": sys.executable, "python_supported": sys.version_info >= (3, 11),
        "git": shutil.which("git"), "codex": locate_codex(),
        "node": shutil.which("node"),
        "ssl_default_cafile": paths.cafile,
        "ssl_default_capath": paths.capath,
        "profile": profile,
        "requires_node": profile in ("node-test", "all"),
        "requires_pytest": profile in ("pytest", "all"),
        "requires_mcp": profile in ("mcp", "all"),
    }


def call(argv, *, timeout=300):
    print("[CHEF] " + str(Path(argv[0]).name) + ": " + " ".join(argv[1:]), file=sys.stderr, flush=True)
    try:
        cp = subprocess.run(argv, cwd=ROOT, capture_output=True, text=True,
                            errors="replace", timeout=timeout, check=False)
        return cp.returncode == 0, (cp.stdout + "\n" + cp.stderr)[-4000:]
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, type(exc).__name__


def retry_with_local_ca(argv, details, *, runtime=None, on_repair=None):
    """Use an existing trusted bundle, never disable certificate validation."""
    if "CERTIFICATE_VERIFY_FAILED" not in details:
        return False, details
    bundle = update_repair.trusted_ca_bundle()
    if bundle is None:
        return False, details
    if runtime is not None:
        # A failed pip run is never retried against its partially built environment.
        ok, _ = call([sys.executable, "-m", "venv", "--clear", str(runtime)])
        if not ok:
            return False, "RUNTIME_BOOTSTRAP_FAILED"
    if on_repair is not None:
        on_repair()
    return call([*argv[:3], "--cert", bundle[0], *argv[3:]])


def _dependency_diagnostic(output):
    if "CERTIFICATE_VERIFY_FAILED" in output:
        return "TLS_VERIFY_FAILED"
    if output in ("TimeoutExpired", "RUNTIME_BOOTSTRAP_FAILED"):
        return output
    return "INSTALL_FAILED"


def missing_dependencies(env):
    missing = [name for name in ("git", "codex") if not env[name]]
    if not env["python_supported"]:
        missing.append("python")
    if env["requires_node"] and not env["node"]:
        missing.append("node")
    return missing


def setup(*, profile="core", apply=False, install_dependencies=False,
          codex_home=None, skills_root=None, progress=None):
    system_dependencies.refresh_search_path()
    report = {"environment": plan(profile), "status": "PREVIEW", "activation": "NOT_RUN"}
    env = report["environment"]
    home = install_transaction._safe(codex_home) if codex_home is not None else Path(quick_install.chef_global_rules.destination()).parent
    skills = install_transaction._safe(skills_root) if skills_root is not None else quick_install.skill_installer.root_for("codex")
    pending = install_transaction.pending(home)
    if pending:
        if not apply:
            report.update(status="RECOVERY_REQUIRED", journals=pending)
            return report
        recovery = install_transaction.recover_pending(home, skills, consent=True)
        report["recovery"] = recovery
        if progress is not None:
            progress(recovery["status"].lower())
        if recovery["status"] not in ("RECOVERED_ROLLED_BACK", "NO_PENDING_TRANSACTION"):
            report["status"] = recovery["status"]
            return report
    report["configuration"] = quick_install.execute(codex_home=codex_home, skills_root=skills_root)
    missing = missing_dependencies(env)
    if missing:
        report["system_dependencies"] = system_dependencies.provision(
            env.get("os", platform.system()), missing)
    if not apply:
        return report
    if missing and install_dependencies:
        if "python" in missing:
            report.update(status="PYTHON_BOOTSTRAP_REQUIRED", missing=missing)
            return report
        provision = system_dependencies.provision(env.get("os", platform.system()),
                                                  missing, apply=True)
        report["system_dependencies"] = provision
        if provision["status"] != "COMMANDS_COMPLETED_RECHECK_REQUIRED":
            report.update(status=provision["status"], missing=missing)
            return report
        system_dependencies.refresh_search_path()
        env = plan(profile)
        report["environment"] = env
        missing = missing_dependencies(env)
    if missing:
        report.update(status="DEPENDENCY_REQUIRED", missing=missing)
        return report
    # Every dependency environment is isolated. Never replace an existing env.
    # Keep successful env at its original path: venv launchers are not relocatable.
    with ExitStack() as runtime_scope:
        retain_runtime = None
        if env["requires_pytest"] or env["requires_mcp"]:
            runtime, retain_runtime, recovered = runtime_scope.enter_context(installer_runtime.provision(Path.home()))
            if recovered:
                report["interrupted_runtimes_removed"] = recovered
            ok, details = call([sys.executable, "-m", "venv", str(runtime)])
            py = str(python_in(runtime))
            if ok:
                packages = []
                if env["requires_pytest"]:
                    packages.append("pytest>=8,<10")
                if env["requires_mcp"]:
                    packages.append(str(ROOT) + "[mcp]")
                command = [py, "-m", "pip", "--isolated", "install",
                           "--index-url", "https://pypi.org/simple",
                           "--disable-pip-version-check", "--retries", "0", "--timeout", "20", *packages]
                ok, details = call(command)
                if not ok and "CERTIFICATE_VERIFY_FAILED" in details:
                    report["tls_repairs"] = []
                    ok, details = retry_with_local_ca(command, details, runtime=runtime,
                        on_repair=lambda: report["tls_repairs"].append("TRUSTED_CA_RETRY"))
            if not ok:
                report.update(status="DEPENDENCY_INSTALL_FAILED",
                              diagnostic=_dependency_diagnostic(details))
                return report
            for module in (["pytest"] if env["requires_pytest"] else []) + (["mcp.server.fastmcp"] if env["requires_mcp"] else []):
                ok, details = call([py, "-c", "import " + module])
                if not ok:
                    report.update(status="DEPENDENCY_VERIFY_FAILED", module=module)
                    return report
            report["runtime_python"] = py
        ok, _ = call([env["codex"], "--version"], timeout=30)
        if not ok:
            report.update(status="CODEX_PROBE_FAILED")
            return report
        if env["requires_node"]:
            ok, _ = call([env["node"], "--version"], timeout=30)
            if not ok:
                report.update(status="NODE_PROBE_FAILED")
                return report
        transaction_plan = install_transaction.preview(ROOT, home, skills, names=quick_install.SKILLS)
        result = install_transaction.install(transaction_plan, consent=True, progress=progress)
        report["configuration"] = result
        report["status"] = result["status"]
        if result["status"] == "FILES_VERIFIED":
            if retain_runtime is not None:
                retain_runtime()
            ok, _ = call([env["codex"], "login", "status"], timeout=30)
            report["login"] = "SIGNED_IN" if ok else "SIGN_IN_REQUIRED_OR_UNAVAILABLE"
        return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES, default="core")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--install-dependencies", action="store_true",
                        help="authorize fixed OS package-manager installs with --apply")
    parser.add_argument("--codex-home", type=Path)
    parser.add_argument("--skills-root", type=Path)
    args = parser.parse_args(argv)
    if args.install_dependencies and not args.apply:
        parser.error("--install-dependencies requires --apply")
    try:
        def progress(event):
            print("[CHEF] " + event.replace("_", " ").replace(":", " "), file=sys.stderr, flush=True)
        report = setup(**vars(args), progress=progress)
    except (OSError, ValueError, KeyError) as exc:
        report = {"status": "BLOCKED", "reason": type(exc).__name__, "detail": str(exc)}
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 0 if report["status"] in ("PREVIEW", "FILES_VERIFIED") else 1


if __name__ == "__main__":
    raise SystemExit(main())
