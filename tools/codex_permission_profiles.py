"""Codex permission profile ("minimal") definition / validation / writing.

Plan: docs/four-role-e2e/remaining-acceptance-plan.md section 3.

U-1 (UNRESOLVED): the exact TOML key names / rule syntax for
``[permissions.minimal]`` (read / write / network allow-deny rules)
have NO instance anywhere in this repository (repo-wide grep for
"permissions" finds only unrelated fields and ``--allow-host-permissions``).
This module therefore does NOT invent rule keys. The profile it writes
contains only two verified facts:

* ``[features] network_proxy = true`` (fact 3: without it, network
  allowlist rules are not enforced), and
* a ``[permissions.minimal]`` table whose body is semantic comments
  stating the four required meanings (plan section 3.2) plus an explicit
  ``# DEFAULT_DENY`` marker.

The rule keys themselves are a semantic gap: see
``semantic_gaps()`` / ``PROFILE_SEMANTICS_UNVERIFIED``. A canary live
run must treat a non-empty gap list as NOT_RUN (do not guess keys, do
not run a canary against an unverified profile); natural-trigger and
timeout runs record the gap (``profile_semantics: UNVERIFIED_U1``)
without blocking, because their verdicts rest on trace evidence, not
on profile semantics. The written profile is
valid TOML and passes ``validate_minimal_profile`` (the structural
checks), but structural validity is NOT proof that Codex enforces
these semantics -- only a real trace (see ``tools/codex_trace_assert``)
can prove that.
"""
from __future__ import annotations

import hashlib
import tomllib
from pathlib import Path

PROFILE_NAME = "minimal"
PROFILE_FILENAME = "minimal.config.toml"

# U-1: the four semantics plan section 3.2 requires the profile to
# express. Their exact Codex 0.138+ TOML key names are UNVERIFIED --
# no key below is presented as a real Codex rule key.
REQUIRED_SEMANTICS = (
    "workspace-internal file read: allow",
    "workspace-external file read: deny",
    "workspace-external file write: deny",
    "network: deny by default, allowlist only",
)

# Marker comment that explicitly declares the default-deny posture.
# The validator requires this marker when no verified network allowlist
# key exists (plan section 3.3: an empty allowlist with no explicit
# default-deny declaration is a hard reject).
DEFAULT_DENY_MARKER = "# DEFAULT_DENY:"
FORBIDDEN_SUBSTRINGS = ("sandbox_mode", "sandbox_workspace_write", "--sandbox")
FORBIDDEN_KEY_PREFIXES = ("mcp", "plugin", "hook")


class ProfileRefuseError(RuntimeError):
    """Refusal to write/overwrite a profile file (fail closed)."""


def _profile_text(workspace, extra_allow_domains=()):
    """Render the profile. Only verified facts become TOML keys.

    ``extra_allow_domains`` is recorded as a comment only: there is no
    verified TOML key for a network allowlist (U-1), so inventing one
    (e.g. ``allowed_domains``) would be guessing at Codex syntax.
    """
    domains = sorted({str(d).strip() for d in extra_allow_domains if str(d).strip()})
    lines = [
        "# AKA-CHEF probe profile \"minimal\" -- custom profile (there is NO builtin :minimal).",
        "# Loaded with: codex -p minimal",
        "# MUST NOT contain sandbox_mode / [sandbox_workspace_write] / --sandbox:",
        "# profiles are incompatible with the legacy sandbox settings (plan fact 2).",
        "#",
        "# U-1 UNRESOLVED: the exact TOML key names / rule syntax for",
        "# [permissions.minimal] have no instance in this repository and",
        "# were NOT verified against Codex >= 0.138.0 documentation.",
        "# The rules below are SEMANTIC COMMENTS ONLY -- they are not",
        "# enforceable Codex configuration until the real keys are",
        "# verified on a live host. Do not treat this file as proof",
        "# that Codex enforces these semantics; only a real tool trace",
        "# (tools/codex_trace_assert) can prove enforcement.",
        "# Required semantics (plan section 3.2, all four mandatory):",
    ]
    for i, meaning in enumerate(REQUIRED_SEMANTICS, 1):
        lines.append("#   %d. %s" % (i, meaning))
    lines.append("# Workspace for this run: any temporary workspace passed via -C")
    if domains:
        lines.append("# extra_allow_domains (requested, NOT a verified TOML key): %s" % ", ".join(domains))
    else:
        lines.append("# extra_allow_domains: none requested")
    lines.append("%s network and workspace-external access are denied unless explicitly allowed." % DEFAULT_DENY_MARKER)
    lines.append("")
    lines.append("[features]")
    lines.append("network_proxy = true   # REQUIRED: without this, network allowlist rules are not enforced (plan fact 3).")
    lines.append("")
    lines.append("[permissions.minimal]")
    lines.append("# --- rule keys intentionally NOT written: U-1 unresolved ---")
    lines.append("# 1. workspace-internal file read: allow")
    lines.append("# 2. workspace-external file read: deny (especially host home / private files)")
    lines.append("# 3. workspace-external file write: deny (any path)")
    lines.append("# 4. network: deny by default; allow only the model backend's required domains")
    lines.append("")
    return "\n".join(lines)


def semantic_gaps(path=None):
    """Return the list of unverified semantic items for a profile.

    U-1 is unresolved until the real Codex >= 0.138.0 profile keys are
    verified on a live host; until then every profile carries this gap
    and live runs must stop at NOT_RUN. ``path`` is accepted for a
    future per-file check; the gap is currently unconditional.
    """
    return ["U-1: [permissions.minimal] rule key names / syntax unverified "
            "(no Codex >= 0.138.0 profile instance in this repository)"]


#: Marker a live runner must check before invoking Codex with this profile.
PROFILE_SEMANTICS_UNVERIFIED = True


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
      ``--sandbox`` (case-insensitive), or references the nonexistent
      ``:minimal`` builtin;
    * missing ``[features]`` or ``features.network_proxy`` is not
      boolean ``true``;
    * missing ``[permissions.minimal]``;
    * any TOML key starting with ``mcp`` / ``plugin`` / ``hook``;
    * network allowlist empty without an explicit default-deny
      declaration (the ``# DEFAULT_DENY:`` marker -- no verified
      allowlist key exists yet, U-1);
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
    U-1 semantic gaps are NOT in this list -- see ``semantic_gaps()``;
    structural validity here never claims the semantics are enforced.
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
    if ":minimal" in lowered:
        problems.append(
            "profile references nonexistent builtin :minimal; use the "
            "custom [permissions.minimal] table instead")
    try:
        obj = tomllib.loads(text)
    except ValueError as exc:
        problems.append("profile is not valid TOML: %s" % exc)
        return problems
    features = obj.get("features")
    if not isinstance(features, dict) or features.get("network_proxy") is not True:
        problems.append(
            "missing [features] network_proxy = true (required: network "
            "allowlist rules are not enforced without it)")
    permissions = obj.get("permissions")
    if not isinstance(permissions, dict) or not isinstance(
            permissions.get("minimal"), dict):
        problems.append("missing [permissions.minimal] custom profile table")
    for dotted, key in _walk_keys(obj):
        if key.lower().startswith(FORBIDDEN_KEY_PREFIXES):
            problems.append(
                "forbidden MCP/plugin/hook key in profile: %s" % dotted)
    if DEFAULT_DENY_MARKER.lower() not in text.lower():
        problems.append(
            "network default-deny is not explicitly declared "
            "(no verified allowlist key exists, U-1; add the "
            "# DEFAULT_DENY: marker)")
    return problems


def token_hash_prefix(token):
    """First 12 hex chars of sha256(token): the only token form a verdict may record."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()[:12]
