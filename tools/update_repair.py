"""Bounded repair policy for read-only update operations.

Never replay a mutating installation, bypass TLS, or retry rejected provenance.
"""
import errno
import http.client
from pathlib import Path
import ssl
import time
import urllib.error

TRANSIENT_HTTP = {408, 429, 500, 502, 503, 504}
MAX_ATTEMPTS = 3


class ApprovedAssetRedirect(OSError):
    """A validated release redirect still consumes a network attempt."""


def certificate_rejected(exc):
    cause = exc.reason if isinstance(exc, urllib.error.URLError) else exc
    return isinstance(cause, ssl.SSLCertVerificationError)


def trusted_ca_bundle(*, prefer_certifi=False):
    """Return an existing verified CA bundle and its validating context."""
    paths = ssl.get_default_verify_paths()
    candidates = [paths.cafile, paths.openssl_cafile]
    try:
        import certifi
        candidates.insert(0 if prefer_certifi else len(candidates), certifi.where())
    except ImportError:
        pass
    for candidate in dict.fromkeys(candidates):
        if not isinstance(candidate, str) or not candidate or not Path(candidate).is_file():
            continue
        try:
            context = ssl.create_default_context(cafile=candidate)
        except (OSError, ValueError):
            continue
        if context.cert_store_stats()["x509_ca"]:
            return candidate, context
    return None


def diagnose(exc):
    if isinstance(exc, ApprovedAssetRedirect):
        return "ASSET_REDIRECT"
    if isinstance(exc, urllib.error.HTTPError):
        return "TRANSIENT_HTTP" if exc.code in TRANSIENT_HTTP else "HTTP_REJECTED"
    cause = exc.reason if isinstance(exc, urllib.error.URLError) else exc
    if isinstance(cause, ssl.SSLError):
        return "TLS_REJECTED"
    if isinstance(cause, TimeoutError):
        return "TIMEOUT"
    if isinstance(cause, (http.client.IncompleteRead, http.client.RemoteDisconnected)):
        return "TRANSIENT_NETWORK"
    if isinstance(cause, OSError) and cause.errno in (
            errno.ECONNRESET, errno.ECONNREFUSED, errno.ETIMEDOUT,
            errno.EHOSTUNREACH, errno.ENETUNREACH):
        return "TRANSIENT_NETWORK"
    if isinstance(cause, ValueError):
        return "INVALID_RELEASE_DATA"
    return "UNCLASSIFIED_BLOCKED"


def read_with_retry(operation, *, sleep=time.sleep, tls_fallback=None):
    """Share one attempt budget across transient retries and a trusted CA repair."""
    events = []
    repaired = False
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            result = operation()
        except (OSError, ValueError, http.client.HTTPException) as exc:
            category = diagnose(exc)
            event = {"attempt": attempt, "diagnosis": category}
            events.append(event)
            if isinstance(exc, urllib.error.HTTPError):
                exc.close()
            if (attempt < MAX_ATTEMPTS and not repaired and tls_fallback is not None
                    and certificate_rejected(exc) and tls_fallback()):
                event["repair"] = "TRUSTED_CA_RETRY"
                repaired = True
                continue
            if category not in ("TRANSIENT_HTTP", "TIMEOUT", "TRANSIENT_NETWORK", "ASSET_REDIRECT"):
                return {"status": "BLOCKED", "diagnostics": events, "attempts": attempt}
            if attempt == MAX_ATTEMPTS:
                return {"status": "RETRY_EXHAUSTED", "diagnostics": events, "attempts": attempt}
            if category != "ASSET_REDIRECT":
                sleep(attempt)
        else:
            return {**result, "diagnostics": events, "attempts": attempt}
