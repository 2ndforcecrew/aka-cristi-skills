"""Keep the Motion Library's published inventory tied to its real registries."""
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / "apps" / "motion-library"
REGISTRY_FILES = (
    "app.js",
    "premium.js",
    "harvest-20261216.js",
    "harvest-20261219.js",
    "harvest-20261222.js",
    "harvest-20261225.js",
)


class MotionLibraryRegistryTests(unittest.TestCase):
    def test_registry_count_matches_page_and_documentation(self):
        ids = []
        for filename in REGISTRY_FILES:
            source = (LIBRARY / filename).read_text(encoding="utf-8")
            ids.extend(re.findall(r"""\bid:\s*['"]([0-9]{2,3})['"]""", source))

        self.assertEqual(len(ids), len(set(ids)), "demo IDs must be unique")
        self.assertEqual(len(ids), 106, "update this expected count only with a registry change")

        html = (LIBRARY / "index.html").read_text(encoding="utf-8")
        readme = (LIBRARY / "README.md").read_text(encoding="utf-8")
        self.assertRegex(html, rf'<strong id="demoCount">{len(ids)}</strong>')
        self.assertIn(f"{len(ids)} registered interactive motion prototypes", html)
        self.assertIn(f"{len(ids)} registered interactive prototypes", readme)

    def test_source_register_count_and_status_are_reported(self):
        source = (LIBRARY / "sources.js").read_text(encoding="utf-8")
        match = re.search(r"window\.MOTION_SOURCES=(\[[\s\S]*\]);", source)
        self.assertIsNotNone(match, "sources.js must expose its JSON source register")
        sources = json.loads(match.group(1))
        statuses = {}
        for item in sources:
            statuses[item["status"]] = statuses.get(item["status"], 0) + 1

        self.assertEqual(len(sources), 47)
        self.assertEqual(statuses, {"NOT_RUN": 43, "LIMITED": 4})


if __name__ == "__main__":
    unittest.main()
