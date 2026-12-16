import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from tools.visual_design_engine import SourceRegistry, PageParser, normalize_url, inspect_public_page, assert_public_host

class VisualDesignEngineTests(unittest.TestCase):
    def test_registry_schema_accepts_all_checked_in_source_ids(self):
        root = Path(__file__).resolve().parents[1]
        registry = json.loads((root / "skills/visual-design/references/sources/registry.json").read_text(encoding="utf-8"))
        schema = json.loads((root / "skills/visual-design/references/sources/registry.schema.json").read_text(encoding="utf-8"))
        pattern = schema["properties"]["sources"]["items"]["properties"]["id"]["pattern"]
        for row in registry["sources"]:
            with self.subTest(source_id=row["id"]):
                self.assertRegex(row["id"], pattern)

    def test_url_normalization(self):
        self.assertEqual(normalize_url("HTTPS://Example.COM/path#x"), "https://example.com/path")
    def test_rejects_unsafe_url_shapes(self):
        for url in ("file:///etc/passwd", "https://user:pass@example.com"):
            with self.subTest(url=url), self.assertRaises(ValueError): normalize_url(url)
    def test_parser_extracts_metadata_and_assets_as_references_only(self):
        parser = PageParser()
        parser.feed('<title>Studio</title><meta name="description" content="A studio"><link rel="stylesheet" href="/a.css"><script src="/gsap.js"></script><h1>Hello</h1>')
        result = parser.result()
        self.assertEqual(result["title"], "Studio")
        self.assertEqual(result["description"], "A studio")
        self.assertEqual(result["headings"][0]["text"], "Hello")
        self.assertEqual(result["scripts"], ["/gsap.js"])
    def test_registry_default_is_reference_only_and_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = SourceRegistry(Path(tmp) / "registry.json")
            row = registry.add("https://example.com/work")
            self.assertEqual(row["policy"], "reference-only")
            self.assertEqual(row["code_reuse"], "unknown")
            self.assertEqual(registry.validate(), [])
            self.assertEqual(len(json.loads(registry.path.read_text())["sources"]), 1)
    def test_duplicate_url_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = SourceRegistry(Path(tmp) / "r.json")
            registry.add("https://example.com/work")
            with self.assertRaisesRegex(ValueError, "already exists"): registry.add("https://EXAMPLE.com/work#top")
    def test_invalid_permissions_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = SourceRegistry(Path(tmp) / "r.json")
            with self.assertRaises(ValueError): registry.add("https://example.com", license_status="fake")
            with self.assertRaises(ValueError): registry.add("https://example.com", code_reuse="maybe")
    def test_case_draft_preserves_provenance_and_rights(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); registry = SourceRegistry(root / "r.json")
            row = registry.add("https://example.com", title="Example Studio")
            case = registry.create_case_draft(row["id"], case_dir=root / "cases")
            content = case.read_text()
            self.assertIn("evidence_status: REFERENCE_ONLY", content)
            self.assertIn("code_reuse: unknown", content)
            self.assertIn("Do not copy distinctive layout", content)
    def test_case_draft_will_not_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); registry = SourceRegistry(root / "r.json")
            row = registry.add("https://example.com", title="Example")
            registry.create_case_draft(row["id"], case_dir=root / "cases")
            with self.assertRaisesRegex(ValueError, "already exists"):
                registry.create_case_draft(row["id"], case_dir=root / "cases")
    @patch("tools.visual_design_engine.assert_public_host")
    @patch("tools.visual_design_engine.build_opener")
    def test_inspection_reports_heuristic_only_technology(self, opener, _host):
        class Headers(dict):
            def get_content_type(self): return "text/html"
            def get_content_charset(self): return "utf-8"
        class Response:
            headers = Headers()
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self, limit): return b"<title>Example</title><script src='/gsap.min.js'></script>"
        opener.return_value.open.return_value = Response()
        result = inspect_public_page("https://example.com")
        self.assertEqual(result["title"], "Example")
        self.assertEqual(result["technology_signals"][0]["name"], "GSAP")
        self.assertIn("heuristic", result["technology_signals"][0]["evidence"])
    @patch("tools.visual_design_engine.socket.getaddrinfo")
    def test_private_dns_is_rejected(self, getaddrinfo):
        getaddrinfo.return_value = [(None, None, None, None, ("192.168.1.4", 0))]
        with self.assertRaisesRegex(ValueError, "non-public"): assert_public_host("private.example")

if __name__ == "__main__": unittest.main()
