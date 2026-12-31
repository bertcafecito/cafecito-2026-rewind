"""Shared local static server and Chromium settings for browser and audit tools."""
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "public"
PREFIX = "/cafecito-2026-rewind/"


class QuietFixtureHandler(SimpleHTTPRequestHandler):
    """Serve generated artifacts without logging every request."""

    def log_message(self, format, *args):
        """Suppress routine fixture request logs."""


def launch_fixture(directory):
    """Expose the Pages project subpath on loopback and return the running server."""
    (Path(directory) / PREFIX.strip("/")).symlink_to(PUBLIC, target_is_directory=True)
    handler = partial(QuietFixtureHandler, directory=directory)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    Thread(target=server.serve_forever, daemon=True).start()
    return server


def chromium_options():
    """Use Playwright's pinned Chromium, or a supplied local executable."""
    options = {"args": ["--no-sandbox", "--disable-gpu", "--disable-software-rasterizer",
                       "--disable-webgl", "--no-zygote"]}
    if executable := os.getenv("CHROMIUM_EXECUTABLE"):
        options["executable_path"] = executable
    return options


def fixture_url(server):
    """Return the local project URL, including the GitHub Pages subpath."""
    return f"http://127.0.0.1:{server.server_port}{PREFIX}"
