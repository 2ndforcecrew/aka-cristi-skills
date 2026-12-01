"""Offline checks for the read-only Windows candidate verifier."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile


SCRIPT = Path(__file__).resolve().parents[1] / ".github" / "scripts" / "verify_windows_candidate.py"
SPEC = importlib.util.spec_from_file_location("verify_windows_candidate", SCRIPT)
verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify)


class WindowsCandidateVerifierTests(unittest.TestCase):
    def setUp(self):
        self.files = {name: name.encode() for name in (*verify.FILES, verify.BUNDLE)}
        self.manifest = {
            "schema_version": 1, "source_commit": verify.SOURCE_COMMIT,
            "source_ref": verify.SOURCE_REF, "repository": verify.REPOSITORY,
            "workflow": verify.WORKFLOW, "authenticode": "NOT_SIGNED",
            "independent_windows_11_uat": "NOT_RUN", "agent_activation": "NOT_RUN",
            "files": {name: hashlib.sha256(self.files[name]).hexdigest() for name in verify.FILES},
        }
        self.files[verify.MANIFEST] = json.dumps(self.manifest).encode()
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.folder = Path(directory.name)

    def archive(self):
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as package:
            for name, data in self.files.items():
                package.writestr(name, data)
        return payload.getvalue()

    def test_manifest_identity_and_subject_hashes(self):
        verify.extract(self.archive(), self.folder)
        hashes = verify.checked_hashes(self.folder)
        self.assertEqual(set(hashes), {*verify.FILES, verify.MANIFEST})
        self.assertEqual(hashes[verify.FILES[0]], self.manifest["files"][verify.FILES[0]])
        (self.folder / verify.FILES[0]).write_bytes(b"different executable bytes")
        with self.assertRaisesRegex(verify.VerificationError, "file digest mismatch"):
            verify.checked_hashes(self.folder)

    def test_rejects_unexpected_archive_member_before_writes(self):
        self.files["unlisted.txt"] = b"extra file"
        with self.assertRaisesRegex(verify.VerificationError, "ZIP contents mismatch"):
            verify.extract(self.archive(), self.folder)
        self.assertEqual(list(self.folder.iterdir()), [])

    def test_storage_never_receives_github_credentials(self):
        api = verify.api_request("fixture", "local-token-placeholder")
        asset = verify.approved_download("https://example.blob.core.windows.net/candidate.zip")
        self.assertIn("Authorization", api.headers)
        self.assertNotIn("Authorization", asset.headers)
        with self.assertRaises(verify.VerificationError):
            verify.approved_download("https://example.invalid/candidate.zip")

    def test_verifier_binds_offline_bundle_to_expected_immutable_repository(self):
        version = subprocess.CompletedProcess([], 0, b"gh version 2.106.0", b"")
        result = {"verificationResult": {"signature": {"certificate": {
            "sourceRepositoryIdentifier": str(verify.REPOSITORY_ID),
        }}}}
        verified = subprocess.CompletedProcess([], 0, json.dumps([result]).encode(), b"")
        subject = verify.FILES[0]
        with patch.object(verify.subprocess, "run", side_effect=[version, verified]) as run:
            verify.verify_bundle(self.folder, [subject])
        command = run.call_args.args[0]
        for flag, value in {
            "--bundle": str(self.folder / verify.BUNDLE), "--repo": verify.REPOSITORY,
            "--signer-workflow": f"{verify.REPOSITORY}/{verify.WORKFLOW}",
            "--signer-digest": verify.SOURCE_COMMIT, "--source-digest": verify.SOURCE_COMMIT,
            "--source-ref": verify.SOURCE_REF,
        }.items():
            self.assertEqual(command[command.index(flag) + 1], value)
        other = {"verificationResult": {"signature": {"certificate": {"sourceRepositoryIdentifier": "1"}}}}
        mismatch = subprocess.CompletedProcess([], 0, json.dumps([other]).encode(), b"")
        with patch.object(verify.subprocess, "run", side_effect=[version, mismatch]):
            with self.assertRaisesRegex(verify.VerificationError, "repository ID mismatch"):
                verify.verify_bundle(self.folder, [subject])


if __name__ == "__main__":
    unittest.main()
