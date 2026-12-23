"""Season (season-page 1.6 and children; next-season design.md).

Each test serves the league's real files edited into one Season state (tests/layout/season_states.py) and
checks what Season draws from them. Expected values are worked out here from the same files.
"""

from __future__ import annotations

import copy
import json

from tests.layout.controls import LEAGUE, fixed1
from tests.layout.snapshot import site_data
from tests.layout.season_states import _schedule, install_season, read, season

WIDE = 1280
PATH = f"season.html?league={LEAGUE}"
WORDS = ["zero", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten"]


def open_season(open_page, state: str = "regular", width: int = WIDE, query: str = "", extra: dict | None = None, league: str = LEAGUE):
    page, relay = open_page(f"season.html?league={league}{query}", width)
    files = install_season(page, state, extra) if league == LEAGUE else install_season(page, "regular")
    return page, relay, files


def pct(p: float) -> str:
    return f"{int(p * 100 + 0.5)}%"      # halves round up, as the page's Math.round


def names() -> dict[str, str]:
    return {k: v["name"] for k, v in read(f"{LEAGUE}/schedule.json")["managers"].items()}


def standings_order() -> list[dict]:
    teams = read(f"{LEAGUE}.json")["teams"]
    return sorted(teams, key=lambda t: (-(t["wins"] + 0.5 * t["ties"]), -round(t["points_for"] * 100)))


def own_results(year: str, user: str, played: int) -> list[str]:
    """W/L/T by week for one Manager: a cell holds the opponent's points; their row holds this Manager's."""
    entry = read(f"{LEAGUE}/schedule.json")["seasons"][year]
    cell = {(r["user"], c["week"]): c for r in entry["ranks"] for c in r["cells"]}
    out = []
    for w in range(1, played + 1):
        mine = cell[(user, w)]
        own = cell[(mine["opp"], w)]["points"]
        out.append("W" if own > mine["points"] else "L" if own < mine["points"] else "T")
    return out


def rows(page, section="#sn-standings"):
    return page.locator(f"{section} tr.sn-row")


def users_in(page, selector) -> list[str]:
    return page.eval_on_selector_all(selector, "els => els.map(e => e.dataset.user)")


def same_address(href: str, path: str, **want) -> bool:
    """A link to `path` whose query holds exactly `want`, in any order."""
    from urllib.parse import parse_qsl
    base, _, query = href.partition("?")
    return base == path and dict(parse_qsl(query)) == {k: str(v) for k, v in want.items()}


def box(page, selector):
    return page.locator(selector).first.bounding_box()


# -- the page ---------------------------------------------------------------------------------------------

def test_season_page(open_page):
    """1.6: title, status line and every section of the board."""
    page, _, _ = open_season(open_page)
    L = read(f"{LEAGUE}.json")
    played = read(f"{LEAGUE}/schedule.json")["seasons"][season()]["played_through"]
    assert page.inner_text("#sn-head h1") == f"{season()} Season"
    po = L["playoff_weeks"]
    assert page.inner_text(".sn-status") == (f"After week {played} of {L['regular_season_weeks']}. {WORDS[L['playoff_teams']]} make the playoffs, "
                                             f"weeks {po[0]} to {po[-1]}.")
    for sel in ("#sn-standings", "#sn-pre", "#sn-sos", "#sn-seeds", "#sn-weeks", "#sn-cards"):
        assert page.locator(sel).is_visible(), sel
    titles = page.eval_on_selector_all(".sn-card-h", "els => els.map(e => e.textContent)")
    assert titles == [f"{season()} Draft", f"{season()} Preseason Grades"]


def test_season_switch(open_page):
    """1.6.1: every stored season, the chosen one marked and kept in the address."""
    page, _, _ = open_season(open_page, league="redraft", query="&season=2023")
    seasons = sorted(read("redraft/schedule.json")["seasons"])
    assert page.eval_on_selector_all(".sn-year", "els => els.map(e => e.textContent)") == seasons
    assert page.inner_text(".sn-year[aria-current='page']") == "2023"
    assert page.inner_text("#sn-head h1") == "2023 Season"
    page.click(".sn-year:has-text('2024')")
    page.wait_for_selector("body[data-season-ready]", state="attached")
    assert "season=2024" in page.url and "league=redraft" in page.url


def test_standings(open_page):
    """1.6.2, 1.6.2.1: standings order, the row's columns, one row height, the dashed playoff cut."""
    page, _, _ = open_season(open_page)
    order = standings_order()
    assert users_in(page, "#sn-standings tr.sn-row") == [str(t["user_id"]) for t in order]
    L = read(f"{LEAGUE}.json")
    t = order[L["playoff_teams"]]
    pre = {str(p["user"]): p for p in read(f"{LEAGUE}/preseason.json")["seasons"][season()]["teams"]}
    row = rows(page).nth(L["playoff_teams"])
    assert row.locator(".sn-rec").inner_text() == f"{t['wins']}-{t['losses']}" + (f"-{t['ties']}" if t["ties"] else "")
    assert row.locator(".sn-pf").inner_text() == fixed1(t["points_for"])
    assert row.locator(".sn-pa").inner_text() == fixed1(t["points_against"])
    assert row.locator(".sn-elo").inner_text().startswith(str(round(t["elo"])))
    assert row.locator(".sn-gr").inner_text() == pre[str(t["user_id"])]["grade"]
    assert row.locator(".sn-fc").first.inner_text() == pct(t["playoffs"])
    heights = {round(rows(page).nth(i).bounding_box()["height"]) for i in range(rows(page).count())}
    assert max(heights) - min(heights) <= 1, heights
    assert page.eval_on_selector_all("#sn-standings tr.sn-row", "els => els.findIndex(e => e.classList.contains('is-cut'))") == L["playoff_teams"]


def test_form(open_page):
    """1.6.2.2: the last five results, newest first; fewer squares early in the season."""
    page, _, _ = open_season(open_page)
    played = read(f"{LEAGUE}/schedule.json")["seasons"][season()]["played_through"]
    first = str(standings_order()[0]["user_id"])
    want = list(reversed(own_results(season(), first, played)))[:5]
    assert rows(page).first.locator(".sn-res").all_inner_texts() == want
    page, _, _ = open_season(open_page, extra={f"{LEAGUE}/schedule.json": _schedule(3)})
    assert rows(page).first.locator(".sn-res").all_inner_texts() == list(reversed(own_results(season(), first, 3)))


def test_next_three(open_page):
    """1.6.2.3: next three opponents, shaded by their projected weekly rank that week."""
    page, _, _ = open_season(open_page)
    L = read(f"{LEAGUE}.json")
    user = str(standings_order()[L["playoff_teams"]]["user_id"])
    entry = read(f"{LEAGUE}/schedule.json")["seasons"][season()]
    cells = [c for r in entry["ranks"] if r["user"] == user for c in r["cells"] if c["upcoming"]][:3]
    chips = rows(page).nth(L["playoff_teams"]).locator(".sn-opp")
    assert chips.all_inner_texts() == [names()[c["opp"]] for c in cells]
    for i, c in enumerate(cells):
        want = "opp-tough" if c["opp_rank"] <= 4 else "opp-mid" if c["opp_rank"] <= 8 else "opp-easy"
        assert want in chips.nth(i).get_attribute("class")


def test_preseason_to_now(open_page):
    """1.6.3, 1.6.3.1: rows in standings order, the grade beside each name, the biggest-climb sentence."""
    page, _, _ = open_season(open_page)
    teams = {str(t["user_id"]): t for t in read(f"{LEAGUE}.json")["teams"]}
    pre = {str(p["user"]): p for p in read(f"{LEAGUE}/preseason.json")["seasons"][season()]["teams"] if str(p["user"]) in teams}
    order = [str(t["user_id"]) for t in standings_order() if str(t["user_id"]) in pre]
    assert users_in(page, "#sn-pre .move-rows .move-row") == order
    first = page.locator("#sn-pre .move-rows .move-row").first
    assert first.locator(".sn-grade").inner_text() == pre[order[0]]["grade"]
    best = max(pre, key=lambda u: teams[u]["playoffs"] - pre[u]["playoffs"])
    climb = teams[best]["playoffs"] - pre[best]["playoffs"]
    if climb >= 0.10:
        assert page.inner_text(".sn-note") == (f"{teams[best]['display_name']} was graded {pre[best]['grade']} in August, with a "
                                               f"{pct(pre[best]['playoffs'])} Playoff Forecast. They are at {pct(teams[best]['playoffs'])} now.")
    else:
        assert page.locator(".sn-note").count() == 0


def test_strength_of_schedule(open_page):
    """1.6.4: toughest season first, played and still-to-play bars, the link to the season's Strength of Schedule page."""
    page, _, _ = open_season(open_page)
    ranks = read(f"{LEAGUE}/schedule.json")["seasons"][season()]["ranks"]
    first = min(ranks, key=lambda r: r["season"])
    row = page.locator("#sn-sos .sos-row[data-user]").first
    assert row.get_attribute("data-user") == first["user"]
    assert row.locator(".sos-bar b").all_inner_texts() == [fixed1(first["played"]), fixed1(first["upcoming"])]
    assert row.locator("strong.sos-season").inner_text() == fixed1(first["season"])
    assert same_address(page.get_attribute("#sn-sos a.sn-link", "href"), "schedule.html", league=LEAGUE, season=season())


def test_seed_table(open_page):
    """1.6.5, 1.6.5.1: seed 12 up to 1, then the Forecast columns, no bottom column; TB Title first in a
    toilet-bowl league."""
    page, _, _ = open_season(open_page)
    heads = page.eval_on_selector_all("#sn-seeds tr:first-child th:not(.sd-gap)", "els => els.map(e => e.textContent.trim())")
    assert heads[1].startswith("Seed 12") and heads[12].startswith("Seed 1") and heads[-1] == "Title"
    assert "TB Title" not in heads and "#1 Pick" not in heads
    top = standings_order()[0]
    cell = page.locator(f"#sn-seeds tr[data-user='{top['user_id']}'] td.hc").nth(11)
    assert cell.inner_text() == ("" if top["seed_distribution"][0] < 0.005 else str(round(top["seed_distribution"][0] * 100)))
    redraft = copy.deepcopy(read("redraft.json"))
    for i, t in enumerate(redraft["teams"]):
        t["losers_title"] = 0.5 if i == 0 else 0.5 / (len(redraft["teams"]) - 1)
    page, _ = open_page("season.html?league=redraft", WIDE)
    page.route("**/data/redraft.json", lambda route: route.fulfill(status=200, json=redraft))
    page.reload()
    page.wait_for_selector("body[data-season-ready]", state="attached")
    heads = page.eval_on_selector_all("#sn-seeds tr:first-child th:not(.sd-gap)", "els => els.map(e => e.textContent.trim())")
    assert heads[1] == "TB Title" and heads[2].startswith("Seed 12") and "Avoid Loser's Bye" not in heads
    first = redraft["teams"][0]
    assert page.locator(f"#sn-seeds tr[data-user='{first['user_id']}'] td.sd-tb").inner_text() == "50%"


def test_week_by_week(open_page):
    """1.6.6: a shaded cell with a result mark per played week, a dashed opponent cell per week to play."""
    page, _, _ = open_season(open_page)
    entry = read(f"{LEAGUE}/schedule.json")["seasons"][season()]
    played = entry["played_through"]
    first = page.locator("#sn-weeks tr[data-user]").first
    assert first.locator("td.wk-cell").count() == played
    assert first.locator("td.wk-cell .st-mark").count() == played
    assert first.locator("td.wk-up").count() == len(entry["weeks"]) - played


def test_detail_cards(open_page):
    """1.6.7: the Draft card opens that draft on History's Drafts tab; the Preseason card opens that season's
    Preseason Grades page."""
    page, _, _ = open_season(open_page)
    hrefs = page.eval_on_selector_all("a.sn-card", "els => els.map(e => e.getAttribute('href'))")
    assert same_address(hrefs[1], "preseason.html", league=LEAGUE, season=season())
    assert hrefs[0].startswith("history.html?") and all(part in hrefs[0] for part in ("tab=drafts", f"draft={season()}", f"league={LEAGUE}"))
    page.click("a.sn-card >> nth=0")
    page.wait_for_selector("#dr-board .dc-cell", state="attached")
    assert page.locator("#dr-title").inner_text().strip().startswith(season())


# -- states -----------------------------------------------------------------------------------------------

def test_before_the_draft(open_page):
    """1.6.8: last season's final table with the new season's Draft card first."""
    page, _, _ = open_season(open_page, "predraft")
    before = max(s for s in read(f"{LEAGUE}/schedule.json")["seasons"] if s < season())
    assert page.evaluate("document.body.dataset.season") == "predraft"
    assert page.inner_text("#sn-head h1") == f"{before} Season"
    assert box(page, "#sn-cards")["y"] < box(page, "#sn-standings")["y"]
    assert page.inner_text(".sn-card-h >> nth=0") == f"{season()} Draft"


def test_preseason_state(open_page):
    """1.6.9: 0-0 records in grade order, no Form, dots-only movement chart."""
    page, _, _ = open_season(open_page, "preseason")
    assert set(rows(page).locator(".sn-rec").all_inner_texts()) == {"0-0"}
    assert page.locator("#sn-standings .sn-formc").count() == 0
    grades = rows(page).locator(".sn-gr").all_inner_texts()
    rank = ["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "C-", "D+", "D", "D-", "F"]
    assert [rank.index(g) for g in grades if g] == sorted(rank.index(g) for g in grades if g)
    assert page.locator("#sn-pre .move-rows .move-row.is-dots").count() == len(read(f"{LEAGUE}.json")["teams"])


def test_seeds_locked(open_page):
    """1.6.10: lock marks on the playoff seeds, the first playoff game (or Bye) in place of Next 3."""
    page, _, files = open_season(open_page, "locked")
    L = read(f"{LEAGUE}.json")
    assert page.locator("#sn-standings .sn-lock").count() == L["playoff_teams"]
    week = files[f"{LEAGUE}/games/week_{L['playoff_weeks'][0]:02d}.json"]
    byes = {b["roster_id"] for b in week["byes"] if b["bracket"] == "winners"}
    for t in standings_order()[:L["playoff_teams"]]:
        text = page.locator(f"#sn-standings tr[data-user='{t['user_id']}'] .sn-nx").inner_text()
        assert text == "Bye" if t["roster_id"] in byes else text and text != "Bye"
    assert "First Game" in page.inner_text("#sn-standings tr:first-child")


def test_playoffs(open_page):
    """1.6.11: the bracket band under Standings; Semis, Final and Title columns."""
    page, _, _ = open_season(open_page, "playoffs")
    assert page.locator("#sn-bracket .bracket").first.is_visible()
    assert box(page, "#sn-bracket")["y"] > box(page, "#sn-standings")["y"]
    head = page.inner_text("#sn-standings tr:first-child")
    assert "Semis" in head and "Final" in head and "Title" in head and "Bye" not in head


def test_season_complete(open_page):
    """1.6.12, 1.6.12.1: regular-season order, gold champion, silver runner-up, bronze 3rd, the champion card."""
    page, _, files = open_season(open_page, "complete")
    champ = next(c for c in files[f"{LEAGUE}/records.json"]["champions"] if str(c["season"]) == season())
    assert users_in(page, "#sn-standings tr.sn-row") == [str(t["user_id"]) for t in standings_order()]
    assert names()[str(champ["champion"])] in page.inner_text(".sn-champ-name")
    assert page.locator("#sn-pre").is_hidden() and page.locator("#sn-seeds").is_hidden()
    page, _, _ = open_season(open_page, "past", query="&season=2025")
    c25 = next(c for c in read(f"{LEAGUE}/records.json")["champions"] if str(c["season"]) == "2025")
    assert names()[str(c25["champion"])] in page.inner_text(".sn-champ-name")
    assert page.get_attribute("#sn-standings tr.is-gold", "data-user") == str(c25["champion"])
    assert page.get_attribute("#sn-standings tr.is-silver", "data-user") == str(c25["runner_up"])
    places = {str(m["user_id"]): f["place"] for m in read(f"{LEAGUE}/managers.json")["managers"]
              for f in m["history"]["finishes"] if f["season"] == "2025"}
    third = next(u for u, pl in places.items() if pl == 3)
    assert page.get_attribute("#sn-standings tr.is-bronze", "data-user") == third
    entry = read(f"{LEAGUE}/schedule.json")["seasons"]["2025"]
    reg = sorted(entry["ranks"], key=lambda r: (-(r["record"][0] + 0.5 * r["record"][2]), -sum(
        c["points"] for o in entry["ranks"] for c in o["cells"] if c["opp"] == r["user"] and not c["upcoming"])))
    assert users_in(page, "#sn-standings tr.sn-row")[0] == reg[0]["user"], "regular-season order, not final places"
    page, _, _ = open_season(open_page, league="redraft", query="&season=2024")
    places = {str(m["user_id"]): f["place"] for m in read("redraft/managers.json")["managers"]
              for f in m["history"]["finishes"] if f["season"] == "2024"}
    last = next(u for u, pl in places.items() if pl == len(places) or pl == max(places.values()))
    assert page.get_attribute("#sn-standings tr.is-toilet", "data-user") == last


def test_past_season(open_page):
    """1.6.13: no Forecast sections or columns for a season without weekly Forecasts."""
    page, _, _ = open_season(open_page, "past", query="&season=2023")
    assert page.locator("#sn-pre").is_hidden() and page.locator("#sn-seeds").is_hidden()
    assert page.locator("#sn-standings .sn-fc").count() == 0
    for sel in ("#sn-standings", "#sn-sos", "#sn-weeks", "#sn-summary", "#sn-cards"):
        assert page.locator(sel).is_visible(), sel


def test_past_bracket(open_page):
    """1.6.12.2; 2.12.6.1.4 to 2.12.6.1.6: a past season's bracket from schedule.json, meaningful games only,
    seed 1's bye on top and seed 2's at the bottom, the 3rd place winner in bronze."""
    page, _, _ = open_season(open_page, "past", query="&season=2024")
    block = read(f"{LEAGUE}/schedule.json")["seasons"]["2024"]["playoffs"]
    games = [g for w in block["weeks"] for g in w["games"]]
    shown = [g for g in games if g["bracket"] == "losers" or g["place"] in (None, 1, 3)]
    assert page.locator("#sn-summary .bracket-game").count() == len(shown)
    assert page.locator("#sn-summary a.bracket-game").count() == 0, "no week files for a past season, so no links"
    champ = page.locator("#sn-summary .bracket[data-bracket='winners']")
    first = champ.locator(".br-col").first
    seeds = first.locator(".bracket-bye .br-seed").all_inner_texts()
    assert seeds == ["1", "2"]
    kids = first.evaluate("c => [...c.children].map(e => e.className.split(' ')[0])")
    assert kids[1] == "bracket-bye" and kids[-1] == "bracket-bye"
    final = next(g for g in games if g["bracket"] == "winners" and g["place"] == 1)
    winner = next(t for t in final["teams"] if t["roster_id"] == final["winner"])
    assert winner["display_name"] in page.inner_text("#sn-summary .br-team.is-champion")
    third = next(g for g in games if g["bracket"] == "winners" and g["place"] == 3)
    t3 = next(t for t in third["teams"] if t["roster_id"] == third["winner"])
    assert t3["display_name"] in page.inner_text("#sn-summary .br-team.is-third")
    assert page.locator("#sn-summary .bracket[data-bracket='losers']").count() == 1
    page, _, _ = open_season(open_page, league="redraft", query="&season=2024")
    tb = read("redraft/schedule.json")["seasons"]["2024"]["playoffs"]
    tgames = [g for w in tb["weeks"] for g in w["games"] if g["bracket"] == "losers"]
    assert page.locator("#sn-summary .bracket[data-bracket='losers'] .bracket-game").count() == len([g for g in tgames if g["place"] in (None, 1)])
    tfinal = next(g for g in tgames if g["place"] == 1)
    low = min(tfinal["teams"], key=lambda t: t["actual"])
    assert low["display_name"] in page.inner_text("#sn-summary .br-team.is-toilet")


def test_season_records(open_page):
    """1.6.12.3: the season's team and Player records under any league records, gold or silver tagged."""
    page, _, _ = open_season(open_page, league="redraft", query="&season=2024")
    bests = read("redraft/records.json")["season_bests"]["2024"]
    rows = page.locator("#sn-summary .sn-rec-row[data-record]")
    assert rows.count() == len(bests["team"]) + len(bests["players"])
    hi = bests["team"]["high_team"]
    text = page.locator("#sn-summary .sn-rec-row[data-record='high_team']").inner_text()
    assert fixed1(hi["value"]) in text and ("League record" in text) == hi["league_record"]
    for pos, e in bests["players"].items():
        row = page.locator(f"#sn-summary .sn-rec-row[data-record='player-{pos}']").inner_text()
        assert e["name"] in row and ("League record" if e["league_record"] else "Season best") in row
    assert page.inner_text("#sn-summary").index("2024 Season Records") > 0


def test_former_managers(open_page):
    """1.6.14: a Manager no longer in the league is grey, the name linking to their club page."""
    page, _, _ = open_season(open_page, "past", query="&season=2022")
    managers = read(f"{LEAGUE}/schedule.json")["managers"]
    former = [u for u in read(f"{LEAGUE}/schedule.json")["seasons"]["2022"]["ranks"] if not managers[u["user"]]["current"]]
    assert former, "2022 has a former Manager"
    row = page.locator(f"#sn-standings tr[data-user='{former[0]['user']}']")
    assert "--mgr-former" in row.locator(".sn-mgr-static .tick").get_attribute("style")
    link = row.locator(".sn-mgr-static a.sn-former.mg-link")
    assert link.count() == 1 and link.get_attribute("href") == f"managers.html?league={LEAGUE}&manager={former[0]['user']}"
    assert link.evaluate("e => getComputedStyle(e).color") == page.evaluate("(() => { const s = document.createElement('span'); s.style.color = 'var(--muted)'; document.body.appendChild(s); const c = getComputedStyle(s).color; s.remove(); return c; })()")
    current = [u for u in read(f"{LEAGUE}/schedule.json")["seasons"]["2022"]["ranks"] if managers[u["user"]]["current"]]
    now = page.locator(f"#sn-standings tr[data-user='{current[0]['user']}'] .sn-mgr-static a.mg-link")
    assert now.count() == 1 and "sn-former" not in now.get_attribute("class"), "a current Manager links too (9.9.11), in the normal colour"


# -- widths and updates ---------------------------------------------------------------------------------

def test_layout_by_width(open_page):
    """1.6.15: Preseason to now beside Strength of Schedule at 1280 px; one column in board order on a phone,
    with no table or page scrolling sideways."""
    page, _, _ = open_season(open_page)
    p, s = box(page, "#sn-pre"), box(page, "#sn-sos")
    assert s["x"] > p["x"] + p["width"] - 1 and abs(s["y"] - p["y"]) < 4
    page, _, _ = open_season(open_page, width=390)
    ys = [box(page, sel)["y"] for sel in ("#sn-standings", "#sn-pre", "#sn-sos", "#sn-seeds", "#sn-weeks", "#sn-cards")]
    assert ys == sorted(ys)
    for width in (390, 360):
        page, _, _ = open_season(open_page, width=width)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), width
        wide = page.evaluate("[...document.querySelectorAll('.sn-sec table')].filter(t => t.scrollWidth > t.parentElement.clientWidth + 1).length")
        assert wide == 0, width


def test_phone_standings(open_page):
    """1.6.15.1: a phone row shows rank, Manager, record, Form and Playoffs; a tap opens the rest."""
    page, _, _ = open_season(open_page, width=390)
    L = read(f"{LEAGUE}.json")
    t = standings_order()[L["playoff_teams"]]
    row = page.locator(f"#sn-standings tr[data-user='{t['user_id']}']")
    assert row.locator(".sn-pf").is_hidden() and row.locator(".sn-fc").first.is_visible()
    row.locator("button.sn-open").click()
    assert row.locator("button.sn-open").get_attribute("aria-expanded") == "true"
    assert row.locator(".sn-pf").is_visible() and fixed1(t["points_for"]) in row.locator(".sn-pf").inner_text()
    assert row.locator(".sn-nx").is_visible() and row.locator(".sn-gr").is_visible()


def test_phone_heat_strips(open_page):
    """1.6.15.2: phone heat cells without numbers; tapping a Manager lists their numbers under the row."""
    page, _, _ = open_season(open_page, width=390)
    first = page.locator("#sn-weeks tr[data-user]").first
    user = first.get_attribute("data-user")
    assert first.locator("td.wk-cell .hc-n").first.is_hidden()
    detail = page.locator(f"#sn-weeks tr.hx-detail[data-user='{user}']")
    assert detail.is_hidden()
    first.locator("button.hx-open").click()
    assert first.locator("button.hx-open").get_attribute("aria-expanded") == "true"
    played = read(f"{LEAGUE}/schedule.json")["seasons"][season()]["played_through"]
    result = own_results(season(), user, 3)[2]
    items = detail.locator("li").all_inner_texts()
    assert len(items) == len(read(f"{LEAGUE}/schedule.json")["seasons"][season()]["weeks"]) and played >= 3
    assert items[2].startswith("Week 3: ") and ({"W": "won", "L": "lost", "T": "tied"}[result] in items[2])
    seeds = page.locator("#sn-seeds tr[data-user]").first
    seeds.locator("button.hx-open").click()
    assert any(t.startswith("Seed ") for t in page.locator(f"#sn-seeds tr.hx-detail[data-user='{seeds.get_attribute('data-user')}'] li").all_inner_texts())


def test_live_bundle_redraws_in_place(open_page):
    """1.6.16: a live bundle redraws Season within 2 seconds, keeping the scroll and an opened row."""
    page, relay, _ = open_season(open_page, width=390)
    L = copy.deepcopy(read(f"{LEAGUE}.json"))
    t = standings_order()[L["playoff_teams"]]
    row = page.locator(f"#sn-standings tr[data-user='{t['user_id']}']")
    row.locator("button.sn-open").click()
    page.evaluate("window.scrollTo(0, 300)")
    page.wait_for_timeout(200)
    y = page.evaluate("scrollY")
    new = 0.58 if abs(t["playoffs"] - 0.58) > 0.01 else 0.62
    next(x for x in L["teams"] if x["user_id"] == t["user_id"])["playoffs"] = new
    relay.live = {"generated_at": "2099-01-01T00:00:00+00:00", "games": {"2099-01-KC@BUF": "in_progress"}, "files": {f"{LEAGUE}.json": L}}
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_timeout(2000)
    row = page.locator(f"#sn-standings tr[data-user='{t['user_id']}']")
    assert row.locator(".sn-fc").first.inner_text() == pct(new)
    assert row.locator("button.sn-open").get_attribute("aria-expanded") == "true"
    assert abs(page.evaluate("scrollY") - y) <= 2
