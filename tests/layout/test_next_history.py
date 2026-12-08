"""History at /next/ (history-page 4.14 and children; next-history-a design.md).

Each test serves the league's real files, edited into one History state where needed
(tests/layout/history_states.py), and checks what History draws from them. Expected values are worked out
here from the same files.
"""

from __future__ import annotations

from tests.layout.controls import LEAGUE, RETIRED_ID
from tests.layout.history_states import install_history, read, season

WIDE, PHONE = 1280, 390


def open_history(open_page, query: str = "", width: int = WIDE, state: str = "now", league: str = LEAGUE):
    page, _ = open_page(f"next/history.html?league={league}{query}", width)
    install_history(page, state if league == LEAGUE else "now")
    return page


def records() -> dict:
    return read(f"{LEAGUE}/records.json")


def book() -> dict:
    return read(f"{LEAGUE}/record-book.json")


def name_of() -> dict:
    return {u: m["name"] for u, m in records()["managers"].items()}


def one_decimal(v: float) -> str:
    return f"{v:,.1f}"


# -- the page and its sub-tabs ----------------------------------------------------------------------------------

def test_history_page(open_page):
    """4.14: the sub-tabs and Overview's sections."""
    page = open_history(open_page)
    assert page.eval_on_selector_all("#hx-tabs a.hx-tab", "els => els.map((e) => e.textContent.trim())") == ["Overview", "Record Book", "Trades", "Drafts"]
    assert page.locator("#hx-tabs a[aria-current='page']").inner_text() == "Overview"
    heads = page.eval_on_selector_all("#hx-overview .hx-h", "els => els.map((e) => e.textContent.trim())")
    assert heads == ["Champions", "All-Time Standings", "League Records", "Players With the Most Titles"]


def test_sub_tabs(open_page):
    """4.14.1: the Record Book in the address; Trades and Drafts tabs of the page."""
    page = open_history(open_page, league="redraft")
    page.click("#hx-tabs a[data-tab-link='records']")
    page.wait_for_selector("#hx-book .rb-card")
    assert "tab=records" in page.url
    trades = page.locator("#hx-tabs a", has_text="Trades").get_attribute("href")
    assert trades.startswith("history.html?") and "tab=trades" in trades and "league=redraft" in trades
    drafts = page.locator("#hx-tabs a", has_text="Drafts").get_attribute("href")
    assert drafts.startswith("history.html?") and "tab=drafts" in drafts and "league=redraft" in drafts
    page.go_back()
    page.wait_for_selector("#hx-champs .hc-card")
    assert "tab=records" not in page.url
    page.click("#hx-tabs a[data-tab-link='trades']")
    page.wait_for_selector("#tx-all .tl-row")
    assert "tab=trades" in page.url and page.locator("#hx-tabs a[aria-current='page']").inner_text() == "Trades"
    page.click("#hx-tabs a[data-tab-link='drafts']")
    page.wait_for_selector("#dr-board .dc-cell", state="attached")
    assert "tab=drafts" in page.url and page.locator("#hx-tabs a[aria-current='page']").inner_text() == "Drafts"
    assert page.locator("#hx-trades").is_hidden() and page.locator("#hx-overview").is_hidden()


# -- Overview ------------------------------------------------------------------------------------------------

def test_champion_cards(open_page):
    """4.14.2: oldest first, left to right, the season in progress last; 2022 reads alwaysflexin, 9-5, 1,505.5,
    runner-up, last place and best Player."""
    page = open_history(open_page)
    champs = records()["champions"]
    seasons = page.eval_on_selector_all(".hc-card.is-champ", "els => els.map((e) => e.dataset.season)")
    assert seasons == sorted(c["season"] for c in champs)
    xs = page.eval_on_selector_all(".hc-list > .hc-card", "els => els.map((e) => e.getBoundingClientRect().x)")
    assert xs == sorted(xs) and "is-progress" in page.locator(".hc-list > .hc-card").last.get_attribute("class")
    names = name_of()
    c = next(x for x in champs if x["season"] == "2022")
    card = page.locator(".hc-card[data-season='2022']").inner_text()
    for part in (names[c["champion"]], c["team_name"], f"{c['record']['wins']}–{c['record']['losses']}", one_decimal(c["points"]),
                 f"Runner-up: {names[c['runner_up']]}", f"Last: {names[c['last']]}", f"Best Player: {c['best_player']['name']}, {c['best_player']['war']:.2f} WAR"):
        assert part in card, part
    assert page.locator(".hc-card[data-season='2022'] .tag-gold").count() == 1


def test_season_in_progress(open_page):
    """4.14.2.1: a dashed card names the Title Forecast favourite and the next two; gone once a champion exists."""
    page = open_history(open_page)
    teams = sorted(read(f"{LEAGUE}.json")["teams"], key=lambda t: -t["title"])
    card = page.locator(".hc-card.is-progress")
    assert card.count() == 1
    text = card.inner_text()
    assert season() in text and teams[0]["display_name"] in text and f"{teams[0]['title'] * 100:.1f}%" in text
    assert teams[1]["display_name"] in text and teams[2]["display_name"] in text
    page = open_history(open_page, state="complete")
    assert page.locator(".hc-card.is-progress").count() == 0
    assert page.locator(f".hc-card.is-champ[data-season='{season()}']").count() == 1


def test_all_time_standings(open_page):
    """4.14.3 and 4.14.3.1: standings order, medals, playoffs and difference; former Managers last, grey, no rank."""
    page = open_history(open_page)
    st = records()["standings"]
    users = page.eval_on_selector_all(".hs-row", "els => els.map((e) => e.dataset.user)")
    current = [s for s in st if s["current"]]
    former = [s for s in st if not s["current"]]
    assert users == [s["user"] for s in sorted(current, key=lambda s: s["rank"])] + [s["user"] for s in former]
    top = sorted(current, key=lambda s: s["rank"])[0]
    row = page.locator(f".hs-row[data-user='{top['user']}']")
    assert row.locator(".hs-rec").inner_text() == f"{top['record']['wins']}–{top['record']['losses']}"
    assert row.locator(".hs-pct").inner_text() == f"{top['pct'] * 100:.1f}%"
    assert row.locator(".m-gold").count() == (1 if top["first_place"] else 0)
    assert row.locator(".hs-po").inner_text() == str(top["playoffs"])
    assert f"{round(top['diff']):,}" in row.locator(".hs-diff").inner_text()
    first_former = page.locator(f".hs-row[data-user='{former[0]['user']}']")
    assert "is-divider" in first_former.get_attribute("class") and first_former.locator(".hs-rank").inner_text() == ""
    assert first_former.locator("a.hx-name.is-former.mg-link").count() == 1


def test_shared_ranks(open_page):
    """4.14.3.2: equal values share a rank and the next rank skips."""
    page = open_history(open_page, "&tab=records", state="tied")
    ranks = page.eval_on_selector_all("#rb-high_team .rb-rank", "els => els.map((e) => e.textContent.trim())")
    assert ranks[:5] == ["1", "2", "3", "4", "4"]


def test_league_record_cards(open_page):
    """4.14.4: five record cards, each linking to its Record Book category."""
    page = open_history(open_page)
    cards = page.locator("a.hr-card")
    assert cards.count() == 5
    hi = records()["weekly"]["high_team"][0]
    first = cards.first
    assert one_decimal(hi["value"]) in first.inner_text() and name_of()[hi["user"]] in first.inner_text()
    assert "tab=records" in first.get_attribute("href") and "cat=high_team" in first.get_attribute("href")


def test_most_titles(open_page):
    """4.14.4.1: five Players, one gold dot per title."""
    page = open_history(open_page)
    top = records()["players"]["championships"]["ALL"][0]
    rows = page.locator(".ht-row")
    assert rows.count() == 5 and top["name"] in rows.first.inner_text()
    assert rows.first.locator(".ht-dot").count() == top["value"]


def test_former_manager_address(open_page):
    """4.14.5: the former Manager card's address opens that Manager's club page in the shown league."""
    uid = "795789754338783232"                                              # held a dynasty roster in 2022 only
    page, _ = open_page(f"next/history.html?league={LEAGUE}&manager={uid}", WIDE)
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-overview']", state="attached", timeout=15000)
    assert "managers.html" in page.url and f"league={LEAGUE}" in page.url and f"manager={uid}" in page.url
    assert "is-former" in page.locator("#mg-club").get_attribute("class")
    shown = dict(page.eval_on_selector_all("[data-card='summary'] .ms-kv", "els => els.map((e) => [e.querySelector('dt').innerText.trim(), e.querySelector('dd').innerText.trim()])"))
    assert (shown["Seasons"], shown["Record"], shown["Win Percentage"]) == ("2022, 1 season", "6–8", "42.9%")
    page.go_back()                                                          # the old address is replaced, not stacked
    page.wait_for_timeout(300)
    assert "history.html" not in page.url or "manager=" not in page.url
    # History no longer holds the card: a former Manager's name there links to the club page
    page = open_history(open_page)
    link = page.locator(f".hs-row[data-user='{RETIRED_ID}'] a.mg-link")
    assert link.count() == 1 and link.get_attribute("href") == f"managers.html?league={LEAGUE}&manager={RETIRED_ID}" and "is-former" in link.get_attribute("class")
    assert page.locator("#hx-dialog").evaluate("d => d.open") is False and page.locator(".hk-facts").count() == 0


# -- Record Book --------------------------------------------------------------------------------------------------

def test_record_book_teams(open_page):
    """4.14.6: eight categories, top five each; Lowest score starts with the league's lowest."""
    page = open_history(open_page, "&tab=records")
    assert page.locator(".rb-grid .rb-card").count() == 8
    assert page.locator("#rb-high_team .rb-row").count() == 5
    lo = records()["weekly"]["low_team"][0]
    names = name_of()
    first = page.locator("#rb-low_team .rb-row").first.inner_text()
    assert names[lo["user"]] in first and one_decimal(lo["value"]) in first and f"Wk {lo['week']} {lo['season']} vs {names[lo['opp']]}" in first


def test_record_book_players(open_page):
    """4.14.6.1: six Player categories, the career lists on the second row; RB best season WAR names the main holder."""
    page = open_history(open_page, "&tab=records&kind=players&pos=RB")
    cats = page.eval_on_selector_all(".rb-grid .rb-card", "els => els.map((e) => e.dataset.cat)")
    assert cats == ["best_games", "season_war", "bench_games", "career_war", "career", "championships"]
    e = records()["players"]["season_war"]["RB"][0]
    first = page.locator("#rb-season_war .rb-row").first.inner_text()
    assert e["name"] in first and f"{e['value']:.2f}" in first and e["season"] in first
    if e["user"]:
        assert name_of()[e["user"]] in first


def test_record_marks(open_page):
    """4.14.6.2: the #1 row gold, this season's entries with the season tag, the latest week's with New this week."""
    page = open_history(open_page, "&tab=records", state="fresh")
    assert "is-gold" in page.locator("#rb-high_team .rb-row").first.get_attribute("class")
    current = [i for i, e in enumerate(records()["weekly"]["high_team"][:5]) if e["current"]]
    assert current, "a current-season entry in the top five"
    row = page.locator("#rb-high_team .rb-row").nth(current[0])
    assert row.locator(".tag-silver").inner_text() == season() and row.locator(".tag-new").count() == 1


def test_top_25_dialog(open_page):
    """4.14.6.3: 25 rows in a dialog, opened at the first row; Escape closes it and focus returns to the button."""
    page = open_history(open_page, "&tab=records")
    page.click("#rb-high_team button.rb-top25")
    dlg = page.locator("#hx-dialog")
    assert dlg.evaluate("d => d.open") and dlg.locator(".rb-row").count() == 25
    assert dlg.evaluate("d => d.scrollTop") == 0 and dlg.locator(".rb-row").first.locator(".rb-rank").inner_text() == "1"
    page.keyboard.press("Escape")
    assert not dlg.evaluate("d => d.open")
    assert page.evaluate("document.activeElement.dataset.top25") == "high_team"


def test_record_filters(open_page):
    """4.14.6.4 and 4.14.6.4.1: a season or Manager fills each list and its top 25 with its own entries in rank
    order, league ranks kept; career lists ignore the season filter."""
    page = open_history(open_page, "&tab=records")
    page.click(f"button[data-season-f='{season()}']")
    page.wait_for_timeout(200)
    subs = page.eval_on_selector_all("#rb-high_team .rb-sub", "els => els.map((e) => e.textContent)")
    want = [e for e in book()["teams"]["high_team"] if e["season"] == season()][:5]
    assert len(subs) == len(want) and all(f" {season()} " in s for s in subs)
    assert page.eval_on_selector_all("#rb-high_team .rb-rank", "els => els.map((e) => e.textContent)") == [str(e["rank"]) for e in want]
    page.click("button[data-season-f='']")
    top25 = {e["user"] for e in records()["weekly"]["high_team"]}
    mine = {}
    for e in book()["teams"]["high_team"]:
        mine.setdefault(e["user"], []).append(e)
    outside = next(u for u, rows in mine.items() if u not in top25 and len(rows) >= 25)
    page.select_option("select[data-filter='mgr']", outside)
    page.wait_for_timeout(200)
    ranks = page.eval_on_selector_all("#rb-high_team .rb-rank", "els => els.map((e) => e.textContent)")
    assert ranks == [str(e["rank"]) for e in mine[outside][:5]] and int(ranks[0]) > 25
    page.click("#rb-high_team button.rb-top25")
    assert page.locator("#hx-dialog .rb-row").count() == 25
    overlap = page.evaluate("""() => [...document.querySelectorAll('#hx-dialog .rb-row')].filter((row) => {
        const r = document.createRange(); r.selectNodeContents(row.querySelector('.rb-rank'));
        return r.getBoundingClientRect().right > row.querySelector('.rb-main').getBoundingClientRect().left; }).length""")
    assert overlap == 0, "ranks never run into names, even with three or four digits"
    page.keyboard.press("Escape")
    page.click("button[data-kind='players']")
    page.click(f"button[data-season-f='{season()}']")
    page.wait_for_timeout(200)
    assert "All seasons" in page.locator("#rb-career").inner_text()


def test_category_address(open_page):
    """4.14.6.5: cat= opens the Record Book on that category (outlined on a desktop, picked on a phone)."""
    page = open_history(open_page, "&tab=records&cat=low_team")
    assert "is-target" in page.locator("#rb-low_team").get_attribute("class")
    page = open_history(open_page, "&tab=records&cat=closest", width=PHONE)
    assert page.locator("select[data-filter='cat']").input_value() == "closest"


def test_first_season(open_page):
    """4.14.7: one champion card; lists keep the entries that exist, never padded."""
    page = open_history(open_page, state="first")
    assert page.locator(".hc-card.is-champ").count() == 1
    page = open_history(open_page, "&tab=records", state="first")
    assert page.locator("#rb-high_team .rb-row").count() == 3


# -- widths ---------------------------------------------------------------------------------------------------------

def test_history_layout(open_page):
    """4.14.8: the board grid at 1280 px (standings beside the records); one column with no sideways scroll at 360 px."""
    page = open_history(open_page)
    st, rec = page.locator("#hx-standings").bounding_box(), page.locator("#hx-records").bounding_box()
    assert rec["x"] > st["x"] + st["width"] - 1 and abs(rec["y"] - st["y"]) < 2
    for q in ("", "&tab=records"):
        page = open_history(open_page, q, width=360)
        assert page.evaluate("document.documentElement.scrollWidth") <= 360
    st, rec = page.locator("#hx-book .rb-phone").bounding_box(), None
    assert st and page.locator(".rb-grid").is_hidden()


def test_phone_champions(open_page):
    """4.14.8.1: one 48 px row per season that opens on a tap."""
    page = open_history(open_page, width=PHONE)
    c = sorted(records()["champions"], key=lambda x: x["season"])[-1]
    card = page.locator(f".hc-card[data-season='{c['season']}']")
    assert card.bounding_box()["height"] >= 48 and card.locator(".hc-more").is_hidden()
    card.locator("button.hc-open").click()
    assert card.locator(".hc-more").is_visible()
    assert f"Runner-up: {name_of()[c['runner_up']]}" in card.inner_text()
    assert card.locator("button.hc-open").get_attribute("aria-expanded") == "true"


def test_phone_picker(open_page):
    """4.14.8.2: one category at a time, its top 10 and Show all 25."""
    page = open_history(open_page, "&tab=records", width=PHONE)
    page.focus("select[data-filter='cat']")
    page.select_option("select[data-filter='cat']", "closest")
    page.wait_for_timeout(200)
    card = page.locator(".rb-phone .rb-card")
    assert card.get_attribute("data-cat") == "closest" and card.locator(".rb-row").count() == 10
    assert card.locator("button.rb-showall").is_visible()
    assert page.locator("select[data-filter='cat']").evaluate("e => e === document.activeElement"), "focus stays on the picker"
