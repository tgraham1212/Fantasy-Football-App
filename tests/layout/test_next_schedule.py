"""Strength of Schedule (season-page 1.6.4.1 to 1.6.4.1.8, board R18-ScheduleStrength; next-gaps).

The page draws data/<league>/schedule.json as it is served; every expected value is worked out here from the
same file, so the tests hold as the season goes on.
"""

from __future__ import annotations

import json

from tests.layout.controls import LEAGUE, fixed1
from tests.layout.snapshot import site_data

WIDE = 1280
PHONE = 390


def schedule(league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "schedule.json").read_text(encoding="utf-8"))


def current() -> str:
    return str(schedule()["current_season"])


def team_names(league: str = LEAGUE) -> dict[str, str]:
    """The name the site shows for each Manager: the league file's directory name, else the schedule file's."""
    teams = json.loads((site_data() / f"{league}.json").read_text(encoding="utf-8"))["teams"]
    names = {k: v["name"] for k, v in schedule(league)["managers"].items()}
    names.update({str(t["user_id"]): t["display_name"] for t in teams})
    return names


def colour_slots(league: str = LEAGUE) -> dict[str, str | None]:
    teams = json.loads((site_data() / f"{league}.json").read_text(encoding="utf-8"))["teams"]
    return {str(t["user_id"]): t.get("colour") for t in teams}


def tone_var(slot: str | None) -> str:
    """next-site 9.9.5.3, as week-util.js textTone writes it."""
    if not slot:
        return "var(--mgr-former)"
    return f"var(--mgr-{slot[:-5]}-text)" if slot.endswith("-deep") else f"var(--mgr-{slot})"


def open_schedule(open_page, query: str = "", width: int = WIDE):
    page, _ = open_page(f"schedule.html?league={LEAGUE}{query}", width)
    page.wait_for_function("document.body.dataset.scheduleReady === '1'")
    return page


def ordinal(n: int) -> str:
    return f"{n}{'th' if 11 <= n % 100 <= 13 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def row_users(page, table: str) -> list[str]:
    return page.eval_on_selector_all(f"{table} tbody tr", "els => els.map(e => e.dataset.user)")


def test_page_and_views(open_page):
    """1.6.4.1: Weekly Ranks first; Schedule Swap replaces it and is marked pressed."""
    page = open_schedule(open_page, f"&season={current()}")
    assert page.inner_text("#sd-title") == f"{current()} Strength of Schedule"
    assert page.locator("#sd-ranks").count() == 1 and page.locator("#sd-swap").count() == 0
    assert page.get_attribute("[data-sd-view='ranks']", "aria-pressed") == "true"
    page.click("[data-sd-view='swap']")
    assert page.locator("#sd-swap").count() == 1 and page.locator("#sd-ranks").count() == 0
    assert page.get_attribute("[data-sd-view='swap']", "aria-pressed") == "true"
    assert page.get_attribute("[data-sd-view='ranks']", "aria-pressed") == "false"


def test_season_links(open_page):
    """1.6.4.1.1: every stored season as a link, the current one shown and marked."""
    page = open_schedule(open_page)
    years = page.eval_on_selector_all(".sd-years a.sd-year", "els => els.map(e => e.textContent.trim())")
    assert years == sorted(schedule()["seasons"])
    assert page.inner_text(".sd-year[aria-current='page']") == current()
    assert page.inner_text("#sd-title").startswith(current())


def test_address_names_season_and_view(open_page):
    """1.6.4.1.2: a shared address opens its season and view; the switch writes the view back."""
    page = open_schedule(open_page, "&season=2024&view=swap")
    assert page.inner_text("#sd-title") == "2024 Strength of Schedule"
    assert page.locator("#sd-swap").count() == 1
    assert page.get_attribute(".sd-year[aria-current='page']", "href").endswith("view=swap") or "view=swap" in page.get_attribute(".sd-year[aria-current='page']", "href")
    page.click("[data-sd-view='ranks']")
    assert "view=" not in page.url and "season=2024" in page.url
    page.click("[data-sd-view='swap']")
    assert "view=swap" in page.url


def test_weekly_ranks_table(open_page):
    """1.6.4.1.3: rows in Weekly Ranks order with record, "1st Hardest", Season and Played, a cell per week."""
    page = open_schedule(open_page, f"&season={current()}")
    entry = schedule()["seasons"][current()]
    order = sorted(entry["ranks"], key=lambda r: r["rank"])
    assert row_users(page, "#sd-ranks") == [r["user"] for r in order]
    first = order[0]
    row = page.locator(f"#sd-ranks tr[data-user='{first['user']}']")
    rec = first["record"]
    assert row.locator(".sd-sub").inner_text() == f"{rec[0]}–{rec[1]}" + (f"–{rec[2]}" if rec[2] else "")
    assert row.locator(".sd-rank").inner_text().split() == [ordinal(first["rank"]), "Hardest"]
    assert row.locator("td[data-col='season']").inner_text() == f"{first['season']:.2f}"
    assert row.locator("td[data-col='played']").inner_text() == f"{first['played']:.2f}"
    assert row.locator("td.sw-cell").count() == len(first["cells"])
    assert page.locator(f"#sd-ranks tr[data-user='{first['user']}'] .sd-name").inner_text() == team_names()[first["user"]]


def test_week_cell(open_page):
    """1.6.4.1.3.1: the opponent's rank in the cell; name and points on hover and keyboard focus."""
    page = open_schedule(open_page, f"&season={current()}")
    entry = schedule()["seasons"][current()]
    first = min(entry["ranks"], key=lambda r: r["rank"])
    c = first["cells"][0]
    cell = page.locator(f"#sd-ranks tr[data-user='{first['user']}'] td.sw-cell").first
    assert cell.inner_text() == str(c["opp_rank"])
    tip = cell.get_attribute("data-tip")
    assert team_names()[c["opp"]] in tip and f"{fixed1(c['points'])} points" in tip
    assert cell.get_attribute("aria-label") == tip
    cell.hover()
    shown = page.evaluate("e => getComputedStyle(e, '::after').content", cell.element_handle())
    assert team_names()[c["opp"]] in shown
    # keyboard: one tab stop for the grid, arrows move and the tip follows focus
    assert page.locator("#sd-ranks td.sw-cell[tabindex='0']").count() == 1
    cell.focus()
    page.keyboard.press("ArrowRight")
    nxt = first["cells"][1]
    focused = page.evaluate("document.activeElement.dataset.tip")
    assert team_names()[nxt["opp"]] in focused and f"Week {nxt['week']}:" in focused


def test_week_cell_colours(open_page):
    """1.6.4.1.3.2: four equal groups of the league's teams, deepest blue for the week's top scorers."""
    page = open_schedule(open_page, f"&season={current()}")
    entry = schedule()["seasons"][current()]
    teams = len(entry["ranks"])
    want = {1: "--heat-b3", 2: "--heat-b1", 3: "--heat-w1", 4: "--heat-w3"}
    colours = page.evaluate("""(names) => Object.fromEntries(names.map((n) => {
        const probe = document.createElement('i'); probe.style.background = `var(${n})`; document.body.append(probe);
        const c = getComputedStyle(probe).backgroundColor; probe.remove(); return [n, c]; }))""", list(want.values()))
    cells = page.eval_on_selector_all("#sd-ranks td.sw-cell:not(.is-up)", "els => els.map(e => [Number(e.textContent), getComputedStyle(e).backgroundColor])")
    assert cells
    for rank, bg in cells:
        group = min(4, (rank - 1) * 4 // teams + 1)
        assert bg == colours[want[group]], f"rank {rank} of {teams}: {bg}"
    if teams == 12:
        assert min(4, (2 - 1) * 4 // 12 + 1) == 1 and min(4, (11 - 1) * 4 // 12 + 1) == 4    # the scenario: 2 deepest blue, 11 deepest red


def test_forecast_weeks(open_page):
    """1.6.4.1.3.3: an upcoming week's cells are unfilled with a dashed edge, under a heading marked Forecast."""
    page = open_schedule(open_page, f"&season={current()}")
    entry = schedule()["seasons"][current()]
    up = [c["week"] for c in entry["ranks"][0]["cells"] if c["upcoming"]]
    if not up:
        return      # a finished season has no Forecast week
    heads = page.eval_on_selector_all("#sd-ranks th.sw-wk", "els => els.map(e => e.textContent.replace('Week', '').trim())")
    assert heads[-1] == f"{up[-1]}Forecast"
    styles = page.eval_on_selector_all("#sd-ranks td.sw-cell.is-up", "els => els.map(e => [getComputedStyle(e).backgroundColor, getComputedStyle(e).outlineStyle])")
    assert len(styles) == len(up) * len(entry["ranks"])
    assert all(bg in ("rgba(0, 0, 0, 0)", "transparent") and outline == "dashed" for bg, outline in styles)


def test_schedule_swap_table(open_page):
    """1.6.4.1.4: rows and schedule columns in Schedule Swap order, the own cell ringed in gold, Own, Average,
    Index; no Range."""
    page = open_schedule(open_page, f"&season={current()}&view=swap")
    sw = schedule()["seasons"][current()]["swap"]
    rows = sorted(sw["rows"], key=lambda r: r["rank"])
    assert row_users(page, "#sd-swap") == [r["user"] for r in rows]
    assert page.eval_on_selector_all("#sd-swap th.ss-sched", "els => els.map(e => e.dataset.sched)") == sw["order"]
    heads = page.eval_on_selector_all("#sd-swap thead th", "els => els.map(e => e.textContent.trim())")
    assert heads[-3:] == ["Own", "Average", "Index"] and "Range" not in heads
    first = rows[0]
    row = page.locator(f"#sd-swap tr[data-user='{first['user']}']")
    own = row.locator("td.ss-cell.is-own")
    assert own.count() == 1
    assert own.inner_text() == fixed1(first['wins'][sw['order'].index(first['user'])])
    ring = own.evaluate("e => getComputedStyle(e).boxShadow")
    gold = page.evaluate("() => { const i = document.createElement('i'); i.style.color = 'var(--gold)'; document.body.append(i); const c = getComputedStyle(i).color; i.remove(); return c; }")
    assert gold in ring
    sign = "+" if first["index"] > 0 else "−" if first["index"] < 0 else ""
    assert [row.locator(f"td[data-col='{k}']").inner_text() for k in ("own", "avg", "index")] == [fixed1(first['own']), fixed1(first['avg']), f"{sign}{fixed1(abs(first['index']))}"]
    assert row.locator(".sd-rank").inner_text().split() == [ordinal(first["rank"]), "Hardest"]


def test_schedule_swap_colours(open_page):
    """1.6.4.1.4.1: blue or red beyond 0.25 wins from the row's own, deeper at 1 and at 2, unfilled within."""
    page = open_schedule(open_page, f"&season={current()}&view=swap")
    sw = schedule()["seasons"][current()]["swap"]
    for r in sw["rows"]:
        classes = page.eval_on_selector_all(f"#sd-swap tr[data-user='{r['user']}'] td.ss-cell", "els => els.map(e => e.className)")
        for j, (v, cls) in enumerate(zip(r["wins"], classes)):
            if sw["order"][j] == r["user"]:
                assert "is-own" in cls
                continue
            d = v - r["own"]
            step = 0 if abs(d) <= 0.25 else 3 if abs(d) >= 2 else 2 if abs(d) >= 1 else 1
            want = f"ss-{'b' if d > 0 else 'w'}{step}" if step else ""
            assert cls.split()[1:] == ([want] if want else []), f"{r['user']} column {j}: {v} against {r['own']}"


def test_sortable_columns(open_page):
    """1.6.4.1.5: Played sorts lowest first and the header shows it; a second press reverses."""
    page = open_schedule(open_page, f"&season={current()}")
    entry = schedule()["seasons"][current()]
    page.click("#sd-ranks button[data-sort='played']")
    want = [r["user"] for r in sorted(entry["ranks"], key=lambda r: (r["played"], r["rank"]))]
    assert row_users(page, "#sd-ranks") == want
    th = page.locator("#sd-ranks th[aria-sort]")
    assert th.count() == 1 and th.get_attribute("aria-sort") == "ascending" and "Played" in th.inner_text()
    page.click("#sd-ranks button[data-sort='played']")
    assert page.get_attribute("#sd-ranks th[aria-sort]", "aria-sort") == "descending"
    page.click("[data-sd-view='swap']")
    page.click("#sd-swap button[data-sort='index']")
    sw = entry["swap"]["rows"]
    assert row_users(page, "#sd-swap") == [r["user"] for r in sorted(sw, key=lambda r: (-r["index"], r["rank"]))]
    for key in ("rank", "own", "avg"):
        assert page.locator(f"#sd-swap button[data-sort='{key}']").count() == 1


def test_measures_explained(open_page):
    """1.6.4.1.6: above each table, what its cells hold and which end is the hardest schedule."""
    page = open_schedule(open_page, f"&season={current()}")
    lead = page.inner_text("#sd-lead")
    assert "opponent's rank by points" in lead and "lowest average is the hardest schedule" in lead
    assert page.locator("#sd-lead").bounding_box()["y"] < page.locator("#sd-ranks").bounding_box()["y"]
    page.click("[data-sd-view='swap']")
    lead = page.inner_text("#sd-lead")
    assert "weekly scores played against every Manager's schedule" in lead and "highest Index is the hardest schedule" in lead


def test_manager_column_pinned_on_phones(open_page):
    """1.6.4.1.7: below 700 px the table scrolls inside its box with the Manager column pinned; names on one line."""
    for query in (f"&season={current()}", f"&season={current()}&view=swap"):
        page = open_schedule(open_page, query, PHONE)
        assert page.evaluate("document.documentElement.scrollWidth") <= PHONE
        scroll = page.locator(".sd-scroll")
        assert scroll.evaluate("e => e.scrollWidth > e.clientWidth")
        name = page.locator(".sd-table tbody th.sd-mgr").first
        before = name.bounding_box()
        scroll.evaluate("e => { e.scrollLeft = 300; }")
        page.wait_for_timeout(100)
        after = name.bounding_box()
        assert abs(after["x"] - before["x"]) < 1
        heights = page.eval_on_selector_all(".sd-table tbody .sd-name", "els => els.map(e => e.getClientRects().length)")
        assert heights and all(h == 1 for h in heights)


def test_summary_columns_first_on_phones(open_page):
    """1.6.4.1.7.1: below 700 px, Manager, Rank and Season (Weekly Ranks) or Manager, Rank and Index (Swap)
    stand before the cells."""
    page = open_schedule(open_page, f"&season={current()}", PHONE)
    heads = page.eval_on_selector_all("#sd-ranks thead th", "els => els.map(e => e.className.includes('sw-wk') ? 'week' : e.textContent.trim().replace(/[▲▼]/g, '').trim())")
    assert heads[:4] == ["Manager", "Rank", "Season", "week"]
    page.click("[data-sd-view='swap']")
    heads = page.eval_on_selector_all("#sd-swap thead th", "els => els.map(e => e.className.includes('ss-sched') ? 'schedule' : e.textContent.trim().replace(/[▲▼]/g, '').trim())")
    assert heads[:4] == ["Manager", "Rank", "Index", "schedule"]


def test_names_in_manager_colours(open_page):
    """1.6.4.1.8: every Manager name in its text tone; no colour dots."""
    page = open_schedule(open_page, f"&season={current()}&view=swap")
    slots = colour_slots()
    rows = page.eval_on_selector_all("#sd-swap tbody .sd-name", "els => els.map(e => [e.dataset.manager, e.style.color])")
    heads = page.eval_on_selector_all("#sd-swap th.ss-sched", "els => els.map(e => [e.dataset.sched, e.querySelector('span').style.color])")
    for user, colour in rows + heads:
        assert colour == tone_var(slots.get(user)), user
    assert page.locator("#sd-page .who-dot, #sd-page [class*='dot']").count() == 0
