"""Download one independently pinned release archive into private scratch."""
import hashlib
import http.client
from pathlib import Path
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from contextlib import contextmanager

from tools import install_transaction, release_discovery, update_repair, verify_release

ASSET_HOSTS = {"objects.githubusercontent.com", "release-assets.githubusercontent.com"}
REDIRECTS = {301, 302, 303, 307, 308}
MAX_DOWNLOAD_BYTES = verify_release.MAX_BYTES + 2 * 1024 * 1024
READ_CHUNK = 64 * 1024
REQUEST_TIMEOUT = 20
ATTEMPT_TIMEOUT = 60


def validate_pins(version, commit, digest):
    if not isinstance(version, str) or len(version) > 64:
        raise ValueError("Expected an independently reviewed stable release version")
    install_transaction.release_identity({"version": version, "source_commit": commit, "sha256": digest})


def _asset_redirect(location):
    if (not isinstance(location, str) or len(location) > 8192
            or any(c == "\\" or not 33 <= ord(c) <= 126 for c in location)):
        raise ValueError("Rejected release asset redirect")
    target = urllib.parse.urlsplit(location)
    if (target.scheme != "https" or target.hostname not in ASSET_HOSTS or target.port not in (None, 443)
            or target.username is not None or target.password is not None
            or not target.path.startswith("/") or target.fragment or "#" in location):
        raise ValueError("Rejected release asset redirect")
    return location


def _copy_archive(response, archive, digest, deadline):
    size = response.headers.get("Content-Length")
    if size is not None:
        if not size.isascii() or not size.isdigit() or len(size) > 20 or int(size) > MAX_DOWNLOAD_BYTES:
            raise ValueError("Invalid release archive size")
        size = int(size)
    if response.status != 200:
        raise ValueError("Expected a complete release archive response")
    checksum = hashlib.sha256()
    partial = archive.with_suffix(".part")
    written = 0
    try:
        with partial.open("xb") as handle:
            while True:
                chunk = response.read1(min(READ_CHUNK, MAX_DOWNLOAD_BYTES + 1 - written))
                if time.monotonic() >= deadline:
                    raise TimeoutError()
                if not chunk:
                    break
                written += len(chunk)
                if written > MAX_DOWNLOAD_BYTES:
                    raise ValueError("Oversized release archive")
                checksum.update(chunk)
                handle.write(chunk)
        if size is not None and written != size:
            raise http.client.IncompleteRead(b"", size - written)
        if not written or checksum.hexdigest() != digest:
            raise ValueError("Release archive SHA-256 mismatch")
        partial.replace(archive)
    finally:
        partial.unlink(missing_ok=True)


@contextmanager
def pinned_archive(version, commit, digest):
    """Yield a hash-matched archive and sanitized diagnostics, then remove it."""
    validate_pins(version, commit, digest)
    url = f"https://github.com/{verify_release.REPOSITORY}/releases/download/v{version}/aka-cristi-skills-{version}.zip"
    redirected = False

    with tempfile.TemporaryDirectory(prefix="chef-pinned-download-") as folder:
        archive = Path(folder).resolve() / "release.zip"

        def download_one(opener):
            nonlocal url, redirected
            request = urllib.request.Request(url, headers={"Accept": "application/octet-stream",
                "Accept-Encoding": "identity", "User-Agent": "CHEF-release-download"})
            deadline = time.monotonic() + ATTEMPT_TIMEOUT
            try:
                response = opener(request, REQUEST_TIMEOUT)
            except urllib.error.HTTPError as exc:
                if exc.code not in REDIRECTS:
                    raise
                with exc:
                    if redirected:
                        raise ValueError("Repeated release asset redirect") from exc
                    url = _asset_redirect(exc.headers.get("Location") if exc.headers is not None else None)
                    redirected = True
                raise update_repair.ApprovedAssetRedirect() from exc
            with response:
                _copy_archive(response, archive, digest, deadline)
            return {"status": "DOWNLOAD_HASH_MATCHED", "sha256": digest, "version": version}

        result = release_discovery.read_release(download_one)
        yield (archive if result["status"] == "DOWNLOAD_HASH_MATCHED" else None), result
