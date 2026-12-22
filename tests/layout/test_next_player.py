"""The Player profile (player-profile 3.9 and children; next-players-b design.md).

Each test serves the league's real profile files, edited into one state where needed
(tests/layout/player_states.py), and checks what the page draws from them. Expected values are worked
out here from the same files. The text fit test (3.9.12) measures every piece of drawn text with
tests/layout/textfit.py. No test lets the page reach Sleeper's image server.
"""

from __future__ import annotations

import copy
import re

import pytest

from tests.layout.conftest import engine_cases
from tests.layout.controls import LEAGUE
from tests.layout.player_states import (defence, few_games, id_of, injured_quarterback, install_player, longest_journey, most_of_one_honour, names, never_started, profile, running_back,
                                        two_managers)
from tests.layout.players_states import hub, hub_index, name_of
from tests.layout.textfit import assert_clear, assert_inside, assert_whole, measure

WIDE, PHONE = 1280, 390
TIER_WORDS = {"elite": "Elite", "strong": "Strong", "average": "Average", "weak": "Weak", "poor": "Poor"}
STATE_WORDS = {"play": "Played", "q": "Played while listed", "out": "Out", "ir": "Injured reserve", "": "Bye or didn't play"}


def open_player(open_page, pid: str, query: str = "", width: int = WIDE, state: str = "now", wide: bool = False, league: str = LEAGUE, edit=None):
    page, _ = open_page(f"player.html?league={league}&id={pid}{query}", width)
    if edit:
        body = edit(copy.deepcopy(profile(pid, league)))
        page.route(re.compile(rf"/data/{league}/players/p/{re.escape(pid)}\.json"), lambda route: route.fulfill(status=200, json=body))
    install_player(page, state, wide)
    return page


def texts(page, selector: str) -> list[str]:
    return [" ".join((t or "").split()) for t in page.locator(selector).all_text_contents()]


def current() -> str:
    return hub_index()["current"]


def card(page, name: str):
    return page.locator(f"[data-card='{name}']")


def kv(page, name: str) -> dict[str, str]:
    """A card's label and value rows."""
    return dict(page.eval_on_selector_all(f"[data-card='{name}'] .pf-kv", "els => els.map((e) => [e.querySelector('dt').innerText.trim(), e.querySelector('dd').innerText.trim()])"))


# -- the page, its address and its tabs ----------------------------------------------------------------------------------

def test_profile_page(open_page):
    """3.9: one Player under a top bar, the Profile tab open with its six cards."""
    pid = running_back()
    page = open_player(open_page, pid)
    assert page.locator("h1.pf-name").inner_text() == profile(pid)["name"]
    assert page.locator("#pf-tabs a[aria-current='page']").inner_text() == "Profile"
    assert set(page.eval_on_selector_all("#pf-profile [data-card]", "els => els.map((e) => e.dataset.card)")) == {"details", "ratings", "summary", "nfl", "health", "stats"}
    assert page.locator(".tab-link[aria-current]").inner_text().strip() == "Players" and page.locator(".placeholder").count() == 0
    # five tabs, each a link that opens its own pane (next-players-c)
    assert texts(page, "#pf-tabs a.px-tab") == ["Profile", "Game Log", "League Journey", "Against Managers", "Compare"] and page.locator("#pf-tabs .px-tab:not(a)").count() == 0
    for tab, pane, card_name in (("journey", "pf-journey", "journey"), ("against", "pf-against", "against"), ("compare", "pf-compare", "compare"), ("log", "pf-log", "log"), ("profile", "pf-profile", "ratings")):
        page.click(f"#pf-tabs a[data-ptab='{tab}']")
        page.wait_for_selector(f"#{pane} [data-card='{card_name}']")
        assert page.locator("#pf-tabs a[aria-current='page']").get_attribute("data-ptab") == tab
        shown = page.eval_on_selector_all("#pf-profile, #pf-log, #pf-journey, #pf-against, #pf-compare", "els => els.filter((e) => !e.hidden).map((e) => e.id)")
        assert shown == [pane] and (f"tab={tab}" in page.url) == (tab != "profile")


def test_profile_address(open_page):
    """3.9.1: the Player, the tab, the season and the week filter are in the address and survive a reload."""
    pid = running_back()
    earlier = sorted(profile(pid)["seasons"])[0]
    page = open_player(open_page, pid)
    page.click("#pf-tabs a[data-ptab='log']")
    page.wait_for_selector("[data-card='log']")
    page.select_option("select[data-filter='season']", earlier)
    page.wait_for_selector(f"body[data-player-ready$='-{earlier}-log']", state="attached")
    assert "tab=log" in page.url and f"season={earlier}" in page.url and f"id={pid}" in page.url
    page.click("[data-weeks='regular']")
    assert "weeks=regular" in page.url
    page.reload()
    page.wait_for_selector("[data-card='log']")
    assert page.locator("[data-card='log'] .pf-h").inner_text() == f"{earlier} Game Log" and page.locator("[data-weeks='regular']").get_attribute("aria-pressed") == "true"
    page.go_back()
    page.wait_for_timeout(300)
    assert page.locator("[data-weeks='regular']").get_attribute("aria-pressed") == "true" or "tab=log" in page.url
    # a comparison: the picked Player's place in vs= is his column, and a reload returns to it
    receiver = next(n for n in names() if n["position"] == "WR" and current() in profile(n["id"])["seasons"])
    page = open_player(open_page, pid, "&tab=compare")
    page.fill("[data-cfind='right']", receiver["name"])
    page.locator(f"#cp-found-right [data-cpick='{receiver['id']}']").click()
    page.wait_for_selector(f"[data-chead='right'][data-cid='{receiver['id']}']")
    assert "tab=compare" in page.url and page.url.replace("%2C", ",").endswith(f"vs=,{receiver['id']}")
    page.reload()
    page.wait_for_selector(f"[data-chead='right'][data-cid='{receiver['id']}']")
    assert page.locator("[data-chead='left'].is-open").count() == 1
    page = open_player(open_page, pid, "&tab=against&sort=usual")
    assert page.locator("th[aria-sort='descending'] button").get_attribute("data-asort") == "usual"


def test_unknown_player(open_page):
    """3.9.1.1: no Player, or one without a file in the league, gets the message and the link, and no cards."""
    for query_id in ("nobody", ""):
        page, _ = open_page(f"player.html?league={LEAGUE}&id={query_id}", WIDE)
        install_player(page, "now", ready="body[data-player-ready='unknown']")
        assert "No Player with that address" in page.locator("#pf-empty").inner_text()
        assert page.locator("#pf-empty a").get_attribute("href").startswith("players.html") and page.locator("[data-card]:visible").count() == 0
        assert page.locator("#pf-page").is_hidden() and page.locator("h1").inner_text() == "Player Not Found"


# -- top bar ---------------------------------------------------------------------------------------------------------------

def test_top_bar(open_page):
    """3.9.2: name, position, NFL team, age, size, experience, Manager and Team Name, this week's status and slot."""
    pid = running_back()
    me = profile(pid)
    page = open_player(open_page, pid)
    facts = " ".join(page.locator(".pf-facts").inner_text().split())
    assert me["position"] in facts and me["team"] in facts and re.search(r"Age \d\d", facts) and re.search(r"\d′\d+″, \d+ lb", facts) and "season" in facts
    own = page.locator(".pf-own").inner_text()
    assert name_of()[me["manager"]] in own and me["team_name"] in own
    now = " ".join(page.locator(".pf-now").inner_text().split())
    slot = me["now"]["slot"]   # the page names the slot (site/player-text.js slots, inLineup), whichever it is this week
    where = {"bench": "Bench", "ir": "IR slot", "taxi": "Taxi squad"}.get(slot, f"In the lineup at {slot}") if slot else ""
    assert f"Week {me['now']['week'] + 1}" in now and (me["now"]["status"] or "Healthy") in now and where in now
    free = next(n["id"] for n in names() if (p := profile(n["id"]))["manager"] is None and current() in p["seasons"])
    assert "Free agent" in open_player(open_page, free).locator(".pf-own").inner_text()


def test_photo_fallback(open_page):
    """3.9.2.1: the photo from Sleeper's image server; a defence its team logo; the placeholder when it does not load."""
    pid = running_back()
    page = open_player(open_page, pid)                                   # the image request is refused
    box = page.locator(".pf-photo")
    assert "is-none" in box.get_attribute("class") and page.locator(".pf-ph").is_visible() and page.locator(".pf-img").is_hidden()
    size = box.bounding_box()
    shown = open_player(open_page, pid, state="photo")
    assert shown.locator(".pf-img").is_visible() and shown.locator(".pf-ph").is_hidden()
    assert shown.locator(".pf-img").get_attribute("src") == f"https://sleepercdn.com/content/nfl/players/thumb/{pid}.jpg" and shown.locator(".pf-img").get_attribute("alt") == ""
    assert shown.locator(".pf-photo").bounding_box()["width"] == size["width"] and shown.locator(".pf-photo").bounding_box()["height"] == size["height"]
    team = open_player(open_page, defence(), state="photo")
    assert "/team_logos/nfl/" in team.locator(".pf-img").get_attribute("src")


def test_medals(open_page):
    """3.9.2.2: one medal for each honour, named by its season and honour."""
    pid = next(n["id"] for n in names() if len(profile(n["id"])["honours"]) >= 3)
    me = profile(pid)
    page = open_player(open_page, pid)
    labels = page.eval_on_selector_all(".pf-medal", "els => els.map((e) => e.getAttribute('aria-label'))")
    assert len(labels) == len(me["honours"]) and all(label.startswith(h["season"]) for label, h in zip(labels, me["honours"]))
    assert any("Champion" in x or "Team" in x or "MVP" in x or "Most" in x or "Rookie" in x or "12th" in x for x in labels)
    # each medal is its honour's drawing at 32 px: a crest for a Major award, a coin for the rest (owner's picks 2026-12-07)
    major = {"champion", "mvp", "championship_mvp", "first_team", "rookie"}
    drawn = page.eval_on_selector_all(".pf-medal", "els => els.map((e) => { const s = e.querySelector('svg.medal'); return [e.dataset.honour, s && s.dataset.medal, s && s.dataset.shape, s && s.getBoundingClientRect().width, s && s.getAttribute('aria-hidden')]; })")
    assert [d[0] for d in drawn] == [h["kind"] for h in me["honours"]]
    assert all(kind == medal and shape == ("crest" if kind in major else "coin") and width == 32 and hidden == "true" for kind, medal, shape, width, hidden in drawn)
    ids = page.eval_on_selector_all(".pf-medals [id]", "els => els.map((e) => e.id)")
    assert len(ids) == len(set(ids)) == 3 * len(drawn)                                    # two medals of one kind keep their own gradients
    none = next(n["id"] for n in names() if not profile(n["id"])["honours"])
    assert open_player(open_page, none).locator(".pf-medals").count() == 0


def test_find_a_player(open_page):
    """3.9.2.3: typed text lists the league's Players whose names hold it; a pick opens that profile."""
    page = open_player(open_page, running_back())
    page.fill("[data-find]", "b")
    assert page.locator("#pf-found").is_hidden()                              # two letters at least
    page.fill("[data-find]", "burrow")
    want = [n for n in names() if "burrow" in n["name"].lower()][:8]
    assert texts(page, ".pf-found-n") == [n["name"] for n in want] and want
    page.fill("[data-find]", "zzzz")
    assert "No Player matches" in page.locator("#pf-found").inner_text()
    page.fill("[data-find]", "burrow")
    page.locator(".pf-found-a").first.click()
    page.wait_for_selector(f"body[data-player-ready*='-{want[0]['id']}-']", state="attached")
    assert page.locator("h1.pf-name").inner_text() == want[0]["name"] and f"league={LEAGUE}" in page.url


# -- Personal Details ----------------------------------------------------------------------------------------------------

def test_personal_details(open_page):
    """3.9.3: the twelve rows from his file."""
    pid = running_back()
    me = profile(pid)
    rows = kv(open_player(open_page, pid), "details")
    assert list(rows) == ["Age", "Date of birth", "College", "Height, weight", "NFL team", "Position", "Experience", "Manager", "Team Name", "Acquired", "On this roster", "Club standing"]
    year = me["bio"]["birth_date"][:4]
    assert rows["Date of birth"].endswith(year) and rows["College"] == me["bio"]["college"] and rows["NFL team"] == me["team"] and rows["Position"] == "Running back"
    assert rows["Manager"] == name_of()[me["manager"]] and rows["Team Name"] == me["team_name"] and rows["On this roster"] == f"Since {me['since']}"
    if me["acquired"]["kind"] == "draft":
        assert rows["Acquired"] == f"{me['acquired']['season']} draft, pick {me['acquired']['label']}"
    assert rows["Club standing"] in ("Legend", "Icon", "Favourite", "–")


def test_detail_not_stored(open_page):
    """3.9.3.1: a detail the data does not hold shows a dash: a defence has no birth date, college or size."""
    rows = kv(open_player(open_page, defence()), "details")
    assert [rows[k] for k in ("Age", "Date of birth", "College", "Height, weight", "Experience")] == ["–"] * 5 and rows["Position"] == "Defence"
    free = next(n["id"] for n in names() if profile(n["id"])["manager"] is None)
    rows = kv(open_player(open_page, free), "details")
    assert [rows[k] for k in ("Manager", "Team Name", "Acquired", "On this roster", "Club standing")] == ["–"] * 5


# -- Fantasy Ratings -------------------------------------------------------------------------------------------------------

def test_fantasy_ratings(open_page):
    """3.9.4: seven rows in three groups, each with the value, the percentile bar and the tier of his file."""
    pid = running_back()
    s = profile(pid)["seasons"][current()]
    page = open_player(open_page, pid)
    assert texts(page, "[data-card='ratings'] .pf-group") == ["Scoring", "Value", "Availability"]
    assert page.eval_on_selector_all("[data-card='ratings'] .pf-rrow", "els => els.map((e) => e.dataset.rating)") == ["ppg", "floor", "ceiling", "consistency", "war", "wpa", "weeks"]
    rows = s["ratings"]["rows"]
    for key, shown in (("ppg", f"{rows['ppg']['v']:.1f}"), ("floor", f"{rows['floor']['v']:.1f}"), ("consistency", f"{rows['consistency']['v']:.2f}"), ("war", f"{rows['war']['v']:.2f}"),
                       ("weeks", f"{rows['weeks']['v']} of {s['scored']}")):
        row = page.locator(f"[data-rating='{key}']")
        assert row.locator(".pf-rv").inner_text() == shown
        assert row.locator(".pf-tier").inner_text() == TIER_WORDS[rows[key]["tier"]]
        width = row.locator(".pf-bar > span").evaluate("e => e.getBoundingClientRect().width / e.parentNode.getBoundingClientRect().width * 100")
        assert abs(width - max(2, rows[key]["p"])) <= 0.6, (key, width)
    assert "Fantasy Ratings" in page.locator("[data-card='ratings'] .pf-h").inner_text() and current() in page.locator("[data-card='ratings'] .pf-h").inner_text()


def test_rating_tiers(open_page):
    """3.9.4.1: the tier in words at the limits 90, 70, 40 and 15."""
    def edit(body):
        rows = body["seasons"][current()]["ratings"]["rows"]
        for key, pct, tier in (("ppg", 90.0, "elite"), ("floor", 89.9, "strong"), ("ceiling", 70.0, "strong"), ("consistency", 40.0, "average"), ("war", 15.0, "weak"), ("weeks", 14.9, "poor")):
            rows[key].update(p=pct, tier=tier)
        return body
    page = open_player(open_page, running_back(), edit=edit)
    got = dict(page.eval_on_selector_all("[data-card='ratings'] .pf-rrow", "els => els.map((e) => [e.dataset.rating, (e.querySelector('.pf-tier') || {}).innerText])"))
    assert [got[k] for k in ("ppg", "floor", "ceiling", "consistency", "war", "weeks")] == ["Elite", "Strong", "Strong", "Average", "Weak", "Poor"]
    assert "percentile 90, Elite" in page.locator("[data-rating='ppg'] .pf-bar").get_attribute("aria-label")       # the bar says it too, not colour alone


def test_ratings_too_few_weeks(open_page):
    """3.9.4.2: under 6 weeks played: his values, no bars or tiers, and the line saying why."""
    pid = few_games()
    page = open_player(open_page, pid)
    assert page.locator("[data-card='ratings'] .pf-rrow").count() >= 5 and page.locator("[data-card='ratings'] .pf-bar").count() == 0 and page.locator("[data-card='ratings'] .pf-tier").count() == 0
    assert page.locator("[data-rating='ppg'] .pf-rv").inner_text() == f"{profile(pid)['seasons'][current()]['ratings']['rows']['ppg']['v']:.1f}"
    assert "needs 6 weeks played" in card(page, "ratings").inner_text()
    assert "needs 6 weeks" not in card(open_player(open_page, running_back()), "ratings").inner_text()


def test_ratings_without_wpa(open_page):
    """3.9.4.3: a season with no stored win probability added has no such row."""
    pid = running_back()
    earlier = next(s for s, v in sorted(profile(pid)["seasons"].items()) if "wpa" not in v["ratings"]["rows"])
    page = open_player(open_page, pid, f"&season={earlier}")
    assert page.eval_on_selector_all("[data-card='ratings'] .pf-rrow", "els => els.map((e) => e.dataset.rating)") == ["ppg", "floor", "ceiling", "consistency", "war", "weeks"]


def test_ratings_explained(open_page):
    """3.9.4.4: each measure's "?" says what it means and whom the percentile is taken against."""
    pid = running_back()
    pool = profile(pid)["seasons"][current()]["ratings"]["pool"]
    page = open_player(open_page, pid)
    assert page.locator("[data-card='ratings'] button.tx-help").count() == 7
    page.locator("[data-rating='floor'] button.tx-help").click()
    tip = page.locator("#pf-tip-floor")
    assert tip.is_visible() and "four weeks out of five" in tip.inner_text() and f"among the {pool} at running back with 6 or more weeks played" in tip.inner_text()
    assert "smaller number is steadier" in page.locator("#pf-tip-consistency").text_content()


# -- Summary and In a Sentence -------------------------------------------------------------------------------------------

def test_summary_card(open_page):
    """3.9.5: WAR, ranks, MVP race, career WAR, draft grade and honours; the ranks agree with the hub's standings."""
    pid = running_back()
    me = profile(pid)
    s = me["seasons"][current()]
    rows = kv(open_player(open_page, pid), "summary")
    players = hub()["players"]
    mine = next(p for p in players if p["id"] == pid)
    rank = 1 + sum(1 for p in players if p["war"] > mine["war"])
    pos_rank = 1 + sum(1 for p in players if p["position"] == mine["position"] and p["war"] > mine["war"])
    assert rows[f"{current()} WAR"] == f"{mine['war']:.2f}" and rows["Rank, all Players"].endswith(f" of {len(players)}") and rows["Rank, all Players"].startswith(str(rank))
    assert rows["Rank at the position"] == f"{me['position']}{pos_rank}" and rows["Career WAR"] == f"{me['career_war']:.2f}"
    assert f"score {s['mvp']['score']:.2f}" in rows["MVP race"] and rows["Draft grade"] in ("Hit", "Bust", "Unlucky", "–")
    # one chip for each honour, its seasons together in two digits, in the order of the first season each was won
    most = profile(most_of_one_honour())
    won: dict = {}
    for h in most["honours"]:
        won.setdefault(h["kind"], []).append(h["season"])
    assert max(len(v) for v in won.values()) >= 2, "no Player in the stored data has won one honour twice"
    chips = texts(open_player(open_page, most["id"]), ".pf-chip")
    order = sorted(won, key=lambda k: (min(won[k]), list(won).index(k)))
    assert len(chips) == len(won) < len(most["honours"])
    for chip, kind in zip(chips, order):
        years = ", ".join(f"'{s[-2:]}" for s in sorted(set(won[kind])))
        assert chip.startswith(f"{years} ") and not chip[len(years) + 1].isdigit(), (chip, kind)
    assert len(set(chips)) == len(chips)


def test_in_a_sentence(open_page):
    """3.9.5.1: the sentences for the facts in his file, the first naming him and the second starting "He"."""
    season = current()
    leader = next(p["id"] for p in hub()["players"])                                        # most WAR of all
    text = open_player(open_page, leader).locator(".pf-sentence").inner_text()
    me = profile(leader)
    assert text.startswith(f"{me['name']} leads every Player in the league in WAR ({me['seasons'][season]['war']:.2f}).")
    if len(me["seasons"][season]["facts"]) == 2:
        assert ". He " in text
    by_position = next(n["id"] for n in names() if (f := profile(n["id"])["seasons"].get(season, {}).get("facts")) and f[0]["rule"] == "lead_pos")
    assert re.search(r"leads every (quarterback|running back|wide receiver|tight end|kicker|defence) in WAR", open_player(open_page, by_position).locator(".pf-sentence").inner_text())
    earlier = sorted(me["seasons"])[0]
    past = open_player(open_page, leader, f"&season={earlier}").locator(".pf-sentence").inner_text()
    assert past and " leads " not in past and " has " not in past                                # a finished season is told in the past
    assert open_player(open_page, few_games()).locator(".pf-sentence").inner_text().strip()       # never an empty line


# -- Percentile Rankings ---------------------------------------------------------------------------------------------------

def test_percentile_rankings(open_page):
    """3.9.6: his position's NFL numbers, each with its value and percentile, for a back, a quarterback, a kicker and a defence."""
    kicker = next(p["id"] for p in hub(league="redraft")["players"] if p["position"] == "K")     # the dynasty league plays no kickers
    want = {running_back(): ["Carries a game", "Rushing yards a game", "Yards per carry", "Targets a game", "Receiving yards a game", "Red zone carries a game", "Touchdowns", "Fumbles", "Snap share"],
            injured_quarterback(): ["Pass attempts a game", "Completion %", "Passing yards a game", "Yards per attempt", "Passing touchdowns", "Interceptions", "Rushing yards a game", "Sacks taken"],
            kicker: ["Field goals a game", "Field goal %", "Made from 40 or more", "Made from 50 or more", "Extra points a game"],
            defence(): ["Sacks a game", "Interceptions", "Fumbles recovered", "Touchdowns", "Yards allowed a game", "Three-and-outs a game"]}
    for pid, labels in want.items():
        league = "redraft" if pid == kicker else LEAGUE
        me = profile(pid, league)
        season = current() if current() in me["seasons"] else sorted(me["seasons"])[-1]
        page = open_player(open_page, pid, f"&season={season}", league=league)
        assert texts(page, "[data-card='nfl'] .pf-nk") == labels, me["name"]
        for r in me["seasons"][season]["nfl"]["rows"]:
            row = page.locator(f"[data-nfl='{r['k']}']")
            if r["p"] is None:
                assert row.locator(".pf-bar").count() == 0
            else:
                assert row.locator(".pf-pct").inner_text() == f"{round(r['p'])}" or abs(float(row.locator(".pf-pct").inner_text()) - r["p"]) <= 0.5
    rb = profile(running_back())["seasons"][current()]["nfl"]
    page = open_player(open_page, running_back())
    snap = next(r for r in rb["rows"] if r["k"] == "snap_share")
    assert page.locator("[data-nfl='snap_share'] .pf-rv").inner_text() == f"{round(snap['v'] * 100)}%"
    assert f"against the {rb['pool']} at running back with 6 or more games" in page.locator("#pf-tip-nfl").text_content()


# -- Status and Health -----------------------------------------------------------------------------------------------------

def test_status_and_health(open_page):
    """3.9.7: the status, the games missed and the weeks on injured reserve from his file; one square a scored week a season."""
    pid = injured_quarterback()
    me = profile(pid)
    season = current() if current() in me["seasons"] else sorted(me["seasons"])[-1]
    page = open_player(open_page, pid, f"&season={season}")
    states = {s: [line["state"] for line in v["log"]] for s, v in me["seasons"].items()}
    every = [x for v in states.values() for x in v]
    count = lambda xs, *k: sum(1 for x in xs if x in k)
    rows = kv(page, "health")
    assert rows["Health status"] == (me["now"]["status"] or "Healthy")
    assert rows[f"Games missed, {season}"] == f"{count(states[season], 'out', 'ir')} of {count(states[season], 'play', 'q', 'out', 'ir')}"
    assert rows["Games missed, all seasons"] == f"{count(every, 'out', 'ir')} of {count(every, 'play', 'q', 'out', 'ir')}" and count(every, "out", "ir") > 0
    assert rows["Weeks on injured reserve"] == str(count(every, "ir")) and rows["Weeks played while listed"] == str(count(every, "q"))
    for s, v in states.items():
        got = page.eval_on_selector_all(f"[data-hrow='{s}'] .pf-sq", "els => els.map((e) => [...e.classList].find((c) => c.startsWith('is-')).slice(3))")
        assert got == [x or "none" for x in v], s
    assert texts(page, ".pf-hkey li") == ["Played", "Played while listed", "Out", "Injured reserve", "Bye or didn't play"]


def test_health_squares_named(open_page):
    """3.9.7.1: a square gives its season, week and state in words on hover, on tap, from the keyboard and to a screen reader."""
    pid = injured_quarterback()
    me = profile(pid)
    season = next(s for s, v in sorted(me["seasons"].items()) if any(line["state"] in ("out", "ir") for line in v["log"]))
    line = next(x for x in me["seasons"][season]["log"] if x["state"] in ("out", "ir"))
    page = open_player(open_page, pid)
    read = page.locator("[data-hread]")
    assert read.inner_text() == "Pick a square to see the week."
    square = page.locator(f"[data-sq='{season}-{line['w']}']")
    want = f"{season}, Week {line['w']}: {STATE_WORDS[line['state']]}"
    assert square.get_attribute("aria-label") == want and square.get_attribute("role") == "img"
    square.click()
    assert read.inner_text() == want and page.locator(".pf-sq.is-on").count() == 1
    row = page.locator(f"[data-hrow='{season}']")
    row.focus()
    page.keyboard.press("ArrowRight")
    after = me["seasons"][season]["log"][min(len(me["seasons"][season]["log"]) - 1, line["w"])]
    assert read.inner_text() == f"{season}, Week {after['w']}: {STATE_WORDS[after['state']]}"
    last = me["seasons"][season]["log"][-1]["w"]
    page.locator(f"[data-sq='{season}-{last}']").hover()
    assert read.inner_text().startswith(f"{season}, Week {last}: ")


# -- Stats ---------------------------------------------------------------------------------------------------------------------

def test_stats_card(open_page):
    """3.9.8: the Seasons view, newest first with each season's WAR and position rank, and the Games view with his last three games."""
    pid = running_back()
    me = profile(pid)
    page = open_player(open_page, pid)
    head = texts(page, "[data-table='seasons'] thead th")
    assert head == ["Season", "Manager", "G", "GS", "PPG", "Pts", "Car", "Rush Yd", "Rush TD", "Tgt", "Rec", "Rec Yd", "Rec TD", "WAR", "Rank"]
    body = page.eval_on_selector_all("[data-table='seasons'] tbody tr", "els => els.map((r) => [...r.cells].map((c) => c.innerText.trim()))")
    seasons = sorted(me["seasons"], reverse=True)
    assert [r[0] for r in body if r[0]] == seasons
    for s in seasons:
        rows = [r for r in body if r[0] == s]
        v = me["seasons"][s]
        if len(v["rows"]) == 1:
            assert rows[0][2] == str(v["rows"][0]["games"]) and rows[0][13] == f"{v['rows'][0]['war']:.2f}" and rows[0][14] == f"{me['position']}{v['pos_rank']}"
            assert rows[0][6:13] == [str(round(x)) for x in v["totals"]]
    page.click("[data-pview='games']")
    games = page.eval_on_selector_all("[data-table='games'] tbody tr", "els => els.map((r) => [...r.cells].map((c) => c.innerText.trim()))")
    played = [(s, line) for s in seasons for line in reversed(me["seasons"][s]["log"]) if line["state"] in ("play", "q")][:3]
    assert len(games) == len(played) == 3
    for row, (s, line) in zip(games, played):
        assert row[0] == f"Week {line['w']}, {s}" and row[1] == line["opp"] and row[3] == f"{line['pts']:.1f}" and row[4:4 + len(line["st"])] == [str(round(x)) for x in line["st"]]
    assert page.locator("[data-pview='games']").get_attribute("aria-pressed") == "true"


def test_stint_rows(open_page):
    """3.9.8.1: a row for each Manager and one for free agent weeks; the rows add up to his season."""
    pid, season = two_managers()
    me = profile(pid)
    rows = me["seasons"][season]["rows"]
    page = open_player(open_page, pid)
    drawn = page.eval_on_selector_all(f"[data-table='seasons'] tr[data-srow='{season}']", "els => els.map((r) => [...r.cells].map((c) => c.innerText.trim()))")
    assert len(drawn) == len(rows) + 1 and len(rows) >= 2                                  # and the season total (3.9.8.3)
    drawn = drawn[:-1]
    names_ = name_of()
    assert [r[1] for r in drawn] == [names_[x["manager"]] if x["manager"] else "Free agent" for x in rows]
    assert sum(int(r[2]) for r in drawn) == sum(x["games"] for x in rows) == me["seasons"][season]["games"]
    assert abs(sum(float(r[-2].replace("−", "-")) for r in drawn) - sum(x["war"] for x in rows)) < 0.011
    assert [bool(r[0]) for r in drawn] == [True] + [False] * (len(rows) - 1)               # the season is written once


def test_season_total_row(open_page):
    """3.9.8.3: a season with two or more rows ends with its total; a season with one row has none."""
    pid, season = two_managers()
    me = profile(pid)
    s = me["seasons"][season]
    page = open_player(open_page, pid)
    total = page.locator(f"[data-table='seasons'] tr[data-srow='{season}'][data-total]")
    assert total.count() == 1
    cells = total.evaluate("r => [...r.cells].map((c) => c.innerText.trim())")
    n = len(me["columns"])
    assert cells[0] == "" and cells[1] == "Season total" and cells[2] == str(s["games"]) and cells[3] == str(sum(r["starts"] for r in s["rows"]))
    assert cells[4] == f"{s['ppg']:.1f}" and cells[5] == f"{s['points']:.1f}" and cells[6:6 + n] == [str(round(x)) for x in s["totals"]] and float(cells[6 + n].replace("−", "-")) == pytest.approx(s["war"], abs=0.005)
    last = page.locator(f"[data-table='seasons'] tr[data-srow='{season}']").last
    assert last.get_attribute("data-total") is not None                                    # below his rows
    singles = [x for x, v in me["seasons"].items() if len(v["rows"]) == 1]
    for one in singles:
        assert page.locator(f"[data-table='seasons'] tr[data-srow='{one}'][data-total]").count() == 0
    solo = open_player(open_page, running_back())
    assert solo.locator("[data-table='seasons'] tr[data-total]").count() == sum(1 for v in profile(running_back())["seasons"].values() if len(v["rows"]) > 1)
    phone = open_player(open_page, pid, width=PHONE)
    assert phone.locator(f"details[data-srow='{season}'][data-total] .pf-l2").inner_text() == "Season total"


def test_season_leads_marked(open_page):
    """3.9.8.4: a value he led his position in is blue and bold; WAR is drawn like the other values; the line under the
    table says what the mark means."""
    pid = running_back()
    me = profile(pid)
    season = next(s for s, v in sorted(me["seasons"].items(), reverse=True) if v["leads"] and len(v["rows"]) == 1)
    leads = set(me["seasons"][season]["leads"])
    page = open_player(open_page, pid)
    keys = ["season", "manager", "g", "gs", "ppg", "points"] + me["columns"] + ["war", "rank"]
    row = page.locator(f"[data-table='seasons'] tr[data-srow='{season}']").first
    marked = row.evaluate("r => [...r.cells].map((c) => Boolean(c.querySelector('[data-lead]')))")
    assert {k for k, on in zip(keys, marked) if on} == leads and leads
    lead = row.locator("[data-lead]").first
    weight, colour, plain = lead.evaluate("""e => { const cs = getComputedStyle(e), row = e.closest('tr');
      const other = [...row.cells].find((c) => !c.querySelector('[data-lead]') && /^[0-9.]+$/.test(c.innerText.trim()));
      return [Number(cs.fontWeight), cs.color, getComputedStyle(other).color]; }""")
    assert weight >= 700 and colour != plain                                              # bold, and not the plain text colour
    assert "Led every running back that season" == lead.get_attribute("title")
    assert page.locator("[data-table='seasons'] .is-up, [data-table='seasons'] .is-down").count() == 0       # WAR is drawn like the other values
    other = next((s for s, v in me["seasons"].items() if "war" not in v["leads"] and len(v["rows"]) == 1), None)
    if other:
        war_cell = page.locator(f"[data-table='seasons'] tr[data-srow='{other}'] td").nth(len(keys) - 2)
        assert war_cell.locator("strong").count() == 0 and war_cell.evaluate("e => getComputedStyle(e).color") == plain
    assert " ".join(page.locator(".pf-leadnote").inner_text().split()) == "Blue and bold: he led every running back that season."
    phone = open_player(open_page, pid, width=PHONE)
    first = phone.locator(f"details[data-srow='{season}']").first
    first.locator("summary").click()
    labels = dict(first.evaluate("e => [...e.querySelectorAll('.pf-line div')].map((d) => [d.querySelector('dt').innerText, Boolean(d.querySelector('[data-lead]'))])"))
    assert sum(labels.values()) == len(leads & set(me["columns"]))


def test_stats_on_a_phone(open_page):
    """3.9.8.2: five columns a row on a phone; a tap opens the full stat line; no sideways scroll."""
    pid = running_back()
    me = profile(pid)
    page = open_player(open_page, pid, width=PHONE)
    assert page.locator("[data-card='stats'] table").count() == 0
    first = page.locator("[data-card='stats'] details.pf-lrow").first
    assert first.locator(".pf-lsum > span").count() == 5 and first.locator(".pf-line").is_hidden()
    assert texts(page, "[data-card='stats'] .pf-lhead span") == ["Season", "Manager", "G", "PPG", "WAR"]
    first.locator("summary").click()
    season = sorted(me["seasons"])[-1]
    pairs = dict(first.evaluate("e => [...e.querySelectorAll('.pf-line div')].map((d) => [d.querySelector('dt').innerText, d.querySelector('dd').innerText])"))
    assert first.locator(".pf-line").is_visible() and list(pairs) == ["Car", "Rush Yd", "Rush TD", "Tgt", "Rec", "Rec Yd", "Rec TD"]
    if len(me["seasons"][season]["rows"]) == 1:
        assert list(pairs.values()) == [str(round(x)) for x in me["seasons"][season]["totals"]]
    assert first.locator("summary").bounding_box()["height"] >= 48
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")


# -- Game Log --------------------------------------------------------------------------------------------------------------------

def test_game_log(open_page):
    """3.9.9: one row a scored week with opponent, slot, points, the stat line and WPA where stored."""
    pid = running_back()
    s = profile(pid)["seasons"][current()]
    page = open_player(open_page, pid, "&tab=log")
    assert page.locator("#pf-tabs a[aria-current='page']").inner_text() == "Game Log" and page.locator("#pf-profile").is_hidden()
    rows = page.eval_on_selector_all("[data-table='log'] tbody tr", "els => els.map((r) => [...r.cells].map((c) => c.innerText.trim()))")
    assert len(rows) == len(s["log"]) >= len(hub()["weeks"])
    weekly = next(p for p in hub()["players"] if p["id"] == pid)["weekly"]
    for row, line, score in zip(rows, s["log"], weekly):                                          # the regular season: the hub's weekly points
        assert row[0].startswith(f"Week {line['w']}")
        if line["state"] in ("play", "q"):
            assert row[1] == line["opp"] and row[3] == f"{score:.1f}" and row[5:5 + len(line["st"])] == [str(round(x)) for x in line["st"]]
            assert row[4] == f"RB{line['rk']}" and line["rk"] >= 1                                 # his rank at the position that week
            assert row[2] == ({"bench": "Bench", "ir": "IR slot", "taxi": "Taxi squad"}.get(line["slot"], line["slot"]) if line["mgr"] and line["slot"] else row[2])
            if "wpa" in line:
                assert row[-1].replace("−", "-").replace("+", "") == f"{line['wpa']:.3f}".replace("-0.000", "0.000") or float(row[-1].replace("−", "-")) == pytest.approx(line["wpa"], abs=0.0006)
    head = texts(page, "[data-table='log'] thead th")
    assert head[-1] == "WPA" and head[:5] == ["Week", "Opp", "Slot", "Pts", "Rank"]
    best = max((line for line in s["log"] if "pts" in line), key=lambda line: line["pts"])
    assert best["rk"] <= min(line["rk"] for line in s["log"] if "pts" in line) + 40             # a big week ranks near the top
    phone = open_player(open_page, pid, "&tab=log", width=PHONE)
    assert texts(phone, "[data-card='log'] .pf-lhead span") == ["Week", "Opp", "Slot", "Pts", "Rank"]
    first = next(line for line in s["log"] if "pts" in line)
    assert phone.locator(f"details[data-week='{first['w']}'] .pf-l5").inner_text() == f"RB{first['rk']}"
    earlier = sorted(profile(pid)["seasons"])[0]
    old = open_player(open_page, pid, f"&tab=log&season={earlier}")
    assert "WPA" not in texts(old, "[data-table='log'] thead th")                                  # stored from 2026
    slots = set(old.eval_on_selector_all("[data-table='log'] tbody tr:not(.is-out) td:nth-child(3)", "els => els.map((e) => e.innerText.trim())"))
    assert slots <= {"Started", "Bench", "Free agent"} and slots


def test_game_log_week_not_played(open_page):
    """3.9.9.1: a week he did not play says why and holds no numbers."""
    pid = injured_quarterback()
    me = profile(pid)
    season = next(s for s, v in sorted(me["seasons"].items()) if any(line["state"] == "ir" for line in v["log"]) or any(line["state"] == "out" for line in v["log"]))
    page = open_player(open_page, pid, f"&tab=log&season={season}")
    words = {"out": "Out", "ir": "Injured reserve", "": "Bye or didn't play"}
    for line in me["seasons"][season]["log"]:
        row = page.locator(f"[data-table='log'] tr[data-week='{line['w']}']")
        if line["state"] in ("play", "q"):
            continue
        cells = row.evaluate("r => [...r.cells].map((c) => c.innerText.trim())")
        assert len(cells) == 2 and cells[1] == words[line["state"]], cells
    phone = open_player(open_page, pid, f"&tab=log&season={season}", width=PHONE)
    assert phone.locator(".pf-lrow.is-out .pf-lwhy").count() == sum(1 for line in me["seasons"][season]["log"] if line["state"] not in ("play", "q"))


def test_game_log_filter(open_page):
    """3.9.9.2: All Weeks, Regular Season or Playoffs, kept in the address; a season short of its playoffs says so."""
    pid = running_back()
    me = profile(pid)
    done = next(s for s, v in sorted(me["seasons"].items()) if any(line["po"] for line in v["log"]))
    log = me["seasons"][done]["log"]
    page = open_player(open_page, pid, f"&tab=log&season={done}")
    weeks = lambda: page.eval_on_selector_all("[data-table='log'] tbody tr", "els => els.map((r) => Number(r.dataset.week))")
    assert texts(page, ".pf-weeks button") == ["All Weeks", "Regular Season", "Playoffs"] and weeks() == [line["w"] for line in log]
    page.click("[data-weeks='playoffs']")
    assert weeks() == [line["w"] for line in log if line["po"]] and "weeks=playoffs" in page.url and page.locator(".pf-po").count() >= 1
    page.click("[data-weeks='regular']")
    assert weeks() == [line["w"] for line in log if not line["po"]] and "weeks=regular" in page.url
    page.click("[data-weeks='all']")
    assert "weeks=" not in page.url
    if not any(line["po"] for line in me["seasons"][current()]["log"]):
        now = open_player(open_page, pid, "&tab=log&weeks=playoffs")
        assert "playoffs have not started" in now.locator("[data-log-none]").inner_text() and now.locator("[data-table='log']").count() == 0


# -- phone layout and text fit -----------------------------------------------------------------------------------------------

def test_profile_on_a_phone(open_page):
    """3.9.10: one column, Fantasy Ratings first, Personal Details behind a row, no sideways scroll."""
    page = open_player(open_page, running_back(), width=PHONE)
    order = page.eval_on_selector_all("#pf-profile > [data-card]", "els => els.map((e) => [e.dataset.card, Math.round(e.getBoundingClientRect().top), Math.round(e.getBoundingClientRect().left)])")
    assert [c for c, _, _ in order] == ["ratings", "details", "summary", "nfl", "health", "stats"]
    assert [t for _, t, _ in order] == sorted(t for _, t, _ in order) and len({left for _, _, left in order}) == 1
    details = page.locator("details[data-card='details']")
    assert details.locator(".pf-dl").is_hidden() and details.locator("summary").bounding_box()["height"] >= 48
    details.locator("summary").click()
    assert details.locator(".pf-dl").is_visible() and details.locator(".pf-kv").count() == 12
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    assert open_player(open_page, running_back()).locator("details[data-card='details']").count() == 0      # a plain card when wide


FIT_CASES = [(e, w) for e, w in engine_cases()]


def _fit(page, where: str) -> None:
    found = measure(page)
    assert_inside(found, where)
    assert_clear(found, where)
    assert_whole(found, where)
    assert found["over"] == 0, f"{found['over']} texts marked data-fit=\"over\", {where}"


@pytest.mark.parametrize("engine,width", FIT_CASES, indirect=["engine"])
def test_profile_text_fit(open_page, engine, width):
    """3.9.12: at every standard width, with the stored data for four Players and with the longest stored values and
    the wider font, no text leaves its card (3.8.13), touches other text (3.8.13.1) or is cut off (3.8.13.2)."""
    cases = [(running_back(), "now", ""), (running_back(), "now", "&tab=log"), (injured_quarterback(), "now", ""), (defence(), "now", ""), (few_games(), "now", ""),
             (most_of_one_honour(), "now", ""), (most_of_one_honour(), "longest", ""), (running_back(), "longest", ""), (running_back(), "longest", "&tab=log")]
    for pid, state, query in cases:
        page = open_player(open_page, pid, query, width, state, wide=state == "longest")
        if width < 700:                                                     # everything a tap can open is measured open
            for summary in page.locator("details[data-card='details'] > summary, [data-card] details.pf-lrow > summary").all()[:3]:
                summary.click()
        elif not query:
            found = measure(page)
            where = f"{pid} Games view, {state} at {width} px in {engine}"
            page.click("[data-pview='games']")
            page.wait_for_timeout(100)
            for check in (assert_inside, assert_clear, assert_whole):
                check(measure(page), where)
            page.click("[data-pview='seasons']")
        page.wait_for_timeout(150)
        _fit(page, f"Player {pid}{' Game Log' if query else ''}, {state} at {width} px in {engine}{' with the wide font' if state == 'longest' else ''}")
        page.close()


def _later_tab_cases():
    """The League Journey, Against Managers and Compare tabs (next-players-c design.md, decision 9)."""
    back = running_back()
    others = [n["id"] for n in names() if n["position"] in ("RB", "WR") and n["id"] != back and (profile(n["id"])["seasons"].get(current()) or {"pct": None})["pct"]][:2]
    trio = f"&tab=compare&vs={others[0]},{others[1]}"
    return [(back, "now", "&tab=journey", LEAGUE), (back, "now", "&tab=against", LEAGUE), (back, "now", trio, LEAGUE), (back, "now", "&tab=compare", LEAGUE),
            (back, "now", f"&tab=compare&vs={few_games()},{back}", LEAGUE), (longest_journey(), "now", "&tab=journey", "redraft"), (never_started(), "now", "&tab=against", LEAGUE),
            (back, "longest", "&tab=journey", LEAGUE), (back, "longest", "&tab=against", LEAGUE), (back, "longest", trio, LEAGUE), (longest_journey(), "longest", "&tab=journey", "redraft")]


@pytest.mark.parametrize("engine,width", FIT_CASES, indirect=["engine"])
def test_profile_tabs_text_fit(open_page, engine, width):
    """3.9.12 over the three later tabs: the stored data, the busiest journey, and the longest stored values with
    the wider font; rows that open are measured open."""
    for pid, state, query, league in _later_tab_cases():
        page = open_player(open_page, pid, query, width, state, wide=state == "longest", league=league)
        if "compare" in query:
            page.wait_for_selector("body[data-compare-ready='true']", state="attached")
        if "against" in query:
            for opener in page.locator("details[data-against] > summary, button[data-arow]").all()[:2]:
                opener.click()
        page.wait_for_timeout(150)
        _fit(page, f"Player {pid} ({league}) {query}, {state} at {width} px in {engine}{' with the wide font' if state == 'longest' else ''}")
        page.close()
