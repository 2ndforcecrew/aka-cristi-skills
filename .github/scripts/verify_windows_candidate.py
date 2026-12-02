"""Independently verify the exact previously built Windows CHEF candidate."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "2ndforcecrew/aka-cristi-skills"
REPOSITORY_ID = 1458467534
WORKFLOW = ".github/workflows/windows-gui-candidate.yml"
BRANCH = "fix/chef-resume-diagnostics"
SOURCE_REF = "refs/heads/" + BRANCH
SOURCE_COMMIT = "c27e322aa551e91fc1481ace2cad68f57fd3a20d"
RUN_ID = 46601170020
ARTIFACT_ID = 15463767363
ARTIFACT_BYTES = 11876287
ARTIFACT_DIGEST = "a47f39f25d83924e17767c1dafc3ecefc10faa3c403a18c87ddefcaf81af8dc8"
MANIFEST = "gui-candidate-manifest.json"
BUNDLE = "gui-provenance.sigstore.json"
FILES = ("AKA-CRISTI-CHEF-Setup.exe", "bundled-public-data.json", "exe-smoke-evidence.txt")
MAX_METADATA_BYTES = 1024 * 1024
MAX_EXTRACT_BYTES = 64 * 1024 * 1024


class VerificationError(ValueError):
    """A fixed diagnostic with no raw request or verifier details."""


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api_request(path, token):
    return urllib.request.Request(
        f"https://api.github.com/repos/{REPOSITORY}/actions/{path}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "CHEF-independent-artifact-verifier",
        },
    )


def check_metadata(run, artifact):
    if (
        run["id"] != RUN_ID or run["path"] != WORKFLOW or run["event"] != "workflow_dispatch"
        or run["status"] != "completed" or run["conclusion"] != "success"
        or run["head_sha"] != SOURCE_COMMIT or run["head_branch"] != BRANCH
        or run["repository"]["id"] != REPOSITORY_ID or run["head_repository"]["id"] != REPOSITORY_ID
    ):
        raise VerificationError("Candidate workflow run identity mismatch")
    artifact_run = artifact["workflow_run"]
    if (
        artifact["id"] != ARTIFACT_ID or artifact["name"] != f"windows-gui-candidate-{SOURCE_COMMIT}"
        or artifact["expired"] is not False or artifact["size_in_bytes"] != ARTIFACT_BYTES
        or artifact["digest"] != f"sha256:{ARTIFACT_DIGEST}" or artifact_run["id"] != RUN_ID
        or artifact_run["head_sha"] != SOURCE_COMMIT or artifact_run["head_branch"] != BRANCH
        or artifact_run["head_repository_id"] != REPOSITORY_ID
    ):
        raise VerificationError("Candidate artifact metadata mismatch")


def approved_download(location):
    if not location or len(location) > 8192 or any(not 33 <= ord(ch) <= 126 or ch == "\\" for ch in location):
        raise VerificationError("Invalid candidate storage redirect")
    target = urllib.parse.urlsplit(location)
    if (
        target.scheme != "https" or target.username is not None or target.password is not None
        or target.port not in (None, 443) or "#" in location or not target.path.startswith("/")
        or not target.hostname
        or not target.hostname.endswith((".blob.core.windows.net", ".githubusercontent.com"))
    ):
        raise VerificationError("Unexpected candidate storage redirect")
    return urllib.request.Request(location, headers={"User-Agent": "CHEF-independent-artifact-verifier"})


def download(opener, token):
    responses = []
    for path in (f"runs/{RUN_ID}", f"artifacts/{ARTIFACT_ID}"):
        with opener.open(api_request(path, token), timeout=20) as response:
            raw = response.read(MAX_METADATA_BYTES + 1)
        if len(raw) > MAX_METADATA_BYTES:
            raise VerificationError("Oversized GitHub artifact metadata")
        responses.append(json.loads(raw))
    check_metadata(*responses)
    try:
        with opener.open(api_request(f"artifacts/{ARTIFACT_ID}/zip", token), timeout=20):
            raise VerificationError("Expected GitHub artifact storage redirect")
    except urllib.error.HTTPError as redirect:
        with redirect:
            if redirect.code != 302:
                raise VerificationError(f"GitHub artifact download HTTP {redirect.code}") from None
            storage_request = approved_download(redirect.headers.get("Location"))
    try:
        with opener.open(storage_request, timeout=30) as response:
            payload = response.read(ARTIFACT_BYTES + 1)
    except urllib.error.HTTPError as exc:
        with exc:
            raise VerificationError(f"Artifact storage HTTP {exc.code}") from None
    except urllib.error.URLError as exc:
        proxy_status = re.search(r"Tunnel connection failed: ([1-5][0-9]{2})", str(exc.reason))
        detail = f"proxy CONNECT HTTP {proxy_status[1]}" if proxy_status else "connection failed"
        raise VerificationError(f"Artifact storage {detail}") from None
    if len(payload) != ARTIFACT_BYTES or hashlib.sha256(payload).hexdigest() != ARTIFACT_DIGEST:
        raise VerificationError("Candidate ZIP digest or size mismatch")
    return payload


def extract(payload, folder):
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        entries = archive.infolist()
        expected = (*FILES, MANIFEST, BUNDLE)
        if sorted(info.filename for info in entries) != sorted(expected):
            raise VerificationError("Candidate ZIP contents mismatch")
        if sum(info.file_size for info in entries) > MAX_EXTRACT_BYTES or any(
            info.is_dir() or stat.S_IFMT(info.external_attr >> 16) not in (0, stat.S_IFREG)
            for info in entries
        ):
            raise VerificationError("Invalid candidate ZIP member")
        for info in entries:
            with (folder / info.filename).open("xb") as output:
                output.write(archive.read(info))


def checked_hashes(folder):
    manifest = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))
    if (
        manifest["schema_version"] != 1 or manifest["source_commit"] != SOURCE_COMMIT
        or manifest["source_ref"] != SOURCE_REF or manifest["repository"] != REPOSITORY
        or manifest["workflow"] != WORKFLOW or manifest["authenticode"] != "NOT_SIGNED"
        or manifest["independent_windows_11_uat"] != "NOT_RUN" or manifest["agent_activation"] != "NOT_RUN"
        or set(manifest["files"]) != set(FILES)
    ):
        raise VerificationError("Windows manifest identity mismatch")
    hashes = {name: hashlib.sha256((folder / name).read_bytes()).hexdigest() for name in (*FILES, MANIFEST)}
    if any(hashes[name] != manifest["files"][name] for name in FILES):
        raise VerificationError("Windows manifest file digest mismatch")
    return hashes


def verify_bundle(folder, subjects):
    version = subprocess.run(["gh", "--version"], capture_output=True, check=True, timeout=10)
    parts = re.search(rb"gh version (\d+)\.(\d+)\.(\d+)", version.stdout)
    if not parts or tuple(map(int, parts.groups())) < (2, 102, 0):
        raise VerificationError("GitHub CLI 2.102.0+ required")
    for name in subjects:
        verified = subprocess.run([
            "gh", "attestation", "verify", str(folder / name),
            "--bundle", str(folder / BUNDLE), "--repo", REPOSITORY,
            "--signer-workflow", f"{REPOSITORY}/{WORKFLOW}",
            "--signer-digest", SOURCE_COMMIT, "--source-digest", SOURCE_COMMIT,
            "--source-ref", SOURCE_REF, "--predicate-type", "https://slsa.dev/provenance/v1",
            "--deny-self-hosted-runners", "--format", "json",
        ], capture_output=True, check=False, timeout=120)
        if verified.returncode:
            raise VerificationError(f"Sigstore verification rejected {name}")
        matches = json.loads(verified.stdout)
        if not isinstance(matches, list) or not matches or any(
            str(item["verificationResult"]["signature"]["certificate"]["sourceRepositoryIdentifier"])
            != str(REPOSITORY_ID) for item in matches
        ):
            raise VerificationError(f"Attestation repository ID mismatch for {name}")


def main():
    try:
        opener = urllib.request.build_opener(NoRedirect())
        payload = download(opener, os.environ["GH_TOKEN"])
        with tempfile.TemporaryDirectory(prefix="chef-verify-windows-") as directory:
            folder = Path(directory)
            extract(payload, folder)
            hashes = checked_hashes(folder)
            verify_bundle(folder, hashes)
    except VerificationError as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    except urllib.error.HTTPError as exc:
        print(f"BLOCKED: GitHub metadata HTTP {exc.code}", file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError, zipfile.BadZipFile):
        print("BLOCKED: Candidate read or verification did not complete", file=sys.stderr)
        return 1
    print(json.dumps({
        "status": "PASS", "candidate_run": RUN_ID, "artifact_id": ARTIFACT_ID,
        "artifact_sha256": ARTIFACT_DIGEST, "source_commit": SOURCE_COMMIT, "source_ref": SOURCE_REF,
        "repository_id": REPOSITORY_ID, "workflow": WORKFLOW, "verified_subject_sha256": hashes,
        "authenticode": "NOT_SIGNED", "clean_device_acceptance": "NOT_RUN",
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
