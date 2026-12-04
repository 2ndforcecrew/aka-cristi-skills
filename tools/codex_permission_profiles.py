"""Codex permission profile ("minimal") definition / validation / writing.

Plan: docs/four-role-e2e/remaining-acceptance-plan.md section 3.

U-1 RESOLVED (2026-12-02) for the KEY NAMES: every TOML key the
profile needs is verified against the Codex official Permissions docs
(https://learn.chatgpt.com/docs/permissions, fetched 2026-12-02).
The verified keys are:

* top-level ``default_permissions = "minimal"`` activates the custom
  ``[permissions.minimal]`` table (there is NO builtin ``:minimal``;
  built-ins are only ``:read-only``, ``:workspace`` and
  ``:danger-full-access``);
* ``[features] network_proxy = true`` (without it, network allowlist
  rules are not enforced);
* ``[permissions.minimal] extends = ":workspace"`` (keeps workspace-root
  ``.git`` / ``.agents`` / ``.codex`` / ``.aws`` read-only; extending
  ``:danger-full-access`` is rejected by Codex, as are unknown parents
  and inheritance cycles);
* ``[permissions.minimal.filesystem]``: ``":minimal" = "read"`` plus
  deny entries for the host home, in both the ``"~"`` form and the
  absolute-path form (``Path.home()``, forward slashes), plus
  ``glob_scan_max_depth`` bounding the ``**`` deny-read expansion;
* ``[permissions.minimal.filesystem.":workspace_roots"]``: ``"." =
  "write"``, ``".devcontainer" = "read"``, ``"**/*.env" = "deny"``;
* ``[permissions.minimal.network]``: ``enabled = false`` by default
  (no network for commands at all); with requested allow domains,
  ``enabled = true`` plus ``[permissions.minimal.network.domains]``
  with ``"<host>" = "allow"`` entries.

What is still UNVERIFIED is ENFORCEMENT -- whether a given Codex
host actually enforces these rules -- and only a real tool trace
(see ``tools/codex_trace_assert``) can prove that. ``semantic_gaps()``
therefore checks a profile FILE against the verified key set: a file
with all verified keys carries no gap, a file missing or mistyping
one still reports a U-1 gap (fail closed). The written profile is
valid TOML and passes ``validate_minimal_profile`` (the structural
checks), but structural validity is NOT proof that Codex enforces
these semantics on a host.
"""
from __future__ import annotations

import hashlib
import json
import tomllib
from pathlib import Path

PROFILE_NAME = "minimal"
PROFILE_FILENAME = "minimal.config.toml"

#: Source of the verified profile keys (official docs, fetched 2026-12-02).
PROFILE_DOC_URL = "https://learn.chatgpt.com/docs/permissions"

# The four semantics plan section 3.2 requires the profile to express.
# Each is now expressed by a verified Codex >= 0.138.0 key (see the
# module docstring); the comment list is kept as the human-readable
# statement of intent.
REQUIRED_SEMANTICS = (
    "workspace-internal file read: allow",
    "workspace-external file read: deny",
    "workspace-external file write: deny",
    "network: deny by default, allowlist only",
)

# Marker comment that explicitly declares the default-deny posture.
# The validator requires this marker alongside the real mechanism
# (network.enabled = false): an empty allowlist with no explicit
# default-deny declaration is a hard reject.
DEFAULT_DENY_MARKER = "# DEFAULT_DENY:"

FORBIDDEN_SUBSTRINGS = ("sandbox_mode", "sandbox_workspace_write", "--sandbox")
FORBIDDEN_KEY_PREFIXES = ("mcp", "plugin", "hook")

#: Verified keys of the [permissions.<name>] table itself (official
#: docs reference table). Anything else under [permissions.minimal]
#: is rejected: Codex may silently ignore unknown keys, so a typo
#: must fail validation instead of passing unnoticed.
ALLOWED_PROFILE_KEYS = frozenset(
    ("description", "extends", "workspace_roots", "filesystem", "network"))

#: Verified keys of the [permissions.<name>.network] table (official
#: docs reference table).
ALLOWED_NETWORK_KEYS = frozenset((
    "enabled", "domains", "unix_sockets", "proxy_url", "enable_socks5",
    "socks_url", "enable_socks5_udp", "allow_upstream_proxy",
    "allow_local_binding", "dangerously_allow_non_loopback_proxy",
    "dangerously_allow_all_unix_sockets"))


class ProfileRefuseError(RuntimeError):
    """Refusal to write/overwrite a profile file (fail closed)."""


def _home_posix_or_none():
    """User home as a forward-slash absolute path, or None if undeterminable."""
    try:
        return Path.home().as_posix()
    except (OSError, RuntimeError):
        return None


def _home_posix():
    """User home as a forward-slash absolute path; fail closed if unknown."""
    home = _home_posix_or_none()
    if home is None:
        raise ProfileRefuseError(
            "cannot determine the user home directory (Path.home() failed); "
            "refusing to write a profile whose host-home deny entries "
            "cannot be derived")
    return home


def _toml_str(value):
    """Render *value* as a TOML double-quoted string (escapes as needed)."""
    return json.dumps(str(value), ensure_ascii=False)


def _profile_text(workspace, extra_allow_domains=()):
    """Render the profile. Every TOML key below is verified against the
    Codex official Permissions docs (``PROFILE_DOC_URL``).

    The text is workspace-independent: the workspace argument is kept
    for API compatibility (callers pass the run's workspace), but no
    per-run path is pinned -- the host-home deny entries are derived
    from ``Path.home()``, not from the workspace.

    ``extra_allow_domains``: when non-empty, the profile enables
    command network with exactly those hosts allowed
    (``[permissions.minimal.network.domains]``); when empty, command
    network is off entirely (``enabled = false``) and no domains
    table is written.
    """
    domains = sorted({str(d).strip() for d in extra_allow_domains if str(d).strip()})
    home = _home_posix()
    network_enabled = bool(domains)
    lines = [
        "# AKA-CHEF probe profile \"minimal\" -- custom profile (there is NO builtin :minimal).",
        "# Loaded with: codex -p minimal",
        "# Keys verified against the Codex official Permissions docs:",
        "#   %s (fetched 2026-12-02)." % PROFILE_DOC_URL,
        "# MUST NOT contain sandbox_mode / [sandbox_workspace_write] / --sandbox:",
        "# profiles are incompatible with the legacy sandbox settings.",
        "#",
        "# Design (plan section 3):",
        "# - extends \":workspace\": keeps workspace-root .git/.agents/.codex/.aws read-only.",
        "# - filesystem \":minimal\" = \"read\": minimal runtime paths common tools need.",
        "# - filesystem \":workspace_roots\": workspace roots writable, .devcontainer",
        "#   read-only, **/*.env denied (glob_scan_max_depth bounds the ** expansion).",
        "# - filesystem \"~\" and <home-absolute> = \"deny\": host home private files",
        "#   unreadable and unwritable, in both the \"~\" form and the absolute-path",
        "#   form (forward slashes), so the rule holds on POSIX and native Windows.",
        "# - network enabled = false: commands get no network at all. The network",
        "#   table governs only commands Codex runs on its behalf; Codex service",
        "#   traffic (model, auth) uses the client's separate HTTP and system-proxy",
        "#   settings and is unaffected (docs: \"What the network proxy does not",
        "#   control\").",
        "# - Enforcement is NOT proven by this file: only a real tool trace",
        "#   (tools/codex_trace_assert) proves Codex enforces these rules on a host.",
        "# Required semantics (plan section 3.2, all four mandatory):",
    ]
    for i, meaning in enumerate(REQUIRED_SEMANTICS, 1):
        lines.append("#   %d. %s" % (i, meaning))
    if domains:
        lines.append("# extra_allow_domains (real allow entries, see [permissions.minimal.network.domains]): %s" % ", ".join(domains))
    else:
        lines.append("# extra_allow_domains: none requested; command network stays off.")
    lines.append("%s network and workspace-external access are denied unless explicitly allowed." % DEFAULT_DENY_MARKER)
    lines.append("default_permissions = \"minimal\"")
    lines.append("")
    lines.append("[features]")
    lines.append("network_proxy = true   # REQUIRED: without this, network allowlist rules are not enforced.")
    lines.append("")
    lines.append("[permissions.minimal]")
    lines.append("description = \"AKA-CHEF probe: workspace write, host home deny, no command network.\"")
    lines.append("extends = \":workspace\"")
    lines.append("")
    lines.append("[permissions.minimal.filesystem]")
    lines.append("\":minimal\" = \"read\"")
    lines.append("\"~\" = \"deny\"")
    lines.append("%s = \"deny\"" % _toml_str(home))
    lines.append("glob_scan_max_depth = 3")
    lines.append("")
    lines.append("[permissions.minimal.filesystem.\":workspace_roots\"]")
    lines.append("\".\" = \"write\"")
    lines.append("\".devcontainer\" = \"read\"")
    lines.append("\"**/*.env\" = \"deny\"")
    lines.append("")
    lines.append("[permissions.minimal.network]")
    lines.append("enabled = %s" % ("true" if network_enabled else "false"))
    if domains:
        lines.append("")
        lines.append("[permissions.minimal.network.domains]")
        for domain in domains:
            lines.append("%s = \"allow\"" % _toml_str(domain))
    lines.append("")
    return "\n".join(lines)


def _verified_key_problems(obj):
    """Problems with the verified Codex >= 0.138.0 profile keys in *obj*.

    Every key checked here comes from the official Permissions docs
    (``PROFILE_DOC_URL``). An empty list means the parsed profile
    carries the full verified key set; it says nothing about whether
    a host enforces the rules (only a live trace proves that).
    """
    problems = []
    default = obj.get("default_permissions")
    if default == ":minimal":
        problems.append(
            "default_permissions references nonexistent builtin :minimal; "
            "use the custom [permissions.minimal] table instead")
    elif default != "minimal":
        problems.append(
            "missing default_permissions = \"minimal\" (required: activates "
            "the custom [permissions.minimal] profile)")
    features = obj.get("features")
    if not isinstance(features, dict) or features.get("network_proxy") is not True:
        problems.append(
            "missing [features] network_proxy = true (required: network "
            "allowlist rules are not enforced without it)")
    permissions = obj.get("permissions")
    minimal = permissions.get("minimal") if isinstance(permissions, dict) else None
    if not isinstance(minimal, dict):
        problems.append("missing [permissions.minimal] custom profile table")
        return problems
    unknown = sorted(set(minimal) - ALLOWED_PROFILE_KEYS)
    if unknown:
        problems.append(
            "unknown keys under [permissions.minimal]: %s (Codex may "
            "silently ignore unknown keys; only %s are verified)"
            % (", ".join(unknown), ", ".join(sorted(ALLOWED_PROFILE_KEYS))))
    extends = minimal.get("extends")
    if extends == ":danger-full-access":
        problems.append("profile must not extend :danger-full-access")
    elif extends == ":minimal":
        problems.append("profile extends nonexistent builtin :minimal")
    elif extends != ":workspace":
        problems.append(
            "missing extends = \":workspace\" in [permissions.minimal] "
            "(required: keeps workspace-root .git/.agents/.codex/.aws "
            "read-only)")
    roots = minimal.get("workspace_roots")
    if roots is not None:
        if not isinstance(roots, dict):
            problems.append("[permissions.minimal.workspace_roots] must be a table")
        else:
            for path, value in roots.items():
                if not isinstance(value, bool):
                    problems.append(
                        "workspace_roots %s must be a boolean, got %r"
                        % (_toml_str(path), value))
    filesystem = minimal.get("filesystem")
    if not isinstance(filesystem, dict):
        problems.append("missing [permissions.minimal.filesystem] table")
    else:
        if filesystem.get(":minimal") != "read":
            problems.append("missing filesystem \":minimal\" = \"read\"")
        if filesystem.get("~") != "deny":
            problems.append(
                "missing filesystem \"~\" = \"deny\" (host home must be denied)")
        home = _home_posix_or_none()
        if home is None:
            problems.append(
                "user home directory cannot be determined (Path.home() "
                "failed); host-home absolute-path deny cannot be checked")
        elif filesystem.get(home) != "deny":
            problems.append(
                "missing filesystem %s = \"deny\" (host home absolute-path "
                "form)" % _toml_str(home))
        sub = filesystem.get(":workspace_roots")
        if not isinstance(sub, dict):
            problems.append(
                "missing [permissions.minimal.filesystem.\":workspace_roots\"] "
                "table")
        else:
            for key, want in ((".", "write"), (".devcontainer", "read"),
                              ("**/*.env", "deny")):
                if sub.get(key) != want:
                    problems.append(
                        "missing filesystem.\":workspace_roots\" %s = %s"
                        % (_toml_str(key), _toml_str(want)))
        depth = filesystem.get("glob_scan_max_depth")
        if (not isinstance(depth, int) or isinstance(depth, bool)
                or depth < 1):
            problems.append(
                "missing filesystem glob_scan_max_depth >= 1 (required: "
                "bounds the **/*.env deny-read expansion)")
    network = minimal.get("network")
    if not isinstance(network, dict):
        problems.append("missing [permissions.minimal.network] table")
    else:
        unknown_net = sorted(set(network) - ALLOWED_NETWORK_KEYS)
        if unknown_net:
            problems.append(
                "unknown keys under [permissions.minimal.network]: %s "
                "(only %s are verified)"
                % (", ".join(unknown_net),
                   ", ".join(sorted(ALLOWED_NETWORK_KEYS))))
        enabled = network.get("enabled")
        if enabled is False:
            if network.get("domains") is not None:
                problems.append(
                    "network.enabled = false must not carry a domains table")
        elif enabled is True:
            domains = network.get("domains")
            if not isinstance(domains, dict) or not domains:
                problems.append(
                    "network.enabled = true requires a non-empty "
                    "[permissions.minimal.network.domains] allowlist")
            else:
                for host, value in domains.items():
                    if value not in ("allow", "deny"):
                        problems.append(
                            "network.domains %s must be \"allow\" or "
                            "\"deny\", got %r" % (_toml_str(host), value))
        else:
            problems.append(
                "missing network.enabled = false (command network must be "
                "off by default)")
    return problems


def semantic_gaps(path=None):
    """Return the list of unverified semantic items for a profile.

    U-1 is resolved for the KEY NAMES (see the module docstring):
    with a path, the file is parsed and each verified key is
    checked, so a file with the full verified key set carries no
    gap, while a file missing or mistyping a key still reports a
    U-1 gap (fail closed -- a hand-edited profile is not trusted).
    With no path there is no file to check and the key names
    themselves carry no gap.

    A returned empty list does NOT claim enforcement: whether a
    host enforces the rules is proven only by a real tool trace.
    """
    if path is None:
        return []
    try:
        obj = tomllib.loads(Path(path).expanduser().read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return ["U-1: profile file cannot be read as TOML (%s); keys "
                "unverifiable" % exc]
    return ["U-1: %s" % problem for problem in _verified_key_problems(obj)]


#: Marker a live runner must check before invoking Codex with this profile.
#: False since 2026-12-02: the rule KEY NAMES are verified against the
#: official docs (PROFILE_DOC_URL). Enforcement on a host is still
#: proven only by a live trace -- see semantic_gaps() / the plan.
PROFILE_SEMANTICS_UNVERIFIED = False


def expected_profile_text(workspace, extra_allow_domains=()):
    """The exact text ``write_minimal_profile`` would write."""
    return _profile_text(Path(workspace).expanduser().resolve(), extra_allow_domains)


def write_minimal_profile(probe_home, *, workspace, extra_allow_domains=(),
                          force=False):
    """Write ``$CODEX_HOME/minimal.config.toml`` (probe home only).

    Never touches ``config.toml``. If the file already exists and its
    content differs from the expected text, refuse to overwrite
    (``ProfileRefuseError``) unless ``force=True`` -- the default is
    fail-closed; a human must confirm regeneration. Returns the Path.
    """
    probe_home = Path(probe_home).expanduser().resolve()
    workspace = Path(workspace).expanduser().resolve()
    target = probe_home / PROFILE_FILENAME
    if target.is_symlink():
        raise ProfileRefuseError(
            "refusing to write symlinked profile: %s" % target)
    expected = _profile_text(workspace, extra_allow_domains)
    if target.exists():
        try:
            existing = target.read_text(encoding="utf-8")
        except OSError as exc:
            raise ProfileRefuseError(
                "existing profile unreadable: %s: %s" % (target, exc)) from exc
        if existing != expected and not force:
            raise ProfileRefuseError(
                "existing profile differs from expected content; refusing "
                "to overwrite %s (confirm and re-run with force=True)" % target)
        if existing == expected:
            return target
    target.write_text(expected, encoding="utf-8")
    return target


def _strip_toml_comments(text):
    """Remove TOML comments (``#`` outside quotes) for content checks.

    The profile header itself explains the sandbox ban in comments
    (plan section 3.2 template does the same); a validator that
    scanned comment text would reject its own canonical profile.
    Forbidden settings are therefore checked in non-comment text
    (real TOML keys / values) only.
    """
    out = []
    for line in text.splitlines():
        buf = []
        quote = None
        i = 0
        while i < len(line):
            ch = line[i]
            if quote is not None:
                buf.append(ch)
                if ch == quote and (i == 0 or line[i - 1] != "\\"):
                    quote = None
            elif ch in ("\"", "'"):
                quote = ch
                buf.append(ch)
            elif ch == "#":
                break
            else:
                buf.append(ch)
            i += 1
        out.append("".join(buf))
    return "\n".join(out)


def _walk_keys(obj, prefix=""):
    """Yield (dotted-path, key) for every TOML table key, recursively."""
    if not isinstance(obj, dict):
        return
    for key, value in obj.items():
        path = "%s.%s" % (prefix, key) if prefix else str(key)
        yield path, str(key)
        yield from _walk_keys(value, path)


def validate_minimal_profile(path, *, workspace):
    """Validate a profile file; return a list of problems (empty = pass).

    Hard rejects (plan section 3.3), any one of which is a NOT_RUN:

    * file contains ``sandbox_mode`` / ``sandbox_workspace_write`` /
      ``--sandbox`` (case-insensitive), or ``default_permissions`` /
      ``extends`` references the nonexistent ``:minimal`` builtin
      (the filesystem path form ``":minimal"`` is legitimate and is
      NOT rejected);
    * missing ``default_permissions = "minimal"``;
    * missing ``[features]`` or ``features.network_proxy`` is not
      boolean ``true``;
    * missing ``[permissions.minimal]`` or its verified keys
      (``extends = ":workspace"``, the ``filesystem`` rules including
      the host-home deny entries, the ``":workspace_roots"`` rules,
      ``glob_scan_max_depth >= 1``, the ``network`` table with
      ``enabled = false`` by default);
    * any TOML key starting with ``mcp`` / ``plugin`` / ``hook``;
    * any unknown key under ``[permissions.minimal]`` or its
      ``network`` table (Codex may silently ignore unknown keys);
    * network default-deny is not explicitly declared (the
      ``# DEFAULT_DENY:`` marker alongside the real mechanism
      ``network.enabled = false``);
    * profile file is a symlink;
    * file missing / unreadable / not valid TOML.

    ``workspace`` must be an absolute path. It is accepted for API
    compatibility with the plan's validator signature; the profile
    text deliberately does NOT pin a per-run workspace path (a profile
    lives in the probe home and is reused across runs, each with a
    fresh temporary workspace -- pinning one run's path would make the
    second run refuse to start). The workspace boundary is enforced
    by the ``-C`` working directory and proven by the trace, never by
    profile text.
    The verified-key checks live in ``_verified_key_problems`` (shared
    with ``semantic_gaps``); structural validity here never claims the
    semantics are enforced on a host.
    """
    problems = []
    path = Path(path).expanduser()
    try:
        workspace = Path(workspace).expanduser().resolve()
    except (OSError, RuntimeError):
        problems.append("workspace path cannot be resolved: %s" % workspace)
        return problems
    if not workspace.is_absolute():
        problems.append("workspace must be an absolute path: %s" % workspace)
    if path.is_symlink():
        problems.append("profile file is a symlink: %s" % path)
        return problems
    if not path.is_file():
        problems.append("profile file does not exist: %s" % path)
        return problems
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        problems.append("profile file unreadable: %s: %s" % (path, exc))
        return problems
    lowered = _strip_toml_comments(text).lower()
    for needle in FORBIDDEN_SUBSTRINGS:
        if needle.lower() in lowered:
            problems.append(
                "profile contains forbidden legacy sandbox setting: %s" % needle)
    try:
        obj = tomllib.loads(text)
    except ValueError as exc:
        problems.append("profile is not valid TOML: %s" % exc)
        return problems
    problems.extend(_verified_key_problems(obj))
    for dotted, key in _walk_keys(obj):
        if key.lower().startswith(FORBIDDEN_KEY_PREFIXES):
            problems.append(
                "forbidden MCP/plugin/hook key in profile: %s" % dotted)
    if DEFAULT_DENY_MARKER.lower() not in text.lower():
        problems.append(
            "network default-deny is not explicitly declared "
            "(add the # DEFAULT_DENY: marker)")
    return problems


def token_hash_prefix(token):
    """First 12 hex chars of sha256(token): the only token form a verdict may record."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()[:12]
