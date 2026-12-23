"""The redesign's shell in a browser (next-site 9.9, docs/next-site.md): tabs, phone tab bar,
league switch, dark theme, season timeline, week stepper and sheet, live data and the new version note.

Checks that need no browser are in tests/test_next_site.py."""

from __future__ import annotations

import json
from datetime import datetime, timedelta

from tests.layout.controls import LEAGUE, VIEWS
from tests.layout.snapshot import site_data, snapshot_now
from tests.layout.game_states import fixture_week, open_next_states, scoreboard
from tests.layout.test_layout import open_view

TAB_NAMES = ["Home", "Week", "Season", "Managers", "Players", "History"]


def _bg_lightness(page) -> float:
    """OKLCH lightness of the page background, measured from the rendered colour."""
    return page.evaluate("""() => {
      const c = document.createElement('canvas').getContext('2d');
      c.fillStyle = getComputedStyle(document.documentElement).backgroundColor; c.fillRect(0, 0, 1, 1);
      const [r, g, b] = [...c.getImageData(0, 0, 1, 1).data].slice(0, 3).map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; });
      const l = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
      const m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
      const s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
      return 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s;
    }""")


def test_six_tabs_in_order(open_page):
    """9.9.6: every page shows the six tabs in order, the open one marked as the current page."""
    for view, current in (("next-home", "Home"), ("next-season", "Season"), ("next-history", "History")):
        page, relay, ctx = open_view(open_page, view, 1280)
        tabs = page.eval_on_selector_all(".tabs a.tab-link", "els => els.map((e) => [e.textContent.trim(), e.getAttribute('aria-current')])")
        assert [t for t, _ in tabs] == TAB_NAMES, tabs
        assert [t for t, c in tabs if c == "page"] == [current], tabs


def test_phone_tab_bar(open_page):
    """9.9.6.1: below 700 px the tabs sit in a bar fixed to the bottom, each at least 48 x 48 px, and
    the page's last line scrolls clear of the bar."""
    page, relay, ctx = open_view(open_page, "next-season", 390)
    assert not page.locator(".tabs").is_visible()
    bar = page.evaluate("""() => {
      const bar = document.getElementById('tab-bar'), r = bar.getBoundingClientRect();
      const links = [...bar.querySelectorAll('a.bar-link')].map((a) => { const b = a.getBoundingClientRect(); return [a.textContent.trim(), b.width, b.height]; });
      return { position: getComputedStyle(bar).position, bottom: r.bottom, height: r.height, top: r.top, inner: innerHeight, links };
    }""")
    assert bar["position"] == "fixed" and abs(bar["bottom"] - bar["inner"]) <= 1, bar
    assert [n for n, _, _ in bar["links"]] == TAB_NAMES, bar
    assert all(w >= 48 and h >= 48 for _, w, h in bar["links"]), bar
    page.evaluate("document.querySelector('main').insertAdjacentHTML('beforeend', '<p id=\"last-line\">' + 'Filler line. '.repeat(400) + '</p>')")
    page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")
    page.wait_for_timeout(200)
    last = page.evaluate("document.getElementById('last-line').getBoundingClientRect().bottom")
    assert last <= bar["top"] + 0.5, f"the last line ends at {last}, under the tab bar at {bar['top']}"


def test_league_switch_keeps_the_tab(open_page):
    """9.9.6.2: picking Redraft on Dynasty's Week page opens Redraft's Week page, and a reload keeps it."""
    page, relay, ctx = open_view(open_page, "next-week", 1280)
    page.click(".league-switch a.league-link:not([aria-current])")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(300)
    assert "week.html" in page.url and "league=redraft" in page.url, page.url
    page.reload()
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(300)
    assert page.eval_on_selector(".league-link[aria-current]", "e => e.textContent.trim()") == "Redraft"
    assert page.eval_on_selector(".tab-link[aria-current]", "e => e.textContent.trim()") == "Week"


def test_dark_whatever_the_preference(browser, base_url):
    """9.9.3: a visitor whose system prefers light mode still gets the dark page (L 0.17 +/- 0.03)."""
    for scheme in ("light", "dark"):
        page = browser.new_page(viewport={"width": 1280, "height": 860}, color_scheme=scheme)
        page.goto(f"{base_url}/{VIEWS['next-home'].path}")
        page.wait_for_load_state("networkidle")
        assert abs(_bg_lightness(page) - 0.17) <= 0.03, f"{scheme} preference: background L {_bg_lightness(page):.3f}"
        page.close()


def _chips(page):
    return page.eval_on_selector_all(".timeline-row a.chip", """els => els.map((e) => ({
      text: e.textContent.trim(), cls: e.className, label: e.getAttribute('aria-label') }))""")


def test_timeline_chips(open_page):
    """9.9.7: one chip each for the Draft, the Preseason, every regular week and every playoff week,
    past, current and future marked, and the current week Live while its games are played."""
    league = json.loads((site_data() / f"{LEAGUE}.json").read_text(encoding="utf-8"))
    games = json.loads((site_data() / LEAGUE / "games" / "index.json").read_text(encoding="utf-8"))
    page, relay, ctx = open_view(open_page, "next-week", 1280)
    chips = _chips(page)
    assert len(chips) == 2 + league["regular_season_weeks"] + len(league["playoff_weeks"]), chips
    assert chips[0]["label"] == "Draft" and chips[1]["label"] == "Preseason"
    assert [c["label"] for c in chips[-3:]] == ["Quarters", "Semis", "Final"]
    current = games["current"]
    regular = chips[2:2 + league["regular_season_weeks"]]
    for week, chip in enumerate(regular, start=1):
        want = "is-past" if week < current else "is-current" if week == current else "is-future"
        assert want in chip["cls"], (week, chip)
    week_file = next(w["file"] for w in games["weeks"] if w["week"] == current)
    nfl = json.loads((site_data() / LEAGUE / "games" / week_file).read_text(encoding="utf-8")).get("nfl") or {}
    playing = scoreboard_live(nfl)
    if current <= league["regular_season_weeks"]:
        assert ("Live" in regular[current - 1]["text"]) == playing, (nfl.get("fetched_at"), regular[current - 1])
    # no wider than the screen, even at 700 px
    page.set_viewport_size({"width": 700, "height": 860})
    page.wait_for_timeout(200)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def scoreboard_live(nfl: dict) -> bool:
    """The 9.9.9 rule in Python: a game in progress and the scoreboard read at most 10 minutes ago."""
    at = nfl.get("fetched_at")
    if not at or not any(g.get("state") == "in_progress" for g in nfl.get("games") or []):
        return False
    return snapshot_now() - datetime.fromisoformat(at) <= timedelta(minutes=10)


def _with_scoreboard(page, nfl: dict, path: str = "week.html"):
    """Serve the fixture week with the given scoreboard on a page and reload it."""
    week = fixture_week()
    week["nfl"] = nfl
    page.goto(page.url.split("/")[0] + "//" + page.url.split("/")[2] + f"/{path}?league={LEAGUE}")
    open_next_states(page, week)
    return week


def _live_marks(page) -> dict:
    return page.evaluate("""() => ({
      chip: [...document.querySelectorAll('.timeline-row .chip.is-current')].some((c) => /Live/.test(c.textContent)),
      title: !!document.querySelector('#week-live') && !document.querySelector('#week-live').hidden,
      status: (document.querySelector('#week-status') || {}).textContent || '',
    })""")


def test_live_from_the_scoreboard(open_page):
    """9.9.9: Live on the timeline chip and the Week title while the scoreboard shows a game in progress;
    no Live when every game is final or scheduled, whatever the cards say."""
    page, relay = open_page(f"week.html?league={LEAGUE}", 1280)
    _with_scoreboard(page, scoreboard("in_progress", 2))
    marks = _live_marks(page)
    assert marks["chip"] and marks["title"], marks
    _with_scoreboard(page, scoreboard("final", 2))
    marks = _live_marks(page)
    assert not marks["chip"] and not marks["title"], marks


def test_stale_scoreboard(open_page):
    """9.9.9.1: a scoreboard read more than 10 minutes ago turns Live off; the time of the last update shows."""
    page, relay = open_page(f"week.html?league={LEAGUE}", 1280)
    _with_scoreboard(page, scoreboard("in_progress", 13))
    marks = _live_marks(page)
    assert not marks["chip"] and not marks["title"], marks
    assert marks["status"].startswith("Updated"), marks


def test_week_stepper_and_sheet(open_page):
    """9.9.7.2: below 700 px the stepper names the shown week; its sheet lists every chip, and picking
    week 3 closes the sheet and opens week 3."""
    page, relay, ctx = open_view(open_page, "next-week", 390)
    assert not page.locator(".timeline-row").is_visible()
    assert page.locator(".stepper").is_visible()
    page.click("#step-open")
    page.wait_for_timeout(300)
    assert page.locator("#season-sheet").is_visible()
    sheet = page.eval_on_selector_all("#season-sheet a.chip", "els => els.length")
    assert sheet == page.eval_on_selector_all(".timeline-row a.chip", "els => els.length")
    page.click("#season-sheet a.chip[aria-label='Week 3']")
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(300)
    assert "week=3" in page.url and not page.locator("#season-sheet").is_visible()
    assert page.eval_on_selector(".step-week", "e => e.textContent.trim()").startswith("Week 3")
    # Escape closes the sheet too
    page.click("#step-open")
    page.wait_for_timeout(200)
    page.keyboard.press("Escape")
    page.wait_for_timeout(200)
    assert not page.locator("#season-sheet").is_visible()


def test_live_bundle_reaches_next(open_page):
    """5.3.4: the pages read the live bundle: a bundle making week 10 the
    current week with games being played marks week 10 Live on the timeline."""
    week_file = f"{LEAGUE}/games/week_10.json"
    games_index = json.loads((site_data() / LEAGUE / "games" / "index.json").read_text(encoding="utf-8"))
    games_index["current"] = 10
    for w in games_index["weeks"]:
        w["kind"] = "final" if w["week"] < 10 else "current" if w["week"] == 10 else "upcoming"
    week = json.loads((site_data() / week_file).read_text(encoding="utf-8"))
    for g in week["games"]:
        g["state"] = "scoring"
    week["nfl"] = scoreboard("in_progress")  # the bundle's scoreboard drives Live (9.9.9)
    page, relay, ctx = open_view(open_page, "next-week", 1280)
    relay.live = {
        "generated_at": "2099-01-01T00:00:00+00:00",
        "games": {"2099-01-KC@BUF": "in_progress"},
        "files": {f"{LEAGUE}.json": json.loads((site_data() / f"{LEAGUE}.json").read_text(encoding="utf-8")),
                  f"{LEAGUE}/games/index.json": games_index, week_file: week},
    }
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(1000)
    chip = next(c for c in _chips(page) if c["label"].startswith("Week 10"))
    assert "is-current" in chip["cls"] and "Live" in chip["text"], chip


def test_new_version_note_on_next(open_page):
    """5.3.5: new site code deployed while a page is open shows the new version note."""
    page, relay, ctx = open_view(open_page, "next-home", 390)
    page.route("**/version.json", lambda route: route.fulfill(status=200, json={"code": "0000000000"}))
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(800)
    note = page.locator("#version-note")
    assert note.is_visible()
    box = note.bounding_box()
    bar = page.locator("#tab-bar").bounding_box()
    assert box["y"] + box["height"] <= bar["y"] + 0.5, "the note must sit above the phone tab bar"
