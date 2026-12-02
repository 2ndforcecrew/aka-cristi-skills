"""Fail-closed Codex probe identity and MCP configuration preflight.

Separates probe configuration and environment from everyday Codex settings.
This does NOT provide filesystem/network OS sandboxing.  Interactive auth must
be performed explicitly in a dedicated home; never copy host auth.json.

Proxy allowlist caveat: the minimal environment passes through the proxy
variables HTTP_PROXY, HTTPS_PROXY, ALL_PROXY and NO_PROXY when set, so a
probe can reach the model through the host egress proxy. The variables
themselves carry no credentials, but if an environment embeds credentials
in a proxy URL (e.g. http://user:password@proxy:port), those credentials
are passed through with the environment -- a known residual risk. Do not
log the values of these variables.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
import tomllib


class IsolationError(RuntimeError):
    """Preconditions for isolated execution were not met."""


def _resolved(path):
    return Path(path).expanduser().resolve()


# Exact text written to a fresh probe-home config.toml on Windows.
ELEVATED_SANDBOX_CONFIG_TEXT = "[windows]\nsandbox = \"elevated\"\n"


def ensure_elevated_sandbox_config(home, obj=None, *, platform=None):
    """Ensure the probe home selects the elevated Windows sandbox.

    Codex 0.169.0 on unelevated Windows cannot enforce deny-read rules
    with the default (unelevated restricted-token) sandbox backend: the
    CLI refuses to create a session at all instead of running
    unsandboxed. The elevated backend does enforce deny-read, so the
    canary profile -- which denies host-home and outside reads -- only
    works with ``[windows] sandbox = "elevated"`` in the probe home's
    config.toml (Issue #100, 2026-12-03: the 060c0bd canary went from
    exit 1 / sandbox error to a session start once this was set
    manually).

    Non-Windows platforms are untouched (the setting is Windows-only).
    Fail-closed: a config that already pins a different sandbox backend
    or legacy sandbox settings is refused, never silently rewritten.
    ``obj`` is the already-parsed config (None when the file does not
    exist yet). Returns the config path when a file was written, else
    None.
    """
    if (platform or sys.platform) != "win32":
        return None
    home = _resolved(home)
    config = home / "config.toml"
    if config.is_symlink():
        raise IsolationError("Symlinked probe configuration is not permitted")
    if obj is None and config.exists():
        try:
            obj = tomllib.loads(config.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, UnicodeError) as exc:
            raise IsolationError("Invalid probe configuration") from exc
    if obj is not None:
        lowered = {str(k).lower(): k for k in obj}
        if "sandbox_mode" in lowered or "sandbox_workspace_write" in lowered:
            raise IsolationError(
                "Probe config uses legacy sandbox settings incompatible "
                "with permission profiles; remove sandbox_mode / "
                "[sandbox_workspace_write] from %s" % config)
        if "windows" in lowered:
            windows = obj[lowered["windows"]]
            if not isinstance(windows, dict):
                raise IsolationError(
                    "Probe config [windows] is not a table: %s" % config)
            sandbox_keys = [k for k in windows if str(k).lower() == "sandbox"]
            if sandbox_keys:
                value = windows[sandbox_keys[0]]
                if value == "elevated":
                    return None
                raise IsolationError(
                    "Probe config sets [windows] sandbox = %r; the canary "
                    "profile needs \"elevated\" -- fix %s" % (value, config))
            raise IsolationError(
                "Probe config has a [windows] table without a sandbox key; "
                "add sandbox = \"elevated\" under [windows] in %s" % config)
        # No [windows] table: append one, preserving existing content.
        try:
            text = config.read_text(encoding="utf-8-sig")
        except OSError as exc:
            raise IsolationError(
                "Probe config unreadable: %s" % config) from exc
        if text and not text.endswith("\n"):
            text += "\n"
        text += ELEVATED_SANDBOX_CONFIG_TEXT
        try:
            config.write_text(text, encoding="utf-8")
            tomllib.loads(config.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, UnicodeError) as exc:
            raise IsolationError(
                "Could not update probe config: %s" % config) from exc
        return config
    try:
        config.write_text(ELEVATED_SANDBOX_CONFIG_TEXT, encoding="utf-8")
    except OSError as exc:
        raise IsolationError(
            "Could not write probe config: %s" % config) from exc
    return config


def probe_environment(workspace, *, environ=None):
    """Return dedicated CODEX_HOME and a minimal subprocess environment."""
    env = dict(os.environ if environ is None else environ)
    custom_home = env.get("AKA_CODEX_PROBE_HOME", "").strip()
    if not custom_home:
        raise IsolationError("AKA_CODEX_PROBE_HOME is not set")
    home = _resolved(custom_home)
    host_home = _resolved(Path.home() / ".codex")
    configured_host = env.get("CODEX_HOME")
    if home == host_home or (configured_host and home == _resolved(configured_host)):
        raise IsolationError("Probe home must differ from the existing host Codex home")
    if not home.is_dir() or home.is_symlink():
        raise IsolationError("Dedicated probe home does not exist")
    if home == workspace.resolve() or home in workspace.resolve().parents:
        raise IsolationError("Probe home must not be the workspace or its ancestor")
    config = home / "config.toml"
    if config.is_symlink():
        raise IsolationError("Symlinked probe configuration is not permitted")
    obj = None
    if config.exists():
        # utf-8-sig: a config written by Windows PowerShell / Notepad
        # carries a UTF-8 BOM, which tomllib.loads rejects outright
        # (Issue #100, 2026-12-03: the 060c0bd canary went NOT_RUN with
        # "Invalid probe configuration" on a BOM-prefixed file).
        try:
            obj = tomllib.loads(config.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, UnicodeError) as exc:
            raise IsolationError("Invalid probe configuration") from exc
        if any(str(k).lower().startswith(("mcp", "plugin", "hook")) for k in obj):
            raise IsolationError("MCP, plugin and hook registrations are forbidden")
    # On Windows the canary profile needs the elevated sandbox backend
    # (deny-read is unenforceable unelevated); no-op elsewhere.
    ensure_elevated_sandbox_config(home, obj)
    safe = {"CODEX_HOME": str(home)}
    for name in ("PATH", "Path", "SystemRoot", "SYSTEMROOT", "WINDIR", "TEMP",
                 "TMP", "TMPDIR", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
                 "COMSPEC", "PATHEXT",
                 # Egress proxy configuration (Issue #100 / attempt-4, -5):
                 # the verifier tool builds its subprocess environment
                 # here, and without these variables the Codex CLI
                 # cannot reach the model backend at all — every
                 # attempt-4/5 run died at "workspace routing discovery
                 # failed", while the identical call with the full
                 # ambient environment (ladder L4a–L4e, smoke tests)
                 # connects. These are the host's own egress settings,
                 # not probe secrets; isolation (dedicated CODEX_HOME,
                 # no MCP/plugin/hook registrations) is unchanged.
                 "HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy",
                 "ALL_PROXY", "all_proxy", "NO_PROXY", "no_proxy"):
        if env.get(name):
            safe[name] = env[name]
    return home, safe
