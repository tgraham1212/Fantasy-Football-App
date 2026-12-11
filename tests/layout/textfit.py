"""The text fit check (players-page 3.8.13, 3.8.13.1, 3.8.13.2; next-players-a design.md, decision 6).

``measure(page)`` reads the drawn rectangles of every piece of visible text under a root (a DOM Range over
each element's own text nodes, so the text itself is measured, not its element's box; an SVG ``text`` by
its box) and returns three lists of findings:

- ``inside``: text that reaches past its card (the nearest ``[data-card]``, else the root), past a scroll
  box it sits in, or past the window's width;
- ``overlap``: two texts of different elements that share more than the tolerance in both directions;
- ``cut``: text hidden by an ancestor that clips, an ellipsis, or a line clamp.

Each finding is a sentence naming the text, where it is and by how many pixels, so a failure in CI can be
fixed without a picture. Text meant to sit on top of other text or a bar is marked ``data-fit="over"`` and
left out of the overlap check only; the tests count those marks.
"""

from __future__ import annotations

TOLERANCE = 0.5  # px

MEASURE_JS = r"""
([rootSel, TOL]) => {
  const root = document.querySelector(rootSel);
  const out = { inside: [], overlap: [], cut: [], count: 0, over: 0 };
  if (!root) return out;
  const label = (el) => {
    const card = el.closest("[data-card]");
    const id = card ? (card.getAttribute("data-card") || card.id || card.className) : rootSel;
    return `in ${id}`;
  };
  const say = (t) => JSON.stringify(t.length > 40 ? t.slice(0, 40) + "..." : t);
  const shown = (el) => {
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === "none" || cs.visibility !== "visible" || Number(cs.opacity) === 0) return false;
      // a closed <details> shows its <summary> alone; browsers keep the rest laid out but not drawn
      if (e.tagName === "DETAILS" && !e.open) { const sum = el.closest("summary"); if (!(sum && sum.parentElement === e)) return false; }
    }
    return !el.closest(".visually-hidden, [hidden], option, script, style, title, desc");
  };
  const items = [];
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);
  for (let el = walker.currentNode; el; el = walker.nextNode()) {
    const isSvgText = el instanceof SVGTextElement;
    if (el instanceof SVGElement && !isSvgText && !(el instanceof SVGTSpanElement)) continue;
    if (el instanceof SVGTSpanElement) continue;                       // measured with its <text>
    const nodes = isSvgText ? [] : [...el.childNodes].filter((n) => n.nodeType === 3 && n.textContent.trim());
    if (!isSvgText && !nodes.length) continue;
    if (!shown(el)) continue;
    let rects = [];
    if (isSvgText) {
      if (!el.textContent.trim()) continue;
      rects = [el.getBoundingClientRect()];
    } else {
      for (const n of nodes) {
        const r = document.createRange();
        r.selectNodeContents(n);
        rects.push(...r.getClientRects());
      }
    }
    rects = rects.filter((r) => r.width > 0.5 && r.height > 0.5);
    if (!rects.length) continue;
    const text = (isSvgText ? el.textContent : nodes.map((n) => n.textContent).join(" ")).replace(/\s+/g, " ").trim();
    items.push({ el, text, rects });
  }
  out.count = items.length;
  const pageW = document.documentElement.clientWidth;
  for (const it of items) {
    // -- inside its card ---------------------------------------------------------------------------------
    const scroller = (() => {
      for (let e = it.el.parentElement; e && e !== root.parentElement; e = e.parentElement) {
        const cs = getComputedStyle(e);
        if (/(auto|scroll)/.test(cs.overflowX)) return e;
      }
      return null;
    })();
    const box = it.el.closest("[data-card]") || root;
    const b = box.getBoundingClientRect();
    for (const r of it.rects) {
      const past = [["left", b.left - r.left], ["right", r.right - b.right], ["top", b.top - r.top], ["bottom", r.bottom - b.bottom]]
        .filter(([, d]) => d > TOL);
      if (past.length && !(scroller && box.contains(scroller) && scroller !== box)) {
        out.inside.push(`${say(it.text)} ${label(it.el)}: ${past.map(([side, d]) => `${d.toFixed(1)} px past the ${side} edge`).join(", ")}`);
        break;
      }
      if (!scroller && r.right - pageW > TOL) { out.inside.push(`${say(it.text)} ${label(it.el)}: ${(r.right - pageW).toFixed(1)} px past the window`); break; }
    }
    // -- shown whole -------------------------------------------------------------------------------------
    const own = getComputedStyle(it.el);
    if (own.textOverflow === "ellipsis" && it.el.scrollWidth - it.el.clientWidth > TOL) out.cut.push(`${say(it.text)} ${label(it.el)}: ends in an ellipsis`);
    if (own.webkitLineClamp && own.webkitLineClamp !== "none") out.cut.push(`${say(it.text)} ${label(it.el)}: line clamp ${own.webkitLineClamp}`);
    for (let e = it.el instanceof SVGElement ? it.el.ownerSVGElement : it.el; e && e !== root.parentElement; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (!/(hidden|clip)/.test(cs.overflowX + cs.overflowY)) continue;
      const c = e.getBoundingClientRect();
      const hid = Math.max(...it.rects.map((r) => Math.max(c.left - r.left, r.right - c.right, c.top - r.top, r.bottom - c.bottom)));
      if (hid > TOL) { out.cut.push(`${say(it.text)} ${label(it.el)}: ${hid.toFixed(1)} px hidden by <${e.tagName.toLowerCase()} class="${e.getAttribute("class") || ""}">`); break; }
    }
  }
  // -- clear of other text ---------------------------------------------------------------------------------
  const flat = [];
  for (const it of items) {
    if (it.el.closest('[data-fit="over"]')) { out.over += 1; continue; }
    // rows scrolled out of a scroll box are not drawn: they touch nothing outside the box
    let view = null;
    for (let e = it.el.parentElement; e && e !== root.parentElement; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (/(auto|scroll)/.test(cs.overflowX + cs.overflowY)) { view = e.getBoundingClientRect(); break; }
    }
    for (const r of it.rects) {
      if (view && (r.bottom <= view.top + TOL || r.top >= view.bottom - TOL || r.right <= view.left + TOL || r.left >= view.right - TOL)) continue;
      flat.push({ it, r });
    }
  }
  flat.sort((a, b) => a.r.left - b.r.left);
  const seen = new Set();
  for (let i = 0; i < flat.length; i++) {
    const a = flat[i];
    for (let j = i + 1; j < flat.length && flat[j].r.left < a.r.right - TOL; j++) {
      const b = flat[j];
      if (a.it === b.it || a.it.el.contains(b.it.el) || b.it.el.contains(a.it.el)) continue;
      const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left);
      const h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
      if (w > TOL && h > TOL) {
        const key = `${a.it.text}|${b.it.text}|${label(a.it.el)}`;
        if (seen.has(key)) continue;
        seen.add(key);
        out.overlap.push(`${say(a.it.text)} and ${say(b.it.text)} ${label(a.it.el)}: share ${w.toFixed(1)} by ${h.toFixed(1)} px`);
      }
    }
  }
  return out;
}
"""


def measure(page, root: str = "#main") -> dict:
    """The findings for the page as drawn now: ``{inside, overlap, cut, count, over}``."""
    return page.evaluate(MEASURE_JS, [root, TOLERANCE])


def _fail(kind: str, problems: list[str], where: str) -> str:
    return f"{len(problems)} text {kind} finding(s), {where}:\n  " + "\n  ".join(problems[:25])


def assert_inside(found: dict, where: str) -> None:
    assert found["count"], f"no text found to measure, {where}"
    assert not found["inside"], _fail("outside its card", found["inside"], where)


def assert_clear(found: dict, where: str) -> None:
    assert found["count"], f"no text found to measure, {where}"
    assert not found["overlap"], _fail("overlap", found["overlap"], where)


def assert_whole(found: dict, where: str) -> None:
    assert found["count"], f"no text found to measure, {where}"
    assert not found["cut"], _fail("cut off", found["cut"], where)
