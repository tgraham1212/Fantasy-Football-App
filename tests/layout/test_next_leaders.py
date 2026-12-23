"""The leaders strip on every page (next-site 9.9.12 to 9.9.12.6; site/leaders.js).

The strip reads site/data/<league>/leaders.json (league-leaders 6.4.3.1). The built file turns between two lists
only while a week is under way, so every test serves it in that state (tests/layout/leaders_states.py) and takes
its expected names from the file it served; the before-kickoff test serves its own copy with the week not started. Passes are driven through the
Web Animations API (an animation's currentTime and finish()), so no test waits out a 40-second pass.
"""

from __future__ import annotations

import copy
import json

import pytest

from tests.layout.conftest import ENGINES
from tests.layout.controls import LEAGUE
from tests.layout.snapshot import site_data
from tests.layout.leaders_states import install_turning, route_turning, turning_leaders

WIDE = 1280
PAGES = ("index.html", "week.html", "season.html", "managers.html", "players.html", "history.html")
ANIM = "() => document.getAnimations().find((a) => a.effect && a.effect.target && a.effect.target.classList.contains('ld-run'))"


def leaders(league: str = LEAGUE) -> dict:
    """The leaders file as the tests serve it: the built one with the current week under way."""
    return turning_leaders(league)


def league_file(league: str = LEAGUE) -> dict:
    return json.loads((site_data() / f"{league}.json").read_text(encoding="utf-8"))


def open_strip(open_page, width: int = WIDE, path: str = "index.html", relay=None):
    page, relay = open_page(f"{path}?league={LEAGUE}", width, relay)
    install_turning(page)
    page.wait_for_selector(".ld-strip", timeout=15000)
    return page, relay


def strip_state(page) -> dict:
    return page.evaluate("""(anim) => {
      const a = (new Function('return ' + anim))()();
      const label = document.querySelector('.ld-label');
      return {
        label: label ? label.textContent.trim() : null,
        button: Boolean(label && label.tagName === 'BUTTON'),
        groups: [...document.querySelectorAll('.ld-grp')].map((g) => ({
          pos: g.dataset.pos, names: [...g.querySelectorAll('.ld-name')].map((n) => n.textContent),
          pts: [...g.querySelectorAll('.ld-pts')].map((n) => n.textContent) })),
        playState: a ? a.playState : null,
        time: a ? a.currentTime : null,
      };
    }""", ANIM)


def finish_pass(page):
    page.evaluate("(anim) => { const a = (new Function('return ' + anim))()(); a.play(); a.finish(); }", ANIM)
    page.wait_for_timeout(300)


def expected(rows: dict, positions: list[str]) -> list[dict]:
    return [{"pos": p, "names": [e["name"] for e in rows[p][:5]], "pts": [f"{e['pts']:.1f}" for e in rows[p][:5]]}
            for p in positions if rows.get(p)]


def week_rows(data: dict) -> dict:
    return data["weeks"][str(data["current_week"])]


# ---- 9.9.12 -----------------------------------------------------------------------------------------

def test_strip_on_every_page(open_page):
    """9.9.12: under the header on every page at 1000 px and wider, each position's leaders in order; none at 768."""
    data = leaders()
    assert data["positions"] == ["QB", "RB", "WR", "TE", "DEF"]
    for path in PAGES:
        page, _ = open_strip(open_page, WIDE, path)
        got = strip_state(page)
        want = expected(week_rows(data) if data["started"] else data["season_top"], data["positions"])
        assert [g["pos"] for g in got["groups"]] == [g["pos"] for g in want], path
        assert got["groups"] == want, path
        head = page.locator("#site-header").bounding_box()
        strip = page.locator(".ld-strip").bounding_box()
        main = page.locator("main").first.bounding_box()
        assert head["y"] + head["height"] <= strip["y"] + 1 and strip["y"] + strip["height"] <= main["y"] + 1, path
        assert 47 <= strip["height"] <= 52, (path, strip)
        page.close()
    page, _ = open_strip(open_page, 1000, "season.html")
    assert page.locator(".ld-strip").is_visible()
    page, _ = open_page(f"index.html?league={LEAGUE}", 768)
    page.wait_for_selector("body[data-ready]")
    page.wait_for_timeout(500)
    assert page.locator(".leaders").evaluate("e => e.getBoundingClientRect().height") == 0
    assert not page.locator(".ld-strip").count()


@pytest.mark.parametrize("engine", ENGINES, indirect=True)
def test_week_then_season(open_page, engine):
    """9.9.12.1: the week's list, then the season's, then the week's again, at 80 px a second (+/-10)."""
    data = leaders()
    page, _ = open_strip(open_page)
    first = strip_state(page)
    assert first["label"] == f"Week {data['current_week']} leaders"
    speed = page.evaluate("""async (anim) => {
      const a = (new Function('return ' + anim))()();
      const run = a.effect.target, x = () => new DOMMatrix(getComputedStyle(run).transform).m41;
      a.currentTime = 2000;
      await new Promise((r) => setTimeout(r, 50));
      const x0 = x(), t0 = performance.now();
      await new Promise((r) => setTimeout(r, 1000));
      return (x0 - x()) / ((performance.now() - t0) / 1000);
    }""", ANIM)
    assert 70 <= speed <= 90, speed
    finish_pass(page)
    season = strip_state(page)
    assert season["label"] == "Season leaders"
    assert season["groups"] == expected(data["season_top"], data["positions"])
    assert season["playState"] == "running" and season["time"] < 1000, "the season's pass starts from the beginning"
    finish_pass(page)
    assert strip_state(page)["label"] == first["label"]


def test_season_only_before_kickoff(open_page):
    """9.9.12.1.1: before the week's first kickoff the season's leaders show and the label never turns over."""
    data = copy.deepcopy(leaders())
    data["started"] = False
    page, _ = open_page(f"index.html?league={LEAGUE}", WIDE)
    page.route(f"**/data/{LEAGUE}/leaders.json", lambda route: route.fulfill(status=200, json=data))
    page.reload()
    page.wait_for_selector(".ld-strip", timeout=15000)
    got = strip_state(page)
    assert got["label"] == "Season leaders" and not got["button"]
    assert got["groups"] == expected(data["season_top"], data["positions"])
    finish_pass(page)
    after = strip_state(page)
    assert after["label"] == "Season leaders" and after["groups"] == got["groups"] and after["playState"] == "running"


def test_strip_stops_and_pauses(open_page):
    """9.9.12.2: still under the pointer and keyboard focus; a 48 px pause button held for the tab."""
    page, _ = open_strip(open_page)
    assert strip_state(page)["playState"] == "running"
    page.hover(".ld-win")
    page.wait_for_timeout(100)
    assert strip_state(page)["playState"] == "paused"
    page.mouse.move(5, 700)
    page.wait_for_timeout(100)
    assert strip_state(page)["playState"] == "running"
    page.focus(".ld-win")
    page.wait_for_timeout(100)
    assert strip_state(page)["playState"] == "paused"
    page.evaluate("document.activeElement.blur()")
    page.wait_for_timeout(100)
    assert strip_state(page)["playState"] == "running"
    button = page.locator(".ld-pause")
    size = button.bounding_box()
    assert size["width"] >= 48 and size["height"] >= 48, size
    assert button.get_attribute("aria-label") == "Pause the leaders strip"
    button.evaluate("e => e.click()")
    page.wait_for_timeout(100)
    assert strip_state(page)["playState"] == "paused"
    assert page.locator(".ld-pause").get_attribute("aria-pressed") == "true"
    page.goto(page.url.replace("index.html", "season.html"))
    page.wait_for_selector(".ld-strip", timeout=15000)
    page.wait_for_timeout(300)
    assert strip_state(page)["playState"] == "paused", "the pause holds on another page"
    assert page.locator(".ld-pause").get_attribute("aria-label") == "Play the leaders strip"
    page.locator(".ld-pause").evaluate("e => e.click()")
    page.wait_for_timeout(100)
    assert strip_state(page)["playState"] == "running"


def test_label_switches_the_list(open_page):
    """9.9.12.3: the label is a button that turns to the other list at once, from its start."""
    data = leaders()
    page, _ = open_strip(open_page)
    page.evaluate("(anim) => { (new Function('return ' + anim))()().currentTime = 9000; }", ANIM)
    label = page.locator("button.ld-label")
    assert "Show the season's leaders" in label.get_attribute("aria-label")
    label.click()
    page.wait_for_timeout(200)
    got = strip_state(page)
    assert got["label"] == "Season leaders" and got["groups"][0]["pos"] == "QB"
    assert got["groups"] == expected(data["season_top"], data["positions"])
    page.mouse.move(5, 700)
    page.evaluate("document.activeElement.blur()")
    page.wait_for_timeout(100)
    assert strip_state(page)["time"] < 2000, "the new list starts from the beginning"
    page.locator("button.ld-label").click()
    page.wait_for_timeout(200)
    assert strip_state(page)["label"] == f"Week {data['current_week']} leaders"


def test_still_under_reduced_motion(open_page):
    """9.9.12.4: with reduced motion nothing moves or turns; the list scrolls by hand; the label still switches."""
    page, _ = open_page(f"index.html?league={LEAGUE}", WIDE)
    route_turning(page)
    page.emulate_media(reduced_motion="reduce")
    page.reload()
    page.wait_for_selector(".ld-strip", timeout=15000)
    first = strip_state(page)
    assert first["playState"] is None, "no animation"
    page.wait_for_timeout(2500)
    again = strip_state(page)
    assert again["label"] == first["label"]
    win = page.evaluate("""() => { const w = document.querySelector('.ld-win'); w.scrollLeft = 200;
      return { overflow: getComputedStyle(w).overflowX, left: w.scrollLeft,
               transform: getComputedStyle(document.querySelector('.ld-run')).transform }; }""")
    assert win["overflow"] == "auto" and win["left"] > 0 and win["transform"] == "none", win
    page.locator("button.ld-label").click()
    page.wait_for_timeout(200)
    assert strip_state(page)["label"] == "Season leaders"
    assert page.locator(".ld-label-text").evaluate("e => getComputedStyle(e).animationName") == "none"


def test_where_a_leader_is(open_page):
    """9.9.12.5: a Manager-colour dot with the Manager's name, "on the bench" when not started; a hollow gold
    dot and "Free agent" for a Player on no roster."""
    data = leaders()
    names = {str(t["user_id"]): t["display_name"] for t in league_file()["teams"] if t.get("user_id")}
    page, _ = open_strip(open_page)
    seen = set()
    for which in ("week", "season"):
        rows = week_rows(data) if which == "week" else data["season_top"]
        got = page.evaluate("""() => [...document.querySelectorAll('.ld-lead')].map((e) => {
          const d = e.querySelector('.ld-dot'), cs = getComputedStyle(d);
          return { pid: e.dataset.pid, title: e.title, fa: d.classList.contains('is-fa'), bg: cs.backgroundColor, ring: cs.boxShadow };
        })""")
        want = [e for p in data["positions"] for e in rows.get(p, [])[:5]]
        assert [g["pid"] for g in got] == [e["pid"] for e in want]
        for g, e in zip(got, want):
            kind, uid = e["where"]
            seen.add(kind)
            if kind == "fa":
                assert g["fa"] and g["title"] == "Free agent" and g["ring"] != "none", g
            else:
                assert not g["fa"] and g["bg"] not in ("rgba(0, 0, 0, 0)", "transparent"), g
                assert g["title"] == (f"{names[uid]}, on the bench" if kind == "bench" else names[uid]), (g, e)
        finish_pass(page)
    assert seen == {"start", "bench", "fa"}, f"the built data shows every kind: {seen}"


@pytest.mark.parametrize("engine", ENGINES, indirect=True)
def test_strip_follows_live_updates(open_page, engine):
    """9.9.12.6: a live bundle with a new leader redraws the list without restarting the pass."""
    data = copy.deepcopy(leaders())
    rows = week_rows(data)
    new = {"pid": "9999999", "name": "Newly Leading", "team": "KC", "pts": 99.9, "where": ["fa", None]}
    rows["RB"] = [new] + rows["RB"][:4]
    page, relay = open_strip(open_page)
    page.evaluate("(anim) => { const a = (new Function('return ' + anim))()(); a.currentTime = 6000; a.id = 'before'; }", ANIM)
    before = strip_state(page)
    relay.live = {
        "generated_at": "2099-01-01T00:00:00+00:00",
        "games": {},
        "files": {f"{LEAGUE}.json": league_file(), f"{LEAGUE}/leaders.json": data},
    }
    page.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    page.wait_for_function("() => [...document.querySelectorAll('.ld-name')].some((n) => n.textContent === 'Newly Leading')", timeout=8000)
    after = strip_state(page)
    rb = next(g for g in after["groups"] if g["pos"] == "RB")
    assert rb["names"][0] == "Newly Leading" and rb["pts"][0] == "99.9"
    same = page.evaluate("(anim) => (new Function('return ' + anim))()().id", ANIM)
    assert same == "before", "the same pass carries on"
    assert after["time"] >= before["time"] and after["label"] == before["label"]
