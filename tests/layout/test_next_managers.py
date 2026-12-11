"""The Managers tab at /next/ (manager-club-page 4.16 and children; next-managers-a design.md).

Each test serves the league's real files, edited into one state where needed (tests/layout/managers_states.py),
and checks what the page draws against values worked out here from the same files. The text fit test (4.16.7)
measures every piece of drawn text with tests/layout/textfit.py. No test lets the page reach Sleeper's image server.
"""

from __future__ import annotations

import copy
import re

import pytest

from tests.layout.conftest import engine_cases
from tests.layout.controls import LEAGUE
from tests.layout.managers_states import (LONG_NAME, MIN_GAMES, current_ids, former_ids, install_managers, manager, managers, name_of, roster_war, teams, with_medals,
                                          with_rival, with_small_sample, with_tiers, without_medals)
from tests.layout.players_states import hub, read
from tests.layout.textfit import assert_clear, assert_inside, assert_whole, measure

WIDE, PHONE = 1280, 390
FORMER_ONE_SEASON = "795789754338783232"      # held a dynasty roster in 2022 only (history-page 4.14.5's scenario)
TOKEN_JS = """(name) => { const s = document.createElement('span'); s.style.color = `var(--${name})`; document.body.appendChild(s);
  const c = getComputedStyle(s).color; s.remove(); return c; }"""


def open_managers(open_page, query: str = "", width: int = WIDE, state: str = "now", wide: bool = False, league: str = LEAGUE, edit=None, ready: str | None = None):
    page, _ = open_page(f"next/managers.html?league={league}{query}", width)
    if edit:
        body = copy.deepcopy(read(f"{league}/managers.json"))
        edit(body)
        page.route(re.compile(rf"/data/{league}/managers\.json"), lambda route: route.fulfill(status=200, json=body))
    install_managers(page, state, wide, ready)
    return page


def open_club(open_page, uid: str, tab: str = "", **kw):
    return open_managers(open_page, f"&manager={uid}{f'&tab={tab}' if tab else ''}", **kw)


def texts(page, selector: str) -> list[str]:
    return [" ".join((t or "").split()) for t in page.locator(selector).all_text_contents()]


def squash(text: str) -> str:
    return " ".join((text or "").split())


def rec(r: dict) -> str:
    return f"{r['wins']}–{r['losses']}" + (f"–{r['ties']}" if r.get("ties") else "")


def pct(v: float) -> str:
    return "<1%" if 0 < v < 0.01 else ">99%" if 0.99 < v < 1 else f"{int(v * 100 + 0.5)}%"      # halves round up, as the page's Math.round


def signed(v: float, d: int) -> str:
    t = f"{abs(v):.{d}f}"
    return t if float(t) == 0 else f"{'−' if v < 0 else '+'}{t}"


def ordinal(n: int) -> str:
    return f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def token(page, name: str) -> str:
    return page.evaluate(TOKEN_JS, name)


def figs(page, selector: str, key: str) -> dict[str, str]:
    return dict(page.eval_on_selector_all(selector, f"els => els.map((e) => [e.dataset.{key}, e.querySelector('dd, .mw-v').innerText.trim()])"))


# -- the page, its address and the wall ------------------------------------------------------------------------------------

def test_managers_page(open_page):
    """4.16: the wall of the shown league; a card opens that Manager's club page on Overview."""
    page = open_managers(open_page)
    assert page.locator("h1.page-title").inner_text() == "Managers" and page.locator(".placeholder").count() == 0
    assert page.locator(".tab-link[aria-current]").inner_text().strip() == "Managers"
    assert page.locator(".mw-card:not(.is-former)").count() == 12 and page.locator(".mw-card.is-former").count() == 4
    first = current_ids()[0]
    page.click(f".mw-card[data-wall='{first}']")
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{first}-overview']", state="attached")
    assert f"manager={first}" in page.url and "tab=" not in page.url
    assert page.locator("h1.mg-name").inner_text() == manager(first)["name"]
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Overview" and page.locator("#mg-wall").is_hidden()
    assert page.locator(".tab-link[aria-current]").inner_text().strip() == "Managers"
    page.go_back()
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-wall']", state="attached")
    assert page.locator("#mg-club").is_hidden() and page.locator(".mw-card").count() == 16


def test_club_page_address(open_page):
    """4.16.1: the Manager and the open tab are in the address and survive a reload."""
    uid = current_ids()[2]
    page = open_club(open_page, uid, "h2h")
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Head to Head" and page.locator("#mg-overview").is_hidden()
    page.reload()
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-h2h']", state="attached")
    assert "tab=h2h" in page.url and page.locator("h1.mg-name").inner_text() == manager(uid)["name"] and page.locator("[data-card='h2h']").is_visible()
    page.click("#mg-tabs a[data-mtab='overview']")
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-overview']", state="attached")
    assert "tab=" not in page.url and f"manager={uid}" in page.url and page.locator("#mg-h2h").is_hidden()
    page.go_back()
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-h2h']", state="attached")
    for tab, name, card in (("players", "Players", "grid"), ("records", "Records", "report"), ("trades", "Trades", "trades"), ("drafts", "Drafts", "picks")):
        page = open_club(open_page, uid, tab)
        page.reload()
        page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-{tab}']", state="attached")
        assert f"tab={tab}" in page.url and page.locator("#mg-tabs a[aria-current='page']").inner_text() == name and page.locator(f"[data-card='{card}']").is_visible()
    page = open_club(open_page, uid, "nonsense")                            # an unknown tab opens Overview
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Overview"


def test_unknown_manager(open_page):
    """4.16.1.1: a Manager of the other league only gets one line and a link to the wall."""
    other = next(m["user_id"] for m in managers("redraft") if m["user_id"] not in name_of())
    page = open_club(open_page, other, ready="body[data-managers-ready='unknown']")
    assert page.locator("#mg-empty h1").inner_text() == "Manager Not Found"
    assert "No Manager of this league has that address." in page.locator("#mg-empty .px-none").inner_text()
    assert page.locator("#mg-club").is_hidden() and page.locator("#mg-wall").is_hidden() and page.locator("[data-card]:visible").count() == 0
    link = page.locator("#mg-empty a.px-link")
    assert link.inner_text() == "All Managers" and link.get_attribute("href") == f"managers.html?league={LEAGUE}"


def test_wall(open_page):
    """4.16.2: one card a current Manager in standings order, with the league file's record and Playoff Forecast."""
    page = open_managers(open_page)
    order = current_ids()
    assert page.eval_on_selector_all("[data-wallgroup='current'] .mw-card", "els => els.map((e) => e.dataset.wall)") == order
    team = teams()
    for i, uid in enumerate(order):
        m, card = manager(uid), page.locator(f".mw-card[data-wall='{uid}']")
        assert card.evaluate("e => e.tagName") == "A" and f"manager={uid}" in card.get_attribute("href") and f"league={LEAGUE}" in card.get_attribute("href")
        assert card.get_attribute("style") == f"--mc:var(--mgr-{m['colour']})" and card.evaluate("e => getComputedStyle(e).borderTopColor") == token(page, f"mgr-{m['colour']}")
        assert card.locator(".mw-name").inner_text() == m["name"] and card.locator(".mw-team").inner_text() == (m["team_name"] or "").strip()
        assert card.locator(".mw-place span[aria-hidden]").inner_text() == ordinal(i + 1)
        shown = figs(page, f".mw-card[data-wall='{uid}'] .mw-fig", "wfig")
        assert shown == {"record": rec(team[uid]), "playoffs": pct(team[uid]["playoffs"]), "elo": str(round(m["rating"]["mu"])), "alltime": rec(m["all_time"])}, m["name"]
        assert texts(page, f".mw-card[data-wall='{uid}'] .mg-res") == m["form"] and len(m["form"]) <= 5
    assert page.locator(".mw-card .mgn, .mw-card a").count() == 0          # the card is one link: its name is plain text


def test_wall_former_managers(open_page):
    """4.16.2.1: former Managers under their own heading, grey, with their seasons and record; none in redraft."""
    page = open_managers(open_page)
    assert page.locator("h2.mw-h").inner_text() == "Former Managers"
    cards = page.locator("[data-wallgroup='former'] .mw-card.is-former")
    assert sorted(page.eval_on_selector_all("[data-wallgroup='former'] .mw-card", "els => els.map((e) => e.dataset.wall)")) == sorted(former_ids()) and cards.count() == 4
    assert page.evaluate("document.querySelector('h2.mw-h').compareDocumentPosition(document.querySelector('[data-wallgroup=current]')) & Node.DOCUMENT_POSITION_PRECEDING") > 0
    for uid in former_ids():
        m, card = manager(uid), page.locator(f".mw-card[data-wall='{uid}']")
        n = len(m["history"]["finishes"])
        seasons = m["first"] if m["first"] == m["last"] else f"{m['first']} to {m['last']}"
        assert card.locator(".mw-name").inner_text() == m["name"] and card.locator(".mw-team").inner_text() == f"{seasons} · {n} season{'' if n == 1 else 's'}"
        assert card.locator("[data-wfig='alltime'] .mw-v").inner_text() == rec(m["all_time"]) and f"manager={uid}" in card.get_attribute("href")
        assert card.evaluate("e => getComputedStyle(e).borderTopColor") == token(page, "mgr-former")
    page = open_managers(open_page, league="redraft")
    assert page.locator(".mw-card").count() == 12 and page.locator("h2.mw-h").count() == 0 and page.locator("[data-wallgroup='former']").count() == 0


def test_wall_on_a_phone(open_page):
    """4.16.2.2: below 700 px the wall is a list, a row a Manager, 48 px or more, and nothing scrolls sideways."""
    page = open_managers(open_page, width=360)
    boxes = page.eval_on_selector_all(".mw-card", "els => els.map((e) => { const r = e.getBoundingClientRect(); return [r.height, r.left, r.right]; })")
    assert len(boxes) == 16 and min(b[0] for b in boxes) >= 48
    assert len({round(b[1]) for b in boxes}) == 1 and len({round(b[2]) for b in boxes}) == 1, "one column"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    uid = current_ids()[0]
    card = page.locator(f".mw-card[data-wall='{uid}']")
    for part in (".mw-place", ".mw-name", ".mg-form", "[data-wfig='record']", "[data-wfig='playoffs']"):
        assert card.locator(part).is_visible(), part
    for part in (".mw-team", "[data-wfig='elo']", "[data-wfig='alltime']"):
        assert card.locator(part).is_hidden(), part
    assert card.evaluate("e => getComputedStyle(e).borderLeftColor") == token(page, f"mgr-{manager(uid)['colour']}")


# -- the club page's top bar, tabs and picker --------------------------------------------------------------------------------

def test_club_top_bar(open_page):
    """4.16.3: a band in the Manager's colour, the name, the Team Name and first season, and four figures from the Manager file."""
    uid = with_rival()
    m = manager(uid)
    page = open_club(open_page, uid)
    assert page.locator(".mg-band").evaluate("e => getComputedStyle(e).backgroundColor") == token(page, f"mgr-{m['colour']}")
    assert page.locator("h1.mg-name").inner_text() == m["name"]
    assert page.locator(".mg-sub").inner_text() == f"{m['team_name']}, since {m['first']}"
    finals = [f for f in m["history"]["finishes"] if f["final"]]
    assert figs(page, ".mg-fig", "fig") == {"alltime": rec(m["all_time"]), "playoffs": f"{len(m['history']['honours'].get('playoffs', []))} of {len(finals)}",
                                            "elo": str(round(m["rating"]["mu"])), "rival": m["rival"]["name"]}
    assert texts(page, ".mg-fig dt") == ["All Time", "Playoffs", "ELO", "Rival"]
    rival = page.locator(".mg-fig[data-fig='rival'] a.mg-link")
    assert f"manager={m['rival']['user_id']}" in rival.get_attribute("href")
    # the logo is refused by the test: the initials show in its place
    assert page.locator(".mg-logo.is-none .mg-ini").inner_text() == "".join(w[0] for w in m["name"].split()[:2]).upper()
    assert page.locator("#mg-tabs a[aria-current='page']").evaluate("e => getComputedStyle(e).boxShadow").startswith(token(page, f"mgr-{m['colour']}"))


def test_title_and_toilet_bowl_medals(open_page):
    """4.16.3.3: a Champion medal a title and a Toilet Bowl medal a toilet bowl, each named with its season."""
    uid = with_medals("redraft")
    m = manager(uid, "redraft")
    page = open_club(open_page, uid, league="redraft")
    names = page.eval_on_selector_all(".mg-medals .mg-medal", "els => els.map((e) => [e.dataset.honour, e.getAttribute('aria-label'), e.getAttribute('role'), e.querySelector('svg').dataset.medal])")
    expected = [["champion", f"{s} Champion", "img", "champion"] for s in m["banners"]["champion"]] + [["toilet_bowl", f"{s} Toilet Bowl", "img", "toilet_bowl"] for s in m["banners"]["toilet_bowl"]]
    assert names == expected and len(expected) >= 2
    assert page.locator(".mg-medals").get_attribute("aria-label") == "Titles and toilet bowls"
    shapes = dict(page.eval_on_selector_all(".mg-medals svg", "els => els.map((e) => [e.dataset.medal, e.dataset.shape])"))
    assert shapes == {"champion": "crest", "toilet_bowl": "coin"}, "a toilet bowl is a coin, never the title's crest"
    order = page.evaluate("""() => { const pos = (s) => document.querySelector(s).getBoundingClientRect(); return [pos('.mg-name').left, pos('.mg-medals').left, pos('.mg-figs').left]; }""")
    assert order == sorted(order), "the medals sit between the name and the figures"
    plain = without_medals()
    page = open_club(open_page, plain)
    assert page.locator(".mg-medals").count() == 0 and page.locator(".mg-medal").count() == 0 and page.locator(".mg-fig").count() == 4


def test_manager_picker(open_page):
    """4.16.3.1: every Manager, current Managers first; a pick opens that Manager on the tab already open."""
    a, b = current_ids()[0], current_ids()[5]
    page = open_club(open_page, a, "h2h")
    options = page.eval_on_selector_all("#mg-pick select option", "els => els.map((e) => [e.value, e.textContent])")
    who = name_of()
    assert options == [[u, who[u]] for u in current_ids()] + [[m["user_id"], f"{m['name']} (former)"] for m in sorted((manager(u) for u in former_ids()), key=lambda m: (-int(m["last"]), m["name"]))]
    assert page.locator("#mg-pick select").input_value() == a and page.locator("#mg-pick .rb-select-k").inner_text() == "Manager"
    page.select_option("#mg-pick select", b)
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{b}-h2h']", state="attached")
    assert f"manager={b}" in page.url and "tab=h2h" in page.url and page.locator("h1.mg-name").inner_text() == who[b]
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Head to Head" and page.locator("#mg-pick select").input_value() == b
    page.click("#mg-pick a.mg-all")
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-wall']", state="attached")
    assert "manager=" not in page.url and page.locator(".mw-card").count() == 16


def test_six_open_tabs(open_page):
    """4.16.3.2: six tabs in order, each a link that opens its tab; another Manager keeps the open tab."""
    uid, other = current_ids()[0], current_ids()[1]
    page = open_club(open_page, uid)
    names = ["Overview", "Head to Head", "Players", "Records", "Trades", "Drafts"]
    assert texts(page, "#mg-tabs .px-tab") == names == texts(page, "#mg-tabs a.px-tab")
    assert page.locator("#mg-tabs .is-soon, #mg-tabs [aria-disabled]").count() == 0, "none is greyed out"
    for key, name in zip(["overview", "h2h", "players", "records", "trades", "drafts"], names):
        page.click(f"#mg-tabs a[data-mtab='{key}']")
        page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-{key}']", state="attached")
        assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == name
        shown = page.eval_on_selector_all("#mg-club > div[id^='mg-']:not(.mg-tabrow)", "els => els.filter((e) => !e.hidden && e.id !== 'mg-tabs' && e.id !== 'mg-pick').map((e) => e.id)")
        assert shown == [{"overview": "mg-overview", "h2h": "mg-h2h", "players": "mg-players", "records": "mg-records", "trades": "mg-trades", "drafts": "mg-drafts"}[key]]
    page.click("#mg-tabs a[data-mtab='trades']")
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-trades']", state="attached")
    page.select_option("#mg-pick select", other)
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{other}-trades']", state="attached")
    assert "tab=trades" in page.url and page.locator("h1.mg-name").inner_text() == manager(other)["name"] and page.locator("#mg-trades").is_visible()


# -- Overview ----------------------------------------------------------------------------------------------------------------

def test_overview_tab(open_page):
    """4.16.4: a current Manager's Overview has four cards."""
    page = open_club(open_page, current_ids()[0])
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Overview"
    assert sorted(page.eval_on_selector_all("#mg-overview [data-card]", "els => els.map((e) => e.dataset.card)")) == ["every", "legends", "roster", "season"]
    assert texts(page, "#mg-overview h2.mg-h")[:3] == ["This Season", "Roster", "Every Season"] and page.locator("[data-card='legends'] h2.mg-h .tx-long").inner_text() == "Club Legends"
    assert page.locator("[data-card='legends'] .tx-tip").text_content().startswith("A Legend has three seasons here in the top third")
    left = page.eval_on_selector_all("#mg-overview [data-card]", "els => Object.fromEntries(els.map((e) => [e.dataset.card, Math.round(e.getBoundingClientRect().left)]))")
    assert left["roster"] < left["season"] == left["every"] == left["legends"], "a long roster beside the other three at 1280 px"


def test_overview_columns_are_even(open_page):
    """4.16.4.6: at 1160 px and wider the two columns end within 250 px of each other for every current Manager; a
    short roster has Club Legends across the page below, its tiers side by side."""
    for league in (LEAGUE, "redraft"):
        page = None
        for uid in current_ids(league):
            if page is None:
                page = open_club(open_page, uid, league=league)
            else:
                page.goto(page.url.split("&manager=")[0] + f"&manager={uid}")
                page.wait_for_selector(f"body[data-managers-ready='{league}-{uid}-overview']", state="attached")
                page.wait_for_timeout(150)
            box = page.eval_on_selector_all("#mg-overview [data-card]", "els => Object.fromEntries(els.map((e) => { const r = e.getBoundingClientRect(); return [e.dataset.card, [Math.round(r.left), Math.round(r.bottom), Math.round(r.width)]]; }))")
            long = len(manager(uid, league)["roster"]) >= 18
            right = box["legends"][1] if long else box["every"][1]
            assert abs(box["roster"][1] - right) <= 250, (league, name_of(league)[uid], box)
            if long:
                assert box["legends"][0] == box["season"][0]
            else:
                assert box["legends"][0] == box["roster"][0] and box["legends"][2] > box["roster"][2], "Club Legends across the page"
                tops = page.eval_on_selector_all("[data-card='legends'] .ml-tier", "els => els.map((e) => Math.round(e.getBoundingClientRect().top))")
                assert len(set(tops)) == 1 and len(tops) == 3, "the three tiers side by side"


def _hub_ranks(league: str = LEAGUE) -> dict[str, tuple[float, int]]:
    out, groups = {}, {}
    for p in hub(league=league)["players"]:
        groups.setdefault(p["position"], []).append(p)
    for rows in groups.values():
        for i, p in enumerate(sorted(rows, key=lambda p: -p["war"]), 1):
            out[str(p["id"])] = (p["war"], i)
    return out


def test_roster_card(open_page):
    """4.16.4.5: the whole roster in the file's order and groups, each Player's WAR and position rank from the hub file."""
    uid = next(u for u in current_ids() if {"IR", "TX"} <= {p["slot"] for p in manager(u)["roster"]})
    m, ranks = manager(uid), _hub_ranks()
    page = open_club(open_page, uid)
    rows = page.eval_on_selector_all("[data-card='roster'] tr.mr-row", """els => els.map((e) => [e.dataset.rplayer, e.querySelector('.ms-slot').dataset.slot, e.querySelector('.mr-name').textContent,
        e.querySelector('.mr-team').textContent, (e.querySelector('.mr-status') || {}).textContent || null, e.querySelector('[data-rrank]').textContent, e.querySelector('[data-rwar]').textContent,
        e.querySelector('.mr-ppg').textContent, e.closest('tbody').dataset.group])""")
    assert len(rows) == len(m["roster"])
    group_of = {"BN": "bench", "IR": "ir", "TX": "taxi"}
    for p, row in zip(m["roster"], rows):
        war, rank = ranks.get(str(p["player_id"]), (None, None))
        assert row[:2] == [str(p["player_id"]), p["slot"]] and row[2] in (p["name"], f"{p['name'].split()[0][0]}. {' '.join(p['name'].split()[1:])}", p["name"].split()[-1])
        assert row[3] == (p["nfl_team"] or "") and row[4] == p["status"], p["name"]
        assert row[5] == (str(rank) if rank else "–") and row[6] == ("–" if war is None else signed(war, 2)), p["name"]
        assert row[7] == f"{p['ppg']:.1f}" and row[8] == group_of.get(p["slot"], "starters")
    assert page.eval_on_selector_all("[data-card='roster'] tbody", "els => els.map((e) => e.dataset.group)") == ["starters", "bench", "ir", "taxi"]
    assert texts(page, "[data-card='roster'] .mr-ghead:not(.is-first) th") == ["Bench", "Injured Reserve", "Taxi Squad"]
    assert texts(page, "[data-card='roster'] thead th")[2:] == ["Pos Rank", f"{read(f'{LEAGUE}.json')['season']} WARWAR", "PPG"]      # the long and the phone form; one is shown
    # the WAR bar grows from the centre: right for a positive WAR, left for a negative one, full at 1.5 wins
    bars = page.eval_on_selector_all("[data-card='roster'] tr.mr-row", "els => els.map((e) => { const b = e.querySelector('.mr-bar'); return b ? [b.className.includes('is-up'), parseFloat(b.style.left), parseFloat(b.style.width)] : null; })")
    for p, bar in zip(m["roster"], bars):
        war = ranks.get(str(p["player_id"]), (None,))[0]
        if war is None:
            assert bar is None
            continue
        half = min(abs(war) / 1.5, 1) * 50
        assert bar[0] == (war >= 0) and bar[2] == pytest.approx(half, abs=0.06) and bar[1] == pytest.approx(50 if war >= 0 else 50 - half, abs=0.06), p["name"]
    assert page.locator("[data-card='roster'] a.nm-link[data-player]").count() == len(m["roster"]), "every Player's name links to his profile (9.9.10)"
    red = current_ids("redraft")[0]
    page = open_club(open_page, red, league="redraft")
    assert "taxi" not in page.eval_on_selector_all("[data-card='roster'] tbody", "els => els.map((e) => e.dataset.group)")
    assert page.locator("[data-card='roster'] tr.mr-row").count() == len(manager(red, "redraft")["roster"])


def test_keeper_eligible_badge(open_page):
    """4.16.4.5.2: on a redraft roster a keeper-eligible Player has a gold KE badge after his name; on a phone the words
    are in the line under his name; the dynasty league has none."""
    uid = next(m["user_id"] for m in managers("redraft") if m["current"] and any(r.get("keeper_eligible") for r in m["roster"]) and not all(r.get("keeper_eligible") for r in m["roster"]))
    flagged = [r["player_id"] for r in manager(uid, "redraft")["roster"] if r.get("keeper_eligible")]
    page = open_club(open_page, uid, league="redraft")
    assert page.eval_on_selector_all("[data-card='roster'] tr.mr-row:has([data-keeper])", "els => els.map((e) => e.dataset.rplayer)") == flagged
    badge = page.locator("[data-card='roster'] [data-keeper]").first
    assert badge.inner_text() == "KE" and badge.get_attribute("title") == "Keeper eligible" and badge.is_visible()
    assert badge.evaluate("e => { const c = getComputedStyle(e); return [c.backgroundColor, c.color]; }") == [token(page, "gold"), token(page, "ink-on-light")]
    name = page.locator(f"[data-card='roster'] tr[data-rplayer='{flagged[0]}'] .mr-name").bounding_box()
    box = badge.bounding_box()
    assert box["x"] >= name["x"] + name["width"] - 0.5, "after the name, not over it"
    phone = open_club(open_page, uid, league="redraft", width=390)
    assert not phone.locator("[data-card='roster'] [data-keeper]").first.is_visible()
    subs = phone.eval_on_selector_all("[data-card='roster'] tr.mr-row", "els => els.filter((e) => e.querySelector('.mr-sub').textContent.includes('Keeper eligible')).map((e) => e.dataset.rplayer)")
    assert subs == flagged
    assert open_club(open_page, current_ids()[0]).locator("[data-card='roster'] [data-keeper]").count() == 0


def test_roster_slot_colours(open_page):
    """4.16.4.5.1: a starting slot in its position's colour, FLEX in three, IR and taxi tinted, bench plain."""
    uid = next(u for u in current_ids() if {"IR", "TX", "FLEX", "QB", "BN"} <= {p["slot"] for p in manager(u)["roster"]})
    page = open_club(open_page, uid)
    style = lambda slot: page.locator(f"[data-card='roster'] .ms-slot[data-slot='{slot}']").first.evaluate("e => { const c = getComputedStyle(e); return [c.backgroundColor, c.backgroundImage, c.color]; }")
    dark = token(page, "ink-on-light")
    for slot, name in (("QB", "pos-qb"), ("RB", "pos-rb"), ("WR", "pos-wr"), ("TE", "pos-te"), ("DEF", "pos-def")):
        assert style(slot) == [token(page, name), "none", dark], slot
    flex = style("FLEX")
    stops = [flex[1].index(token(page, n)) for n in ("pos-rb", "pos-wr", "pos-te")]
    assert flex[1].startswith("linear-gradient(90deg") and stops == sorted(stops) and flex[2] == dark, "running back, wide receiver, tight end, side by side"
    assert style("IR") == [token(page, "slot-ir"), "none", token(page, "worse-1")]
    assert style("TX") == [token(page, "slot-tx"), "none", token(page, "gold")]
    assert style("BN") == [token(page, "raised"), "none", token(page, "ink-2")]
    assert page.locator("[data-card='roster'] .ms-slot[data-slot='FLEX']").first.get_attribute("title") == "Flex: running back, wide receiver or tight end"
    assert set(texts(page, "[data-card='roster'] .ms-slot")) == {"QB", "RB", "WR", "TE", "FLEX", "DEF", "BN", "IR", "TX"}


def test_this_season_card(open_page):
    """4.16.4.1: the season's figures, the Playoff Forecast after each week as a line, the last result and the next game."""
    uid = current_ids()[3]
    m, team, league = manager(uid), teams()[uid], read(f"{LEAGUE}.json")
    page = open_club(open_page, uid)
    tiles = m["tiles"]
    assert figs(page, "[data-card='season'] .mt-fig", "now") == {"record": rec(team), "place": ordinal(tiles["position"]), "points": f"{tiles['points_for']:,.1f}", "elo": str(round(m["rating"]["mu"]))}
    series = [v for v in league["history"]["teams"][str(m["roster_id"])]["playoffs"] if v is not None]
    now = team["playoffs"]
    assert page.locator("[data-card='season'] [data-forecast]").inner_text() == pct(now)
    assert page.locator("[data-card='season'] svg.mt-line circle[data-pt]").count() == len(series) >= 2, "one point a forecast week"
    # a Forecast newer than the last weekly point is a ring after a dashed step
    assert page.locator("[data-card='season'] svg.mt-line circle[data-now]").count() == int(abs(now - series[-1]) >= 0.005)
    label = page.locator("[data-card='season'] svg.mt-line").get_attribute("aria-label")
    assert label == f"Playoff Forecast after each of {len(series)} weeks: now {pct(now)}, lowest {pct(min(series + [now]))}, highest {pct(max(series + [now]))}"
    assert page.locator("[data-card='season'] .mt-path").first.evaluate("e => getComputedStyle(e).stroke") == token(page, f"mgr-{m['colour']}")
    assert texts(page, "[data-card='season'] .mg-res") == m["form"]
    last, nxt, who = tiles["last_result"], tiles["next"], name_of()
    word = {"W": "Won", "L": "Lost", "T": "Tied"}[last["result"]]
    card = page.locator("[data-card='season'] a[data-game='last']")
    assert squash(card.inner_text()) == f"Week {last['week']} {word} {last['points']:.1f} to {last['opp_points']:.1f} against {who[last['opp_user']]}"
    assert f"week={last['week']}" in card.get_attribute("href") and card.get_attribute("href").startswith("week.html?")
    card = page.locator("[data-card='season'] a[data-game='next']")
    assert squash(card.inner_text()) == f"Week {nxt['week']}, next {who[nxt['opp_user']]} Win Forecast {pct(nxt['win_prob'])}"
    assert f"week={nxt['week']}" in card.get_attribute("href") and f"league={LEAGUE}" in card.get_attribute("href")


def test_every_season_card(open_page):
    """4.16.4.2: a point a season on one line, higher for a better place, playoff seasons in the better colour, the season
    in progress a dashed ring, and a medal in place of the point for a title or a toilet bowl."""
    uid = next(u for u in current_ids() if len(manager(u)["history"]["finishes"]) >= 5 and len({f["place"] for f in manager(u)["history"]["finishes"]}) >= 3)
    m = manager(uid)
    finishes, playoffs = m["history"]["finishes"], set(m["history"]["honours"].get("playoffs", []))
    page = open_club(open_page, uid)
    read_cols = """els => els.map((e) => { const p = e.querySelector('.me-pt').getBoundingClientRect(); return [e.dataset.season, e.dataset.kind, e.querySelector('.me-place').textContent,
        e.querySelector('.me-y4').textContent, p.top + p.height / 2, e.querySelector('.visually-hidden').textContent, e.dataset.honour || null, p.left + p.width / 2]; })"""
    cols = page.eval_on_selector_all("[data-card='every'] .me-col", read_cols)
    assert [c[0] for c in cols] == [f["season"] for f in finishes] and len(cols) == len(finishes)
    words = {"playoffs": "made the playoffs", "missed": "missed the playoffs", "now": "in progress"}
    said = {"champion": ", league champion", "toilet_bowl": ", toilet bowl winner"}
    won = {k: set(m["banners"][k]) for k in ("champion", "toilet_bowl")}
    top = page.locator("[data-card='every'] .me-plot").first.evaluate("e => e.getBoundingClientRect().top")
    for f, c in zip(finishes, cols):
        kind = "now" if not f["final"] else "playoffs" if f["season"] in playoffs else "missed"
        honour = next((k for k in won if f["final"] and f["season"] in won[k]), None)
        assert c[1:4] == [kind, ordinal(f["place"]), f["season"]] and c[6] == honour, f
        assert c[5] == f"{f['season']}: {ordinal(f['place'])}, {words[kind]}{said.get(honour, '')}"
        assert c[4] - top == pytest.approx(36 + (f["place"] - 1) / 11 * 100, abs=0.8), f
    best = min(finishes, key=lambda f: f["place"])
    assert min(cols, key=lambda c: c[4])[2] == ordinal(best["place"]), "the highest point is the best place"
    # the line runs through every point: one solid path to the last finished season, one dashed step to the season in progress
    d = page.locator("[data-card='every'] path.me-path:not(.is-now)").get_attribute("d")
    assert d.count("L") == len([f for f in finishes if f["final"]]) - 1
    assert page.locator("[data-card='every'] path.me-path.is-now").count() == int(not finishes[-1]["final"])
    line = page.locator("[data-card='every'] svg.me-line").bounding_box()
    xs = [float(seg.split()[0]) for seg in d.replace("M", "").split("L")]
    for x, c in zip(xs, cols):
        assert line["x"] + x / len(finishes) * line["width"] == pytest.approx(c[7], abs=1.0), "a point sits on the line"
    assert page.locator("[data-card='every'] path.me-path").first.evaluate("e => getComputedStyle(e).stroke") == token(page, f"mgr-{m['colour']}")
    colour = lambda kind, prop: page.locator(f"[data-card='every'] .me-col[data-kind='{kind}'] .me-dot").first.evaluate(f"e => getComputedStyle(e).{prop}")
    if any(c[1] == "playoffs" and not c[6] for c in cols):
        assert colour("playoffs", "backgroundColor") == token(page, "better-3")
    if any(c[1] == "missed" and not c[6] for c in cols):
        assert colour("missed", "backgroundColor") == token(page, "neutral")
    assert colour("now", "borderTopColor") == token(page, f"mgr-{m['colour']}") and colour("now", "borderTopStyle") == "dashed"
    # a title and a toilet bowl are that season's medal on the line (a redraft Manager with both)
    red = with_medals("redraft")
    rm = manager(red, "redraft")
    page2 = open_club(open_page, red, league="redraft")
    medals = page2.eval_on_selector_all("[data-card='every'] .me-col[data-honour]", "els => els.map((e) => [e.dataset.season, e.dataset.honour, e.querySelector('.me-medal svg').dataset.medal, e.querySelector('.me-medal').title, e.querySelectorAll('.me-dot').length])")
    want = sorted([[s, "champion", "champion", f"{s} Champion", 0] for s in rm["banners"]["champion"]] + [[s, "toilet_bowl", "toilet_bowl", f"{s} Toilet Bowl", 0] for s in rm["banners"]["toilet_bowl"]])
    assert sorted(medals) == want and want
    assert [t for t in texts(page, "[data-card='every'] .me-key > span")] == ["Playoffs", "Missed", "In progress"]


def _tiers(uid: str, league: str = LEAGUE) -> dict[str, list[dict]]:
    mine = roster_war(league)["managers"][uid]["players"]
    return {t: sorted((p for p in mine if p["tier"] == t), key=lambda p: -p["war"]) for t in ("legend", "icon", "favorite")}


def test_club_legends_card(open_page):
    """4.16.4.3: Legends, Icons and Favorites with club WAR and seasons; "None yet" for an empty tier."""
    uid = with_tiers()
    m, tiers = manager(uid), _tiers(uid)
    assert tiers["legend"], "the Manager has a Legend"
    page = open_club(open_page, uid)
    assert texts(page, "[data-card='legends'] h3.ml-t") == ["Legends", "Icons", "Favorites"]
    for tier, rows in tiers.items():
        shown = page.eval_on_selector_all(f"[data-card='legends'] [data-tier='{tier}'] .ml-chip", "els => els.map((e) => [e.dataset.legend, e.querySelector('.ml-war').textContent, e.querySelector('.ml-n').textContent])")
        assert shown == [[p["player_id"], f"{p['war']:.2f}", f"{p['tier_counts']['counted']} season{'' if p['tier_counts']['counted'] == 1 else 's'}"] for p in rows], tier
        if not rows:
            assert texts(page, f"[data-card='legends'] [data-tier='{tier}'] .ml-none") == ["None yet"]
    assert page.locator("[data-card='legends'] .ml-step").count() == 0, "no 'one elite season from' line (owner, 2026-12-08)"
    assert page.locator("[data-card='legends'] .mg-note").inner_text() == "Club WAR on this roster"
    assert page.locator("[data-card='legends'] .ml-chip [data-player]").count() == sum(len(r) for r in tiers.values())
    # no Legend, Icon or Favorite at a position without a tier
    assert all(p["position"] not in ("DEF", "K") for rows in tiers.values() for p in rows)
    empty = next((u for u in current_ids() if not _tiers(u)["favorite"]), None)
    if empty:
        page = open_club(open_page, empty)
        assert texts(page, "[data-card='legends'] [data-tier='favorite'] .ml-none") == ["None yet"]
    page = open_club(open_page, uid, state="first")                         # nobody yet: three empty tiers and no line
    assert texts(page, "[data-card='legends'] .ml-none") == ["None yet"] * 3 and page.locator("[data-card='legends'] .ml-step").count() == 0


def test_former_manager_page(open_page):
    """4.16.4.4: a former Manager's page is grey, with a summary in place of the Roster and This Season."""
    m = manager(FORMER_ONE_SEASON)
    assert not m["current"] and m["first"] == m["last"] == "2022"
    page = open_club(open_page, FORMER_ONE_SEASON)
    assert page.locator(".mg-band").evaluate("e => getComputedStyle(e).backgroundColor") == token(page, "mgr-former") and "is-former" in page.locator("#mg-club").get_attribute("class")
    assert sorted(page.eval_on_selector_all("#mg-overview [data-card]", "els => els.map((e) => e.dataset.card)")) == ["every", "legends", "summary"]
    assert page.locator(".mg-sub").inner_text() == f"{m['team_name']}, 2022 · Former Manager"
    standing = next(s for s in read(f"{LEAGUE}/records.json")["standings"] if s["user"] == FORMER_ONE_SEASON)
    best = m["players"]["best"]
    shown = dict(page.eval_on_selector_all("[data-card='summary'] .ms-kv", "els => els.map((e) => [e.querySelector('dt').innerText.trim(), e.querySelector('dd').innerText.replace(/\\s+/g, ' ').trim()])"))
    assert shown == {"Seasons": "2022, 1 season", "Record": "6–8", "Win Percentage": "42.9%", "Final Places": ", ".join(ordinal(f["place"]) for f in m["history"]["finishes"]),
                     "Playoff Appearances": str(len(m["history"]["honours"].get("playoffs", []))), "Points Difference": signed(standing["diff"], 1), "Last Places": str(standing["last_place"]),
                     "Best Player": f"{best['name']} {best['war']:.2f} WAR"}
    assert page.locator("h2.mg-h").first.inner_text() == "In This League" and page.locator("[data-card='every'] .me-col").count() == 1
    assert figs(page, ".mg-fig", "fig")["rival"] == "–" and page.locator("[data-card='legends'] .ml-step").count() == 0
    page.click("#mg-tabs a[data-mtab='h2h']")                               # Head to Head works as for anyone
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{FORMER_ONE_SEASON}-h2h']", state="attached")
    assert page.locator("tr.mh-tr").count() == len(m["head_to_head"]) and page.locator("[data-card='rival']").count() == 0


# -- Head to Head ------------------------------------------------------------------------------------------------------------

def _rows(m: dict) -> list[dict]:
    return sorted(m["head_to_head"], key=lambda h: (-(h["pf"] - h["pa"]), h["name"]))


def test_head_to_head(open_page):
    """4.16.5: a row for every Manager met, ordered by points difference, with the record, playoff record and last meeting."""
    uid = max(current_ids(), key=lambda u: len(manager(u)["head_to_head"]))
    m = manager(uid)
    rows = _rows(m)
    page = open_club(open_page, uid, "h2h")
    assert texts(page, ".mh-table thead th") == ["Opponent", "Record", "Playoffs", "Points Difference", "Points", "Last Meeting"]
    shown = page.eval_on_selector_all("tr.mh-tr", """els => els.map((e) => [e.dataset.opp, e.querySelector('.mh-name').textContent, e.querySelector('[data-hrec]').textContent, e.querySelector('.mh-po').textContent,
        e.querySelector('[data-hdiff]').textContent, e.querySelector('.mh-last').textContent])""")
    assert len(shown) == len(rows) == 15
    word = {"W": "Won", "L": "Lost", "T": "Tied"}
    for h, row in zip(rows, shown):
        po = f"{h['playoff_wins']}–{h['playoff_losses']}" if h["playoff_wins"] + h["playoff_losses"] else "–"
        last = h["last"]
        assert row == [h["user_id"], name_of()[h["user_id"]], rec(h), po, signed(h["pf"] - h["pa"], 1),
                       f"{word[last['result']]} {last['points']:.1f}–{last['opp_points']:.1f}, Week {last['week']} {last['season']}"], h["name"]
    diffs = [h["pf"] - h["pa"] for h in rows]
    assert diffs == sorted(diffs, reverse=True) and diffs[0] > 0
    # the bar: right of the centre for a positive difference, left for a negative one, full for the largest
    top = max(abs(d) for d in diffs)
    bars = page.eval_on_selector_all("tr.mh-tr", "els => els.map((e) => { const n = e.querySelector('.mh-neg i'), p = e.querySelector('.mh-pos i'); return [n ? parseFloat(n.style.width) : 0, p ? parseFloat(p.style.width) : 0]; })")
    for d, (neg, pos) in zip(diffs, bars):
        assert (neg, pos) == (pytest.approx(-d / top * 100 if d < 0 else 0, abs=0.06), pytest.approx(d / top * 100 if d > 0 else 0, abs=0.06))
    assert page.locator("tr.mh-tr a.mg-link").count() == len(rows), "each opponent's name links to that club page (9.9.11)"


def test_h2h_small_sample(open_page):
    """4.16.5.1: fewer than 5 games is muted and marked a small sample."""
    uid = with_small_sample()
    m = manager(uid)
    page = open_club(open_page, uid, "h2h")
    shown = dict(page.eval_on_selector_all("tr.mh-tr", "els => els.map((e) => [e.dataset.opp, [Boolean(e.querySelector('[data-small]')), e.querySelector('[data-hrec]').classList.contains('is-small'), getComputedStyle(e.querySelector('[data-hrec]')).color]])"))
    muted = token(page, "muted")
    for h in m["head_to_head"]:
        small = h["games"] < MIN_GAMES
        assert shown[h["user_id"]][:2] == [small, small] and (shown[h["user_id"]][2] == muted) == small, h["name"]
    assert set(texts(page, "tr.mh-tr [data-small]")) == {"small sample"}
    two = next((h for h in m["head_to_head"] if h["games"] == 2), None)
    five = next(h for h in m["head_to_head"] if h["games"] >= 5)
    assert not shown[five["user_id"]][0] and (two is None or shown[two["user_id"]][0])


def _next_meeting(uid: str, rival: str, league: str = LEAGUE):
    data = read(f"{league}/schedule.json")
    row = next((r for r in data["seasons"][str(read(f"{league}.json")["season"])]["ranks"] if r["user"] == uid), None)
    return next((c["week"] for c in (row or {}).get("cells", []) if c["upcoming"] and c["opp"] == rival), None)


def test_rival_card(open_page):
    """4.16.5.2: the rival with the record against them and the next meeting; no card and a dash without one."""
    uid = with_rival()
    m = manager(uid)
    h = next(x for x in m["head_to_head"] if x["user_id"] == m["rival"]["user_id"])
    page = open_club(open_page, uid, "h2h")
    card = page.locator("[data-card='rival']")
    assert card.locator(".mv-k").inner_text() == "Rival" and card.locator(".mv-name").inner_text() == m["rival"]["name"] and card.locator("[data-rivalrec]").inner_text() == rec(h)
    assert f"manager={m['rival']['user_id']}" in card.locator(".mv-name a.mg-link").get_attribute("href")
    assert card.locator(".mv-band").evaluate("e => getComputedStyle(e).backgroundColor") == token(page, f"mgr-{manager(m['rival']['user_id'])['colour']}")
    assert h["games"] >= MIN_GAMES, "a nemesis needs five games (manager-history 4.5.7.1)"
    assert page.locator(f"tr.mh-tr[data-opp='{h['user_id']}'] .mh-tag").inner_text() == "Rival" and page.locator(".mh-tag").count() == 1
    # the next meeting, for whichever Manager still has the rival on the schedule
    found = False
    for league in (LEAGUE, "redraft"):
        for u in current_ids(league):
            mm = manager(u, league)
            week = _next_meeting(u, mm["rival"]["user_id"], league) if mm["rival"] else None
            if week and not found:
                found = True
                page = open_club(open_page, u, "h2h", league=league)
                link = page.locator("[data-card='rival'] a[data-nextmeeting]")
                assert link.inner_text() == f"Next meeting: Week {week}" and f"week={week}" in link.get_attribute("href")
    if _next_meeting(uid, m["rival"]["user_id"]) is None:
        page = open_club(open_page, uid, "h2h")
        assert page.locator("[data-card='rival'] [data-nextmeeting]").count() == 0
    page = open_club(open_page, uid, "h2h", state="norival")
    assert page.locator("[data-card='rival']").count() == 0 and page.locator(".mh-tag").count() == 0 and figs(page, ".mg-fig", "fig")["rival"] == "–"
    assert page.locator("[data-card='titles']").count() == 1


def _titles(m: dict):
    rate = lambda h: (h["wins"] + 0.5 * h["ties"]) / h["games"]
    ok = [h for h in m["head_to_head"] if h["games"] >= MIN_GAMES]
    fav = max(ok, key=lambda h: (rate(h), h["pf"] - h["pa"])) if ok else None
    tough = min(ok, key=lambda h: (rate(h), h["pf"] - h["pa"])) if ok else None
    if len(ok) == 1:
        fav, tough = (fav, None) if rate(ok[0]) >= 0.5 else (None, tough)
    most = max(h["games"] for h in m["head_to_head"])
    return fav, tough, [h for h in m["head_to_head"] if h["games"] == most], most


def test_h2h_titles(open_page):
    """4.16.5.3: the favourite and toughest opponents among those met 5 times or more, the most played, a dash where none qualifies."""
    who = name_of()
    for uid in (current_ids()[0], with_small_sample()):
        m = manager(uid)
        fav, tough, most, games = _titles(m)
        page = open_club(open_page, uid, "h2h")
        shown = dict(page.eval_on_selector_all("[data-card='titles'] .mo-row", "els => els.map((e) => [e.dataset.title, [e.querySelector('.mo-name').innerText.trim(), (e.querySelector('.mo-v') || {}).innerText || '']])"))
        assert shown["favourite"] == ([who[fav["user_id"]], rec(fav)] if fav else ["–", ""])
        assert shown["toughest"] == ([who[tough["user_id"]], rec(tough)] if tough else ["–", ""])
        assert shown["most"] == [", ".join(who[h["user_id"]] for h in most), f"{games} games"]
        assert texts(page, "[data-card='titles'] dt") == ["Favourite Opponent", "Toughest Opponent", "Most Played"]
        assert page.locator("[data-card='titles'] .mg-note").inner_text() == "Rival, favourite and toughest need 5 games against the opponent."
    uid = current_ids()[0]

    def two_opponents(body):                                                # 2-0 against one opponent, 6-2 against another
        m = next(x for x in body["managers"] if x["user_id"] == uid)
        a, b = m["head_to_head"][0], m["head_to_head"][1]
        a.update(wins=2, losses=0, ties=0, games=2)
        b.update(wins=6, losses=2, ties=0, games=8)
        m["head_to_head"] = [a, b]
        body["_names"] = [a["user_id"], b["user_id"]]

    page = open_club(open_page, uid, "h2h", edit=two_opponents)
    first, second = [h["user_id"] for h in manager(uid)["head_to_head"][:2]]
    shown = dict(page.eval_on_selector_all("[data-card='titles'] .mo-row", "els => els.map((e) => [e.dataset.title, [e.querySelector('.mo-name').innerText.trim(), (e.querySelector('.mo-v') || {}).innerText || '']])"))
    assert shown == {"favourite": [who[second], "6–2"], "toughest": ["–", ""], "most": [who[second], "8 games"]}, "a 2-0 record cannot be the favourite"
    assert page.locator(f"tr.mh-tr[data-opp='{first}'] [data-small]").count() == 1
    page = open_club(open_page, uid, "h2h", state="first")                  # one game each: nobody qualifies
    shown = dict(page.eval_on_selector_all("[data-card='titles'] .mo-row", "els => els.map((e) => [e.dataset.title, e.querySelector('.mo-name').innerText.trim()])"))
    assert shown["favourite"] == "–" and shown["toughest"] == "–" and page.locator("[data-card='rival']").count() == 0


# -- phones and text fit -----------------------------------------------------------------------------------------------------

def test_club_page_on_a_phone(open_page):
    """4.16.6: one column, This Season first; Head to Head rows open to the playoff record and last meeting; Players
    and Records one card under the last, in the wider page's order."""
    uid = with_rival()
    m = manager(uid)
    page = open_club(open_page, uid, width=PHONE)
    assert page.eval_on_selector_all("#mg-overview [data-card]", "els => els.map((e) => e.dataset.card)") == ["season", "roster", "every", "legends"]
    boxes = page.eval_on_selector_all("#mg-overview [data-card]", "els => els.map((e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top)]; })")
    assert len({b[0] for b in boxes}) == 1 and [b[1] for b in boxes] == sorted(b[1] for b in boxes), "one column, in order"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    heights = lambda sel: page.eval_on_selector_all(sel, "els => els.filter((e) => e.offsetParent).map((e) => e.getBoundingClientRect().height)")
    for sel in ("[data-card='roster'] tr.mr-row", "#mg-tabs .px-tab", "#mg-pick select", "#mg-pick a.mg-all", "[data-card='season'] a.mt-game"):
        found = heights(sel)
        assert found and min(found) >= 48 - 0.01, (sel, min(found))
    # the roster's position rank moves under the name; the WAR is a number
    row = page.locator("[data-card='roster'] tr.mr-row").first
    p = m["roster"][0]
    assert row.locator(".mr-sub").is_visible() and row.locator(".mr-rank").is_hidden() and row.locator(".mr-track").is_hidden() and row.locator("[data-rwar]").is_visible()
    assert row.locator(".mr-sub").inner_text().startswith(p["position"]) and (p["nfl_team"] or "") in row.locator(".mr-sub").inner_text()
    assert page.locator("a.nm-link, a.mg-link").count() == 0, "names are plain text on a phone (9.9.10, 9.9.11)"
    used = page.evaluate("""() => { const t = document.querySelector('.mr-table'), last = t.querySelector('tr.mr-row td.mr-ppg').getBoundingClientRect(), box = t.getBoundingClientRect();
        return [box.right - last.right, box.width, t.parentElement.clientWidth]; }""")
    assert used[0] <= 1 and used[1] >= used[2] - 30, "the roster's four columns fill the card"

    for tab, pane, cards, controls in (
            ("players", "mg-players", ["lineup", "bypos", "grid"], ("[data-card='grid'] select", "[data-card='grid'] input[data-gq]", "summary.gp-sum", "button[data-gall]", "[data-card='lineup'] tr.mp-row")),
            ("records", "mg-records", ["best", "weakest", "report", "personal", "held", "luck"], ("#mg-tabs .px-tab",)),
            ("trades", "mg-trades", ["ttiles", "partners", "best-trades", "worst-trades", "trades"],
             ("[data-card='trades'] select", "a.mx-row", "a.mx-top", "button[data-tall]", "tr[data-partner]", "#mg-tabs .px-tab")),
            ("drafts", "mg-drafts", ["dtiles", "classes", "picks", "best-picks", "worst-picks"],
             ("[data-card='picks'] select", "li.md-item", "li.md-top", "#mg-tabs .px-tab"))):   # "Show all": test_drafts_on_a_phone
        page = open_club(open_page, uid, tab, width=PHONE)
        assert page.eval_on_selector_all(f"#{pane} [data-card]", "els => els.map((e) => e.dataset.card)") == cards
        boxes = page.eval_on_selector_all(f"#{pane} [data-card]", "els => els.map((e) => { const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top)]; })")
        assert [b[1] for b in boxes] == sorted(b[1] for b in boxes) and len({b[1] for b in boxes}) == len(boxes), f"{tab}: one card under the last"
        assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth"), tab
        for sel in controls:
            found = page.eval_on_selector_all(sel, "els => els.filter((e) => e.offsetParent).map((e) => e.getBoundingClientRect().height)")
            assert found and min(found) >= 48 - 0.01, (tab, sel, min(found, default=None))
        if tab == "records":
            lefts = page.eval_on_selector_all("[data-card='report'] .rc-card", "els => els.map((e) => Math.round(e.getBoundingClientRect().left))")
            assert len(lefts) == 9 and len(set(lefts)) == 1, "the nine report card cards are one column"

    page = open_club(open_page, uid, "h2h", width=PHONE)
    order = page.eval_on_selector_all("#mg-h2h [data-card]", "els => els.map((e) => e.dataset.card)")
    assert order == ["rival", "titles", "h2h", "against"], "the cards first, then the rows, then Scored Most Against"
    assert page.locator("table.ma-table").count() == 0 and min(heights("li.ma-item")) >= 48, "Scored Most Against is a list of 48 px rows"
    rows = _rows(m)
    assert page.locator("details.mh-row").count() == len(rows) and page.locator("table.mh-table").count() == 0
    assert min(heights("summary.mh-sum")) >= 48 and page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth")
    first = page.locator("details.mh-row").first
    h = rows[0]
    assert first.get_attribute("data-opp") == h["user_id"] and first.locator("[data-hrec]").inner_text() == rec(h) and first.locator("[data-hdiff]").inner_text() == signed(h["pf"] - h["pa"], 1)
    assert not first.evaluate("d => d.open") and first.locator(".mh-more").is_hidden()
    first.locator("summary").click()
    assert first.evaluate("d => d.open")
    more = dict(first.locator(".mh-more div").evaluate_all("els => els.map((e) => [e.querySelector('dt').innerText.trim(), e.querySelector('dd').innerText.trim()])"))
    po = f"{h['playoff_wins']}–{h['playoff_losses']}" if h["playoff_wins"] + h["playoff_losses"] else "–"
    word = {"W": "Won", "L": "Lost", "T": "Tied"}[h["last"]["result"]]
    assert more == {"Playoffs": po, "Last Meeting": f"{word} {h['last']['points']:.1f}–{h['last']['opp_points']:.1f}, Week {h['last']['week']} {h['last']['season']}"}
    page.select_option("#mg-pick select", current_ids()[4])                 # the open row closes with the Manager; the tab is kept
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{current_ids()[4]}-h2h']", state="attached")
    assert page.locator("details.mh-row").count() == len(manager(current_ids()[4])["head_to_head"])


FIT_CASES = [(e, w) for e, w in engine_cases()]


def _fit(page, where: str) -> None:
    found = measure(page)
    assert found["count"] > 5, f"nothing measured, {where}"
    assert_inside(found, where)
    assert_clear(found, where)
    assert_whole(found, where)
    assert found["over"] == 0, f"{found['over']} texts marked data-fit=\"over\", {where}"


def _fit_cases():
    """The states of design decision 10: (league, query, state)."""
    first, most = current_ids()[0], with_tiers()
    red = current_ids("redraft")[0]
    club = lambda uid, tab="": f"&manager={uid}{f'&tab={tab}' if tab else ''}"
    no_trade = next((m["user_id"] for m in managers("redraft") if m["current"] and any(r["value"] is None for r in m["report"])), red)
    tabs = [(LEAGUE, club(most, "players"), "now"), (LEAGUE, club(most, "records"), "now"), ("redraft", club(no_trade, "players"), "now"), ("redraft", club(no_trade, "records"), "now"),
            (LEAGUE, club(former_ids()[0], "players"), "now"), (LEAGUE, club(former_ids()[0], "records"), "now"), (LEAGUE, club(first, "records"), "first"),
            (LEAGUE, club(first, "players"), "longest"), (LEAGUE, club(first, "records"), "longest")]
    trader = max(read(f"{LEAGUE}/trades.json")["rankings"], key=lambda r: r["trades"])["uid"]
    tabs += [(lg, club(uid, tab), state) for tab in ("trades", "drafts") for lg, uid, state in (
        (LEAGUE, trader, "now"), ("redraft", red, "now"), ("redraft", no_trade, "now"), (LEAGUE, former_ids()[0], "now"), (LEAGUE, first, "first"), (LEAGUE, first, "longest"))]
    return tabs + [(LEAGUE, "", "now"), (LEAGUE, club(most), "now"), (LEAGUE, club(most, "h2h"), "now"), (LEAGUE, club(FORMER_ONE_SEASON), "now"), (LEAGUE, club(FORMER_ONE_SEASON, "h2h"), "now"),
            ("redraft", "", "now"), ("redraft", club(red), "now"), ("redraft", club(with_medals("redraft"), "h2h"), "now"),
            (LEAGUE, club(first), "first"), (LEAGUE, club(first, "h2h"), "norival"),
            (LEAGUE, "", "longest"), (LEAGUE, club(first), "longest"), (LEAGUE, club(first, "h2h"), "longest"), (LEAGUE, club(former_ids()[0]), "longest")]


@pytest.mark.parametrize("engine,width", FIT_CASES, indirect=["engine"])
def test_managers_text_fit(open_page, engine, width):
    """4.16.7: at every standard width, with the stored data and with the longest values and the wider font, no text on
    the wall or the club page leaves its card (3.8.13), touches other text (3.8.13.1) or is cut off (3.8.13.2)."""
    for league, query, state in _fit_cases():
        page = open_managers(open_page, query, width, state, wide=state == "longest", league=league)
        if state == "longest" and "manager=" in query:
            assert page.locator("h1.mg-name").inner_text() == LONG_NAME
        if width < 700 and "h2h" in query:                                  # rows a tap can open are measured open
            for summary in page.locator("summary.mh-sum").all()[:2]:
                summary.click()
        if width < 700 and "trades" in query and page.locator("button[data-tall]").count():   # the whole list is measured
            page.locator("button[data-tall]").click()
        if width < 700 and "drafts" in query and page.locator("button[data-pall]").count():
            page.locator("button[data-pall]").click()
        if width < 700 and "players" in query:
            for summary in page.locator("summary.gp-sum").all()[:2]:
                summary.click()
        page.wait_for_timeout(150)
        _fit(page, f"Managers ({league}) {query or 'wall'}, {state} at {width} px in {engine}{' with the wide font' if state == 'longest' else ''}")
        page.close()
