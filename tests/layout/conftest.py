"""Fixtures for the browser layout check: a stamped copy of the site served locally, the installed
Chrome driven by Playwright, and simulated external services (the refresh relay, version.json,
data/index.json) so the check never starts a refresh.

The check is skipped when Playwright or Chrome is not available, unless LAYOUT_REQUIRED=1 (the
code-push workflow sets it), in which case a missing browser is a failure."""

from __future__ import annotations

import functools
import http.server
import json
import os
import shutil
import socketserver
import threading
from pathlib import Path

import pytest

from ffapp.stamp import stamp_site

SITE = Path(__file__).resolve().parents[2] / "site"
# Phone widths from StatCounter's US mobile screen statistics (October 2026: 414, 390, 384, 360,
# 402 and 393 px wide); 440 is the largest current iPhone. Re-check the statistics yearly.
WIDTHS = (360, 390, 414, 440, 768, 1000, 1280)
PHONE_WIDTHS = tuple(w for w in WIDTHS if w < 600)
# Linux (the CI runner) draws wider text than Windows: layout tests that measure text also run with this font
WIDE_FONT = "* { font-family: Verdana, 'DejaVu Sans', sans-serif !important; letter-spacing: 0.02em !important; }"
# Chromium stands for Chrome and Edge; WebKit for Safari. WebKit and Firefox run the
# engine-sensitive tests at these widths.
ENGINES = ("chromium", "webkit", "firefox")
OTHER_ENGINE_WIDTHS = (440, 1280)  # two widths keep the other engines' share small; the 20-minute budget (9.4.3.2) comes from the shards

# Each layout test gets at most this long (pytest-timeout, the browser extras). The slowest, the two whole-site
# accessibility tests, take about 8 minutes; a test stuck in a stalled browser (deploy run 89's shard 2,
# 2026-12-12, sat silent for the whole 30-minute step) then fails with its name and stack in the log, and the
# shard's other tests still run.
TEST_TIMEOUT = 900


def pytest_collection_modifyitems(config, items):
    if not config.pluginmanager.hasplugin("timeout"):
        return
    for item in items:
        if "layout" in item.path.parts and not item.get_closest_marker("timeout"):
            item.add_marker(pytest.mark.timeout(TEST_TIMEOUT))


def engine_cases(widths=WIDTHS, other_widths=OTHER_ENGINE_WIDTHS):
    """(engine, width) pairs: Chromium at every width, WebKit and Firefox at a subset."""
    return [("chromium", w) for w in widths] + [(e, w) for e in ENGINES[1:] for w in other_widths if w in widths or w in other_widths]
HEIGHT = 860


def _unavailable(reason: str):
    if os.environ.get("LAYOUT_REQUIRED") == "1":
        pytest.fail(f"layout check required but {reason}")
    pytest.skip(f"layout check skipped: {reason} (pip install -e \".[browser]\" and install Chrome)")


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep test output clean
        pass

    def send_error(self, code, message=None, explain=None):
        """A missing address gets the site's 404.html with status 404, as GitHub Pages serves it (next-site 9.9.14)."""
        page = Path(self.directory) / "404.html"
        if code == 404 and page.exists():
            body = page.read_bytes()
            self.send_response(404)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
            return
        super().send_error(code, message, explain)


@pytest.fixture(scope="session")
def site_copy(tmp_path_factory) -> Path:
    """The site with its data, stamped exactly as a deploy stamps it. site/data is not in git, so a
    clean checkout builds it offline from the committed records first (``ffapp build``)."""
    if not (SITE / "data" / "index.json").exists():
        import subprocess
        import sys

        subprocess.run([sys.executable, "-X", "utf8", "-m", "ffapp", "build"], cwd=SITE.parent, check=True)
    dest = tmp_path_factory.mktemp("layout") / "site"
    shutil.copytree(SITE, dest, ignore=shutil.ignore_patterns("__pycache__", "version.json"))
    stamp_site(dest)
    return dest


@pytest.fixture(scope="session")
def base_url(site_copy):
    handler = functools.partial(_Quiet, directory=str(site_copy))
    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()


@pytest.fixture(scope="session")
def _playwright():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        _unavailable("Playwright is not installed")
    pw = sync_playwright().start()
    launched = {}
    yield pw, launched
    for b in launched.values():
        b.close()
    pw.stop()


@pytest.fixture
def engine(request):
    """The browser engine a test runs in: Chromium unless the test is parametrized with one."""
    return getattr(request, "param", "chromium")


@pytest.fixture
def browser(_playwright, engine):
    """One browser per engine for the whole session: the installed Chrome for Chromium,
    Playwright's own builds for WebKit (Safari's engine) and Firefox."""
    pw, launched = _playwright
    if engine not in launched:
        try:
            launched[engine] = pw.chromium.launch(channel="chrome") if engine == "chromium" else getattr(pw, engine).launch()
        except Exception as exc:  # engine not installed on this machine
            _unavailable(f"{engine} could not start ({str(exc).splitlines()[0]}); run python -m playwright install webkit firefox")
    return launched[engine]


@pytest.fixture(scope="session")
def relay_url(site_copy) -> str | None:
    index = json.loads((site_copy / "data" / "index.json").read_text(encoding="utf-8"))
    return (index.get("refresh_url") or "").rstrip("/") or None


class Relay:
    """Simulated refresh relay: what /status, /refresh and /live answer."""

    def __init__(self):
        self.status = {"available": True, "mode": "quiet", "reason": None}
        self.refresh = (202, {"started": True, "minutes": 5, "mode": "quiet"})  # or (code, body), or "abort"
        self.live = None  # the live bundle (a dict), or None for "no bundle" (204)


@pytest.fixture
def open_page(browser, base_url, relay_url):
    """open_page(path, width) -> (page, relay). Every request to the relay is simulated."""
    pages = []

    def _open(path: str, width: int, relay: Relay | None = None):
        relay = relay or Relay()
        page = browser.new_page(viewport={"width": width, "height": HEIGHT})
        page.set_default_timeout(8000)
        pages.append(page)
        if relay_url:
            cors = {"Access-Control-Allow-Origin": "*"}

            def handle(route):
                url = route.request.url
                if url.endswith("/status"):
                    return route.fulfill(status=200, json=relay.status, headers=cors)
                if "/live" in url:
                    if relay.live == "abort":
                        return route.abort()
                    if relay.live is None:
                        return route.fulfill(status=204, body="", headers=cors)
                    return route.fulfill(status=200, json=relay.live, headers=cors)
                if relay.refresh == "abort":
                    return route.abort()
                code, body = relay.refresh
                return route.fulfill(status=code, json=body, headers=cors)

            page.route(f"{relay_url}/**", handle)
        # Loading gets 30 seconds, not the 8 that every later step gets: on a busy runner Firefox once
        # took longer than 8 to go quiet, which failed a test before it had checked anything.
        page.goto(f"{base_url}/{path}", timeout=30000)
        # "Network idle" is a settling aid, not a check: Firefox on a runner has twice sat past 30 seconds
        # without reporting it on a page that had loaded. The page's load event has fired by now (goto
        # waits for it), so when the idle signal does not come the test goes on, and its own waits and
        # assertions fail it if the page really is not ready.
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception as exc:
            if "Timeout" not in type(exc).__name__:
                raise
        page.wait_for_timeout(300)
        return page, relay

    yield _open
    for page in pages:
        page.close()
