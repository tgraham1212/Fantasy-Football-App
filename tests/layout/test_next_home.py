"""Home (home-page 2.14 and children; next-home design.md, decision 10).

Each test serves the league's real files edited into one Home state (tests/layout/home_states.py) and
checks what Home draws from them.
"""

from __future__ import annotations

import math
import copy
import json

from tests.layout.controls import LEAGUE, fixed1
from tests.layout.snapshot import site_data
from tests.layout.home_states import ahead_week, board_week, files_for, install_home, league_with_stakes, scoreboard, stakes_for

WIDE = 1280
PATH = f"index.html?league={LEAGUE}"


def read(rel: str) -> dict:
    return json.loads((site_data() / rel).read_text(encoding="utf-8"))


def current_week() -> int:
    """The board state's week (home_states.board_week): the real current week, or the last regular-season
    week once the playoffs have begun."""
    return board_week()


def latest_recap() -> dict:
    index = read("index.json")
    entry = next(l for l in index["leagues"] if l["key"] == LEAGUE)
    return read(f"{LEAGUE}/recaps/week_{entry['recaps']['latest']:02d}.json")


def home(open_page, state: str, width: int = WIDE, extra: dict | None = None):
    page, relay = open_page(PATH, width)
    files = install_home(page, state, extra)
    return page, relay, files


def pct(p: float) -> str:
    return f"{int(p * 100 + 0.5)}%"      # halves round up, as the page's Math.round


def ordered(games):
    return sorted(games, key=lambda g: abs(g["teams"][0]["win_prob"] - 0.5))


def box(page, selector):
    return page.locator(selector).first.bounding_box()


def visible(page, selector) -> bool:
    return page.locator(selector).first.is_visible()


# -- the game board ---------------------------------------------------------------------------------------

def test_game_board(open_page):
    """2.14: the current week's title with Live, its games, the live movement chart, the storylines and the recap card."""
    page, _, files = home(open_page, "board")
    n = current_week()
    week = files[f"{LEAGUE}/games/week_{n:02d}.json"]
    assert page.inner_text("#home-title") == week["label"]
    assert visible(page, "#home-live") and "Live" in page.inner_text("#home-live")
    assert page.locator("#home-games a.home-card").count() == len(week["games"])
    assert page.inner_text("#home-move-title") == "Playoff Forecast, live"
    assert "This week's storylines" in page.inner_text("#home-stories")
    assert visible(page, "#home-recap a.recap-card")


def test_layout_follows_the_week(open_page):
    """2.14.1 and 2.14.6.1: the game board once a game has kicked off, Live or not, with the recap card
    last; before kickoff the recap card leads."""
    page, _, files = home(open_page, "board")
    assert page.evaluate("document.body.dataset.home") == "board"
    assert not visible(page, "#home-lead") and visible(page, "#home-recap .recap-card")
    n = current_week()
    saturday = copy.deepcopy(files[f"{LEAGUE}/games/week_{n:02d}.json"])
    saturday["nfl"] = scoreboard("final")
    page, _, _ = home(open_page, "board", extra={f"{LEAGUE}/games/week_{n:02d}.json": saturday})
    assert page.evaluate("document.body.dataset.home") == "board" and not visible(page, "#home-live")
    page, _, _ = home(open_page, "ahead")
    assert visible(page, "#home-lead .recap-card.is-wide") and not visible(page, "#home-recap")
    assert box(page, "#home-lead")["y"] < box(page, "#home-games")["y"]


def test_game_cards(open_page):
    """2.14.2: closest game first; each card names the leader's win probability and links to the game."""
    page, _, files = home(open_page, "board")
    n = current_week()
    games = ordered(files[f"{LEAGUE}/games/week_{n:02d}.json"]["games"])
    keys = page.eval_on_selector_all("#home-games a.home-card", "els => els.map((e) => e.dataset.key)")
    assert keys == [g["key"] for g in games]
    first = games[0]
    a, b = first["teams"]
    lead = a if a["win_prob"] >= 0.5 else b
    p = a["win_prob"] if lead is a else 1 - a["win_prob"]
    card = page.locator("#home-games a.home-card").first
    assert f"{pct(p)} {lead['display_name']}" in card.inner_text()
    href = card.get_attribute("href")
    assert f"week.html?week={n}" in href and "game=" in href


def test_matchup_cards_with_stakes(open_page):
    """2.14.2.1: before kickoff each side's win probability and what the game is worth; no line when the
    two figures round the same."""
    n = ahead_week()
    league = league_with_stakes(n)
    clinched = league["teams"][0]
    clinched["stakes"] = {"week": n, "opponent": 0, "win": 1.0, "loss": 1.0}
    page, _, files = home(open_page, "ahead", extra={f"{LEAGUE}.json": league})
    week = files[f"{LEAGUE}/games/week_{n:02d}.json"]
    by_name = {t["display_name"]: t for t in league["teams"]}
    for card in page.locator("#home-games a.home-card").all():
        text = card.inner_text()
        for g in week["games"]:
            if g["key"] != card.get_attribute("data-key"):
                continue
            for t in g["teams"]:
                s = by_name[t["display_name"]]["stakes"]
                line = f"Playoffs {pct(s['win'])} with a win, {pct(s['loss'])} with a loss"
                assert (line in text) == (pct(s["win"]) != pct(s["loss"])), (t["display_name"], text)
            assert pct(g["teams"][0]["win_prob"]) in text


def test_movement_chart(open_page):
    """2.14.3: each Manager's Playoff Forecast from the start of the week to now, blue up, red down."""
    page, _, _ = home(open_page, "board")
    league = read(f"{LEAGUE}.json")
    for t in league["teams"]:
        row = page.locator(f'#home-movement .move-row[data-user="{t["user_id"]}"]')
        ch = (t["change"] or {}).get("playoffs") or 0
        want = "up" if ch > 0.005 else "down" if ch < -0.005 else "flat"
        assert row.get_attribute("data-dir") == want, t["display_name"]
        assert row.locator(".move-after-text").inner_text() == pct(t["playoffs"])
    assert page.locator("#home-movement .move-row.is-cut").count() == 1


def _starter(week, pos=None):
    for g in week["games"]:
        for t in g["teams"]:
            for r in t["lineup"]:
                if r.get("player_id") and (pos is None or r["position"] == pos):
                    return g, t, r
    return None


def _quiet(week):
    """Every starter and team well below any record."""
    for g in week["games"]:
        for t in g["teams"]:
            t["points_so_far"] = 10.0
            for r in t["lineup"]:
                r["points"] = 1.0 if r.get("points") is not None else None


def test_record_watch(open_page):
    """2.14.4 and 2.14.4.1: a Player past the season's best Player game gets a silver band with his place
    in league history and a bar toward the league record; nothing passed, no band."""
    n = current_week()
    files = files_for("board")
    week = copy.deepcopy(files[f"{LEAGUE}/games/week_{n:02d}.json"])
    _quiet(week)
    recap = latest_recap()
    season_best = next(b for b in recap["season_best_players"] if b["position"] == "ALL")
    record = read(f"{LEAGUE}/records.json")["players"]["best_games"]["ALL"][0]["value"]
    g, t, r = _starter(week)
    r["points"] = round(season_best["value"] + 0.4, 1)
    assert r["points"] < record
    page, _, _ = home(open_page, "board", extra={f"{LEAGUE}/games/week_{n:02d}.json": week})
    band = page.locator("#home-watch .watch-band").first
    assert band.get_attribute("data-tag") == "season_best" and band.get_attribute("data-scope") == "ALL"
    text = band.inner_text()
    assert "Season best, live" in text and r["name"] in text and t["display_name"] in text
    assert f"League record {fixed1(record)}" in text
    width = page.eval_on_selector("#home-watch .watch-bar i", "e => parseFloat(e.style.width)")
    assert abs(width - r["points"] / record * 100) <= 0.5
    _quiet(week)
    page, _, _ = home(open_page, "board", extra={f"{LEAGUE}/games/week_{n:02d}.json": week})
    assert not visible(page, "#home-watch")


def test_records_watched(open_page):
    """2.14.4.2: a position's season best gets its own band; positions without a lineup slot never do;
    before week 4 there are no season bests."""
    n = current_week()
    week = copy.deepcopy(files_for("board")[f"{LEAGUE}/games/week_{n:02d}.json"])
    _quiet(week)
    recap = latest_recap()
    bests = {b["position"]: b["value"] for b in recap["season_best_players"]}
    pos = next(p for p in ("TE", "WR", "QB") if p in bests and bests[p] < bests["ALL"])
    _, _, r = _starter(week, pos)
    r["points"] = round(bests[pos] + 0.3, 1)
    page, _, _ = home(open_page, "board", extra={f"{LEAGUE}/games/week_{n:02d}.json": week})
    scopes = page.eval_on_selector_all("#home-watch .watch-band", "els => els.map((e) => e.dataset.scope)")
    assert scopes == [pos], scopes
    if "K" not in bests:
        assert "K" not in scopes
    early = copy.deepcopy(week)
    early["week"] = 3
    page, _, _ = home(open_page, "board", extra={f"{LEAGUE}/games/week_{n:02d}.json": early})
    assert not visible(page, "#home-watch")


def test_storylines(open_page):
    """2.14.5: the bubble Managers (15% to 85% at the start of the week) and the 4 largest swings."""
    page, _, files = home(open_page, "board")
    league = read(f"{LEAGUE}.json")
    start = {t["roster_id"]: t["playoffs"] - ((t["change"] or {}).get("playoffs") or 0) for t in league["teams"]}
    bubble = sorted([rid for rid, p in start.items() if 0.15 <= p <= 0.85], key=lambda rid: -start[rid])[:4]
    rows = page.eval_on_selector_all('[data-story="bubble"] .story-row', "els => els.map((e) => +e.dataset.roster)")
    assert rows == bubble
    n = current_week()
    wpa = sorted((abs(r["wpa"]) for g in files[f"{LEAGUE}/games/week_{n:02d}.json"]["games"] for t in g["teams"] for r in t["lineup"]
                  if r.get("wpa") is not None and r.get("player_id") and r.get("points") is not None), reverse=True)[:4]
    shown = page.eval_on_selector_all('[data-story="swings"] .swing-val', "els => els.map((e) => e.textContent)")
    assert [s.lstrip("+−").rstrip("%") for s in shown] == [str(math.floor(v * 100 + 0.5)) for v in wpa]  # as the page's Math.round: halves up


def test_look_ahead_storylines(open_page):
    """2.14.5.1: the games with the widest win-or-lose gap first, and the bubble teams' next games."""
    n = ahead_week()
    league = league_with_stakes(n)
    week = read(f"{LEAGUE}/games/week_{n:02d}.json")
    target = week["games"][-1]["teams"][1]
    for t in league["teams"]:
        if t["roster_id"] == target["roster_id"]:
            t["stakes"] = {"week": n, "opponent": 0, "win": 0.9, "loss": 0.3}
            t["playoffs"] = 0.5   # a bubble team, so the next-games story has a row even once every team is in or out
    page, _, _ = home(open_page, "ahead", extra={f"{LEAGUE}.json": league})
    first = page.locator('[data-story="stakes"] .stake-row').first.inner_text()
    assert target["display_name"] in first and "90% with a win, 30% with a loss" in first
    assert page.locator('[data-story="next"]').count() == 1


def test_last_recap_card(open_page):
    """2.14.6: the latest recap's headline, a Plus line and a link to that week; a missing file says it is being written."""
    recap = latest_recap()
    page, _, _ = home(open_page, "board")
    card = page.locator("#home-recap a.recap-card")
    assert f"week.html?week={recap['week']}" in card.get_attribute("href")
    assert card.locator(".rc-head").inner_text().strip()
    page, _ = open_page(PATH, WIDE)
    page.route(f"**/data/{LEAGUE}/recaps/week_{recap['week']:02d}.json", lambda route: route.fulfill(status=404, body=""))
    install_home(page, "board")
    assert "is being written" in page.inner_text("#home-recap")


def test_preseason(open_page):
    """2.14.7: grade cards in place of the games, the draft link, and preseason dots only."""
    page, _, _ = home(open_page, "preseason")
    pre = read(f"{LEAGUE}/preseason.json")
    teams = pre["seasons"][pre["latest"]]["teams"]
    assert page.locator("#home-games .grade-card").count() == len(teams)
    assert visible(page, "#home-recap a.recap-card") and "season.html" in page.get_attribute("#home-recap a.recap-card", "href")
    assert page.locator("#home-movement .move-after").count() == 0
    assert page.locator("#home-movement .move-before").count() == len(teams)


def test_playoffs(open_page):
    """2.14.8: games grouped by bracket, and the Title Forecast chart with Final and Semis, Managers out of it dropped."""
    page, _, _ = home(open_page, "playoffs")
    assert page.locator("#home-games h3.home-group").count() >= 1
    assert page.inner_text("#home-move-title") == "Title Forecast"
    head = page.inner_text("#home-movement .move-head")
    assert "Final" in head and "Semis" in head
    league = read(f"{LEAGUE}.json")
    alive = [t for t in league["teams"] if t["title"] > 0 or (t["title"] - ((t["change"] or {}).get("title") or 0)) > 0]
    assert page.locator("#home-movement .move-rows .move-row").count() == len(alive)


def test_off_season(open_page):
    """2.14.9: the champion's card in gold first, then the final recap card and the season's records."""
    page, _, files = home(open_page, "offseason")
    champ = files[f"{LEAGUE}/records.json"]["champions"][-1]
    assert visible(page, "#home-lead .champion-card")
    league = read(f"{LEAGUE}.json")
    name = next(t["display_name"] for t in league["teams"] if t["user_id"] == champ["champion"])
    assert name in page.inner_text("#home-lead")
    assert visible(page, "#home-recap a.recap-card")
    assert box(page, "#home-lead")["y"] <= box(page, "#home-recap")["y"]


def test_layout_by_width(open_page):
    """2.14.10: games beside the movement chart at 1280 px, below each other under 1000 px, one column in
    board order on a phone, never wider than the screen."""
    page, _, _ = home(open_page, "board", 1280)
    g, m = box(page, "#home-games"), box(page, "#home-movement")
    assert m["x"] > g["x"] + g["width"] - 1 and abs(m["y"] - g["y"]) < 4
    page, _, _ = home(open_page, "board", 768)
    g, m = box(page, "#home-games"), box(page, "#home-movement")
    assert m["y"] >= g["y"] + g["height"] - 1
    page, _, _ = home(open_page, "board", 390)
    ys = [box(page, s)["y"] for s in ("#home-games", "#home-movement", "#home-stories", "#home-recap")]
    assert ys == sorted(ys)
    for width in (390, 360):
        page, _, _ = home(open_page, "board", width)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width


def test_live_bundle_redraws_in_place(open_page):
    """2.14.11: a live bundle redraws Home within 2 seconds and keeps the scroll position."""
    page, relay, files = home(open_page, "board")
    n = current_week()
    path = f"{LEAGUE}/games/week_{n:02d}.json"
    week = copy.deepcopy(files[path])
    first = ordered(week["games"])[0]
    game = next(g for g in week["games"] if g["key"] == first["key"])
    game["state"] = "scoring"      # before kickoff the card shows the projection, not points so far
    team = game["teams"][0]
    team["points_so_far"] = round((team["points_so_far"] or 0) + 6.0, 2)
    page.evaluate("window.scrollTo(0, 500)")
    page.wait_for_timeout(200)
    y = page.evaluate("scrollY")
    relay.live = {"generated_at": "2099-01-01T00:00:00+00:00", "games": {"2099-01-KC@BUF": "in_progress"},
                  "files": {f"{LEAGUE}.json": read(f"{LEAGUE}.json"), f"{LEAGUE}/games/index.json": files[f"{LEAGUE}/games/index.json"], path: week}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(2000)
    card = page.locator(f'#home-games a.home-card[data-key="{first["key"]}"]').inner_text()
    assert fixed1(team["points_so_far"]) in card
    assert abs(page.evaluate("scrollY") - y) <= 2
