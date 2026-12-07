"""Draw docs/images/players-hub/diagram.svg: where the Players hub's data comes from, where it is stored,
what the build works out and where it shows.

Run after changing a source, a stored path, a hub measure or what the Players page reads:
    python -X utf8 tools/players_hub_diagram.py
The wording here must match docs/players-hub.md; "Calc N" is section N of Calculations.txt.
The drawing code is shared with tools/roster_war_diagram.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster_war_diagram as base  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "images" / "players-hub" / "diagram.svg"

SOURCES = [
    ("Player WAR", "Calc 16", "", ["Each Player's weekly scores, games,", "points, WAR and season-end Manager"], False),
    ("Week Files", "Calc 13", "", ["Each starter's WPA in a finished", "game (2026 onward)"], True),
    ("Build Exports", "Calc 21, 32", "", ["Managers (each pickup's WAR) and", "the awards, made earlier in the", "same build"], True),
    ("Sleeper: Player List", "", "", ["Birth dates, saved weekly as", "the Player bios"], False),
    ("Sleeper: Stat History", "", "", ["Weekly stat lines, 2009 to 2021,", "fetched once by hand"], False),
]

STORED = [
    ("WAR Files", "Calc 16", "data/war/<league>/<season>.json", ["One file per league and season"], False),
    ("Game Records", "Calc 13", "data/games/", ["Forecasts and results by week"], False),
    ("Player Bios", "", "data/players/bios.json", ["One bio per fantasy Player"], False),
    ("Stat History", "", "data/history/stats/", ["One file per season and week"], False),
]

CALCS = [
    ("Spread", "Calc 33", "", ["Standard deviation of a Player's", "points in the weeks he played"], False),
    ("Season WPA", "Calc 33", "", ["His stored WPA summed over the", "season's finished games"], False),
    ("MVP Score for Everyone", "Calc 32", "", ["The awards' score, worked out for", "every Player at QB, RB, WR and TE"], False),
    ("Age Curves", "Calc 33", "", ["Points per game by age, from the same", "Players' yearly changes; from 2012"], False),
    ("Top Pickups", "Calc 33", "", ["The five with the most WAR, in each", "season and in all seasons"], False),
]

OUTPUTS = [
    ("Hub Season Files", "Calc 33", "site/data/<league>/players/<season>.json", ["Every Player: weekly points, spread,", "WPA, MVP score, WAR, Manager"], True),
    ("Hub Index", "Calc 33", "site/data/<league>/players/index.json", ["Seasons, Manager names and colours,", "pickup lists, age curves"], True),
    ("Awards and Positions Files", "Calc 17, 32", "site/data/<league>/", ["awards.json and positions/<season>.json,", "read as they are"], True),
]

FEATURES = [
    ("Players: Awards", ["Award races, playoff awards, Manager", "of the Year, All-Fantasy teams"]),
    ("Players: Standings", ["Every Player, filtered and sorted"]),
    ("Players: Charts", ["Value by rank, Steady or Streaky,", "Top Pickups, Age Curves"]),
    ("Players: Positions", ["A chart a position, a row a Manager"]),
]

RUNS = [
    ("Build", "python -m ffapp build (and every cold run's export) writes the hub files after the awards file"),
    ("Page", "/next/players.html reads the hub index and the picked season's file; Positions loads its file when opened"),
    ("Check", "tests/layout/test_next_players.py measures every piece of text on the page at seven widths (text fit)"),
]

COLS = [
    ("1. WHERE IT COMES FROM", "WAR files, the build and Sleeper", "g1", 270),
    ("2. WHERE IT IS STORED", "Records in git", "g2", 270),
    ("3. HOW IT IS CALCULATED", "Every build", "g3", 290),
    ("4. WHAT IT PRODUCES", "Derived data, deployed with the site", "g4", 300),
    ("5. WHERE IT SHOWS", "The Players tab at /next/", "g5", 280),
]


def build():
    base.SOURCES, base.STORED, base.CALCS, base.OUTPUTS, base.FEATURES, base.RUNS, base.COLS = SOURCES, STORED, CALCS, OUTPUTS, FEATURES, RUNS, COLS
    svg = base.build()
    return (svg.replace("HOW WAR BY ROSTER IS MADE", "HOW THE PLAYERS HUB IS MADE").replace('"rw-t"', '"ph-t"')
            .replace("How WAR by roster is made: its sources, where the data is stored, the calculations in order, the roster WAR file and the pages that will read it",
                     "How the Players hub is made: its sources, where the data is stored, the calculations, the hub files and the Players tab that reads them"))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT}")
