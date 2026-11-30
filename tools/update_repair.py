"""Bounded repair policy for read-only update operations.

Never replay a mutating installation, bypass TLS, or retry rejected provenance.
"""
import errno
import ssl
import time
import urllib.error

TRANSIENT_HTTP = {408, 429, 500, 502, 503, 504}


def diagnose(exc):
    if isinstance(exc, urllib.error.HTTPError):
        return "TRANSIENT_HTTP" if exc.code in TRANSIENT_HTTP else "HTTP_REJECTED"
    cause = exc.reason if isinstance(exc, urllib.error.URLError) else exc
    if isinstance(cause, ssl.SSLError):
        return "TLS_REJECTED"
    if isinstance(cause, TimeoutError):
        return "TIMEOUT"
    if isinstance(cause, OSError) and cause.errno in (
            errno.ECONNRESET, errno.ECONNREFUSED, errno.ETIMEDOUT,
            errno.EHOSTUNREACH, errno.ENETUNREACH):
        return "TRANSIENT_NETWORK"
    return "UNCLASSIFIED_BLOCKED"


def read_with_retry(operation, *, sleep=time.sleep):
    """At most three attempts; successful return must pass operation validation."""
    events = []
    for attempt in range(1, 4):
        try:
            result = operation()
        except (OSError, ValueError) as exc:
            category = diagnose(exc)
            events.append({"attempt": attempt, "diagnosis": category})
            if category not in ("TRANSIENT_HTTP", "TIMEOUT", "TRANSIENT_NETWORK"):
                return {"status": "BLOCKED", "diagnostics": events}
            if attempt == 3:
                return {"status": "RETRY_EXHAUSTED", "diagnostics": events}
            sleep(attempt)
        else:
            return {**result, "diagnostics": events, "attempts": attempt}
