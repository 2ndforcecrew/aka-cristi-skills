"""Read-only discovery of stable public release metadata; never trust it as a pin."""
import json
import re
import urllib.request
import urllib.error
from tools import update_repair
from tools.install_transaction import version_key

API = "https://api.github.com/repos/2ndforcecrew/aka-cristi-skills/releases/latest"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def open_release_request(request, timeout, context=None):
    """An exact provider URL gets one request, with no implicit redirects."""
    opener = urllib.request.build_opener(urllib.request.HTTPSHandler(context=context), _NoRedirect())
    return opener.open(request, timeout=timeout)


def read_release(operation):
    context = None

    def request(req, timeout):
        return open_release_request(req, timeout, context)

    def fallback_to_trusted_ca():
        nonlocal context
        bundle = update_repair.trusted_ca_bundle(prefer_certifi=True)
        if bundle is None:
            return False
        context = bundle[1]
        return True

    result = update_repair.read_with_retry(lambda: operation(request), tls_fallback=fallback_to_trusted_ca)
    result["tls_repairs"] = [event["repair"] for event in result["diagnostics"] if "repair" in event]
    return result


def _check(current, opener):
    try:
        return discover(current, opener)
    except urllib.error.HTTPError as exc:
        if exc.code != 404:
            raise
        exc.close()
        return {"status": "NO_PUBLIC_RELEASE"}


def discover(current, opener=None):
    if opener is None:
        return read_release(lambda request: _check(current, request))
    if not re.fullmatch(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", current):
        raise ValueError("Invalid current version")
    req = urllib.request.Request(API, headers={"Accept": "application/vnd.github+json",
                                              "User-Agent": "CHEF-release-check"})
    with opener(req, timeout=20) as response:
        raw = response.read(1024*1024+1)
    if len(raw) > 1024*1024:
        raise ValueError("Oversized release metadata")
    data = json.loads(raw)
    if (not isinstance(data, dict) or not isinstance(data.get("tag_name"), str)
            or type(data.get("draft")) is not bool or type(data.get("prerelease")) is not bool):
        raise ValueError("Invalid release metadata")
    tag = data.get("tag_name", "")
    if data.get("draft") or data.get("prerelease") or not re.fullmatch(r"v?(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)", tag):
        raise ValueError("Not a stable release")
    version = tag.removeprefix("v")
    return {"status": "UPDATE_AVAILABLE" if version_key(version) > version_key(current) else "NO_NEWER_RELEASE",
            "current": current, "available": version,
            "release_page": "https://github.com/2ndforcecrew/aka-cristi-skills/releases/tag/" + tag,
            "provenance": "NOT_VERIFIED", "automatic_apply": False}
