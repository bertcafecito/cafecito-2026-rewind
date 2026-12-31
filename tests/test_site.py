"""Check generated HTML and local assets using Python's standard library."""
import json
import os
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(os.getenv("SITE_OUTPUT", "public"))
PREFIX = "/cafecito-2026-rewind/"
DATA = Path(__file__).resolve().parents[1] / "data/2026"
REQUIRED_PAGES = (
    "index.html",
    "2026/numbers/index.html",
    "2026/projects/index.html",
    "2026/lessons/index.html",
    "2026/about/index.html",
    "2026/barista/index.html",
    "2026/lessons/stories/2027-outlook/index.html",
    "2026/lessons/stories/building-for-fun/index.html",
    "2026/lessons/stories/community/index.html",
    "2026/lessons/stories/future-self-letter/index.html",
    "2026/lessons/stories/life-beyond-keyboard/index.html",
    "2026/lessons/stories/software-engineering/index.html",
    "2026/lessons/stories/year-in-review/index.html",

    "2026/projects/oreo-flavors/index.html",
    "2026/projects/bayonne-community-portal/index.html",
    "2026/projects/cafecito-software/index.html",
    "2026/projects/bayonne-events/index.html",
    "2026/projects/cafecito-rewind/index.html",
)


class Page(HTMLParser):
    def __init__(self):
        """Initialize an HTML parser that records headings and link or source URLs."""
        super().__init__()
        self.urls = []
        self.h1 = 0
        self.canonical = []
        self.current_links = []
        self.meta = {}
        self.images = []

    def handle_starttag(self, tag, attrs):
        """Capture main headings and link or asset references from an opening tag."""
        attributes = dict(attrs)
        if tag == "link" and attributes.get("rel") == "canonical":
            self.canonical.append(attributes.get("href"))
        if tag == "a" and attributes.get("aria-current") == "page":
            self.current_links.append(attributes.get("href"))
        if tag == "meta":
            self.meta[attributes.get("property") or attributes.get("name")] = attributes.get("content")
        if tag == "img":
            self.images.append(attributes)
        if tag == "h1":
            self.h1 += 1
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.urls.append(value)


class SiteTests(unittest.TestCase):
    def test_required_pages(self):
        """Verify every archive page exists and contains exactly one main heading."""
        for name in REQUIRED_PAGES:
            with self.subTest(name=name):
                path = ROOT / name
                self.assertTrue(path.is_file(), name)
                page = Page()
                page.feed(path.read_text())
                self.assertEqual(page.h1, 1)

    def test_archive_contains_snapshot_summary(self):
        """Verify the rendered archive contains activity, milestones, and coverage information."""
        html = (ROOT / "index.html").read_text()
        self.assertIn("My year in one number", html)
        self.assertIn("My developer awards", html)
        self.assertIn("Exclusive cutoff", html)
        for slug, target in (("2026/", PREFIX), ("2026/timeline/", PREFIX + "2026/projects/#milestone-journey"), ("2026/time-capsule/", PREFIX + "2026/lessons/")):
            redirect = (ROOT / slug / "index.html").read_text()
            self.assertIn("noindex", redirect)
            self.assertIn("url=" + target, redirect)

    def test_public_snapshot_drives_rendered_statistics(self):
        """Verify the home and numbers pages reflect the committed data, not hard-coded totals."""
        snapshot = json.loads((DATA / "github.json").read_text())
        milestones = json.loads((DATA / "milestones.json").read_text())["milestones"]
        home = (ROOT / "index.html").read_text()
        self.assertIn(f">{snapshot['totals']['commits']}</p>", home)
        for filename in ("2026/numbers/index.html",):
            with self.subTest(page=filename):
                html = (ROOT / filename).read_text()
                for key in ("commits", "pull_requests", "repositories"):
                    self.assertIn(f"<dd>{snapshot['totals'][key]}</dd>", html)
                self.assertIn(f"<dd>{len(milestones)}</dd>", html)
        timeline = (ROOT / "2026/projects/index.html").read_text()
        for milestone in milestones:
            self.assertIn(f'datetime={milestone["date"]}', timeline.replace('"', ""))
            self.assertIn(milestone["url"], timeline)

    def test_metadata_and_navigation(self):
        """Verify the canonical URL, social preview, active navigation, and image descriptions."""
        for filename in REQUIRED_PAGES:
            with self.subTest(page=filename):
                page = Page()
                page.feed((ROOT / filename).read_text())
                self.assertEqual(len(page.canonical), 1)
                self.assertTrue(page.canonical[0].startswith("https://bertcafecito.github.io" + PREFIX))
                self.assertTrue(page.meta.get("description"))
                self.assertTrue(page.meta.get("og:image", "").endswith("/images/coffee-workspace.webp"))
                self.assertTrue(page.meta.get("og:title"))
                if filename.count("/") <= 2:
                    self.assertEqual(len(page.current_links), 1)
                for image in page.images:
                    self.assertTrue(image.get("alt"), image.get("src"))
        self.assertTrue((ROOT / "images/coffee-workspace.webp").is_file())

    def test_project_profiles_link_to_scoped_repository_data(self):
        """Verify each featured project points to a source repository in the snapshot."""
        repositories = json.loads((DATA / "repositories.json").read_text())["repositories"]
        by_url = {row["url"]: row for row in repositories}
        for filename in REQUIRED_PAGES:
            if filename.startswith("2026/projects/") and filename.count("/") == 3:
                page = Page()
                page.feed((ROOT / filename).read_text())
                links = [url for url in page.urls if url in by_url]
                self.assertTrue(links, filename)
                html = (ROOT / filename).read_text()
                self.assertIn(f"<dd>{by_url[links[0]]['commits']}</dd>", html)

    def test_static_fallback_and_fingerprinted_module(self):
        """Verify all enhancements have server-rendered content and a local module asset."""
        numbers = (ROOT / "2026/numbers/index.html").read_text()
        for component in ("rewind-activity-chart", "rewind-project-universe"):
            self.assertIn(f"<{component}>", numbers)
        self.assertEqual(numbers.count("<table>"), 3)
        self.assertIn("data-metric=commits", numbers.replace('"', ""))
        projects = (ROOT / "2026/projects/index.html").read_text()
        self.assertIn("<rewind-project-explorer>", projects)
        self.assertEqual(projects.count("data-project"), 5)
        timeline = (ROOT / "2026/projects/index.html").read_text()
        self.assertIn("<rewind-timeline-filter>", timeline)
        self.assertEqual(timeline.count("<details open"), len(json.loads((DATA / "milestones.json").read_text())["milestones"]))
        for filename in ("index.html", "2026/numbers/index.html", "2026/projects/index.html", "2026/lessons/index.html"):
            page = Page()
            page.feed((ROOT / filename).read_text())
            scripts = [url for url in page.urls if "/js/rewind." in url]
            self.assertEqual(len(scripts), 1)
            self.assertTrue((ROOT / scripts[0].removeprefix(PREFIX)).is_file())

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
