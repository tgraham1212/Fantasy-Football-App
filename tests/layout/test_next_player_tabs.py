"""The Player profile's League Journey, Against Managers and Compare tabs (player-profile 3.9.14 to 3.9.16.8,
3.9.10.1 to 3.9.10.3; next-players-c design.md; board R13-ProfileTabs).

Each test serves the league's real profile files (tests/layout/player_states.py) and checks what the page
draws against values worked out here from the same files. No test lets the page reach Sleeper's image server.
"""

from __future__ import annotations

import re

import pytest

from tests.layout.controls import LEAGUE
from tests.layout.player_states import few_games, id_of, names, never_rostered, never_started, profile, retired, with_journey
from tests.layout.players_states import hub_index, name_of
from tests.layout.test_next_player import PHONE, WIDE, open_player, texts

GIBBS = "9221"                       # Jahmyr Gibbs: the Player of board R13-ProfileTabs
FLEX = ("RB", "WR", "TE")
ROSTER_KINDS = {"opening", "takeover", "joined", "left"}


def current() -> str:
    return hub_index()["current"]


def squash(text: str) -> str:
    return " ".join((text or "").split())


def rows_of(page, selector: str) -> list[str]:
    return [squash(t) for t in page.locator(selector).all_inner_texts()]


# -- League Journey (3.9.14) -------------------------------------------------------------------------------------------------

def test_league_journey(open_page):
    """3.9.14: every event of his file, oldest first, under a heading for each season, with its kind and Managers."""
    body = profile(GIBBS)
    page = open_player(open_page, GIBBS, "&tab=journey")
    assert page.locator("#pf-tabs a[aria-current='page']").inner_text() == "League Journey" and page.locator("#pf-season").is_hidden()
    kinds = page.eval_on_selector_all("[data-jevent]", "els => els.map((e) => e.dataset.jevent)")
    assert kinds == [e["k"] for e in body["journey"]] and kinds[:3] == ["pick", "pick", "draft"]
    seasons = [e["s"] for e in body["journey"]]
    assert texts(page, ".pj-year") == sorted(set(seasons)) == list(dict.fromkeys(seasons))               # one heading a season, oldest first
    counts = page.eval_on_selector_all(".pj-season", "els => els.map((s) => [s.dataset.jseason, s.querySelectorAll('[data-jevent]').length])")
    assert counts == [[s, seasons.count(s)] for s in dict.fromkeys(seasons)]
    who = name_of()
    lines = rows_of(page, "[data-jevent]")
    for event, line in zip(body["journey"], lines):
        if event.get("m"):
            assert who[event["m"]] in line, (event, line)
    draft = next(l for e, l in zip(body["journey"], lines) if e["k"] == "draft")
    assert "2023 draft" in draft and "Drafted 1.01 by" in draft and "ADP rank 1" in draft and "graded a Hit" in draft
    pick = lines[1]
    assert pick.startswith("Nov 2022") and "Pick acquired:" in pick and "2023 1st-round pick" in pick


def test_journey_links(open_page):
    """3.9.14.1: a trade opens that trade on History, a draft pick that season's draft, a title that season."""
    body = profile(GIBBS)
    page = open_player(open_page, GIBBS, "&tab=journey")
    links = page.eval_on_selector_all("[data-jevent]", "els => els.map((e) => { const a = e.querySelector('a[data-jlink]'); return a ? [e.dataset.jevent, a.getAttribute('href')] : [e.dataset.jevent, null]; })")
    for event, (kind, href) in zip(body["journey"], links):
        if kind in ("pick", "trade"):
            assert "history.html?" in href and "tab=trades" in href and f"trade={event['tx']}" in href and f"league={LEAGUE}" in href
        elif kind == "draft":
            assert "history.html?" in href and "tab=drafts" in href and f"draft={event['s']}" in href
        elif kind == "title":
            assert href.startswith("season.html") and (f"season={event['s']}" in href or event["s"] == current())
        else:
            assert href is None
    trade = with_journey(lambda e: e["k"] == "trade" and e.get("from"))
    event = next(e for e in profile(trade)["journey"] if e["k"] == "trade" and e.get("from"))
    page = open_player(open_page, trade, "&tab=journey")
    page.locator("[data-jevent='trade'] a[data-jlink]").first.click()
    page.wait_for_url(re.compile(r"history\.html.*trade="))
    page.wait_for_load_state("networkidle")
    first = next(e for e in profile(trade)["journey"] if e["k"] == "trade")
    assert f"trade={first['tx']}" in page.url and page.locator("#main .placeholder").count() == 0
    assert event["tx"]


def test_journey_claim_bid(open_page):
    """3.9.14.2: a waiver claim shows the winning bid and how many other Managers bid."""
    for others, words in ((2, "2 other Managers bid"), (1, "1 other Manager bid"), (0, "no other bids")):
        pid = with_journey(lambda e, n=others: e["k"] == "claim" and e.get("others", 0) == n and e.get("bid", 0) > 0, "redraft")
        event = next(e for e in profile(pid, "redraft")["journey"] if e["k"] == "claim" and e.get("others", 0) == others and e.get("bid", 0) > 0)
        page = open_player(open_page, pid, "&tab=journey", league="redraft")
        lines = rows_of(page, "[data-jevent='claim']")
        assert any(f"for ${event['bid']}" in line and words in line and name_of("redraft")[event["m"]] in line for line in lines), (pid, lines)


def test_journey_honours(open_page):
    """3.9.14.3: an award, an All-League place and a title each carry the medal of that honour and its name in words."""
    body = profile(GIBBS)
    page = open_player(open_page, GIBBS, "&tab=journey")
    found = page.eval_on_selector_all("[data-jevent='award'], [data-jevent='title']", "els => els.map((e) => [e.dataset.jevent, (e.querySelector('svg.medal') || {dataset: {}}).dataset.medal || null, e.querySelector('.pj-words').innerText.trim()])")
    honours = [e for e in body["journey"] if e["k"] in ("award", "title")]
    words = {"first_team": "First Team", "second_team": "Second Team", "all_rookie": "All-Rookie Team", "championship_mvp": "Championship MVP"}
    assert len(found) == len(honours) >= 5
    for event, (kind, medal, text) in zip(honours, found):
        if kind == "title":
            assert medal == "champion" and text.startswith("Champion: on the title roster of") and name_of()[event["m"]] in text
        else:
            assert medal == event["h"] and text == words[event["h"]]
    assert ["2025", "first_team", "First Team"] in [[e["s"], m, t] for e, (_, m, t) in zip(honours, found)]
    ids = page.eval_on_selector_all("#main [id]", "els => els.map((e) => e.id)")
    assert len(ids) == len(set(ids))                                             # the medals' gradients keep their own ids


def test_journey_unrecorded_change(open_page):
    """3.9.14.4: a change the stored records do not explain is a line that names the roster and says so; a roster
    taken over names both Managers."""
    opening = with_journey(lambda e: e["k"] == "opening")
    page = open_player(open_page, opening, "&tab=journey")
    first = rows_of(page, "[data-jevent]")[0]
    event = profile(opening)["journey"][0]
    assert event["k"] == "opening" and "On the opening roster of" in first and name_of()[event["m"]] in first and "no record of the move is stored" in first
    assert first.startswith("Start of 2022") and page.locator("[data-jevent='opening'] a:not(.mg-link)").count() == 0      # no link to a move; the Manager's name links to the club page
    takeover = with_journey(lambda e: e["k"] == "takeover")
    event = next(e for e in profile(takeover)["journey"] if e["k"] == "takeover")
    page = open_player(open_page, takeover, "&tab=journey")
    line = rows_of(page, "[data-jevent='takeover']")[0]
    assert "Roster taken over by" in line and name_of()[event["m"]] in line and name_of()[event["from"]] in line and "no record" not in line
    group = page.locator(f"[data-jseason='{event['s']}'] [data-jevent]").first
    assert group.get_attribute("data-jevent") == "takeover"                       # it opens the new season


def test_journey_without_events(open_page):
    """3.9.14.5: a Player no roster has held gets one line and no season heading."""
    page = open_player(open_page, never_rostered(), "&tab=journey")
    assert "No roster in this league has held this Player." in page.locator("[data-journey-none]").inner_text()
    assert page.locator(".pj-season").count() == 0 and page.locator("[data-jevent]").count() == 0


def test_journey_on_a_phone(open_page):
    """3.9.10.1: below 700 px each event is a block with its date above its text, in one column."""
    pid = with_journey(lambda e: e["k"] == "trade")
    page = open_player(open_page, pid, "&tab=journey", width=360)
    boxes = page.eval_on_selector_all("[data-jevent]", """els => els.map((e) => { const b = (s) => e.querySelector(s).getBoundingClientRect();
        const w = b('.pj-when'), t = b('.pj-text'), a = e.querySelector('a[data-jlink]');
        return [w.bottom, t.top, t.left, a ? a.getBoundingClientRect().top : null, t.bottom, a ? a.getBoundingClientRect().height : null]; })""")
    assert boxes
    for when_bottom, text_top, text_left, link_top, text_bottom, link_height in boxes:
        assert when_bottom <= text_top + 0.5
        if link_top is not None:
            assert link_top >= text_bottom - 0.5 and link_height >= 48
    assert len({round(b[2]) for b in boxes}) == 1                                 # one column
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")


# -- Against Managers (3.9.15) -------------------------------------------------------------------------------------------------

def record_rows(pid: str, league: str = LEAGUE) -> list[dict]:
    out = []
    for r in profile(pid, league)["against"]:
        points = sum(g["pts"] for g in r["games"])
        wins = sum(g["res"] == "W" for g in r["games"])
        losses = sum(g["res"] == "L" for g in r["games"])
        out.append({"m": r["m"], "name": name_of(league)[r["m"]], "starts": len(r["games"]), "points": points, "ppg": points / len(r["games"]), "usual": r["usual"],
                    "record": f"{wins}–{losses}", "games": r["games"]})
    return sorted(out, key=lambda r: (-r["points"], -r["starts"], r["name"].lower()))


def drawn(page) -> list[dict]:
    return page.eval_on_selector_all("tr[data-against]", """els => els.map((e) => { const v = (k) => e.querySelector(`[data-a="${k}"]`).innerText.trim().split('\\n')[0];
        return { m: e.dataset.against, starts: v('starts'), points: v('points'), ppg: v('ppg'), usual: v('usual'), record: v('record'), bar: e.querySelector('.pa-bar > span').getBoundingClientRect().width }; })""")


def test_against_managers(open_page):
    """3.9.15: one row for each Manager he started against, over every season, ordered by points, with starts, points
    and a bar, points per game, the difference from his usual game and his team's record."""
    want = record_rows(GIBBS)
    page = open_player(open_page, GIBBS, "&tab=against")
    got = drawn(page)
    assert [r["m"] for r in got] == [r["m"] for r in want] and len(got) >= 10
    for g, w in zip(got, want):
        assert int(g["starts"]) == w["starts"] and float(g["points"]) == pytest.approx(w["points"], abs=0.051) and float(g["ppg"]) == pytest.approx(w["ppg"], abs=0.051)
        assert float(g["usual"].replace("−", "-").replace("+", "")) == pytest.approx(w["usual"], abs=0.051) and g["record"] == w["record"]
    assert got[0]["bar"] == max(r["bar"] for r in got) and [r["bar"] for r in got] == sorted((r["bar"] for r in got), reverse=True)
    lead = squash(page.locator(".pa-lead").inner_text())
    assert f"Starts: {sum(r['starts'] for r in want)}." in lead and f"Managers faced: {len(want)}." in lead and "Meaningful Games" in lead
    assert page.locator("th[aria-sort='descending']").inner_text().strip().startswith("POINTS") or page.locator("th[aria-sort='descending'] button").get_attribute("data-asort") == "points"
    assert page.locator("#pf-season").is_hidden()


def test_against_sort(open_page):
    """3.9.15.1: picking a heading orders the rows by that column, highest first, and marks the heading; the order
    is kept in the address."""
    want = record_rows(GIBBS)
    page = open_player(open_page, GIBBS, "&tab=against")
    page.click("button[data-asort='ppg']")
    assert [r["m"] for r in drawn(page)][:5] == [r["m"] for r in sorted(want, key=lambda r: -r["ppg"])][:5]
    assert page.locator("th[aria-sort='descending'] button").get_attribute("data-asort") == "ppg" and page.locator("th[aria-sort='none']").count() == 5
    assert "sort=ppg" in page.url
    page.reload()
    page.wait_for_selector("tr[data-against]")
    assert page.locator("th[aria-sort='descending'] button").get_attribute("data-asort") == "ppg"
    page.click("button[data-asort='starts']")
    starts = [int(r["starts"]) for r in drawn(page)]
    assert starts == sorted(starts, reverse=True) and "sort=starts" in page.url
    page.click("button[data-asort='manager']")
    assert [r["m"] for r in drawn(page)] == [r["m"] for r in sorted(want, key=lambda r: r["name"].lower())]
    assert page.locator("th[aria-sort='ascending'] button").get_attribute("data-asort") == "manager"
    page.click("button[data-asort='points']")
    assert "sort=" not in page.url and [r["m"] for r in drawn(page)] == [r["m"] for r in want]
    assert page.evaluate("document.activeElement.dataset.asort") == "points"       # the focus stays on the heading that was picked


def test_against_games(open_page):
    """3.9.15.2: a row opens to list its games, newest first, and their points add up to the row's points."""
    want = record_rows(GIBBS)
    most = max(want, key=lambda r: r["starts"])
    page = open_player(open_page, GIBBS, "&tab=against")
    button = page.locator(f"button[data-arow='{most['m']}']")
    games = page.locator(f"[id='pa-g-{most['m']}']")
    assert button.get_attribute("aria-expanded") == "false" and games.is_hidden()
    button.click()
    assert page.locator(f"button[data-arow='{most['m']}']").get_attribute("aria-expanded") == "true" and games.is_visible()
    lines = rows_of(page, f"[id='pa-g-{most['m']}'] .pa-game")
    assert len(lines) == most["starts"] == 7
    order = [(g["s"], g["w"]) for g in most["games"]]
    assert order == sorted(order, reverse=True) and all(line.startswith(f"{s}, Week {w}") for line, (s, w) in zip(lines, order))
    shown = page.eval_on_selector_all(f"[id='pa-g-{most['m']}'] .pa-g2", "els => els.map((e) => parseFloat(e.innerText))")
    assert sum(shown) == pytest.approx(most["points"], abs=0.05 * len(shown))
    for line, game in zip(lines, most["games"]):
        assert ("Win" if game["res"] == "W" else "Loss") in line and f"for {name_of()[game['for']]}" in line and (game.get("kind", "") in line)
    kinds = [g for r in want for g in r["games"] if g.get("kind")]
    assert kinds                                                                  # a bracket game is named in its row
    page.locator(f"button[data-arow='{most['m']}']").click()
    assert games.is_hidden()


def test_against_small_sample(open_page):
    """3.9.15.3: a row with fewer than 3 starts shows its per-game figures muted with the words "small sample"."""
    want = record_rows(GIBBS)
    page = open_player(open_page, GIBBS, "&tab=against")
    marks = page.eval_on_selector_all("tr[data-against]", """els => els.map((e) => [e.dataset.against, !!e.querySelector('.pa-small'), e.querySelector('[data-a="ppg"]').classList.contains('is-small'),
        !!e.querySelector('[data-a="usual"] .is-small'), getComputedStyle(e.querySelector('[data-a="ppg"]')).color])""")
    small = {r["m"] for r in want if r["starts"] < 3}
    assert small and len(small) < len(want)
    plain = next(c for m, _, _, _, c in marks if m not in small)
    for m, word, ppg, usual, colour in marks:
        assert word == ppg == usual == (m in small), m
        assert (colour != plain) == (m in small)
    assert "small sample" in page.locator(f"tr[data-against='{next(iter(small))}']").inner_text()
    three = min((r for r in want if r["starts"] >= 3), key=lambda r: r["starts"])      # the fewest starts that count as a full sample
    assert "small sample" not in page.locator(f"tr[data-against='{three['m']}']").inner_text()


def test_against_without_starts(open_page):
    """3.9.15.4: a Player with no counted start gets one line and no table."""
    page = open_player(open_page, never_started(), "&tab=against")
    assert "has not started a Meaningful Game" in page.locator("[data-against-none]").inner_text()
    assert page.locator("[data-table='against']").count() == 0 and page.locator("[data-against]").count() == 0


def test_against_on_a_phone(open_page):
    """3.9.10.2: below 700 px a row shows the Manager, starts and points; the rest opens on a tap."""
    want = record_rows(GIBBS)
    page = open_player(open_page, GIBBS, "&tab=against", width=PHONE)
    assert page.locator("[data-table='against']").count() == 0 and page.locator("details[data-against]").count() == len(want)
    row = page.locator(f"details[data-against='{want[1]['m']}']")
    summary = squash(row.locator("summary").inner_text())
    assert want[1]["name"] in summary and str(want[1]["starts"]) in summary and f"{want[1]['points']:.1f}" in summary
    assert row.locator(".pa-more").is_hidden() and row.locator("summary").bounding_box()["height"] >= 48
    row.locator("summary").click()
    more = squash(row.locator(".pa-more").inner_text())
    assert row.locator(".pa-more").is_visible() and "Per Game" in more and "vs Usual" in more and "Record" in more and want[1]["record"] in more
    assert row.locator(".pa-game").count() == want[1]["starts"]
    page.select_option("select[data-filter='asort']", "starts")                    # three headings are out of view: the order is a list
    first = page.locator("details[data-against]").first.get_attribute("data-against")
    assert first == max(want, key=lambda r: (r["starts"], r["points"]))["m"] and "sort=starts" in page.url
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")


# -- Compare (3.9.16) -------------------------------------------------------------------------------------------------------------

def pct_text(v: float) -> str:
    return f"{int(v * 100 + 0.5)}%"


def expected(body: dict, season: str) -> dict[str, str]:
    """The text of each rating cell for one Player and season, from his file."""
    s = body["seasons"][season]
    r = {k: v["v"] for k, v in s["ratings"]["rows"].items()}
    out = {"war": f"{r['war']:.2f}", "ppg": f"{r['ppg']:.1f}", "floor": f"{r['floor']:.1f}", "ceiling": f"{r['ceiling']:.1f}", "weeks": f"{r['weeks']} of {s['scored']}",
           "points": f"{s['points']:.1f}", "pos_rank": f"{body['position']} {s['pos_rank']}"}
    if r.get("consistency") is not None:
        out["consistency"] = pct_text(r["consistency"])
    return out


def open_compare(open_page, pid: str, vs: str = "", width: int = WIDE, **more):
    page = open_player(open_page, pid, f"&tab=compare{f'&vs={vs}' if vs else ''}", width, **more)
    page.wait_for_selector("body[data-compare-ready='true']", state="attached")
    return page


def cells(page, side: str) -> dict[str, str]:
    return dict(page.eval_on_selector_all(f"[data-ccell][data-side='{side}']", "els => els.map((e) => [e.dataset.ccell, e.innerText.trim()])"))


def other_back() -> str:
    """A running back other than Gibbs with 6 or more weeks played this season."""
    season = current()
    for n in names():
        if n["position"] == "RB" and n["id"] != GIBBS:
            s = profile(n["id"])["seasons"].get(season)
            if s and s["ratings"]["rows"]["ppg"]["p"] is not None:
                return n["id"]
    raise LookupError("no second running back")


def receiver() -> str:
    season = current()
    return next(n["id"] for n in names() if n["position"] == "WR" and (profile(n["id"])["seasons"].get(season) or {"pct": None})["pct"])


def test_compare_tab(open_page):
    """3.9.16: three columns, the profile's Player in the middle, each under his picture, name, season and NFL team;
    the groups Value, Scoring and Stats; each value equals the same value in that Player's file."""
    other = other_back()
    page = open_compare(open_page, GIBBS, f",{other}")
    heads = page.eval_on_selector_all("[data-chead]", "els => els.map((e) => [e.dataset.chead, e.dataset.cid || null, e.classList.contains('is-open')])")
    assert heads == [["left", None, True], ["mid", GIBBS, False], ["right", other, False]]
    xs = page.eval_on_selector_all("[data-chead]", "els => els.map((e) => e.getBoundingClientRect().left)")
    assert xs == sorted(xs) and len(set(xs)) == 3
    for side, pid in (("mid", GIBBS), ("right", other)):
        head = page.locator(f"[data-chead='{side}']")
        body = profile(pid)
        assert body["name"] in head.inner_text() and head.locator("img[data-photo]").count() == 1 and head.locator("select[data-cseason]").input_value() == current()
        assert body["position"] in head.locator(".cp-team").inner_text() and (body["seasons"][current()]["team"] or "") in head.locator(".cp-team").inner_text()
        got = cells(page, side)
        for key, text in expected(body, current()).items():
            assert got[key] == text, (side, key)
    assert page.locator("[data-chead='mid'] .cp-mine").inner_text() == "This profile" and page.locator("[data-chead='mid'] [data-cremove]").count() == 0
    assert page.eval_on_selector_all("[data-cgroup]", "els => els.map((e) => e.dataset.cgroup)") == ["value", "scoring", "stats"]
    assert texts(page, ".cp-gh") == ["Value", "Scoring", "Stats"]
    assert page.eval_on_selector_all("[data-cgroup='value'] [data-crow]", "els => els.map((e) => e.dataset.crow)") == ["war", "wpa", "points", "pos_rank"]
    assert page.eval_on_selector_all("[data-cgroup='scoring'] [data-crow]", "els => els.map((e) => e.dataset.crow)") == ["ppg", "floor", "ceiling", "consistency", "weeks"]
    assert page.locator("[data-ccell][data-side='left']").count() == 0 and page.locator("#pf-season").is_hidden()


def test_compare_groups(open_page):
    """3.9.16.1: the search offers only Players of the profile's comparison group, the Player himself included; a
    Player of another group named in the address is left out."""
    page = open_compare(open_page, GIBBS)
    position = {n["id"]: n["position"] for n in names()}
    page.fill("[data-cfind='left']", "jo")
    found = page.eval_on_selector_all("#cp-found-left [data-cpick]", "els => els.map((e) => e.dataset.cpick)")
    assert found and {position[i] for i in found} <= set(FLEX) and len(found) <= 8
    quarterback = next(n for n in names() if n["position"] == "QB")
    page.fill("[data-cfind='left']", quarterback["name"])
    assert page.locator("#cp-found-left [data-cpick]").count() == 0 and "No Player matches." in page.locator("#cp-found-left").inner_text()
    page.fill("[data-cfind='right']", "Jahmyr Gibbs")                              # himself, for another season
    assert page.eval_on_selector_all("#cp-found-right [data-cpick]", "els => els.map((e) => e.dataset.cpick)") == [GIBBS]
    kicker = next(n for n in names("redraft") if n["position"] == "K")            # the dynasty league has no kickers
    kickers = {n["id"] for n in names("redraft") if n["position"] == "K"}
    page = open_compare(open_page, kicker["id"], league="redraft")
    page.fill("[data-cfind='left']", "an")
    listed = page.eval_on_selector_all("#cp-found-left [data-cpick]", "els => els.map((e) => e.dataset.cpick)")
    assert listed and set(listed) <= kickers
    foreign = open_compare(open_page, GIBBS, f"{quarterback['id']},{other_back()}")   # a quarterback named in a running back's address
    assert foreign.eval_on_selector_all("[data-chead]", "els => els.map((e) => e.classList.contains('is-open'))") == [True, False, False]
    assert open_compare(open_page, GIBBS, "nobody,").locator("[data-chead].is-open").count() == 2


def test_compare_seasons(open_page):
    """3.9.16.2: a season picker for each Player, opening on the current season where he has it and it is not shown
    for him already, and on his latest season not yet shown otherwise; a picked season is kept in the address."""
    other = other_back()
    earlier = sorted(s for s in profile(other)["seasons"] if s != current())
    page = open_compare(open_page, GIBBS, f",{other}")
    pick = page.locator("[data-chead='right'] select[data-cseason]")
    assert pick.input_value() == current() and pick.evaluate("s => [...s.options].map((o) => o.value)") == sorted(profile(other)["seasons"], reverse=True)
    if earlier:
        season = earlier[-1]
        pick.select_option(season)
        page.wait_for_function(f"document.querySelector(\"[data-chead='right'] select[data-cseason]\").value === '{season}'")
        want = expected(profile(other), season)
        got = cells(page, "right")
        assert all(got[k] == v for k, v in want.items()) and f"{other}:{season}" in page.url.replace("%3A", ":")
        assert cells(page, "mid")["war"] == expected(profile(GIBBS), current())["war"]                     # the middle column keeps its own season
        page.reload()
        page.wait_for_selector("body[data-compare-ready='true']", state="attached")
        assert page.locator("[data-chead='right'] select[data-cseason]").input_value() == season and cells(page, "right")["war"] == want["war"]
    gone = retired(FLEX)
    old = open_compare(open_page, GIBBS, f"{gone},")
    assert old.locator("[data-chead='left'] select[data-cseason]").input_value() == max(profile(gone)["seasons"]) < current()
    mine = sorted(profile(GIBBS)["seasons"])
    self = open_compare(open_page, GIBBS, f"{GIBBS},{GIBBS}")                       # himself twice: the two latest seasons not shown
    assert self.locator("[data-chead='left'] select[data-cseason]").input_value() == mine[-2]
    assert self.locator("[data-chead='right'] select[data-cseason]").input_value() == mine[-3]
    assert cells(self, "left")["war"] == expected(profile(GIBBS), mine[-2])["war"]
    self.locator("[data-chead='mid'] select[data-cseason]").select_option(mine[0])  # the middle column's picker is the page's season
    self.wait_for_selector(f"body[data-player-ready$='-{mine[0]}-compare']", state="attached")
    assert f"season={mine[0]}" in self.url and cells(self, "mid")["war"] == expected(profile(GIBBS), mine[0])["war"]


def test_compare_best_marked(open_page):
    """3.9.16.3: the best value in a row is bold, the lowest where fewer is better; equal values are not marked."""
    other = other_back()
    a, b = profile(GIBBS)["seasons"][current()], profile(other)["seasons"][current()]
    page = open_compare(open_page, GIBBS, f",{other}")
    bold = dict(page.eval_on_selector_all("[data-crow]", "els => els.map((r) => [r.dataset.crow, [...r.querySelectorAll('[data-ccell]')].filter((c) => c.querySelector('.is-best')).map((c) => c.dataset.side)])"))
    weight = page.eval_on_selector_all("[data-crow='ppg'] [data-ccell] .cp-bub", "els => els.map((e) => getComputedStyle(e).fontWeight)")
    assert sorted(weight) == ["400", "700"]
    for key in ("ppg", "floor", "ceiling", "war"):
        x, y = a["ratings"]["rows"][key]["v"], b["ratings"]["rows"][key]["v"]
        assert bold[key] == ([] if x == y else ["mid" if x > y else "right"]), key
    x, y = a["ratings"]["rows"]["consistency"]["v"], b["ratings"]["rows"]["consistency"]["v"]
    assert bold["consistency"] == ([] if x == y else ["mid" if x < y else "right"])                        # the smaller spread
    assert bold["pos_rank"] == ["mid" if a["pos_rank"] < b["pos_rank"] else "right"]
    tie = open_compare(open_page, GIBBS, f"{other},{other}:{current()}")          # the same Player and season twice: every row a tie between them
    marks = dict(tie.eval_on_selector_all("[data-crow]", "els => els.map((r) => [r.dataset.crow, [...r.querySelectorAll('[data-ccell]')].filter((c) => c.querySelector('.is-best')).map((c) => c.dataset.side)])"))
    assert all(sides in ([], ["mid"]) for sides in marks.values()) and marks["ppg"] == (["mid"] if a["ppg"] > b["ppg"] else [])
    mixed = open_compare(open_page, GIBBS, f",{receiver()}")                       # ranks at two positions: not marked
    assert mixed.locator("[data-crow='pos_rank'] .is-best").count() == 0
    assert open_compare(open_page, GIBBS).locator(".is-best").count() == 0         # one Player: nothing to be best of


def test_compare_stat_rows(open_page):
    """3.9.16.4: below the ratings, a row for each stat column every compared position has, with season totals."""
    back, wide = profile(GIBBS), profile(receiver())
    page = open_compare(open_page, GIBBS, f",{wide['id']}")
    shared = [k for k in back["columns"] if k in wide["columns"]]
    assert shared and len(shared) < len(back["columns"])
    assert page.eval_on_selector_all("[data-cgroup='shared'] [data-crow]", "els => els.map((e) => e.dataset.crow)") == shared
    assert texts(page, "[data-cgroup='shared'] .cp-gh") == ["Stats These Positions Share"] and page.locator("[data-cgroup='stats']").count() == 0
    for side, body in (("mid", back), ("right", wide)):
        got = cells(page, side)
        totals = body["seasons"][current()]["totals"]
        for key in shared:
            assert got[key] == f"{round(totals[body['columns'].index(key)]):,}", (side, key)
    same = open_compare(open_page, GIBBS, f",{other_back()}")
    assert same.eval_on_selector_all("[data-cgroup='stats'] [data-crow]", "els => els.map((e) => e.dataset.crow)") == back["columns"]
    labels = texts(same, "[data-cgroup='stats'] .cp-k")
    assert labels[:3] == ["Carries", "Rushing Yards", "Rushing Touchdowns"]


def test_compare_add_remove(open_page):
    """3.9.16.5: an outer column holds a search while empty and, once a Player is picked, that Player with a named
    button that empties it."""
    other = profile(other_back())
    page = open_compare(open_page, GIBBS)
    page.fill("[data-cfind='right']", other["name"])
    page.locator(f"#cp-found-right [data-cpick='{other['id']}']").click()
    page.wait_for_selector("body[data-compare-ready='true']", state="attached")
    page.wait_for_selector(f"[data-chead='right'][data-cid='{other['id']}']")
    assert page.locator("[data-chead='left']").get_attribute("class").split().count("is-open") == 1 and page.locator("[data-cfind='left']").count() == 1
    assert page.locator("[data-cfind='right']").count() == 0 and f"vs=%2C{other['id']}" in page.url or f"vs=,{other['id']}" in page.url
    button = page.locator("[data-chead='right'] [data-cremove]")
    assert button.get_attribute("aria-label") == f"Remove {other['name']}" and "Remove" in button.inner_text()
    page.fill("[data-cfind='left']", "Jahmyr Gibbs")
    page.locator(f"#cp-found-left [data-cpick='{GIBBS}']").click()
    page.wait_for_selector(f"[data-chead='left'][data-cid='{GIBBS}']")
    assert page.locator("[data-cfind]").count() == 0                              # three shown: no search, so three is the most
    page.locator("[data-chead='right'] [data-cremove]").click()
    page.wait_for_selector("[data-cfind='right']")
    assert page.locator(f"[data-chead='left'][data-cid='{GIBBS}']").count() == 1 and page.locator("[data-ccell][data-side='right']").count() == 0
    page.go_back()                                                                # each pick is a step in the browser's history
    page.wait_for_selector(f"[data-chead='right'][data-cid='{other['id']}']")


def test_compare_empty(open_page):
    """3.9.16.6: with no Player picked, his own column, a search in each outer column, and one line asking for a Player."""
    page = open_compare(open_page, GIBBS)
    assert page.eval_on_selector_all("[data-chead]", "els => els.map((e) => e.classList.contains('is-open'))") == [True, False, True]
    assert page.locator("[data-cfind]").count() == 2 and page.locator("[data-cask]").inner_text() == "Pick a Player on either side to compare."
    assert cells(page, "mid")["war"] == expected(profile(GIBBS), current())["war"] and page.locator("[data-ccell][data-pct]").count() >= 9
    labels = page.eval_on_selector_all("[data-cfind]", "els => els.map((e) => e.getAttribute('aria-label'))")
    assert labels == ["Find a Player for the left column", "Find a Player for the right column"]
    assert open_compare(open_page, GIBBS, f",{other_back()}").locator("[data-cask]").count() == 0


def test_compare_too_few_weeks(open_page):
    """3.9.16.7: a compared Player with fewer than 6 weeks played shows his values with no bars and the words."""
    few = few_games()
    page = open_compare(open_page, GIBBS, f"{few},")
    head = page.locator("[data-chead='left']")
    assert head.locator("[data-cfew]").inner_text() == "too few weeks for a percentile" and page.locator("[data-chead='mid'] [data-cfew]").count() == 0
    left = page.locator("[data-ccell][data-side='left']")
    assert left.count() >= 8 and page.locator("[data-ccell][data-side='left'] .cp-fill").count() == 0 and page.locator("[data-ccell][data-side='left'][data-pct]").count() == 0
    assert cells(page, "left")["ppg"] == expected(profile(few), current())["ppg"]
    assert page.locator("[data-ccell][data-side='mid'] .cp-fill").count() >= 9


def test_compare_file_not_loaded(open_page):
    """Design decision 6: a picked Player whose file cannot be read says so in his column, with the button that empties
    it; the other columns are drawn."""
    other = profile(other_back())
    page, _ = open_page(f"next/player.html?league={LEAGUE}&id={GIBBS}&tab=compare&vs={other['id']},", WIDE)
    page.route(re.compile(rf"/players/p/{re.escape(other['id'])}\.json"), lambda route: route.fulfill(status=404, body=""))
    from tests.layout.player_states import install_player

    install_player(page, "now", ready="body[data-compare-ready='true']")
    head = page.locator("[data-chead='left']")
    assert head.locator("[data-cfailed]").inner_text() == f"Could not load {other['name']}." and head.locator("[data-cremove]").count() == 1
    assert page.locator("[data-ccell][data-side='left'] .cp-bub").count() == 0 and cells(page, "mid")["war"] == expected(profile(GIBBS), current())["war"]
    head.locator("[data-cremove]").click()
    page.wait_for_selector("[data-cfind='left']")


def test_compare_bubbles(open_page):
    """3.9.16.8: the value sits in a bubble at the end of a bar whose length and colour are his percentile: the
    worse colour at 0, grey at 50, the better colour at 100."""
    def edit(body):
        rows = body["seasons"][max(body["seasons"])]["ratings"]["rows"]
        rows["ppg"]["p"], rows["floor"]["p"], rows["ceiling"]["p"], rows["war"]["p"] = 90.0, 50.0, 10.0, 100.0
        return body

    page = open_compare(open_page, GIBBS, edit=edit)
    got = dict(page.eval_on_selector_all("[data-ccell][data-side='mid'][data-pct]", """els => els.map((e) => { const t = e.querySelector('.cp-track').getBoundingClientRect(), f = e.querySelector('.cp-fill'),
        fb = f.getBoundingClientRect(), b = e.querySelector('.cp-bub').getBoundingClientRect();
        return [e.dataset.ccell, { pct: Number(e.dataset.pct), track: t.width, fill: fb.width, bubble: b.width, end: fb.right - b.right, hi: f.classList.contains('is-hi'),
          colour: getComputedStyle(f).backgroundColor, text: e.querySelector('.cp-bub').innerText.trim(), label: e.getAttribute('aria-label') }]; })"""))
    ppg = got["ppg"]
    assert ppg["fill"] == pytest.approx(0.9 * ppg["track"], abs=2) and ppg["hi"] and ppg["text"] == expected(profile(GIBBS), current())["ppg"]
    assert "Points per Game" in ppg["label"] and "percentile 90" in ppg["label"] and "Jahmyr Gibbs" in ppg["label"]
    for cell in got.values():
        assert abs(cell["end"]) <= 0.5                                             # the bubble is at the bar's end
        assert cell["fill"] == pytest.approx(max(cell["pct"] / 100 * cell["track"], cell["bubble"]), abs=2) and cell["hi"] == (cell["pct"] >= 50)
    def token(name, share=100):                                                    # the colour the stylesheet's mix gives for one end and one share
        return page.evaluate("([n, k]) => { const e = document.createElement('i'); e.style.background = `color-mix(in oklab, var(${n}) ${k}%, var(--neutral))`; document.body.append(e);"
                             " const c = getComputedStyle(e).backgroundColor; e.remove(); return c; }", [name, share])

    assert got["war"]["colour"] == token("--better-3") and got["floor"]["colour"] == token("--better-3", 0) == token("--pct-low", 0)     # 100 and 50
    assert got["ceiling"]["colour"] == token("--pct-low", 80) and not got["ceiling"]["hi"] and got["ppg"]["colour"] == token("--better-3", 80)
    assert len({token("--better-3"), token("--pct-low"), token("--better-3", 0)}) == 3
    low = open_compare(open_page, GIBBS, edit=lambda body: (body["seasons"][max(body["seasons"])]["ratings"]["rows"]["ppg"].update(p=0.0), body)[1])
    assert low.locator("[data-ccell='ppg'][data-side='mid'] .cp-fill").evaluate("e => getComputedStyle(e).backgroundColor") == token("--pct-low")
    ranks = open_compare(open_page, GIBBS, f",{receiver()}")                       # a rank is drawn too, each at his own position
    assert ranks.locator("[data-crow='pos_rank'] [data-ccell][data-pct] .cp-bub").count() == 2
    assert cells(ranks, "right")["pos_rank"].startswith("WR ") and cells(ranks, "mid")["pos_rank"].startswith("RB ")


def test_compare_on_a_phone(open_page):
    """3.9.10.3: below 700 px the three columns stay side by side, each measure's name on a line above its cells."""
    page = open_compare(open_page, GIBBS, f"{other_back()},{receiver()}", width=360)
    rows = page.eval_on_selector_all("[data-crow]", """els => els.map((r) => { const k = r.querySelector('.cp-k').getBoundingClientRect();
        return [k.bottom, [...r.querySelectorAll('[data-ccell]')].map((c) => { const b = c.getBoundingClientRect(); return [Math.round(b.top), b.left, b.width]; })]; })""")
    assert len(rows) >= 9
    for label_bottom, three in rows:
        assert len(three) == 3 and len({top for top, _, _ in three}) == 1 and all(top >= label_bottom - 0.5 for top, _, _ in three)
        assert [left for _, left, _ in three] == sorted(left for _, left, _ in three) and all(width >= 90 for _, _, width in three)
    heads = page.eval_on_selector_all("[data-chead]", "els => els.map((e) => Math.round(e.getBoundingClientRect().top))")
    assert len(set(heads)) == 1
    sizes = page.eval_on_selector_all("[data-chead] select, [data-chead] [data-cremove]", "els => els.map((e) => e.getBoundingClientRect().height)")
    assert sizes and min(sizes) >= 48
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
