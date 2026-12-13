"""Colour contrast of the site's tokens, in light and dark mode (WCAG 2.2 AA).

axe-core checks the rendered HTML in light and dark mode, but it cannot measure text drawn in the
SVG charts, which reads the same tokens through cssVar(). This test checks the tokens
themselves:
- text at 4.5:1 against every background it sits on, including table rows that are hovered
  (surface mixed with 4% ink) or selected (surface mixed with 12% accent), as styles.css paints them;
- focus rings and chart lines at 3:1 against the page and cards.

Every hex token must be either checked or exempt with a reason, so a new colour has to be
classified. Colours are adjusted in OKLCH by lightness only (see openspec/config.yaml).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from team_palette import contrast  # noqa: E402  (one implementation of the WCAG maths)

CSS = ROOT / "site" / "styles.css"
SURFACES = ("page", "surface")
ROWS = {"hovered row": ("ink", 0.04), "selected row": ("accent", 0.12)}  # color-mix over --surface
TEXT_ON_ROWS = ("ink", "ink-2", "muted")  # the text used inside highlightable table rows (the worked
# example's blue fill mark sits in table.walkthrough, which has no hover highlight)
TEXT_ON_SURFACES = ("ink", "ink-2", "muted", "accent", "good", "bad", "gold")
# Strength of Schedule cells (4.9.6.6): each cell's text is a tint of its fill
SOS_PAIRS = tuple((f"sos-r{k}-i", f"sos-r{k}-f") for k in range(1, 5)) + tuple((f"sos-r{k}-si", f"sos-r{k}-sf") for k in range(1, 5))     + tuple((f"sos-s{k}-i", f"sos-s{k}-f") for k in range(1, 5)) + (("ink", "score-f"), ("sos-s2-i", "surface"), ("sos-s3-i", "surface"))  # neutral swap cell; Index text
# Draft tab (4.9.7.6, 4.9.7.6.1): badge text on its fill, the neutral Unlucky/Keeper badge, WAR text
DRAFT_BADGES = tuple((f"draft-{k}-i", f"draft-{k}-f") for k in ("steal", "reach", "hit", "bust")) + (("ink-2", "score-f"),)
DRAFT_WAR = tuple((fg, bg) for fg in ("war-pos", "war-neg") for bg in ("page", "surface"))
# Preseason grades (4.9.8.4): each grade's text on its fill
GRADES = ("ap", "a", "am", "bp", "b", "bm", "cp", "c", "cm", "dp", "d", "dm", "f")
PRESEASON_GRADES = tuple((f"grade-{g}-i", f"grade-{g}-f") for g in GRADES)
TEXT_ON_FILLS = (  # (text, fill): text drawn on a coloured background
    ("accent-ink", "accent-fill"),  # selected league button
    ("win-ink", "win-hi"), ("win-ink", "win-mid"), ("win-ink", "win-lo"),  # Games win-probability bar
    ("fill-ink", "fill-hi"), ("chance-ink", "fill-lo"),  # forecast heat cells, both ends of the ramp
    ("#0b0b0b", "pill-good"), ("#0b0b0b", "pill-bad"),  # rating pills: fixed black text in .elo-delta
    # Managers page: slot pills, status badges, PPG chips, banners, rank tags, news thumbnails
    ("pos-qb-i", "pos-qb-f"), ("pos-rb-i", "pos-rb-f"), ("pos-wr-i", "pos-wr-f"), ("pos-te-i", "pos-te-f"),
    ("pos-k-i", "pos-k-f"), ("pos-def-i", "pos-def-f"), ("ink", "pos-rb-f"), ("ink", "pos-wr-f"), ("ink", "pos-te-f"),  # FLEX thirds
    ("pill-ir-i", "pill-ir-f"), ("pill-tx-i", "pill-tx-f"), ("badge-q-i", "badge-q-f"),
    ("tier1-i", "tier1-f"), ("tier2-i", "tier2-f"), ("tier3-i", "tier3-f"), ("tier4-i", "tier4-f"), ("tier5-i", "tier5-f"),
    ("banner-gold-i", "banner-gold"), ("banner-bowl-i", "banner-bowl"),
    ("rank1-i", "rank1-f"), ("rank2-i", "rank2-f"), ("rank3-i", "rank3-f"), ("rival-i", "rival-f"),
    ("ink", "score-f"), ("ink-2", "meter-f"),
    ("th-res-i", "th-res-f"), ("th-up-i", "th-up-f"), ("th-down-i", "th-down-f"), ("th-inj-i", "th-inj-f"),
    ("th-rec-i", "th-rec-f"), ("th-lg-i", "th-lg-f"), ("th-move-i", "th-move-f"),
    ("feat-i", "feat-a"), ("feat-i", "feat-b"),  # the feature picture's gradient, both ends
) + SOS_PAIRS + DRAFT_BADGES + DRAFT_WAR + PRESEASON_GRADES
NON_TEXT = ("accent", "form-w", "form-l", "form-d", "rod", "ps-title", "ps-playoffs", "ps-last")  # focus ring, form bars, banner rod; team lines added below
EXEMPT = {
    "grid": "decorative gridlines; the data never depends on them",
    "axis": "decorative axis rules and chip outlines next to text",
    "live": "animated live signal, always shown beside the word 'Live'",
    "banner-gold-edge": "decorative outline on a banner whose year is checked against its fill",
    "banner-bowl-edge": "decorative outline on a banner whose year is checked against its fill",
    "zone-f": "decorative band behind the playoff places on the finishes chart",
}
TEXT_RATIO, NON_TEXT_RATIO = 4.5, 3.0


def token_blocks(css: str) -> dict[str, dict[str, str]]:
    """Hex tokens per mode. Dark inherits anything it doesn't redefine from light."""
    def hexes(block: str) -> dict[str, str]:
        return dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})\b", block))

    media_at = css.index("@media (prefers-color-scheme: dark)")
    light = hexes(css[css.index(":root {"):media_at])
    media = css[media_at:]
    media = media[:media.index("\n  }")]
    toggle = css[css.index(':root[data-theme="dark"]'):]
    toggle = toggle[:toggle.index("\n}")]
    return {"light": light, "dark": {**light, **hexes(media)}, "dark-toggle": {**light, **hexes(toggle)}}


def mix(base: str, other: str, share: float) -> str:
    """color-mix(in srgb, base, other share), as the row highlights are painted."""
    a = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(other[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * (1 - share) + y * share):02x}" for x, y in zip(a, b))


def problems(css: str) -> list[str]:
    blocks = token_blocks(css)
    out = []
    if blocks["dark"] != blocks["dark-toggle"]:
        diff = sorted(k for k in blocks["dark"].keys() | blocks["dark-toggle"].keys()
                      if blocks["dark"].get(k) != blocks["dark-toggle"].get(k))
        out.append(f"the two dark token blocks differ: {', '.join('--' + k for k in diff)}")
    for mode in ("light", "dark"):
        t = blocks[mode]

        rows = {name: mix(t["surface"], t[tok], share) for name, (tok, share) in ROWS.items()}

        def value(name: str) -> str:
            return name if name.startswith("#") else rows[name] if name in rows else t[name]

        def label(name: str) -> str:
            return name if name.startswith("#") or name in rows else f"--{name}"

        lines = tuple(k for k in t if re.fullmatch(r"(team|former)-\d+", k))
        pairs = [(fg, bg, TEXT_RATIO) for fg in TEXT_ON_SURFACES for bg in SURFACES]
        pairs += [(fg, bg, TEXT_RATIO) for fg in TEXT_ON_ROWS for bg in rows]
        pairs += [(fg, bg, TEXT_RATIO) for fg, bg in TEXT_ON_FILLS]
        pairs += [(fg, bg, NON_TEXT_RATIO) for fg in NON_TEXT + lines for bg in SURFACES]
        for fg, bg, need in pairs:
            ratio = contrast(value(fg), value(bg))
            if ratio < need:
                out.append(f"{mode}: {label(fg)} on {label(bg)} is {ratio:.2f}:1, needs {need}:1")
        checked = {n for fg, bg, _ in pairs for n in (fg, bg)} - set(rows)
        for name in sorted(set(t) - checked - set(EXEMPT)):
            out.append(f"{mode}: --{name} is neither checked nor exempt; add it to a pair or to EXEMPT")
    return out


def test_colour_tokens_meet_contrast():
    found = problems(CSS.read_text(encoding="utf-8"))
    assert not found, "\n".join(found)


def test_check_names_mode_tokens_and_ratio():
    css = CSS.read_text(encoding="utf-8")
    light_muted = re.search(r"--muted: (#[0-9a-f]{6})", css).group(0)
    found = problems(css.replace(light_muted, "--muted: #898781", 1))
    assert any(p.startswith("light: --muted on --surface is 3.5") for p in found), found


def test_check_catches_dark_only_failure():
    css = CSS.read_text(encoding="utf-8")
    found = problems(css.replace("--accent-fill: #2170cd;", "--accent-fill: #3987e5;").replace(
        "  --accent-fill: #3987e5;  /*", "  --accent-fill: #2170cd;  /*", 1))
    assert any(p.startswith("dark: --accent-ink on --accent-fill") for p in found), found
    assert not any(p.startswith("light: --accent-ink") for p in found), found


def test_unclassified_token_fails():
    css = CSS.read_text(encoding="utf-8").replace("  --grid: #e1e0d9;", "  --grid: #e1e0d9;\n  --new-thing: #123456;", 1)
    assert any("--new-thing is neither checked nor exempt" in p for p in problems(css))


def test_schedule_cells():
    """4.9.6.6: every Strength of Schedule cell's text meets 4.5:1 on its fill, in light and dark modes."""
    css = CSS.read_text(encoding="utf-8")
    blocks = token_blocks(css)
    for mode in ("light", "dark"):
        for fg, bg in SOS_PAIRS:
            assert fg in blocks[mode] and bg in blocks[mode], f"{mode}: --{fg} / --{bg} missing"
            assert contrast(blocks[mode][fg], blocks[mode][bg]) >= TEXT_RATIO, f"{mode}: --{fg} on --{bg}"
    assert not [p for p in problems(css) if "sos-" in p]


def test_draft_badges():
    """4.9.7.6: Steal, Reach, Hit and Bust badge text meets 4.5:1 on its fill, in light and dark modes."""
    css = CSS.read_text(encoding="utf-8")
    blocks = token_blocks(css)
    for mode in ("light", "dark", "dark-toggle"):
        for fg, bg in DRAFT_BADGES:
            assert fg in blocks[mode] and bg in blocks[mode], f"{mode}: --{fg} / --{bg} missing"
            assert contrast(blocks[mode][fg], blocks[mode][bg]) >= TEXT_RATIO, f"{mode}: --{fg} on --{bg}"
    assert not [p for p in problems(css) if "draft-" in p]


def test_draft_war_text():
    """4.9.7.6.1: positive (blue) and negative (red) WAR text meets 4.5:1 on the page and cards, in both modes."""
    css = CSS.read_text(encoding="utf-8")
    blocks = token_blocks(css)
    for mode in ("light", "dark", "dark-toggle"):
        for fg, bg in DRAFT_WAR:
            assert contrast(blocks[mode][fg], blocks[mode][bg]) >= TEXT_RATIO, f"{mode}: --{fg} on --{bg}"
    assert not [p for p in problems(css) if "war-" in p]


def test_preseason_grade_badges():
    """4.9.8.4: every grade badge's text meets 4.5:1 on its fill, in light and dark modes."""
    css = CSS.read_text(encoding="utf-8")
    blocks = token_blocks(css)
    for mode in ("light", "dark", "dark-toggle"):
        for fg, bg in PRESEASON_GRADES:
            assert contrast(blocks[mode][fg], blocks[mode][bg]) >= TEXT_RATIO, f"{mode}: --{fg} on --{bg}"
    assert not [p for p in problems(css) if "grade-" in p or "ps-" in p]


def test_trade_outlines():
    """4.9.9.7: the Trades tab's partner chips, tree box outlines and tree lines wear the team colours
    (former Managers --former-3): non-text, 3:1 against the card (--surface) and the box and column
    background (--page), in light and dark modes."""
    css = CSS.read_text(encoding="utf-8")
    blocks = token_blocks(css)
    for mode in ("light", "dark", "dark-toggle"):
        t = blocks[mode]
        tokens = [f"team-{k}" for k in range(1, 13)] + ["former-3"]
        for fg in tokens:
            for bg in ("surface", "page"):
                assert contrast(t[fg], t[bg]) >= NON_TEXT_RATIO, f"{mode}: --{fg} on --{bg}"


# -- the redesign at /next/ (next-site 9.9, project-standards 9.7.1): dark only, OKLCH tokens ------

from team_palette import to_hex  # noqa: E402

NEXT_CSS = ROOT / "site" / "next" / "tokens.css"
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
    """The /next/ colour tokens as hex, from their oklch() values."""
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
            out.append(f"/next/ dark: --{fg if fg not in t else bg} is missing from next/tokens.css")
            continue
        ratio = contrast(t[fg], t[bg])
        if ratio < need:
            out.append(f"/next/ dark: --{fg} on --{bg} is {ratio:.2f}:1, needs {need}:1")
    checked = {n for fg, bg, _ in pairs for n in (fg, bg)}
    for name in sorted(set(t) - checked - set(NEXT_EXEMPT)):
        out.append(f"/next/ dark: --{name} is neither checked nor exempt; add it to a pair or to NEXT_EXEMPT")
    return out


def test_next_tokens_meet_contrast():
    """project-standards 9.7.1 and next-site 9.9.5.1: the /next/ tokens, in its one dark mode."""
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
    assert any(p.startswith("/next/ dark: --muted on --card is 4.1") for p in found), found


def test_compare_percentile_bars():
    """player-profile 3.9.16.8: Compare mixes its bar colour in OKLab from --pct-low (percentile 0) through --neutral
    (50) to --better-3 (100). At every step the bubble's dark text keeps 4.5:1 on it and the bar keeps 3:1 on its track."""
    import math

    css = NEXT_CSS.read_text(encoding="utf-8")
    lch = {name: (float(L), float(C), float(h)) for name, L, C, h in re.findall(r"--([a-z0-9-]+):\s*oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*\)", css)}
    hexes = next_token_hexes(css)
    lab = lambda L, C, h: (L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h)))
    mid = lab(*lch["neutral"])
    assert "color-mix(in oklab, var(--better-3) var(--k), var(--neutral))" in (ROOT / "site" / "next" / "player.css").read_text(encoding="utf-8")
    for end in ("pct-low", "better-3"):
        far = lab(*lch[end])
        for share in range(0, 101, 10):
            L, a, b = (m + (f - m) * share / 100 for m, f in zip(mid, far))
            colour = to_hex(L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360)
            assert contrast(hexes["ink-on-light"], colour) >= TEXT_RATIO, (end, share, colour)
            assert contrast(colour, hexes["raised"]) >= NON_TEXT_RATIO, (end, share, colour)
