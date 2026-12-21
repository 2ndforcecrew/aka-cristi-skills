import unittest
from tools.visual_design_capture import public_url, validate_capture_report, VIEWPORTS

class VisualCaptureTests(unittest.TestCase):
    def test_accepts_public_https_url_shape(self):
        # DNS is mocked to avoid depending on external network in unit tests.
        from unittest.mock import patch
        with patch("tools.visual_design_capture.socket.getaddrinfo", return_value=[(None,None,None,None,("93.184.216.34",0))]):
            self.assertEqual(public_url("https://example.com"), "https://example.com")
    def test_rejects_local_and_private_addresses(self):
        for url in ("http://localhost", "http://127.0.0.1", "file:///tmp/x"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                public_url(url)
    def test_report_requires_all_viewports(self):
        report={"requested_url":"https://example.com","final_url":"https://example.com","captured_at":"now","viewports":{},"page_facts":{}}
        self.assertEqual(len(validate_capture_report(report)),3)
        for name in VIEWPORTS:
            report["viewports"][name]={"screenshot":name+".png"}
        self.assertEqual(validate_capture_report(report),[])

if __name__=="__main__": unittest.main()
