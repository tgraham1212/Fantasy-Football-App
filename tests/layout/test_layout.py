"""Browser layout check: every page at phone, tablet and desktop widths, every control through its
states. See controls.py for the registry and what a control's declared effect allows."""

from __future__ import annotations

import pytest

from tests.layout.conftest import OTHER_ENGINE_WIDTHS, PHONE_WIDTHS, WIDE_FONT, WIDTHS, engine_cases
from tests.layout.controls import CONTROL_QUERY, CONTROLS, INSIDE, LANDMARKS, NEXT_VIEWS, VIEWS, Control

TOLERANCE = 0.5

BOXES_JS = """(sels) => {
  const out = {};
  for (const s of sels) {
    document.querySelectorAll(s).forEach((e, i) => {
      const r = e.getBoundingClientRect();
      if (!r.width && !r.height) return;
      out[`${s} #${i}`] = [r.left + scrollX, r.top + scrollY, r.width, r.height];
    });
  }
  return out;
}"""

FLAGS_JS = """([sels, regions, grow]) => {
  const out = {};
  for (const s of sels) {
    document.querySelectorAll(s).forEach((e, i) => {
      out[`${s} #${i}`] = {
        region: regions.some((r) => e.closest(r)),
        grow: grow.some((g) => e.matches(g)),
      };
    });
  }
  return out;
}"""

OVERFLOW_JS = """(inside) => {
  const problems = [];
  const sw = document.documentElement.scrollWidth;
  if (sw > innerWidth + 0.5) problems.push(`page scrolls sideways (${sw}px wide in ${innerWidth}px)`);
  for (const s of inside) {
    for (const e of document.querySelectorAll(s)) {
      const r = e.getBoundingClientRect();
      if (!r.width) continue;
      if (r.left < -0.5 || r.right > innerWidth + 0.5) problems.push(`${s} spans ${Math.round(r.left)}..${Math.round(r.right)} outside 0..${innerWidth}`);
    }
  }
  return problems;
}"""


def open_view(open_page, view_name: str, width: int):
    view = VIEWS[view_name]
    page, relay = open_page(view.path, width, phase=view.phase)
    if view.setup:
        view.setup(page)
    return page, relay, {"setup": view.setup or (lambda p: None)}


def control_box(page, control: Control):
    """The control's box in page coordinates (independent of scrolling), or None when hidden."""
    return page.evaluate("""(sel) => {
      const e = document.querySelector(sel);
      if (!e || !e.getClientRects().length) return null;
      const r = e.getBoundingClientRect();
      return { x: r.left + scrollX, y: r.top + scrollY, width: r.width, height: r.height };
    }""", control.selector)


def threshold(page, control: Control):
    """Document y at or under which elements may move (the declared `below`)."""
    if not control.below:
        return None
    sel = control.selector if control.below == "self" else control.below
    return page.eval_on_selector(sel, "e => e.getBoundingClientRect().bottom + scrollY")


def moved(control: Control, before: dict, after: dict, flags: dict, limit) -> list[str]:
    problems = []
    for key, (x, y, w, h) in before.items():
        if key not in after or flags.get(key, {}).get("region"):
            continue
        if limit is not None and y >= limit - TOLERANCE:
            continue
        ax, ay, aw, ah = after[key]
        deltas = {"x": ax - x, "y": ay - y, "width": aw - w, "height": ah - h}
        if flags.get(key, {}).get("grow"):
            deltas.pop("height")
        bad = {k: round(v, 1) for k, v in deltas.items() if abs(v) > TOLERANCE}
        if bad:
            problems.append(f"{key} changed {bad}")
    return problems


CASES = [(e, c, w) for c in CONTROLS if c.states for e, w in engine_cases()]


@pytest.mark.parametrize("engine,control,width", CASES, ids=[f"{e}-{c.name}-{w}" for e, c, w in CASES], indirect=["engine"])
def test_control_keeps_the_layout(open_page, engine, control: Control, width: int):
    page, relay, ctx = open_view(open_page, control.view, width)
    problems = [f"on load: {p}" for p in page.evaluate(OVERFLOW_JS, list(INSIDE))]
    for state in control.states:
        before = page.evaluate(BOXES_JS, list(LANDMARKS))
        own = control_box(page, control)
        limit = threshold(page, control)
        state.act(page, relay, ctx)
        after = page.evaluate(BOXES_JS, list(LANDMARKS))
        flags = page.evaluate(FLAGS_JS, [list(LANDMARKS), list(control.regions), list(control.grow)])
        found = moved(control, before, after, flags, limit)
        new_own = control_box(page, control)
        if own and new_own and not control.self_moves:
            d = {k: round(new_own[k] - own[k], 1) for k in ("x", "y", "width", "height") if abs(new_own[k] - own[k]) > TOLERANCE}
            if d:
                found.append(f"the control itself changed {d}")
        found += page.evaluate(OVERFLOW_JS, list(INSIDE))
        problems += [f"{state.name}: {p}" for p in found]
    assert not problems, f"{control.name} at {width}px:\n  " + "\n  ".join(problems)


COVERAGE_VIEWS = NEXT_VIEWS


@pytest.mark.parametrize("view", COVERAGE_VIEWS)
def test_every_control_is_listed(open_page, view):
    page, relay, ctx = open_view(open_page, view, 1280)
    if view == "next-home":  # bring up the version note so its button is checked too
        from tests.layout.controls import new_version
        new_version(page, relay, ctx)
        assert page.locator("#version-note").is_visible(), "the new version note did not appear"
    selectors = [c.selector for c in CONTROLS]
    unlisted = page.evaluate(
        """([query, selectors]) => [...document.querySelectorAll(query)]
             .filter((e) => e.getClientRects().length && getComputedStyle(e).visibility !== 'hidden')
             .filter((e) => !selectors.some((s) => e.matches(s)))
             .map((e) => e.outerHTML.slice(0, 120))""",
        [CONTROL_QUERY, selectors],
    )
    assert not unlisted, f"controls on {view} missing from tests/layout/controls.py:\n  " + "\n  ".join(unlisted)


def _title(page) -> str:
    return page.locator("#week-title").inner_text().strip()


def test_data_swap_keeps_the_visitors_place(open_page):
    """5.3.3: newer deployed data redraws the open game in place: the address, the game view and the
    scroll position stay, and the page shows the new data (here, a changed league name)."""
    import json
    from tests.layout.controls import _trigger_check
    page, relay, ctx = open_view(open_page, "next-week-game", 1280)
    url = page.url
    page.mouse.wheel(0, 400)
    page.wait_for_timeout(300)
    y = page.evaluate("scrollY")

    def handle(route):
        body = json.loads(route.fetch().text())
        body["last_refresh"] = "2099-01-01T00:00:00+00:00"
        for league in body["leagues"]:
            league["name"] = "Swapped League"
        route.fulfill(status=200, json=body)
    page.route("**/data/index.json", handle)
    _trigger_check(page)
    assert page.locator("a.brand").inner_text() == "Swapped League", "the new data was not swapped in"
    assert page.url == url and page.evaluate("document.body.dataset.view") == "game"
    assert abs(page.evaluate("scrollY") - y) <= 2, "the scroll position is kept"


def test_live_bundle_swap_keeps_the_visitors_place(open_page):
    """5.3.4: a newer live bundle is laid over the deployed files and the open week redraws in place."""
    from tests.layout.controls import FINAL_WEEK, LEAGUE, _trigger_check, live_bundle
    from tests.layout.snapshot import site_data
    page, relay, ctx = open_view(open_page, "next-week-final", 1280)
    url = page.url
    relay.live = live_bundle(site_data(), LEAGUE, FINAL_WEEK, "Week 10 (live)")
    _trigger_check(page)
    assert _title(page) == "Week 10 (live)", "the page shows the bundle's copy"
    assert page.url == url


def test_older_bundle_and_relay_down_are_ignored(open_page):
    """5.3.4.1, 11.1.1: a bundle older than the deployed files is ignored, and the page keeps what it shows
    when the relay cannot be reached."""
    from tests.layout.controls import FINAL_WEEK, LEAGUE, _trigger_check, live_bundle
    from tests.layout.snapshot import site_data
    page, relay, ctx = open_view(open_page, "next-week-final", 1280)
    shown = _title(page)
    relay.live = live_bundle(site_data(), LEAGUE, FINAL_WEEK, "Week 10 (old)", generated_at="2000-01-01T00:00:00+00:00")
    _trigger_check(page)
    assert _title(page) == shown, "a bundle older than the deployed data is ignored"
    relay.live = "abort"
    _trigger_check(page)
    assert _title(page) == shown and page.locator(".game-card").count() > 0


WIDE_FONT = "* { font-family: Verdana, 'DejaVu Sans', sans-serif !important; }"


@pytest.mark.parametrize("engine", ["chromium", "webkit", "firefox"], indirect=True)
@pytest.mark.parametrize("view", COVERAGE_VIEWS)
def test_wide_fonts_do_not_scroll_sideways(open_page, engine, view):
    """Fonts differ between machines (Linux draws wider text than Windows), so a phone layout
    that only just fits on one machine scrolls sideways on another. Check with a wide font."""
    page, relay, ctx = open_view(open_page, view, 360)
    page.add_style_tag(content=WIDE_FONT)
    page.wait_for_timeout(300)
    problems = page.evaluate(OVERFLOW_JS, list(INSIDE))
    assert not problems, f"{view} at 360px with a wide font:\n  " + "\n  ".join(problems)
