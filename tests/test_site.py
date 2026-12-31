"""Check generated HTML and local assets using Python's standard library."""
import os
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(os.getenv("SITE_OUTPUT", "public"))
PREFIX = "/cafecito-2026-rewind/"


class Page(HTMLParser):
    def __init__(self):
        """Initialize an HTML parser that records headings and link or source URLs."""
        super().__init__()
        self.urls = []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        """Capture main headings and link or asset references from an opening tag."""
        if tag == "h1":
            self.h1 += 1
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.urls.append(value)


class SiteTests(unittest.TestCase):
    def test_required_pages(self):
        """Verify both required pages exist and each contains exactly one main heading."""
        for name in ("index.html", "2026/index.html"):
            with self.subTest(name=name):
                path = ROOT / name
                self.assertTrue(path.is_file(), name)
                page = Page()
                page.feed(path.read_text())
                self.assertEqual(page.h1, 1)

    def test_archive_contains_snapshot_summary(self):
        """Verify the rendered archive contains activity, milestones, and coverage information."""
        html = (ROOT / "2026/index.html").read_text()
        self.assertIn("Public GitHub activity", html)
        self.assertIn("Selected milestones", html)
        self.assertIn("exclusive UTC cutoff", html)

    def test_local_links_and_assets(self):
        """Verify internal links and assets resolve under the GitHub Pages project subpath."""
        pages = list(ROOT.rglob("*.html"))
        self.assertTrue(pages)
        for path in pages:
            page = Page()
            page.feed(path.read_text())
            for url in page.urls:
                parsed = urlsplit(url)
                # Leave external destinations and fragment-only anchors to the browser.
                if parsed.scheme or parsed.netloc or not parsed.path:
                    continue
                with self.subTest(page=path, url=url):
                    if parsed.path.startswith("/"):
                        self.assertTrue(parsed.path.startswith(PREFIX), url)
                        target = ROOT / parsed.path.removeprefix(PREFIX)
                    else:
                        target = path.parent / parsed.path
                    if target.is_dir():
                        target /= "index.html"
                    self.assertTrue(target.is_file(), target)


if __name__ == "__main__":
    unittest.main()
