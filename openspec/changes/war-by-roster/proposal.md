# Proposal

## Why

The redesign's Manager and History pages count a Player's WAR toward the Managers who actually had him:
- **R7-Players:** "WAR earned on this roster" season by season, WAR by position, and cumulative WAR;
- **R7-Overview:** Club legends with tiers;
- **R8-History:** Players with the most titles.

The WAR files can't answer this yet. Each Player-season goes whole to one `owner`: the end-of-season or current holder. That misplaces a lot:
- **Dynasty:** 349 of 2,793 Player-seasons were on two or more rosters, and 76.6 WAR goes to the wrong Manager.
- **Redraft:** 461 of 3,632 Player-seasons, and 94.6 WAR.

The F-Decisions board lists "WAR split by roster" and "Club score and tiers" as new calculations. The tier cutoffs are still open on the roadmap and must be set before next-managers. The week-by-week split already exists in `managers.py`, which uses it for Best Player All-Time and Trades. This change turns it into one shared export.

The owner decided (2026-11-29):
- **Credit rule:** a week counts for the Manager whose roster held the Player that week, in any slot (starter, bench, IR or taxi). That is the main figure. WAR from the weeks he started is stored beside it.
- **Club score:** computed in this change. A cutoff analysis across every Manager-Player pair proposes the Legend, Icon and Favorite cutoffs, and the owner approves them before apply finishes.
- **Old site:** unchanged. Its Player WAR page keeps the end-of-season Manager. Only `/next/` pages will read the split.

## What Changes

- **Roster WAR export (new).** `python -m ffapp build` writes `site/data/<league>/roster-war.json`: derived, not committed. It holds:
  - **Per Manager, per Player, per season:**
    - WAR in the weeks on the roster (main);
    - WAR in the weeks started;
    - weeks on the roster and weeks started;
    - the Manager's final place that season, if the Player was on the roster at the season's end.
  - **Per Manager:**
    - the season total;
    - WAR by position, by season and for all seasons.
  - **Per Player, per season:** his WAR split across every roster that held him, plus the WAR from weeks on no roster (free agent).
  - **Titles:** each Player's championships, meaning seasons he ended on the champion's roster.
- **Club score (new calculation).** For each Manager-Player pair, summed over seasons:
  - WAR on the roster;
  - 0.5 per season, prorated by the Player's share of the team's meaningful games (owner, 2026-11-29: the regular season, the winners bracket without the 5th place game, the toilet bowl without its 3rd and 5th place games);
  - a place bonus of 1.5, 1 or 0.5 for a season he ended on a 1st, 2nd or 3rd place roster, times that games share and the share of his roster weeks he started (owner, after the sensitivity analysis).

  Tiers use per-league cutoffs (Legend / Icon / Favorite): dynasty 6 / 3 / 1.5, redraft 4 / 2.5 / 1.5. DEF and K get a score but no tier, following the owner's rule that they never count toward Player top lists or Club legend tiers.
- **Tier cutoff analysis.** A script reports:
  - the spread of club scores in both leagues;
  - how many pairs and which Players each candidate cutoff set would put in each tier, per Manager and per league.

  The owner picks the cutoffs, which are then stored in the code and documented.
- **Docs and calculations:**
  - `Calculations.txt` gains a section, "31. WAR by Roster and Club Score";
  - a new feature doc, `docs/roster-war.md`, with its diagram.

## Capabilities

### New Capabilities
- `roster-war`: WAR credited by roster week (main) and by started week, Manager season and position totals, the free-agent share, Player titles, the club score and tiers, and the `roster-war.json` export. New requirement 3.3.9 and its children, under Player WAR (3.3) and tracing to the move windows (4.5.8) and final places (4.5.2).

### Modified Capabilities
None. The WAR files, `managers.json`, `trades.json` and the old site keep their behaviour.

### Requirements This Redesign Replaces (recorded, not changed here)
None. The old Player WAR page's end-of-season `owner` (player-war 3.3.8, war-leaderboard-page) stays while the old site is live. next-managers and the History changes will read `roster-war.json` instead.

## Impact

- **Backend:**
  - new `src/ffapp/roster_war.py`. It builds the export from the WAR files and the weekly matchup rosters, reusing `managers.weekly_war`, `managers.roster_weeks` and `managers.roster_owners`, with final places from `managers.json`'s places logic;
  - the export is wired into `src/ffapp/export.py` (league index entry `roster_war`).
- **Tools:**
  - `tools/club_tiers_analysis.py`: the cutoff analysis report, run once during apply. The report goes to the owner and is not committed as data;
  - `tools/roster_war_diagram.py`.
- **Tests:**
  - new `tests/test_roster_war.py` (synthetic seasons: a mid-season trade, a bench week, a free-agent gap, an end-of-season title, DEF and K without a tier, deterministic output);
  - `tests/test_feature_docs.py` registers the new files.
- **Docs:**
  - `Calculations.txt` section 31;
  - `docs/roster-war.md` and its diagram;
  - the requirements diagram redrawn;
  - an inspection-checklist review for `roster-war`.
- **Unchanged:** the WAR files, the old site, every `/next/` page (no page reads the file yet), the refresh schedule and the stored data.
- **Context budget:**
  - files read: about 25k tokens (`war.py` export parts, `managers.py` windows and places, `export.py` league index, `tests/test_managers.py` fixtures);
  - files written: about 20k.
