"""Players at /next/ (players-page 3.8 and children; next-players-a design.md).

Each test serves the league's real files, edited into one state where needed
(tests/layout/players_states.py), and checks what the page draws from them. Expected values are worked
out here from the same files. The three text fit tests (3.8.13, 3.8.13.1, 3.8.13.2) measure every piece
of drawn text with tests/layout/textfit.py.
"""

from __future__ import annotations

import pytest

from tests.layout.conftest import WIDTHS, engine_cases
from tests.layout.controls import LEAGUE
from tests.layout.players_states import LONG_PLAYER, awards, hub, hub_index, install_players, name_of, read
from tests.layout.textfit import assert_clear, assert_inside, assert_whole, measure

WIDE, PHONE = 1280, 390
AWARD_KEYS = ["mvp", "rookie", "comeback", "improved", "twelfth_man", "playoff", "moy"]


def open_players(open_page, query: str = "", width: int = WIDE, state: str = "now", league: str = LEAGUE, wide: bool = False, wait: str | None = None):
    page, _ = open_page(f"next/players.html?league={league}{query}", width)
    install_players(page, state, wide)
    if wait:
        page.wait_for_selector(wait, state="attached")
    return page


def texts(page, selector: str) -> list[str]:
    return [" ".join((t or "").split()) for t in page.locator(selector).all_text_contents()]


def current() -> str:
    return hub_index()["current"]


def season_awards(season: str | None = None, league: str = LEAGUE) -> dict:
    return awards(league)["seasons"][season or hub_index(league)["current"]]


def go(page, tab: str, wait: str):
    page.click(f"#px-tabs a[data-tab-link='{tab}']")
    page.wait_for_selector(wait, state="attached")
    page.wait_for_timeout(150)


# -- the page, its sub-tabs and the season --------------------------------------------------------------------------

def test_players_page(open_page):
    """3.8: the four views; on a phone each has its sub-tab, Awards open."""
    page = open_players(open_page, width=PHONE, wait=".aw-card")
    assert texts(page, "#px-tabs a.px-tab") == ["Awards", "Standings", "Charts", "Positions"]
    assert page.locator("#px-tabs a[aria-current='page']").inner_text() == "Awards"
    assert page.locator(".placeholder").count() == 0


def test_sub_tabs(open_page):
    """3.8.1: the open sub-tab is in the address and survives a reload."""
    page = open_players(open_page, width=PHONE, wait=".aw-card")
    go(page, "standings", ".ps-item")
    assert "tab=standings" in page.url
    page.reload()
    page.wait_for_selector(".ps-item")
    assert page.locator("#px-tabs a[aria-current='page']").inner_text() == "Standings"
    go(page, "positions", ".pp-card")
    assert "tab=positions" in page.url and page.locator("#px-hub").is_hidden()


def test_one_page_when_wide(open_page):
    """3.8.1.1: at 700 px and wider the three hub sections are one page under one sub-tab, Overview,
    beside Positions; on a phone a tab shows only its own section."""
    page = open_players(open_page, wait=".aw-card")
    page.wait_for_selector(".pc-svg")
    assert texts(page, "#px-tabs a.px-tab") == ["Overview", "Positions"]
    assert page.locator("#px-tabs a[aria-current='page']").inner_text() == "Overview"
    for sel in (".aw-card", ".ps-row", ".pc-svg"):
        assert page.locator(sel).first.is_visible(), sel
    go(page, "positions", ".pp-card")
    assert page.locator("#px-tabs a[aria-current='page']").inner_text() == "Positions" and page.locator("#px-hub").is_hidden()
    go(page, "awards", ".aw-card")
    assert "tab=" not in page.url and page.locator(".ps-row").first.is_visible()
    linked = open_players(open_page, "&tab=charts", wait=".pc-svg")          # a phone's link opens the same page when wide
    assert linked.locator("#px-tabs a[aria-current='page']").inner_text() == "Overview"
    phone = open_players(open_page, "&tab=standings", PHONE, wait=".ps-item")
    assert phone.locator("#px-standings").is_visible() and phone.locator("#px-awards").is_hidden() and phone.locator("#px-charts").is_hidden()


def test_season_picker(open_page):
    """3.8.2: opens on the season in progress; a picked season is in the address and drives the sections."""
    page = open_players(open_page, wait=".aw-card")
    sel = page.locator("select[data-filter='season']")
    assert sel.input_value() == current()
    assert sorted(sel.locator("option").all_text_contents()) == hub_index()["seasons"]
    page.select_option("select[data-filter='season']", "2024")
    page.wait_for_selector("body[data-players-ready*='-2024-']", state="attached")
    assert "season=2024" in page.url and "2024" in page.locator("#px-awards .px-h").first.inner_text()
    first = max(hub("2024")["players"], key=lambda p: p["war"])
    assert first["name"] in page.locator(".ps-row").first.inner_text()
    assert page.locator(".pk-col[data-list='season'] .pk-h").inner_text() == "2024"


def test_no_hub_data(open_page):
    """3.8.12: a league with no hub files gets the message and the link, and no empty cards."""
    page = open_players(open_page, state="nodata", wait="#px-empty .px-none")
    assert "not built yet" in page.locator("#px-empty").inner_text()
    assert page.locator("#px-empty a").get_attribute("href").startswith("../")
    assert page.locator(".aw-card, .ps-row, .pc-card, .pp-card").count() == 0 and page.locator("#px-tabs").is_hidden()


# -- Awards ---------------------------------------------------------------------------------------------------------

def test_award_race_cards(open_page):
    """3.8.3: one card for each race; the MVP card lists the file's five leaders in order."""
    page = open_players(open_page, wait=".aw-card")
    assert page.eval_on_selector_all(".aw-grid > .aw-card", "els => els.map((e) => e.dataset.award)") == AWARD_KEYS
    leaders = season_awards()["player"]["mvp"]["leaders"]
    names = name_of()
    rows = page.locator(".aw-card[data-award='mvp'] .aw-row")
    assert rows.count() == len(leaders) == 5
    for i, e in enumerate(leaders):
        text = rows.nth(i).inner_text()
        assert e["name"] in text and e["position"] in text and names[e["manager"]] in text and f"{e['score']:.2f}" in text, (i, text)


def test_lead_or_winner(open_page):
    """3.8.3.1: "Lead" while the season is in progress; "Winner" on the first Player once it is final."""
    page = open_players(open_page, wait=".aw-card")
    gap = season_awards()["player"]["mvp"]["gap"]
    assert page.locator(".aw-card[data-award='mvp'] .aw-lead").inner_text() == f"Lead {gap:.2f}"
    assert page.locator(".aw-win").count() == 0
    final = next(s for s, body in sorted(awards()["seasons"].items(), reverse=True) if body["status"] == "final")
    page = open_players(open_page, f"&season={final}", wait=".aw-card")
    assert page.locator(".aw-lead").count() == 0
    for key in ("mvp", "rookie", "twelfth_man"):
        card = page.locator(f".aw-card[data-award='{key}']")
        assert card.locator(".aw-row").first.locator(".aw-win").inner_text() == "Winner" and card.locator(".aw-win").count() == 1


def test_award_not_given(open_page):
    """3.8.3.2: an award with no leaders says so (the league's first stored season has no Comeback Player
    or Most Improved)."""
    first = min(s for s, body in awards()["seasons"].items() if not body["player"]["comeback"])
    page = open_players(open_page, f"&season={first}", wait=".aw-card")
    for key in ("comeback", "improved"):
        card = page.locator(f".aw-card[data-award='{key}']")
        assert card.locator(".aw-none").inner_text() == "Not given this season." and card.locator(".aw-row").count() == 0


def test_playoff_awards_card(open_page):
    """3.8.3.3: games to come show their week and no Player; a final game its Player, Manager and points."""
    page = open_players(open_page, wait=".aw-card")
    rows = page.locator(".aw-card[data-award='playoff'] .po-row")
    po = season_awards()["playoff"]
    assert rows.count() == len(po["semi_finals"]) + 1 == 3
    assert texts(page, ".aw-card[data-award='playoff'] .po-label") == ["Semi-Finals MVP, Game 1", "Semi-Finals MVP, Game 2", "Championship MVP"]
    if po["championship"]["status"] == "pending":
        assert page.locator(".po-row.is-pending").count() == 3 and page.locator(".po-row .nm").count() == 0
        assert f"Week {po['championship']['week']}" in rows.nth(2).inner_text()
    final = next(s for s, body in sorted(awards()["seasons"].items(), reverse=True) if body["playoff"]["championship"].get("id"))
    game = awards()["seasons"][final]["playoff"]["championship"]
    page = open_players(open_page, f"&season={final}", wait=".aw-card")
    text = page.locator(".aw-card[data-award='playoff'] .po-row").nth(2).inner_text()
    assert game["name"] in text and name_of()[game["manager"]] in text and f"{game['points']:.1f} points" in text


def test_manager_of_the_year_card(open_page):
    """3.8.3.4: five Managers by total with the record; the first row's four parts add up to its total."""
    page = open_players(open_page, wait=".aw-card")
    moy = season_awards()["manager_of_the_year"][:5]
    rows = page.locator(".aw-card[data-award='moy'] .my-row")
    assert rows.count() == 5
    for i, m in enumerate(moy):
        text = rows.nth(i).inner_text()
        assert name_of()[m["user"]] in text and f"{m['wins']}–{m['losses']}" in text and f"{m['total']:.2f}" in text
    parts = [float(t.replace("−", "-").replace("+", "")) for t in texts(page, ".my-row.is-first .my-part-v")]
    assert len(parts) == 4 and abs(sum(parts) - moy[0]["total"]) <= 0.02, parts
    assert page.locator(".my-row:not(.is-first) .my-parts").count() == 0


def test_awards_on_a_phone(open_page):
    """3.8.3.5: below 700 px one award card shows at a time, chosen from the picker."""
    page = open_players(open_page, width=PHONE, wait=".aw-card")
    assert page.locator(".aw-pick select option").count() == len(AWARD_KEYS)
    shown = lambda: page.eval_on_selector_all(".aw-grid > .aw-card", "els => els.filter((e) => e.getClientRects().length).map((e) => e.dataset.award)")
    assert shown() == ["mvp"]
    page.select_option(".aw-pick select", "twelfth_man")
    page.wait_for_timeout(150)
    assert shown() == ["twelfth_man"] and "award=twelfth_man" in page.url
    assert open_players(open_page, wait=".aw-card").locator(".aw-pick").is_hidden()


def test_all_fantasy_teams(open_page):
    """3.8.4: the three teams with slot, Player, Manager and WAR, or points for the rookies."""
    page = open_players(open_page, wait=".tm-card")
    a = season_awards()["player"]
    for key, rows, value in (("first", a["all_fantasy"]["first"], lambda e: f"{e['war']:.2f}"), ("second", a["all_fantasy"]["second"], lambda e: f"{e['war']:.2f}"),
                             ("rookie", a["all_rookie"], lambda e: f"{e['points']:.1f} pts")):
        drawn = page.locator(f".tm-card.is-{key} .tm-row")
        assert drawn.count() == len(rows)
        assert texts(page, f".tm-card.is-{key} .tm-slot") == [e["slot"] for e in rows]
        for i, e in enumerate(rows):
            text = drawn.nth(i).inner_text()
            assert e["name"] in text and value(e) in text and (name_of()[e["manager"]] if e["manager"] else "Free agent") in text, text
    assert texts(page, ".tm-h") == ["First Team", "Second Team", "All-Rookie Team"]


# -- Standings --------------------------------------------------------------------------------------------------------

def test_player_standings(open_page):
    """3.8.5: every column filled; the first row is the Player with the highest WAR."""
    page = open_players(open_page, wait=".ps-row")
    assert texts(page, ".ps-table thead th")[:5] == ["#Rank", "Player", "Manager", "G", "PPG"]
    assert page.locator(".ps-table thead th").count() == 9
    p = max(hub()["players"], key=lambda q: q["war"])
    cells = texts(page, ".ps-row:first-child > *")
    assert cells[0] == "1" and p["name"] in cells[1] and p["position"] in cells[1] and (p["team"] or "") in cells[1]
    assert cells[2] == name_of()[p["manager"]] and cells[3] == str(p["games"]) and cells[4] == f"{p['ppg']:.1f}"
    assert cells[5] == f"{p['war']:.2f}" and cells[6] == f"{p['mvp_score']:.2f}" and cells[7].replace("+", "") == f"{p['wpa']:.2f}"
    assert page.locator(".ps-row:first-child .ps-strip rect").count() == len(hub()["weeks"])
    above = sum(1 for q in hub()["players"] if q["war"] > 0)
    assert page.locator("#px-standings .px-sub").inner_text() == f"{len(hub()['players'])} Players, {above} above zero WAR"


def test_standings_filters(open_page):
    """3.8.5.1: position, Manager, roster state and name each narrow the list, ranked from 1."""
    page = open_players(open_page, wait=".ps-row")
    players = hub()["players"]
    uid = next(p["manager"] for p in players if p["manager"] and p["position"] == "RB")
    page.select_option("select[data-filter='pos']", "RB")
    page.select_option("select[data-filter='mgr']", uid)
    page.wait_for_timeout(150)
    want = [p for p in players if p["position"] == "RB" and p["manager"] == uid]
    assert page.locator(".ps-count").inner_text().startswith(f"{len(want)} ")
    rows = texts(page, ".ps-row")
    assert len(rows) == min(10, len(want)) and all("RB" in r and name_of()[uid] in r for r in rows) and rows[0].startswith("1 ")
    assert "pos=RB" in page.url and f"mgr={uid}" in page.url
    page.select_option("select[data-filter='pos']", "")
    page.select_option("select[data-filter='mgr']", "")
    page.click("[data-held='free']")
    page.wait_for_timeout(150)
    assert page.locator(".ps-count").inner_text().startswith(f"{sum(1 for p in players if not p['manager'])} ")
    assert all("Free agent" in r for r in texts(page, ".ps-row"))
    page.click("[data-held='all']")
    word = players[0]["name"].split()[-1].lower()
    page.fill("input[data-q]", word)
    page.wait_for_timeout(150)
    assert page.locator(".ps-count").inner_text().startswith(f"{sum(1 for p in players if word in p['name'].lower())} ")
    assert page.evaluate("document.activeElement.matches('input[data-q]')") and page.input_value("input[data-q]") == word


def test_standings_sorting(open_page):
    """3.8.5.2: a header sorts from the highest value down, and again reverses; the switch ranks by WPA."""
    page = open_players(open_page, wait=".ps-row")
    players = hub()["players"]
    page.click("button.ps-sort[data-sort='ppg']")
    page.wait_for_timeout(150)
    top = sorted((p for p in players if p["ppg"] is not None), key=lambda p: -p["ppg"])
    assert top[0]["name"] in page.locator(".ps-row").first.inner_text()
    assert page.locator("th.is-sort").get_attribute("aria-sort") == "descending" and "PPG" in page.locator("th.is-sort").inner_text()
    page.click("button.ps-sort[data-sort='ppg']")
    page.wait_for_timeout(150)
    assert page.locator("th.is-sort").get_attribute("aria-sort") == "ascending"
    assert page.locator(".ps-row").first.locator("td").nth(3).inner_text() == f"{top[-1]['ppg']:.1f}"
    page.click("[data-measure='wpa']")
    page.wait_for_timeout(150)
    best = max(players, key=lambda p: p["wpa"] or 0)
    assert best["name"] in page.locator(".ps-row").first.inner_text() and "measure=wpa" in page.url
    assert page.locator(".ps-table").get_attribute("data-bar") == "wpa" and page.locator(".ps-c-wpa .ps-bar").count() == 10


def test_show_more(open_page):
    """3.8.5.3: ten rows, then 25 more each time."""
    page = open_players(open_page, wait=".ps-row")
    assert page.locator(".ps-row").count() == 10
    page.click("[data-more]")
    page.wait_for_timeout(150)
    assert page.locator(".ps-row").count() == 35 and "rows=35" in page.url
    assert page.evaluate("document.activeElement.matches('[data-more]')")


def test_measures_explained(open_page):
    """3.8.5.4: WAR, MVP score and WPA each carry a "?" that explains the measure on focus and on tap."""
    page = open_players(open_page, wait=".ps-row")
    for key, word in (("war", "replacement"), ("mvp", "standard deviations"), ("wpa", "win probability")):
        btn = page.locator(f"th.ps-c-{key} button.tx-help")
        tip = page.locator(f"#px-tip-col-{key}")
        assert btn.get_attribute("aria-describedby") == f"px-tip-col-{key}" and btn.get_attribute("aria-label").startswith("About ") and tip.is_hidden()
        btn.focus()
        assert tip.is_visible() and word in tip.inner_text().lower()
        page.keyboard.press("Escape")
        assert tip.is_hidden()
    page.locator("th.ps-c-mvp button.tx-help").click()
    assert page.locator("#px-tip-col-mvp").is_visible()
    page.locator(".ps-count").click()
    assert page.locator("#px-tip-col-mvp").is_hidden()


def test_season_without_wpa(open_page):
    """3.8.5.5: a season with no stored WPA has no WPA column and no WPA switch."""
    season = next(s for s in hub_index()["seasons"] if not hub(s)["has_wpa"])
    page = open_players(open_page, f"&season={season}", wait=".ps-row")
    assert page.locator(".ps-c-wpa").count() == 0 and page.locator("[data-measure]").count() == 0
    assert page.locator(".ps-table thead th").count() == 8
    assert "WPA" not in page.locator("select[data-filter='sort']").inner_text()


def test_standings_on_a_phone(open_page):
    """3.8.5.6: two-line rows at least 48 px tall, the filters as pickers, no sideways scrolling."""
    page = open_players(open_page, "&tab=standings", 360, wait=".ps-item")
    assert page.locator(".ps-table").count() == 0 and page.locator(".ps-item").count() == 10
    assert min(page.eval_on_selector_all(".ps-item", "els => els.map((e) => e.getBoundingClientRect().height)")) >= 48
    p = max(hub()["players"], key=lambda q: q["war"])
    text = " ".join(page.locator(".ps-item").first.inner_text().split())
    assert text.startswith("1 ") and p["name"] in text and p["position"] in text and name_of()[p["manager"]] in text
    assert f"{p['ppg']:.1f} a game" in text and f"{p['war']:.2f} WAR" in text
    for key in ("pos", "mgr", "held", "sort"):
        assert page.locator(f"select[data-filter='{key}']").is_visible(), key
    assert page.locator(".ps-held").is_hidden()
    page.select_option("select[data-filter='sort']", "ppg")
    page.wait_for_timeout(150)
    assert "PPG" in page.locator(".ps-item").first.locator(".ps-unit").inner_text()
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


# -- Charts -----------------------------------------------------------------------------------------------------------

def by_position(season: str | None = None) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for p in hub(season)["players"]:
        out.setdefault(p["position"], []).append(p)
    return out


def test_value_by_rank(open_page):
    """3.8.6: one line a position, 36 Players at most, each position's leading WAR in the key."""
    page = open_players(open_page, wait="[data-chart='value'] svg")
    pos = by_position()
    lines = page.eval_on_selector_all("[data-chart='value'] polyline.pc-line", "els => els.map((e) => [e.dataset.pos, e.getAttribute('points').trim().split(/\\s+/).length])")
    assert {k for k, _ in lines} == set(pos) >= {"QB", "RB", "WR", "TE", "DEF"}
    assert all(n == min(36, len(pos[k])) for k, n in lines)
    key = texts(page, "[data-card='chart-value'] .pc-key li")
    assert all(f"{k} leader {max(p['war'] for p in pos[k]):.2f}" in key for k in pos)
    assert page.locator("[data-chart='value'] svg text.pc-name").count() == 0      # no words on the lines


def steady() -> list[dict]:
    return [p for p in hub()["players"] if sum(v is not None for v in p["weekly"]) >= 8 and p["ppg"] is not None and p["spread"] is not None]


def test_steady_or_streaky(open_page):
    """3.8.7: a dot for each Player with 8 or more weeks played, coloured by position."""
    page = open_players(open_page, wait="[data-chart='steady'] svg")
    dots = steady()
    assert page.locator("[data-chart='steady'] circle.pc-dot").count() == len(dots) > 50
    drawn = page.eval_on_selector_all("[data-chart='steady'] circle.pc-dot", "els => els.map((e) => [e.dataset.pid, [...e.classList].find((c) => c.startsWith('pos-'))])")
    want = {p["id"]: f"pos-{p['position'].lower()}" for p in dots}
    assert all(want[pid] == cls for pid, cls in drawn)
    assert 1 <= page.locator("[data-chart='steady'] text.pc-name").count() <= 5


def test_dots_name_their_player(open_page):
    """3.8.7.1: a dot gives its Player's name, points per game and spread on tap, and by the arrow keys
    once the chart has focus."""
    page = open_players(open_page, wait="[data-chart='steady'] svg")
    read = page.locator("[data-read='steady']")
    assert read.inner_text() == "Pick a dot to see the Player."
    p = max(steady(), key=lambda q: q["ppg"])
    page.locator(f"[data-chart='steady'] circle.pc-dot[data-pid='{p['id']}']").click(force=True)
    assert read.inner_text() == f"{p['name']}, {p['position']}: {p['ppg']:.1f} a game, spread {p['spread']:.2f}"
    assert page.locator("[data-chart='steady'] circle.pc-dot.is-on").count() == 1
    page.locator("[data-chart='steady'] svg").focus()
    page.keyboard.press("Home")
    low = min(steady(), key=lambda q: (q["ppg"], q["id"]))
    assert read.inner_text().startswith(f"{low['name']}, ")
    page.keyboard.press("ArrowRight")
    assert not read.inner_text().startswith(f"{low['name']}, {low['position']}: {low['ppg']:.1f} a game, spread {low['spread']:.2f}") or len(steady()) == 1


def test_usual_spread_line(open_page):
    """3.8.7.2: the least-squares line of spread on points per game across the dots, named in the key,
    with the area above it labelled streakier and the area below it steadier."""
    page = open_players(open_page, wait="[data-chart='steady'] svg")
    dots = steady()
    n = len(dots)
    mx, my = sum(p["ppg"] for p in dots) / n, sum(p["spread"] for p in dots) / n
    b = sum((p["ppg"] - mx) * (p["spread"] - my) for p in dots) / sum((p["ppg"] - mx) ** 2 for p in dots)
    line = page.locator("[data-chart='steady'] line.pc-usual")
    assert line.count() == 1
    assert abs(float(line.get_attribute("data-b")) - b) < 0.001 and abs(float(line.get_attribute("data-a")) - (my - b * mx)) < 0.001
    assert "Usual spread for that scoring" in texts(page, "[data-card='chart-steady'] .pc-key li")
    zones = page.eval_on_selector_all("[data-chart='steady'] text.pc-zone", "els => els.map((e) => [e.textContent, e.getBoundingClientRect().top])")
    assert [t for t, _ in zones] == ["Streakier than usual", "Steadier than usual"] and zones[0][1] < zones[1][1]
    assert "spread of weekly points" in page.locator("[data-card='chart-steady'] .pc-axis-y").inner_text()


COVERED = """() => { const svg = document.querySelector('[data-chart="steady"] svg');
  const dots = [...svg.querySelectorAll('circle.pc-dot')].map((c) => c.getBoundingClientRect());
  return [...svg.querySelectorAll('text.pc-name')].map((t) => { const b = t.getBoundingClientRect();
    return [t.textContent, dots.filter((d) => d.left < b.right && b.left < d.right && d.top < b.bottom && b.top < d.bottom).length]; }); }"""


@pytest.mark.parametrize("width", [390, 768, 1000, 1280])
def test_names_avoid_dots(open_page, width):
    """3.8.7.3: a written name covers one dot at most, and never its own."""
    page = open_players(open_page, "&tab=charts", width, wait="[data-chart='steady'] svg")
    page.wait_for_timeout(300)
    names = page.evaluate(COVERED)
    assert all(n <= 1 for _, n in names), names


def test_pickup_rows_aligned(open_page):
    """3.8.8.1: side by side, each pickup row is as tall as the row beside it and starts level with it,
    with real names and with the longest."""
    for state, wide in (("now", False), ("longest", True)):
        page = open_players(open_page, state=state, wide=wide, wait=".pk-row")
        boxes = page.evaluate("""() => ['season', 'all'].map((k) => [...document.querySelectorAll(`.pk-col[data-list="${k}"] .pk-row`)].map((r) => { const b = r.getBoundingClientRect(); return [b.top, b.height]; }))""")
        assert len(boxes[0]) == len(boxes[1]) == 5
        for (t1, h1), (t2, h2) in zip(*boxes):
            assert abs(t1 - t2) <= 0.5 and abs(h1 - h2) <= 0.5, (state, boxes)


def test_top_pickups(open_page):
    """3.8.8: the season's five and the five of all seasons, highest WAR first, with Manager, week, season and bid."""
    page = open_players(open_page, wait=".pk-row")
    pk = hub_index()["pickups"]
    for key, rows in (("season", pk["by_season"][current()]), ("all", pk["all_time"])):
        drawn = page.locator(f".pk-col[data-list='{key}'] .pk-row")
        assert drawn.count() == len(rows) == 5
        wars = [float(t) for t in texts(page, f".pk-col[data-list='{key}'] .aw-v")]
        assert wars == sorted(wars, reverse=True) == [r["war"] for r in rows]
        for i, r in enumerate(rows):
            text = " ".join(drawn.nth(i).inner_text().split())
            assert name_of()[r["manager"]] in text and f"Week {r['week']}, {r['season']}" in text and r["position"] in text, text
            assert (f"${r['bid']} bid" in text) or "Free agent" in text
            assert r["name"] in text or r["name"].split()[-1] in text        # a long name may show in its short form
    assert all(r["season"] == current() for r in pk["by_season"][current()])


def test_age_curves(open_page):
    """3.8.9: one line for each of QB, RB, WR and TE through the ages in the hub index, in points per game,
    with the seasons it is drawn from in the title."""
    page = open_players(open_page, wait="[data-chart='ages'] svg")
    curves = hub_index()["age_curves"]
    lines = dict(page.eval_on_selector_all("[data-chart='ages'] polyline.pc-line", "els => els.map((e) => [e.dataset.pos, e.getAttribute('points').trim().split(/\\s+/).length])"))
    assert lines == {k: len(v) for k, v in curves.items()} and set(lines) == {"QB", "RB", "WR", "TE"}
    assert page.locator("[data-chart='ages'] circle.pc-pt").count() == sum(len(v) for v in curves.values())
    rules = hub_index()["curve_rules"]
    assert f"Age Curves, {rules['from']} to {rules['to']}" in page.locator("[data-card='chart-ages'] .px-h").inner_text()
    assert all(v[0]["n"] == 0 and len(v) >= 8 and all(p["ppg"] > 0 for p in v) for v in curves.values())
    rb = curves["RB"][-1]
    tips = page.eval_on_selector_all("[data-chart='ages'] circle.pc-pt title", "els => els.map((e) => e.textContent)")
    tip = next(t for t in tips if t.startswith(f"RB, age {rb['age']}: "))
    assert tip.endswith(f" a game, from {rb['n']} Players") and abs(float(tip.split(": ")[1].split(" ")[0]) - rb["ppg"]) <= 0.051
    assert page.locator("[data-chart='ages'] text.pc-tick", has_text="0").count() >= 1      # the axis starts at 0
    assert "points per game" in page.locator("[data-card='chart-ages'] .pc-axis-y").inner_text()


# -- Positions --------------------------------------------------------------------------------------------------------

def positions_file() -> dict:
    return read(f"{LEAGUE}/positions/{current()}.json")


def test_positions_charts(open_page):
    """3.8.10: a chart for each position, a row for each Manager, a dot for each of his Players and the
    replacement line."""
    page = open_players(open_page, "&tab=positions", wait=".pp-card .pp-dot")
    file = positions_file()
    assert set(page.eval_on_selector_all(".pp-card", "els => els.map((e) => e.dataset.pos)")) == set(file["positions"])
    for pos, info in file["positions"].items():
        card = page.locator(f".pp-card[data-pos='{pos}']")
        assert card.locator(".pp-row:not(.is-axis)").count() == len(file["teams"])
        assert card.locator(".pp-repl").count() == len(file["teams"])
        assert card.locator(".pp-dot").count() == sum(1 for t in file["teams"] for p in t["players"] if p["position"] == pos and p["ppg"] is not None)
        assert f"Replacement {info['replacement']:.2f}" in card.locator(".pp-key").inner_text()
    best = max((p for t in file["teams"] for p in t["players"] if p["position"] == "RB"), key=lambda p: p["ppg"])
    first = page.locator(".pp-card[data-pos='RB'] .pp-row:not(.is-axis)").first.inner_text()
    assert best["name"] in first and f"{best['ppg']:.1f}" in first
    # dots that share a spot are spread into lanes, so none hides another (3.1.9)
    hidden = page.evaluate("""() => { const out = []; for (const t of document.querySelectorAll('.pp-track')) { const r = [...t.querySelectorAll('.pp-dot')].map((d) => d.getBoundingClientRect());
      for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) if (Math.hypot(r[i].x - r[j].x, r[i].y - r[j].y) < 6) out.push(i + '-' + j); } return out; }""")
    assert not hidden, hidden


def test_position_dot_note(open_page):
    """3.8.10.1: a dot gives its Player's name, points per game and, where stored, status and taxi squad."""
    page = open_players(open_page, "&tab=positions", wait=".pp-card .pp-dot")
    file = positions_file()
    team, p = next((t, p) for t in file["teams"] for p in t["players"] if p["position"] == "QB" and p["status"])
    read_line = page.locator(".pp-card[data-pos='QB'] .pc-read")
    assert read_line.inner_text() == "Pick a dot to see the Player."
    page.locator(f".pp-card[data-pos='QB'] .pp-dot[data-pid='{p['id']}']").click(force=True)
    text = read_line.inner_text()
    assert text.startswith(f"{p['name']}, {name_of()[str(team['owner_id'])]}: {p['ppg']:.1f} a game") and p["status"] in text
    assert page.locator(".pp-stepbtn").count() == 0
    # from the keyboard: a Manager's row takes focus and names his best Player; left steps down, right back up
    row = next(r for r in rows_of(file, "QB") if len(r[1]) >= 2)
    mgr, (best, second) = name_of()[str(row[0]["owner_id"])], row[1][:2]
    track = page.locator(f".pp-card[data-pos='QB'] .pp-row[data-uid='{row[0]['owner_id']}'] .pp-track")
    assert f"{mgr}: {len(row[1])} Players" in track.get_attribute("aria-label")
    track.focus()
    assert read_line.inner_text().startswith(f"{best['name']}, {mgr}: {best['ppg']:.1f} a game")
    page.keyboard.press("ArrowLeft")
    assert read_line.inner_text().startswith(f"{second['name']}, {mgr}: {second['ppg']:.1f} a game")
    assert page.locator(".pp-card[data-pos='QB'] .pp-dot.is-on").count() == 1
    page.keyboard.press("ArrowRight")
    assert read_line.inner_text().startswith(f"{best['name']}, ")


def rows_of(file: dict, pos: str) -> list[tuple[dict, list[dict]]]:
    return [(t, sorted((p for p in t["players"] if p["position"] == pos and p["ppg"] is not None), key=lambda p: -p["ppg"])) for t in file["teams"]]


def test_hurt_players_cross(open_page):
    """3.8.10.2: an injured Player's dot is the red cross; every other dot is a plain dot."""
    page = open_players(open_page, "&tab=positions", wait=".pp-card .pp-dot")
    hurt = {p["id"] for t in positions_file()["teams"] for p in t["players"] if p["injured"] and p["ppg"] is not None}
    assert hurt and set(page.eval_on_selector_all(".pp-dot:has(svg.pp-cross)", "els => els.map((e) => e.dataset.pid)")) == hurt
    assert page.locator(".pp-dot svg").count() == page.locator(".pp-dot.is-hurt").count()
    colour = page.locator(".pp-dot.is-hurt").first.evaluate("e => [getComputedStyle(e).color, getComputedStyle(document.documentElement).getPropertyValue('--worse-2').trim()]")
    assert colour[0] and colour[1]


# -- text fit (3.8.13) --------------------------------------------------------------------------------------------------

FIT_STATES = (("now", False), ("longest", True))     # stored data and font; the longest values with the Linux runner's wider font
FIT_CASES = [(e, w, s, wide) for e, w in engine_cases() for s, wide in FIT_STATES]
_FOUND: dict[tuple, list[tuple[str, dict]]] = {}


def _fit_findings(open_page, engine: str, width: int, state: str, wide: bool) -> list[tuple[str, dict]]:
    """Every view of the page measured once for a case: each sub-tab, each award on a phone, and an
    earlier final season's awards and standings. Kept for the case's other two tests."""
    key = (engine, width, state, wide)
    if key in _FOUND:
        return _FOUND[key]
    page = open_players(open_page, "", width, state, wide=wide, wait=".aw-card")
    found = []
    note = lambda view: f"{view}, {state} at {width} px in {engine}{' with the wide font' if wide else ''}"
    if width < 700:
        for award in AWARD_KEYS:
            page.select_option(".aw-pick select", award)
            page.wait_for_timeout(120)
            found.append((note(f"Awards ({award})"), measure(page)))
        go(page, "standings", ".ps-item")
        found.append((note("Standings"), measure(page)))
        go(page, "charts", "[data-chart='steady'] svg")
        found.append((note("Charts"), measure(page)))
    else:
        page.wait_for_selector("[data-chart='steady'] svg", state="attached")
        page.click("[data-more]")
        page.wait_for_timeout(200)
        found.append((note("Awards, Standings and Charts"), measure(page)))
    go(page, "positions", ".pp-card .pp-dot")
    found.append((note("Positions"), measure(page)))
    first = min(hub_index()["seasons"])
    go(page, "awards", ".aw-card")
    page.select_option("select[data-filter='season']", first)
    page.wait_for_selector(f"body[data-players-ready*='-{first}-']", state="attached")
    page.wait_for_timeout(250)
    found.append((note(f"Awards, {first}"), measure(page)))
    _FOUND[key] = found
    return found


@pytest.mark.parametrize("engine,width,state,wide", FIT_CASES, indirect=["engine"])
def test_text_inside_its_card(open_page, engine, width, state, wide):
    """3.8.13: at every standard width, with the longest stored names and widest numbers in every slot and
    with the wider font, no drawn text reaches past its card."""
    for where, found in _fit_findings(open_page, engine, width, state, wide):
        assert_inside(found, where)


@pytest.mark.parametrize("engine,width,state,wide", FIT_CASES, indirect=["engine"])
def test_text_clear_of_other_text(open_page, engine, width, state, wide):
    """3.8.13.1: no two texts share more than 0.5 px by 0.5 px, chart labels included."""
    for where, found in _fit_findings(open_page, engine, width, state, wide):
        assert_clear(found, where)
        assert found["over"] == 0, f"{found['over']} texts marked data-fit=\"over\", {where}: list each in notes.md with its reason"


@pytest.mark.parametrize("engine,width,state,wide", FIT_CASES, indirect=["engine"])
def test_text_shown_whole(open_page, engine, width, state, wide):
    """3.8.13.2: no ellipsis, no clipping; a long name shortens and keeps its full form in the tooltip."""
    for where, found in _fit_findings(open_page, engine, width, state, wide):
        assert_whole(found, where)


def test_long_name_shortens_whole(open_page):
    """3.8.13.2 (scenario): a name too long for its row at 360 px shows its short form whole, with the full
    name in the tooltip."""
    page = open_players(open_page, "&tab=standings", 360, "longest", wait=".ps-item")
    names = page.eval_on_selector_all(".ps-item .nm", "els => els.map((e) => [e.textContent, e.title, e.scrollWidth - e.clientWidth])")
    assert names and all(text in (LONG_PLAYER, "M. Valdes-Scantling", "Commanders", "Washington Commanders") for text, _, _ in names)
    assert all(title in (LONG_PLAYER, "Washington Commanders") for text, title, _ in names if text != title and title)
    assert all(over <= 1 for _, _, over in names)


FAULTS = {
    "inside": '<div data-card="a" style="width:120px"><span style="white-space:nowrap">A name far too long for its card</span></div>',
    "overlap": '<div data-card="a" style="position:relative;width:300px;height:40px"><span style="position:absolute;left:0">First words</span><span style="position:absolute;left:30px">Second words</span></div>',
    "cut": '<div data-card="a" style="width:300px"><div style="width:90px;overflow:hidden;white-space:nowrap">A name cut off by its box</div></div>',
}


def test_textfit_catches_faults(browser):
    """The check is checked (next-players-a task 3.2): a page with each fault planted fails its own
    assertion, and a clean page passes all three."""
    page = browser.new_page(viewport={"width": 600, "height": 400})
    try:
        for kind, body in FAULTS.items():
            page.set_content(f'<main id="main" style="font: 16px sans-serif">{body}</main>')
            found = measure(page)
            assert found[kind], f"the {kind} fault was not caught: {found}"
            for check in (assert_inside, assert_clear, assert_whole):
                name = {"assert_inside": "inside", "assert_clear": "overlap", "assert_whole": "cut"}[check.__name__]
                if name == kind:
                    with pytest.raises(AssertionError):
                        check(found, "a planted fault")
        page.set_content('<main id="main" style="font: 16px sans-serif"><div data-card="a" style="width:300px"><span>Fits</span> <span>its card</span></div></main>')
        found = measure(page)
        assert found["count"] == 2 and not (found["inside"] or found["overlap"] or found["cut"]), found
        # a closed <details> is measured by its summary alone; opened, its content is measured (and its fault caught)
        closed = '<div data-card="a" style="width:120px"><details{}><summary>Row</summary><span style="white-space:nowrap">Text far too wide for a card this narrow</span></details></div>'
        page.set_content(f'<main id="main" style="font: 16px sans-serif">{closed.format("")}</main>')
        found = measure(page)
        assert found["count"] == 1 and not found["inside"], found
        page.set_content(f'<main id="main" style="font: 16px sans-serif">{closed.format(" open")}</main>')
        assert measure(page)["inside"]
    finally:
        page.close()
