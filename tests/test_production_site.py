"""Check discoverability, navigation targets, privacy and static asset budgets."""
import base64
import hashlib
import json
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from urllib.parse import unquote, urljoin, urlsplit

from test_site import Page, PREFIX, REQUIRED_PAGES, ROOT

ORIGIN = "https://bertcafecito.github.io"
BASE = ORIGIN + PREFIX
BUDGETS = {"css": 25_000, "js": 20_000, "image": 100_000}
PAGE_BUDGET = 175_000


class ProductionPage(Page):
    """Extend the basic HTML parser with anchors, runtime assets and JSON-LD."""

    def __init__(self):
        """Initialize additional production checks."""
        super().__init__()
        self.ids = []
        self.assets = []
        self.json_ld = []
        self.reading_json_ld = False
        self.main = []
        self.lang = None

    def handle_starttag(self, tag, attrs):
        """Record anchor targets, metadata, and locally loaded assets."""
        super().handle_starttag(tag, attrs)
        attributes = dict(attrs)
        if attributes.get("id"):
            self.ids.append(attributes["id"])
        if tag == "html":
            self.lang = attributes.get("lang")
        if tag == "main":
            self.main.append(attributes)
        if tag == "script" and attributes.get("type") == "application/ld+json":
            self.reading_json_ld = True
            self.json_ld.append("")
        if tag == "link" and attributes.get("rel") == "stylesheet":
            self.assets.append(("css", attributes["href"], attributes.get("integrity")))
        if tag == "script" and attributes.get("src"):
            self.assets.append(("js", attributes["src"], attributes.get("integrity")))
        if tag == "img":
            self.assets.append(("image", attributes["src"], None))

    def handle_data(self, data):
        """Collect structured-data JSON without parsing other script or prose text."""
        if self.reading_json_ld:
            self.json_ld[-1] += data

    def handle_endtag(self, tag):
        """Stop collecting structured data after the script closes."""
        if tag == "script":
            self.reading_json_ld = False


def page_url(path):
    """Convert a generated page path into its public directory-style URL."""
    return BASE + path.removesuffix("index.html") if path.endswith("index.html") else BASE + path


def local_path(url, source):
    """Resolve a same-project URL to its generated local file, or return None off-site."""
    parsed = urlsplit(urljoin(source, url))
    if parsed.netloc != urlsplit(BASE).netloc:
        return None
    if not parsed.path.startswith(PREFIX):
        raise ValueError(f"Internal URL escapes the Pages project: {url}")
    file = ROOT / unquote(parsed.path.removeprefix(PREFIX))
    return file / "index.html" if file.is_dir() else file


class ProductionTests(unittest.TestCase):
    def setUp(self):
        """Read all required archive pages and the custom missing-page fallback."""
        self.pages = {}
        for path in (*REQUIRED_PAGES, "404.html"):
            page = ProductionPage()
            page.feed((ROOT / path).read_text())
            self.pages[path] = page

    def test_structured_data_and_social_metadata(self):
        """Confirm every public archive page has accurate canonical-linked metadata."""
        for path, page in self.pages.items():
            with self.subTest(page=path):
                self.assertEqual(page.meta["referrer"], "no-referrer")
                self.assertEqual(page.meta["og:image:width"], "1200")
                self.assertEqual(page.meta["og:image:height"], "800")
                self.assertEqual(page.meta["twitter:image"], page.meta["og:image"])
                self.assertEqual(page.meta["twitter:title"], page.meta["og:title"])
                if path == "404.html":
                    self.assertIn("noindex", page.meta["robots"])
                    self.assertFalse(page.json_ld)
                    continue
                self.assertEqual(len(page.json_ld), 1)
                schema = json.loads(page.json_ld[0])
                self.assertEqual(schema["@context"], "https://schema.org")
                self.assertEqual(schema["url"], page.canonical[0])
                self.assertEqual(schema["author"]["name"], "Bert Cafecito")
                self.assertEqual(schema["description"], page.meta["description"])

    def test_sitemap_and_robots(self):
        """Keep the generated sitemap aligned with all indexable archive pages."""
        sitemap = ET.parse(ROOT / "sitemap.xml")
        urls = {node.text for node in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
        self.assertEqual(urls, {page_url(path) for path in REQUIRED_PAGES})
        self.assertIn(f"Sitemap: {BASE}sitemap.xml", (ROOT / "robots.txt").read_text())

    def test_anchor_targets_and_keyboard_landmarks(self):
        """Reject duplicate IDs, broken internal fragments and inaccessible skip targets."""
        for path, page in self.pages.items():
            with self.subTest(page=path):
                self.assertTrue(page.lang)
                self.assertEqual(len(page.main), 1)
                self.assertEqual(page.main[0].get("id"), "main")
                self.assertEqual(page.main[0].get("tabindex"), "-1")
                self.assertFalse([key for key, count in Counter(page.ids).items() if count > 1])
                for url in page.urls:
                    fragment = unquote(urlsplit(url).fragment)
                    if not fragment:
                        continue
                    target = local_path(url, page_url(path))
                    if target is None:
                        continue
                    target_page = self.pages[target.relative_to(ROOT).as_posix()]
                    self.assertIn(fragment, target_page.ids, url)

    def test_page_specific_stylesheets_are_isolated(self):
        """Reuse the same shared stylesheet but load each page-specific bundle only where needed."""
        sheets = {}
        for name in ("index.html", "2026/barista/index.html", "2026/about/index.html"):
            page = ProductionPage()
            page.feed((ROOT / name).read_text())
            sheets[name] = [url for kind, url, _ in page.assets if kind == "css"]
        shared = sheets["index.html"]
        self.assertEqual(len(shared), 1)
        for view in ("barista", "about"):
            styles = sheets[f"2026/{view}/index.html"]
            self.assertEqual(styles[0], shared[0])
            self.assertEqual(len(styles), 2)
            self.assertIn(f"/css/{view}.min.", styles[1])

    def test_static_asset_budgets_and_integrity(self):
        """Prevent oversized or external runtime assets and verify fingerprint integrity."""
        for path, page in self.pages.items():
            with self.subTest(page=path):
                total = (ROOT / path).stat().st_size
                for kind, url, integrity in page.assets:
                    asset = local_path(url, page_url(path))
                    self.assertIsNotNone(asset, f"External {kind}: {url}")
                    payload = asset.read_bytes()
                    total += len(payload)
                    self.assertLessEqual(len(payload), BUDGETS[kind], url)
                    if kind in ("css", "js"):
                        algorithm, expected = integrity.split("-", 1)
                        actual = base64.b64encode(hashlib.new(algorithm, payload).digest()).decode()
                        self.assertEqual(actual, expected, url)
                self.assertLessEqual(total, PAGE_BUDGET, path)


if __name__ == "__main__":
    unittest.main()
