"""Draw docs/images/next-site/diagram.svg: how the redesign at /next/ is put together beside the current
site, from its data and configuration to the pages at fantasyfoosball.net/next/.

Run after changing a source, a stored path, a build step or what the /next/ shell shows:
    python -X utf8 tools/next_site_diagram.py
The wording here must match docs/next-site.md.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "docs" / "images" / "next-site" / "diagram.svg"

STYLE = """
.grp { stroke-width: 1.5; } .g1 { fill: #efeeeb; stroke: #8c8a84; } .g2 { fill: #eef1f6; stroke: #93a0b8; }
.g3 { fill: #fbf2e1; stroke: #c08a2c; } .g4 { fill: #e8f0fb; stroke: #4f7cc0; } .g5 { fill: #e8f5ea; stroke: #4f9a5c; }
.gl { font-weight: 700; font-size: 13px; letter-spacing: 0.06em; fill: #4c5058; }
.gs { font-size: 11.5px; fill: #4c5058; }
.st { fill: #ffffff; stroke: #2b2f36; stroke-width: 1.4; } .st.rebuilt { stroke-dasharray: 5 3; }
.stt { font-weight: 700; font-size: 12.5px; fill: #14161a; } .sd { font-size: 11.5px; fill: #4c5058; }
.ref { font-size: 10.5px; font-weight: 700; fill: #b4530b; font-family: ui-monospace, Consolas, monospace; }
.path { font-size: 11px; fill: #2b2f36; font-family: ui-monospace, Consolas, monospace; }
.e { fill: none; stroke: #2b2f36; stroke-width: 1.5; } .ah { fill: #2b2f36; }
.lg { font-size: 12.5px; fill: #2b2f36; } .lgn { font-weight: 800; }
"""

# Each box: (title, Calculations.txt reference or "", stored path or "", lines, rebuilt?).
SOURCES = [
    ("League Configuration", "", "", ["Each Manager's colour slot by Sleeper", "user id (colours), set by hand"], False),
    ("Sleeper: League Settings", "", "", ["Playoff start week, playoff teams,", "regular-season weeks"], False),
    ("Hot and Cold Runs", "", "", ["The same Forecasts, games and", "Manager files the current site uses"], False),
]

STORED = [
    ("League Configuration", "", "config/leagues.yaml", ["colours: 12 slots per league,", "h1-light to h6-deep"], False),
    ("Site Data", "", "site/data/", ["Built by the export; shared by both", "sites, never copied"], True),
    ("Live Bundle", "", "", ["On the refresh relay during games;", "newer copies of this week's files"], True),
]

CALCS = [
    ("Export Adds Two Fields", "", "", ["Each team's colour slot (former", "Managers: none); the league's", "playoff weeks, one per round"], False),
    ("Stamp the Site", "", "", ["stamp-site fingerprints every page", "and script, next/ included"], False),
    ("Shell Loads the Data", "", "", ["setDataBase('../'): the same files", "and bundle, one folder up;", "updates.js swaps newer data in"], False),
]

OUTPUTS = [
    ("Redesign Pages", "", "site/next/", ["Six tab pages, shell.js, timeline.js,", "leaders.js (the leaders strip),", "charts.js, tokens.css (dark only),", "self-hosted fonts; Week: week.js,", "week-game.js, week-util.js, names.js,", "week-recap.js, week-bracket.js;", "Home: home.js, home-watch.js,", "home-text.js; movement.js;", "Season: season.js, season-tables.js,", "season-text.js; History: history.js,", "history-overview.js, history-records.js,", "history-text.js, history-trades.js,", "history-trade.js, tree-layout.js,", "trades-scored.html, history-drafts.js,", "history-draft-charts.js,", "drafts-graded.html; schedule.html,", "preseason.html, season-detail.css;", "calibration.html, pick-values.html,", "method.js, method.css"], False),
    ("Chart Libraries", "", "site/vendor/", ["Observable Plot on D3, bundled"], False),
]

FEATURES = [
    ("fantasyfoosball.net/next/", ["Not linked, noindex", "Six tabs; phone tab bar below 700 px", "League switch keeps the tab", "Season timeline on Home and Week;", "stepper and season sheet on phones", "Leaders strip at 1000 px and wider", "Week: games closest first, lineups", "and benches side by side, live", "Home: game board or matchups,", "movement, record watch, stories", "Season: standings, Forecasts,", "schedule, every season's bracket", "History: champions, standings,", "Record Book, former Manager card,", "Trades with trade trees,", "Drafts by state with draft classes", "Strength of Schedule, Preseason Grades,", "How Good Are These Forecasts?,", "How Pick Values Work", "Live from the NFL scoreboard", "The current site at / is unchanged"]),
]

RUNS = [
    ("Build", "python -m ffapp build (and every cold run's export) writes the colour and playoff week fields into site/data/"),
    ("Deploy", "both deploying workflows upload all of site/, stamped by python -m ffapp stamp-site, so /next/ ships with every deploy"),
]

COLS = [
    ("1. WHERE IT COMES FROM", "Configuration and the existing runs", "g1", 250),
    ("2. WHERE IT IS STORED", "One copy of the data for both sites", "g2", 260),
    ("3. HOW IT IS BUILT", "In this order", "g3", 270),
    ("4. WHAT IT PRODUCES", "Deployed with the current site", "g4", 290),
    ("5. WHERE IT SHOWS", "Beside the current site", "g5", 290),
]
GAP, LEFT, TOP, LINE = 34, 24, 64, 15.5


def text(x, y, s, cls, anchor="start"):
    return f'<text x="{x}" y="{y}" class="{cls}" text-anchor="{anchor}">{escape(s)}</text>'


def arrow(d):
    return f'<path d="{d}" class="e" marker-end="url(#a)"/>'


def box_height(item):
    title, ref, path, lines, _ = item
    return 30 + (LINE if path else 0) + LINE * len(lines)


def box(x, y, w, item):
    title, ref, path, lines, rebuilt = item
    h = box_height(item)
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" class="st{" rebuilt" if rebuilt else ""}"/>',
           text(x + 12, y + 20, title, "stt")]
    if ref:
        out.append(text(x + w - 10, y + 20, ref, "ref", "end"))
    cy = y + 20 + LINE + 2
    if path:
        out.append(text(x + 12, cy, path, "path"))
        cy += LINE
    out += [text(x + 12, cy + i * LINE, line, "sd") for i, line in enumerate(lines)]
    return out, h


def column(x, w, items, gap=12, chain=False):
    out, y, mids = [], TOP + 58, []
    for i, item in enumerate(items):
        parts, h = box(x + 12, y, w - 24, item)
        out += parts
        if chain and i:
            out.append(arrow(f"M{x + w / 2} {y - gap + 1} V{y - 3}"))
        mids.append(y + h / 2)
        y += h + gap
    return out, y, mids


def build():
    xs, x = [], LEFT
    for _, _, _, w in COLS:
        xs.append(x)
        x += w + GAP
    width = x - GAP + LEFT

    bodies = []
    feature_items = [(t, "", "", lines, False) for t, lines in FEATURES]
    for (title, sub, cls, w), x, items, chain in zip(COLS, xs, (SOURCES, STORED, CALCS, OUTPUTS, feature_items),
                                                    (False, False, True, False, False)):
        parts, bottom, _ = column(x, w, items, gap=18 if chain else 12, chain=chain)
        bodies.append((x, w, cls, title, sub, parts, bottom))
    bottom = max(b[6] for b in bodies) + 6
    height = bottom + 36 + 24 * (len(RUNS) + 1) + 20

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" '
           f'aria-labelledby="nx-t" font-family="Inter, system-ui, -apple-system, Segoe UI, Roboto, sans-serif">',
           f"<style>{STYLE}</style>", f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
           '<title id="nx-t">How the redesign at /next/ is put together: its sources, where the data is stored, the build steps in order, '
           'the pages it produces and where they show</title>',
           '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
           '<path d="M0 0 L10 5 L0 10 z" class="ah"/></marker></defs>',
           text(LEFT, 34, "HOW THE REDESIGN AT /NEXT/ IS PUT TOGETHER", "gl")]
    for x, w, cls, title, sub, parts, _ in bodies:
        out.append(f'<rect x="{x}" y="{TOP}" width="{w}" height="{bottom - TOP}" rx="10" class="grp {cls}"/>')
        out.append(text(x + 14, TOP + 24, title, "gl"))
        out.append(text(x + 14, TOP + 42, sub, "gs"))
        out += parts
    mid = TOP + (bottom - TOP) / 2
    for x, w, *_ in bodies[:-1]:
        out.append(arrow(f"M{x + w + 3} {mid} H{x + w + GAP - 4}"))

    ly = bottom + 30
    out.append(f'<rect x="{LEFT + 2}" y="{ly - 11}" width="22" height="13" rx="3" class="st"/>')
    out.append(text(LEFT + 32, ly, "Record: committed to git, kept forever", "lg"))
    out.append(f'<rect x="{LEFT + 342}" y="{ly - 11}" width="22" height="13" rx="3" class="st rebuilt"/>')
    out.append(text(LEFT + 372, ly, "Rebuilt by each run (build cache, deployed site or relay), never committed", "lg"))
    for i, (name, what) in enumerate(RUNS):
        y = ly + 26 + i * 24
        out.append(f'<text x="{LEFT}" y="{y}" class="lg"><tspan class="lgn">{escape(name)}:</tspan> {escape(what)}</text>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT}")
