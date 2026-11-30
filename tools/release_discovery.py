"""Read-only discovery of stable public release metadata; never trust it as a pin."""
import json
import re
import urllib.request
import urllib.error
import ssl
from pathlib import Path
from tools.install_transaction import version_key

API = "https://api.github.com/repos/2ndforcecrew/aka-cristi-skills/releases/latest"


def trusted_ca_opener(request, timeout=20, *, on_repair=None):
    """Retry once using an existing CA bundle; no persistent trust changes."""
    try:
        return urllib.request.urlopen(request, timeout=timeout)
    except urllib.error.URLError as exc:
        if not isinstance(exc.reason, ssl.SSLCertVerificationError):
            raise
        candidates = []
        try:
            import certifi
            candidates.append(certifi.where())
        except ImportError:
            pass
        default = ssl.get_default_verify_paths()
        candidates.append(default.openssl_cafile)
        for candidate in dict.fromkeys(candidates):
            if not candidate or not Path(candidate).is_file():
                continue
            context = ssl.create_default_context(cafile=candidate)
            if not context.cert_store_stats()["x509_ca"]:
                continue
            if on_repair:
                on_repair()
            return urllib.request.urlopen(request, timeout=timeout, context=context)
        raise


def discover(current, opener=None):
    repairs = []
    if opener is None:
        def opener(request, timeout):
            return trusted_ca_opener(request, timeout, on_repair=lambda: repairs.append("TRUSTED_CA_RETRY"))
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", current):
        raise ValueError("Invalid current version")
    req = urllib.request.Request(API, headers={"Accept": "application/vnd.github+json",
                                              "User-Agent": "CHEF-release-check"})
    with opener(req, timeout=20) as response:
        raw = response.read(1024*1024+1)
    if len(raw) > 1024*1024:
        raise ValueError("Oversized release metadata")
    data = json.loads(raw)
    if not isinstance(data, dict) or not isinstance(data.get("tag_name"), str):
        raise ValueError("Invalid release metadata")
    tag = data.get("tag_name", "")
    if data.get("draft") or data.get("prerelease") or not re.fullmatch(r"v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", tag):
        raise ValueError("Not a stable release")
    version = tag.removeprefix("v")
    return {"status": "UPDATE_AVAILABLE" if version_key(version) > version_key(current) else "NO_NEWER_RELEASE",
            "current": current, "available": version,
            "release_page": "https://github.com/2ndforcecrew/aka-cristi-skills/releases/tag/" + tag,
            "provenance": "NOT_VERIFIED", "automatic_apply": False, "tls_repairs": repairs}
