"""The Week tab of the redesign in a browser (week-page 2.12, docs/next-site.md): the game list,
the game view with both lineups and benches side by side, layout by width, the address, live updates and
the game states. Runs on the built site data and on the states fixture (tests/layout/game_states.py)."""

from __future__ import annotations

import copy
import json
import math
from decimal import ROUND_HALF_UP, Decimal

import pytest

from tests.layout.conftest import engine_cases
from tests.layout.controls import FINAL_WEEK, LEAGUE, NEXT_GAME
from tests.layout.snapshot import site_data
from ffapp.card_states import GAMES_OVER
from tests.layout.game_states import BENCH_CLOCK, EDGE_LINE, FIXTURE_WEEK, PLAYING_CLOCK, STATES, changed_week, fixture_week, open_next_states, ruled_out, scoreboard
from tests.layout.test_layout import open_view

WIDE = 1280


def week_file(week: int, league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "games" / f"week_{week:02d}.json").read_text(encoding="utf-8"))


def games_index(league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "games" / "index.json").read_text(encoding="utf-8"))


def closest(games: list[dict]) -> list[str]:
    return [g["key"] for g in sorted(games, key=lambda g: abs(g["teams"][0]["win_prob"] - 0.5))]


def open_week(open_page, width: int, query: str):
    page, relay = open_page(f"week.html?league={LEAGUE}{query}", width)
    page.wait_for_selector("body[data-week-ready]")
    return page, relay


def open_states(open_page, width: int = WIDE, week: dict | None = None):
    page, relay = open_page(f"week.html?league={LEAGUE}", width)
    open_next_states(page, week)
    return page


def js_round(v: float) -> int:
    """Math.round as the pages use it: a half goes up (Python's round sends 6.5 to 6)."""
    return math.floor(v + 0.5)


def one(v: float) -> str:
    """Number.toFixed(1) as the pages use it: the float's exact value, a half going up (Python's format sends 124.25 to 124.2)."""
    return str(Decimal(v).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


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
      pct: e.querySelector('.tug-end').textContent.trim() }))""")
    assert len(cards) == len(payload["games"]), cards
    expected = {frozenset(t["display_name"] for t in g["teams"]) for g in payload["games"]}
    assert {frozenset(c["names"]) for c in cards} == expected
    assert all(len(c["scores"]) == 2 and all(c["scores"]) and c["pct"].rstrip("%").split()[-1].isdigit() for c in cards), cards


def test_week_the_data_does_not_have_opens_the_current_week(open_page):
    """5.3.3.2: a week the data does not have (an old link, or a week gone from new data) opens the current
    week, as a fresh load does."""
    current = games_index()["current"]
    page, _ = open_week(open_page, WIDE, "&week=40")
    assert page.text_content("#week-title").strip() == (week_file(current).get("label") or f"Week {current}")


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
    """2.12.1.1: a live card shows both Managers in their colours, scores, one mark per starter (a ring before
    his game), projected finals, the win bar and the starter with the largest win probability added."""
    week = fixture_week()
    page = open_states(open_page, week=week)
    game = next(g for g in week["games"] if g["state"] == "scoring")
    card = page.locator(f"a.game-card[data-key='{game['key']}']")
    info = card.evaluate("""(e) => ({
      ticks: [...e.querySelectorAll('.tick')].map((t) => getComputedStyle(t).backgroundColor),
      dots: [...e.querySelectorAll('.dots')].map((d) => [d.children.length, d.querySelectorAll('.dot:not(.is-live):not(.is-done)').length]),
      proj: [...e.querySelectorAll('.proj')].map((p) => p.textContent.trim()),
      bar: !!e.querySelector('.tug .tug-knot'), swing: (e.querySelector('.swing') || {}).textContent || '' })""")
    assert len(info["ticks"]) == 2 and info["ticks"][0] != info["ticks"][1], info
    for t, (n, rings) in zip(game["teams"], info["dots"]):
        assert n == len(t["lineup"]) and rings == sum(r["status"] not in ("in_progress", "final") for r in t["lineup"]), info
    assert info["proj"] == [f"{t['mean']:.1f}" for t in game["teams"]] and info["bar"], info
    rows = [r for t in game["teams"] for r in t["lineup"] if r.get("wpa") is not None and r.get("player_id")]
    if rows:
        best = max(rows, key=lambda r: abs(r["wpa"]))
        assert info["swing"].startswith(best["name"]), info


MARKS_JS = """(e) => [...e.querySelectorAll('.dots')].map((d) => [...d.children].map((i) => {
  const cs = getComputedStyle(i), r = i.getBoundingClientRect();
  return { state: i.classList.contains('is-live') ? 'live' : i.classList.contains('is-done') ? 'done' : 'ahead',
    filled: cs.backgroundColor !== 'rgba(0, 0, 0, 0)', round: cs.borderRadius === '50%', ring: cs.boxShadow !== 'none',
    stroke: cs.borderRightWidth, colour: cs.getPropertyValue('--pos').trim(), anim: cs.animationName, secs: parseFloat(cs.animationDuration),
    repeat: cs.animationIterationCount, w: r.width, h: r.height };
}))"""


def test_starter_marks(open_page):
    """2.12.1.1.1: in lineup order, a ring in the Player's position colour before his game, a filled dot pulsing in
    a cycle of 1 second while it is in progress, and a tick once it is over."""
    week = fixture_week()
    page = open_states(open_page, week=week)
    game = next(g for g in week["games"] if g["state"] == "scoring")
    card = page.locator(f"a.game-card[data-key='{game['key']}']")
    marks = card.evaluate(MARKS_JS)
    want = {"in_progress": "live", "final": "done"}
    seen = set()
    for t, row in zip(game["teams"], marks):
        assert [m["state"] for m in row] == [want.get(r["status"], "ahead") for r in t["lineup"]]
        for m in row:
            seen.add(m["state"])
            assert m["colour"], m                          # the position's colour
            if m["state"] == "ahead":
                assert m["ring"] and m["round"] and not m["filled"], m
            elif m["state"] == "live":
                assert m["filled"] and m["round"] and m["anim"] == "playing-pulse" and 0.8 <= m["secs"] <= 1.2 and m["repeat"] == "infinite", m
            else:
                assert not m["filled"] and not m["round"] and not m["ring"] and m["stroke"] == "2px" and m["anim"] == "none", m
            assert m["w"] <= 12 and m["h"] <= 12, m       # the marks keep the card's height
    assert seen == {"ahead", "live", "done"}, seen
    heights = page.eval_on_selector_all("a.game-card .dots", "els => els.map((e) => Math.round(e.getBoundingClientRect().height))")
    assert len(set(heights)) == 1, heights


def test_starter_marks_hold_still_under_reduced_motion(browser, base_url):
    """2.12.1.1.1.1: the pulsing starter mark holds still for a visitor who asked for reduced motion; it stays a
    filled dot, told from a finished starter's tick by its shape."""
    week = fixture_week()
    game = next(g for g in week["games"] if g["state"] == "scoring")
    ctx = browser.new_context(viewport={"width": WIDE, "height": 860}, reduced_motion="reduce")
    page = ctx.new_page()
    page.goto(f"{base_url}/week.html?league={LEAGUE}")
    page.wait_for_load_state("networkidle")
    open_next_states(page, week)
    page.wait_for_selector(f"a.game-card[data-key='{game['key']}'] .dot.is-live")
    marks = [m for row in page.locator(f"a.game-card[data-key='{game['key']}']").evaluate(MARKS_JS) for m in row]
    live = [m for m in marks if m["state"] == "live"]
    assert live and all(m["anim"] == "none" and m["filled"] and m["round"] for m in live), live
    assert all(not m["filled"] and not m["round"] for m in marks if m["state"] == "done")
    ctx.close()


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
    hurt, full length at 15 points either way, the number against the centre line on the side opposite
    the bar; in the bar column at 1280 px and inside the name cell at 390 px."""
    game = _game(FINAL_WEEK, NEXT_GAME)
    wpas = [r.get("wpa") for i in range(len(game["teams"][0]["lineup"])) for r in (game["teams"][0]["lineup"][i], game["teams"][1]["lineup"][i])]
    for width, where in ((WIDE, ".lu-wpa"), (390, ".cell")):
        page, relay, ctx = open_view(open_page, "next-week-game", width)
        bars = page.eval_on_selector_all(f"#game-view .lineups .lu-row {where} .wpa-track", """els => els.map((t) => {
          const f = t.querySelector('.wpa-fill'), v = t.querySelector('.wpa-val'), box = t.getBoundingClientRect(), mid = box.left + box.width / 2;
          if (!f) return null;
          const vb = v.getBoundingClientRect();
          return { share: f.getBoundingClientRect().width / (box.width / 2), up: f.classList.contains('is-up'),
                   colour: getComputedStyle(f).backgroundColor, text: v.textContent.trim(),
                   side: vb.right <= mid + 0.5 ? 'left' : vb.left >= mid - 0.5 ? 'right' : 'across', gap: Math.min(Math.abs(vb.right - mid), Math.abs(vb.left - mid)),
                   inside: vb.left >= box.left - 0.5 && vb.right <= box.right + 0.5 }; })""")
        assert len(bars) == len(wpas), (width, len(bars), len(wpas))
        colours = set()
        for bar, wpa in zip(bars, wpas):
            if wpa is None:
                assert bar is None
                continue
            assert bar["up"] == (wpa >= 0), (bar, wpa)
            assert bar["share"] == pytest.approx(min(abs(wpa) / 0.15, 1), abs=0.04), (width, bar, wpa)
            assert bar["text"] == f"{'+' if wpa >= 0 else '−'}{js_round(abs(wpa) * 100)}", (bar, wpa)
            assert bar["side"] == ("left" if wpa >= 0 else "right") and bar["gap"] <= 8 and bar["inside"], (width, bar, wpa)
            colours.add((bar["up"], bar["colour"]))
        assert len({c for up, c in colours if up}) == 1 and len({c for up, c in colours if not up}) == 1, colours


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
    # each Player with the week's points and his Projection together
    shown = dict(page.eval_on_selector_all("#game-view details.b-group[data-group$=':bench'] .b-name", """els => els.map((n) => {
      const nm = n.querySelector('.nm'), sc = n.classList.contains('is-left') ? n.nextElementSibling : n.previousElementSibling;
      return [nm.dataset.full || nm.textContent.trim(), [sc.querySelector('.lu-pts').textContent.trim(), (sc.querySelector('.lu-proj') || {}).textContent || '']]; })"""))
    both = [r for t in (a, b) for r in t["bench"] if r["group"] == "bench" and r["points"] is not None and r["projected"] is not None]
    assert both, "the finished week should hold a bench Player with points and a Projection"
    for r in both:
        assert shown[r["name"]] == [one(r["points"]), f"Proj {one(r['projected'])}"], (r["name"], shown[r["name"]])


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
    page.goto(f"{base_url}/week.html?league={LEAGUE}")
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
    page, _ = open_page(f"week.html?league=redraft&week={week}", WIDE)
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
        cells = page.eval_on_selector_all("#game-view .lineups .lu-row:not(.lu-heads):not(.lu-total)", """els => els.map((r) => {
          const n = r.querySelector('.cell.is-left .nm'), p = r.querySelector('.lu-score.is-left .lu-proj');
          return [n ? (n.dataset.full || n.textContent.trim()) : '', p ? p.textContent.trim() : '']; })""")
        mine = [proj for name, proj in cells if name == starter["name"]]
        assert mine == ["Out"], (width, mine)
        others = [proj for name, proj in cells if name and name != starter["name"]]
        assert others and all(proj.startswith("Proj ") for proj in others), (width, others)
        bench = page.eval_on_selector_all("#game-view .b-row", """els => els.flatMap((r) => [...r.querySelectorAll('.b-name')].map((n) => {
          const nm = n.querySelector('.nm'); const v = n.classList.contains('is-left') ? n.nextElementSibling : n.previousElementSibling;
          const p = v && v.querySelector('.lu-proj');
          return [nm ? (nm.dataset.full || nm.textContent.trim()) : '', p ? p.textContent.trim() : '']; }))""")
        assert [v for name, v in bench if name == benched["name"]] == ["Out"], (width, bench[:6])


# -- live rows: the win bar, tags, shaded scores, Projections and the chart (next-week-live-rows) --------

def state_card(week: dict, state: str) -> dict:
    return next(g for g in week["games"] if g["state"] == state)


def open_state_game(open_page, week: dict, state: str, width: int = WIDE):
    card = state_card(week, state)
    page = open_states(open_page, width, week)
    page.goto(f"{page.url}&game={card['key']}")
    page.wait_for_selector("#game-view .lineups .lu-row")
    page.wait_for_timeout(400)
    return page, card


TUG_JS = """(e) => { const bar = e.querySelector('.tug-bar').getBoundingClientRect(), box = (s) => e.querySelector(s).getBoundingClientRect();
  const centre = (s) => (box(s).left + box(s).width / 2 - bar.left) / bar.width;
  return { a: box('.tug-a').width / bar.width, knot: centre('.tug-knot'), mid: centre('.tug-mid'),
           fills: ['.tug-a', '.tug-b'].map((s) => getComputedStyle(e.querySelector(s)).backgroundColor),
           ends: [...e.querySelectorAll('.tug-end')].map((n) => n.textContent.trim()) }; }"""


def test_win_bar_is_a_tug_of_war(open_page):
    """2.12.8: on the game card and the game view, the two Managers' colours meet at the win probability,
    with a knot there, a mark at 50% and each Manager's name and percentage at its end; a finished game
    stands at its kickoff win probability."""
    week = fixture_week()
    page, card = open_state_game(open_page, week, "scoring")
    a, b = card["teams"]
    pa = round(a["win_prob"] * 100)
    ends = [f"{a['display_name']} {pa}%", f"{100 - pa}% {b['display_name']}"]
    ticks = page.eval_on_selector_all(f"a.game-card[data-key='{card['key']}'] .tick", "els => els.map((t) => getComputedStyle(t).backgroundColor)")
    for where in (f"a.game-card[data-key='{card['key']}'] .tug", "#game-view .scoreboard .tug"):
        bar = page.eval_on_selector(where, TUG_JS)
        assert bar["a"] == pytest.approx(pa / 100, abs=0.03) and bar["knot"] == pytest.approx(pa / 100, abs=0.03), (where, bar)
        assert bar["mid"] == pytest.approx(0.5, abs=0.01) and bar["ends"] == ends and bar["fills"] == ticks, (where, bar, ticks)
    game = _game(FINAL_WEEK, NEXT_GAME)
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    kick = round(game["teams"][0]["win_prob"] * 100)
    bar = page.eval_on_selector("#game-view .scoreboard .tug", TUG_JS)
    assert bar["ends"] == [f"{game['teams'][0]['display_name']} {kick}%", f"{100 - kick}% {game['teams'][1]['display_name']}"], bar
    assert bar["knot"] == pytest.approx(min(max(kick / 100, 0.01), 0.99), abs=0.03), bar


ROWS_JS = """els => els.flatMap((r) => [...r.querySelectorAll(%s)].map((c) => {
  const left = c.classList.contains('is-left'), nm = c.querySelector('.nm'), tag = c.querySelector('.ptag'), st = c.querySelector('.cell-stats');
  const sc = %s, pts = sc && sc.querySelector('.lu-pts'), proj = sc && sc.querySelector('.lu-proj'), delta = sc && sc.querySelector('.lu-delta');
  const flash = (e) => (e ? [...e.classList].filter((k) => k.startsWith('fl-'))[0] || '' : '');
  const pb = pts && pts.getBoundingClientRect(), jb = proj && proj.getBoundingClientRect(), sb = sc && sc.getBoundingClientRect();
  return { name: nm ? (nm.dataset.full || nm.textContent.trim()) : '', tag: tag ? tag.textContent.trim() : '', live: !!(tag && tag.classList.contains('is-live')),
           dot: !!(tag && tag.querySelector('.playing')), pts: pts ? pts.textContent.trim() : null, cls: pts ? [...pts.classList].filter((k) => k.startsWith('st-'))[0] : null,
           bg: pts ? getComputedStyle(pts).backgroundColor : null, proj: proj ? proj.textContent.trim() : '',
           under: !!(pb && jb && jb.top >= pb.bottom - 1 && jb.left >= sb.left - 1 && jb.right <= sb.right + 1),
           look: proj ? getComputedStyle(proj).fontSize + ' ' + getComputedStyle(proj).color + ' ' + getComputedStyle(proj).fontWeight : '',
           stats: st ? st.textContent.trim() : '', meta: !!c.querySelector('.cell-meta'),
           statsUnder: !!(st && nm && st.getBoundingClientRect().top >= nm.getBoundingClientRect().bottom - 1 && st.getBoundingClientRect().right <= c.getBoundingClientRect().right + 1 && st.getBoundingClientRect().left >= c.getBoundingClientRect().left - 1),
           delta: delta ? delta.textContent.trim() : '', deltaCls: delta ? [...delta.classList].filter((k) => k.startsWith('is-'))[0] : '',
           deltaUnder: !!(delta && jb && delta.getBoundingClientRect().top >= jb.bottom - 1 && delta.getBoundingClientRect().right <= sb.right + 1 && delta.getBoundingClientRect().left >= sb.left - 1),
           flash: flash(pts), statsFlash: flash(st) }; }))"""
STARTER_ROWS = ("#game-view .lineups .lu-row:not(.lu-heads):not(.lu-total)", ROWS_JS % ("'.cell'", "r.querySelector('.lu-score.is-' + (left ? 'left' : 'right'))"))
BENCH_ROWS = ("#game-view .b-row", ROWS_JS % ("'.b-name'", "(left ? c.nextElementSibling : c.previousElementSibling)"))


def shown_rows(page) -> tuple[dict, dict]:
    """Every starter and bench Player of the open game as the page shows him, by name."""
    page.eval_on_selector_all("#game-view details.b-group", "els => els.forEach((d) => { d.open = true; })")
    page.wait_for_timeout(200)
    return ({r["name"]: r for r in page.eval_on_selector_all(*STARTER_ROWS) if r["name"]},
            {r["name"]: r for r in page.eval_on_selector_all(*BENCH_ROWS) if r["name"]})


def data_rows(card: dict) -> tuple[list[dict], list[dict]]:
    return ([r for t in card["teams"] for r in t["lineup"] if r.get("player_id")], [r for t in card["teams"] for r in t.get("bench") or []])


def test_playing_tag_shows_the_clock(open_page):
    """2.12.2.4: in a live week, each starter, bench and taxi Player whose game is in progress carries a tag
    with a dot and the quarter and clock of his game."""
    week = fixture_week()
    for width in (WIDE, 390):
        page, card = open_state_game(open_page, week, "scoring", width)
        starters, bench = shown_rows(page)
        lineup, benched = data_rows(card)
        playing = [r for r in lineup if r["status"] == "in_progress"]
        assert playing and [r for r in benched if r["status"] == "in_progress"]
        for r in playing:
            assert starters[r["name"]]["tag"] == PLAYING_CLOCK and starters[r["name"]]["live"] and starters[r["name"]]["dot"], (width, starters[r["name"]])
        for r in benched:
            row = bench[r["name"]]
            assert (row["tag"] == BENCH_CLOCK and row["live"] and row["dot"]) == (r["status"] == "in_progress"), (width, row)
        assert not any(row["live"] for name, row in starters.items() if name not in {r["name"] for r in playing}), width


def test_playing_dot_pulses_unless_reduced_motion(browser, base_url):
    """2.12.2.4.1: the dot pulses in a cycle of 1 second, and holds still for a visitor who asked for reduced motion."""
    week = fixture_week()
    card = state_card(week, "scoring")
    for motion, name in (("no-preference", "playing-pulse"), ("reduce", "none")):
        ctx = browser.new_context(viewport={"width": WIDE, "height": 860}, reduced_motion=motion)
        page = ctx.new_page()
        page.goto(f"{base_url}/week.html?league={LEAGUE}")
        page.wait_for_load_state("networkidle")
        open_next_states(page, week)
        page.goto(f"{page.url}&game={card['key']}")
        page.wait_for_selector("#game-view .ptag.is-live .playing")
        dots = page.eval_on_selector_all("#game-view .ptag.is-live .playing", "els => els.map((d) => [getComputedStyle(d).animationName, getComputedStyle(d).animationDuration, getComputedStyle(d).animationIterationCount])")
        assert dots and all(d[0] == name for d in dots), (motion, dots)
        if motion == "no-preference":
            assert all(0.8 <= float(d[1].rstrip("s")) <= 1.2 and d[2] == "infinite" for d in dots), dots
        ctx.close()


def test_final_tag_in_a_live_week_only(open_page):
    """2.12.2.5: in a live week each Player whose game is over carries "Final"; a finished week shows no tags."""
    week = fixture_week()
    page, card = open_state_game(open_page, week, "scoring")
    starters, bench = shown_rows(page)
    lineup, benched = data_rows(card)
    assert [r for r in lineup if r["status"] == "final"] and [r for r in benched if r["status"] == "final"]
    for r in lineup:
        assert (starters[r["name"]]["tag"] == "Final") == (r["status"] == "final"), starters[r["name"]]
    for r in benched:
        assert (bench[r["name"]]["tag"] == "Final") == (r["status"] == "final"), bench[r["name"]]
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    assert page.locator("#game-view .lu-row .lu-pts").count() and page.locator("#game-view .ptag").count() == 0


def test_scores_shaded_by_game_status(open_page):
    """2.12.2.6: a score has a green shade while the Player's game is in progress and a neutral shade once
    it is over, and is a dash with no shade before it; starters, bench and taxi."""
    week = fixture_week()
    page, card = open_state_game(open_page, week, "scoring")
    starters, bench = shown_rows(page)
    lineup, benched = data_rows(card)
    seen: dict[str, set] = {"st-playing": set(), "st-final": set(), "st-ahead": set()}
    for rows, shown in ((lineup, starters), (benched, bench)):
        for r in rows:
            row = shown[r["name"]]
            want = "st-ahead" if r["points"] is None else {"in_progress": "st-playing", "final": "st-final"}.get(r["status"], "st-ahead")
            assert row["cls"] == want, (r["name"], r["status"], row)
            assert (row["pts"] == "–") == (r["points"] is None), row
            seen[want].add(row["bg"])
    assert all(len(v) == 1 for v in seen.values()), seen
    playing, final, ahead = (next(iter(seen[k])) for k in ("st-playing", "st-final", "st-ahead"))
    assert ahead == "rgba(0, 0, 0, 0)" and len({playing, final, ahead}) == 3, seen
    wash = page.evaluate("""() => { const d = document.createElement('i'); d.style.background = 'var(--live-wash)'; document.body.append(d);
      const c = getComputedStyle(d).backgroundColor; d.remove(); return c; }""")
    assert playing == wash, (playing, wash)


def shown_projection(r: dict) -> float:
    """The Projection a row shows: the live one for a starter in progress, the pregame one otherwise (2.12.2.7)."""
    return r["live_projected"] if r.get("status") == "in_progress" and r.get("live_projected") is not None else r["projected"]


def test_projection_under_every_score(open_page):
    """2.12.2.7: the Projection shows under every score, in the same place and style whether the Player's game
    is ahead, in progress or over: the live Projection for a starter in progress, the pregame Projection for
    every other row; starters, bench and taxi, at 1280 and 390 px."""
    week = fixture_week()
    for width in (WIDE, 390):
        page, card = open_state_game(open_page, week, "scoring", width)
        starters, bench = shown_rows(page)
        lineup, benched = data_rows(card)
        looks = {}
        live = [r for r in lineup if r["status"] == "in_progress"]
        assert live and all(r.get("live_projected") is not None and one(r["live_projected"]) != one(r["projected"]) for r in live)
        assert [r for r in benched if r["status"] == "in_progress" and r.get("projected") is not None] and all("live_projected" not in r for r in benched)
        for rows, shown in ((lineup, starters), (benched, bench)):
            for r in rows:
                if r.get("projected") is None:
                    continue
                row = shown[r["name"]]
                assert row["proj"] == f"Proj {one(shown_projection(r))}" and row["under"], (width, r["name"], row)
                looks.setdefault(r["status"] or "ahead", set()).add(row["look"])
        assert set(looks) == {"ahead", "in_progress", "final"} and len(set().union(*looks.values())) == 1, (width, looks)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width


CHART_JS = """(svg) => { const box = svg.getBoundingClientRect();
  const lines = (sel) => [...svg.querySelectorAll(sel)].map((l) => ({ x: (l.getBoundingClientRect().left + l.getBoundingClientRect().width / 2 - box.left) / box.width, stroke: getComputedStyle(l).stroke }));
  const areas = [...svg.querySelectorAll('path')].map((p) => p.getBoundingClientRect().width / box.width);
  return { dashed: lines('g[stroke-dasharray] line'), solid: lines('g[stroke-width="3"] line'), widest: Math.max(0, ...areas),
           labels: [...svg.querySelectorAll('text')].map((t) => t.textContent.trim()) }; }"""
KICKOFF_TITLE = "How the result compares with what was expected"
LIVE_TITLE = "Where the final scores could land"


def chart_of(page) -> dict:
    page.wait_for_selector("#game-view .ranges-chart svg")
    chart = page.eval_on_selector("#game-view .ranges-chart svg", CHART_JS)
    chart["title"] = page.inner_text("#h-ranges").strip()
    chart["key"] = page.eval_on_selector_all("#game-view .ranges-key span", "els => els.map((e) => e.textContent.trim())")
    return chart


def test_chart_shows_kickoff_ranges_once_starters_finish(open_page):
    """2.12.2.8: once both starting lineups of a live game are finished (O1, O2, O3) the chart shows the
    kickoff score ranges with both scores marked; before that it shows the ranges of likely final scores,
    as does a file without kickoff ranges."""
    week = fixture_week()
    for state in GAMES_OVER:
        page, card = open_state_game(open_page, week, state)
        chart = chart_of(page)
        assert chart["title"] == KICKOFF_TITLE and chart["widest"] > 0.5, (state, chart["title"], chart["widest"])   # ranges, not two spikes
        assert len(chart["solid"]) == 2 and len(chart["dashed"]) == 2, (state, chart)
        assert chart["key"] == ["Forecast at kickoff", "Score, unofficial"], (state, chart["key"])
    page, card = open_state_game(open_page, week, "scoring")
    chart = chart_of(page)
    assert chart["title"] == LIVE_TITLE and not chart["solid"] and chart["key"] == ["Forecast"], chart
    older = copy.deepcopy(week)
    state_card(older, "starters_done").pop("kickoff_hist")
    page, card = open_state_game(open_page, older, "starters_done")
    chart = chart_of(page)
    assert chart["title"] == LIVE_TITLE and len(chart["solid"]) == 2 and not chart["dashed"], chart


def test_chart_lines_dashed_forecast_solid_final(open_page):
    """2.12.2.8.1: each Forecast is a dashed line and each final or settled score a solid line, in the
    Manager's colour, with the Manager's name and the value on the line."""
    week = fixture_week()

    def check(page, teams, forecasts, scores, where):
        chart = chart_of(page)
        ticks = page.eval_on_selector_all("#game-view .scoreboard .sb-name .tick", "els => els.map((t) => getComputedStyle(t).backgroundColor)")
        assert [d["stroke"] for d in chart["dashed"]] == ticks[:len(chart["dashed"])] and len(chart["dashed"]) == len(forecasts), (where, chart["dashed"], ticks)
        assert [d["stroke"] for d in chart["solid"]] == (ticks if scores else []), (where, chart["solid"], ticks)
        for t, v in zip(teams, forecasts):
            assert f"{t['display_name']} {one(v)}" in chart["labels"], (where, chart["labels"])
        for t, v in zip(teams, scores):
            assert f"{t['display_name']} {one(v)}" in chart["labels"], (where, chart["labels"])
        if scores:   # each solid line stands at its score: the higher score further right
            xs = [d["x"] for d in chart["solid"]]
            assert (xs[0] < xs[1]) == (scores[0] < scores[1]) or scores[0] == scores[1], (where, xs, scores)
        return chart

    for state in ("scheduled", "scoring"):
        page, card = open_state_game(open_page, week, state)
        check(page, card["teams"], [t["mean"] for t in card["teams"]], [], state)
    page, card = open_state_game(open_page, week, "starters_done")
    chart = chart_of(page)
    assert all(f"{t['display_name']} {one(t['points_so_far'])}" in chart["labels"] for t in card["teams"]), chart["labels"]
    assert len(chart["dashed"]) == 2 and len(chart["solid"]) == 2 and len(chart["labels"]) >= 4, chart
    game = _game(FINAL_WEEK, NEXT_GAME)
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    chart = check(page, game["teams"], [t["mean"] for t in game["teams"]], [t["actual"] for t in game["teams"]], "finished")
    assert chart["key"] == ["Forecast at kickoff", "Final score"], chart["key"]


# -- stat lines, the live Projection's change, the Live pill and the change highlight (next-week-live-stats) --

# the page's labels for the stats the fixtures and the built weeks carry: [one, many]
STAT_WORDS = {
    "pass_yd": ["pass yd"], "pass_td": ["pass TD"], "pass_int": ["INT"], "pass_2pt": ["2-pt pass"],
    "rush_yd": ["rush yd"], "rush_td": ["rush TD"], "rush_2pt": ["2-pt rush"],
    "rec": ["rec"], "rec_yd": ["rec yd"], "rec_td": ["rec TD"], "rec_2pt": ["2-pt rec"],
    "fum_lost": ["fumble lost", "fumbles lost"], "fum_rec_td": ["fumble TD"], "fgm_yds": ["FG yd"], "xpm": ["XP"],
    "sack": ["sack", "sacks"], "int": ["INT"], "fum_rec": ["fumble rec"], "ff": ["forced fumble", "forced fumbles"],
    "def_td": ["def TD"], "def_st_td": ["return TD"], "st_td": ["return TD"], "safe": ["safety", "safeties"],
    "blk_kick": ["blocked kick", "blocked kicks"], "def_st_ff": ["ST forced fumble", "ST forced fumbles"], "def_st_fum_rec": ["ST fumble rec"],
    "st_ff": ["ST forced fumble", "ST forced fumbles"], "st_fum_rec": ["ST fumble rec"], "pts_allow": ["pt allowed", "pts allowed"],
}


def line_text(stats: list | None) -> str:
    """A stat line as the page words it: amount and label, a whole number or one decimal, a true minus sign."""
    items = []
    for key, amount in stats or []:
        words = STAT_WORDS.get(key, [key])
        number = str(abs(int(amount))) if float(amount) == int(amount) else one(abs(float(amount)))
        items.append(f"{'−' if amount < 0 else ''}{number} {words[0] if amount == 1 else words[-1]}")
    return ", ".join(items)


def test_stat_line_under_the_name(open_page):
    """2.12.2.9: each starter, bench and taxi Player whose row carries a stat line shows it under his name, each
    stat as its amount and a short label in the row's order; a Player yet to play shows none and keeps his
    kickoff time; live and finished weeks, at 1280 and 390 px."""
    week = fixture_week()
    assert line_text(EDGE_LINE) == "212 pass yd, 1 sack, 2 fumbles lost, 1 pt allowed, 40.5 kr_yd"  # one, many, a fraction, a stat without a label
    assert line_text([["rush_yd", -4], ["sack", 2.5], ["pts_allow", 0]]) == "−4 rush yd, 2.5 sacks, 0 pts allowed"
    for width in (WIDE, 390):
        page, card = open_state_game(open_page, week, "scoring", width)
        starters, bench = shown_rows(page)
        lineup, benched = data_rows(card)
        assert lineup[0]["stats"] == EDGE_LINE
        with_line = 0
        for rows, shown in ((lineup, starters), (benched, bench)):
            for r in rows:
                row = shown[r["name"]]
                assert row["stats"] == line_text(r.get("stats")), (width, r["name"], row["stats"])
                assert (r.get("status") in ("in_progress", "final")) == bool(r.get("stats")), r["name"]
                if r.get("stats"):
                    with_line += 1
                    assert row["statsUnder"], (width, r["name"])
        assert with_line >= 8, with_line  # starters and bench, in progress and finished
        waiting = [r for r in lineup if not r["status"] and r.get("kickoff")]
        assert waiting and all(starters[r["name"]]["meta"] and not starters[r["name"]]["stats"] for r in waiting)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width
    # a finished week: every Player who played and scored a stat shows his line
    game = _game(FINAL_WEEK, NEXT_GAME)
    for width in (WIDE, 390):
        page, relay, ctx = open_view(open_page, "next-week-game", width)
        starters, bench = shown_rows(page)
        lineup, benched = data_rows(game)
        assert sum(1 for r in lineup if r.get("stats")) >= 10 and any(r.get("stats") for r in benched)
        for rows, shown in ((lineup, starters), (benched, bench)):
            for r in rows:
                assert shown[r["name"]]["stats"] == line_text(r.get("stats")), (width, r["name"], shown[r["name"]]["stats"])
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width


def test_live_projection_shows_its_change(open_page):
    """2.12.2.7.1: beside a starter's live Projection, its change from his pregame Projection to one decimal
    with an up mark when higher and a down mark when lower; nothing when the two show the same number, and
    nothing on any other row."""
    week = fixture_week()
    card = state_card(week, "scoring")
    cases = [(0.5, "up0.5", "is-up"), (-1.9, "down1.9", "is-down")]
    for view in card["views"].values():
        for team, (change, _, _) in zip(view["teams"], cases):
            for r in team["lineup"] + team["key_players"]:
                if r.get("status") == "in_progress":
                    r["live_projected"] = round(r["projected"] + change, 2)
    for width in (WIDE, 390):
        page, card = open_state_game(open_page, week, "scoring", width)
        starters, bench = shown_rows(page)
        lineup, benched = data_rows(card)
        for team, (change, text, cls) in zip(card["teams"], cases):
            playing = [r for r in team["lineup"] if r["status"] == "in_progress"]
            assert len(playing) == 1
            row = starters[playing[0]["name"]]
            assert row["proj"] == f"Proj {one(playing[0]['live_projected'])}", (width, row)
            assert row["delta"].lstrip("▲▼") == text and row["deltaCls"] == cls and row["deltaUnder"], (width, row)
        quiet = [starters[r["name"]] for r in lineup if r["status"] != "in_progress"] + list(bench.values())
        assert quiet and not any(row["delta"] for row in quiet), width
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"), width
    level = copy.deepcopy(week)
    for view in state_card(level, "scoring")["views"].values():
        for team in view["teams"]:
            for r in team["lineup"] + team["key_players"]:
                if r.get("status") == "in_progress":
                    r["live_projected"] = round(r["projected"] + 0.04, 2)   # shows the same number to one decimal
    page, card = open_state_game(open_page, level, "scoring")
    starters, _ = shown_rows(page)
    assert not any(row["delta"] for row in starters.values())


def test_scoreboard_live_pill(open_page):
    """2.12.2.10: the game view's scoreboard carries a Live pill with the pulsing dot while the page is Live
    and a starter of either team is in progress; not when only the bench plays, the starters are finished,
    the scoreboard is stale or the week is finished."""
    week = fixture_week()
    page, card = open_state_game(open_page, week, "scoring")
    pill = page.locator("#game-view .scoreboard .sb-live")
    assert pill.count() == 1 and pill.inner_text().strip().lower() == "live" and pill.locator(".playing").count() == 1
    assert page.eval_on_selector("#game-view .sb-live .playing", "d => getComputedStyle(d).animationName") == "playing-pulse"
    for state in ("bench_only", "starters_done", "starters_done_bench_playing", "scheduled"):
        page, card = open_state_game(open_page, week, state)
        assert page.locator("#game-view .sb-live").count() == 0, state
    stale = fixture_week()
    stale["nfl"] = scoreboard("in_progress", minutes_ago=15)
    page, card = open_state_game(open_page, stale, "scoring")
    assert not page.locator("#week-live").is_visible() and page.locator("#game-view .sb-live").count() == 0
    page, relay, ctx = open_view(open_page, "next-week-game", WIDE)
    assert page.locator("#game-view .sb-live").count() == 0


def open_live_game(open_page, week: dict, state: str, width: int = WIDE):
    """The fixture's game in ``state`` open on the Week page, with the relay that will deliver updates."""
    card = state_card(week, state)
    page, relay = open_page(f"week.html?league={LEAGUE}", width)
    open_next_states(page, week)
    page.goto(f"{page.url}&game={card['key']}")
    page.wait_for_selector("#game-view .lineups .lu-row")
    page.wait_for_timeout(400)
    return page, relay, card


FLASHED_JS = """() => [...document.querySelectorAll('.fl-up, .fl-down')].filter((e) => e.getClientRects().length).map((e) => ({
  key: e.dataset.flash, dir: e.classList.contains('fl-up') ? 'up' : 'down',
  kind: e.classList.contains('lu-pts') ? 'box' : e.classList.contains('cell-stats') ? 'line' : e.classList.contains('sb-score') ? 'score' : e.classList.contains('score') ? 'card' : 'other',
  name: getComputedStyle(e).animationName, seconds: parseFloat(getComputedStyle(e).animationDuration), count: getComputedStyle(e).animationIterationCount,
  timing: getComputedStyle(e).animationTimingFunction }))"""

# the colour of a highlighted element at a point of its 4 seconds, and the colour it has without the highlight
COLOUR_AT_JS = """([sel, ms, prop]) => { const e = document.querySelector(sel), a = e.getAnimations()[0];
  const c = document.createElement('canvas'); c.width = c.height = 1; const ctx = c.getContext('2d', { willReadFrequently: true });
  const rgb = (v) => { ctx.clearRect(0, 0, 1, 1); ctx.fillStyle = '#000'; ctx.fillStyle = v; ctx.fillRect(0, 0, 1, 1); return [...ctx.getImageData(0, 0, 1, 1).data]; };
  a.pause(); a.currentTime = ms; const during = rgb(getComputedStyle(e)[prop]); a.cancel(); const usual = rgb(getComputedStyle(e)[prop]);
  const d = document.createElement('i'); document.body.append(d);
  const token = (v) => { d.style.color = `var(${v})`; return rgb(getComputedStyle(d).color); };
  const out = { during, usual, live: token('--live'), worse: token('--worse-2') }; d.remove(); return out; }"""


def near(a: list, b: list) -> bool:
    """Two colours as red, green, blue and alpha (0 to 255) are the same within a rounding step."""
    return all(abs(x - y) <= 3 for x, y in zip(a, b))


def playing_starter(card: dict, team: int) -> dict:
    return next(r for r in card["teams"][team]["lineup"] if r["status"] == "in_progress")


def the_update(week: dict) -> tuple[dict, dict]:
    """A later copy of the fixture: in the scoring game the first team's playing starter catches a pass (+1.9)
    and the second team's loses a fumble (-2.0), a bench Player of the first team gains 2.3, and a finished
    starter of another game is corrected up by 2.0. Returns the copy and what moved."""
    card, other = state_card(week, "scoring"), state_card(week, "bench_only")
    up, down = playing_starter(card, 0), playing_starter(card, 1)
    bench = next(r for r in card["teams"][0]["bench"] if r["status"] == "in_progress")
    fixed = next(r for r in other["teams"][1]["lineup"] if r["status"] == "final")
    later = changed_week(week, "scoring", [
        {"team": 0, "player_id": up["player_id"], "points": 1.9, "stats": [["rec", 6], ["rec_yd", 86]]},
        {"team": 1, "player_id": down["player_id"], "points": -2.0, "stats": [["rush_yd", 31], ["fum_lost", 1]]},
        {"team": 0, "player_id": bench["player_id"], "points": 2.3, "stats": [["rec", 4], ["rec_yd", 49]]},
    ], win_prob=round(card["teams"][0]["win_prob"] + 0.04, 4))
    later = changed_week(later, "bench_only", [{"team": 1, "player_id": fixed["player_id"], "points": 2.0}])
    k = card["key"]
    rid = [t["roster_id"] for t in card["teams"]]
    moved = {"key": k, "up": f"{k}:{rid[0]}:{up['player_id']}", "down": f"{k}:{rid[1]}:{down['player_id']}", "bench": f"{k}:{rid[0]}:{bench['player_id']}",
             "team_up": f"t:{k}:{rid[0]}", "team_down": f"t:{k}:{rid[1]}", "card": f"t:{other['key']}:{other['teams'][1]['roster_id']}",
             "up_points": one(round(up["points"] + 1.9, 2))}
    return later, moved


def wait_for_points(page, key: str, text: str) -> None:
    page.wait_for_function("([k, v]) => { const e = document.querySelector(`#game-view .lu-pts[data-flash=\"p:${k}\"]`); return e && e.textContent.trim() === v; }",
                           arg=[key, text], timeout=5000)


def test_changed_numbers_are_highlighted(open_page):
    """2.12.4.3: a live update highlights each changed Player's points, team score and total on the game view
    and each changed score on the game cards, green when it rose and red when it fell, for 4 seconds, then
    returns it to its usual look. 2.12.4.3.1: a stat line takes its Player's highlight when both changed.
    2.12.4.3.4: the live Projection, the win probability, the clock and the win probability added bars take
    their new values without a highlight."""
    week = fixture_week()
    later, moved = the_update(week)
    page, relay, card = open_live_game(open_page, week, "scoring")
    page.eval_on_selector_all("#game-view details.b-group", "els => els.forEach((d) => { d.open = true; })")
    assert page.evaluate(FLASHED_JS) == []
    relay.live = {"generated_at": later["generated_at"], "games": {}, "files": {f"{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json": later}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    wait_for_points(page, moved["up"], moved["up_points"])
    flashed = page.evaluate(FLASHED_JS)
    got = {(f["kind"], f["key"], f["dir"]) for f in flashed}
    want = {("box", f"p:{moved['up']}", "up"), ("line", f"s:{moved['up']}", "up"), ("box", f"p:{moved['down']}", "down"), ("line", f"s:{moved['down']}", "down"),
            ("box", f"p:{moved['bench']}", "up"), ("line", f"s:{moved['bench']}", "up"),
            ("score", moved["team_up"], "up"), ("box", moved["team_up"], "up"), ("card", moved["team_up"], "up"),         # the scoreboard, the total, the game's card
            ("score", moved["team_down"], "down"), ("box", moved["team_down"], "down"), ("card", moved["team_down"], "down"),
            ("card", moved["card"], "up")}                                                                                # a game the visitor has not opened
    assert got == want, (got - want, want - got)
    for f in flashed:
        assert 3.5 <= f["seconds"] <= 4.5 and f["count"] == "1", f
        assert f["name"] == {"box": "flash-box-", "line": "flash-text-", "score": "flash-text-", "card": "flash-text-"}[f["kind"]] + f["dir"], f
    # green when it rose, red when it fell, and back to the usual look at the end
    for key, token, prop in ((f"p:{moved['up']}", "live", "backgroundColor"), (f"p:{moved['down']}", "worse", "backgroundColor"),
                             (f"s:{moved['up']}", "live", "color"), (f"s:{moved['down']}", "worse", "color")):
        sel = f'#game-view [data-flash="{key}"]'
        start = page.evaluate(COLOUR_AT_JS, [sel, 200, prop])
        assert near(start["during"], start[token]) and not near(start["usual"], start[token]), (key, start)
    for sel, token in ((f'#game-view .sb-score[data-flash="{moved["team_up"]}"]', "live"), (f'#game-list .score[data-flash="{moved["card"]}"]', "live"),
                       (f'#game-view .sb-score[data-flash="{moved["team_down"]}"]', "worse")):
        start = page.evaluate(COLOUR_AT_JS, [sel, 200, "color"])
        assert near(start["during"], start[token]) and not near(start["usual"], start[token]), (sel, start)
    # a second update moves only the clock, the live Projection, a win probability added bar and the win probability
    up = playing_starter(state_card(later, "scoring"), 0)
    quiet = changed_week(later, "scoring", [{"team": 0, "player_id": up["player_id"], "clock": "Q3 1:30", "live_projected": round(up["live_projected"] - 0.3, 2)}],
                         win_prob=round(state_card(later, "scoring")["teams"][0]["win_prob"] - 0.02, 4))
    for view in state_card(quiet, "scoring")["views"].values():
        for r in view["teams"][0]["lineup"] + view["teams"][0]["key_players"]:
            if r.get("player_id") == up["player_id"]:
                r["wpa"] = round((r.get("wpa") or 0) + 0.03, 4)
    quiet["generated_at"] = "2099-01-02T00:00:00+00:00"
    relay.live = {"generated_at": quiet["generated_at"], "games": {}, "files": {f"{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json": quiet}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_function("() => [...document.querySelectorAll('#game-view .ptag.is-live')].some((e) => e.textContent.trim() === 'Q3 1:30')", timeout=5000)
    starters, _ = shown_rows(page)
    row = starters[up["name"]]
    assert row["tag"] == "Q3 1:30" and row["proj"] == f"Proj {one(round(up['live_projected'] - 0.3, 2))}", row
    assert page.eval_on_selector("#game-view .sb-pct", "e => e.textContent.trim()") == f"{js_round(state_card(quiet, 'scoring')['teams'][0]['win_prob'] * 100)}%"
    assert page.evaluate(FLASHED_JS) == []


def test_no_highlight_without_an_update(open_page):
    """2.12.4.3.2: the highlight shows only for a change between the data on screen and a newer update of the
    same week and league: not on the first load, a step to another game, a card opened from the list, an
    update that changes no number, or another league."""
    week = fixture_week()
    page, relay, card = open_live_game(open_page, week, "scoring")
    assert page.evaluate(FLASHED_JS) == [], "first load"
    page.locator(f'#game-list a.game-card[data-key="{state_card(week, "all_done")["key"]}"]').click()
    page.wait_for_function("(k) => !location.search.includes(k)", arg=card["key"])
    page.wait_for_timeout(300)
    assert page.evaluate(FLASHED_JS) == [], "a move to another game"
    page.locator(f'#game-list a.game-card[data-key="{card["key"]}"]').click()
    page.wait_for_function("(k) => location.search.includes(k)", arg=card["key"])
    page.wait_for_timeout(300)
    assert page.evaluate(FLASHED_JS) == [], "a card opened from the list"
    same = copy.deepcopy(week)
    same["generated_at"] = "2099-01-01T00:00:00+00:00"
    relay.live = {"generated_at": same["generated_at"], "games": {}, "files": {f"{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json": same}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(2500)   # the check and the redraw (2.12.4)
    assert page.evaluate(FLASHED_JS) == [], "an update that changes no number"
    # the same update with a number moved does highlight, so the checks above are not passing on a dead path
    later, moved = the_update(week)
    later["generated_at"] = "2099-01-02T00:00:00+00:00"
    relay.live = {"generated_at": later["generated_at"], "games": {}, "files": {f"{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json": later}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    wait_for_points(page, moved["up"], moved["up_points"])
    assert page.evaluate(FLASHED_JS)
    other = next(k for k in ("redraft", "dynasty") if k != LEAGUE)
    page.goto(page.url.split("?")[0] + f"?league={other}")
    page.wait_for_selector("body[data-week-ready]")
    page.wait_for_timeout(400)
    assert page.evaluate(FLASHED_JS) == [], "another league"


def test_highlight_holds_still_for_reduced_motion(open_page):
    """2.12.4.3.3: for a visitor who asked for reduced motion the highlight holds one colour for its 4 seconds
    and returns in one step; without that setting it eases back."""
    week = fixture_week()
    later, moved = the_update(week)
    sel = f'#game-view .lu-pts[data-flash="p:{moved["up"]}"]'
    for motion in ("reduce", "no-preference"):
        page, relay, card = open_live_game(open_page, week, "scoring")
        page.emulate_media(reduced_motion=motion)
        relay.live = {"generated_at": later["generated_at"], "games": {}, "files": {f"{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json": later}}
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        wait_for_points(page, moved["up"], moved["up_points"])
        flashed = [f for f in page.evaluate(FLASHED_JS) if f["key"] == f"p:{moved['up']}"]
        assert flashed and all(3.5 <= f["seconds"] <= 4.5 for f in flashed), flashed
        late = page.evaluate(COLOUR_AT_JS, [sel, 3900, "backgroundColor"])
        if motion == "reduce":
            assert all(f["timing"].startswith("steps(1") for f in flashed), flashed
            assert near(late["during"], late["live"]) and not near(late["usual"], late["live"]), late   # still the one colour just before the end
        else:
            assert not any(f["timing"].startswith("steps") for f in flashed), flashed
            assert not near(late["during"], late["live"]), late                                     # eased most of the way back


def test_win_bar_moves_on_an_update(open_page):
    """2.12.8.1: when a live update changes a game's win probability, the knot and the segments of its bar
    move to the new place over 0.7 seconds, and at once for a visitor who asked for reduced motion."""
    week = fixture_week()
    later, moved = the_update(week)
    before, after = (js_round(state_card(w, "scoring")["teams"][0]["win_prob"] * 100) for w in (week, later))
    assert after != before
    bar = f'#game-view .tug.sb-bar[data-bar="{moved["key"]}"]'
    place_js = """(s) => { const e = document.querySelector(s), b = e.querySelector('.tug-bar').getBoundingClientRect(), k = e.querySelector('.tug-knot').getBoundingClientRect();
      return { knot: (k.left + k.width / 2 - b.left) / b.width * 100, pct: e.dataset.pct, a: e.querySelector('.tug-a').getBoundingClientRect().width / b.width * 100,
               knotMove: getComputedStyle(e.querySelector('.tug-knot')).transitionDuration + ' ' + getComputedStyle(e.querySelector('.tug-knot')).transitionProperty,
               segMove: getComputedStyle(e.querySelector('.tug-a')).transitionDuration + ' ' + getComputedStyle(e.querySelector('.tug-a')).transitionProperty,
               running: e.querySelector('.tug-knot').getAnimations().length + e.querySelector('.tug-a').getAnimations().length }; }"""
    for motion in ("no-preference", "reduce"):
        page, relay, card = open_live_game(open_page, week, "scoring")
        page.emulate_media(reduced_motion=motion)
        start = page.evaluate(place_js, bar)
        assert abs(start["knot"] - before) <= 1.5 and start["running"] == 0, start
        relay.live = {"generated_at": later["generated_at"], "games": {}, "files": {f"{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json": later}}
        page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
        wait_for_points(page, moved["up"], moved["up_points"])
        now = page.evaluate(place_js, bar)
        assert now["pct"] == str(after), now
        if motion == "reduce":
            assert now["running"] == 0 and abs(now["knot"] - after) <= 1.5, now          # at the new place at once
        else:
            for move in (now["knotMove"], now["segMove"]):
                assert 0.5 <= float(move.split("s")[0]) <= 0.9, now
            assert now["running"] >= 2, now                                              # the knot and the segment are travelling
            page.wait_for_timeout(1100)
            done = page.evaluate(place_js, bar)
            assert done["running"] == 0 and abs(done["knot"] - after) <= 1.5 and abs(done["a"] - after) <= 2, done
