"""Preseason Grades (season-page 1.6.7.1 to 1.6.7.1.7, board R17-PreseasonGrades; next-gaps).

The page draws data/<league>/preseason.json as it is served; expected values are worked out here from the same
file. 2025 is a finished season in both leagues; the latest season is still being played.
"""

from __future__ import annotations

import json

from tests.layout.controls import LEAGUE
from tests.layout.snapshot import site_data
from tests.layout.test_next_schedule import colour_slots, ordinal, tone_var

WIDE = 1280
PHONE = 390
DONE = "2025"


def preseason(league: str = LEAGUE) -> dict:
    return json.loads((site_data() / league / "preseason.json").read_text(encoding="utf-8"))


def names(league: str = LEAGUE) -> dict[str, str]:
    teams = json.loads((site_data() / f"{league}.json").read_text(encoding="utf-8"))["teams"]
    out = {k: v["name"] for k, v in preseason(league)["managers"].items()}
    out.update({str(t["user_id"]): t["display_name"] for t in teams})
    return out


def pct(p: float) -> str:
    from decimal import ROUND_HALF_UP, Decimal
    return f"{Decimal(str(p * 100)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)}%"     # as the page's Math.round


def by_title(season: dict) -> list[dict]:
    return sorted(season["teams"], key=lambda t: -t["title"])


def open_preseason(open_page, query: str = f"&season={DONE}", width: int = WIDE, league: str = LEAGUE):
    page, _ = open_page(f"preseason.html?league={league}{query}", width)
    page.wait_for_function("document.body.dataset.preseasonReady === '1'")
    return page


def table_users(page) -> list[str]:
    return page.eval_on_selector_all("#pg-table tbody tr", "els => els.map(e => e.dataset.user)")


def test_page_shows_a_season(open_page):
    """1.6.7.1: the season's heading over a table of one row per team."""
    page = open_preseason(open_page)
    assert page.inner_text("#sd-title") == f"{DONE} Preseason Grades"
    assert page.locator("#pg-table tbody tr").count() == len(preseason()["seasons"][DONE]["teams"]) == 12


def test_season_links(open_page):
    """1.6.7.1.1: every season with a preseason Forecast as a link, the latest shown on opening."""
    page = open_preseason(open_page, "")
    years = page.eval_on_selector_all(".sd-years a.sd-year", "els => els.map(e => e.textContent.trim())")
    assert years == sorted(preseason()["seasons"])
    latest = str(preseason()["latest"])
    assert page.inner_text(".sd-year[aria-current='page']") == latest
    assert page.inner_text("#sd-title").startswith(latest)


def test_address_names_the_season(open_page):
    """1.6.7.1.2: picking a season puts it in the address, and the address opens it."""
    page = open_preseason(open_page, "")
    page.click(".sd-year:text-is('2023')")
    page.wait_for_function("document.body.dataset.preseasonReady === '1' && document.getElementById('sd-title').textContent.startsWith('2023')")
    assert "season=2023" in page.url
    page.reload()
    page.wait_for_function("document.body.dataset.preseasonReady === '1'")
    assert page.inner_text("#sd-title") == "2023 Preseason Grades"


def test_table_columns_and_order(open_page):
    """1.6.7.1.3: the columns in order, rows by title share, highest first (Sean, then Cory, in 2025)."""
    page = open_preseason(open_page)
    heads = page.eval_on_selector_all("#pg-table thead th", "els => els.map(e => e.querySelector('.sd-sort span').textContent.trim())")
    assert heads == ["Grade", "Manager", "Title", "Playoffs", "Last Place", "Forecast Record", "Points a Week", "Wins Saved", "Finish"]
    season = preseason()["seasons"][DONE]
    order = by_title(season)
    assert table_users(page) == [t["user"] for t in order]
    shown = [names()[t["user"]] for t in order[:2]]
    assert page.eval_on_selector_all("#pg-table tbody .sd-name", "els => els.slice(0, 2).map(e => e.textContent)") == shown
    first = page.locator("#pg-table tbody tr").first
    assert first.locator("td[data-col='title']").inner_text().strip() == pct(order[0]["title"])
    assert first.locator("td[data-col='record']").inner_text() == f"{order[0]['wins']:.1f}–{order[0]['losses']:.1f}"


def test_share_bars(open_page):
    """1.6.7.1.3.1: each share as a percentage and a bar filling that share of its track (+/-2%)."""
    page = open_preseason(open_page)
    for t in preseason()["seasons"][DONE]["teams"]:
        for col in ("title", "playoffs", "last"):
            cell = page.locator(f"#pg-table tr[data-user='{t['user']}'] td[data-col='{col}']")
            assert cell.locator(".pg-share > span").first.inner_text() == pct(t[col])
            fill = cell.locator(".pg-fill").bounding_box()["width"]
            track = cell.locator(".pg-track").bounding_box()["width"]
            assert abs(fill / track - t[col]) <= 0.02, f"{t['user']} {col}"


def test_table_sorting(open_page):
    """1.6.7.1.3.2: every header sorts; Finish puts the champion first."""
    page = open_preseason(open_page)
    season = preseason()["seasons"][DONE]
    page.click("button[data-sort='finish']")
    order = sorted(season["teams"], key=lambda t: (t["finish"] is None, t["finish"] or 0))
    assert table_users(page)[:2] == [t["user"] for t in order[:2]]
    assert page.get_attribute("#pg-table th[aria-sort]", "data-col") == "finish"
    assert page.get_attribute("#pg-table th[aria-sort]", "aria-sort") == "ascending"
    page.click("button[data-sort='finish']")
    assert page.get_attribute("#pg-table th[aria-sort]", "aria-sort") == "descending"
    assert page.locator("#pg-table thead button.sd-sort").count() == 9
    page.click("button[data-sort='ppg']")
    assert table_users(page)[0] == max(season["teams"], key=lambda t: t["ppg"])["user"]


def test_draft_strength_column(open_page):
    """1.6.7.1.3.3: redraft adds Draft Strength after Points a Week, as ordinals; dynasty has none."""
    page = open_preseason(open_page, league="redraft")
    heads = page.eval_on_selector_all("#pg-table thead th", "els => els.map(e => e.dataset.col)")
    assert heads.index("strength") == heads.index("ppg") + 1
    season = preseason("redraft")["seasons"][DONE]
    for t in season["teams"]:
        cell = page.inner_text(f"#pg-table tr[data-user='{t['user']}'] td[data-col='strength']")
        assert cell == (ordinal(t["draft_strength"]) if t["draft_strength"] is not None else "–")
    page = open_preseason(open_page)
    assert page.locator("#pg-table th[data-col='strength']").count() == 0


def test_finish_column(open_page):
    """1.6.7.1.3.4: ordinals, gold, silver and bronze for 1st to 3rd; blank while the season is played."""
    page = open_preseason(open_page)
    season = preseason()["seasons"][DONE]
    champ = next(t for t in season["teams"] if t["finish"] == 1)
    cell = page.locator(f"#pg-table tr[data-user='{champ['user']}'] td[data-col='finish'] .pg-medal")
    assert cell.inner_text() == "1st"
    gold = page.evaluate("() => { const i = document.createElement('i'); i.style.color = 'var(--gold)'; document.body.append(i); const c = getComputedStyle(i).color; i.remove(); return c; }")
    assert cell.evaluate("e => getComputedStyle(e).backgroundColor") == gold
    assert page.locator("#pg-table .pg-medal.is-2").count() == 1 and page.locator("#pg-table .pg-medal.is-3").count() == 1
    latest = str(preseason()["latest"])
    if not preseason()["seasons"][latest]["final"]:
        page = open_preseason(open_page, f"&season={latest}")
        assert set(page.eval_on_selector_all("#pg-table td[data-col='finish']", "els => els.map(e => e.textContent.trim())")) == {""}


def test_grade_explained(open_page):
    """1.6.7.1.4: a grade shows its band on hover and keyboard focus; no key under the table."""
    page = open_preseason(open_page)
    season = preseason()["seasons"][DONE]
    team = next(t for t in season["teams"] if t["grade"] == "A")
    button = page.locator(f"#pg-table tr[data-user='{team['user']}'] .pg-grade button")
    tip = page.locator(f"#{button.get_attribute('aria-describedby')}")
    assert not tip.is_visible()
    button.hover()
    assert tip.is_visible()
    assert tip.inner_text() == "A is a Title Contender, a title share of 15% or more."
    page.mouse.move(0, 0)
    button.focus()
    assert tip.is_visible()
    plus = next(t for t in season["teams"] if len(t["grade"]) == 2)
    text = page.locator(f"#pg-table tr[data-user='{plus['user']}'] .pg-grade .tx-tip").text_content()
    assert "plus or minus" in text
    assert page.locator("#sd-page :text('What the Grades Mean')").count() == 0


def test_season_in_progress(open_page):
    """1.6.7.1.5: a season still being played says Finish fills in when it ends, linking to its Season page."""
    latest = str(preseason()["latest"])
    if preseason()["seasons"][latest]["final"]:
        return
    page = open_preseason(open_page, "")
    lead = page.inner_text("#sd-lead")
    assert "Finish fills in when the season ends" in lead
    href = page.get_attribute("#pg-season-link", "href")
    assert href.startswith("season.html?") and f"season={latest}" in href and f"league={LEAGUE}" in href
    page = open_preseason(open_page)
    assert page.locator("#pg-season-link").count() == 0


def test_phone_list(open_page):
    """1.6.7.1.6: below 700 px a list row per team (grade, Manager, finish, shares, record, points a week),
    ordered by a Sort control at least 48 px tall."""
    page = open_preseason(open_page, width=PHONE)
    assert not page.locator("#pg-table").is_visible()
    rows = page.locator("#pg-list li.pg-row")
    season = preseason()["seasons"][DONE]
    assert rows.count() == len(season["teams"])
    first = by_title(season)[0]
    row = rows.first
    assert row.get_attribute("data-user") == first["user"]
    text = row.inner_text()
    assert first["grade"] in text and ordinal(first["finish"]) in text
    assert f"Title {pct(first['title'])}" in text and f"Playoffs {pct(first['playoffs'])}" in text
    assert f"Forecast {first['wins']:.1f}–{first['losses']:.1f}" in text and f"{first['ppg']:.1f} a week" in text
    assert page.locator("#pg-sort").bounding_box()["height"] >= 48
    page.select_option("#pg-sort", "finish")
    page.wait_for_function("(u) => document.querySelector('#pg-list li').dataset.user !== u", arg=first["user"])
    champ = next(t for t in season["teams"] if t["finish"] == 1)
    assert page.get_attribute("#pg-list li.pg-row >> nth=0", "data-user") == champ["user"]
    assert page.evaluate("document.documentElement.scrollWidth") <= PHONE


def test_names_in_manager_colours(open_page):
    """1.6.7.1.7: every Manager name in its text tone; no colour dots."""
    page = open_preseason(open_page)
    slots = colour_slots()
    for user, colour in page.eval_on_selector_all("#pg-table .sd-name", "els => els.map(e => [e.dataset.manager, e.style.color])"):
        assert colour == tone_var(slots.get(user)), user
    assert page.locator("#sd-page .who-dot, #sd-page [class*='dot']").count() == 0
