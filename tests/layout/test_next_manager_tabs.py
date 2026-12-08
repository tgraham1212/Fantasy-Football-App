"""The club page's Players and Records tabs (manager-club-page 4.16.8 to 4.16.9.5; next-managers-b).

Each test opens a club page on the built files and compares what is drawn with those files: the lineup
comparison and the report card in managers.json, the grid in roster-war.json, the lists in records.json.
The phone layout and the text fit of both tabs are checked in test_next_managers.py with the rest of the page.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tests.layout.controls import LEAGUE
from tests.layout.managers_states import current_ids, former_ids, manager, managers, name_of, roster_war
from tests.layout.players_states import read
from tests.layout.test_next_managers import PHONE, open_club, ordinal, signed, squash, texts, token

GRID_ROWS, PHONE_ROWS = 12, 15


def fixed(v: float, d: int) -> str:
    """A number as the page's toFixed writes it: a half rounds away from zero (Python's format rounds it to even)."""
    q = Decimal(v).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return f"{abs(q):.{d}f}" if q == 0 else f"{'−' if q < 0 else '+'}{abs(q):.{d}f}"
MEASURES = ["win_rate", "best_player", "faab_overpaid", "all_play", "wins_above_pace", "playoffs", "trade_net", "elo", "playoff_wins"]
NAMES = {"win_rate": "All-Time Win Rate", "best_player": "Best Player Found", "faab_overpaid": "FAAB Overpaid, {season}", "all_play": "All-Play Win Rate", "wins_above_pace": "Wins Above Pace",
         "playoffs": "Playoff Appearances", "trade_net": "Trade Net", "elo": "Current ELO", "playoff_wins": "Playoff Games Won"}


def rows_of(uid: str, league: str = LEAGUE) -> list[dict]:
    """The grid's rows as the roster WAR file holds them, with each Player's weeks on the roster."""
    return [{**p, "weeks": sum(s["weeks"] for s in p["seasons"].values())} for p in roster_war(league)["managers"][uid]["players"]]


def default_order(rows: list[dict]) -> list[str]:
    return [p["player_id"] for p in sorted(rows, key=lambda p: (-p["weeks"], -p["war"], p["name"]))]


def grid_ids(page) -> list[str]:
    return page.eval_on_selector_all("[data-card='grid'] [data-grow]", "els => els.map((e) => e.dataset.grow)")


def rank_text(m: dict) -> str:
    return f"Tied {ordinal(m['rank'])}" if m["tied"] else f"{ordinal(m['rank'])} of {m['of']}"


def shown(m: dict) -> str:
    v = m["value"]
    if m["key"] in ("win_rate", "all_play"):
        return f"{int(v * 100 + 0.5)}%"
    if m["key"] == "best_player":
        return f"{v:.2f} WAR"
    if m["key"] == "faab_overpaid":
        return f"${v:.0f}"
    if m["key"] in ("wins_above_pace", "trade_net"):
        return signed(v, 1)
    if m["key"] == "playoffs":
        return f"{m['made']} of {m['seasons']}"
    if m["key"] == "playoff_wins":
        return f"{m['wins']}–{m['losses']}"
    return str(round(v))


def without(key: str, league: str) -> str | None:
    """A current Manager with no value for a measure."""
    return next((m["user_id"] for m in managers(league) if m["current"] and next(r for r in m["report"] if r["key"] == key)["value"] is None), None)


# -- the Players tab ------------------------------------------------------------------------------------------------------

def test_players_tab(open_page):
    """4.16.8: a current Manager's Players tab has three cards, and the address holds the tab."""
    uid = current_ids()[0]
    page = open_club(open_page, uid, "players")
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Players" and "tab=players" in page.url
    assert page.eval_on_selector_all("#mg-players [data-card]", "els => els.map((e) => e.dataset.card)") == ["lineup", "bypos", "grid"]
    assert [t for t in texts(page, "#mg-players h2.mg-h .tx-long, #mg-players h2.mg-h:not(:has(.tx-long))")] == ["Best Lineup on Paper", "WAR by Position", "WAR Earned on This Roster"]
    assert page.locator("#mg-overview").is_hidden() and page.locator("#mg-records").is_hidden()
    page.click("#mg-tabs a[data-mtab='overview']")
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-overview']", state="attached")
    assert page.locator("#mg-players").is_hidden()


def test_best_lineup_card(open_page):
    """4.16.8.1: a row a position with the Players chosen, the Manager's value, the league average and the rank; a radar
    with a spoke a position."""
    uid = current_ids()[3]
    lineup = manager(uid)["lineup"]["positions"]
    assert [r["pos"] for r in lineup] == ["QB", "RB", "WR", "TE", "FLEX", "DEF"]
    page = open_club(open_page, uid, "players")
    drawn = page.eval_on_selector_all("[data-card='lineup'] tr.mp-row", """els => els.map((e) => [e.dataset.lpos, [...e.querySelectorAll('.mp-c-who [data-player]')].map((n) => n.dataset.player),
        e.querySelector('[data-lvalue]').textContent, e.querySelector('[data-laverage]').textContent, e.querySelector('.mg-rank').textContent])""")
    assert drawn == [[r["pos"], [p["player_id"] for p in r["players"]], fixed(r["value"], 1), fixed(r["average"], 1), rank_text(r)] for r in lineup]
    assert texts(page, "[data-card='lineup'] thead th")[1:] == ["Starters", manager(uid)["name"], "League", "Rank"]
    radar = page.locator("[data-card='lineup'] svg.mp-radar")
    assert radar.get_attribute("role") == "img" and manager(uid)["name"] in radar.get_attribute("aria-label")
    assert texts(page, "[data-card='lineup'] svg.mp-radar text.mp-spoke") == [r["pos"] for r in lineup] and radar.locator("circle.mp-dot").count() == len(lineup)
    assert page.locator("[data-card='lineup'] polygon.mp-mine").evaluate("e => getComputedStyle(e).stroke") == token(page, f"mgr-{manager(uid)['colour']}")
    best = min(lineup, key=lambda r: r["rank"])
    chip = page.locator(f"[data-card='lineup'] tr[data-lpos='{best['pos']}'] .mg-rank")
    if best["rank"] <= 3:
        assert chip.evaluate("e => getComputedStyle(e).backgroundColor") == token(page, "heat-b3")
    assert page.locator("[data-card='lineup'] .tx-tip").text_content().startswith("The league's lineup slots filled with this roster's highest points-per-game Players")
    # the redraft league starts a kicker: seven positions
    red = current_ids("redraft")[0]
    page = open_club(open_page, red, "players", league="redraft")
    assert texts(page, "[data-card='lineup'] svg.mp-radar text.mp-spoke") == [r["pos"] for r in manager(red, "redraft")["lineup"]["positions"]] and "K" in texts(page, "[data-card='lineup'] svg.mp-radar text.mp-spoke")


def test_war_by_position_card(open_page):
    """4.16.8.2: all-time roster WAR at each position on a bar from the centre, blue to the right and red to the left."""
    uid = next(u for u in current_ids() if any(v < 0 for v in roster_war()["managers"][u]["totals"]["all"]["by_position"].values()))
    by = roster_war()["managers"][uid]["totals"]["all"]["by_position"]
    page = open_club(open_page, uid, "players")
    drawn = page.eval_on_selector_all("[data-card='bypos'] .mb-row", """els => els.map((e) => [e.dataset.bpos, e.querySelector('[data-bvalue]').textContent,
        e.querySelector('.mb-pos i').getBoundingClientRect().width, e.querySelector('.mb-neg i').getBoundingClientRect().width])""")
    want = sorted(by.items(), key=lambda kv: -kv[1])
    assert [[d[0], d[1]] for d in drawn] == [[pos, signed(v, 1)] for pos, v in want]
    for (pos, v), d in zip(want, drawn):
        assert (d[2] > 0) == (v > 0 and round(abs(v), 1) > 0 or v > 0) and (d[3] > 0) == (v < 0), pos
    widest = max(drawn, key=lambda d: max(d[2], d[3]))
    assert widest[0] == max(by.items(), key=lambda kv: abs(kv[1]))[0], "the longest bar is the largest value"
    neg = next(pos for pos, v in want if v < 0)
    row = page.locator(f"[data-card='bypos'] .mb-row[data-bpos='{neg}']")
    assert row.locator(".mb-neg i").evaluate("e => getComputedStyle(e).backgroundColor") == token(page, "worse-3") and row.locator("[data-bvalue]").inner_text().startswith("−")
    assert page.locator("[data-card='bypos'] .mb-pos i").first.evaluate("e => getComputedStyle(e).backgroundColor") == token(page, "better-3")


def test_roster_war_grid(open_page):
    """4.16.8.3: a row for every Player the roster WAR file holds, with tier, each season's WAR, weeks and total."""
    for league in (LEAGUE, "redraft"):
        uid = current_ids(league)[1]
        rows = rows_of(uid, league)
        rw = roster_war(league)
        seasons = [s for s in rw["seasons"] if s in rw["managers"][uid]["totals"]]
        page = open_club(open_page, uid, "players", league=league)
        assert grid_ids(page) == default_order(rows) and len(rows) >= 50, league
        assert page.locator("[data-card='grid'] .gp-count").inner_text() == f"{len(rows)} Players"
        assert {"DEF"} <= {p["position"] for p in rows}, "defences are listed"
        heads = texts(page, "[data-card='grid'] thead th .gp-sort > span:first-child")
        assert heads == ["Player", *seasons, "Weeks", "Total"]
        ranks = page.eval_on_selector_all("[data-card='grid'] thead .gp-rank", "els => els.map((e) => [e.querySelector('[aria-hidden]').textContent, e.querySelector('.visually-hidden').textContent])")
        totals = rw["managers"][uid]["totals"]
        assert ranks == [[ordinal(totals[s]["rank"]), f"Roster WAR {ordinal(totals[s]['rank'])} of {totals[s]['of']}"] for s in seasons]
        by = {p["player_id"]: p for p in rows}
        drawn = page.eval_on_selector_all("[data-card='grid'] tr.gp-row", """els => els.slice(0, 40).map((e) => [e.dataset.grow, e.querySelector('[data-gweeks]').textContent, e.querySelector('[data-gtotal]').textContent,
            (e.querySelector('[data-gtier]') || { dataset: {} }).dataset.gtier || '', [...e.querySelectorAll('.gp-cell')].map((c) => [c.dataset.gseason, c.classList.contains('is-off') ? null : c.textContent])])""")
        for pid, weeks, total, tier, cells in drawn:
            p = by[pid]
            assert (weeks, total, tier) == (str(p["weeks"]), signed(p["war"], 2), p["tier"] or ""), p["name"]
            assert cells == [[s, signed(p["seasons"][s]["war"], 2) if s in p["seasons"] else None] for s in seasons], p["name"]
        assert page.locator("[data-card='grid'] tr.gp-row [data-player]").count() == len(rows), "every name is a Player's"
    # a strong season is blue, a poor one red, a season off the roster an empty dashed cell
    cell = lambda cls: page.locator(f"[data-card='grid'] .gp-cell.{cls}").first.evaluate("e => { const c = getComputedStyle(e); return [c.backgroundColor, c.borderTopStyle]; }")
    assert cell("is-b3")[0] == token(page, "heat-b3") and cell("is-w1")[0] == token(page, "heat-w1") and cell("is-off")[1] == "dashed"
    assert texts(page, "[data-card='grid'] .gp-key .gp-tier") == ["Legend", "Icon", "Favorite"]


def test_grid_order(open_page):
    """4.16.8.3.1: weeks on the roster first; a press on a heading sorts by it, a second press reverses."""
    uid = current_ids()[2]
    rows = rows_of(uid)
    page = open_club(open_page, uid, "players")
    head = lambda key: page.locator(f"[data-card='grid'] thead th:has(button[data-gsort='{key}'])")
    press = lambda key: (page.click(f"[data-card='grid'] button[data-gsort='{key}']"), page.wait_for_timeout(80))
    assert head("weeks").get_attribute("aria-sort") == "descending" and grid_ids(page)[0] == default_order(rows)[0]
    press("weeks")
    assert head("weeks").get_attribute("aria-sort") == "ascending" and [by["weeks"] for by in [next(p for p in rows if p["player_id"] == i) for i in grid_ids(page)]] == sorted(p["weeks"] for p in rows)
    press("total")
    assert head("total").get_attribute("aria-sort") == "descending" and head("weeks").get_attribute("aria-sort") is None
    assert grid_ids(page)[:5] == [p["player_id"] for p in sorted(rows, key=lambda p: (-p["war"], p["name"]))][:5]
    press("total")
    assert grid_ids(page)[0] == min(rows, key=lambda p: (p["war"], p["name"]))["player_id"]
    press("name")
    names = [next(p for p in rows if p["player_id"] == i)["name"] for i in grid_ids(page)]
    assert head("name").get_attribute("aria-sort") == "ascending" and [n.casefold() for n in names] == sorted(n.casefold() for n in names)
    season = roster_war()["seasons"][-2]
    press(season)
    on = [p for p in rows if season in p["seasons"]]
    got = grid_ids(page)
    assert got[: len(on)] == [p["player_id"] for p in sorted(on, key=lambda p: (-p["seasons"][season]["war"], p["name"]))], "highest that season first"
    assert set(got[len(on):]) == {p["player_id"] for p in rows if season not in p["seasons"]}, "Players off the roster that season last"
    press(season)
    got = grid_ids(page)
    assert got[0] == min(on, key=lambda p: (p["seasons"][season]["war"], p["name"]))["player_id"] and set(got[len(on):]) == {p["player_id"] for p in rows if season not in p["seasons"]}
    assert page.evaluate("document.activeElement.dataset.gsort") == season, "focus stays on the heading pressed"


def test_grid_filters(open_page):
    """4.16.8.3.2: a position picker and a name search limit the rows; a count; one line when nothing matches."""
    uid = current_ids()[0]
    rows = rows_of(uid)
    page = open_club(open_page, uid, "players")
    options = page.eval_on_selector_all("[data-card='grid'] select[data-filter='gpos'] option", "els => els.map((e) => e.textContent)")
    assert options[0] == "All" and set(options[1:]) == {p["position"] for p in rows}
    page.select_option("[data-card='grid'] select[data-filter='gpos']", "RB")
    page.wait_for_timeout(80)
    backs = [p for p in rows if p["position"] == "RB"]
    assert grid_ids(page) == default_order(backs) and page.locator("[data-card='grid'] .gp-count").inner_text() == f"{len(backs)} Players"
    word = max((w for p in backs for w in p["name"].lower().split()), key=lambda w: sum(w in p["name"].lower() for p in backs) * (len(w) > 3))
    box = page.locator("[data-card='grid'] input[data-gq]")
    box.click()
    page.keyboard.type(word.upper())
    page.wait_for_timeout(120)
    match = [p for p in backs if word in p["name"].lower()]
    assert match and grid_ids(page) == default_order(match), "any letter case"
    assert page.locator("[data-card='grid'] .gp-count").inner_text() == (f"{len(match)} Players" if len(match) != 1 else "1 Player")
    assert page.evaluate("document.activeElement.matches('input[data-gq]')") and box.input_value() == word.upper(), "typing keeps the search box"
    page.keyboard.type("zzzz")
    page.wait_for_timeout(120)
    assert grid_ids(page) == [] and page.locator("[data-card='grid'] .gp-none").inner_text() == "No Player matches." and page.locator("[data-card='grid'] .gp-count").inner_text() == "0 Players"
    box.fill("")
    page.select_option("[data-card='grid'] select[data-filter='gpos']", "")
    page.wait_for_timeout(120)
    assert len(grid_ids(page)) == len(rows)
    # another Manager opens with the grid as it opens: no filter carried over
    page.select_option("[data-card='grid'] select[data-filter='gpos']", "QB")
    other = current_ids()[1]
    page.select_option("#mg-pick select", other)
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{other}-players']", state="attached")
    assert len(grid_ids(page)) == len(rows_of(other)) and page.locator("[data-card='grid'] select[data-filter='gpos']").input_value() == ""


def test_grid_scrolls_in_its_box(open_page):
    """4.16.8.3.3: at 700 px and wider a box of 12 rows, give or take 1, that scrolls on its own under a fixed heading
    row and takes the keyboard."""
    uid = max(current_ids(), key=lambda u: len(rows_of(u)))
    for width in (1280, 768):
        page = open_club(open_page, uid, "players", width=width)
        box = page.locator("[data-card='grid'] .gp-box")
        seen = box.evaluate("""e => { const b = e.getBoundingClientRect(), head = e.querySelector('thead').getBoundingClientRect();
            return [...e.querySelectorAll('tbody tr')].filter((r) => { const x = r.getBoundingClientRect(); return x.top >= head.bottom - 1 && x.bottom <= b.bottom + 1; }).length; }""")
        assert GRID_ROWS - 1 <= seen <= GRID_ROWS + 1, (width, seen)
        assert box.evaluate("e => e.scrollHeight > e.clientHeight + 40") and box.get_attribute("tabindex") == "0" and box.get_attribute("role") == "group"
        assert box.get_attribute("aria-label") == "WAR earned on this roster, a table that scrolls"
        box.focus()
        page.wait_for_timeout(80)
        gap = lambda: box.locator("thead th").first.bounding_box()["y"] - box.bounding_box()["y"]       # the heading row's place within the box
        page_top = page.evaluate("window.scrollY")
        assert gap() == pytest.approx(0, abs=1)
        page.keyboard.press("PageDown")
        page.keyboard.press("PageDown")
        page.wait_for_timeout(250)
        assert gap() == pytest.approx(0, abs=1), "the heading row stays"
        assert page.evaluate("window.scrollY") == page_top and box.evaluate("e => e.scrollTop") > 300, "the keyboard scrolls the box, not the page"
        first = box.locator("tbody tr").first.bounding_box()
        assert first["y"] + first["height"] < box.bounding_box()["y"] + 1, "the rows went under it"
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
        assert box.evaluate("e => e.scrollWidth <= e.clientWidth + 1"), "no sideways scroll inside the box"
        clear = box.evaluate("e => { const t = e.querySelector('tbody tr [data-gtotal]').getBoundingClientRect(), b = e.getBoundingClientRect(); return b.left + e.clientWidth - t.right; }")
        assert clear >= 16, f"the Total column stands {clear:.0f} px clear of the scroll bar"
    assert page.locator("[data-card='grid'] .gp-c-spark").first.is_hidden(), "the running total line needs 1000 px"


def test_grid_on_a_phone(open_page):
    """4.16.8.3.4: below 700 px rows of Player, tier, weeks and total, 15 then "Show all"; a row opens to its seasons."""
    uid = max(current_ids(), key=lambda u: len(rows_of(u)))
    rows = rows_of(uid)
    for width in (360, PHONE):
        page = open_club(open_page, uid, "players", width=width)
        assert page.locator("[data-card='grid'] .gp-box").count() == 0, "no box that scrolls on its own"
        assert grid_ids(page) == default_order(rows)[:PHONE_ROWS]
        heights = page.eval_on_selector_all("[data-card='grid'] summary.gp-sum", "els => els.map((e) => e.getBoundingClientRect().height)")
        assert len(heights) == PHONE_ROWS and min(heights) >= 48 - 0.01
        first = next(p for p in rows if p["player_id"] == default_order(rows)[0])
        row = page.locator("[data-card='grid'] details.gp-d").first
        assert squash(row.locator("summary").inner_text()).endswith(f"{first['weeks']} weeks {signed(first['war'], 2)}") and first["position"] in row.locator("summary").inner_text()
        assert not row.locator(".gp-seasons").is_visible()
        row.locator("summary").click()
        assert texts(page, "[data-card='grid'] details.gp-d[open] .gp-seasons li") == [f"{s}{signed(c['war'], 2)}" for s, c in sorted(first["seasons"].items())]
        more = page.locator("[data-card='grid'] button[data-gall]")
        assert more.inner_text() == f"Show all {len(rows)}" and more.bounding_box()["height"] >= 48 - 0.01
        more.click()
        page.wait_for_timeout(120)
        assert grid_ids(page) == default_order(rows) and page.locator("[data-card='grid'] button[data-gall]").count() == 0
        assert page.locator("[data-card='grid'] select[data-filter='gsort']").is_visible(), "a sort picker in place of the headings"
        page.select_option("[data-card='grid'] select[data-filter='gsort']", "total")
        page.wait_for_timeout(120)
        assert grid_ids(page)[0] == max(rows, key=lambda p: (p["war"], p["name"]))["player_id"]
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth"), width


# -- the Records tab -------------------------------------------------------------------------------------------------------

def test_records_tab(open_page):
    """4.16.9: Best At and Weakest At, the report card, Personal Records and Luck, in that order."""
    uid = current_ids()[0]
    page = open_club(open_page, uid, "records")
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Records" and "tab=records" in page.url
    assert page.eval_on_selector_all("#mg-records [data-card]", "els => els.map((e) => e.dataset.card)") == ["best", "weakest", "report", "personal", "held", "luck"]
    tops = page.eval_on_selector_all("#mg-records [data-card]", "els => els.map((e) => Math.round(e.getBoundingClientRect().top))")
    assert tops[0] == tops[1] and tops[1:] == sorted(tops[1:])
    assert texts(page, "#mg-records .rc-toph") == ["Best At", "Weakest At"]
    assert texts(page, "#mg-records h2.mg-h .tx-long, #mg-records h2.mg-h:not(:has(.tx-long))") == ["Against the League", "Personal Records", "Luck"]
    page.reload()
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-records']", state="attached")
    assert page.locator("[data-card='report']").is_visible()


def test_report_card(open_page):
    """4.16.9.1: nine cards, each with the value, the rank on a chip from blue to red, and a strip with a dot a Manager."""
    for league in (LEAGUE, "redraft"):
        season = str(read(f"{league}.json")["season"])
        uid = next(u for u in current_ids(league) if all(r["value"] is not None for r in manager(u, league)["report"]))
        m = manager(uid, league)
        page = open_club(open_page, uid, "records", league=league)
        cards = page.eval_on_selector_all("[data-card='report'] .rc-card", """els => els.map((e) => [e.dataset.measure, e.querySelector('.rc-k').textContent, e.querySelector('[data-mvalue]').textContent,
            e.querySelector('.mg-rank').textContent, e.querySelectorAll('.rc-dot').length, e.querySelectorAll('.rc-dot.is-me').length, e.querySelector('.rc-strip').getAttribute('aria-label')])""")
        assert [c[0] for c in cards] == MEASURES
        for r, c in zip(m["report"], cards):
            name = NAMES[r["key"]].format(season=season)
            assert c[1:6] == [name, shown(r), rank_text(r), len(r["values"]), 1], (league, r["key"])
            assert c[6] == f"{name}: {shown(r)}, {rank_text(r)}"
        # the dot sits by the value: the best at the right, the worst at the left, whichever way the measure runs
        for r in m["report"]:
            xs = page.eval_on_selector_all(f"[data-measure='{r['key']}'] .rc-dot", "els => els.map((e) => [parseFloat(e.style.left), e.classList.contains('is-me')])")
            mine = next(x for x, me in xs if me)
            better = sum(1 for v in r["values"] if (v["value"] > r["value"] if r["higher_is_better"] else v["value"] < r["value"]))
            assert sum(1 for x, me in xs if not me and x > mine + 0.05) == better == r["rank"] - 1, (league, r["key"])
    me = page.locator("[data-measure='win_rate'] .rc-dot.is-me")
    other = page.locator("[data-measure='win_rate'] .rc-dot:not(.is-me)").first
    assert me.evaluate("e => getComputedStyle(e).backgroundColor") == token(page, f"mgr-{m['colour']}") and me.bounding_box()["width"] > other.bounding_box()["width"] + 4
    # the chip runs from blue for the best to red for the worst
    chip = lambda key: page.locator(f"[data-measure='{key}'] .mg-rank").evaluate("e => getComputedStyle(e).backgroundColor")
    tone = lambda r: "heat-b3" if 1 + (r["rank"] - 1) / (r["of"] - 1) * 11 <= 3 else "heat-b1" if 1 + (r["rank"] - 1) / (r["of"] - 1) * 11 <= 5 else "raised" if 1 + (r["rank"] - 1) / (r["of"] - 1) * 11 <= 7 \
        else "heat-w1" if 1 + (r["rank"] - 1) / (r["of"] - 1) * 11 <= 9 else "heat-w3"
    for r in m["report"]:
        assert chip(r["key"]) == token(page, tone(r)), r["key"]
    # pointing at a dot names its Manager under the strip; moving off clears it
    card = page.locator("[data-measure='win_rate']")
    names = name_of("redraft")
    assert card.locator("[data-who-of]").inner_text() == ""
    whose = card.locator(".rc-dot:not(.is-me)").first.get_attribute("data-who")
    assert whose in names.values() and whose != m["name"]
    card.locator(".rc-dot:not(.is-me)").first.hover(force=True)
    assert card.locator("[data-who-of]").inner_text() == whose and card.locator(".rc-dot.is-on").count() == 1
    card.locator(".rc-dot.is-me").hover(force=True)
    assert card.locator("[data-who-of]").inner_text() == m["name"]
    card.locator(".rc-k").hover()
    assert card.locator("[data-who-of]").inner_text() == "" and card.locator(".rc-dot.is-on").count() == 0
    assert sorted(card.locator(".rc-dot").evaluate_all("els => els.map((e) => e.dataset.who)")) == sorted(names[v["user_id"]] for v in next(r for r in m["report"] if r["key"] == "win_rate")["values"])
    tied = next((r for mm in managers(LEAGUE) if mm["current"] for r in mm["report"] if r["tied"]), None)
    assert tied and rank_text(tied).startswith("Tied ")
    assert page.locator("[data-measure='best_player'] .rc-sub [data-player]").get_attribute("data-player") == next(r for r in m["report"] if r["key"] == "best_player")["player_id"]
    assert page.locator("[data-card='report'] a").count() == page.locator("[data-card='report'] a.nm-link").count(), "the cards are not links (design decision 7)"


def test_report_card_without_a_value(open_page):
    """4.16.9.1.1: a measure with no value reads why, with no rank and no dot for this Manager; the others' dots stay."""
    uid = without("trade_net", "redraft")
    assert uid, "a redraft Manager has made no trade"
    r = next(x for x in manager(uid, "redraft")["report"] if x["key"] == "trade_net")
    page = open_club(open_page, uid, "records", league="redraft")
    card = page.locator("[data-measure='trade_net']")
    assert card.locator("[data-mvalue]").inner_text() == "No trades" and card.locator(".mg-rank").count() == 0 and "is-none" in card.get_attribute("class")
    assert card.locator(".rc-dot").count() == len(r["values"]) == r["of"] < 12 and card.locator(".rc-dot.is-me").count() == 0
    assert card.locator(".rc-strip").get_attribute("aria-label") == f"Trade Net: no value for this Manager; {r['of']} other Managers shown"
    assert page.locator("[data-card='report'] .rc-card").count() == 9, "all nine cards in both leagues"
    assert "Trade Net" not in " ".join(texts(page, "#mg-records .rc-topl li")), "a measure without a value is in neither list"
    uid = without("playoff_wins", LEAGUE)
    assert uid, "a dynasty Manager has played no playoff game"
    page = open_club(open_page, uid, "records")
    assert page.locator("[data-measure='playoff_wins'] [data-mvalue]").inner_text() == "No playoff games" and page.locator("[data-measure='playoff_wins'] .mg-rank").count() == 0


def _tops(report: list[dict]) -> tuple[list[str], list[str]]:
    ranked = [r for r in report if r["rank"] is not None]
    share = lambda r: (r["rank"] - 1) / (r["of"] - 1) if r["of"] > 1 else 0.0
    pick = lambda rows: [r for i, r in enumerate(rows) if i < 3 or share(r) == share(rows[2])]
    best = pick(sorted((r for r in ranked if share(r) < 0.5), key=share))                # the upper half of the Managers ranked
    weak = pick(sorted((r for r in ranked if share(r) > 0.5), key=lambda r: -share(r)))  # the lower half
    return [r["key"] for r in best], [r["key"] for r in weak]


def test_best_and_weakest(open_page):
    """4.16.9.2: up to three best-ranked measures from the upper half and three worst-ranked from the lower half, every
    measure tied on the third included; a Manager ranked near the top of a measure is never "weakest" at it."""
    seen_four = False
    for uid in current_ids():
        best, weak = _tops(manager(uid)["report"])
        seen_four = seen_four or len(best) > 3 or len(weak) > 3
    assert seen_four, "a Manager with a tie on the third rank"
    for uid in [next(u for u in current_ids() if len(_tops(manager(u)["report"])[0]) > 3 or len(_tops(manager(u)["report"])[1]) > 3), current_ids()[5]]:
        best, weak = _tops(manager(uid)["report"])
        page = open_club(open_page, uid, "records")
        got = lambda card: page.eval_on_selector_all(f"[data-card='{card}'] li[data-top]", "els => els.map((e) => e.dataset.top)")
        assert sorted(got("best")) == sorted(best) and sorted(got("weakest")) == sorted(weak) and not set(got("best")) & set(got("weakest"))
    # the league's best Manager: one weak measure, and nothing ranked 3rd or better is called weak
    top = min(current_ids(), key=lambda u: sum(r["rank"] or 12 for r in manager(u)["report"]))
    best, weak = _tops(manager(top)["report"])
    by = {r["key"]: r for r in manager(top)["report"]}
    assert 1 <= len(weak) < 3 and all(by[k]["rank"] > by[k]["of"] / 2 for k in weak) and all(by[k]["rank"] <= 3 for k in best)
    page = open_club(open_page, top, "records")
    assert sorted(got("weakest")) == sorted(weak), "only the measures in the lower half"
    # nothing in a half: one line says so
    page = open_club(open_page, top, "records", edit=lambda body: [r.update(rank=1, tied=True) for m in body["managers"] if m["user_id"] == top for r in m["report"] if r["rank"]])
    assert texts(page, "[data-card='weakest'] li") == ["Nothing in the lower half of the league"] and page.locator("[data-card='weakest'] li[data-top]").count() == 0
    assert page.locator("[data-card='best']").evaluate("e => getComputedStyle(e).backgroundColor") == token(page, "heat-b1")
    assert page.locator("[data-card='weakest']").evaluate("e => getComputedStyle(e).backgroundColor") == token(page, "heat-w1")


def test_personal_records(open_page):
    """4.16.9.3: the eight records with their value, where it happened and the rank in league history."""
    uid = current_ids()[0]
    recs, who = manager(uid)["records"], name_of()
    page = open_club(open_page, uid, "records")
    order = ["high_score", "season_points", "win_streak", "biggest_win", "low_score", "biggest_loss", "closest_loss", "loss_streak"]
    cards = page.eval_on_selector_all("[data-card='personal'] [data-record]", """els => els.map((e) => [e.dataset.record, e.querySelector('.rc-k').textContent, e.querySelector('[data-rvalue]').textContent,
        e.querySelector('.rc-where').textContent, e.querySelector('.rc-hist').textContent])""")
    game = lambda r: f"Week {r['week']}, {r['season']}, against {who[r['opp']]}"
    streak = lambda r: f"Weeks {r['from']} to {r['to']}, {r['season']}"
    want = [["high_score", "High Score", f"{recs['high_score']['value']:.1f}", game(recs["high_score"])],
            ["season_points", "Best Season", f"{recs['season_points']['value']:,.1f}", f"Points for in {recs['season_points']['season']}"],
            ["win_streak", "Win Streak", str(recs["win_streak"]["value"]), streak(recs["win_streak"])],
            ["biggest_win", "Biggest Win", signed(recs["biggest_win"]["value"], 1), game(recs["biggest_win"])],
            ["low_score", "Low Score", f"{recs['low_score']['value']:.1f}", game(recs["low_score"])],
            ["biggest_loss", "Biggest Loss", signed(-abs(recs["biggest_loss"]["value"]), 1), game(recs["biggest_loss"])],
            ["closest_loss", "Closest Loss", f"{recs['closest_loss']['value']:.1f}", game(recs["closest_loss"])],
            ["loss_streak", "Losing Streak", str(recs["loss_streak"]["value"]), streak(recs["loss_streak"])]]
    assert [c[:4] for c in cards] == want and [c[4] for c in cards] == [f"{ordinal(recs[k]['rank'])} in league history" for k in order]
    season = str(read(f"{LEAGUE}.json")["season"])
    for key in order:
        el = page.locator(f"[data-card='personal'] [data-record='{key}']")
        r = recs[key]
        week = r.get("week") or r.get("from")
        is_link = el.evaluate("e => e.tagName") == "A"
        assert is_link == (r["season"] == season and bool(week)), key
        if is_link:
            assert f"week={week}" in el.get_attribute("href") and el.get_attribute("href").startswith("week.html?")


def test_league_records_held(open_page):
    """4.16.9.3.1: every Record Book list the Manager is first on, with its value and season; one line when none."""
    weekly = read(f"{LEAGUE}/records.json")["weekly"]
    labels = {"high_team": "Highest score", "low_team": "Lowest score", "blowout": "Biggest blowout", "closest": "Closest game", "high_loss": "Highest losing score", "low_win": "Lowest winning score",
              "high_matchup": "Highest combined", "low_matchup": "Lowest combined"}
    holds = lambda uid: [(cat, e) for cat, rows in weekly.items() for e in rows if e["rank"] == 1 and str(e["user"]) == uid]
    holder = next(u for u in current_ids() if holds(u))
    page = open_club(open_page, holder, "records")
    want = [f"{labels[cat]}: {e['value']:.2f} ({e['season']})" if cat == "closest" else f"{labels[cat]}: {e['value']:.1f} ({e['season']})" for cat, e in holds(holder)]
    assert texts(page, "[data-card='held'] li") == want and page.locator("[data-card='held'] .rc-heldh").inner_text() == "League Records Held"
    none = next(u for u in current_ids() if not holds(u))
    page = open_club(open_page, none, "records")
    assert page.locator("[data-card='held'] .rc-heldnone").inner_text() == "Holds no league record." and page.locator("[data-card='held'] li").count() == 0


def test_luck_card(open_page):
    """4.16.9.4: the all-play record, wins above pace, opponents' points against the league average and bench points,
    with one help tip on the heading."""
    uid = next(u for u in current_ids() if manager(u)["history"]["luck"]["wins_above_pace"] < 0)
    luck = manager(uid)["history"]["luck"]
    page = open_club(open_page, uid, "records")
    figs = dict(page.eval_on_selector_all("[data-card='luck'] .rc-luckf", "els => els.map((e) => [e.dataset.luck, [e.querySelector('dt').textContent, e.querySelector('dd').textContent]])"))
    ap = luck["all_play"]
    assert figs == {"all_play": ["All-Play Record", f"{ap['wins']}–{ap['losses']}"], "pace": ["Wins Above Pace", signed(luck["wins_above_pace"], 1)],
                    "opp": ["Opponents vs League", signed(luck["pa_vs_league"], 1)], "bench": ["Bench Points", f"{luck['bench_points']:,.1f}"]}
    assert page.locator("[data-luck='pace'] dd").evaluate("e => getComputedStyle(e).color") == token(page, "worse-1")
    assert page.locator("[data-card='luck'] [data-help]").count() == 1
    tip = page.locator("[data-card='luck'] .tx-tip").text_content()
    assert tip.startswith("All-play record:") and "Wins above pace:" in tip and "Opponents vs league:" in tip and "Bench points:" in tip
    assert page.locator("[data-card='luck'] .rc-luckf").count() == 4 and page.locator("[data-card='luck'] p").count() == 0, "no caption under a figure"


def test_former_manager_tabs(open_page):
    """4.16.8.4 and 4.16.9.5: a former Manager has the grid and WAR by Position, Personal Records, the league records
    held and Luck; no Best Lineup on Paper and no report card."""
    uid = max(former_ids(), key=lambda u: len(rows_of(u)))
    m = manager(uid)
    assert not m["current"] and m.get("lineup") is None and "report" not in m
    page = open_club(open_page, uid, "players")
    assert page.eval_on_selector_all("#mg-players [data-card]", "els => els.map((e) => e.dataset.card)") == ["bypos", "grid"]
    assert grid_ids(page) == default_order(rows_of(uid)) and "is-former" in page.locator("#mg-club").get_attribute("class")
    page.click("#mg-tabs a[data-mtab='records']")
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-records']", state="attached")
    assert page.eval_on_selector_all("#mg-records [data-card]", "els => els.map((e) => e.dataset.card)") == ["personal", "held", "luck"]
    assert page.locator("[data-card='personal'] [data-record]").count() == len(m["records"]) and page.locator(".rc-card[data-measure]").count() == 0
    assert page.locator("[data-card='luck'] .rc-luckf").count() == 4
