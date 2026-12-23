"""Old addresses keep working after the cutover (next-site 9.9.13, 9.9.13.1, 9.9.14; docs/next-site.md,
"Old Addresses").

Classic addresses were one page with the view in the hash, so Home's forward.js maps them; the old
/next/ addresses are missing paths, so the test server answers them with 404.html, as GitHub Pages does.
Each case in CASES is one row of the table in docs/next-site.md."""

from __future__ import annotations

import json
from urllib.parse import parse_qs, urlsplit

import pytest

from tests.layout.snapshot import site_data

WIDTH = 1280
LEAGUES = ("dynasty", "redraft")

# (classic hash after "#<league>", page it opens, query beyond league=<league>)
CASES = [
    ("", "index.html", {}),
    ("/predictions", "index.html", {}),
    ("/no-such-page", "index.html", {}),
    ("/games/7", "week.html", {"week": "7"}),
    ("/games", "week.html", {}),
    ("/war", "players.html", {"tab": "standings"}),
    ("/positions", "players.html", {"tab": "positions"}),
    ("/managers", "managers.html", {}),
    ("/league", "history.html", {"tab": "records"}),
    ("/league/records", "history.html", {"tab": "records"}),
    ("/league/records/players", "history.html", {"tab": "records", "kind": "players"}),
    ("/league/schedule", "schedule.html", {}),
    ("/league/schedule/swap/2025", "schedule.html", {"view": "swap", "season": "2025"}),
    ("/league/draft", "history.html", {"tab": "drafts"}),
    ("/league/draft/table/2025", "history.html", {"tab": "drafts", "dview": "table", "draft": "2025"}),
    ("/league/preseason", "preseason.html", {}),
    ("/league/preseason/2025", "preseason.html", {"season": "2025"}),
    ("/league/trades", "history.html", {"tab": "trades"}),
    ("/league/trades/history", "history.html", {"tab": "trades"}),
    ("/league/trades/1234", "history.html", {"tab": "trades", "trade": "1234"}),
    ("/league/trades/1234/tree/5678", "history.html", {"tab": "trades", "trade": "1234", "view": "tree", "side": "5678"}),
]


def _query(url: str) -> dict[str, str]:
    return {k: v[0] for k, v in parse_qs(urlsplit(url).query).items()}


def _forwarded(page, file: str):
    page.wait_for_url(lambda u: urlsplit(u).path.endswith("/" + file) and "#" not in u.split("?")[0], timeout=15000)
    return page.url


@pytest.mark.parametrize("league", LEAGUES)
@pytest.mark.parametrize("hash_rest,file,query", CASES, ids=[c[0] or "/" for c in CASES])
def test_classic_addresses_forward(open_page, league, hash_rest, file, query):
    """9.9.13: each classic address opens the page that now shows the same thing."""
    page, _ = open_page(f"index.html#{league}{hash_rest}", WIDTH)
    if file != "index.html":
        _forwarded(page, file)
    else:
        page.wait_for_timeout(1500)   # Home stays: give forward.js time to have acted if it were going to
    url = page.url
    assert urlsplit(url).path.endswith("/" + file), url
    got = _query(url)
    if file != "index.html":
        assert got.get("league") == league, url
    for key, value in query.items():
        assert got.get(key) == value, (key, url)


def _a_manager(league: str) -> dict:
    index = json.loads((site_data() / "index.json").read_text(encoding="utf-8"))
    entry = next(l for l in index["leagues"] if l["key"] == league)
    return json.loads((site_data() / entry["managers"]["file"]).read_text(encoding="utf-8"))["managers"][0]


@pytest.mark.parametrize("league", LEAGUES)
def test_classic_manager_address(open_page, league):
    """9.9.13.1: a Manager's name in a classic address opens that Manager, ignoring case; an unknown
    name opens the Managers wall."""
    m = _a_manager(league)
    for name in (m["name"], m["name"].upper(), m.get("sleeper_name") or m["name"]):
        page, _ = open_page(f"index.html#{league}/managers/{name}", WIDTH)
        _forwarded(page, "managers.html")
        assert _query(page.url).get("manager") == m["user_id"], (name, page.url)
        page.close()
    page, _ = open_page(f"index.html#{league}/managers/Nobody%20By%20This%20Name", WIDTH)
    _forwarded(page, "managers.html")
    assert "manager" not in _query(page.url), page.url


@pytest.mark.parametrize("path,expect", [
    ("next/", "/"),
    ("next/index.html", "/index.html"),
    ("next/week.html?league=redraft&week=5#game-2", "/week.html?league=redraft&week=5#game-2"),
    ("next/history.html?league=dynasty&tab=trades", "/history.html?league=dynasty&tab=trades"),
])
def test_next_addresses_forward(open_page, base_url, path, expect):
    """9.9.14: an old /next/ address opens the same page, query and hash at the root."""
    page, _ = open_page(path, WIDTH)
    target = base_url + expect
    page.wait_for_url(lambda u: u.startswith(target.split("#")[0]) and "/next/" not in u, timeout=15000)
    if "#" in expect:
        assert page.url.endswith("#" + expect.split("#")[1]), page.url
    assert "/next/" not in page.url


def test_missing_page_shows_the_not_found_note(open_page):
    """9.9.14: any other missing address shows the not-found note with a link to Home."""
    page, _ = open_page("no-such-page.html", WIDTH)
    assert page.locator("h1").count() == 1
    assert page.locator('a[href="/"]').count() == 1
