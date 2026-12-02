"""Draw docs/images/player-awards/diagram.svg: where the season awards and the Player bios come from, where
the data is stored, how the awards are worked out and where they will show.

Run after changing a source, a stored path, an award's rule or what reads the awards file:
    python -X utf8 tools/player_awards_diagram.py
The wording here must match docs/player-awards.md; "Calc N" is section N of Calculations.txt.
The drawing code is shared with tools/roster_war_diagram.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster_war_diagram as base  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "images" / "player-awards" / "diagram.svg"

SOURCES = [
    ("Player WAR", "Calc 16", "", ["Season WAR, games, points, replacement", "levels and the opponent spread"], False),
    ("Sleeper: League Data", "", "", ["Weekly rosters, starters and Player", "points; the winners bracket"], False),
    ("Sleeper: Player List", "", "", ["Birth date, college, height, weight,", "number, experience (weekly save)"], False),
    ("Build Exports", "Calc 21, 25, 28, 31", "", ["Roster WAR, trades, draft and", "managers (moves), made earlier", "in the same build"], True),
]

STORED = [
    ("WAR Files", "Calc 16", "data/war/<league>/<season>.json", ["One file per league and season"], False),
    ("League Data", "", "data/leagues/", ["One folder per league and season"], False),
    ("Roster Groups", "", "data/games/", ["IR and taxi by week, from", "Week 10 of 2026"], False),
    ("Player Bios", "", "data/players/bios.json", ["One bio per fantasy Player, with", "his rookie season, kept for good"], False),
]

CALCS = [
    ("MVP Score", "Calc 32", "", ["WAR in standard deviations above the", "position's starter pool, the Player", "himself left out"], False),
    ("Teams and Season Awards", "Calc 32", "", ["All-Fantasy by lineup slot; Rookie,", "All-Rookie, Comeback, Most Improved"], False),
    ("12th Man and Playoff MVPs", "Calc 32", "", ["Points above the replacement level:", "good bench weeks; best starter of the", "final and of each semi-final"], False),
    ("Manager of the Year", "Calc 32", "", ["Lineup choices x wins per point", "+ trades + draft picks + pickups,", "all in WAR"], False),
    ("Credit and Races", "Calc 32", "", ["Season-end Manager; five leaders and", "the gap for the season in progress"], False),
]

OUTPUTS = [
    ("Awards File", "Calc 32", "site/data/<league>/awards.json", ["Per season: status, every award's", "leaders, teams, playoff MVPs, Manager", "of the Year; per Player: honours"], True),
]

FEATURES = [
    ("Players Hub (next-players-a)", ["Award races, All-Fantasy teams"]),
    ("Player Profile (next-players-b)", ["Honours, age and bio line"]),
    ("Manager Pages (next-managers)", ["Manager of the Year, credited awards"]),
]

RUNS = [
    ("Build", "python -m ffapp build (and every cold run's export) writes the awards file from the stored data"),
    ("Refresh", "the snapshot step saves the Player bios from the Player list it already downloads, at most once in 7 days"),
    ("Analysis", "python -X utf8 tools/awards_analysis.py prints every award's leaders and the rule variants as a CSV"),
]

COLS = [
    ("1. WHERE IT COMES FROM", "WAR files, Sleeper and the build", "g1", 270),
    ("2. WHERE IT IS STORED", "Records in git; rebuilt files in the build cache", "g2", 270),
    ("3. HOW IT IS CALCULATED", "In this order, every build", "g3", 290),
    ("4. WHAT IT PRODUCES", "Derived data, deployed with the site", "g4", 300),
    ("5. WHERE IT WILL SHOW", "/next/ pages still to come", "g5", 280),
]


def build():
    base.SOURCES, base.STORED, base.CALCS, base.OUTPUTS, base.FEATURES, base.RUNS, base.COLS = SOURCES, STORED, CALCS, OUTPUTS, FEATURES, RUNS, COLS
    svg = base.build()
    return (svg.replace("HOW WAR BY ROSTER IS MADE", "HOW THE SEASON AWARDS ARE MADE").replace('"rw-t"', '"pa-t"')
            .replace("How WAR by roster is made: its sources, where the data is stored, the calculations in order, the roster WAR file and the pages that will read it",
                     "How the season awards are made: their sources, where the data is stored, the calculations in order, the awards file and the pages that will read it"))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT}")
