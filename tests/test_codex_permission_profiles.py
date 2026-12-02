"""Offline tests for tools/codex_permission_profiles.py (plan section 12.1).

No real Codex runs. U-1 is covered explicitly: the written profile
carries semantic comments only, and semantic_gaps() reports the
unresolved rule keys.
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


GOOD = """[features]
network_proxy = true
# DEFAULT_DENY: network and workspace-external access are denied unless explicitly allowed.
[permissions.minimal]
# 1. workspace-internal file read: allow
"""


class WriteProfileTests(unittest.TestCase):
    def test_writes_only_minimal_config_toml(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = write_minimal_profile(home, workspace=ws)
            self.assertEqual(target, home / PROFILE_FILENAME)
            self.assertFalse((home / "config.toml").exists())
            text = target.read_text(encoding="utf-8")
            self.assertIn("[features]", text)
            self.assertIn("network_proxy = true", text)
            self.assertIn("[permissions.minimal]", text)
            # The header *mentions* :minimal only to warn it does not
            # exist; the TOML itself must not reference it (covered by
            # test_builtin_minimal_reference_rejected).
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

    def test_extra_domains_recorded_as_comment_not_invented_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "probe"
            home.mkdir()
            ws = Path(tmp) / "ws"
            ws.mkdir()
            target = write_minimal_profile(
                home, workspace=ws, extra_allow_domains=("example.invalid",))
            text = target.read_text(encoding="utf-8")
            self.assertIn("example.invalid", text)
            self.assertNotIn("allowed_domains", text)
            self.assertNotIn("allowlist", text.split("#")[0])  # no TOML key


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
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp) / "ws"
            ws.mkdir()
            path = _write(tmp, GOOD + "\nprofile = \":minimal\"\n")
            problems = validate_minimal_profile(path, workspace=ws)
            self.assertTrue(any(":minimal" in p for p in problems))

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


class SemanticGapTests(unittest.TestCase):
    def test_u1_gap_reported_and_not_invented(self):
        gaps = semantic_gaps()
        self.assertTrue(gaps)
        self.assertTrue(any("U-1" in g for g in gaps))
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
            self.assertIn("U-1 UNRESOLVED", text)


if __name__ == "__main__":
    unittest.main()
