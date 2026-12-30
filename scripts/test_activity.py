"""Offline tests: actual public metadata is fetched only by update_activity.py."""
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from update_activity import PROJECTS, normalized, render, write_if_changed


class ActivityTests(unittest.TestCase):
    def sample(self):
        return {
            repo: {
                "private": False,
                "pushed_at": f"2026-01-0{i+1}T12:00:00Z",
                "language": "Python" if i % 2 else "TypeScript",
            }
            for i, (_, repo, _) in enumerate(PROJECTS)
        }

    def test_render_is_well_formed_and_newest_first(self):
        svg = render(self.sample())
        ElementTree.fromstring(svg)
        self.assertLess(svg.index("2026-01-04"), svg.index("2026-01-01"))
        for title, _, kind in PROJECTS:
            self.assertIn(title, svg)
            self.assertIn(kind, svg)
        self.assertEqual(svg, render(self.sample()))

    def test_escapes_api_text(self):
        data = self.sample()
        data[PROJECTS[0][1]]["language"] = "A & B <C>"
        svg = render(data)
        ElementTree.fromstring(svg)
        self.assertIn("A &amp; B &lt;C&gt;", svg)

    def test_rejects_private_or_malformed_metadata(self):
        for data in (
            {"private": True, "pushed_at": "2026-01-01T00:00:00Z"},
            {"pushed_at": "2026-01-01T00:00:00Z"},
            {"private": False, "pushed_at": None},
            {"private": False, "pushed_at": "bad"},
            {"private": False, "pushed_at": "2026-01-01T00:00:00"},
        ):
            with self.assertRaises(ValueError):
                normalized("example/repo", data)

    def test_write_only_on_change(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "card.svg"
            self.assertTrue(write_if_changed(path, "<svg/>"))
            self.assertFalse(write_if_changed(path, "<svg/>"))
            self.assertTrue(write_if_changed(path, "<svg>new</svg>"))
            self.assertEqual(path.read_text(), "<svg>new</svg>")


if __name__ == "__main__":
    unittest.main()
