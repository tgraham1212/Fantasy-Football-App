"""The club page's Trades and Drafts tabs and the Scored Most Against card (manager-club-page 4.16.5.4, 4.16.10 to
4.16.12; next-managers-c, board R16-ManagerTabs).

Each test opens a club page on the built files and compares what is drawn with those files: the rankings, partners,
trades and nodes of trades.json, the all-drafts rows, drafts and picks of draft.json, and the `against` list of
managers.json. The text fit of both tabs is checked in test_next_managers.py with the rest of the page.
"""

from __future__ import annotations

import functools

import pytest

from tests.layout.controls import LEAGUE
from tests.layout.managers_states import current_ids, former_ids, manager, managers, name_of
from tests.layout.players_states import read
from tests.layout.test_next_managers import PHONE, open_club, ordinal, signed, squash, texts, token

TRADE_ROWS, PICK_ROWS, BOX_ROWS, ALL_AT = 10, 15, 12, 30
NO_SCROLL = "document.documentElement.scrollWidth <= document.documentElement.clientWidth"
CARDS = "els => els.map((e) => e.dataset.card)"


@functools.lru_cache(maxsize=None)
def trades(league: str = LEAGUE) -> dict:
    return read(f"{league}/trades.json")


@functools.lru_cache(maxsize=None)
def draft(league: str = LEAGUE) -> dict:
    return read(f"{league}/draft.json")


def ranking(uid: str, league: str = LEAGUE) -> dict | None:
    return next((r for r in trades(league)["rankings"] if r["uid"] == uid), None)


def sides_of(uid: str, league: str = LEAGUE) -> list[tuple[dict, dict, list[dict]]]:
    """(trade, the Manager's side, the other sides), newest first."""
    T = trades(league)
    out = []
    for t in T["trades"]:
        nodes = [T["nodes"][n] for n in t["sides"]]
        out += [(t, n, [o for o in nodes if o is not n]) for n in nodes if n["uid"] == uid]
    return out


def picks_of(uid: str, league: str = LEAGUE) -> list[dict]:
    """The Manager's picks, latest draft first and in pick order."""
    D = draft(league)
    return [p for s in sorted(D["seasons"], reverse=True) for p in sorted(D["seasons"][s]["picks"], key=lambda p: p["no"]) if p["user"] == uid]


def all_drafts(uid: str, league: str = LEAGUE) -> dict:
    return next(r for r in draft(league)["all_drafts"] if r["user"] == uid)


def pick_key(p: dict) -> str:
    return f"{p['season']}:{p['no']}"


def result_words(node: dict) -> tuple[str, str]:
    m = node["margin"]
    if node["result"] == "even":
        return "Even", "Even, level" if abs(m) < 0.005 else f"Even, {'ahead' if m > 0 else 'behind'} by {abs(m):.2f} WAR"
    word = {"won": "Won", "lost": "Lost"}[node["result"]]
    return word, f"{word} by {abs(m):.2f} WAR"


def most_trades(league: str = LEAGUE, current: bool = True) -> str:
    live = set(current_ids(league)) if current else set(former_ids(league))
    return max((r for r in trades(league)["rankings"] if r["uid"] in live), key=lambda r: r["trades"])["uid"]


def no_trades(league: str) -> str:
    return next(m["user_id"] for m in managers(league) if ranking(m["user_id"], league) is None and (m["current"] or league == LEAGUE))


def tile(page, key: str):
    return page.locator(f".mx-tile[data-tile='{key}']")


def open_tab(open_page, uid: str, tab: str, league: str = LEAGUE, **kw):
    return open_club(open_page, uid, tab, league=league, **kw)


# -- the Trades tab ----------------------------------------------------------------------------------------------------------

def test_trades_tab(open_page):
    """4.16.10: tiles, Trade Partners, Best Trades, Worst Trades and Every Trade, in that order."""
    uid = trades()["rankings"][0]["uid"]
    mine = sides_of(uid)
    page = open_tab(open_page, uid, "trades")
    assert page.eval_on_selector_all("#mg-trades [data-card]", CARDS) == ["ttiles", "partners", "best-trades", "worst-trades", "trades"]
    assert texts(page, "#mg-trades h2.mg-h") == ["Trade Partners", "Best Trades", "Worst Trades", "Every Trade"]
    assert page.locator("[data-card='trades'] [data-tcount]").get_attribute("data-tcount") == str(len(mine)) == str(ranking(uid)["trades"])
    assert page.locator("[data-card='trades'] a.mx-row").count() == len(mine)
    assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Trades" and page.evaluate(NO_SCROLL)


def test_trade_tiles(open_page):
    """4.16.10.1: trades with its place by count, the record, net Initial WAR with its rank and, in dynasty only, net
    Full Chain WAR with its rank, each rank as the trades file holds it."""
    top = trades()["rankings"][0]
    assert top["rank_initial"] == 1
    page = open_tab(open_page, top["uid"], "trades")
    assert page.eval_on_selector_all(".mx-tile", "els => els.map((e) => e.dataset.tile)") == ["trades", "record", "initial", "chain"]
    assert tile(page, "trades").locator("[data-tv]").inner_text() == str(top["trades"])
    assert squash(tile(page, "trades").locator("[data-tsub]").inner_text()) == f"{ordinal(top['rank_trades'])} most in the league"
    assert tile(page, "record").locator("[data-tv]").inner_text() == f"{top['won']}–{top['lost']}–{top['even']}"
    assert tile(page, "initial").locator("[data-tv]").inner_text() == signed(top["net_initial"], 1)
    assert tile(page, "initial").locator(".mg-rank").inner_text() == f"1st of {top['of']}" == f"1st of {len(trades()['rankings'])}"
    assert tile(page, "chain").locator("[data-tv]").inner_text() == signed(top["net_chain"], 1)
    assert tile(page, "chain").locator(".mg-rank").inner_text() == f"{ordinal(top['rank_chain'])} of {top['of']}"
    red = trades("redraft")["rankings"][-1]
    page = open_tab(open_page, red["uid"], "trades", league="redraft")
    assert page.eval_on_selector_all(".mx-tile", "els => els.map((e) => e.dataset.tile)") == ["trades", "record", "initial"]
    assert "Full Chain" not in page.locator("[data-card='ttiles']").inner_text()
    assert tile(page, "initial").locator(".mg-rank").inner_text() == f"{ordinal(red['rank_initial'])} of {red['of']}"
    assert tile(page, "initial").locator("[data-tv]").inner_text() == signed(red["net_initial"], 1)


def test_trade_partners_card(open_page):
    """4.16.10.2: a row for each Manager traded with, equal to the trades file, most trades first; a net above zero
    runs right in the better colour."""
    uid = max(trades()["partners"], key=lambda u: len(trades()["partners"][u]) if u in current_ids() else 0)
    rows = trades()["partners"][uid]
    assert len(rows) >= 10 and any(r["net"] > 0 for r in rows) and any(r["net"] < 0 for r in rows)
    page = open_tab(open_page, uid, "trades")
    card = page.locator("[data-card='partners']")
    assert card.locator("tbody tr").evaluate_all("els => els.map((e) => e.dataset.partner)") == [r["uid"] for r in rows]
    names = name_of()
    for r in rows:
        tr = card.locator(f"tr[data-partner='{r['uid']}']")
        assert tr.locator("[data-pwho]").inner_text().strip() == names[r["uid"]]
        assert tr.locator("[data-pn]").inner_text() == str(r["trades"]) and tr.locator("[data-prec]").inner_text() == f"{r['won']}–{r['lost']}–{r['even']}"
        assert tr.locator("[data-pnet]").inner_text() == signed(r["net"], 2)
        side = "pos" if r["net"] > 0 else "neg"
        if abs(r["net"]) >= 0.005:
            assert tr.locator(f".mb-{side} i").evaluate("e => e.getBoundingClientRect().width") > 0
            assert tr.locator(f".mb-{'neg' if side == 'pos' else 'pos'} i").count() == 0
    up = next(r for r in rows if r["net"] > 0)
    assert card.locator(f"tr[data-partner='{up['uid']}'] .mb-pos i").evaluate("e => getComputedStyle(e).backgroundColor") == token(page, "better-3")
    link = card.locator(f"tr[data-partner='{rows[0]['uid']}'] a")
    assert f"manager={rows[0]['uid']}" in link.get_attribute("href"), "the name opens that Manager's club page"


def test_best_and_worst_trades(open_page):
    """4.16.10.3: the three highest margins, highest first, and the three lowest below zero, lowest first; one line
    when no trade is behind."""
    uid = trades()["rankings"][0]["uid"]
    mine = sides_of(uid)
    assert sum(1 for _, n, _ in mine if n["margin"] < 0) >= 3
    by_margin = sorted(mine, key=lambda x: -x[1]["margin"])
    page = open_tab(open_page, uid, "trades")
    best = page.locator("[data-card='best-trades'] a.mx-top")
    assert best.evaluate_all("els => els.map((e) => e.dataset.tx)") == [t["tx"] for t, _, _ in by_margin[:3]]
    assert texts(page, "[data-card='best-trades'] [data-margin]") == [signed(n["margin"], 2) for _, n, _ in by_margin[:3]]
    worst = sorted((x for x in mine if x[1]["margin"] < 0), key=lambda x: x[1]["margin"])[:3]
    assert page.locator("[data-card='worst-trades'] a.mx-top").evaluate_all("els => els.map((e) => e.dataset.tx)") == [t["tx"] for t, _, _ in worst]
    assert texts(page, "[data-card='worst-trades'] [data-margin]") == [signed(n["margin"], 2) for _, n, _ in worst]
    t, n, others = by_margin[0]
    first = squash(best.first.inner_text())
    assert first.startswith("Got ") and f"Week {t['week']}, {t['season']}, with {name_of()[others[0]['uid']]}" in first
    assert next(a["name"] for a in n["assets"] if a.get("name")) in first
    clean = next((r["uid"] for r in trades("redraft")["rankings"] if all(x[1]["margin"] >= 0 for x in sides_of(r["uid"], "redraft"))), None)
    assert clean, "a redraft Manager with no trade behind the other side"
    page = open_tab(open_page, clean, "trades", league="redraft")
    assert page.locator("[data-card='worst-trades'] a.mx-top").count() == 0
    assert page.locator("[data-card='worst-trades'] .mx-none").inner_text() == "No trade behind the other side."


def test_every_trade(open_page):
    """4.16.10.4: newest first; when, with whom, what was got and given, Initial, Full Chain, the result and the tree's
    size; a row opens that trade's page on History; a used pick names its season, slot and Player."""
    uid = most_trades()
    mine = sides_of(uid)
    page = open_tab(open_page, uid, "trades")
    rows = page.locator("[data-card='trades'] a.mx-row")
    assert rows.evaluate_all("els => els.map((e) => e.dataset.tx)") == [t["tx"] for t, _, _ in mine]
    names = name_of()
    for i in (0, len(mine) // 2, len(mine) - 1):
        t, n, others = mine[i]
        row = rows.nth(i)
        text = squash(row.inner_text())
        assert text.startswith(f"Week {t['week']}, {t['season']}") and all(names[o["uid"]] in text for o in others)
        assert row.locator("[data-tinit]").inner_text() == signed(n["initial"], 2) and row.locator("[data-tchain]").inner_text() == signed(n["chain"], 2)
        assert row.locator(".mx-res").get_attribute("data-result") == n["result"]
        assert squash(row.locator("[data-ttree]").inner_text()) == ("1 trade" if (n["tree_size"] or 1) == 1 else f"{n['tree_size']} trades")
        for a in n["assets"][:1] + [a for o in others for a in o["assets"][:1]]:
            if a.get("name"):
                assert a["name"] in text
        href = row.get_attribute("href")
        assert href.startswith("history.html?") and f"trade={t['tx']}" in href and "tab=trades" in href and f"league={LEAGUE}" in href
    picked = next(((i, a) for i, (_, n, _) in enumerate(mine) for a in n["assets"] if a["kind"] == "pick" and a.get("drafted")), None)
    assert picked, "a trade in which the Manager got a pick that has been used"
    i, a = picked
    assert f"{a['season']} pick {a['slot']} ({a['name']})" in squash(rows.nth(i).inner_text())
    t = mine[0][0]
    rows.first.click()
    page.wait_for_selector("body[data-history-ready]", state="attached")
    assert "history.html" in page.url and f"trade={t['tx']}" in page.url
    red = most_trades("redraft")
    page = open_tab(open_page, red, "trades", league="redraft")
    assert page.locator("[data-card='trades'] [data-tchain]").count() == 0 and page.locator("[data-card='trades'] [data-ttree]").count() == 0, "redraft has no Full Chain WAR and no tree"
    assert page.locator("[data-card='trades'] a.mx-row").count() == len(sides_of(red, "redraft"))


def test_trade_pickers(open_page):
    """4.16.10.4.1: a Season picker and a With picker, each opening on all, limit the list; nothing in common reads one line."""
    uid = most_trades()
    mine = sides_of(uid)
    partner = trades()["partners"][uid][0]
    page = open_tab(open_page, uid, "trades")
    season, with_ = page.locator("[data-card='trades'] select[data-filter='tseason']"), page.locator("[data-card='trades'] select[data-filter='twith']")
    assert season.input_value() == "" and with_.input_value() == ""
    assert season.locator("option").all_inner_texts() == ["All"] + sorted({t["season"] for t, _, _ in mine}, reverse=True)
    assert with_.locator("option").first.inner_text() == "Everyone" and with_.locator("option").count() == 1 + len(trades()["partners"][uid])
    with_.select_option(partner["uid"])
    page.wait_for_timeout(120)
    rows = page.locator("[data-card='trades'] a.mx-row")
    assert rows.count() == partner["trades"] and all(name_of()[partner["uid"]] in t for t in rows.all_inner_texts())
    assert page.locator("[data-card='trades'] [data-tcount]").get_attribute("data-tcount") == str(partner["trades"])
    one = next(s for s in sorted({t["season"] for t, _, _ in mine}))
    page.locator("[data-card='trades'] select[data-filter='tseason']").select_option(one)
    page.wait_for_timeout(120)
    both = [t for t, _, others in mine if t["season"] == one and any(o["uid"] == partner["uid"] for o in others)]
    assert page.locator("[data-card='trades'] a.mx-row").count() == len(both)
    page.locator("[data-card='trades'] select[data-filter='twith']").select_option("")
    page.wait_for_timeout(120)
    assert page.locator("[data-card='trades'] a.mx-row").count() == sum(1 for t, _, _ in mine if t["season"] == one)
    pairs = {(t["season"], o["uid"]) for t, _, others in mine for o in others}
    miss = next((s, p["uid"]) for s in sorted({t["season"] for t, _, _ in mine}) for p in trades()["partners"][uid] if (s, p["uid"]) not in pairs)
    page.locator("[data-card='trades'] select[data-filter='tseason']").select_option(miss[0])
    page.locator("[data-card='trades'] select[data-filter='twith']").select_option(miss[1])
    page.wait_for_timeout(120)
    assert page.locator("[data-card='trades'] a.mx-row").count() == 0 and page.locator("[data-card='trades'] .mx-none").inner_text() == "No trade matches."
    other = next(u for u in current_ids() if u != uid and ranking(u))
    page.select_option("#mg-pick select", other)                              # another Manager: the pickers open on all again
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{other}-trades']", state="attached")
    assert page.locator("[data-card='trades'] select[data-filter='tseason']").input_value() == ""
    assert page.locator("[data-card='trades'] a.mx-row").count() == len(sides_of(other))


def test_margin_on_the_result(open_page):
    """4.16.10.4.2: the result mark reads Won, Lost or Even, and its hover and spoken text give the margin to 0.01 WAR."""
    uid = most_trades()
    mine = sides_of(uid)
    assert {n["result"] for _, n, _ in mine} == {"won", "lost", "even"}
    page = open_tab(open_page, uid, "trades")
    marks = page.locator("[data-card='trades'] a.mx-row .mx-res")
    found = marks.evaluate_all("els => els.map((e) => [e.querySelector('[aria-hidden]').innerText.trim(), e.getAttribute('title'), e.querySelector('.visually-hidden').textContent.trim()])")
    assert found == [[*result_words(n), result_words(n)[1]] for _, n, _ in mine]
    lost = next(n for _, n, _ in mine if n["result"] == "lost")
    assert result_words(lost) == ("Lost", f"Lost by {abs(lost['margin']):.2f} WAR")
    assert page.locator("[data-card='trades'] thead, [data-card='trades'] .mx-head").inner_text().count("Margin") == 0, "no margin column"


def test_manager_with_no_trades(open_page):
    """4.16.10.5: 0 trades, dashes and one line; no other card."""
    uid = no_trades("redraft")
    page = open_tab(open_page, uid, "trades", league="redraft")
    assert page.eval_on_selector_all("#mg-trades [data-card]", CARDS) == ["ttiles", "notrades"]
    assert tile(page, "trades").locator("[data-tv]").inner_text() == "0"
    assert tile(page, "record").locator("[data-tv]").inner_text() == "–" and tile(page, "initial").locator("[data-tv]").inner_text() == "–"
    assert page.locator(".mx-tile .mg-rank").count() == 0
    assert page.locator("[data-card='notrades']").inner_text().strip() == f"{name_of('redraft')[uid]} has made no trades in this league."


def test_trades_on_a_phone(open_page):
    """4.16.10.6: below 700 px the tiles are two across and each trade a stacked row of 48 px or more, 10 then "Show all"."""
    uid = most_trades()
    mine = sides_of(uid)
    assert len(mine) > TRADE_ROWS
    for width in (360, PHONE):
        page = open_tab(open_page, uid, "trades", width=width)
        lefts = page.eval_on_selector_all(".mx-tile", "els => els.map((e) => Math.round(e.getBoundingClientRect().left))")
        assert len(lefts) == 4 and len(set(lefts)) == 2 and lefts[0] == lefts[2] and lefts[1] == lefts[3], "tiles two across"
        rows = page.locator("[data-card='trades'] a.mx-row")
        assert rows.evaluate_all("els => els.map((e) => e.dataset.tx)") == [t["tx"] for t, _, _ in mine[:TRADE_ROWS]]
        assert min(rows.evaluate_all("els => els.map((e) => e.getBoundingClientRect().height)")) >= 48 - 0.01
        stacked = rows.first.evaluate("e => { const a = e.querySelector('.mx-when').getBoundingClientRect(), b = e.querySelector('.mx-deal').getBoundingClientRect(); return b.top >= a.bottom - 1; }")
        assert stacked, "the trade is stacked under its date"
        more = page.locator("[data-card='trades'] button[data-tall]")
        assert more.inner_text() == f"Show all {len(mine)}" and more.bounding_box()["height"] >= 48 - 0.01
        more.click()
        page.wait_for_timeout(120)
        assert page.locator("[data-card='trades'] a.mx-row").count() == len(mine) and page.locator("[data-card='trades'] button[data-tall]").count() == 0
        for sel in ("[data-card='trades'] select", "[data-card='partners'] tbody tr"):
            assert min(page.eval_on_selector_all(sel, "els => els.map((e) => e.getBoundingClientRect().height)")) >= 48 - 0.01, sel
        assert page.evaluate(NO_SCROLL), width


# -- the Drafts tab ----------------------------------------------------------------------------------------------------------

def most_picks(league: str = LEAGUE) -> str:
    return max(current_ids(league), key=lambda u: len(picks_of(u, league)))


def test_drafts_tab(open_page):
    """4.16.11: tiles, Class by Class, Every Pick, Best Picks and Worst Picks, in both leagues."""
    for league in (LEAGUE, "redraft"):
        page = open_tab(open_page, most_picks(league), "drafts", league=league)
        assert page.eval_on_selector_all("#mg-drafts [data-card]", CARDS) == ["dtiles", "classes", "picks", "best-picks", "worst-picks"]
        assert [squash(t).split("?")[0].strip() for t in page.locator("#mg-drafts h2.mg-h").all_inner_texts()] == ["Class by Class", "Every Pick", "Best Picks", "Worst Picks"]
        assert page.locator("#mg-tabs a[aria-current='page']").inner_text() == "Drafts" and page.evaluate(NO_SCROLL)


def test_draft_tiles(open_page):
    """4.16.11.1: six tiles from the all-drafts summary: picks and drafts, total WAR against slot with its rank, hits and
    busts with their share of picks, steals and reaches."""
    share = lambda n, of: f"{int(n / of * 100 + 0.5)}% of picks"   # noqa: E731
    for league in (LEAGUE, "redraft"):
        uid = most_picks(league)
        row, mine = all_drafts(uid, league), picks_of(uid, league)
        page = open_tab(open_page, uid, "drafts", league=league)
        assert page.eval_on_selector_all(".mx-tile", "els => els.map((e) => e.dataset.tile)") == ["picks", "gap", "hits", "busts", "steals", "reaches"]
        value = lambda key: tile(page, key).locator("[data-tv]").inner_text()   # noqa: E731
        sub = lambda key: squash(tile(page, key).locator("[data-tsub]").inner_text())   # noqa: E731
        drafts = len({p["season"] for p in mine})
        assert (value("picks"), sub("picks")) == (str(row["picks"]), f"{drafts} drafts") and row["picks"] == len(mine)
        assert value("gap") == signed(row["war_gap_total"], 2) and tile(page, "gap").locator(".mg-rank").inner_text() == f"{ordinal(row['rank'])} of {row['of']}"
        assert (value("hits"), sub("hits")) == (str(row["hits"]), share(row["hits"], row["picks"]))
        assert (value("busts"), sub("busts")) == (str(row["busts"]), share(row["busts"], row["picks"]))
        assert value("steals") == str(row["steals"]) and value("reaches") == str(row["reaches"])
    assert all_drafts(most_picks())["picks"] == 24 and all_drafts(most_picks())["hits"] == 4, "the requirement's scenario: 24 picks in 5 drafts, 4 hits"


def test_class_by_class(open_page):
    """4.16.11.2: a cell for each of the league's drafts, oldest first, with the total, picks and best pick from the
    draft file, tinted above +0.2 and below -0.2 WAR; "No picks" for a draft without one."""
    D = draft()
    uid = most_picks()
    page = open_tab(open_page, uid, "drafts")
    cells = page.locator("[data-card='classes'] .md-class")
    assert cells.evaluate_all("els => els.map((e) => e.dataset.class)") == sorted(D["seasons"])
    for season in sorted(D["seasons"]):
        row = next(r for r in D["seasons"][season]["summary"] if r["user"] == uid)
        cell = page.locator(f".md-class[data-class='{season}']")
        assert cell.locator("[data-ctotal]").inner_text() == signed(row["war_gap_total"], 2)
        text = squash(cell.inner_text())
        best = row["best"]
        assert f"{row['picks']} pick" in text and f"{best['player']['first']} {best['player']['last']}" in text and signed(best["war_gap"], 2) in text
        tone = "is-up" if row["war_gap_total"] > 0.2 else "is-down" if row["war_gap_total"] < -0.2 else "is-flat"
        assert tone in cell.get_attribute("class"), season
    up = page.locator(".md-class.is-up").first.evaluate("e => getComputedStyle(e).backgroundColor")
    down = page.locator(".md-class.is-down").first.evaluate("e => getComputedStyle(e).backgroundColor")
    assert up == token(page, "heat-b1") and down == token(page, "heat-w1")
    gap = next((m["user_id"], s) for m in managers() for s in sorted(D["seasons"]) if picks_of(m["user_id"]) and not any(r["user"] == m["user_id"] for r in D["seasons"][s]["summary"]))
    page = open_tab(open_page, gap[0], "drafts")
    cell = page.locator(f".md-class[data-class='{gap[1]}']")
    assert "No picks" in cell.inner_text() and "is-none" in cell.get_attribute("class") and cell.locator("[data-ctotal]").count() == 0
    assert cell.evaluate("e => getComputedStyle(e).backgroundColor") not in (up, down), "no tint"
    assert page.locator("[data-card='classes'] .md-class").count() == len(D["seasons"])


def test_class_still_moving(open_page):
    """4.16.11.2.1: a class whose grading window is open is marked "Still moving"; a closed one is not."""
    for league in (LEAGUE, "redraft"):
        D = draft(league)
        open_, closed = [s for s, b in D["seasons"].items() if not b["window_complete"]], [s for s, b in D["seasons"].items() if b["window_complete"]]
        assert open_ and closed
        page = open_tab(open_page, most_picks(league), "drafts", league=league)
        assert sorted(page.locator(".md-class:has(.md-moving)").evaluate_all("els => els.map((e) => e.dataset.class)")) == sorted(open_)
        assert set(texts(page, ".md-moving")) == {"Still moving"}
        assert page.locator(f".md-class[data-class='{closed[0]}'] .md-moving").count() == 0


def graded(uid: str, league: str) -> list[dict]:
    return sorted((p for p in picks_of(uid, league) if p["war_gap"] is not None), key=lambda p: (-p["war_gap"], -int(p["season"]), p["no"]))


def test_best_and_worst_picks(open_page):
    """4.16.11.3: the three graded picks with the highest WAR against slot and the three with the lowest, each with its
    season and pick, position, Player linked to his profile and the figure; no pick on both."""
    for league in ("redraft", LEAGUE):
        uid = most_picks(league)
        order = graded(uid, league)
        page = open_tab(open_page, uid, "drafts", league=league)
        best = page.locator("[data-card='best-picks'] li[data-pick]").evaluate_all("els => els.map((e) => e.dataset.pick)")
        worst = page.locator("[data-card='worst-picks'] li[data-pick]").evaluate_all("els => els.map((e) => e.dataset.pick)")
        assert len(best) == 3 and len(worst) == 3 and not set(best) & set(worst)
        assert texts(page, "[data-card='best-picks'] [data-pgap]") == [signed(p["war_gap"], 2) for p in order[:3]]
        assert texts(page, "[data-card='worst-picks'] [data-pgap]") == [signed(p["war_gap"], 2) for p in order[::-1][:3]]
        p = order[0]
        first = page.locator("[data-card='best-picks'] li[data-pick]").first
        text = squash(first.inner_text())
        assert text.startswith(f"{p['season']} {p['label']}") and p["player"]["pos"] in text and f"{p['player']['first']} {p['player']['last']}" in text
        assert f"id={p['player']['id']}" in first.locator("a.nm-link").get_attribute("href")
    assert len(picks_of(most_picks("redraft"), "redraft")) >= 83


def test_every_pick(open_page):
    """4.16.11.4: latest draft first and in pick order: season, pick, position, Player linked to his profile, WAR, slot
    WAR, WAR against slot on a bar, and the marks for hit, bust, injured, steal, reach and a kept Player."""
    words = {"hit": "Hit", "bust": "Bust", "unlucky": "Injured", "steal": "Steal", "reach": "Reach"}
    for league in (LEAGUE, "redraft"):
        uid = most_picks(league)
        mine = picks_of(uid, league)
        page = open_tab(open_page, uid, "drafts", league=league)
        if page.locator("[data-card='picks'] select[data-filter='pseason']").input_value():
            page.locator("[data-card='picks'] select[data-filter='pseason']").select_option("")
            page.wait_for_timeout(150)
        rows = page.locator("[data-card='picks'] tr.md-row")
        assert rows.evaluate_all("els => els.map((e) => e.dataset.pick)") == [pick_key(p) for p in mine]
        both = next((p for p in mine if p["hit_bust"] == "hit" and p["steal_reach"] == "reach"), None)
        kept = next((p for p in mine if p["keeper"]), None)
        for p in [mine[0], mine[-1]] + [x for x in (both, kept) if x]:
            row = page.locator(f"tr.md-row[data-pick='{pick_key(p)}']")
            cells = [squash(t) for t in row.locator("th, td").all_inner_texts()]
            assert cells[0] == p["season"] and cells[1] == p["label"] and cells[2] == p["player"]["pos"] and cells[3] == f"{p['player']['first']} {p['player']['last']}"
            assert row.locator("[data-pwar]").inner_text() == f"{p['war']:.2f}".replace("-", "−")
            assert row.locator("[data-pslot]").inner_text() == ("–" if p.get("slot_war") is None else f"{p['slot_war']:.2f}".replace("-", "−"))
            assert row.locator("[data-pgap]").inner_text() == ("–" if p["war_gap"] is None else signed(p["war_gap"], 2))
            marks = [words[k] for k in (p["hit_bust"], p["steal_reach"]) if k in words] + (["KE"] if p["keeper"] else [])
            assert texts(page, f"tr.md-row[data-pick='{pick_key(p)}'] .md-mark") == marks
            assert f"id={p['player']['id']}" in row.locator("a.nm-link").get_attribute("href")
            if p["war_gap"] is not None and abs(p["war_gap"]) >= 0.005:
                assert row.locator(f".mb-{'pos' if p['war_gap'] > 0 else 'neg'} i").evaluate("e => e.getBoundingClientRect().width") > 0
        if league == LEAGUE:
            assert both, "a dynasty pick that is a hit and a reach"
        else:
            assert kept and page.locator(f"tr.md-row[data-pick='{pick_key(kept)}'] .md-mark[data-mark='keeper']").get_attribute("title") == "Kept Player"


def test_pick_filters(open_page):
    """4.16.11.4.1: a Season picker, a Position picker and headings that sort; the Season picker opens on all drafts for
    30 picks or fewer and on the latest draft above that."""
    uid = most_picks()
    latest = draft("redraft")["latest"]
    red = next(u for u in current_ids("redraft") if len(picks_of(u, "redraft")) == 84 and sum(1 for p in picks_of(u, "redraft") if p["season"] == latest) == 14)   # the requirement's scenario
    mine, theirs = picks_of(uid), picks_of(red, "redraft")
    assert len(mine) <= ALL_AT < len(theirs)
    page = open_tab(open_page, red, "drafts", league="redraft")
    season = page.locator("[data-card='picks'] select[data-filter='pseason']")
    assert season.input_value() == latest and season.locator("option").all_inner_texts() == ["All drafts"] + sorted({p["season"] for p in theirs}, reverse=True)
    shown = [p for p in theirs if p["season"] == latest]
    assert len(shown) == 14 and page.locator("[data-card='picks'] tr.md-row").evaluate_all("els => els.map((e) => e.dataset.pick)") == [pick_key(p) for p in shown]
    assert page.locator("[data-card='picks'] [data-pcount]").get_attribute("data-pcount") == "14"

    page = open_tab(open_page, uid, "drafts")
    assert page.locator("[data-card='picks'] select[data-filter='pseason']").input_value() == ""
    ids = lambda: page.locator("[data-card='picks'] tr.md-row").evaluate_all("els => els.map((e) => e.dataset.pick)")   # noqa: E731
    assert ids() == [pick_key(p) for p in mine]
    head = page.locator("[data-card='picks'] button[data-psort='gap']")
    head.click()
    page.wait_for_timeout(120)
    by_gap = sorted((p for p in mine if p["war_gap"] is not None), key=lambda p: -p["war_gap"])
    assert [float(t.replace("−", "-").replace("+", "")) for t in texts(page, "[data-card='picks'] tr.md-row [data-pgap]")] == [p["war_gap"] for p in by_gap]
    th = page.locator("[data-card='picks'] th:has(button[data-psort='gap'])")
    assert th.get_attribute("aria-sort") == "descending" and "▼" in th.inner_text()
    assert page.evaluate("document.activeElement.dataset.psort") == "gap", "the heading keeps the focus"
    page.locator("[data-card='picks'] button[data-psort='gap']").click()
    page.wait_for_timeout(120)
    assert page.locator("[data-card='picks'] th:has(button[data-psort='gap'])").get_attribute("aria-sort") == "ascending"
    assert ids()[0] == pick_key(by_gap[-1])
    pos = max({p["player"]["pos"] for p in mine}, key=lambda x: sum(1 for p in mine if p["player"]["pos"] == x))
    page.locator("[data-card='picks'] select[data-filter='ppos']").select_option(pos)
    page.wait_for_timeout(120)
    assert set(ids()) == {pick_key(p) for p in mine if p["player"]["pos"] == pos}
    one = sorted({p["season"] for p in mine})[0]
    page.locator("[data-card='picks'] select[data-filter='pseason']").select_option(one)
    page.wait_for_timeout(120)
    assert set(ids()) == {pick_key(p) for p in mine if p["player"]["pos"] == pos and p["season"] == one}


def test_picks_scroll_in_their_box(open_page):
    """4.16.11.4.2: at 700 px and wider a box of 12 rows, give or take 1, that scrolls on its own under a fixed heading
    row and takes the keyboard."""
    uid = most_picks("redraft")
    for width in (1280, 768):
        page = open_tab(open_page, uid, "drafts", league="redraft", width=width)
        page.locator("[data-card='picks'] select[data-filter='pseason']").select_option("")
        page.wait_for_timeout(150)
        box = page.locator("[data-card='picks'] .gp-box")
        assert box.locator("tbody tr").count() == len(picks_of(uid, "redraft"))
        seen = box.evaluate("""e => { const b = e.getBoundingClientRect(), head = e.querySelector('thead').getBoundingClientRect();
            return [...e.querySelectorAll('tbody tr')].filter((r) => { const x = r.getBoundingClientRect(); return x.top >= head.bottom - 1 && x.bottom <= b.bottom + 1; }).length; }""")
        assert BOX_ROWS - 1 <= seen <= BOX_ROWS + 1, (width, seen)
        assert box.get_attribute("tabindex") == "0" and box.get_attribute("role") == "group" and box.get_attribute("aria-label") == "Every pick, a table that scrolls"
        box.focus()
        page.wait_for_timeout(80)
        gap = lambda: box.locator("thead th").first.bounding_box()["y"] - box.bounding_box()["y"]   # noqa: E731
        page_top = page.evaluate("window.scrollY")
        assert gap() == pytest.approx(0, abs=1)
        page.keyboard.press("PageDown")
        page.keyboard.press("PageDown")
        page.wait_for_timeout(250)
        assert gap() == pytest.approx(0, abs=1), "the heading row stays"
        assert page.evaluate("window.scrollY") == page_top and box.evaluate("e => e.scrollTop") > 300, "the keyboard scrolls the box, not the page"
        assert page.evaluate(NO_SCROLL) and box.evaluate("e => e.scrollWidth <= e.clientWidth + 1"), "no sideways scroll"


def test_drafts_on_a_phone(open_page):
    """4.16.11.5: below 700 px tiles two across, the classes a strip that scrolls sideways inside its card, each pick a
    two-line row of 48 px or more, 15 then "Show all", and no box that scrolls up and down."""
    uid = most_picks("redraft")
    mine = picks_of(uid, "redraft")
    for width in (360, PHONE):
        page = open_tab(open_page, uid, "drafts", league="redraft", width=width)
        lefts = page.eval_on_selector_all(".mx-tile", "els => els.map((e) => Math.round(e.getBoundingClientRect().left))")
        assert len(lefts) == 6 and len(set(lefts)) == 2, "tiles two across"
        strip = page.locator("[data-card='classes'] .md-classes")
        assert strip.evaluate("e => e.scrollWidth > e.clientWidth + 20") and strip.get_attribute("tabindex") == "0" and strip.get_attribute("role") == "list"
        strip.focus()
        page.keyboard.press("ArrowRight")
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(200)
        assert strip.evaluate("e => e.scrollLeft") > 0 and page.evaluate("window.scrollX") == 0, "the keyboard scrolls the strip, not the page"
        page.locator("[data-card='picks'] select[data-filter='pseason']").select_option("")
        page.wait_for_timeout(150)
        assert page.locator("[data-card='picks'] .gp-box").count() == 0, "no box that scrolls on its own"
        rows = page.locator("[data-card='picks'] li.md-item")
        assert rows.evaluate_all("els => els.map((e) => e.dataset.pick)") == [pick_key(p) for p in mine[:PICK_ROWS]]
        assert min(rows.evaluate_all("els => els.map((e) => e.getBoundingClientRect().height)")) >= 48 - 0.01
        two = rows.first.evaluate("e => { const a = e.querySelector('.md-name').getBoundingClientRect(), b = e.querySelector('.md-sub').getBoundingClientRect(); return b.top >= a.bottom - 1; }")
        assert two, "the pick is two lines"
        p = mine[0]
        assert f"{p['season']} {p['label']}" in squash(rows.first.inner_text()) and f"{p['player']['first']} {p['player']['last']}" in rows.first.inner_text()
        more = page.locator("[data-card='picks'] button[data-pall]")
        assert more.inner_text() == f"Show all {len(mine)}" and more.bounding_box()["height"] >= 48 - 0.01
        more.click()
        page.wait_for_timeout(150)
        assert page.locator("[data-card='picks'] li.md-item").count() == len(mine) and page.locator("[data-card='picks'] button[data-pall]").count() == 0
        for sel in ("[data-card='picks'] select",):
            assert min(page.eval_on_selector_all(sel, "els => els.filter((e) => e.offsetParent).map((e) => e.getBoundingClientRect().height)")) >= 48 - 0.01, sel
        assert page.evaluate(NO_SCROLL), width


# -- Scored Most Against (Head to Head) ----------------------------------------------------------------------------------------

def against_row(r: dict, name: str) -> dict:
    return {"starts": str(r["starts"]), "points": f"{r['points']:.1f}", "ppg": f"{r['points'] / r['starts']:.1f}", "usual": "–" if r["usual"] is None else signed(r["usual"], 1),
            "rec": f"{r['won']}–{r['lost']}" + (f"–{r['tied']}" if r["tied"] else ""), "top": f"{r['top']['points']:.1f}, Week {r['top']['week']} {r['top']['season']}"}


def test_scored_most_against_card(open_page):
    """4.16.5.4: under the opponents table, the Manager file's ten Players, most points first: position, name linked to
    his profile, starts, points on a bar, points per game, difference from his usual game, the Manager's record and
    his highest game. A former Manager has the card too."""
    for uid in (current_ids()[0], max(former_ids(), key=lambda u: len(manager(u)["against"]))):
        m = manager(uid)
        rows = m["against"]
        assert len(rows) == 10 and [r["points"] for r in rows] == sorted((r["points"] for r in rows), reverse=True)
        page = open_tab(open_page, uid, "h2h")
        assert page.eval_on_selector_all("#mg-h2h [data-card]", CARDS)[-2:] == ["h2h", "against"]
        card = page.locator("[data-card='against']")
        assert card.locator("h2.mg-h").inner_text() == "Scored Most Against"
        assert card.bounding_box()["y"] >= page.locator("[data-card='h2h']").bounding_box()["y"] + page.locator("[data-card='h2h']").bounding_box()["height"] - 1
        assert card.locator("tr.ma-row").evaluate_all("els => els.map((e) => e.dataset.aplayer)") == [r["player_id"] for r in rows]
        for i, r in enumerate(rows):
            tr = card.locator("tr.ma-row").nth(i)
            found = {k: tr.locator(f"[data-a{k}]").inner_text().strip() for k in ("starts", "points", "ppg", "usual", "rec", "top")}
            assert found == against_row(r, m["name"]), r["name"]
            assert tr.locator(".px-pill").inner_text() == r["position"] and tr.locator(".nm").inner_text() == r["name"]
            assert f"id={r['player_id']}" in tr.locator("a.nm-link").get_attribute("href")
        widths = card.locator("tr.ma-row .ma-bar i").evaluate_all("els => els.map((e) => e.getBoundingClientRect().width)")
        assert widths[0] == max(widths) and widths == sorted(widths, reverse=True), "the longest bar belongs to the first row"
        assert card.locator("thead [data-help]").count() == 1 and "usual game" in card.locator("thead .tx-tip").inner_text()
    hurt = next((r for r in manager(current_ids()[0])["against"] if (r["usual"] or 0) > 0), None)
    if hurt:
        page = open_tab(open_page, current_ids()[0], "h2h")
        cell = page.locator(f"tr.ma-row[data-aplayer='{hurt['player_id']}'] [data-ausual]")
        assert cell.evaluate("e => getComputedStyle(e).color") == token(page, "worse-1"), "above his usual game hurt the Manager"


def test_scored_most_against_on_a_phone(open_page):
    """4.16.5.4.1: below 700 px each row is the position, the Player, one line of starts, points per game and the
    Manager's record, and the points, 48 px high or more."""
    uid = current_ids()[0]
    m = manager(uid)
    for width in (360, PHONE):
        page = open_tab(open_page, uid, "h2h", width=width)
        card = page.locator("[data-card='against']")
        assert card.locator("table").count() == 0
        rows = card.locator("li.ma-item")
        assert rows.count() == 10 and min(rows.evaluate_all("els => els.map((e) => e.getBoundingClientRect().height)")) >= 48 - 0.01
        r = m["against"][0]
        text = squash(rows.first.inner_text())
        rec = f"{r['won']}–{r['lost']}" + (f"–{r['tied']}" if r["tied"] else "")
        assert text == f"{r['position']} {r['name']} {r['starts']} starts, {r['points'] / r['starts']:.1f} a game, {m['name']} {rec} {r['points']:.1f}"
        assert page.evaluate(NO_SCROLL), width


# -- a former Manager ----------------------------------------------------------------------------------------------------------

def test_former_manager_trades_and_drafts(open_page):
    """4.16.12: a former Manager's Trades and Drafts tabs show the same parts from that Manager's own trades and picks;
    one who never traded reads the no-trades line."""
    uid = most_trades(current=False)
    mine = sides_of(uid)
    assert not manager(uid)["current"] and len(mine) >= 2
    page = open_tab(open_page, uid, "trades")
    assert "is-former" in page.locator("#mg-club").get_attribute("class")
    assert page.eval_on_selector_all("#mg-trades [data-card]", CARDS) == ["ttiles", "partners", "best-trades", "worst-trades", "trades"]
    assert page.locator("[data-card='trades'] a.mx-row").count() == len(mine) == ranking(uid)["trades"]
    assert tile(page, "initial").locator(".mg-rank").inner_text() == f"{ordinal(ranking(uid)['rank_initial'])} of {ranking(uid)['of']}"
    page.click("#mg-tabs a[data-mtab='drafts']")
    page.wait_for_selector(f"body[data-managers-ready='{LEAGUE}-{uid}-drafts']", state="attached")
    assert page.eval_on_selector_all("#mg-drafts [data-card]", CARDS) == ["dtiles", "classes", "picks", "best-picks", "worst-picks"]
    assert page.locator("[data-card='picks'] tr.md-row").count() == len(picks_of(uid)) == all_drafts(uid)["picks"]
    none = next(u for u in former_ids() if ranking(u) is None)
    page = open_tab(open_page, none, "trades")
    assert page.eval_on_selector_all("#mg-trades [data-card]", CARDS) == ["ttiles", "notrades"]
    assert page.locator("[data-card='notrades']").inner_text().strip() == f"{name_of()[none]} has made no trades in this league."
    assert page.eval_on_selector_all(".mx-tile", "els => els.map((e) => e.dataset.tile)") == ["trades", "record", "initial", "chain"]
