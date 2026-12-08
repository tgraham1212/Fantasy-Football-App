"""Draw docs/images/player-profile/diagram.svg: where the Player profile's data comes from, where it is
stored, what the build works out and where it shows.

Run after changing a source, a stored path, a profile measure or what the Player page reads:
    python -X utf8 tools/player_profile_diagram.py
The wording here must match docs/player-profile.md; "Calc N" is section N of Calculations.txt.
The drawing code is shared with tools/roster_war_diagram.py.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import roster_war_diagram as base  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "docs" / "images" / "player-profile" / "diagram.svg"

SOURCES = [
    ("Hub Files", "Calc 33", "", ["Each Player's weekly points, WAR,", "MVP score, spread and season WPA"], True),
    ("Sleeper: Stat Lines", "", "", ["Weekly NFL stat lines and", "opponents, 2021 onward"], False),
    ("NFL Injury Reports", "", "", ["IR, PUP and Out by week (2021", "onward); Questionable from 2026"], False),
    ("Sleeper: Matchups", "", "", ["Who held and who started each", "Player each week; his points"], False),
    ("Sleeper: Transactions", "", "", ["Claims, bids, pickups, drops and", "trades, each with its time"], False),
    ("Build Exports", "Calc 13, 21, 25, 28, 31, 32", "", ["WAR by roster, Managers, draft,", "trades, awards and the week files"], True),
    ("Sleeper: Player List", "", "", ["Birth date, college, height,", "weight (the Player bios)"], False),
]

STORED = [
    ("WAR Files", "Calc 16", "data/war/<league>/<season>.json", ["One file per league and season"], False),
    ("Stat Lines", "", "data/stats/<season>/", ["One file per week"], False),
    ("Injury Records", "", "data/injury-reports/, data/injuries/", ["Reports by season; status by week"], False),
    ("League Records", "", "data/leagues/<league>/<season>/", ["Matchups, rosters, settings,", "transactions, drafts, brackets"], False),
    ("Player Bios", "", "data/players/bios.json", ["One bio per fantasy Player"], False),
]

CALCS = [
    ("Floor, Ceiling, Consistency", "Calc 34", "", ["20th and 80th percentile of weekly", "points; spread over points per game"], False),
    ("Rating Percentiles and Tiers", "Calc 34", "", ["Against his position, 6 or more weeks", "played; Elite to Poor"], False),
    ("NFL Stat Percentiles", "Calc 34", "", ["A list for each position, against", "6 or more games"], False),
    ("Health Record", "Calc 34", "", ["Five states a week from the reports", "and the games he played"], False),
    ("Season Rows and Game Lines", "Calc 34", "", ["A row for each Manager and free agent", "weeks; a line a week with playoffs"], False),
    ("Honours and Sentence Facts", "Calc 34", "", ["Awards, team places and titles; up to", "two facts by a fixed order"], False),
    ("Journey and Stints", "Calc 35", "", ["An event for each move and honour,", "checked against the weekly rosters"], False),
    ("Record Against Managers", "Calc 35", "", ["Started Meaningful Games by opponent;", "each game against his season average"], False),
]

OUTPUTS = [
    ("Profile Files", "Calc 34", "site/data/<league>/players/p/<id>.json", ["One a Player: every number the", "page shows, already worked out"], True),
    ("Name List", "", "site/data/<league>/players/names.json", ["Id, name, position and NFL team,", "for Find a Player"], True),
    ("Hub Index", "Calc 33", "site/data/<league>/players/index.json", ["Manager names and colours"], True),
]

FEATURES = [
    ("Player: Top Bar", ["Photo, facts, Manager, this week's", "status, medals, Find a Player"]),
    ("Player: Profile Tab", ["Personal Details, Fantasy Ratings,", "Summary, Percentile Rankings,", "Status and Health, Stats"]),
    ("Player: Game Log Tab", ["Every week of a season; regular", "season or playoffs"]),
    ("Player: League Journey Tab", ["Every event, oldest first, with", "links to trades, drafts and seasons"]),
    ("Player: Against Managers Tab", ["Starts, points and record against", "each Manager; rows open their games"]),
    ("Player: Compare Tab", ["Three Players side by side; bars", "placed and coloured by percentile"]),
    ("Every /next/ Page", ["Player names link to the profile"]),
]

RUNS = [
    ("Build", "python -m ffapp build (and every cold run's export) writes the profile files after the hub files"),
    ("Page", "/next/player.html?id=<Player> reads his file, the hub index, the name list and, on Compare, each picked Player's file"),
    ("Check", "tools/player_profile_check.py compares the journey with the weekly rosters and each started game with the Game Log"),
]

COLS = [
    ("1. WHERE IT COMES FROM", "Hub files, the build and Sleeper", "g1", 270),
    ("2. WHERE IT IS STORED", "Records in git", "g2", 280),
    ("3. HOW IT IS CALCULATED", "Every build", "g3", 300),
    ("4. WHAT IT PRODUCES", "Derived data, deployed with the site", "g4", 300),
    ("5. WHERE IT SHOWS", "The Player page at /next/", "g5", 280),
]


def build():
    base.SOURCES, base.STORED, base.CALCS, base.OUTPUTS, base.FEATURES, base.RUNS, base.COLS = SOURCES, STORED, CALCS, OUTPUTS, FEATURES, RUNS, COLS
    svg = base.build()
    return (svg.replace("HOW WAR BY ROSTER IS MADE", "HOW THE PLAYER PROFILE IS MADE").replace('"rw-t"', '"pp-t"')
            .replace("How WAR by roster is made: its sources, where the data is stored, the calculations in order, the roster WAR file and the pages that will read it",
                     "How the Player profile is made: its sources, where the data is stored, the calculations, the profile files and the Player page that reads them"))


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build(), encoding="utf-8")
    print(f"wrote {OUT}")
