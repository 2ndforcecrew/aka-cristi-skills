"""Deterministic fault injection for bounded read-only update repair."""
import errno
import ssl
import unittest
import urllib.error
from unittest.mock import Mock
from tools import update_repair as repair


class UpdateRepairTests(unittest.TestCase):
    def test_transient_failure_then_verified_success(self):
        operation = Mock(side_effect=[TimeoutError(), {"status": "UPDATE_AVAILABLE"}])
        sleep = Mock()
        result = repair.read_with_retry(operation, sleep=sleep)
        self.assertEqual(result["status"], "UPDATE_AVAILABLE")
        self.assertEqual(result["attempts"], 2)
        self.assertEqual(result["diagnostics"], [{"attempt": 1, "diagnosis": "TIMEOUT"}])
        sleep.assert_called_once_with(1)

    def test_persistent_failure_stops_after_three_attempts(self):
        operation = Mock(side_effect=OSError(errno.ECONNRESET, "reset"))
        sleep = Mock()
        result = repair.read_with_retry(operation, sleep=sleep)
        self.assertEqual(result["status"], "RETRY_EXHAUSTED")
        self.assertEqual(operation.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    def test_tls_rejection_is_never_retried(self):
        operation = Mock(side_effect=urllib.error.URLError(ssl.SSLCertVerificationError("invalid")))
        sleep = Mock()
        result = repair.read_with_retry(operation, sleep=sleep)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertEqual(result["diagnostics"][0]["diagnosis"], "TLS_REJECTED")
        operation.assert_called_once()
        sleep.assert_not_called()

    def test_invalid_metadata_fails_closed(self):
        operation = Mock(side_effect=ValueError("invalid release"))
        self.assertEqual(repair.read_with_retry(operation, sleep=Mock())["status"], "BLOCKED")
        operation.assert_called_once()

    def test_http_categories(self):
        for code in (408, 429, 500, 502, 503, 504):
            self.assertEqual(repair.diagnose(urllib.error.HTTPError("https://example.invalid", code, "", None, None)), "TRANSIENT_HTTP")
        self.assertEqual(repair.diagnose(urllib.error.HTTPError("https://example.invalid", 403, "", None, None)), "HTTP_REJECTED")
