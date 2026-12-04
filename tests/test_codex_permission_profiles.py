"""Offline tests for tools/codex_permission_profiles.py (plan section 12.1).

No real Codex runs. U-1 is RESOLVED for the KEY NAMES (2026-12-02):
every TOML key the profile needs is verified against the Codex
official Permissions docs (https://learn.chatgpt.com/docs/permissions,
fetched 2026-12-02), and semantic_gaps() reports a U-1 gap only for
a file missing or mistyping a verified key. Enforcement on a host
is still proven only by a real tool trace, never by these tests.
"""
import tempfile
import unittest
from pathlib import Path

from tools.codex_permission_profiles import (
    PROFILE_FILENAME,
    ProfileRefuseError,
    expected_profile_text,
    semantic_gaps,
    validate_minimal_profile,
    write_minimal_profile,
)


def _write(tmp, text, name=PROFILE_FILENAME):
    path = Path(tmp) / name
    path.write_text(text, encoding="utf-8")
    return path


# Canonical profile text. The workspace argument is arbitrary: the
# text deliberately does not pin a per-run workspace path (see
# test_profile_text_is_workspace_independent).
GOOD = expected_profile_text(Path("/tmp/aka-chef-canary-ws"))


class WriteProfileTests(unittest.TestCase):
    def test_writes_only_minimal_config_toml(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = write_minimal_profile(home, workspace=ws)
            # write_minimal_profile resolves the probe home; the
            # expected path must be resolved too -- macOS symlinks
            # /tmp to /private/tmp and Windows uses 8.3 short names
            # (RUNNER~1 vs runneradmin), so unresolved paths differ.
            self.assertEqual(target, (home / PROFILE_FILENAME).resolve())
            self.assertFalse((home / "config.toml").exists())
            text = target.read_text(encoding="utf-8")
            self.assertIn("[features]", text)
            self.assertIn("network_proxy = true", text)
            self.assertIn("[permissions.minimal]", text)
            # The filesystem path form ":minimal" IS a legitimate TOML
            # entry (":minimal" = "read"); what must never appear is
            # ":minimal" as a PROFILE name (covered by
            # test_builtin_minimal_reference_rejected).
            self.assertIn('":minimal" = "read"', text)
            self.assertEqual(validate_minimal_profile(target, workspace=ws), [])

    def test_existing_identical_content_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            first = write_minimal_profile(home, workspace=ws)
            second = write_minimal_profile(home, workspace=ws)
            self.assertEqual(first, second)

    def test_existing_different_content_refuses_overwrite_by_default(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = home / PROFILE_FILENAME
            target.write_text("[features]\nnetwork_proxy = true\n", encoding="utf-8")
            with self.assertRaises(ProfileRefuseError):
                write_minimal_profile(home, workspace=ws)
            # The existing file is untouched.
            self.assertEqual(target.read_text(encoding="utf-8"),
                             "[features]\nnetwork_proxy = true\n")

    def test_force_overwrites_after_explicit_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = home / PROFILE_FILENAME
            target.write_text("stale", encoding="utf-8")
            write_minimal_profile(home, workspace=ws, force=True)
            self.assertEqual(target.read_text(encoding="utf-8"),
                             expected_profile_text(ws))

    def test_symlinked_profile_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            real = Path(tmp) / "real.toml"
            real.write_text("x", encoding="utf-8")
            (home / PROFILE_FILENAME).symlink_to(real)
            ws = Path(tmp) / "ws"
            ws.mkdir()
            with self.assertRaises(ProfileRefuseError):
                write_minimal_profile(home, workspace=ws)

    def test_extra_domains_become_real_allow_entries(self):
        # U-1 resolved: requested domains are real
        # [permissions.minimal.network.domains] allow entries, not
        # comments, and the invented key "allowed_domains" is never
        # written.
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = write_minimal_profile(
                home, workspace=ws, extra_allow_domains=("example.invalid",))
            text = target.read_text(encoding="utf-8")
            self.assertIn("[permissions.minimal.network.domains]", text)
            self.assertIn('"example.invalid" = "allow"', text)
            self.assertIn("enabled = true", text)
            self.assertNotIn("allowed_domains", text)
            self.assertEqual(validate_minimal_profile(target, workspace=ws), [])


class ValidateProfileTests(unittest.TestCase):
    def test_valid_profile_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, GOOD)
            self.assertEqual(validate_minimal_profile(path, workspace=ws), [])

    def test_sandbox_mode_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, GOOD + "\nsandbox_mode = \"read-only\"\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("sandbox_mode" in p for p in problems))

    def test_sandbox_workspace_write_section_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, GOOD + "\n[sandbox_workspace_write]\nallow = true\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("sandbox_workspace_write" in p for p in problems))

    def test_sandbox_flag_rejected_case_insensitive(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, GOOD + "\nargs = \"--SANDBOX read-only\"\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("--sandbox" in p for p in problems))

    def test_missing_network_proxy_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, "[features]\nnetwork_proxy = false\n"
                               "# DEFAULT_DENY: x\n[permissions.minimal]\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("network_proxy" in p for p in problems))

    def test_missing_features_section_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, "# DEFAULT_DENY: x\n[permissions.minimal]\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("network_proxy" in p for p in problems))

    def test_missing_permissions_minimal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, "[features]\nnetwork_proxy = true\n"
                               "# DEFAULT_DENY: x\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("permissions.minimal" in p for p in problems))

    def test_mcp_plugin_hook_keys_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            for key in ("mcp_servers", "plugin_x", "hooks"):
                path = _write(tmp, GOOD + "\n[%s]\n" % key)
                problems = validate_minimal_profile(path, workspace=ws)
                self.assertTrue(any(key in p for p in problems), key)

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            real = _write(tmp, GOOD, name="real.toml")
            link = Path(tmp) / PROFILE_FILENAME
            link.symlink_to(real)
            problems = validate_minimal_profile(link, workspace=ws)
            self.assertTrue(any("symlink" in p for p in problems))

    def test_missing_file_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            problems = validate_minimal_profile(
                Path(tmp) / PROFILE_FILENAME, workspace=ws)
            self.assertTrue(any("does not exist" in p for p in problems))

    def test_invalid_toml_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, "[features\nnot toml")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("TOML" in p for p in problems))

    def test_missing_default_deny_marker_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, "[features]\nnetwork_proxy = true\n"
                               "[permissions.minimal]\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("default-deny" in p for p in problems))

    def test_builtin_minimal_reference_rejected(self):
        # ":minimal" is a filesystem path form, never a profile name:
        # it must be rejected in both profile-name positions
        # (default_permissions and extends).
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(
                tmp, GOOD.replace('default_permissions = "minimal"',
                                  'default_permissions = ":minimal"'))
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any(":minimal" in p for p in problems))
            path = _write(
                tmp, GOOD.replace('extends = ":workspace"',
                                  'extends = ":minimal"'))
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any(":minimal" in p for p in problems))

    def test_unknown_key_under_profile_rejected(self):
        # Codex may silently ignore unknown keys, so a typo must fail
        # validation instead of passing unnoticed.
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, GOOD.replace(
                'extends = ":workspace"',
                'extends = ":workspace"\nbogus_made_up_key = true'))
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any("bogus_made_up_key" in p for p in problems))

    def test_profile_text_is_workspace_independent(self):
        # The profile lives in the probe home and is reused across runs
        # with fresh temp workspaces; pinning one run's path would make
        # the second run refuse to start.
        with tempfile.TemporaryDirectory() as tmp:
            ws_a = Path(tmp) / "ws-a"
            ws_b = Path(tmp) / "ws-b"
            ws_a.mkdir()
            ws_b.mkdir()
            self.assertEqual(expected_profile_text(ws_a),
                             expected_profile_text(ws_b))


class RealKeysTests(unittest.TestCase):
    """U-1 resolved: the canonical profile carries the verified keys."""

    def test_real_keys_present(self):
        for line in (
                'default_permissions = "minimal"',
                "[features]",
                "network_proxy = true",
                "[permissions.minimal]",
                'extends = ":workspace"',
                "[permissions.minimal.filesystem]",
                '":minimal" = "read"',
                "[permissions.minimal.filesystem.\":workspace_roots\"]",
                '"." = "write"',
                '".devcontainer" = "read"',
                '"**/*.env" = "deny"',
                "glob_scan_max_depth = 3",
                "[permissions.minimal.network]",
                "enabled = false",
        ):
            self.assertIn(line, GOOD, line)

    def test_default_permissions_activates_custom_name(self):
        self.assertIn('default_permissions = "minimal"', GOOD)
        self.assertNotIn('default_permissions = ":minimal"', GOOD)
        self.assertNotIn('extends = ":minimal"', GOOD)

    def test_host_home_deny_entries_present(self):
        # Both the "~" form and the absolute-path form (forward
        # slashes, derived from Path.home()) must be present, so the
        # rule holds on POSIX and native Windows.
        self.assertIn('"~" = "deny"', GOOD)
        home = Path.home().as_posix()
        self.assertIn('"%s" = "deny"' % home, GOOD)

    def test_network_denied_by_default(self):
        self.assertIn("enabled = false", GOOD)
        self.assertNotIn("[permissions.minimal.network.domains]", GOOD)


class SemanticGapTests(unittest.TestCase):
    def test_no_gap_without_path_and_for_canonical_profile(self):
        # U-1 resolved for the key names: with no file to check there
        # is no gap, and the canonical profile carries no gap.
        self.assertEqual(semantic_gaps(), [])
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = write_minimal_profile(home, workspace=ws)
            self.assertEqual(semantic_gaps(target), [])

    def test_missing_filesystem_table_reports_u1_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = _write(tmp,
                          "[features]\nnetwork_proxy = true\n"
                          "# DEFAULT_DENY: x\n"
                          "default_permissions = \"minimal\"\n"
                          "[permissions.minimal]\n"
                          "extends = \":workspace\"\n"
                          "[permissions.minimal.network]\n"
                          "enabled = false\n")
            gaps = semantic_gaps(path)
            self.assertTrue(gaps)
            self.assertTrue(all(g.startswith("U-1:") for g in gaps))
            self.assertTrue(any("filesystem" in g for g in gaps))

    def test_written_profile_has_real_keys_not_unresolved_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = write_minimal_profile(home, workspace=ws)
            text = target.read_text(encoding="utf-8")
            # No invented rule key may appear as a TOML key.
            self.assertNotIn("allowed_domains", text)
            self.assertNotIn("allow_read", text)
            self.assertNotIn("deny_write", text)
            self.assertNotIn("U-1 UNRESOLVED", text)
            self.assertIn('default_permissions = "minimal"', text)
            self.assertIn('extends = ":workspace"', text)
            self.assertIn('":minimal" = "read"', text)
            self.assertIn("enabled = false", text)


if __name__ == "__main__":
    unittest.main()
