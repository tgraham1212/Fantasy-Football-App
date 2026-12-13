"""Colour contrast of the site's tokens, in its one dark mode (WCAG 2.2 AA; project-standards 9.7.1).

axe-core checks the rendered HTML, but it cannot measure text drawn in the SVG charts, which read the
same tokens. This test checks the tokens themselves (site/tokens.css, written in OKLCH):
- text at 4.5:1 against every background it sits on;
- focus rings and chart lines at 3:1 against the page and cards.

Every colour token must be either checked or exempt with a reason, so a new colour has to be
classified. Colours are adjusted in OKLCH by lightness only (see openspec/config.yaml).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from team_palette import contrast, to_hex  # noqa: E402  (one implementation of the WCAG maths)

TEXT_RATIO, NON_TEXT_RATIO = 4.5, 3.0

NEXT_CSS = ROOT / "site" / "tokens.css"
NEXT_SURFACES = ("page", "card", "raised")
NEXT_TEXT = ("ink", "ink-2", "muted", "better-1", "better-2", "worse-1", "worse-2", "gold", "silver", "bronze", "live", "focus")
NEXT_LINE_SURFACES = ("page", "card")
# chart marks, focus ring; Manager colours added below (also the leaders strip's dots on --card, next-site 9.9.12.5,
# whose free-agent ring is --gold, checked as text on --card)
NEXT_LINES = ("better-3", "worse-3", "neutral", "focus", "prob-4", "prob-5", "pct-low",
              "pos-qb", "pos-rb", "pos-wr", "pos-te", "pos-def", "pos-k")  # a game card's starter marks (week-page 2.12.1.1.1)
NEXT_TEXT_ON_FILLS = (  # (text, fill)
    ("ink-on-light", "better-2"),  # the current week chip
    ("ink", "better-wash"), ("ink", "bar"), ("muted", "bar"), ("ink", "playoff-wash"), ("muted", "playoff-wash"),
    ("ink", "prob-1"), ("ink", "prob-2"), ("ink", "prob-3"), ("ink-on-light", "prob-4"), ("ink-on-light", "prob-5"),
    ("ink-on-light", "pos-qb"), ("ink-on-light", "pos-rb"), ("ink-on-light", "pos-wr"), ("ink-on-light", "pos-te"),
    ("ink-on-light", "pos-def"), ("ink-on-light", "pos-k"),
    ("ink-on-light", "gold"), ("ink-on-light", "silver"), ("ink-on-light", "bronze"), ("ink-on-light", "worse-1"),  # tags and bracket marks
    ("ink", "heat-b3"), ("ink", "heat-b2"), ("ink", "heat-b1"), ("ink", "heat-w1"), ("ink", "heat-w2"), ("ink", "heat-w3"),  # season table
    ("ink-on-light", "better-1"), ("gold", "playoff-wash"), ("focus", "playoff-wash"),  # History tags and gold rows, the recap record link
    # the draft board's Manager band (4.14.10.1): dark text on the light and former colours, white on the deep ones
    *(("ink-on-light", f"mgr-h{n}-light") for n in range(1, 7)), ("ink-on-light", "mgr-former"),
    *(("ink-on-deep", f"mgr-h{n}-deep") for n in range(1, 7)),
    ("ink-on-light", "pct-low"), ("ink-on-light", "neutral"), ("ink-on-light", "better-3"),  # Compare's bubbles: the value on the bar's colour (3.9.16.8)
    ("worse-2", "page"), ("gold", "card"), ("gold", "ink-on-light"),  # the Unlucky pill's cross, the six-picks note, the kept-this-season mark
    # the club page (manager-club-page 4.16.4.5.1, 4.16.3.2): injured reserve and taxi slots, the tabs not built yet
    ("worse-1", "slot-ir"), ("gold", "slot-tx"), ("neutral", "page"),
    ("gold", "heat-b1"), ("gold", "heat-w1"),  # the club page's Class by Class: "Still moving" on a tinted class (4.16.11.2.1)
    ("ink", "live-wash"), ("live", "live-wash"),  # the Week page: a playing Player's score and his clock tag (2.12.2.6, 2.12.2.4)
    ("ink-on-light", "live"), ("ink-on-light", "worse-2"),  # the Week page's change highlight: a points box filled green or red (2.12.4.3)
)
NEXT_EXEMPT = {
    "rule": "decorative dividers and chip outlines next to text",
    "grid": "decorative chart gridlines; the data never depends on them",
    "glow": "decorative light at the top of the page, under text checked against --page",
    "scrim": "dims the page behind the season sheet; no text sits on it",
    "shadow": "decorative shadow under the new version note",
}


def next_token_hexes(css: str) -> dict[str, str]:
    """The colour tokens as hex, from their oklch() values."""
    found = re.findall(r"--([a-z0-9-]+):\s*oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*(?:/\s*[\d.]+\s*)?\)", css)
    return {name: to_hex(float(L), float(C), float(h)) for name, L, C, h in found}


def next_problems(css: str) -> list[str]:
    t = next_token_hexes(css)
    managers = tuple(k for k in t if k.startswith("mgr-"))
    pairs = [(fg, bg, TEXT_RATIO) for fg in NEXT_TEXT for bg in NEXT_SURFACES]
    pairs += [(fg, bg, TEXT_RATIO) for fg, bg in NEXT_TEXT_ON_FILLS]
    pairs += [(fg, bg, NON_TEXT_RATIO) for fg in NEXT_LINES + managers for bg in NEXT_LINE_SURFACES]
    out = []
    for fg, bg, need in pairs:
        if fg not in t or bg not in t:
            out.append(f"dark: --{fg if fg not in t else bg} is missing from tokens.css")
            continue
        ratio = contrast(t[fg], t[bg])
        if ratio < need:
            out.append(f"dark: --{fg} on --{bg} is {ratio:.2f}:1, needs {need}:1")
    checked = {n for fg, bg, _ in pairs for n in (fg, bg)}
    for name in sorted(set(t) - checked - set(NEXT_EXEMPT)):
        out.append(f"dark: --{name} is neither checked nor exempt; add it to a pair or to NEXT_EXEMPT")
    return out


def test_next_tokens_meet_contrast():
    """project-standards 9.7.1 and next-site 9.9.5.1: the site's tokens, in its one dark mode."""
    found = next_problems(NEXT_CSS.read_text(encoding="utf-8"))
    assert not found, "\n".join(found)


MANAGER_TEXT_TONES = (*(f"mgr-h{n}-text" for n in range(1, 7)), *(f"mgr-h{n}-light" for n in range(1, 7)))


def test_manager_text_tones():
    """next-site 9.9.5.3: every Manager colour has a text tone with 4.5:1 on --card and --raised. A deep one is
    raised to the lowest lightness (steps of .01, at least .60) that passes, hue and chroma kept; the light ones
    are text tones as they are; the former grey is written on --card only."""
    css = NEXT_CSS.read_text(encoding="utf-8")
    t = next_token_hexes(css)
    found = []
    for n in range(1, 7):
        deep = re.search(rf"--mgr-h{n}-deep:\s*oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)", css).groups()
        text = re.search(rf"--mgr-h{n}-text:\s*oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)", css)
        if not text:
            found.append(f"--mgr-h{n}-text is missing")
            continue
        L, C, h = text.groups()
        if (C, h) != deep[1:] or float(L) < 0.60:
            found.append(f"--mgr-h{n}-text keeps --mgr-h{n}-deep's hue and chroma at L 0.60 or more")
        elif float(L) > 0.60:
            lower = to_hex(round(float(L) - 0.01, 2), float(C), float(h))
            if min(contrast(lower, t["card"]), contrast(lower, t["raised"])) >= TEXT_RATIO:
                found.append(f"--mgr-h{n}-text is lighter than needed: L {float(L) - 0.01:.2f} already passes")
    if contrast(t["mgr-former"], t["card"]) < TEXT_RATIO:
        found.append("--mgr-former on --card is below 4.5:1")
    for fg in MANAGER_TEXT_TONES:
        for bg in ("card", "raised"):
            ratio = contrast(t[fg], t[bg])
            if ratio < TEXT_RATIO:
                found.append(f"--{fg} on --{bg} is {ratio:.2f}:1, needs {TEXT_RATIO}:1")
    assert not found, "\n".join(found)


def test_next_check_names_site_tokens_and_ratio():
    css = NEXT_CSS.read_text(encoding="utf-8")
    muted = re.search(r"--muted: oklch\([^)]*\)", css).group(0)
    found = next_problems(css.replace(muted, "--muted: oklch(.58 .01 60)", 1))
    assert any(p.startswith("dark: --muted on --card is 4.1") for p in found), found


def test_unclassified_token_fails():
    """project-standards 9.7.1.1: a colour token that is neither checked nor exempt fails the check."""
    css = NEXT_CSS.read_text(encoding="utf-8").replace("--muted:", "--new-thing: oklch(.5 .1 200);\n  --muted:", 1)
    assert any("--new-thing is neither checked nor exempt" in p for p in next_problems(css))


def test_compare_percentile_bars():
    """player-profile 3.9.16.8: Compare mixes its bar colour in OKLab from --pct-low (percentile 0) through --neutral
    (50) to --better-3 (100). At every step the bubble's dark text keeps 4.5:1 on it and the bar keeps 3:1 on its track."""
    import math

    css = NEXT_CSS.read_text(encoding="utf-8")
    lch = {name: (float(L), float(C), float(h)) for name, L, C, h in re.findall(r"--([a-z0-9-]+):\s*oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)", css)}
    hexes = next_token_hexes(css)
    lab = lambda L, C, h: (L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h)))
    mid = lab(*lch["neutral"])
    assert "color-mix(in oklab, var(--better-3) var(--k), var(--neutral))" in (ROOT / "site" / "player.css").read_text(encoding="utf-8")
    for end in ("pct-low", "better-3"):
        far = lab(*lch[end])
        for share in range(0, 101, 10):
            L, a, b = (m + (f - m) * share / 100 for m, f in zip(mid, far))
            colour = to_hex(L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)
            assert contrast(hexes["ink-on-light"], colour) >= TEXT_RATIO, (end, share, colour)
            assert contrast(colour, hexes["raised"]) >= NON_TEXT_RATIO, (end, share, colour)
