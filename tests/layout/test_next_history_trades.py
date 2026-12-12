"""History's Trades tab and the trade page at /next/ (history-page 4.14.9 and children; next-history-b design.md).

Each test serves the league's real files and checks what the page draws from trades.json. WAR moves every
week, so expected values and orders are worked out here from the same file; only counts, names and structure
that the league's past fixes are written in.
"""

from __future__ import annotations

import pytest

from tests.layout.controls import LEAGUE, account_id, shown_name as shown
from tests.layout.history_states import install_history, read

WIDE, PHONE = 1280, 390
GIBBS = "896122270311948288"        # week 10, 2022: Gixxersean1 and corygraham12 (a four-trade tree)
LONGEST = "878107333237170176"      # week 2, 2022: alwaysflexin and MattCyg (the 15-trade tree)
THREE_TEAM_DATE = "2022-10-27"


def trades(league: str = LEAGUE) -> dict:
    return read(f"{league}/trades.json")


def uid(name: str, league: str = LEAGUE) -> str:
    """The user id of a Sleeper account name; the page shows the Manager directory's name, shown(name)."""
    return account_id(name, league)


def signed(v: float, d: int = 2) -> str:
    return f"{'−' if v < 0 else '+'}{abs(v):.{d}f}"


def side(tx: str, name: str) -> dict:
    return trades()["nodes"][f"{tx}:{uid(name)}"]


def expected_order(season: str = "", mgr: str = "", sort: str = "date", direction: str = "desc", league: str = LEAGUE) -> list[str]:
    """The trade IDs All Trades should list (4.14.9.3.1 to 4.14.9.3.3)."""
    T = trades(league)

    def value(t):
        if sort == "date":
            return t["ts"]
        nodes = [T["nodes"][s] for s in t["sides"]]
        mine = [n for n in nodes if n["uid"] == mgr] if mgr else []
        key = {"initial": "initial", "chain": "chain", "tree": "tree_size"}[sort]
        return max((n[key] or (1 if sort == "tree" else 0)) for n in (mine or nodes))

    rows = [t for t in T["trades"] if (not season or t["season"] == season) and (not mgr or any(s.split(":")[1] == mgr for s in t["sides"]))]
    sign = 1 if direction == "asc" else -1
    rows.sort(key=lambda t: (sign * value(t), -t["ts"]))
    return [t["tx"] for t in rows]


def open_trades(open_page, query: str = "", width: int = WIDE, state: str = "now", league: str = LEAGUE, wait: str | None = "#tx-all .tl-row, #hx-trade > *"):
    page, _ = open_page(f"next/history.html?league={league}&tab=trades{query}", width)
    install_history(page, state if league == LEAGUE else "now")
    if wait:
        page.wait_for_selector(wait)
    return page


def listed(page) -> list[str]:
    return page.eval_on_selector_all("#tx-all .tl-row", "els => els.map((e) => e.dataset.tx)")


def no_sideways_scroll(page) -> bool:
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


# -- the tab ------------------------------------------------------------------------------------------------------

def test_trades_tab(open_page):
    """4.14.9: Trades is marked open and its four sections show in order."""
    page = open_trades(open_page)
    assert page.locator("#hx-tabs a[aria-current='page']").inner_text() == "Trades"
    heads = page.eval_on_selector_all("#hx-trades .hx-h", "els => els.map((e) => e.textContent.trim())")
    assert heads == ["Standout Trades", "The Longest Tree", "All Trades", "Trade Results"]
    assert not page.is_visible("#hx-overview")


def test_standout_cards(open_page):
    """4.14.9.1: five cards; Most lopsided names its winner over its loser and opens its trade."""
    page = open_trades(open_page)
    S = trades()["superlatives"]
    names = {u: m["name"] for u, m in trades()["managers"].items()}
    assert page.eval_on_selector_all(".ts-card", "els => els.map((e) => e.dataset.sup)") == ["lopsided", "blockbuster", "longest_tree", "one_sided", "frequent"]
    card = page.locator(".ts-card[data-sup='lopsided']")
    assert f"{names[S['lopsided']['winner']]} over {names[S['lopsided']['loser']]}" in card.inner_text()
    assert signed(S["lopsided"]["gap"]) in card.inner_text()
    card.click()
    page.wait_for_selector("#hx-trade .tp-when")
    assert f"trade={S['lopsided']['tx']}" in page.url
    assert page.inner_text("#hx-trade .tp-when") == "Week 2, 2022"


def test_longest_tree(open_page):
    """4.14.9.2: one column per step, one card per trade, and a link that opens the tree on its Manager's side."""
    page = open_trades(open_page)
    S = trades()["superlatives"]["longest_tree"]
    root = trades()["nodes"][S["node"]]
    assert page.locator("#tx-longest .lt-card").count() == root["tree_size"] == 15
    assert page.locator("#tx-longest .lt-col").count() == len({x["gen"] for x in root["tree"]})
    first = page.locator("#tx-longest .lt-card").first
    assert "is-root" in first.get_attribute("class") and f"with {shown('MattCyg')}" in first.inner_text() and "2022" in first.inner_text()
    assert f"{shown('alwaysflexin')}'s week 2, 2022 trade with {shown('MattCyg')}" in page.inner_text("#tx-longest .lt-line")
    page.click("#tx-longest .lt-open")
    page.wait_for_selector("#hx-trade .tt-sec")
    assert f"trade={LONGEST}" in page.url and "view=tree" in page.url
    assert page.get_attribute("#hx-trade .tt-sec", "data-side") == uid("alwaysflexin")


# -- All Trades ------------------------------------------------------------------------------------------------------

def test_all_trades_rows(open_page):
    """4.14.9.3, 4.14.9.3.5, 4.14.9.3.7: week and season, the tree count, each side's Manager, assets with position
    pills and Initial WAR in blue or red; a used pick reads as a pick; a three-team trade stacks three sides, each
    with a chip, and has no bar."""
    page = open_trades(open_page, "&season=2022&all=1")
    row = page.locator(f"#tx-all .tl-row[data-tx='{GIBBS}']")
    text = row.inner_text()
    assert "Week 10, 2022" in text and "4 trades in the tree" in text
    gix, cory = side(GIBBS, "Gixxersean1"), side(GIBBS, "corygraham12")
    mine = row.locator(f".tl-side[data-uid='{gix['uid']}']")
    assert shown("Gixxersean1") in mine.inner_text() and "2023 1st (Jahmyr Gibbs)" in mine.inner_text()
    assert mine.locator(".tl-war").inner_text().endswith(signed(gix["initial"]))
    assert ("is-up" in mine.locator(".tl-war").get_attribute("class")) == (gix["initial"] > 0.005)
    up, down = (page.evaluate(f"getComputedStyle(document.querySelector('#tx-all .tl-war.{c}')).color") for c in ("is-up", "is-down"))
    assert up != down                                      # blue above zero, red below
    theirs = row.locator(f".tl-side[data-uid='{cory['uid']}']")
    assert "Austin Ekeler" in theirs.inner_text() and theirs.locator(".tl-war").inner_text().endswith(signed(cory["initial"]))
    assert theirs.locator(".tl-line", has_text="Austin Ekeler").locator(".pill").inner_text() == "RB"
    assert row.locator(".tx-chip").count() == 0 and row.locator(".tb-bar").count() == 1
    three = next(t for t in trades()["trades"] if t["date"] == THREE_TEAM_DATE and len(t["sides"]) == 3)
    stacked = page.locator(f"#tx-all .tl-row[data-tx='{three['tx']}']")
    assert stacked.locator(".tl-side").count() == 3 and stacked.locator(".tl-side .tx-chip").count() == 3
    assert stacked.locator(".tb-bar").count() == 0
    tops = stacked.locator(".tl-side").evaluate_all("els => els.map((e) => e.getBoundingClientRect().top)")
    assert tops == sorted(tops) and len(set(tops)) == 3    # one under another
    single = next(t for t in trades()["trades"] if t["season"] == "2022" and max(trades()["nodes"][s]["tree_size"] for s in t["sides"]) == 1)
    assert page.locator(f"#tx-all .tl-row[data-tx='{single['tx']}'] .tl-tree").count() == 0


def _bar(row) -> dict:
    """The balance bar's fill as a share of the half it fills, the side it fills toward, and its colour."""
    return row.locator(".tb-bar").evaluate("""(bar) => {
      const b = bar.getBoundingClientRect(), f = bar.querySelector('.tb-fill');
      if (!f) return { share: 0, toward: null, colour: null };
      const r = f.getBoundingClientRect(), mid = b.left + b.width / 2;
      return { share: r.width / (b.width / 2), toward: r.right <= mid + 1 ? 'left' : 'right', touches: Math.min(Math.abs(r.right - mid), Math.abs(r.left - mid)), colour: getComputedStyle(f).backgroundColor };
    }""")


@pytest.mark.parametrize("width", [PHONE, WIDE])
def test_trade_balance(open_page, width):
    """4.14.9.3.6: between a two-sided trade's Managers, who won and by how much over a bar that fills from its
    centre toward the winner, in his colour, in proportion to the margin and full at 8 WAR; an even trade reads
    Even with an empty bar; below 700 px the words and bar sit above the two stacked sides."""
    T = trades()
    pairs = [t for t in T["trades"] if len(t["sides"]) == 2]
    won = lambda t: next((T["nodes"][s] for s in t["sides"] if T["nodes"][s]["result"] == "won"), None)   # noqa: E731
    narrow = next(t for t in pairs if won(t) and 1 <= abs(won(t)["margin"]) <= 4)
    even = next(t for t in pairs if not won(t))
    page = open_trades(open_page, "&all=1", width)
    row = page.locator(f"#tx-all .tl-row[data-tx='{narrow['tx']}']")
    w = won(narrow)
    name = T["managers"][w["uid"]]["name"]
    assert row.locator(".tb-words").inner_text() == f"{name} won by {abs(w['margin']):.2f}"
    bar = _bar(row)
    assert abs(bar["share"] - abs(w["margin"]) / 8) <= 0.02 and bar["touches"] <= 1
    ends = {k: row.locator(f".tl-side.is-{k}").get_attribute("data-uid") for k in ("a", "b")}
    assert bar["toward"] == ("left" if ends["a"] == w["uid"] else "right")
    tick = row.locator(f".tl-side[data-uid='{w['uid']}'] .hx-tick").evaluate("e => getComputedStyle(e).backgroundColor")
    assert bar["colour"] == tick                           # the winner's colour
    quiet = page.locator(f"#tx-all .tl-row[data-tx='{even['tx']}']")
    assert quiet.locator(".tb-words").inner_text() == "Even" and quiet.locator(".tb-fill").count() == 0
    box = lambda sel: row.locator(sel).bounding_box()      # noqa: E731
    a, mid, b = box(".tl-side.is-a"), box(".tl-mid"), box(".tl-side.is-b")
    if width < 700:
        assert mid["y"] + mid["height"] <= a["y"] + 1 and a["y"] + a["height"] <= b["y"] + 1
    else:
        assert a["x"] + a["width"] <= mid["x"] + 1 and mid["x"] + mid["width"] <= b["x"] + 1
    big = next((t for t in pairs if won(t) and abs(won(t)["margin"]) >= 8), None)
    if big:
        assert abs(_bar(page.locator(f"#tx-all .tl-row[data-tx='{big['tx']}']"))["share"] - 1) <= 0.02


def test_trade_filters(open_page):
    """4.14.9.3.1: season and Manager pickers start at all, filter the list and stay in the address; a pair with no
    trades says so."""
    page = open_trades(open_page)
    assert page.input_value("select[data-filter='tseason']") == "" and page.input_value("select[data-filter='tmgr']") == ""
    gix = uid("Gixxersean1")
    page.select_option("select[data-filter='tseason']", "2023")
    page.select_option("select[data-filter='tmgr']", gix)
    page.wait_for_function("document.querySelector('#tx-all .tl-count').textContent.trim() === '9 trades'")
    assert "season=2023" in page.url and f"mgr={gix}" in page.url
    assert listed(page) == expected_order("2023", gix) and len(listed(page)) == 9   # 10 or fewer: all shown
    T = trades()
    pairs = {(t["season"], s.split(":")[1]) for t in T["trades"] for s in t["sides"]}
    season, quiet = next((s, r["uid"]) for s in T["seasons"] for r in T["rankings"] if (s, r["uid"]) not in pairs)
    page.select_option("select[data-filter='tseason']", season)
    page.select_option("select[data-filter='tmgr']", quiet)
    page.wait_for_selector("#tx-all .tl-empty")
    assert page.inner_text("#tx-all .tl-empty") == "No trades match these filters."
    assert page.input_value("select[data-filter='tmgr']") == quiet


def test_trade_sorts(open_page):
    """4.14.9.3.2, 4.14.9.3.3: four sorts, each both ways, starting newest first; the address keeps the choice; a
    picked Manager's own side sets the value."""
    page = open_trades(open_page, "&all=1")
    assert page.eval_on_selector_all("#tx-all [data-tsort]", "els => els.map((e) => e.textContent.trim())") == ["Date", "Initial WAR", "Full Chain WAR", "Tree length"]
    assert listed(page) == expected_order()
    assert "Newest first" in page.inner_text("#tx-all .tl-dir")
    page.click("#tx-all .tl-dir")
    page.wait_for_function("location.search.includes('dir=asc')")
    assert listed(page) == expected_order(direction="asc")
    assert trades()["trades"][-1]["date"] == "2022-04-28" and listed(page)[0] == trades()["trades"][-1]["tx"]
    page.click("#tx-all .tl-dir")
    for key in ("initial", "chain", "tree"):
        page.click(f"#tx-all [data-tsort='{key}']")
        page.wait_for_function(f"location.search.includes('sort={key}')")
        assert listed(page) == expected_order(sort=key), key
        assert page.get_attribute(f"#tx-all [data-tsort='{key}']", "aria-pressed") == "true"
    assert listed(page)[0] == LONGEST
    matt = uid("MattCyg")
    page.select_option("select[data-filter='tmgr']", matt)
    page.click("#tx-all [data-tall]")
    page.click("#tx-all [data-tsort='initial']")
    page.click("#tx-all .tl-dir")
    page.wait_for_function("location.search.includes('dir=asc')")
    want = expected_order(mgr=matt, sort="initial", direction="asc")
    assert listed(page) == want
    lowest = min(n["initial"] for n in trades()["nodes"].values() if n["uid"] == matt)
    assert trades()["nodes"][f"{want[0]}:{matt}"]["initial"] == lowest


def test_list_length(open_page):
    """4.14.9.3.4: the first 10 trades (5 on a phone) and a button that shows them all."""
    page = open_trades(open_page)
    total = len(trades()["trades"])
    assert page.locator("#tx-all .tl-row:visible").count() == 10
    assert page.inner_text("#tx-all [data-tall]") == f"Show all {total} trades"
    page.click("#tx-all [data-tall]")
    page.wait_for_function(f"document.querySelectorAll('#tx-all .tl-row').length === {total}")
    assert page.locator("#tx-all [data-tall]").count() == 0
    phone = open_trades(open_page, width=PHONE)
    assert phone.locator("#tx-all .tl-row:visible").count() == 5
    phone.click("#tx-all [data-tall]")
    phone.wait_for_function(f"document.querySelectorAll('#tx-all .tl-row').length === {total}")
    assert phone.locator("#tx-all .tl-row:visible").count() == total


# -- Trade Results --------------------------------------------------------------------------------------------------

def test_who_has_won(open_page):
    """4.14.9.4, 4.14.9.4.1: Managers by net Initial WAR with bars and values in their own columns; former Managers
    grey; a Manager's row sets the filter and moves to All Trades."""
    page = open_trades(open_page)
    R = trades()["rankings"]
    rows = page.locator("#tx-won .tw-row")
    assert rows.count() == len(R)
    assert page.eval_on_selector_all("#tx-won .tw-row", "els => els.map((e) => e.dataset.uid)") == [r["uid"] for r in R]
    first = rows.first
    assert shown("Gixxersean1") in first.inner_text() and first.locator(".tw-n").inner_text() == "27"
    assert first.locator(".tw-rec").inner_text() == f"{R[0]['won']}–{R[0]['lost']}–{R[0]['even']}"
    assert first.locator("[data-col='initial']").inner_text() == signed(R[0]["net_initial"], 1)
    assert first.locator(".hx-fill.is-up").count() == 2
    # a bar never runs under its value: they are separate cells
    overlap = page.evaluate("""() => [...document.querySelectorAll('#tx-won .tw-row')].some((r) => {
      const bars = [...r.querySelectorAll('.tw-bar')], vals = [...r.querySelectorAll('.tw-v')];
      return bars.some((b, i) => b.getBoundingClientRect().right > vals[i].getBoundingClientRect().left + 0.5); })""")
    assert not overlap
    deek = page.locator(f"#tx-won .tw-row[data-uid='{uid('DeekBurg')}']")
    assert "is-former" in deek.get_attribute("class") and deek.locator(".hx-name.is-former").count() == 1
    flex = uid("alwaysflexin")
    page.click(f"#tx-won [data-tmgr-row='{flex}']")
    page.wait_for_function("document.querySelector('#tx-all .tl-count').textContent.trim() === '35 trades'")
    assert page.input_value("select[data-filter='tmgr']") == flex and f"mgr={flex}" in page.url
    assert page.evaluate("document.getElementById('tx-all').getBoundingClientRect().top") < 200


# -- one trade -------------------------------------------------------------------------------------------------------

def test_trade_page(open_page):
    """4.14.9.5, 4.14.9.5.4, 4.14.9.5.4.1, 4.14.9.5.4.2: a trade's address shows it in place of the sections. Two
    sides read as a scoreboard: a Manager at each end in type of 22 px or more, his Initial WAR the header's largest
    number, Full Chain WAR beneath, the result in words over the balance bar between. Three sides keep chips. The
    view is in the address and the link back keeps the filters."""
    page = open_trades(open_page, f"&trade={GIBBS}")
    assert page.inner_text("#hx-trade .tp-when") == "Week 10, 2022"
    assert not page.is_visible("#hx-trades")
    gix, cory = side(GIBBS, "Gixxersean1"), side(GIBBS, "corygraham12")
    mine, theirs = (page.locator(f".tp-side[data-uid='{n['uid']}']") for n in (gix, cory))
    assert mine.locator(".tp-war").inner_text() == signed(gix["initial"]) and theirs.locator(".tp-war").inner_text() == signed(cory["initial"])
    assert mine.locator(".tp-chain").inner_text() == f"{signed(gix['chain'])} Full Chain WAR"
    size = lambda sel: page.eval_on_selector_all(f"#hx-trade {sel}", "els => els.map((e) => parseFloat(getComputedStyle(e).fontSize))")   # noqa: E731
    assert min(size(".tp-side.is-end .hx-name")) >= 22
    assert min(size(".tp-war")) > max(size(".tp-chain b") + size(".tb-words") + size(".tp-when") + size(".tp-side.is-end .hx-name"))
    a, mid, b = (page.locator(sel).bounding_box() for sel in (".tp-side.is-a", ".tp-mid", ".tp-side.is-b"))
    assert a["x"] + a["width"] <= mid["x"] + 1 and mid["x"] + mid["width"] <= b["x"] + 1
    winner = gix if gix["result"] == "won" else cory
    assert page.inner_text("#hx-trade .tp-mid .tb-words") == f"{trades()['managers'][winner['uid']]['name']} won by {abs(winner['margin']):.2f}"
    assert abs(_bar(page.locator("#hx-trade .tp-mid"))["share"] - min(1, abs(winner["margin"]) / 8)) <= 0.02
    assert page.locator("#hx-trade .tp-board .tx-chip").count() == 0
    assert page.get_attribute("[data-tview='trade']", "aria-pressed") == "true" and page.locator(".tv-side").count() == 2
    mid = page.evaluate("(() => { const r = document.querySelector('.tp-views').getBoundingClientRect(); return (r.left + r.right) / 2 - document.documentElement.clientWidth / 2; })()")
    assert abs(mid) <= 2                                   # the Trade and Tree switch is centred
    page.click("[data-tview='tree']")
    page.wait_for_selector("#hx-trade .tt-sec")
    assert "view=tree" in page.url

    full = open_trades(open_page, f"&trade={LONGEST}")       # the widest margin in the league fills its half
    top = side(LONGEST, "alwaysflexin")
    if abs(top["margin"]) >= 8:
        assert abs(_bar(full.locator("#hx-trade .tp-mid"))["share"] - 1) <= 0.02
    three = next(t for t in trades()["trades"] if t["date"] == THREE_TEAM_DATE and len(t["sides"]) == 3)
    trio = open_trades(open_page, f"&trade={three['tx']}")
    assert trio.locator(".tp-sides .tp-side").count() == 3 and trio.locator("#hx-trade .tb-bar").count() == 0
    assert trio.locator(".tp-side .tx-chip").count() == 3 * 2 or trio.locator(".tp-side .tx-chip:not(.is-chain)").count() == 3

    listing = open_trades(open_page, "&season=2022&all=1")
    listing.click(f"#tx-all .tl-row[data-tx='{GIBBS}'] .tl-link")
    listing.wait_for_selector("#hx-trade .tp-when")
    assert f"trade={GIBBS}" in listing.url
    listing.click("#hx-trade .tp-back")
    listing.wait_for_selector("#tx-all .tl-row")
    assert "trade=" not in listing.url and listing.input_value("select[data-filter='tseason']") == "2022"
    listing.go_back()
    listing.wait_for_selector("#hx-trade .tp-when")
    assert f"trade={GIBBS}" in listing.url


def test_trade_view(open_page):
    """4.14.9.5.1: one card per side; each asset's position, seasons, WAR, exit and WAR season by season."""
    page = open_trades(open_page, f"&trade={GIBBS}")
    gix = side(GIBBS, "Gixxersean1")
    gibbs = next(a for a in gix["assets"] if a.get("name") == "Jahmyr Gibbs")
    card = page.locator(f".tv-side[data-uid='{gix['uid']}'] .ta-card", has_text="Jahmyr Gibbs")
    text = card.inner_text()
    assert "2023 1st, pick 1.01" in text and "On roster" in text and signed(gibbs["war"]) in text
    assert card.locator(".ta-season:not(.is-none)").count() == len(gibbs["by_season"]) >= 4
    for season, row in gibbs["by_season"].items():
        cell = card.locator(f".ta-season[data-season='{season}']")
        assert signed(row["war"]) in cell.inner_text()
        assert ("is-up" if row["war"] > 0 else "is-down") in cell.get_attribute("class")
    # one column per season from the trade to now, shared by every row of every side; every row one height
    seasons = [s for s in sorted(trades()["seasons"]) if s >= "2022"]
    assert page.eval_on_selector_all(".tv-cols .tv-coly", "els => els.map((e) => e.textContent)") == seasons
    assert card.locator(".ta-season").count() == len(seasons)
    assert card.locator(".ta-season[data-season='2022']").get_attribute("class").split()[-1] == "is-none"
    rows = page.eval_on_selector_all(".tv-table .ta-row", """els => els.map((e) => { const r = e.getBoundingClientRect();
      const c = e.querySelector(".ta-season[data-season='2024']").getBoundingClientRect(); return [Math.round(r.height), Math.round(c.left)]; })""")
    assert len(rows) == 4 and len({h for h, _ in rows}) == 1 and len({x for _, x in rows}) == 1
    head_x = page.evaluate("Math.round(document.querySelectorAll('.tv-cols .tv-coly')[2].getBoundingClientRect().left)")
    assert abs(head_x - rows[0][1]) <= 1
    white = page.locator(f".tv-side[data-uid='{gix['uid']}'] .ta-card", has_text="Rachaad White")
    assert "Traded" in white.inner_text() and white.locator(".pill").inner_text() == "RB"


def test_pick_assets(open_page):
    """4.14.9.5.2: a pick traded before its draft names the Player it became; a pick not yet used shows its pick
    value and Still open."""
    page = open_trades(open_page, f"&trade={GIBBS}")
    rice = page.locator(".ta-card", has_text="Brenden Rice")
    text = rice.inner_text()
    assert "2024 3rd, traded before the draft" in text and "Traded" in text and "–" in rice.locator(".ta-war").inner_text()
    T = trades()
    node, asset = next((n, a) for n in T["nodes"].values() for a in n["assets"] if a.get("unresolved") and a.get("basis") == "forecast" and a.get("value") is not None)
    open_pick = open_trades(open_page, f"&trade={node['tx']}")
    third = asset["group"].split("-")[1]
    rnd = {1: "1st", 2: "2nd", 3: "3rd"}[asset["round"]]
    card = open_pick.locator(f".tv-side[data-uid='{node['uid']}'] .ta-card", has_text=f"{third} {rnd} (forecast)").first
    text = card.inner_text()
    assert f"{asset['season']} {rnd}" in text and "pick value" in text and "Still open" in text and signed(asset["value"]) in text


def test_tree_view(open_page):
    """4.14.9.5.3: one side's tree at a time; the side switch changes it and the address."""
    gix, cory = uid("Gixxersean1"), uid("corygraham12")
    page = open_trades(open_page, f"&trade={GIBBS}&view=tree")
    assert page.get_attribute("#hx-trade .tt-sec", "data-side") == gix          # the first side
    assert page.get_attribute(f"[data-tside='{gix}']", "aria-pressed") == "true"
    assert page.locator("#hx-trade .tt-sec h3").count() == 0     # the side switch stands where a heading would
    assert page.get_attribute("#hx-trade .tt-sec", "aria-label") == f"{shown('Gixxersean1')}'s side of the trade tree"
    assert page.inner_text(f"[data-tside='{gix}']") == f"{shown('Gixxersean1')}'s side"
    switch, sec = (page.evaluate(f"document.querySelector('{sel}').getBoundingClientRect().left") for sel in (".tt-sides", ".tt-sec"))
    assert switch - sec < 40
    page.click(f"[data-tside='{cory}']")
    page.wait_for_function(f"document.querySelector('#hx-trade .tt-sec').dataset.side === '{cory}'")
    assert f"side={cory}" in page.url
    assert page.locator(".tt-desk .tn-card").count() == side(GIBBS, "corygraham12")["tree_size"]


def _segments(page):
    """Every line as horizontal and vertical stretches, from its path."""
    return page.evaluate("""() => [...document.querySelectorAll('.tt-lines path')].map((p) => {
      const segs = [];
      let x = 0, y = 0;
      for (const [, cmd, nums] of p.getAttribute('d').matchAll(/([MHV])([^MHV]*)/g)) {
        const n = nums.trim().split(/[ ,]+/).map(Number);
        if (cmd === 'M') { [x, y] = n; }
        if (cmd === 'H') { segs.push(['h', y, x, n[0]]); x = n[0]; }
        if (cmd === 'V') { segs.push(['v', x, y, n[0]]); y = n[0]; }
      }
      return { from: p.dataset.line, to: p.dataset.to, segs };
    })""")


def no_shared_stretch(lines) -> None:
    stretches = [(kind, at, min(a, b), max(a, b), i) for i, line in enumerate(lines) for kind, at, a, b in line["segs"]]
    for i, (kind, at, lo, hi, owner) in enumerate(stretches):
        for kind2, at2, lo2, hi2, owner2 in stretches[i + 1:]:
            if owner != owner2 and kind == kind2 and abs(at - at2) < 2:
                assert min(hi, hi2) - max(lo, lo2) <= 1, f"lines {owner} and {owner2} share a stretch"


def no_line_behind_a_card(page, lines) -> None:
    """A level stretch of a line never runs through a card's box (a line to a far column goes below the cards)."""
    plane = page.evaluate("(() => { const r = document.querySelector('.tt-plane').getBoundingClientRect(); return [r.left, r.top]; })()")
    boxes = page.eval_on_selector_all(".tt-desk .tn-card", "els => els.map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })")
    for line in lines:
        for kind, at, a, b in line["segs"]:
            if kind != "h":
                continue
            lo, hi = min(a, b) + plane[0], max(a, b) + plane[0]
            y = at + plane[1]
            for left, top, right, bottom in boxes:
                assert not (top < y < bottom and lo < right - 1 and hi > left + 1), f"line from {line['from']} runs behind a card"


def test_desktop_tree(open_page):
    """4.14.9.5.3.1: cards in columns by step, the first outlined, a line from each traded asset's row to the trade it
    went into; no two lines share a stretch."""
    root = side(GIBBS, "Gixxersean1")
    page = open_trades(open_page, f"&trade={GIBBS}&view=tree")
    cards = page.locator(".tt-desk .tn-card")
    assert cards.count() == root["tree_size"] == 4
    lefts = page.eval_on_selector_all(".tt-desk .tn-card", "els => els.map((e) => e.style.left)")
    assert len(set(lefts)) == 3
    assert page.locator(".tt-desk .tn-card.is-root").count() == 1
    lines = _segments(page)
    assert len(lines) == sum(len(x["parents"]) for x in root["tree"]) == 4
    white = next(i for i, a in enumerate(root["assets"]) if a.get("name") == "Rachaad White")
    white_line = next(line for line in lines if line["from"] == f"{root['id']}:{white}")
    assert white_line["to"] == root["assets"][white]["next"]
    two = next(x for x in root["tree"] if len(x["parents"]) == 2)
    assert sum(1 for line in lines if line["to"] == two["id"]) == 2
    # a line starts at the middle of its asset's row and ends at the left edge of its card
    geo = page.evaluate(f"""() => {{
      const plane = document.querySelector('.tt-plane').getBoundingClientRect();
      const row = document.querySelector('.tt-desk .tn-card[data-node="{root['id']}"] .tn-row[data-asset="{white}"]').getBoundingClientRect();
      const card = document.querySelector('.tt-desk .tn-card[data-node="{root['assets'][white]['next']}"]').getBoundingClientRect();
      return {{ y: row.top + row.height / 2 - plane.top, x1: document.querySelector('.tt-desk .tn-card.is-root').getBoundingClientRect().right - plane.left, x2: card.left - plane.left }}; }}""")
    first, last = white_line["segs"][0], white_line["segs"][-1]
    assert abs(first[1] - geo["y"]) <= 1.5 and abs(first[2] - geo["x1"]) <= 1.5 and abs(last[3] - geo["x2"]) <= 1.5
    no_shared_stretch(lines)
    no_line_behind_a_card(page, lines)

    big = open_trades(open_page, f"&trade={LONGEST}&view=tree&side={uid('alwaysflexin')}")
    lines = _segments(big)
    no_shared_stretch(lines)
    no_line_behind_a_card(big, lines)
    # no card sits on another
    boxes = big.eval_on_selector_all(".tt-desk .tn-card", "els => els.map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })")
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            assert a[2] <= b[0] + 1 or b[2] <= a[0] + 1 or a[3] <= b[1] + 1 or b[3] <= a[1] + 1


def test_tree_card_heads(open_page):
    """4.14.9.5.3.8: each later card names the Manager the trade was made with, edged in his colour, with the week
    and season and the trade's Initial WAR as the card's largest number."""
    T = trades()
    root = side(LONGEST, "alwaysflexin")
    page = open_trades(open_page, f"&trade={LONGEST}&view=tree&side={uid('alwaysflexin')}")
    later = [x for x in root["tree"] if x["gen"] > 0]
    assert later
    edges = {}
    for x in later:
        n = T["nodes"][x["id"]]
        t = next(t for t in T["trades"] if t["tx"] == n["tx"])
        partner = next(s.split(":")[1] for s in t["sides"] if s != n["id"])
        card = page.locator(f".tt-desk .tn-card[data-node='{n['id']}']")
        assert card.locator(".tn-title").inner_text() == f"with {T['managers'][partner]['name']}"
        assert f"Week {t['week']}, {t['season']}" in card.locator(".tn-totals").inner_text()
        assert card.locator(".tn-war").inner_text().endswith(signed(n["initial"]))
        seen = card.evaluate("""(c) => ({ war: parseFloat(getComputedStyle(c.querySelector('.tn-war')).fontSize),
          rest: Math.max(...[...c.querySelectorAll('.ta-war, .tn-title, .ta-name')].map((e) => parseFloat(getComputedStyle(e).fontSize))),
          edge: getComputedStyle(c).boxShadow })""")
        assert seen["war"] > seen["rest"]
        assert "4px 0px 0px 0px inset" in seen["edge"]
        edges.setdefault(partner, set()).add(seen["edge"])
    assert all(len(v) == 1 for v in edges.values())        # one colour per Manager
    assert len({next(iter(v)) for v in edges.values()}) >= 3   # and different Managers differ
    first = page.locator(".tt-desk .tn-card.is-root")
    assert "4px 0px 0px 0px inset" not in first.evaluate("c => getComputedStyle(c).boxShadow")


def test_tree_running_totals(open_page):
    """4.14.9.5.3.9: each column is headed by the sum of the Initial WAR of its trades and of every column before."""
    T = trades()
    root = side(LONGEST, "alwaysflexin")
    page = open_trades(open_page, f"&trade={LONGEST}&view=tree&side={uid('alwaysflexin')}")
    shown_totals = page.eval_on_selector_all(".tt-desk .tt-step", "els => els.map((e) => [Number(e.dataset.step), e.querySelector('.tt-run b').textContent])")
    run, want = 0.0, []
    for g in sorted({x["gen"] for x in root["tree"]}):
        run += sum(T["nodes"][x["id"]]["initial"] or 0 for x in root["tree"] if x["gen"] == g)
        want.append([g, signed(run)])
    assert shown_totals == want and len(want) >= 3
    assert all("Running total" in t for t in page.eval_on_selector_all(".tt-desk .tt-step", "els => els.map((e) => e.textContent)"))
    # a heading stays inside its own column
    boxes = page.eval_on_selector_all(".tt-desk .tt-step", "els => els.map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.right, e.scrollWidth - e.clientWidth]; })")
    assert all(b[2] <= 1 for b in boxes) and all(a[1] <= b[0] for a, b in zip(boxes, boxes[1:]))


def test_single_trade_tree(open_page):
    """4.14.9.5.3: a trade with nothing traded on still has a Tree view: one card, no lines."""
    T = trades()
    node = next(n for n in T["nodes"].values() if n["tree_size"] == 1 and not n["tree"] and len(n["assets"]) >= 2)
    for width in (WIDE, PHONE):
        page = open_trades(open_page, f"&trade={node['tx']}&view=tree&side={node['uid']}", width)
        assert page.get_attribute("[data-tview='tree']", "aria-pressed") == "true"
        shown = ".tt-desk" if width == WIDE else ".tt-phone"
        assert page.locator(f"{shown} .tn-card:visible").count() == 1
        assert page.locator(f"{shown} .tn-card .tn-row").count() == len(node["assets"])
        assert page.locator(".tt-lines path").count() == 0 and page.locator(".tt-phone [data-branch]").count() == 0


def test_tree_takes_the_window(open_page):
    """4.14.9.5.3.2: at 700 px and wider the tree's section spans the window less 32 px a side, past the page column."""
    page = open_trades(open_page, f"&trade={LONGEST}&view=tree&side={uid('alwaysflexin')}", 1920)
    box = page.evaluate("(() => { const r = document.querySelector('.tt-sec').getBoundingClientRect(); return [r.left, r.right, document.documentElement.clientWidth, document.getElementById('hx-tabs').getBoundingClientRect().width]; })()")
    assert 24 <= box[0] <= 40 and 24 <= box[2] - box[1] <= 48
    assert box[1] - box[0] > box[3] + 300
    assert no_sideways_scroll(page)


def test_wide_tree(open_page):
    """4.14.9.5.3.2: a tree wider than its section scrolls inside it; the page stays still."""
    page = open_trades(open_page, f"&trade={LONGEST}&view=tree&side={uid('alwaysflexin')}")
    assert page.locator(".tt-desk .tn-card").count() == 15
    assert page.evaluate("(() => { const d = document.querySelector('.tt-desk'); return d.scrollWidth > d.clientWidth + 100; })()")
    assert no_sideways_scroll(page)
    assert page.get_attribute(".tt-desk", "tabindex") == "0"


@pytest.mark.parametrize("width", [360, PHONE])
def test_phone_tree(open_page, width):
    """4.14.9.5.3.3, 4.14.9.5.3.4: a traded asset's row opens and closes the trade it went into, beneath it; a trade
    two assets lead to shows once."""
    root = side(GIBBS, "Gixxersean1")
    white = next(i for i, a in enumerate(root["assets"]) if a.get("name") == "Rachaad White")
    nxt = root["assets"][white]["next"]
    page = open_trades(open_page, f"&trade={GIBBS}&view=tree", width)
    assert not page.is_visible(".tt-desk") and page.locator(".tt-phone .tn-card").count() == 1
    branch = f".tt-phone [data-branch='{root['id']}:{white}']"
    assert page.get_attribute(branch, "aria-expanded") == "false"
    assert page.evaluate(f"document.querySelector(\"{branch}\").getBoundingClientRect().height") >= 48
    page.click(branch)
    page.wait_for_selector(f".tt-phone .tn-kids .tn-card[data-node='{nxt}']")
    assert page.get_attribute(branch, "aria-expanded") == "true"
    assert f"with {shown('alwaysflexin')}" in page.inner_text(f".tt-phone .tn-card[data-node='{nxt}'] .tn-title")
    below = page.evaluate(f"""() => document.querySelector(".tt-phone .tn-card[data-node='{nxt}']").getBoundingClientRect().top
      >= document.querySelector("{branch}").getBoundingClientRect().bottom - 1""")
    assert below
    page.click(branch)
    page.wait_for_function(f"!document.querySelector(\".tt-phone .tn-card[data-node='{nxt}']\")")
    for _ in range(12):                                   # open every branch
        closed = page.locator(".tt-phone [data-branch][aria-expanded='false']")
        if not closed.count():
            break
        closed.first.click()
        page.wait_for_timeout(50)
    assert page.locator(".tt-phone .tn-card").count() == root["tree_size"]
    two = next(x for x in root["tree"] if len(x["parents"]) == 2)
    assert page.locator(f".tt-phone .tn-card[data-node='{two['id']}']").count() == 1
    assert page.locator(".tt-phone .tn-above").count() == 1
    assert no_sideways_scroll(page)


# -- redraft and empty ------------------------------------------------------------------------------------------------

def test_redraft_trades(open_page):
    """4.14.9.6: redraft has three standout cards, no tree, no Full Chain WAR, two sorts, and no Tree switch."""
    T = trades("redraft")
    page = open_trades(open_page, league="redraft")
    assert page.locator(".ts-card").count() == sum(1 for k in ("lopsided", "blockbuster", "longest_tree", "one_sided", "frequent") if T["superlatives"].get(k)) == 3
    assert not page.is_visible("#tx-longest")
    assert page.eval_on_selector_all("#tx-all [data-tsort]", "els => els.map((e) => e.textContent.trim())") == ["Date", "Initial WAR"]
    assert page.locator("#tx-won [data-col='chain']").count() == 0 and page.locator("#tx-tip-chain").count() == 0
    page.click("#tx-all [data-tall]")
    assert len(listed(page)) == len(T["trades"]) == 13
    assert page.locator("#tx-all .tl-tree").count() == 0
    page.locator("#tx-all .tl-link").first.click()
    page.wait_for_selector("#hx-trade .tp-when")
    assert page.locator("[data-tview]").count() == 0 and page.locator(".tx-chip.is-chain").count() == 0
    assert page.locator(".tv-side").count() == 2


def test_no_trades(open_page):
    """4.14.9.6.1: a league with no trades shows one line and no empty section."""
    page = open_trades(open_page, state="notrades", wait="#tx-empty .tx-none")
    assert page.inner_text("#tx-empty") == "This league has no trades yet."
    assert page.locator("#hx-trades > section:visible").count() == 0


# -- the measures explained --------------------------------------------------------------------------------------------

def test_measures_explained(open_page):
    """4.14.9.7: the Initial WAR and Full Chain WAR headers explain themselves on focus, hover or tap; Escape hides."""
    page = open_trades(open_page)
    for key, word in (("initial", "Initial WAR"), ("chain", "Full Chain WAR")):
        tip = f"#tx-tip-{key}"
        button = f"#tx-won [aria-describedby='tx-tip-{key}']"
        assert not page.is_visible(tip)
        page.focus(button)
        page.wait_for_selector(tip, state="visible")
        assert page.inner_text(tip).startswith(word) and page.inner_text(tip).count(".") == 1
        page.keyboard.press("Escape")
        page.wait_for_selector(tip, state="hidden")
        page.hover(button)
        page.wait_for_selector(tip, state="visible")
        page.mouse.move(5, 5)
        page.wait_for_selector(tip, state="hidden")
    phone = open_trades(open_page, width=PHONE)
    phone.click("#tx-won [aria-describedby='tx-tip-chain']")
    phone.wait_for_selector("#tx-tip-chain", state="visible")
    box = phone.evaluate("(() => { const r = document.getElementById('tx-tip-chain').getBoundingClientRect(); return [r.left, r.right, window.innerWidth]; })()")
    assert box[0] >= 0 and box[1] <= box[2]


def test_scored_page(open_page):
    """4.14.9.7.1: the Trades tab and a trade link to How Trades Are Scored, which explains the measures and picks and
    links to How Pick Values Work and back."""
    page = open_trades(open_page, f"&trade={GIBBS}")
    assert page.get_attribute("#hx-trade .tx-scored", "href").startswith("trades-scored.html")
    page = open_trades(open_page)
    page.click("#tx-won .tx-scored")
    page.wait_for_selector("body[data-scored-ready]", state="attached")
    assert "trades-scored.html" in page.url
    assert page.inner_text("h1") == "How Trades Are Scored"
    assert page.eval_on_selector_all(".sc-page h2", "els => els.map((e) => e.textContent.trim())") == ["Initial WAR", "Full Chain WAR", "Won, Lost or Even", "Picks"]
    assert "0.5 WAR" in page.inner_text(".sc-page")
    assert page.locator(".sc-page a", has_text="How Pick Values Work").get_attribute("href") == "../pick-values.html"
    back = page.get_attribute("#sc-back", "href")
    assert "tab=trades" in back and f"league={LEAGUE}" in back
    assert page.get_attribute("meta[name='robots']", "content") == "noindex"


# -- layout -------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("width", [360, PHONE, 414, 440])
def test_trades_layout(open_page, width):
    """4.14.9.8, 4.14.9.8.1: one column below 700 px, 48 px targets, no sideways scroll; the rankings as four cells
    without bars."""
    page = open_trades(open_page, width=width)
    assert no_sideways_scroll(page)
    small = page.evaluate("""() => [...document.querySelectorAll('#hx-trades a, #hx-trades button, #hx-trades select')]
      .filter((e) => e.offsetParent !== null).map((e) => [e.className || e.tagName, Math.round(e.getBoundingClientRect().height)]).filter(([, h]) => h < 48)""")
    assert small == []
    cells = page.evaluate("""() => [...document.querySelectorAll('#tx-won .tw-row')].map((r) => [...r.children].filter((c) => c.offsetParent !== null).length)""")
    assert set(cells) == {4}
    assert page.locator("#tx-won .tw-track:visible").count() == 0
    tops = page.eval_on_selector_all("#hx-trades > section", "els => els.filter((e) => !e.hidden).map((e) => Math.round(e.getBoundingClientRect().left))")
    assert len(set(tops)) == 1

    trade = open_trades(open_page, f"&trade={GIBBS}", width)
    boxes = trade.eval_on_selector_all(".tv-side", "els => els.map((e) => { const r = e.getBoundingClientRect(); return [r.top, r.bottom]; })")
    assert boxes[1][0] >= boxes[0][1]                      # the two sides stack
    assert no_sideways_scroll(trade)
    small = trade.evaluate("""() => [...document.querySelectorAll('#hx-trade a, #hx-trade button')]
      .filter((e) => e.offsetParent !== null).map((e) => [e.className, Math.round(e.getBoundingClientRect().height)]).filter(([, h]) => h < 48)""")
    assert small == []


def test_trades_grid_wide(open_page):
    """4.14.9.8: at 1280 px the five standout cards share one row."""
    page = open_trades(open_page)
    assert len(set(page.eval_on_selector_all(".ts-card", "els => els.map((e) => Math.round(e.getBoundingClientRect().top))"))) == 1


@pytest.mark.parametrize("width", [360, WIDE])
def test_names_fit(open_page, width):
    """4.14.9.9: Player names wrap or shorten to fit, with the full name in the tooltip; none is clipped."""
    for query in ("&all=1", f"&trade={GIBBS}", f"&trade={LONGEST}&view=tree"):
        page = open_trades(open_page, query, width)
        clipped = page.evaluate("""() => [...document.querySelectorAll('#hx-trades .nm, #hx-trade .nm')].filter((e) => e.offsetParent !== null).filter((e) => {
          const r = document.createRange(); r.selectNodeContents(e);
          const text = r.getBoundingClientRect(), box = e.getBoundingClientRect();
          let p = e.parentElement;
          while (p && getComputedStyle(p).overflow === 'visible') p = p.parentElement;
          const clip = p ? p.getBoundingClientRect() : { left: 0, right: window.innerWidth };
          return text.width > box.width + 1 && !e.classList.contains('is-wrap') || text.right > clip.right + 1;
        }).map((e) => e.textContent)""")
        assert clipped == [], (query, clipped)
        untitled = page.evaluate("""() => [...document.querySelectorAll('#hx-trades .nm, #hx-trade .nm')].filter((e) => e.dataset.full && e.textContent !== e.dataset.full && e.title !== e.dataset.full).length""")
        assert untitled == 0
