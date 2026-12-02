# Proposal

## Why

The redesigned Players tab opens on award races and every Player profile carries honours, an age and a bio line (canvas Round 11: boards R11-PlayersHub, R11-PlayerProfile, PH-Players). None of that exists as data: the league has no awards, and Sleeper's Player details (birth date, college, height, weight, experience) are not stored. This change produces both, so the two Players page changes that follow (next-players-a, next-players-b) and later the Manager pages, History and the weekly recap read one source.

## What Changes

- A new awards calculation for both leagues, for every season from 2021 (redraft) and 2022 (dynasty), written to `site/data/<league>/awards.json` by the build:
  - **Most Valuable Player:** WAR in standard deviations above the starters at the Player's position, the Player left out of his own pool. Every Player is eligible.
  - **First and Second Team All-Fantasy:** the league's lineup slots filled by WAR.
  - **Rookie of the Year** and an **All-Rookie Team**.
  - **Comeback Player** and **Most Improved**, with rules that keep them apart.
  - **12th Man:** bench points above replacement, counting only the weeks above replacement.
  - **Championship MVP** and one **Semi-Finals MVP** for each semi-final, from the winning side unless a losing-side Player clears a set margin.
  - **Manager of the Year:** WAR gained from lineup choices, trades, draft picks against expectation and pickups, added up, with wins shown beside it.
- For the season in progress the same file holds each award's **race**: the leaders, their scores and the gap. Playoff awards appear once their games are final.
- A Player award is credited to the Manager who held the Player in the season's last stored week.
- A new **Player bio** record collected from Sleeper's Player list: birth date, college, height, weight, jersey number and experience, with each Player's rookie season derived from it. Stored in `data/` and refreshed on a schedule.
- An analysis tool that prints every award for every season, for the owner to check the rules against memory before the pages are built, and to set two tunable values (the losing-side margin and the points-to-wins rate for lineup choices).
- Calculations.txt gains a section for the awards; a feature doc and diagram are added.

Out of scope: any page or control (next-players-a and next-players-b); Pickup, Steal, Bust and Trade of the Year and the Players who scored most against each Manager (next-managers); age curves and percentile rankings (calculated in the page changes from the records this change stores); Player photos (loaded from Sleeper by the pages).

## Capabilities

### New Capabilities

- `player-awards`: the season awards and award races for Players and Managers, their eligibility and tie rules, who is credited, and the exported awards file.
- `player-bios`: Sleeper's Player details kept as a durable record, and the rookie season derived from them.

### Modified Capabilities

None. Questionable statuses and the injury body part are already saved each week (injury-history 6.6 and 6.6.4), so the health card needs no new collection.

## Impact

- **Code:** new `src/ffapp/awards.py` and `src/ffapp/bios.py`; `export.py` (writes the awards file and lists it in the league index); `sync.py` and `cli.py` (bio collection); `store.py` (bio record).
- **Reads:** WAR files, roster WAR, week matchups and lineups, brackets, replacement levels, trades, draft and moves exports. None of their requirements change.
- **Data:** one new committed record under `data/players/` (about 2,000 Players, a few fields each); one new derived file per league.
- **Outside services:** one more use of Sleeper's Player list, which the refresh already downloads for statuses; no new request.
- **Docs and tests:** `Calculations.txt`, `docs/player-awards.md` with `tools/player_awards_diagram.py`, `docs/requirements.md`, `tests/test_awards.py`, `tests/test_bios.py`, `tools/awards_analysis.py`.
