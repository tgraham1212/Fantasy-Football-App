"""The method pages at /next/: How Good Are These Forecasts? (odds-calibration 7.9.3 to 7.9.3.5) and How Pick
Values Work (pick-values-page 8.3.6 to 8.3.6.4); next-gaps.

Both pages draw a file as it is served (data/calibration.json with each league file, data/pick-values.json);
the expected values are worked out here from the same files. A chart is one tab stop whose marks carry their
value in data-tip; "Show the numbers" opens the chart's table.
"""

from __future__ import annotations

import json

import pytest

from tests.layout.controls import LEAGUE, SITE_DATA, fixed1

WIDE = 1280
PHONES = (360, 390, 414, 440)
POSITIONS = ["QB", "RB", "WR", "TE", "K", "DEF"]


def read(name: str) -> dict:
    return json.loads((SITE_DATA / name).read_text(encoding="utf-8"))


def signed(v: float, digits: int = 2) -> str:
    """As the pages write a signed value: a true minus sign, no sign on zero."""
    s = f"{abs(v):.{digits}f}"
    if float(s) == 0:
        return s
    return f"+{s}" if v > 0 else f"−{s}"


def open_method(open_page, path: str, width: int = WIDE, index_edit=None):
    page, _ = open_page(f"next/{path}{'&' if '?' in path else '?'}league={LEAGUE}", width)
    if index_edit:
        body = read("index.json")
        index_edit(body)
        page.route("**/data/index.json*", lambda route: route.fulfill(status=200, json=body))
        page.reload()
    page.wait_for_selector("body[data-method-ready]", state="attached")
    return page


def table_rows(page, selector: str) -> list[list[str]]:
    return page.eval_on_selector_all(f"{selector} tbody tr",
                                     "rows => rows.map(r => [...r.children].map(c => c.textContent.trim().replace(/\\s+/g, ' ')))")


def mark_tip(page, chart: str, key: str = "ArrowRight", presses: int = 0) -> tuple[str, str]:
    """Focus a chart, step through it, and return (the tip shown, the mark's own data-tip)."""
    page.focus(f"{chart} svg.mt-svg")
    for _ in range(presses):
        page.keyboard.press(key)
    tip = page.inner_text(f"{chart} .mt-tip")
    on = page.get_attribute(f"{chart} [data-tip].is-on", "data-tip")
    return tip, on


# -- How Good Are These Forecasts? ------------------------------------------------------------------------


def test_calibration_page_figures(open_page):
    """7.9.3: the redesign's header, the season outcome chart with its counts, coverage, skill, lineup gap,
    report date, seasons covered, residual scale and caveats."""
    report = read("calibration.json")
    page = open_method(open_page, "calibration.html")
    assert page.inner_text("h1") == "How Good Are These Forecasts?"
    assert page.locator("#site-header a.brand").count() == 1
    assert page.locator("#tab-bar a").count() >= 5

    years = sorted(int(s["season"]) for s in report["seasons"])
    meta = page.inner_text("#mt-meta")
    assert f"{len(report['seasons'])} league-seasons" in meta and f"{years[0]}–{years[-1]}" in meta
    assert ("no residual scaling" if report["residual_scale"] == 1 else f"residual scale {report['residual_scale']}") in meta
    assert "Report computed Nov 15, 2026" in meta

    dots = sum(1 for k in report["leagues"] for b in report["leagues"][k]["season"]["playoffs"]["bins"] if b["count"] > 0)
    assert page.locator("#mt-rel circle.mt-pt").count() == dots

    skill = table_rows(page, "#mt-season-table")
    assert skill[0][0] == "All seasons" and skill[0][-1] == signed(report["overall"]["season"]["playoffs"]["skill"], 3)
    cover = table_rows(page, "#mt-coverage")
    assert cover[1][:3] == ["80% range", "80%", f"{report['overall']['score']['coverage']['80'] * 100:.1f}%"]
    gap = table_rows(page, "#mt-lineup")
    assert len(gap) == len(report["leagues"]) + 1
    assert gap[-1][-1] == signed(report["overall"]["lineup"]["actual_gap"], 1)
    assert page.eval_on_selector_all("#mt-caveat-list li", "els => els.map(e => e.textContent.trim())") == report["caveats"]


def test_calibration_explains_the_model(open_page):
    """7.9.3.1: how the Forecasts are made, with the dynasty replacement level at each position and the switches."""
    league = read(f"{LEAGUE}.json")
    page = open_method(open_page, "calibration.html")
    how = page.inner_text("#mt-how")
    assert "How the Forecasts Are Made" in how and "Projections." in how and "Roster drift." in how
    rep = league["replacement"]
    rows = table_rows(page, f'[data-replacement="{LEAGUE}"]')
    assert rows[0] == [f"Week {rep['week']} (Sleeper Projections)"] + [fixed1(rep["levels"][p]) if rep["levels"].get(p) is not None else "–" for p in POSITIONS]
    meta = page.inner_text("#mt-meta")
    assert f"replacement floor on (best {rep['top_n']} free agents)" in meta
    assert "roster drift on" in meta
    assert f"the best {rep['top_n']} free agents at each position" in how


def test_calibration_charts(open_page):
    """7.9.3.2: each chart has a legend, its value on hover and keyboard focus, and a table of its numbers."""
    report = read("calibration.json")
    page = open_method(open_page, "calibration.html")
    for chart in ("#mt-rel", "#mt-pit"):
        assert page.locator(f"{chart} .mt-legend li").count() >= 2
    legend = page.eval_on_selector_all("#mt-rel .mt-legend li", "els => els.map(e => e.textContent.trim())")
    assert legend[-1] == "Perfect calibration"

    # hover
    page.hover("#mt-rel circle.mt-pt >> nth=2")
    assert page.is_visible("#mt-rel .mt-tip")
    assert page.inner_text("#mt-rel .mt-tip") == page.get_attribute("#mt-rel circle.mt-pt >> nth=2", "data-tip")
    # keyboard: focus shows the first mark, an arrow moves on, End goes to the last
    tip, on = mark_tip(page, "#mt-rel")
    assert tip == on == page.get_attribute("#mt-rel circle.mt-pt >> nth=0", "data-tip")
    tip, on = mark_tip(page, "#mt-rel", presses=1)
    assert tip == on == page.get_attribute("#mt-rel circle.mt-pt >> nth=1", "data-tip")
    page.keyboard.press("End")
    assert page.inner_text("#mt-rel .mt-tip") == page.get_attribute("#mt-rel circle.mt-pt >> nth=-1", "data-tip")
    assert page.inner_text("#mt-rel [data-said]") == page.inner_text("#mt-rel .mt-tip")
    page.keyboard.press("Escape")
    assert not page.is_visible("#mt-rel .mt-tip")

    # the table view: one row per bin with cases, its Forecast, how often it happened and the count
    page.click('#mt-rel details[data-numbers] > summary')
    rows = table_rows(page, "#mt-rel")
    want = [[name, f"{round(b['lo'] * 100)}–{round(b['hi'] * 100)}%", f"{b['predicted'] * 100:.0f}%", f"{b['observed'] * 100:.0f}%", str(b["count"])]
            for k, name in ((k, next(l["name"] for l in read("index.json")["leagues"] if l["key"] == k)) for k in report["leagues"])
            for b in report["leagues"][k]["season"]["playoffs"]["bins"] if b["count"] > 0]
    assert rows == want

    # the outcome switch redraws the chart and the season table
    page.click('button[data-outcome="title"]')
    assert page.get_attribute('button[data-outcome="title"]', "aria-pressed") == "true"
    assert page.inner_text("#mt-rel-title") == "Win championship: Forecast against how often it happened"
    assert "outcome=title" in page.url
    assert table_rows(page, "#mt-season-table")[0][-1] == signed(report["overall"]["season"]["title"]["skill"], 3)

    pit = report["overall"]["score"]["pit_histogram"]
    assert page.locator("#mt-pit rect.mt-bar").count() == len(pit)
    page.click('#mt-pit details[data-numbers] > summary')
    assert [r[1] for r in table_rows(page, "#mt-pit")] == [f"{n:,}" for n in pit]


def test_calibration_not_run(open_page):
    """7.9.3.3: without a report the page says calibration has not been run, and shows no chart."""
    page = open_method(open_page, "calibration.html", index_edit=lambda body: body.pop("calibration", None))
    assert page.inner_text("#mt-not-run h2") == "Calibration has not been run yet"
    assert page.locator("svg.mt-svg").count() == 0


def test_calibration_linked(open_page):
    """7.9.3.5: Season, below its standings, and Home, below its movement chart, link to the page."""
    page, _ = open_page(f"next/season.html?league={LEAGUE}", WIDE)
    link = page.locator("#sn-standings a.method-link")
    link.wait_for()
    assert link.inner_text() == "How good are these Forecasts?"
    link.click()
    page.wait_for_selector("body[data-method-ready]", state="attached")
    assert "/next/calibration.html" in page.url and f"league={LEAGUE}" in page.url

    page, _ = open_page(f"next/index.html?league={LEAGUE}", WIDE)
    link = page.locator("#home-movement a.method-link")
    link.wait_for()
    assert link.get_attribute("href").startswith("calibration.html")


# -- How Pick Values Work ---------------------------------------------------------------------------------


def test_pick_values_page(open_page):
    """8.3.6: the redesign's header, the nine-group table, three charts, the method and the credits."""
    model = read("pick-values.json")
    page = open_method(open_page, "pick-values.html")
    assert page.inner_text("h1") == "How Pick Values Work"
    assert page.locator("#site-header a.brand").count() == 1
    rows = table_rows(page, "#pv-groups")
    assert len(rows) == 9
    g = model["groups"]["1-Early"]
    assert rows[0] == ["1st Early", "1.01–1.04", signed(g["measured"]), f"{signed(g['range'][0])} to {signed(g['range'][1])}",
                       f"{g['picks']} / {g['seasons'][-1]['picks']}", signed(g["value"])]
    assert page.locator("svg.mt-svg").count() == 3
    assert page.inner_text("#pv-method h2") == "How the Values Are Made"
    assert page.locator("#pv-method ol li").count() == 5
    hrefs = page.eval_on_selector_all("#pv-method a[href]", "els => els.map(e => e.href)")
    assert any("dynastyleaguefootball.com" in h for h in hrefs) and any("mizelle.net" in h for h in hrefs)
    assert "Dynasty League Football" in page.inner_text("#pv-credit") and "mizelle.net" in page.inner_text("#pv-credit")


def test_pick_value_charts(open_page):
    """8.3.6.1: legends, value on hover and focus, and table views; the slot table lists each slot's mean WAR."""
    model = read("pick-values.json")
    page = open_method(open_page, "pick-values.html")
    for chart in ("#pv-total", "#pv-each", "#pv-slot"):
        assert page.locator(f"{chart} .mt-legend li").count() >= 2
        tip, on = mark_tip(page, chart)
        assert tip and tip == on
    page.hover("#pv-slot rect.mt-bar >> nth=0")
    assert page.inner_text("#pv-slot .mt-tip").startswith("Pick 1.01, through 3 seasons:")

    page.click('#pv-slot details[data-numbers] > summary')
    rows = table_rows(page, "#pv-slot")
    assert [r[0] for r in rows] == [s["label"] for s in model["slots"]]
    assert [r[1] for r in rows] == [signed(s["total3"]) for s in model["slots"]]
    assert [r[3] for r in rows] == [signed(s["total8"]) for s in model["slots"]]

    # the round switch redraws the total chart for that round
    page.click('button[data-round="2"]')
    assert page.inner_text("#pv-total-title") == "2nd round: total WAR by seasons since the draft"
    assert page.eval_on_selector_all("#pv-total .mt-legend li", "els => els.map(e => e.textContent.trim())") == ["2nd Early", "2nd Middle", "2nd Late"]
    assert "round=2" in page.url


def test_pick_values_not_built(open_page):
    """8.3.6.3: without a pick values file the page says they have not been built, and shows no chart."""
    page = open_method(open_page, "pick-values.html", index_edit=lambda body: body.pop("pick_values", None))
    assert page.inner_text("#pv-not-built h2") == "Pick values have not been built yet"
    assert page.locator("svg.mt-svg").count() == 0


@pytest.mark.parametrize("path", ["trades-scored.html", "drafts-graded.html"])
def test_pick_values_linked(open_page, path):
    """8.3.6.4: How Trades Are Scored and How Drafts Are Graded open the redesign's page, not the classic one."""
    page, _ = open_page(f"next/{path}?league={LEAGUE}", WIDE)
    link = page.locator("a", has_text="How Pick Values Work").first
    assert link.get_attribute("href") == "pick-values.html"
    link.click()
    page.wait_for_selector("body[data-method-ready]", state="attached")
    assert "/next/pick-values.html" in page.url


# -- both pages on phones ----------------------------------------------------------------------------------


@pytest.mark.parametrize("width", PHONES)
def test_method_pages_on_phones(open_page, width):
    """7.9.3.4, 8.3.6.2: no sideways page scroll; wide tables scroll inside their own box; charts fit."""
    for path in ("calibration.html", "pick-values.html"):
        page = open_method(open_page, path, width)
        assert page.evaluate("document.documentElement.scrollWidth") <= width, path
        boxes = page.evaluate("""() => [...document.querySelectorAll('.mt-scroll')].map(b => ({
            over: b.scrollWidth > b.clientWidth + 1, scrolls: getComputedStyle(b).overflowX,
            right: b.getBoundingClientRect().right }))""")
        assert boxes and all(b["right"] <= width + 0.5 for b in boxes), path
        assert all(b["scrolls"] == "auto" for b in boxes if b["over"]), path
        charts = page.evaluate("() => [...document.querySelectorAll('svg.mt-svg')].map(s => s.getBoundingClientRect().right)")
        assert charts and all(r <= width + 0.5 for r in charts), path
        if path == "pick-values.html" and width == 390:
            group = page.evaluate("() => { const b = document.querySelector('#pv-groups .mt-scroll'); return b.scrollWidth > b.clientWidth; }")
            assert group, "the group table scrolls inside its own box at 390 px"
        page.close()
