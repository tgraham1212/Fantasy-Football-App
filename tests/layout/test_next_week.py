"""The Week tab of the redesign at /next/ in a browser (week-page 2.12, docs/next-site.md): the game list,
the game view with both lineups and benches side by side, layout by width, the address, live updates and
the game states. Runs on the built site data and on the states fixture (tests/layout/game_states.py)."""

from __future__ import annotations

import copy
import json

import pytest

from tests.layout.conftest import engine_cases
from tests.layout.controls import FINAL_WEEK, LEAGUE, NEXT_GAME, SITE_DATA
from tests.layout.game_states import FIXTURE_WEEK, STATES, fixture_week, open_next_states, ruled_out, scoreboard
from tests.layout.test_layout import open_view

WIDE = 1280


def week_file(week: int, league: str = LEAGUE) -> dict:
    return json.loads((SITE_DATA / league / "games" / f"week_{week:02d}.json").read_text(encoding="utf-8"))


def games_index(league: str = LEAGUE) -> dict:
    return json.loads((SITE_DATA / league / "games" / "index.json").read_text(encoding="utf-8"))


def closest(games: list[dict]) -> list[str]:
    return [g["key"] for g in sorted(games, key=lambda g: abs(g["teams"][0]["win_prob"] - 0.5))]


def open_week(open_page, width: int, query: str):
    page, relay = open_page(f"next/week.html?league={LEAGUE}{query}", width)
    page.wait_for_selector("body[data-week-ready]")
    return page, relay


def open_states(open_page, width: int = WIDE, week: dict | None = None):
    page, relay = open_page(f"next/week.html?league={LEAGUE}", width)
    open_next_states(page, week)
    return page


def card_keys(page) -> list[str]:
    return page.eval_on_selector_all("#game-list a.game-card", "els => els.map((e) => e.dataset.key)")


def visible(page, selector: str) -> bool:
    return page.locator(selector).first.is_visible()


# -- the list ------------------------------------------------------------------------------------------

def test_week_lists_every_game(open_page):
    """2.12: the shown week lists every game with both Managers, their scores and a win probability."""
    current = games_index()["current"]
    payload = week_file(current)
    page, _ = open_week(open_page, WIDE, "")
    cards = page.eval_on_selector_all("#game-list a.game-card", """els => els.map((e) => ({
      names: [...e.querySelectorAll('.mgr')].map((n) => n.textContent.trim()),
      scores: [...e.querySelectorAll('.score')].map((n) => n.textContent.trim()),
      pct: e.querySelector('.pct').textContent.trim() }))""")
    assert len(cards) == len(payload["games"]), cards
    expected = {frozenset(t["display_name"] for t in g["teams"]) for g in payload["games"]}
    assert {frozenset(c["names"]) for c in cards} == expected
    assert all(len(c["scores"]) == 2 and all(c["scores"]) and c["pct"].split("%")[0].isdigit() for c in cards), cards


def test_games_sorted_closest_first(open_page):
    """2.12.1: games run closest win probability first, and re-sort when an update tightens a game."""
    current = games_index()["current"]
    payload = week_file(current)
    page, relay = open_week(open_page, WIDE, "")
    assert card_keys(page) == closest(payload["games"])
    # an update makes the last game the closest
    fresh = copy.deepcopy(payload)
    last = next(g for g in fresh["games"] if g["key"] == closest(payload["games"])[-1])
    a, b = last["teams"]
    a["win_prob"], b["win_prob"] = 0.501, 0.499
    relay.live = {"generated_at": "2099-01-01T00:00:00+00:00", "games": {},
                  "files": {f"{LEAGUE}/games/week_{current:02d}.json": fresh}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_function("(k) => document.querySelector('#game-list a.game-card').dataset.key === k", arg=last["key"], timeout=4000)


def test_card_parts(open_page):
    """2.12.1.1: a live card shows both Managers in their colours, scores, one dot per starter filled once
    played, projected finals, the win bar and the starter with the largest win probability added."""
    week = fixture_week()
    page = open_states(open_page, week=week)
    game = next(g for g in week["games"] if g["state"] == "scoring")
    card = page.locator(f"a.game-card[data-key='{game['key']}']")
    info = card.evaluate("""(e) => ({
      ticks: [...e.querySelectorAll('.tick')].map((t) => getComputedStyle(t).backgroundColor),
      dots: [...e.querySelectorAll('.dots')].map((d) => [d.children.length, d.querySelectorAll('.is-played').length]),
      proj: [...e.querySelectorAll('.proj')].map((p) => p.textContent.trim()),
      bar: !!e.querySelector('.winbar'), swing: (e.querySelector('.swing') || {}).textContent || '' })""")
    assert len(info["ticks"]) == 2 and info["ticks"][0] != info["ticks"][1], info
    for t, (n, played) in zip(game["teams"], info["dots"]):
        assert n == len(t["lineup"]) and played == sum(r["status"] in ("in_progress", "final") for r in t["lineup"]), info
    assert info["proj"] == [f"{t['mean']:.1f}" for t in game["teams"]] and info["bar"], info
    rows = [r for t in game["teams"] for r in t["lineup"] if r.get("wpa") is not None and r.get("player_id")]
    if rows:
        best = max(rows, key=lambda r: abs(r["wpa"]))
        assert info["swing"].startswith(best["name"]), info


# -- the game view ------------------------------------------------------------------------------------

def test_game_view_sections(open_page):
    """2.12.2: an open game shows its scoreboard, both lineups, both benches, lineup choices and ranges."""
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    page.wait_for_selector("#game-view .ranges svg")
    for sel in ("#game-view .scoreboard", "#game-view .lineups", "#game-view .benches", "#game-view .choices", "#game-view .ranges svg"):
        assert visible(page, sel), sel
    record = page.eval_on_selector_all("#game-view .sb-record", "els => els.map((e) => e.textContent)")
    assert len(record) == 2 and all("Playoffs" in r for r in record), record


def _game(week: int, key: str, league: str = LEAGUE) -> dict:
    return next(g for g in week_file(week, league)["games"] if g["key"] == key)


def test_lineups_side_by_side(open_page):
    """2.12.2.1: the two lineups sit in mirrored columns, one row per slot with the slot between them."""
    game = _game(FINAL_WEEK, NEXT_GAME)
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    rows = page.eval_on_selector_all("#game-view .lineups .lu-row:not(.lu-heads):not(.lu-total)", """els => els.map((r) => {
      const name = (c) => { const n = c && c.querySelector('.nm'); return n ? (n.dataset.full || n.textContent.trim()) : ''; };
      const cells = r.querySelectorAll('.cell');
      return { left: name(cells[0]), slot: r.querySelector('.slot').textContent.trim(), right: name(cells[1]),
               lx: cells[0].getBoundingClientRect().left, sx: r.querySelector('.slot').getBoundingClientRect().left,
               rx: cells[1].getBoundingClientRect().left }; })""")
    a, b = game["teams"]
    assert len(rows) == len(a["lineup"]), rows
    for row, ra, rb in zip(rows, a["lineup"], b["lineup"]):
        assert row["left"] == ra["name"] and row["right"] == rb["name"], row
        assert row["lx"] < row["sx"] < row["rx"], row
    assert any(r["slot"] == "FLX" for r in rows), rows


def test_wpa_bars_share_one_scale(open_page):
    """2.12.2.1.1: bars run from a centre line, blue right for a Player who helped, red left for one who
    hurt, full length at 40 points either way."""
    game = _game(FINAL_WEEK, NEXT_GAME)
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    bars = page.eval_on_selector_all("#game-view .lineups .lu-row .lu-wpa .wpa-track", """els => els.map((t) => {
      const f = t.querySelector('.wpa-fill'), w = t.getBoundingClientRect().width;
      return f ? { share: f.getBoundingClientRect().width / (w / 2), up: f.classList.contains('is-up'),
                   colour: getComputedStyle(f).backgroundColor } : null; })""")
    wpas = [r.get("wpa") for i in range(len(game["teams"][0]["lineup"])) for r in (game["teams"][0]["lineup"][i], game["teams"][1]["lineup"][i])]
    assert len(bars) == len(wpas), (len(bars), len(wpas))
    colours = set()
    for bar, wpa in zip(bars, wpas):
        if wpa is None:
            assert bar is None
            continue
        assert bar["up"] == (wpa >= 0), (bar, wpa)
        assert bar["share"] == pytest.approx(max(min(abs(wpa) / 0.4, 1), 0.0), abs=0.03) or abs(wpa) < 0.01, (bar, wpa)
        colours.add((bar["up"], bar["colour"]))
    assert len({c for up, c in colours if up}) <= 1 and len({c for up, c in colours if not up}) <= 1, colours


def test_benches_side_by_side(open_page):
    """2.12.2.2: both benches in the same two columns, Bench open, IR and Taxi folded until opened."""
    game = _game(FINAL_WEEK, NEXT_GAME)
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    groups = page.eval_on_selector_all("#game-view details.b-group", "els => els.map((d) => [d.dataset.group.split(':').pop(), d.open, d.querySelectorAll('.b-row').length])")
    by = {g: (o, n) for g, o, n in groups}
    a, b = game["teams"]
    count = lambda t, g: sum(1 for r in t["bench"] if r["group"] == g)
    assert by["bench"] == (True, max(count(a, "bench"), count(b, "bench"))), groups
    for g in ("ir", "taxi"):
        if g in by:
            assert by[g][0] is False, groups
    if "ir" in by:
        page.click("details.b-group[data-group$=':ir'] summary")
        page.wait_for_timeout(200)
        assert page.eval_on_selector("details.b-group[data-group$=':ir']", "d => d.open")
        if "taxi" in by:
            assert not page.eval_on_selector("details.b-group[data-group$=':taxi']", "d => d.open")
        sides = page.eval_on_selector("details.b-group[data-group$=':ir'] .b-row", "r => [...r.querySelectorAll('.b-name')].map((n) => n.classList.contains('is-left') ? 'L' : 'R')")
        assert sides in (["L", "R"], ["L"], ["R"]), sides


def test_ir_not_recorded_note(open_page):
    """2.12.2.2.1: a week with no IR record says so in place of the IR group."""
    payload = week_file(6)
    team = payload["games"][0]["teams"][0]
    assert team["ir_known"] is False, "week 6 should have no roster record (week-files 2.11.2.1)"
    page, _ = open_week(open_page, WIDE, f"&week=6&game={payload['games'][0]['key']}")
    note = page.eval_on_selector("details.b-group[data-group$=':ir']", "d => d.querySelector('.b-note').textContent")
    assert "IR was not recorded" in note and "week 6" in note, note


NAME_CASES = engine_cases(widths=(360, 390), other_widths=(360,))


@pytest.mark.parametrize("engine,width", NAME_CASES, ids=[f"{e}-{w}" for e, w in NAME_CASES], indirect=["engine"])
def test_lineup_names_follow_the_standard(open_page, engine, width):
    """2.12.2.1.2 (9.8): names are full unless they do not fit, then "A. St. Brown" with the full name in
    the tooltip; no name is cut off and nothing scrolls sideways."""
    page, relay, ctx = open_view(open_page, "next-week-game", width)
    page.click("details.b-group[data-group$=':ir'] summary") if page.locator("details.b-group[data-group$=':ir']").count() else None
    page.wait_for_timeout(200)
    found = page.evaluate("""() => [...document.querySelectorAll('#game-view .nm')].filter((n) => n.getClientRects().length).map((n) => {
      const r = document.createRange(); r.selectNodeContents(n);
      const text = n.textContent, full = n.dataset.full || text;
      return { text, full, title: n.getAttribute('title'), cut: !n.classList.contains('is-wrap') && r.getBoundingClientRect().width > n.getBoundingClientRect().width + 0.5 };
    })""")
    assert found
    for n in found:
        assert not n["cut"], n
        if n["text"] != n["full"]:
            assert n["title"] == n["full"], n
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")


# -- layout by width and the address -------------------------------------------------------------------

def test_layout_by_width(open_page):
    """2.12.3: list beside the game at 1000 px and wider (the current week; a finished week's results row
    is checked in test_next_week_final.py); one at a time below."""
    page, _ = open_week(open_page, WIDE, "")
    lst = page.locator("#game-list").bounding_box()
    view = page.locator("#game-view").bounding_box()
    assert lst and view and lst["x"] + lst["width"] <= view["x"] + 1, (lst, view)
    page, _ = open_week(open_page, 390, "")
    assert visible(page, "#game-list a.game-card") and not page.locator("#game-view").is_visible()
    page.click("#game-list a.game-card")
    page.wait_for_timeout(300)
    assert page.locator("#game-view .scoreboard").is_visible() and not page.locator("#game-list").is_visible()
    assert "game=" in page.url
    page.click("#game-view a.all-games")
    page.wait_for_timeout(300)
    assert page.locator("#game-list").is_visible() and not page.locator("#game-view").is_visible()


def test_game_in_the_address(open_page):
    """2.12.3.1: a link opens its game, and Back returns to the list."""
    game = _game(FINAL_WEEK, NEXT_GAME)
    page, relay, ctx = open_view(open_page, "next-week-game", 390)
    names = page.eval_on_selector_all("#game-view .sb-name", "els => els.map((e) => e.textContent.trim())")
    assert names == [t["display_name"] for t in game["teams"]], names
    page, _ = open_week(open_page, 390, f"&week={FINAL_WEEK}")
    page.click("#game-list a.game-card")
    page.wait_for_timeout(300)
    page.go_back()
    page.wait_for_timeout(400)
    assert page.locator("#game-list").is_visible() and "game=" not in page.url


def test_step_between_games(open_page):
    """2.12.3.2: below 1000 px, All games and previous / next buttons step through the list order."""
    order = closest(week_file(FINAL_WEEK)["games"])
    page, _ = open_week(open_page, 390, f"&week={FINAL_WEEK}&game={order[0]}")
    assert visible(page, "#game-view a.all-games")
    assert f"Game 1 of {len(order)}" in page.inner_text("#game-view .game-pos")
    page.click("#game-view a.game-step")
    page.wait_for_timeout(300)
    assert f"game={order[1]}" in page.url
    assert f"Game 2 of {len(order)}" in page.inner_text("#game-view .game-pos")


# -- live updates and states ---------------------------------------------------------------------------

def test_live_bundle_redraws_in_place(open_page):
    """2.12.4: a newer live bundle redraws within 2 seconds, keeping the open game and the scroll."""
    payload = week_file(FINAL_WEEK)
    page, relay, ctx = open_view(open_page, "next-week-game", 390)
    page.evaluate("window.scrollTo(0, 500)")
    page.wait_for_timeout(200)
    before = page.evaluate("scrollY")
    fresh = copy.deepcopy(payload)
    game = next(g for g in fresh["games"] if g["key"] == NEXT_GAME)
    row = game["teams"][0]["lineup"][0]
    row["points"] = round((row["points"] or 0) + 6.0, 2)
    relay.live = {"generated_at": "2099-01-01T00:00:00+00:00", "games": {},
                  "files": {f"{LEAGUE}/games/week_{FINAL_WEEK:02d}.json": fresh}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_function("(v) => document.querySelector('#game-view .lu-pts.is-left').textContent.trim() === v",
                           arg=f"{row['points']:.1f}", timeout=2000 + 1500)  # the check itself, then the 2 s redraw
    assert f"game={NEXT_GAME}" in page.url
    assert abs(page.evaluate("scrollY") - before) <= 5


def _states_week(state_for_all: str | None = None, generated_at: str | None = None) -> dict:
    week = fixture_week()
    if state_for_all:
        for g in week["games"]:
            g["state"] = state_for_all
    if generated_at:
        week["generated_at"] = generated_at
    return week


def test_live_badge(open_page):
    """2.12.4.1: Live shows on the current week's title by the scoreboard rule (9.9.9), not between
    slates, and never on an earlier week."""
    page = open_states(open_page)
    assert page.locator("#week-live").is_visible()
    between = _states_week()
    between["nfl"] = scoreboard("final")
    page = open_states(open_page, week=between)
    assert not page.locator("#week-live").is_visible()
    earlier = _states_week()
    earlier["kind"] = "final"
    page = open_states(open_page, week=earlier)
    assert not page.locator("#week-live").is_visible()


def test_time_of_the_data(browser, base_url):
    """2.12.4.2: the time the data was generated, to the minute, in the visitor's time zone."""
    ctx = browser.new_context(viewport={"width": WIDE, "height": 860}, timezone_id="America/New_York")
    page = ctx.new_page()
    page.goto(f"{base_url}/next/week.html?league={LEAGUE}")
    page.wait_for_load_state("networkidle")
    open_next_states(page, _states_week(generated_at="2026-11-29T19:14:00+00:00"))
    assert "2:14" in page.inner_text("#week-status") and "PM" in page.inner_text("#week-status")
    ctx.close()


def test_state_chips(open_page):
    """2.12.5: chips by card state, the same rules as the current Games page."""
    week = fixture_week()
    page = open_states(open_page, week=week)
    expected = {"bench_only": {"Bench playing"}, "starters_done": {"Unofficial", "Bench to play"},
                "starters_done_bench_playing": {"Unofficial", "Bench playing"}, "all_done": {"Unofficial"}}
    for g in week["games"]:
        chips = set(page.eval_on_selector_all(f"a.game-card[data-key='{g['key']}'] .state-chip", "els => els.map((e) => e.textContent.trim())"))
        if g["state"] in ("paused", "paused_no_points"):
            unplayed = [r for t in g["teams"] for r in t["lineup"] if not r.get("status") and r.get("kickoff")]
            assert bool([c for c in chips if c.startswith("Next kickoff")]) == bool(unplayed), (g["state"], chips)
        elif g["state"] == "final":
            assert chips <= {"Upset"}, chips
        else:
            assert chips == expected.get(g["state"], set()), (g["state"], chips)


def test_week_not_started(open_page):
    """2.12.5.1: before kickoff, cards show projected scores and the Forecast, with no dots."""
    week = fixture_week()
    page = open_states(open_page, week=week)
    for g in week["games"]:
        if g["state"] not in ("projected", "scheduled", "not_started"):
            continue
        card = f"a.game-card[data-key='{g['key']}']"
        assert page.locator(f"{card} .dot").count() == 0, g["state"]
        scores = page.eval_on_selector_all(f"{card} .score", "els => els.map((e) => e.textContent.trim())")
        assert scores == [f"{t['mean']:.1f}" for t in g["teams"]], (g["state"], scores)
    upcoming = [w["week"] for w in games_index()["weeks"] if w["kind"] == "upcoming"]
    if upcoming:
        page, _ = open_week(open_page, WIDE, f"&week={upcoming[0]}")
        assert page.locator("#game-list .dot").count() == 0


def test_finished_week_results(open_page):
    """2.12.5.2: a finished week shows final scores, closest kickoff win probability first, Upset tags."""
    payload = week_file(FINAL_WEEK)
    page, _ = open_week(open_page, WIDE, f"&week={FINAL_WEEK}")
    assert card_keys(page) == closest(payload["games"])
    for g in payload["games"]:
        card = f"a.game-card[data-key='{g['key']}']"
        scores = page.eval_on_selector_all(f"{card} .score", "els => els.map((e) => e.textContent.trim())")
        assert scores == [f"{t['actual']:.1f}" for t in g["teams"]], scores
        winner = next((t for t in g["teams"] if t["roster_id"] == g["winner"]), None)
        upset = page.locator(f"{card} .state-chip.is-upset").count() == 1
        assert upset == bool(winner and winner["win_prob"] < 0.5), (g["key"], upset)


def test_playoff_week_groups(open_page):
    """2.12.6: a playoff week groups games by bracket, with a card for each bye."""
    index = games_index("redraft")
    week = next((w["week"] for w in index["weeks"] if w["week"] >= 15), None)
    if week is None:
        pytest.skip("no playoff week in the redraft games data")
    payload = week_file(week, "redraft")
    page, _ = open_page(f"next/week.html?league=redraft&week={week}", WIDE)
    page.wait_for_selector("body[data-week-ready]")
    heads = page.eval_on_selector_all("#game-list h2.list-group", "els => els.map((e) => e.textContent.trim())")
    assert heads and heads[0] == "Playoffs", heads
    if any(g["bracket"] == "losers" for g in payload["games"]):
        assert ("Toilet bowl" if payload["toilet_bowl"] else "Consolation") in heads, heads
    assert page.locator("#game-list .bye-card").count() == len(payload["byes"])


def test_ruled_out_player_shows_out(open_page):
    """2.12.2.3: before his kickoff, a starter or bench Player with the out mark reads "Out" where his Projection
    would stand; the other rows keep their Projections."""
    week = fixture_week()
    card, starter, benched = ruled_out(week)
    for width in (WIDE, 390):
        page = open_states(open_page, width, week)
        page.goto(f"{page.url}&game={card['key']}")
        page.wait_for_selector("#game-view .lineups .lu-row")
        page.wait_for_timeout(300)
        cells = page.eval_on_selector_all("#game-view .lineups .lu-row:not(.lu-heads):not(.lu-total) .cell.is-left", """els => els.map((c) => {
          const n = c.querySelector('.nm'); return [n ? (n.dataset.full || n.textContent.trim()) : '', c.querySelector('.cell-meta').textContent.trim()]; })""")
        mine = [meta for name, meta in cells if name == starter["name"]]
        assert mine and mine[0].split(" · ")[0] == "Out" and not any(ch.isdigit() for ch in mine[0].split(" · ")[0]), (width, mine)
        others = [meta for name, meta in cells if name and name != starter["name"]]
        assert others and all(meta.startswith("Proj ") for meta in others), (width, others)
        bench = page.eval_on_selector_all("#game-view .b-row", """els => els.flatMap((r) => [...r.querySelectorAll('.b-name')].map((n) => {
          const nm = n.querySelector('.nm'); const v = n.classList.contains('is-left') ? n.nextElementSibling : n.previousElementSibling;
          return [nm ? (nm.dataset.full || nm.textContent.trim()) : '', v ? v.textContent.trim() : '']; }))""")
        assert [v for name, v in bench if name == benched["name"]] == ["Out"], (width, bench[:6])
