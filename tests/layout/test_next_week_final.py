"""The Week tab's finished weeks and playoff weeks (week-page 2.12.3, 2.12.7 and 2.12.6.1):
the recap above the games, the results row above a full-width game, and the playoff bracket. Runs on
the playoffs snapshot (layout-checks 9.4.6.1: round 1, week 15, final; round 2 next), so the bracket is a
finished one; the "being written", champion and second-bracket cases serve edited copies of its files
through page.route."""

from __future__ import annotations

import copy
import json

import pytest

from tests.layout.controls import FINAL_WEEK, LEAGUE
from tests.layout.snapshot import site_data

pytestmark = pytest.mark.phase("playoffs")

RECAP_WEEK = 11   # the week whose recap has a League record (the lowest score)
PLAYOFF_WEEK = 15


def recap_file(week: int, league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "recaps" / f"week_{week:02d}.json").read_text(encoding="utf-8"))


def week_file(week: int, league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "games" / f"week_{week:02d}.json").read_text(encoding="utf-8"))


def league_file(league: str = LEAGUE) -> dict:
    return json.loads((site_data() / f"{league}.json").read_text(encoding="utf-8"))


def open_week(open_page, width: int, week: int, league: str = LEAGUE, extra: str = ""):
    page, _ = open_page(f"week.html?league={league}&week={week}{extra}", width)
    page.wait_for_selector("body[data-week-ready]")
    return page


def reload_with(page, routes: dict[str, dict | int]):
    """Serve edited files (a dict) or an error status (an int) at the given data paths, then reload."""
    def handler(body):
        if isinstance(body, int):
            return lambda route: route.fulfill(status=body, body="")
        return lambda route: route.fulfill(status=200, json=body)

    for path, body in routes.items():
        page.route(f"**/data/{path}", handler(body))
    page.set_default_timeout(15000)
    page.reload()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector("body[data-week-ready]", timeout=15000)
    page.wait_for_timeout(300)


def box(page, selector: str) -> dict:
    return page.locator(selector).first.bounding_box()


# ---- layout (2.12.3) --------------------------------------------------------------------------------

def test_results_row_above_the_game(open_page):
    page = open_week(open_page, 1280, FINAL_WEEK)
    cards = page.locator("#game-list a.game-card")
    tops = {round(cards.nth(i).bounding_box()["y"]) for i in range(cards.count())}
    assert len(tops) == 1, "the result cards sit in one row"
    row, view = box(page, "#game-list"), box(page, "#game-view")
    assert row["y"] + row["height"] <= view["y"] + 1, "the row is above the game"
    assert view["width"] > 1100, "the game spans the page width"
    assert page.evaluate("getComputedStyle(document.getElementById('game-list')).position") == "sticky"
    page.evaluate("window.scrollTo(0, document.getElementById('game-view').getBoundingClientRect().top + window.scrollY + 600)")
    page.wait_for_timeout(300)
    assert -1 <= box(page, "#game-list")["y"] <= 1, "the row stays in view while the game scrolls"
    live = open_week(open_page, 1280, json.loads((site_data() / LEAGUE / "games" / "index.json").read_text(encoding="utf-8"))["current"])
    lst, gv = box(live, "#game-list"), box(live, "#game-view")
    assert lst["x"] + lst["width"] <= gv["x"], "a live week keeps the two panes"


# ---- the recap (2.12.7) -------------------------------------------------------------------------------

def test_recap_above_the_games(open_page):
    for width in (390, 1280):
        page = open_week(open_page, width, RECAP_WEEK)
        top = [".lead-story", ".awards", ".movement"] if width < 1000 else [".lead-story", ".awards"]
        parts = top + [".recap-stories", ".record-line", ".season-table"]
        ys = [box(page, f"#week-recap {p}")["y"] for p in parts]
        assert ys == sorted(ys), f"{width}px: recap parts in order"
        if width >= 1000:   # the lead and awards on the left, the movement chart on the right (board R4-WeekFinal)
            lead, move = box(page, "#week-recap .recap-lead"), box(page, "#week-recap .movement")
            assert move["x"] >= lead["x"] + lead["width"] and abs(move["y"] - lead["y"]) < 40
            assert move["y"] + move["height"] <= box(page, "#week-recap .recap-stories")["y"] + 1
        assert box(page, "#week-recap")["y"] + box(page, "#week-recap")["height"] <= box(page, "#game-list")["y"] + 1
        assert page.locator("#week-recap .story").count() == len(recap_file(RECAP_WEEK)["stories"])
    # a game page on a phone starts with its scoreboard, not the recap
    page = open_week(open_page, 390, RECAP_WEEK, extra=f"&game={week_file(RECAP_WEEK)['games'][0]['key']}")
    assert not page.locator("#week-recap").is_visible()


def test_recap_being_written(open_page):
    page = open_week(open_page, 1280, RECAP_WEEK)
    reload_with(page, {f"{LEAGUE}/recaps/week_{RECAP_WEEK:02d}.json": 404})
    assert "being written" in page.locator("#week-recap .recap-pending").inner_text()
    assert page.locator("#game-list a.game-card").count() == len(week_file(RECAP_WEEK)["games"])


def test_award_cards_and_tags(open_page):
    recap = recap_file(RECAP_WEEK)
    page = open_week(open_page, 1280, RECAP_WEEK)
    cards = page.locator("#week-recap .award")
    assert cards.count() == len(recap["awards"])
    for i, a in enumerate(recap["awards"]):
        card = cards.nth(i)
        assert card.get_attribute("data-award") == a["kind"]
        assert card.locator(".who .who-dot").count() == 1
        tag = {"league_record": ".tag-gold", "season_best": ".tag-silver"}.get(a["tag"])
        assert card.locator(".award-tag").count() == (1 if tag else 0)
        if tag:
            assert card.locator(tag).count() == 1
    assert any(a["tag"] == "league_record" for a in recap["awards"]), "week 11 holds the lowest score in league history"
    best = next(a for a in recap["awards"] if a["kind"] == "best_player")
    assert best["player"]["name"] in page.locator("#week-recap .award[data-award='best_player'] .award-value").inner_text()


def test_movement_chart(open_page):
    recap, league = recap_file(RECAP_WEEK), league_file()
    page = open_week(open_page, 1280, RECAP_WEEK)
    rows = page.locator("#week-recap .move-row")
    assert rows.count() == len(recap["movement"])
    users = [rows.nth(i).get_attribute("data-user") for i in range(rows.count())]
    assert users == [m["user"] for m in recap["movement"]], "ordered by the after value"
    for i, m in enumerate(recap["movement"]):
        want = "up" if m["after"] - m["before"] > 0.005 else "down" if m["after"] - m["before"] < -0.005 else "flat"
        assert rows.nth(i).get_attribute("data-dir") == want
    cut = [i for i in range(rows.count()) if "is-cut" in rows.nth(i).get_attribute("class")]
    assert cut == [league["playoff_teams"] - 1]
    before = rows.nth(0).locator(".move-before")
    assert abs(before.bounding_box()["width"] - before.bounding_box()["height"]) < 1, "the dots stay round"


def test_record_band(open_page):
    recap = recap_file(RECAP_WEEK)
    page = open_week(open_page, 1280, RECAP_WEEK)
    line = page.locator("#week-recap .record-line")
    fresh = [h for h in recap["records_held"] if h["new"]]
    assert line.count() == 1 and fresh, "week 11 set a league record"
    assert line.locator(".tag-gold").count() == 1
    names = {t["user_id"]: t["display_name"] for t in league_file()["teams"]}
    text = line.inner_text()
    assert names[fresh[0]["user"]] in text and f"{fresh[0]['value']:.1f}" in text
    href = line.locator("a.record-link").get_attribute("href")
    assert href.startswith("history.html?") and "tab=records" in href and f"cat={fresh[0]['kind']}" in href, "2.12.7.4.1"
    quiet = next(w for w in range(RECAP_WEEK - 1, 0, -1) if not any(h["new"] for h in recap_file(w)["records_held"]))
    page = open_week(open_page, 1280, quiet)
    assert page.locator("#week-recap .record-line").count() == 0, "no line in a week without a new record"


def test_season_table(open_page):
    recap = recap_file(RECAP_WEEK)
    page = open_week(open_page, 1280, RECAP_WEEK)
    rows = page.locator("#week-recap .st tr[data-user]")
    assert rows.count() == len(recap["season_table"])
    first = recap["season_table"][0]
    assert rows.first.locator("td.st-cell").count() == len(first["weeks"])
    last_week = first["weeks"][-1]
    cell = rows.first.locator("td.st-cell").last
    assert cell.get_attribute("data-rank") == str(last_week["rank"]) and cell.get_attribute("data-result") == last_week["result"]
    ranks = {c.get_attribute("data-rank"): c.get_attribute("class") for c in page.locator("#week-recap td.st-cell").all()}
    assert "heat-b3" in ranks["1"] and "heat-w3" in ranks[str(len(recap["season_table"]))], "blue for the most, red for the fewest"
    # each regular-season week still to play is a dashed cell naming the opponent, from schedule.json (1.6.6)
    entry = json.loads((site_data() / LEAGUE / "schedule.json").read_text(encoding="utf-8"))["seasons"][str(recap["season"])]
    names = {str(t["user_id"]): t["display_name"] for t in json.loads((site_data() / f"{LEAGUE}.json").read_text(encoding="utf-8"))["teams"]}
    for week, wide in ((RECAP_WEEK, page), (3, open_week(open_page, 1280, 3))):
        later = [w for w in entry["weeks"] if w > week]
        assert later, "the fixture season has weeks after this one"
        for row in entry["ranks"][:3]:
            cells = wide.locator(f"#week-recap .st tr[data-user='{row['user']}']")
            assert cells.locator("td.st-cell").count() == week
            ahead = cells.locator("td.st-up")
            assert ahead.count() == len(later)
            opp = {c["week"]: c["opp"] for c in row["cells"]}
            assert [a.get_attribute("title") for a in ahead.locator(".st-opp").all()] == [names[str(opp[w])] for w in later]
            assert ahead.first.evaluate("e => getComputedStyle(e).borderTopStyle") == "dashed"
        heads = wide.eval_on_selector_all("#week-recap .st tr:first-child th", "els => els.map((e) => e.textContent.trim())")
        assert heads[1:-2] == [f"W{w}" for w in entry["weeks"]] and heads[-2:] == ["Record", "Points"]
        # the weeks scroll inside the box; the Manager column and the Record and Points columns stay in view (2.12.7.5.1)
        view = wide.evaluate("""() => {
          const s = document.querySelector('#week-recap .st-scroll'); s.scrollLeft = s.scrollWidth;
          const box = s.getBoundingClientRect(), row = s.querySelector('tr[data-user]');
          const inside = (e) => { const r = e.getBoundingClientRect(); return r.left >= box.left - 1 && r.right <= box.right + 1; };
          const rec = row.querySelector('td.st-rec').getBoundingClientRect(), pf = row.querySelector('td.st-pf').getBoundingClientRect();
          return { scrolls: s.scrollWidth > s.clientWidth, left: s.scrollLeft, name: inside(row.querySelector('.st-name')),
                   rec: inside(row.querySelector('td.st-rec')), pf: inside(row.querySelector('td.st-pf')),
                   apart: Math.round(pf.left - rec.right), right: Math.round(box.right - pf.right) };
        }""")
        assert view["name"] and view["rec"] and view["pf"], view
        assert 0 <= view["apart"] <= 4 and view["right"] <= 4, f"Record and Points sit together at the right edge (3 px cell spacing): {view}"
    playoff = open_week(open_page, 1280, PLAYOFF_WEEK)
    if playoff.locator("#week-recap .st").count():
        assert playoff.locator("#week-recap td.st-up").count() == 0
    phone = open_week(open_page, 360, RECAP_WEEK)
    assert phone.evaluate("document.documentElement.scrollWidth") <= 360, "the page itself never scrolls sideways"
    assert phone.evaluate("(() => { const s = document.querySelector('.st-scroll'); return s.scrollWidth > s.clientWidth; })()")


# ---- the playoff bracket (2.12.6.1) -------------------------------------------------------------------

def test_championship_bracket(open_page):
    page = open_week(open_page, 1280, PLAYOFF_WEEK)
    champ = page.locator("#week-bracket .bracket[data-bracket='winners']")
    assert champ.locator(".br-col").count() == 3
    byes = [b for b in week_file(PLAYOFF_WEEK)["byes"] if b["bracket"] == "winners"]
    assert champ.locator(".bracket-bye").count() == len(byes)
    games = sum(1 for w in (15, 16, 17) for g in week_file(w)["games"] if g["bracket"] == "winners" and g.get("place") in (None, 1, 3))
    assert champ.locator("a.bracket-game").count() == games, "meaningful games only: no 5th place game (2.12.6.1.4)"
    if any(g["projected"] for g in week_file(PLAYOFF_WEEK)["games"]):
        assert champ.locator(".br-reach").count() > len(byes), "each team's Forecast to reach the round"
        assert champ.locator(".br-proj").count() >= 1
    assert champ.locator(".br-seed").first.inner_text().strip()


def test_bracket_game_opens_the_game(open_page):
    page = open_week(open_page, 1280, PLAYOFF_WEEK)
    link = page.locator("#week-bracket a.bracket-game[data-week='16']").first
    key = link.get_attribute("data-key")
    link.click()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector("body[data-week-ready]")
    assert "week=16" in page.url and f"game={key}" in page.url.replace("%2D", "-")
    assert page.locator(f"#game-list a.game-card[data-key='{key}'][aria-current='true']").count() == 1
    same = page.locator(f"#week-bracket a.bracket-game[data-week='16']").last
    same.click()
    page.wait_for_timeout(400)
    assert f"game={same.get_attribute('data-key')}" in page.url


def test_title_line_and_champion(open_page):
    page = open_week(open_page, 1280, PLAYOFF_WEEK)
    line = page.locator("#week-bracket .title-line")
    assert line.count() == 1 and line.inner_text().count("%") == 3
    final_week = copy.deepcopy(week_file(17))
    final = next(g for g in final_week["games"] if g["bracket"] == "winners" and g["place"] == 1)
    a, b = final["teams"]
    a["actual"], b["actual"] = 130.0, 110.0
    final.update(state="final", winner=a["roster_id"], projected=False)
    reload_with(page, {f"{LEAGUE}/games/week_17.json": final_week})
    champ = page.locator("#week-bracket .br-team.is-champion")
    assert champ.count() == 1 and a["display_name"] in champ.inner_text()
    assert page.locator("#week-bracket .title-line").count() == 0


def test_second_bracket(open_page):
    page = open_week(open_page, 1280, PLAYOFF_WEEK)
    week = copy.deepcopy(week_file(PLAYOFF_WEEK))
    template = next(g for g in week["games"] if g["bracket"] == "winners")
    game = copy.deepcopy(template)
    game.update(key="losers-r1-m1", bracket="losers", place=None, round=1, match=1, seeds=[9, 12], projected=False, state="final")
    game["teams"][0]["actual"], game["teams"][1]["actual"] = 99.5, 88.0
    game["winner"] = game["teams"][0]["roster_id"]
    week["games"].append(game)
    reload_with(page, {f"{LEAGUE}/games/week_{PLAYOFF_WEEK:02d}.json": week})
    second = page.locator("#week-bracket .bracket[data-bracket='losers']")
    assert second.count() == 1
    heading = "Toilet bowl" if league_file().get("toilet_bowl") or week.get("toilet_bowl") else "Consolation"
    assert second.locator("h3").inner_text() == heading
    assert "99.5" in second.inner_text() and "88.0" in second.inner_text()


def leaders_file(league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "leaders.json").read_text(encoding="utf-8"))


def test_top_players(open_page):
    """2.12.7.6, 2.12.7.6.1 and 2.12.7.6.2: the week's top 3 at each position of the leaders file, with points and
    the Manager's name, Bench or Free agent; beside the season table at 1280 px, under it at 390 px, in the
    right margin at 2340 px."""
    data = leaders_file("redraft")
    rows = data["weeks"]["13"]
    names = {str(t["user_id"]): t["display_name"] for t in league_file("redraft")["teams"] if t.get("user_id")}
    wide = open_week(open_page, 1280, 13, league="redraft")
    cards = wide.locator("#week-recap .tp-card")
    assert [c.get_attribute("data-pos") for c in cards.all()] == ["QB", "RB", "WR", "TE", "K", "DEF"]
    kinds = set()
    for card in cards.all():
        want = rows[card.get_attribute("data-pos")][:3]
        got = card.locator(".tp-row")
        assert got.count() == len(want) == 3
        for i, e in enumerate(want):
            row = got.nth(i)
            kind, uid = e["where"]
            kinds.add(kind)
            assert row.get_attribute("data-pid") == e["pid"]
            assert row.locator(".tp-nm").inner_text() == e["name"]
            assert row.locator(".tp-pt").inner_text() == f"{e['pts']:.1f}"
            by = row.locator(".tp-by").inner_text().split()
            if kind == "fa":
                assert by == ["Free", "agent"], by
            else:
                assert " ".join(by) == names[uid] + (" Bench" if kind == "bench" else ""), (by, e)
    assert kinds == {"start", "bench", "fa"}, kinds
    table, rail = box(wide, "#week-recap .season-table"), box(wide, "#week-recap .top-players")
    assert rail["x"] >= table["x"] + table["width"] and abs(rail["y"] - table["y"]) <= 2, "beside the table"
    assert 270 <= rail["width"] <= 290, rail
    huge = open_week(open_page, 2340, 13, league="redraft")
    table, rail = box(huge, "#week-recap .season-table"), box(huge, "#week-recap .top-players")
    column = box(huge, "main")
    edge = column["x"] + column["width"] - 32  # the column's content edge, inside main's 32 px padding
    assert rail["x"] >= edge and abs(rail["y"] - table["y"]) <= 2, "in the margin, level with the table"
    assert table["x"] + table["width"] >= edge - 2, "the table takes the column's full width"
    games = box(huge, ".week-panes")
    assert games["y"] < rail["y"] + rail["height"], "the games start under the table, not under the list"
    assert huge.evaluate("document.documentElement.scrollWidth") <= 2340, "the page never scrolls sideways"
    phone = open_week(open_page, 390, 13, league="redraft")
    table, rail = box(phone, "#week-recap .season-table"), box(phone, "#week-recap .top-players")
    assert rail["y"] >= table["y"] + table["height"], "under the table"
    assert phone.evaluate("document.documentElement.scrollWidth") <= 390, "the page never scrolls sideways"
    # no leaders file, no list: the recap draws without it
    phone.route("**/leaders.json*", lambda route: route.abort())
    phone.reload()
    phone.wait_for_selector("#week-recap .st td.st-cell")
    assert phone.locator("#week-recap .top-players").count() == 0


def test_season_table_without_the_schedule_file(open_page):
    """2.12.7.5 (design, decision 7): when schedule.json cannot be read the recap still draws, with the played
    weeks only."""
    page = open_week(open_page, 1280, 3)
    page.route("**/schedule.json*", lambda route: route.abort())
    page.reload()
    page.wait_for_selector("#week-recap .st td.st-cell")
    assert page.locator("#week-recap .st tr[data-user]").first.locator("td.st-cell").count() == 3
    assert page.locator("#week-recap td.st-up").count() == 0
