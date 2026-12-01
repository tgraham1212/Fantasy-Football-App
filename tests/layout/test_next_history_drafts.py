"""History's Drafts tab at /next/ (history-page 4.14.10 and children; next-history-c design.md).

Each test serves the league's real files and checks what the page draws from draft.json. WAR moves every
week, so expected values and orders are worked out here from the same file; only structure and the league's
past drafts are written in.
"""

from __future__ import annotations

import re

from tests.layout.controls import LEAGUE
from tests.layout.history_states import install_history, read

WIDE, PHONE = 1280, 390


def drafts(league: str = LEAGUE) -> dict:
    return read(f"{league}/draft.json")


def latest(league: str = LEAGUE) -> str:
    return str(drafts(league)["latest"])


def picks(season: str, league: str = LEAGUE) -> list[dict]:
    return drafts(league)["seasons"][season]["picks"]


def name_of(uid: str, league: str = LEAGUE) -> str:
    """The Manager's name as the page shows it: the league file's, else the draft file's."""
    team = next((t for t in read(f"{league}.json")["teams"] if str(t["user_id"]) == str(uid)), None)
    return team["display_name"] if team else drafts(league)["managers"][uid]["name"]


def full(p: dict) -> str:
    return f'{p["player"]["first"]} {p["player"]["last"]}'.strip()


def open_drafts(open_page, query: str = "", width: int = WIDE, state: str = "now", league: str = LEAGUE,
                wait: str | None = "#dr-board .dc-cell"):
    page, _ = open_page(f"next/history.html?league={league}&tab=drafts{query}", width)
    install_history(page, state if league == LEAGUE else "now")
    if wait:
        page.wait_for_selector(wait, state="attached")
    return page


def cell(page, label: str):
    return page.locator(f'.dc-cell[data-label="{label}"]')


def texts(page, selector: str) -> list[str]:
    return [" ".join((t or "").split()) for t in page.locator(selector).all_text_contents()]


def no_sideways_scroll(page) -> bool:
    return page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


def test_drafts_tab(open_page):
    """4.14.10: the latest draft at first, a picker of every stored draft, the choice kept in the address."""
    D = drafts()
    page = open_drafts(open_page)
    assert page.locator('#hx-tabs a[aria-current="page"]').inner_text().strip() == "Drafts"
    assert page.locator("#dr-title").inner_text().strip() == f"{latest()} Rookie Draft"
    assert texts(page, 'select[data-filter="dseason"] option') == sorted(D["seasons"])
    assert page.locator(".dc-cell").count() == len(picks(latest()))
    page.select_option('select[data-filter="dseason"]', "2023")
    page.wait_for_selector('.dc-cell[data-label="1.01"] svg.dg-cell')
    assert page.locator("#dr-title").inner_text().strip() == "2023 Rookie Draft"
    assert "draft=2023" in page.url


def test_pick_cell(open_page):
    """4.14.10.1: the Manager band, pick number and ADP rank, position, name, team, and the Steal or Reach pill."""
    season = latest()
    steal = next(p for p in picks(season) if p["steal_reach"] == "steal")
    plain = next(p for p in picks(season) if p["steal_reach"] is None and p["adp_rank"] is not None)
    page = open_drafts(open_page)
    c = cell(page, steal["label"])
    assert c.locator(".dc-band").inner_text().strip() == name_of(steal["user"])
    assert c.locator(".dc-label").inner_text().strip() == f'{steal["label"]} · ADP {steal["adp_rank"]}'
    assert c.locator(".dc-name").inner_text().strip() == full(steal)
    assert c.locator(".dc-team").inner_text().strip() == steal["player"]["team"]
    assert c.locator(".pill").inner_text().strip() == steal["player"]["pos"]
    assert c.locator(".dc-pill.is-steal").inner_text().strip() == "Steal"
    assert cell(page, plain["label"]).locator(".dc-pill.is-steal, .dc-pill.is-reach").count() == 0
    band = c.locator(".dc-band")
    assert band.evaluate("e => getComputedStyle(e).backgroundColor") != "rgba(0, 0, 0, 0)", "the band is the Manager's colour"
    reaches = sum(1 for p in picks(season) if p["steal_reach"] == "reach")
    assert page.locator(".dr-wide .dc-pill.is-reach").count() == reaches


def test_traded_pick_tag(open_page):
    """4.14.10.1.1: a traded pick names the slot's Manager, and links to the trade when the file names it."""
    all_picks = [p for s in sorted(drafts()["seasons"]) for p in picks(s)]
    linked = next(p for p in all_picks if p.get("trade"))
    plain = next(p for p in all_picks if p["user"] != p["slot_user"] and not p.get("trade"))
    own = next(p for p in picks(linked["season"]) if p["user"] == p["slot_user"])
    page = open_drafts(open_page, f'&draft={linked["season"]}')
    tag = cell(page, linked["label"]).locator("a.dc-from")
    assert tag.inner_text().strip() == f'from {name_of(linked["slot_user"])}'
    assert f'trade={linked["trade"]}' in tag.get_attribute("href") and "tab=trades" in tag.get_attribute("href")
    assert cell(page, own["label"]).locator(".dc-from").count() == 0
    tag.click()
    page.wait_for_selector("#hx-trade > *")
    assert f'trade={linked["trade"]}' in page.url
    page = open_drafts(open_page, f'&draft={plain["season"]}')
    tag = cell(page, plain["label"]).locator(".dc-from")
    assert tag.evaluate("e => e.tagName") == "SPAN" and tag.inner_text().strip() == f'from {name_of(plain["slot_user"])}'


def test_keeper_cell(open_page):
    """4.14.10.1.2: a keeper carries the Keeper pill, no grade pill and the neutral shade."""
    season = latest("redraft")
    keepers = [p for p in picks(season, "redraft") if p["keeper"]]
    assert keepers, "the latest redraft draft has keepers"
    page = open_drafts(open_page, league="redraft")
    assert page.locator(".dr-wide .dc-pill.is-keeper").count() == len(keepers)
    for p in keepers:
        c = cell(page, p["label"])
        assert texts(page, f'.dc-cell[data-label="{p["label"]}"] .dc-pill') == ["Keeper"]
        assert "sh-0" in c.get_attribute("class")


def test_draft_before_games(open_page):
    """4.14.10.2: until a week is played, cells are shaded by ADP difference and show no result."""
    season = latest()
    page = open_drafts(open_page, state="predraft")
    assert page.locator("#dr-title").get_attribute("data-state") == "before"
    assert page.locator(".dr-wide .dc-figs").count() == 0
    assert page.locator(".dr-wide .dc-pill.is-hit, .dr-wide .dc-pill.is-bust, .dr-wide .dc-pill.is-unlucky").count() == 0
    assert texts(page, ".dr-legend > span:not(.dr-ramp)") == ["Steal", "Reach"]
    for p in picks(season):
        cls = cell(page, p["label"]).get_attribute("class")
        if p["steal_reach"] == "steal":
            assert re.search(r"sh-b[23]", cls), p["label"]
        if p["steal_reach"] == "reach":
            assert re.search(r"sh-w[23]", cls), p["label"]
    assert page.locator("#dr-scatter").is_hidden() and page.locator("#dr-chart").is_hidden()
    assert texts(page, ".dmg-table thead th")[:4] == ["Manager", "Picks", "Steals", "Reaches"] and page.locator(".dmg-table thead th").count() == 4


def test_draft_with_games(open_page):
    """4.14.10.3: once a week is played, cells are shaded by WAR against slot WAR with the result pill and both figures."""
    season = latest("redraft")
    ps = picks(season, "redraft")
    page = open_drafts(open_page, league="redraft")
    assert page.locator("#dr-title").get_attribute("data-state") == "games"
    assert texts(page, ".dr-legend > span:not(.dr-ramp)") == ["Above", "Below"]
    hits = [p for p in ps if p["hit_bust"] == "hit"]
    assert page.locator(".dr-wide .dc-pill.is-hit").count() == len(hits)
    assert page.locator(".dr-wide .dc-pill.is-bust").count() == sum(1 for p in ps if p["hit_bust"] == "bust")
    both = next((p for p in hits if p["steal_reach"]), None)
    if both:
        assert texts(page, f'.dc-cell[data-label="{both["label"]}"] .dc-pill') == [both["steal_reach"].capitalize(), "Hit"]
    p = hits[0]
    c = cell(page, p["label"])
    assert texts(page, f'.dc-cell[data-label="{p["label"]}"] .dc-figs span') == [f'WAR {p["war"]:.1f}', f'slot {p["slot_war"]:.1f}']
    assert page.eval_on_selector_all(".dr-wide .dc-figs", "els => els.filter((e) => e.scrollWidth > e.clientWidth + 1).length") == 0, "figures stay inside the cell"
    assert page.evaluate("(() => { const b = document.querySelector('.dc-scroll'); return b.scrollWidth <= b.clientWidth + 1; })()"), "twelve slots fit without scrolling"
    assert re.search(r"sh-b[23]", c.get_attribute("class"))
    assert c.locator("svg.dg-cell").count() == 0, "no graph for a redraft pick"
    # this season's rookie draft: the same cell against expected WAR, still without the graph
    rookie = next(p for p in picks(latest()) if p["slot_war"] is not None)
    page = open_drafts(open_page)
    assert page.locator("#dr-title").get_attribute("data-state") == "games"
    figs = texts(page, f'.dc-cell[data-label="{rookie["label"]}"] .dc-figs span')
    assert figs[0].startswith("WAR ") and figs[1].startswith("exp ")
    assert page.locator(".dr-wide svg.dg-cell").count() == 0


def test_unlucky_pill(open_page):
    """4.14.10.3.1: every Unlucky pill starts with the injury cross and tells the games played in its tooltip."""
    season = latest("redraft")
    unlucky = [p for p in picks(season, "redraft") if p["hit_bust"] == "unlucky" and not p["keeper"]]
    assert unlucky, "the latest redraft draft has an unlucky pick"
    first_is_cross = "e => e.firstElementChild && e.firstElementChild.matches('svg.dc-cross')"
    page = open_drafts(open_page, league="redraft")
    pills = page.locator(".dr-wide .dc-pill.is-unlucky")
    assert pills.count() == len(unlucky)
    assert all(pills.nth(i).evaluate(first_is_cross) for i in range(pills.count()))
    p = unlucky[0]
    assert cell(page, p["label"]).locator(".dc-pill.is-unlucky").get_attribute("title") == f'Played {p["games"]} of his team\'s {p["games_possible"]} games'
    page.click('button[data-dview="table"]')
    page.wait_for_selector(".dt-table tbody tr")
    pills = page.locator(".dt-table .dc-pill.is-unlucky")
    assert pills.count() == len(unlucky) and all(pills.nth(i).evaluate(first_is_cross) for i in range(pills.count()))
    page = open_drafts(open_page, width=PHONE, league="redraft", wait=".dl-row")
    pills = page.locator(".dr-phone .dc-pill.is-unlucky")
    assert pills.count() == len(unlucky) and all(pills.nth(i).evaluate(first_is_cross) for i in range(pills.count()))


def test_cell_graph(open_page):
    """4.14.10.4: an earlier rookie draft's cells add the graph, a point per window season so far and both lines."""
    ps = [p for p in picks("2024") if p["track"] and p["track"][-1]["gap"] is not None]
    page = open_drafts(open_page, "&draft=2024", wait=".dc-cell svg.dg-cell")
    assert page.locator("#dr-title").get_attribute("data-state") == "earlier"
    assert page.locator(".dr-wide svg.dg-cell").count() == len(ps)
    p = ps[0]
    g = cell(page, p["label"]).locator("svg.dg-cell")
    assert int(g.get_attribute("data-points")) == len(p["track"]) + 1
    assert g.locator("line.dg-hit").count() == 1 and g.locator("line.dg-bust").count() == 1
    y = lambda cls: float(g.locator(f"line.{cls}").get_attribute("y1"))  # noqa: E731
    assert y("dg-hit") < y("dg-zero") < y("dg-bust"), "the Hit line above zero, the Bust line below"
    assert f'after {p["track"][0]["season"]}' in g.get_attribute("aria-label")


def test_table_view(open_page):
    """4.14.10.5: the Table lists every pick; a header sorts by its column; the view is kept in the address."""
    ps = picks("2023")
    page = open_drafts(open_page, "&draft=2023")
    page.click('button[data-dview="table"]')
    page.wait_for_selector(".dt-table tbody tr")
    assert "dview=table" in page.url and page.locator(".dc-board").count() == 0
    rows = lambda: page.eval_on_selector_all(".dt-table tbody tr", "els => els.map((e) => e.dataset.label)")  # noqa: E731
    assert rows() == [p["label"] for p in sorted(ps, key=lambda p: p["no"])]
    page.click('button[data-dsort="war"]')
    assert rows() == [p["label"] for p in sorted(ps, key=lambda p: (-p["war"], p["no"]))]
    assert page.locator('.dt-table th[aria-sort="descending"]').count() == 1
    page.click('button[data-dsort="war"]')
    assert rows() == [p["label"] for p in sorted(ps, key=lambda p: (p["war"], p["no"]))]
    heads = texts(page, ".dt-table thead th")
    assert [h.rstrip(" ↑↓") for h in heads] == ["Pick", "Manager", "Player", "ADP Rank", "Draft Day", "WAR", "Expected", "After 2023", "After 2024", "After 2025",
                                               "Result", "Games", "Career WAR"]
    page.click('button[data-dview="board"]')
    page.wait_for_selector(".dc-board")
    assert "dview" not in page.url


def test_selected_picks_chart(open_page):
    """4.14.10.6: selected picks share one chart, up to six, kept in the address."""
    page = open_drafts(open_page, "&draft=2023", wait=".dc-cell svg.dg-cell")
    assert page.locator("#dr-chart .ds-hint").count() == 1
    for label in ("1.01", "2.11"):
        page.click(f'button[data-pick="{label}"]')
    page.wait_for_selector("#dr-chart svg.dg-chart")
    assert re.search(r"picks=1\.01(,|%2C)2\.11", page.url)
    assert page.locator("#dr-chart polyline.dg-pick").count() == 2
    assert page.locator(".dc-cell.is-sel").count() == 2 and page.locator('button[data-pick="1.01"]').get_attribute("aria-pressed") == "true"
    assert "Jahmyr Gibbs" in " ".join(texts(page, "#dr-chart .dg-lab"))
    assert page.locator("#dr-chart line.dg-hit").count() == 1 and page.locator("#dr-chart line.dg-bust").count() == 1
    for label in ("1.03", "1.09", "2.04", "3.04"):
        page.click(f'button[data-pick="{label}"]')
    assert page.locator("#dr-chart polyline.dg-pick").count() == 6
    page.click('button[data-pick="3.11"]')
    assert page.locator("#dr-chart polyline.dg-pick").count() == 6, "a seventh pick is refused"
    assert page.locator("#dr-chart .ds-full").inner_text().strip() == "Six picks is the most. Remove one to add another."
    page.click('button[data-unpick="1.03"]')
    assert page.locator("#dr-chart polyline.dg-pick").count() == 5 and page.locator("#dr-chart .ds-full").count() == 0
    page.click("button[data-clearpicks]")
    assert page.locator("#dr-chart .ds-hint").count() == 1 and "picks=" not in page.url
    # anywhere in the card selects and deselects; the traded pick tag still opens its trade
    card = cell(page, "1.02")
    card.locator(".dc-foot").click()
    assert page.locator("#dr-chart polyline.dg-pick").count() == 1 and "is-sel" in card.get_attribute("class")
    card.locator(".dc-band").click()
    assert page.locator("#dr-chart .ds-hint").count() == 1 and "is-sel" not in card.get_attribute("class")
    page.locator('button[data-pick="1.02"]').focus()
    page.keyboard.press("Enter")
    assert page.locator('button[data-pick="1.02"]').get_attribute("aria-pressed") == "true", "the keyboard still selects"
    traded = next(p for p in picks("2023") if p.get("trade"))
    cell(page, traded["label"]).locator("a.dc-from").click()
    page.wait_for_selector("#hx-trade > *")
    assert f'trade={traded["trade"]}' in page.url and traded["label"] not in page.url.split("picks=")[-1].split("&")[0].replace("%2C", ",").split(",")
    # the selection reopens from the address
    page = open_drafts(open_page, "&draft=2023&picks=1.01,2.11", wait="#dr-chart svg.dg-chart")
    assert page.locator("#dr-chart polyline.dg-pick").count() == 2


def test_day_against_result(open_page):
    """4.14.10.7: one dot per pick with both grades, and the four margins as lines."""
    ps = [p for p in picks("2023") if not p["keeper"] and p["adp_diff"] is not None and p["war_gap"] is not None]
    page = open_drafts(open_page, "&draft=2023", wait="#dr-scatter svg.dg-scatter")
    assert page.locator("#dr-scatter circle.dg-dot").count() == len(ps)
    dot = page.locator('#dr-scatter circle.dg-dot[data-dot="1.01"]')
    assert "Jahmyr Gibbs" in dot.get_attribute("aria-label")
    # every dot carries its pick number and Player: the furthest ten always, the rest on hover
    assert page.locator("#dr-scatter .dg-pt.is-named").count() == 10
    assert page.locator('#dr-scatter .dg-pt.is-named:has(circle[data-dot="1.01"]) text').text_content() == "1.01 Gibbs"
    quiet = page.locator("#dr-scatter .dg-pt:not(.is-named)").first
    label = quiet.locator("circle").get_attribute("data-dot")
    who = next(full(p) for p in ps if p["label"] == label)
    assert not quiet.locator("text").is_visible()
    quiet.locator("circle").hover(force=True)
    assert quiet.locator("text").is_visible() and quiet.locator("text").text_content() == f"{label} {who}"
    box = page.locator("#dr-scatter svg").bounding_box()
    assert box["width"] >= page.locator("#dr-scatter").bounding_box()["width"] - 44, "the chart fills its section"
    assert page.locator("#dr-scatter line.dg-hit").count() == 1 and page.locator("#dr-scatter line.dg-bust").count() == 1
    assert page.locator("#dr-scatter line.dg-mark").count() == 2, "the Steal and Reach margins"
    hit = next(p for p in ps if p["hit_bust"] == "hit")
    hit_y = float(page.locator("#dr-scatter line.dg-hit").get_attribute("y1"))
    assert float(page.locator(f'#dr-scatter circle.dg-dot[data-dot="{hit["label"]}"]').get_attribute("cy")) <= hit_y + 0.1


def test_managers_in_draft(open_page):
    """4.14.10.8: one row per Manager with picks, by total WAR above expected, counts matching the board's pills."""
    summary = drafts()["seasons"]["2023"]["summary"]
    page = open_drafts(open_page, "&draft=2023")
    order = page.eval_on_selector_all("#dr-managers tbody tr", "els => els.map((e) => e.dataset.uid)")
    want = [r["user"] for r in sorted(summary, key=lambda r: (-(r["war_gap_total"] if r["war_gap_total"] is not None else -99), name_of(r["user"]).lower()))]
    assert sorted(order) == sorted(want) and len(order) == len(summary)
    totals = [next(r for r in summary if r["user"] == u)["war_gap_total"] for u in order]
    assert totals == sorted(totals, reverse=True)
    for r in summary[:4]:
        cells = texts(page, f'#dr-managers tr[data-uid="{r["user"]}"] td')
        n = lambda v: str(v) if v else "–"  # noqa: E731
        assert cells[:6] == [str(r["picks"]), n(r["steals"]), n(r["reaches"]), n(r["hits"]), n(r["busts"]), n(r["unlucky"])]
        on_board = page.locator(f'.dc-cell[data-user="{r["user"]}"] .dc-pill.is-hit').count()
        assert on_board == r["hits"]
    assert texts(page, "#dr-managers thead th") == ["Manager", "Picks", "Steals", "Reaches", "Hits", "Busts", "Unlucky", "WAR vs Expected", "Per Pick", "Best Pick"]


def test_manager_filter(open_page):
    """4.14.10.8.1: choosing a Manager outlines their picks, narrows the Table and is kept in the address."""
    ps = picks("2023")
    page = open_drafts(open_page, "&draft=2023")
    uid = page.locator("#dr-managers tbody tr").first.get_attribute("data-uid")
    mine = [p["label"] for p in ps if p["user"] == uid]
    page.click(f'button[data-dmgr-row="{uid}"]')
    assert f"dmgr={uid}" in page.url
    assert page.eval_on_selector_all(".dc-cell.is-mgr", "els => els.map((e) => e.dataset.label)") == mine
    assert page.locator('select[data-filter="dmgr"]').input_value() == uid
    page.click('button[data-dview="table"]')
    page.wait_for_selector(".dt-table tbody tr")
    assert page.eval_on_selector_all(".dt-table tbody tr", "els => els.map((e) => e.dataset.label)") == mine
    page.select_option('select[data-filter="dmgr"]', "")
    assert "dmgr" not in page.url and page.locator(".dt-table tbody tr").count() == len(ps)


def test_draft_classes(open_page):
    """4.14.10.9: the classes ranked by career WAR against expected, and each Manager's classes; a class opens its draft."""
    classes = drafts()["classes"]
    page = open_drafts(open_page)
    assert page.eval_on_selector_all("#dr-ranked .dk-row", "els => els.map((e) => e.dataset.class)") == [c["season"] for c in classes]
    gaps = [c["gap"] for c in classes]
    assert gaps == sorted(gaps, reverse=True) and len(classes) == len(drafts()["seasons"])
    users = {u for c in classes for u in c["managers"]}
    assert page.locator("#dr-each tbody tr").count() == len(users)
    assert texts(page, "#dr-each thead th") == ["Manager", *sorted(c["season"] for c in classes), "All"]
    page.click('#dr-ranked .dk-row[data-class="2023"] a')
    page.wait_for_selector('.dc-cell[data-label="1.01"] svg.dg-cell')
    assert page.locator("#dr-title").inner_text().strip() == "2023 Rookie Draft" and "draft=2023" in page.url


def test_all_drafts_redraft(open_page):
    """4.14.10.10: redraft lists each Manager across all drafts and has no class ranking."""
    rows = drafts("redraft")["all_drafts"]
    page = open_drafts(open_page, league="redraft")
    assert page.eval_on_selector_all("#dr-all tbody tr", "els => els.map((e) => e.dataset.uid)") == [r["user"] for r in rows]
    gaps = [r["war_gap"] for r in rows]
    assert gaps == sorted(gaps, reverse=True)
    assert texts(page, "#dr-all thead th") == ["Manager", "Picks", "Mean vs ADP", "Mean vs Slot", "Hits", "Busts", "Best Pick"]
    first = texts(page, f'#dr-all tr[data-uid="{rows[0]["user"]}"] td')
    assert first[0] == str(rows[0]["picks"]) and first[3] == str(rows[0]["hits"])
    assert page.locator("#dr-ranked").is_hidden() and page.locator("#dr-each").is_hidden()
    assert page.locator("#dr-title").inner_text().strip() == f'{latest("redraft")} Draft'


def test_keeper_eligible(open_page):
    """4.14.10.11: Keeper Eligible under the latest redraft draft only, marked not final in season."""
    season = latest("redraft")
    ke = drafts("redraft")["seasons"][season]["keepers"]
    page = open_drafts(open_page, league="redraft")
    assert page.locator("#dr-keepers .dke-matrix tbody tr").count() == len(ke["rows"])
    rounds = max(k["price_round"] for r in ke["rows"] for k in r["players"])
    assert texts(page, "#dr-keepers .dke-matrix thead th") == ["Manager", *[f"Rd {n}" for n in range(1, rounds + 1)]]
    assert f'Keeper Eligible for {ke["for_season"]}' in page.locator("#dr-keepers h2").inner_text()
    assert (page.locator("#dr-keepers .dke-open").count() == 1) == (not ke["final"])
    row = next(r for r in ke["rows"] if r["players"])
    k = row["players"][0]
    in_round = page.locator(f'#dr-keepers .dke-matrix tr[data-uid="{row["user"]}"] td[data-round="{k["price_round"]}"] .dke-chip')
    assert any(k["player"]["last"] in t for t in in_round.all_text_contents()), "the Player sits in his price round's column"
    assert f'pos-{k["player"]["pos"].lower()}' in in_round.first.get_attribute("class") or in_round.count() > 1
    assert page.locator("#dr-keepers .dke-chip").count() == 0 or page.locator("#dr-keepers .dke-matrix .dke-chip").count() == sum(len(r["players"]) for r in ke["rows"])
    assert page.locator("#dr-keepers .dke-rows").is_hidden()
    page.select_option('select[data-filter="dseason"]', sorted(drafts("redraft")["seasons"])[0])
    page.wait_for_function("document.getElementById('dr-keepers').hidden")
    assert page.locator("#dr-keepers").is_hidden()


def test_draft_measures_explained(open_page):
    """4.14.10.12: three header explanations, opened by focus, Enter or hover and closed by Escape, and the page link."""
    page = open_drafts(open_page, "&draft=2023")
    helps = page.locator("#dr-head button.tx-help")
    assert texts(page, "#dr-head button.tx-help .tx-long") == ["Steal and Reach", "Hit and Bust", "WAR against expected"]
    result = helps.nth(1)
    tip = page.locator("#dr-tip-result")
    assert not tip.is_visible()
    result.focus()
    page.keyboard.press("Enter")
    assert tip.is_visible() and "1.0 WAR or more above expected" in tip.inner_text()
    page.keyboard.press("Escape")
    assert not tip.is_visible()
    helps.nth(0).hover()
    assert page.locator("#dr-tip-day").is_visible()
    assert "drafts-graded.html" in page.locator("#dr-head a.dr-graded").get_attribute("href")
    page = open_drafts(open_page, state="predraft")
    assert texts(page, "#dr-head button.tx-help .tx-long") == ["Steal and Reach"], "only draft day is explained before games"


def test_graded_page(open_page):
    """4.14.10.12.1: How Drafts Are Graded in the /next/ shell, linking back to the shown league's Drafts tab."""
    page = open_drafts(open_page)
    page.click("#dr-head a.dr-graded")
    page.wait_for_selector("body[data-graded-ready]", state="attached")
    assert page.locator("h1").inner_text().strip() == "How Drafts Are Graded"
    assert page.locator("#site-header a").count() > 0, "the /next/ shell"
    heads = texts(page, ".sc-page h2")
    assert heads == ["Steal and Reach", "The Grading Window", "Slot WAR (Redraft)", "Expected WAR (Rookie Drafts)", "Hit, Bust and Unlucky", "Careers and Draft Classes"]
    back = page.locator("#sc-back").get_attribute("href")
    assert "history.html" in back and "tab=drafts" in back and f"league={LEAGUE}" in back
    assert all(page.locator(f".sc-page [data-copy]").nth(i).get_attribute("data-copy").startswith("NX-") for i in range(3))


def test_drafts_on_a_phone(open_page):
    """4.14.10.13: a map of the draft, the Manager picker and one list in 48 px rows; nothing scrolls sideways."""
    season = latest("redraft")
    ps = picks(season, "redraft")
    for width in (360, PHONE):
        page = open_drafts(open_page, width=width, league="redraft", wait=".dl-row")
        assert no_sideways_scroll(page), width
        assert page.locator(".dm-map .dm-sq").count() == len(ps) == 168 and page.locator(".dm-map .dm-round").count() == 14
        assert page.locator(".dm-map").get_attribute("role") == "img"
        assert page.locator(".dr-wide").count() == 0, "only the phone layout is drawn"
        assert page.locator(".dr-views").is_hidden()
        assert page.locator(".dl-row").count() == len(ps) and page.locator(".dl-h").first.inner_text().strip() == "Round 1"
        heights = page.eval_on_selector_all(".dl-row", "els => els.slice(0, 30).map((e) => e.getBoundingClientRect().height)")
        assert min(heights) >= 48
    first = sorted(ps, key=lambda p: p["no"])[0]
    row = page.locator(".dl-row").first
    assert first["player"]["last"] in row.inner_text() and f'ADP {first["adp_rank"]}' in row.inner_text()
    uid = first["user"]
    page.select_option('select[data-filter="dmgr"]', uid)
    mine = [p for p in ps if p["user"] == uid]
    assert page.locator(".dm-sq.is-mgr").count() == len(mine) and page.locator(".dl-row").count() == len(mine)
    assert page.locator(".dl-h").count() == 1 and name_of(uid, "redraft") in page.locator(".dl-h").inner_text()
    # an earlier rookie draft: each row carries its graph, and the chart of selected picks is not drawn
    page = open_drafts(open_page, "&draft=2023", width=PHONE, wait=".dl-row svg.dg-cell")
    assert no_sideways_scroll(page) and page.locator("#dr-chart").is_hidden()
    assert page.locator(".dl-row").count() == 36 and page.locator(".dl-h").count() == 3
    # widening the window swaps the list for the board, and back
    page.set_viewport_size({"width": WIDE, "height": 900})
    page.wait_for_selector(".dr-wide .dc-cell")
    assert page.locator(".dr-phone").count() == 0 and page.locator(".dc-cell").count() == 36
    page.set_viewport_size({"width": PHONE, "height": 900})
    page.wait_for_selector(".dl-row")
    assert page.locator(".dr-wide").count() == 0


def test_draft_names_fit(open_page):
    """4.14.10.14: no Player name is cut off; a shortened name keeps its full name as the tooltip."""
    cut = """els => els.filter((e) => e.offsetParent && (e.scrollWidth > e.clientWidth + 1)).map((e) => e.textContent)"""
    for width, query, league in ((1000, "&draft=2023", LEAGUE), (WIDE, "", "redraft")):
        page = open_drafts(open_page, query, width=width, league=league)
        assert page.eval_on_selector_all(".dc-name", cut) == [], width
        assert page.locator(".dc-name").first.evaluate("e => getComputedStyle(e).textOverflow") != "ellipsis"
    page = open_drafts(open_page, width=360, league="redraft", wait=".dl-row")
    assert page.eval_on_selector_all(".dl-name", cut) == []
    short = page.eval_on_selector_all(".dl-name[data-short]", "els => els.filter((e) => e.textContent === e.dataset.short).map((e) => [e.title, e.dataset.full])")
    assert all(title == whole for title, whole in short)


def test_drafts_without_grades(open_page):
    """4.14.10.15: no ADP means no Steal or Reach and the neutral shade; no stored draft means one line."""
    page = open_drafts(open_page, state="noadp")
    assert page.locator(".dr-wide .dc-pill").count() == 0
    assert page.locator(".dr-wide .dc-cell").count() == page.locator(".dr-wide .dc-cell.sh-0").count() == len(picks(latest()))
    assert "ADP –" in cell(page, "1.01").locator(".dc-label").inner_text()
    page = open_drafts(open_page, state="nodrafts", wait="#dr-empty p")
    assert page.locator("#dr-empty").inner_text().strip() == "No drafts on record yet."
    assert page.locator('select[data-filter="dseason"]').count() == 0 and page.locator(".dc-cell").count() == 0
