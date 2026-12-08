"""The League page's Trades tab (league-trades-page 4.9.9.x), in the browser against the exported trades
files: the History and Rankings views, the filters, the rows, the trade panel and its URL, asset and pick
cards, the desktop and phone trees, Manager colours, redraft, phones and the method note. Values move
with every refresh, so the page is checked against the file it reads."""

from __future__ import annotations

import pytest

from tests.layout.controls import TRADE, TRADE_UID, shown_name as shown

PHONES = (360, 390, 414, 440)
MATTCYG = "475701695121190912"


def open_trades(open_page, path="", width=1280, league="dynasty"):
    page, _ = open_page(f"index.html#{league}/league/trades{path}", width)
    page.wait_for_selector("#tr-page:not([hidden])")
    page.wait_for_selector("#tr-rows li, #tr-sups .tr-sup", state="attached")
    page.wait_for_timeout(200)
    return page


def data(page, league="dynasty"):
    return page.evaluate("async (l) => (await fetch(`data/${l}/trades.json`)).json()", league)


def signed(x):
    return f"{'+' if x > 0.004 else '−' if x < -0.004 else ''}{abs(x):.2f}"


def test_trades_tab_opens_on_rankings(open_page):
    """4.9.9: the fifth League tab, after Preseason, opens on Rankings, the toggle's left button."""
    page, _ = open_page("index.html#dynasty/league/records", 1280)
    page.wait_for_selector("#lg-tabs")
    labels = page.locator("#lg-tabs button").all_inner_texts()
    assert labels[-2:] == ["Preseason", "Trades"]
    page.click("#lg-tabs [data-lg-tab='trades']")
    page.wait_for_selector("#tr-rankings tbody tr")
    assert page.is_visible("#tr-rankings") and not page.is_visible("#tr-history")
    assert page.locator("#tr-views button").all_inner_texts() == ["Rankings", "History"]
    assert page.get_attribute("#tr-views [data-tr-view='rankings']", "aria-pressed") == "true"
    assert page.evaluate("location.hash") == "#dynasty/league/trades"


def test_view_toggle(open_page):
    """4.9.9.1: History replaces the Rankings view, newest trade first; the toggle shows it pressed."""
    page = open_trades(open_page)
    page.click("#tr-views [data-tr-view='history']")
    page.wait_for_timeout(200)
    assert page.is_visible("#tr-history") and not page.is_visible("#tr-rankings")
    assert page.get_attribute("#tr-views [data-tr-view='history']", "aria-pressed") == "true"
    assert page.evaluate("location.hash") == "#dynasty/league/trades/history"
    d = data(page)
    assert page.locator("#tr-rows .tr-row").first.get_attribute("data-tr-open") == d["trades"][0]["tx"]
    assert page.locator("#tr-rows li").count() == len(d["trades"])


def test_filters(open_page):
    """4.9.9.2: Season and Manager start at all; 2022 and alwaysflexin list only those trades."""
    page = open_trades(open_page, "/history")
    assert page.input_value("#tr-season") == "all" and page.input_value("#tr-manager") == "all"
    page.select_option("#tr-season", "2022")
    page.select_option("#tr-manager", TRADE_UID)
    page.wait_for_timeout(200)
    d = data(page)
    want = [t["tx"] for t in d["trades"] if t["season"] == "2022" and any(d["nodes"][n]["uid"] == TRADE_UID for n in t["sides"])]
    shown = page.locator("#tr-rows .tr-row").evaluate_all("rs => rs.map((r) => r.dataset.trOpen)")
    assert shown == want and TRADE in shown


def test_history_order(open_page):
    """4.9.9.2.1: newest first, or by most Initial or Full Chain WAR: the picked Manager's side, else the best side."""
    page = open_trades(open_page, "/history")
    d = data(page)
    assert page.locator("#tr-sort option").all_inner_texts() == ["Newest first", "Most Initial WAR", "Most Full Chain WAR"]
    shown = lambda: page.locator("#tr-rows .tr-row").evaluate_all("rs => rs.map((r) => r.dataset.trOpen)")
    page.select_option("#tr-sort", "initial")
    page.wait_for_timeout(200)
    best = lambda tx, k: max(d["nodes"][n][k] for n in next(t for t in d["trades"] if t["tx"] == tx)["sides"])
    vals = [best(tx, "initial") for tx in shown()]
    assert vals == sorted(vals, reverse=True)
    page.select_option("#tr-manager", TRADE_UID)
    page.select_option("#tr-sort", "chain")
    page.wait_for_timeout(200)
    order = shown()
    own = [d["nodes"][f"{tx}:{TRADE_UID}"]["chain"] for tx in order]
    assert own == sorted(own, reverse=True) and order[0] == TRADE
    assert "most Full Chain WAR first" in page.inner_text("#tr-count")


def test_history_rows(open_page):
    """4.9.9.3: date and week, and per side the Manager, assets, Initial, Full Chain and won-by or even; a
    three-team trade's sides side by side."""
    page = open_trades(open_page, "/history")
    d = data(page)
    row = page.locator(f"#tr-rows [data-tr-open='{TRADE}']").inner_text()
    side = d["nodes"][f"{TRADE}:{TRADE_UID}"]
    assert "Sep 21, 2022" in row and "2022 · week 2" in row and shown("alwaysflexin") in row and shown("MattCyg") in row
    assert signed(side["initial"]) in row and f"chain {signed(side['chain'])}" in row
    assert f"WON BY {side['margin']:.2f}" in row.upper() and "Josh Jacobs" in row
    even = next(t for t in d["trades"] if all(d["nodes"][n]["result"] == "even" for n in t["sides"]))
    assert "EVEN" in page.locator(f"#tr-rows [data-tr-open='{even['tx']}']").inner_text().upper()
    three = next(t for t in d["trades"] if len(t["sides"]) == 3)
    tops = page.locator(f"#tr-rows [data-tr-open='{three['tx']}'] .tr-side").evaluate_all("ss => ss.map((s) => Math.round(s.getBoundingClientRect().top))")
    assert len(tops) == 3 and len(set(tops)) == 1


def test_trade_panel_and_url(open_page):
    """4.9.9.4: choosing a trade opens its panel with Trade and Tree and names it in the URL; a link opens it."""
    page = open_trades(open_page, "/history")
    assert page.is_hidden("#tr-panel")
    page.locator(f"#tr-rows [data-tr-open='{TRADE}']").evaluate("e => e.click()")
    page.wait_for_timeout(300)
    assert page.is_visible("#tr-panel") and page.evaluate("location.hash") == f"#dynasty/league/trades/history/{TRADE}"
    assert page.locator("#tr-panel-views button").all_inner_texts() == ["Trade", "Tree"]
    page = open_trades(open_page, f"/{TRADE}")
    assert page.is_visible("#tr-panel") and "Sep 21, 2022" in page.inner_text("#tr-panel-sub")


def test_trade_sides(open_page):
    """4.9.9.4.1: each side's Manager, Initial and Full Chain, and a card per asset."""
    page = open_trades(open_page, f"/{TRADE}")
    d = data(page)
    side = d["nodes"][f"{TRADE}:{TRADE_UID}"]
    col = page.locator(f"#tr-trade .tr-col[data-uid='{TRADE_UID}']")
    head = col.locator(".tr-col-head").inner_text().upper()
    assert "INITIAL" in head and "FULL CHAIN" in head and signed(side["initial"]) in head and signed(side["chain"]) in head
    jacobs = next(a for a in side["assets"] if a.get("name") == "Josh Jacobs")
    card = col.locator(".tr-asset", has_text="Josh Jacobs")
    text = card.inner_text()
    assert "RB" in text and "2022–26" in text and f"{jacobs['games']} GP · {jacobs['ppg']:.1f} PPG" in text
    assert signed(jacobs["war"]) in text and "ON ROSTER" in text.upper()
    more = card.locator(".tr-more")
    more.click()
    assert more.get_attribute("aria-expanded") == "true" and card.locator(".tr-by-season").is_visible()
    lamb = col.locator(".tr-asset", has_text="CeeDee Lamb").inner_text()
    assert f"{shown('Gixxersean1')} ’23 wk 1" in lamb


def test_pick_cards(open_page):
    """4.9.9.4.2: a round badge, and the Player drafted, the pick value with basis and Unresolved, or what it became."""
    page = open_trades(open_page)
    d = data(page)

    def card_for(pred):
        for t in d["trades"]:
            for n in t["sides"]:
                for i, a in enumerate(d["nodes"][n]["assets"]):
                    if pred(a):
                        return t["tx"], d["nodes"][n]["uid"], i, a
        raise AssertionError("no such pick")

    tx, uid, i, a = card_for(lambda a: a.get("unresolved") and a["round"] == 1 and a["basis"] == "forecast")
    page = open_trades(open_page, f"/{tx}")
    text = page.locator(f"#tr-trade .tr-col[data-uid='{uid}'] .tr-asset[data-asset='{i}']").inner_text()
    assert "R1" in text and f"{a['group'].split('-')[1]} 1st (forecast)" in text
    assert f"{signed(a['value'])}" in text and "PICK VALUE" in text.upper() and "UNRESOLVED" in text.upper()
    tx, uid, i, a = card_for(lambda a: (a.get("became") or {}).get("name") == "Xavier Legette")
    page = open_trades(open_page, f"/{tx}")
    card = page.locator(f"#tr-trade .tr-col[data-uid='{uid}'] .tr-asset[data-asset='{i}']")
    assert "Became Xavier Legette (WR)" in card.inner_text() and f"Pick 2.06 · {shown('MattCyg')}" in card.inner_text()
    assert f"{shown('MattCyg')} drafted Xavier Legette" in card.get_attribute("title")
    tx, uid, i, a = card_for(lambda a: a.get("drafted"))
    page = open_trades(open_page, f"/{tx}")
    text = page.locator(f"#tr-trade .tr-col[data-uid='{uid}'] .tr-asset[data-asset='{i}']").inner_text()
    assert a["name"] in text and f"pick {a['slot']}" in text


def test_tree_view(open_page):
    """4.9.9.5: one side's tree at a time, by Manager, with totals, the assets still on the team and partners."""
    page = open_trades(open_page, f"/{TRADE}/tree/{TRADE_UID}")
    d = data(page)
    assert page.is_visible("#tr-tree") and page.get_attribute(f"#tr-tree [data-tr-tree-uid='{TRADE_UID}']", "aria-pressed") == "true"
    text = page.inner_text("#tr-tree").upper()
    assert "STILL ON THE TEAM TODAY" in text and "TRADE PARTNERS" in text and "JOSH JACOBS" in text
    assert signed(d["nodes"][f"{TRADE}:{TRADE_UID}"]["chain"]) in page.inner_text("#tr-tree .tr-tree-head")
    page.click(f"#tr-tree [data-tr-tree-uid='{MATTCYG}']")
    page.wait_for_timeout(200)
    other = d["nodes"][f"{TRADE}:{MATTCYG}"]
    assert signed(other["chain"]) in page.inner_text("#tr-tree .tr-tree-head")
    assert page.evaluate("location.hash") == f"#dynasty/league/trades/{TRADE}/tree/{MATTCYG}"


def test_desktop_tree_boxes(open_page):
    """4.9.9.5.1: one box per trade in generation columns, outlined in the partner's colour, the Collins
    package once with lines from Allen and Kamara."""
    page = open_trades(open_page, f"/{TRADE}/tree/{TRADE_UID}")
    d = data(page)
    tree = d["nodes"][f"{TRADE}:{TRADE_UID}"]["tree"]
    assert page.locator("#tr-tree .tr-box").count() == len(tree)
    lines = page.locator("#tr-tree .tr-seg").evaluate_all("ss => ss.map((s) => s.dataset.line)")
    assert len(set(lines)) == sum(len(t["parents"]) for t in tree)                 # one line per asset traded on
    assert all(lines.count(k) in (1, 3) for k in set(lines))                      # straight, or out, along, in
    collins = [t for t in tree if any(a.get("name") == "Nico Collins" for a in d["nodes"][t["id"]]["assets"])]
    assert len(collins) == 1 and page.locator(f"#tr-tree .tr-box[data-node='{collins[0]['id']}']").count() == 1
    led = {d["nodes"][p]["assets"][i].get("name") for p, i in collins[0]["parents"]}
    assert {"Keenan Allen", "Alvin Kamara"} <= led
    xs = page.locator("#tr-tree .tr-box").evaluate_all("bs => bs.map((b) => [b.dataset.node, parseFloat(b.style.left)])")
    gens = {t["id"]: t["gen"] for t in tree}
    assert all(x == xs[0][1] + (gens[n] - gens[xs[0][0]]) * 340 for n, x in xs)
    border = page.locator("#tr-tree .tr-box").first.evaluate("b => getComputedStyle(b).borderTopColor")
    assert border not in ("", "rgba(0, 0, 0, 0)")
    assert page.is_visible("#tr-tree .tr-tree-desk") and page.is_hidden("#tr-tree .tr-tree-phone")


def test_phone_tree_collapses(open_page):
    """4.9.9.5.2: at 390 px "Traded for 4" on CeeDee Lamb's card opens his four returns, indented."""
    page = open_trades(open_page, f"/{TRADE}/tree/{TRADE_UID}", 390)
    assert page.is_hidden("#tr-tree .tr-tree-desk") and page.is_visible("#tr-tree .tr-tree-phone")
    lamb = page.locator("#tr-tree .tr-tree-phone > .tr-ph-list > .tr-pcard", has_text="CeeDee Lamb")
    btn = lamb.locator("[data-tr-branch]")
    assert btn.get_attribute("aria-expanded") == "false" and "Traded for 4" in btn.inner_text()
    assert btn.bounding_box()["height"] >= 48
    btn.click()
    page.wait_for_timeout(200)
    lamb = page.locator("#tr-tree .tr-tree-phone > .tr-ph-list > .tr-pcard", has_text="CeeDee Lamb")
    assert lamb.locator("[data-tr-branch]").first.get_attribute("aria-expanded") == "true"
    kids = lamb.locator(".tr-ph-kids > .tr-ph-list > .tr-pcard")
    assert kids.count() == 4
    assert lamb.locator(".tr-ph-kids").bounding_box()["x"] > lamb.bounding_box()["x"]
    lamb.locator("[data-tr-branch]").first.click()
    page.wait_for_timeout(200)
    assert page.locator("#tr-tree .tr-tree-phone > .tr-ph-list > .tr-pcard", has_text="CeeDee Lamb").locator(".tr-ph-kids").count() == 0


def test_rankings_view(open_page):
    """4.9.9.6: superlative cards open their trade; the Managers table sorts by each column."""
    page = open_trades(open_page)
    d = data(page)
    titles = page.locator("#tr-sups .tr-sup-title").all_inner_texts()
    assert [t.upper() for t in titles] == ["MOST LOPSIDED", "LARGEST BLOCKBUSTER", "LONGEST TREE", "BIGGEST FULL CHAIN", "MOST ONE-SIDED PARTNERS", "MOST FREQUENT PARTNERS"]
    rows = page.locator("#tr-rankings tbody tr")
    assert rows.count() == len(d["rankings"])
    heads = [h.upper() for h in page.locator("#tr-rankings thead th").all_inner_texts()]
    assert heads == ["#", "MANAGER", "TRADES", "RECORD (W-L-EVEN)", "NET INITIAL WAR", "NET FULL CHAIN WAR"]
    page.click("#tr-rankings thead [data-col='trades'] button.sort")
    page.wait_for_timeout(150)
    counts = [int(x) for x in page.locator("#tr-rankings tbody tr td:nth-child(3)").all_inner_texts()]
    assert counts == sorted(counts, reverse=True)
    page.click("#tr-sups [data-sup='lopsided']")
    page.wait_for_timeout(400)
    assert page.is_visible("#tr-panel") and d["superlatives"]["lopsided"]["tx"] in page.evaluate("location.hash")


def test_tree_lines_never_overlap(open_page):
    """4.9.9.5.1.1: a line level with its box runs straight; turning lines each have a lane of their own,
    and no two segments share a stretch."""
    page = open_trades(open_page, f"/{TRADE}/tree/{TRADE_UID}")
    segs = page.locator("#tr-tree .tr-seg").evaluate_all("""ss => ss.map((s) => ({ v: s.classList.contains('v'),
        x: parseFloat(s.style.left), y: parseFloat(s.style.top), w: parseFloat(s.style.width), h: parseFloat(s.style.height) }))""")
    hs = [s for s in segs if not s["v"]]
    vs = [s for s in segs if s["v"]]
    assert vs, "the Sep 21, 2022 tree has turning lines"
    for i, a in enumerate(vs):
        for b in vs[i + 1:]:
            same_lane = abs(a["x"] - b["x"]) < 1
            overlap = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"]) > 2
            assert not (same_lane and overlap), (a, b)
    for i, a in enumerate(hs):
        for b in hs[i + 1:]:
            same_row = abs(a["y"] - b["y"]) < 1
            overlap = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"]) > 2
            assert not (same_row and overlap), (a, b)
    # Austin Ekeler traded on alone for Christian Kirk: one straight segment
    d = data(page)
    kirk = next((root, t) for root in d["nodes"].values() for t in root["tree"]
                if len(t["parents"]) == 1 and [a.get("name") for a in d["nodes"][t["id"]]["assets"]] == ["Christian Kirk"]
                and d["nodes"][t["parents"][0][0]]["assets"][t["parents"][0][1]].get("name") == "Austin Ekeler")
    root, item = kirk
    page = open_trades(open_page, f"/{root['tx']}/tree/{root['uid']}")
    p, ai = item["parents"][0]
    line = page.locator(f"#tr-tree .tr-seg[data-line='{p}:{ai}']")
    assert line.count() == 1 and "v" not in (line.get_attribute("class") or "").split()


def test_manager_trades(open_page):
    """4.9.9.6.1: a Rankings row opens that Manager's trades as rows of the table: week and season under
    Manager, partner under Trades and Record, each net with its bar under its column."""
    page = open_trades(open_page)
    d = data(page)
    row = page.locator(f"#tr-rankings tr.tr-mgr-row[data-tr-mgr='{TRADE_UID}']")
    row.click(position={"x": 420, "y": 10})
    page.wait_for_timeout(200)
    assert page.get_attribute(f"#tr-rankings .tr-wide button[data-tr-mgr='{TRADE_UID}']", "aria-expanded") == "true"
    subs = page.locator(f"#tr-rankings tr.tr-subrow[data-sub='{TRADE_UID}']")
    mine = [t for t in d["trades"] if any(d["nodes"][n]["uid"] == TRADE_UID for n in t["sides"])]
    assert subs.count() == len(mine) and page.locator("#tr-rankings .tr-subtable, #tr-rankings tr.tr-subrow th").count() == 0
    sep = subs.filter(has_text="Week 2, 2022").filter(has_text=shown("MattCyg"))
    own, other = d["nodes"][f"{TRADE}:{TRADE_UID}"], d["nodes"][f"{TRADE}:{MATTCYG}"]
    assert signed(round(own["initial"] - other["initial"], 2)) in sep.inner_text()
    # columns line up with the parent row: the week under Manager, the bars under their own bars
    x = lambda loc: loc.evaluate("e => Math.round(e.getBoundingClientRect().left)")
    head = page.locator("#tr-rankings thead th")
    assert x(head.nth(1)) <= x(sep.locator(".tr-sub-when")) < x(head.nth(2))
    parent_bars, sub_bars = row.locator(".tr-bar"), sep.locator(".tr-bar")
    assert sub_bars.count() == 2 and [x(sub_bars.nth(i)) for i in range(2)] == [x(parent_bars.nth(i)) for i in range(2)]
    sep.locator(".tr-sub-who").click()   # anywhere on the row: the trade's tree for this Manager
    page.wait_for_timeout(300)
    assert page.is_visible("#tr-tree") and page.evaluate("location.hash") == f"#dynasty/league/trades/{TRADE}/tree/{TRADE_UID}"
    row.click(position={"x": 420, "y": 10})
    page.wait_for_timeout(200)
    assert page.locator("#tr-rankings tr.tr-subrow").count() == 0


def test_history_scrolls_in_its_box(open_page):
    """4.9.9.3.1: the History list stops at 680 px (or 72% of the window) and scrolls inside its box; opening
    a trade keeps the list where it was."""
    page = open_trades(open_page, "/history")
    box = page.locator("#tr-rows").evaluate("l => ({ h: l.clientHeight, sh: l.scrollHeight, vh: innerHeight })")
    assert box["h"] <= min(680, 0.72 * box["vh"]) + 1 and box["sh"] > box["h"]
    page.locator("#tr-rows").evaluate("l => { l.scrollTop = 600; }")
    page.locator("#tr-rows .tr-row").nth(12).evaluate("e => e.click()")
    page.wait_for_timeout(300)
    assert page.locator("#tr-rows").evaluate("l => l.scrollTop") == 600


@pytest.mark.parametrize("width", (1000, 1280, 1600, 1920))
def test_tree_takes_the_window_width(open_page, width):
    """4.9.9.5.1.2: the Tree view spans the window less 24 to 40 px a side, centred, and never scrolls the page."""
    page = open_trades(open_page, f"/{TRADE}/tree/{TRADE_UID}", width)
    r = page.locator("#tr-panel").evaluate("p => { const r = p.getBoundingClientRect(); return { l: r.left, r: document.documentElement.clientWidth - r.right }; }")
    assert 24 - 9 <= r["l"] <= 40 and 24 - 9 <= r["r"] <= 40, r
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.click("#tr-panel-views [data-tr-panel='trade']")
    page.wait_for_timeout(200)
    page_col = page.locator("#tr-page").evaluate("p => p.getBoundingClientRect().width")
    assert abs(page.locator("#tr-panel").evaluate("p => p.getBoundingClientRect().width") - page_col) < 1


def test_tree_cards_fit(open_page):
    """4.9.9.5.1: no tree card's text or exit runs past its card."""
    page = open_trades(open_page, f"/{TRADE}/tree/{TRADE_UID}")
    over = page.evaluate("""() => [...document.querySelectorAll('#tr-tree .tr-tcard')].filter((c) => {
        const box = c.getBoundingClientRect();
        return [...c.querySelectorAll('.tr-asset-foot > *, .tr-line, .tr-asset-name')].some((e) => e.getBoundingClientRect().bottom > box.bottom + 0.5);
      }).length""")
    assert over == 0


def test_manager_colours(open_page):
    """4.9.9.7: a Manager's colour is the site's team colour by roster; former Managers grey."""
    page = open_trades(open_page, f"/{TRADE}/tree/{TRADE_UID}")
    teams = page.evaluate("async () => (await (await fetch('data/dynasty.json')).json()).teams")
    rids = sorted(t["roster_id"] for t in teams)
    want = {str(t["user_id"]): f"--team-{rids.index(t['roster_id']) % 12 + 1}" for t in teams}
    crest = page.locator(f"#tr-panel-h .tr-title-side", has_text=shown("alwaysflexin")).locator(".mgr-crest").get_attribute("style")
    assert want[TRADE_UID] in crest
    former = page.locator("#tr-tree .tr-strip .tr-chip", has_text="(former)").first.get_attribute("style")
    assert "--former-3" in former


def test_redraft_has_no_tree(open_page):
    """4.9.9.8: a redraft trade's panel shows the Trade view alone."""
    page = open_trades(open_page, "/history", 1280, league="redraft")
    tx = page.locator("#tr-rows .tr-row").first.get_attribute("data-tr-open")
    page.locator("#tr-rows .tr-row").first.evaluate("e => e.click()")
    page.wait_for_timeout(300)
    assert page.is_visible("#tr-trade") and page.is_hidden("#tr-panel-views")
    assert page.evaluate("location.hash") == f"#redraft/league/trades/history/{tx}"
    assert "FULL CHAIN" not in page.inner_text("#tr-trade").upper()


def test_method_note(open_page):
    """4.9.9.10: the note explains Initial, Full Chain, the 0.5 even margin and pick values, with the link."""
    page = open_trades(open_page)
    note = page.inner_text("#tr-method")
    assert "Initial WAR" in note and "Full Chain WAR" in note and "0.5 WAR" in note and "pick value" in note
    assert page.locator("#tr-method a[href='pick-values.html']").inner_text() == "How Pick Values Work"


@pytest.mark.parametrize("width", PHONES)
def test_phone_layout(open_page, width):
    """4.9.9.9: at 360 to 440 px the sides stack, nothing scrolls sideways and no text runs into a value."""
    page = open_trades(open_page, f"/{TRADE}", width)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    cols = page.locator("#tr-trade .tr-col").evaluate_all("cs => cs.map((c) => c.getBoundingClientRect().top)")
    assert len(cols) == 2 and cols[1] > cols[0]
    overlaps = page.evaluate("""() => [...document.querySelectorAll('#tr-trade .tr-asset-top, #tr-rows .tr-side')].filter((row) => {
        const v = row.querySelector('.tr-val, .tr-side-vals'); const t = row.querySelector('.tr-asset-text, .tr-side-text');
        if (!v || !t) return false;
        return t.getBoundingClientRect().right > v.getBoundingClientRect().left + 0.5;
      }).length""")
    assert overlaps == 0


@pytest.mark.parametrize("uid", (TRADE_UID, MATTCYG))
def test_phone_tree_with_wide_text(open_page, uid):
    """4.9.9.9: at 360 px with wider text (as Linux draws it) and every branch open, the tree never scrolls
    the page sideways: a "Traded for" label drops under its exit chip."""
    from tests.layout.conftest import WIDE_FONT
    page = open_trades(open_page, f"/{TRADE}/tree/{uid}", 360)
    page.add_style_tag(content=WIDE_FONT)
    for _ in range(40):
        closed = page.locator("#tr-tree .tr-tree-phone [data-tr-branch][aria-expanded='false']")
        if not closed.count():
            break
        closed.first.evaluate("e => e.click()")
    page.wait_for_timeout(150)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
