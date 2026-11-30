"""Release downloads use fixture transport and never claim live attestation."""
from contextlib import redirect_stdout
from functools import partial
import hashlib
import io
import json
from pathlib import Path
import ssl
import tempfile
import unittest
import urllib.error
from unittest.mock import Mock, patch
import zipfile

from tools import managed_update, release_download, release_discovery, update_manager, update_repair, verify_release

COMMIT = "a" * 40
ASSET = "https://release-assets.githubusercontent.com/github-production-release-asset/a?fixture=private"


class Response(io.BytesIO):
    status = 200

    def __init__(self, payload, length=None):
        super().__init__(payload)
        self.headers = {} if length is None else {"Content-Length": str(length)}


def redirect(location):
    return urllib.error.HTTPError("https://github.com", 302, "Found",
                                  {"Location": location}, io.BytesIO())


def archive_bytes(version):
    payload = io.BytesIO()
    with zipfile.ZipFile(payload, "w") as archive:
        prefix = f"aka-cristi-skills-{COMMIT}"
        archive.writestr(prefix + "/aka_skills/__init__.py", f"__version__ = {version!r}\n")
        archive.writestr(prefix + "/tools/smart_install.py", "# Preview does not import this module.\n")
    return payload.getvalue()


class ReleaseDownloadTests(unittest.TestCase):
    def setUp(self):
        self.payload = archive_bytes("1.2.3")
        self.digest = hashlib.sha256(self.payload).hexdigest()

    def test_redirect_and_tls_repair_consume_same_budget(self):
        bad_cert = urllib.error.URLError(ssl.SSLCertVerificationError("private transport error"))
        context = ssl.create_default_context()
        with patch.object(release_discovery, "open_release_request",
                          side_effect=[redirect(ASSET), bad_cert, Response(self.payload)]) as request, \
                patch.object(update_repair, "trusted_ca_bundle", return_value=("fixture", context)):
            with release_download.pinned_archive("1.2.3", COMMIT, self.digest) as (archive, result):
                self.assertEqual(archive.read_bytes(), self.payload)
                scratch = archive.parent
        self.assertFalse(scratch.exists())
        self.assertEqual(result["status"], "DOWNLOAD_HASH_MATCHED")
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(result["tls_repairs"], ["TRUSTED_CA_RETRY"])
        self.assertEqual([call.args[0].full_url for call in request.call_args_list], [
            "https://github.com/2ndforcecrew/aka-cristi-skills/releases/download/v1.2.3/aka-cristi-skills-1.2.3.zip",
            ASSET, ASSET,
        ])
        self.assertEqual([call.args[2] for call in request.call_args_list], [None, None, context])
        self.assertNotIn("private", json.dumps(result))

    def test_second_redirect_and_nonofficial_redirect_are_refused(self):
        for locations in ([ASSET, ASSET], ["https://example.invalid/asset"],
                          ["http://release-assets.githubusercontent.com/asset"],
                          ["https://release-assets.githubusercontent.com:444/asset"],
                          ["https://fixture@release-assets.githubusercontent.com/asset"]):
            with self.subTest(locations=locations), patch.object(
                    release_discovery, "open_release_request", side_effect=[redirect(url) for url in locations]) as request:
                with release_download.pinned_archive("1.2.3", COMMIT, self.digest) as (archive, result):
                    self.assertIsNone(archive)
                    self.assertEqual(result["status"], "BLOCKED")
                self.assertEqual(request.call_count, len(locations))
                self.assertNotIn(locations[-1], json.dumps(result))

    def test_timeout_after_an_approved_redirect_exhausts_network_budget(self):
        fast_retry = partial(update_repair.read_with_retry, sleep=Mock())
        with patch.object(update_repair, "read_with_retry", fast_retry), patch.object(
                release_discovery, "open_release_request", side_effect=[TimeoutError(), redirect(ASSET), TimeoutError()]) as request:
            with release_download.pinned_archive("1.2.3", COMMIT, self.digest) as (archive, result):
                self.assertIsNone(archive)
        self.assertEqual(result["status"], "RETRY_EXHAUSTED")
        self.assertEqual(result["attempts"], 3)
        self.assertEqual(request.call_count, 3)

    def test_truncated_download_retries_without_reusing_partial_bytes(self):
        fast_retry = partial(update_repair.read_with_retry, sleep=Mock())
        with patch.object(update_repair, "read_with_retry", fast_retry), patch.object(
                release_discovery, "open_release_request", side_effect=[
                    Response(self.payload[:8], length=len(self.payload)), Response(self.payload, length=len(self.payload))
                ]) as request:
            with release_download.pinned_archive("1.2.3", COMMIT, self.digest) as (archive, result):
                self.assertEqual(archive.read_bytes(), self.payload)
                self.assertEqual([path.name for path in archive.parent.iterdir()], ["release.zip"])
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(request.call_count, 2)

    def test_streaming_bound_rejects_response_without_content_length(self):
        with patch.object(release_download, "MAX_DOWNLOAD_BYTES", 16), patch.object(
                release_discovery, "open_release_request", return_value=Response(self.payload)) as request:
            with release_download.pinned_archive("1.2.3", COMMIT, self.digest) as (archive, result):
                self.assertIsNone(archive)
        self.assertEqual(result["status"], "BLOCKED")
        request.assert_called_once()

    def test_cli_passes_only_hash_matched_archive_to_existing_verifier(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve() / "versions"
            args = ["installer", "--download", "1.2.3", "--expected-commit", COMMIT,
                    "--expected-sha256", self.digest, "--versions-root", str(root)]
            with patch.object(update_manager.update_dependencies, "ensure", return_value={"status": "VERIFIER_READY"}), \
                    patch.object(release_discovery, "open_release_request", return_value=Response(self.payload)), \
                    patch.object(verify_release.shutil, "which", return_value="gh"), \
                    patch.object(verify_release, "run_process", side_effect=[
                        "gh version 2.102.0", '[{"verificationResult":{}}]'
                    ]) as verify, redirect_stdout(io.StringIO()) as output:
                self.assertEqual(update_manager.main(args), 0)
            command = verify.call_args.args[0]
            self.assertEqual(command[command.index("--signer-workflow") + 1], verify_release.WORKFLOW)
            self.assertEqual(command[command.index("--source-ref") + 1], "refs/heads/main")
            for flag in ("--signer-digest", "--source-digest"):
                self.assertEqual(command[command.index(flag) + 1], COMMIT)
            self.assertFalse(Path(command[3]).exists())
            self.assertFalse(root.exists())
            self.assertEqual(json.loads(output.getvalue())["status"], "PREVIEW")

            with patch.object(update_manager.update_dependencies, "ensure", return_value={"status": "VERIFIER_READY"}), \
                    patch.object(release_discovery, "open_release_request", return_value=Response(b"wrong hash")), \
                    patch.object(verify_release, "verify_archive") as verify, redirect_stdout(io.StringIO()):
                self.assertEqual(update_manager.main(args), 1)
            verify.assert_not_called()
            self.assertFalse(root.exists())

    def test_cli_local_archive_keeps_existing_dispatch_arguments(self):
        with patch.object(update_manager.update_dependencies, "ensure", return_value={"status": "VERIFIER_READY"}), \
                patch.object(update_manager.installer_update, "stage", return_value={"status": "PREVIEW"}) as stage, \
                patch.object(release_discovery, "open_release_request") as request, redirect_stdout(io.StringIO()):
            self.assertEqual(update_manager.main(["installer", "release.zip", "--expected-commit", COMMIT,
                "--expected-sha256", self.digest, "--versions-root", "versions", "--current", "1.2.2"]), 0)
        stage.assert_called_once_with(Path("release.zip"), COMMIT, self.digest, Path("versions"),
                                      current="1.2.2", activate=False, apply=False, bundle=None)
        request.assert_not_called()

    def test_invalid_download_pin_never_reaches_dependency_repair(self):
        with patch.object(update_manager.update_dependencies, "ensure") as ensure, \
                patch.object(release_discovery, "open_release_request") as request, redirect_stdout(io.StringIO()):
            self.assertEqual(update_manager.main(["installer", "--download", "1.2.3-rc.1", "--expected-commit", COMMIT,
                "--expected-sha256", self.digest, "--versions-root", "versions", "--apply", "--install-dependencies"]), 1)
        ensure.assert_not_called()
        request.assert_not_called()

    def test_configuration_version_mismatch_preserves_pending_transaction(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            archive = root / "fixture.zip"
            archive.write_bytes(self.payload)
            with patch.object(verify_release, "verify_archive", return_value={"status": "PASS"}), \
                    patch.object(managed_update.txn, "pending", return_value=["pending"]), \
                    patch.object(managed_update.txn, "recover_pending") as recover:
                with self.assertRaisesRegex(ValueError, "does not match"):
                    managed_update.update(archive, COMMIT, self.digest, root / "home", root / "skills",
                                          apply=True, expected_version="1.2.4")
            recover.assert_not_called()
            self.assertFalse((root / "home").exists())
