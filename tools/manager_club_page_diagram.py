"""Draw docs/images/manager-club-page/diagram.svg: where the Managers tab's wall and club page get their
data, where it is stored, what is worked out and what each view shows.

Run after changing a source, a stored path, a calculation or what the page reads:
    python -X utf8 tools/manager_club_page_diagram.py
The wording here must match docs/manager-club-page.md; "Calc N" is section N of Calculations.txt.
The drawing code is shared with tools/roster_war_diagram.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster_war_diagram as base  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "images" / "manager-club-page" / "diagram.svg"

# Each box: (title, Calculations.txt reference or "", stored path or "", lines, rebuilt?).
SOURCES = [
    ("Sleeper: League Data", "", "", ["Rosters, weekly matchups, brackets,", "league settings, team logos"], False),
    ("Manager Directory", "", "config/leagues.yaml", ["A first name and one colour", "for each person"], False),
    ("Season Forecast", "Calc 7, 9, 10", "", ["Playoff Forecast now and after", "each week; win probabilities"], False),
    ("Player WAR", "Calc 16", "", ["Each Player's season WAR"], False),
    ("Trades and Drafts", "Calc 25, 28", "", ["Every trade and every pick,", "already scored"], False),
]

STORED = [
    ("League Data", "", "data/leagues/", ["One folder per league and season"], False),
    ("Forecast Records", "", "data/odds/", ["One record per league and week"], False),
    ("WAR Files", "Calc 16", "data/war/<league>/<season>.json", ["One file per league and season"], False),
]

CALCS = [
    ("Manager History", "Calc 19", "", ["Record, places, playoff seasons,", "head to head, last five results;", "rival: the nemesis needs 5 games"], False),
    ("Lineup Comparison and Report Card", "Calc 19", "", ["Best lineup above replacement;", "nine measures ranked among", "the current Managers"], False),
    ("Manager Ratings (ELO)", "Calc 15", "", ["One rating a Manager, after every game"], False),
    ("WAR by Roster and Club Tiers", "Calc 31", "", ["Legend, Icon and Favorite counted", "by seasons; season roster rank"], False),
    ("Players Hub", "Calc 33", "", ["Season WAR of every Player;", "the page ranks it by position"], False),
    ("Trade Ranks and Partners", "Calc 28", "", ["Trades, net Initial and Full Chain", "WAR ranked; a row a partner"], False),
    ("Rank Over All Drafts", "Calc 25", "", ["Total WAR against the slot,", "ranked among the Managers"], False),
    ("Scored Most Against", "Calc 19", "", ["Ten Players by points in starts", "against the Manager"], False),
    ("On the Page", "Calc 19", "", ["Favourite, toughest, most played;", "Best At and Weakest At; grid", "order, filters and search"], False),
]

OUTPUTS = [
    ("League File", "", "site/data/<league>.json", ["Place, record, Playoff Forecast", "now and by week"], True),
    ("Manager File", "Calc 19", "site/data/<league>/managers.json", ["Wall, top bar, roster, head to head,", "lineup, report card, records, luck,", "Scored Most Against"], True),
    ("Roster WAR File", "Calc 31", "site/data/<league>/roster-war.json", ["Club Legends; WAR by Position;", "the WAR grid"], True),
    ("Players Hub File", "Calc 33", "site/data/<league>/players/<season>.json", ["The roster's WAR and position rank"], True),
    ("Schedule File", "Calc 24", "site/data/<league>/schedule.json", ["The next meeting with the rival"], True),
    ("Records File", "Calc 23", "site/data/<league>/records.json", ["A former Manager's summary;", "league records held"], True),
    ("Trades File", "Calc 28", "site/data/<league>/trades.json", ["Every trade; Manager totals,", "ranks and partners"], True),
    ("Draft File", "Calc 25", "site/data/<league>/draft.json", ["Every pick; totals and rank", "over all drafts"], True),
]

FEATURES = [
    ("The Wall", ["A card for each current Manager in", "standings order; former Managers", "below in grey"]),
    ("Club Page: Top Bar", ["Colour band, name, Team Name,", "title and toilet bowl medals,", "record, playoffs, ELO, rival"]),
    ("Club Page: Overview", ["Roster, This Season, Every Season,", "Club Legends; a summary for a", "former Manager"]),
    ("Club Page: Head to Head", ["A row for every Manager met;", "rival, favourite, toughest, most", "played; Scored Most Against"]),
    ("Club Page: Players", ["Best Lineup on Paper, WAR by", "Position, WAR Earned on This", "Roster (every Player)"]),
    ("Club Page: Records", ["Report card of nine measures,", "Personal Records, league", "records held, Luck"]),
    ("Club Page: Trades", ["Tiles with ranks, Trade Partners,", "Best and Worst Trades,", "Every Trade"]),
    ("Club Page: Drafts", ["Tiles, Class by Class, Every Pick,", "Best and Worst Picks"]),
    ("Every Other /next/ Page", ["A Manager's name is a link to", "the club page (700 px and wider)"]),
]

RUNS = [
    ("Build", "python -m ffapp build (and every cold run's export) writes the eight files; the page calculates only ranks within a file and the head-to-head titles"),
    ("Records", "league data, Forecast records and WAR files are records; every file the page reads is derived data"),
]

COLS = [
    ("1. WHERE IT COMES FROM", "Sleeper, the directory, the simulation", "g1", 270),
    ("2. WHERE IT IS STORED", "Records in git", "g2", 270),
    ("3. HOW IT IS CALCULATED", "By the build, then on the page", "g3", 290),
    ("4. WHAT THE PAGE READS", "Derived data, deployed with the site", "g4", 330),
    ("5. WHERE IT SHOWS", "/next/managers.html", "g5", 290),
]


def build():
    base.SOURCES, base.STORED, base.CALCS, base.OUTPUTS, base.FEATURES, base.RUNS, base.COLS = SOURCES, STORED, CALCS, OUTPUTS, FEATURES, RUNS, COLS
    svg = base.build()
    return (svg.replace("HOW WAR BY ROSTER IS MADE", "HOW THE MANAGERS TAB IS MADE").replace('"rw-t"', '"mc-t"')
            .replace("How WAR by roster is made: its sources, where the data is stored, the calculations in order, the roster WAR file and the pages that read it",
                     "How the Managers tab is made: its sources, where the data is stored, the calculations, the files the page reads and what the wall and the club page show"))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT}")
