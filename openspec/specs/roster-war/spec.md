# roster-war Specification

## Purpose

WAR credited to the Managers who actually held each Player: week by week on the roster (main) and in the starting lineup, with each Manager's season and position totals, the share earned on no roster, each Player's titles, and the club score and tiers that rank a Manager's Players. Exported per league for the redesigned Manager and History pages (canvas boards R7-Players, R7-Overview and R8-History; F-Decisions "WAR split by roster" and "Club score and tiers").

## Requirements

### Requirement: 3.3.9 WAR by roster
Each active week of a Player's season WAR SHALL be credited to the Manager whose matchup roster held the Player that week, in any roster slot.

**Rationale:** Owner decision 2026-11-29: a week on the roster (starter, bench, IR or taxi) is the main credit rule, the same weeks the move windows and Best Player All-Time already count (Calculations.txt section 31).
**Traces to:** 3.3; 4.5.8
**Verified by:** Test: `tests/test_roster_war.py::test_mid_season_trade_splits_war`

#### Scenario: Traded in week 6
- **WHEN** a running back earned 0.9 WAR in weeks 1 to 5 on Manager A's roster and 1.4 WAR in weeks 6 to 14 on Manager B's
- **THEN** that season Manager A is credited 0.9 WAR and Manager B 1.4 WAR for him, within 0.01

### Requirement: 3.3.9.1 WAR in started weeks
Beside each roster credit, the system SHALL record the WAR from the weeks the Player was in that Manager's starting lineup.

**Rationale:** Owner decision 2026-11-29: the started figure is stored beside the main one.
**Traces to:** 3.3.9
**Verified by:** Test: `tests/test_roster_war.py::test_bench_week_counts_on_roster_not_started`

#### Scenario: Benched for a big week
- **WHEN** a wide receiver earned 0.3 WAR in a week he sat on Manager A's bench and 1.0 WAR over the weeks A started him
- **THEN** Manager A's roster credit for him is 1.3 WAR and the started credit is 1.0 WAR, within 0.01

### Requirement: 3.3.9.2 Free-agent share
WAR from a Player's active weeks on no roster SHALL be recorded as his free-agent share, so that his roster credits plus that share equal his season WAR within 0.01.

**Traces to:** 3.3.9; 3.3.2.1
**Verified by:** Test: `tests/test_roster_war.py::test_shares_add_up_to_season_war`

#### Scenario: Unrostered for two weeks
- **WHEN** a tight end earned −0.2 WAR in two weeks on no roster and 0.6 WAR on Manager C's roster, 0.4 WAR for the season
- **THEN** his free-agent share is −0.2 and the shares add up to 0.4

### Requirement: 3.3.9.3 Manager totals
Each Manager SHALL have a roster WAR total for every season and for all seasons, each also split by Player position.

**Rationale:** Board R7-Players: WAR by position over all seasons, and season-by-season totals.
**Traces to:** 3.3.9
**Verified by:** Test: `tests/test_roster_war.py::test_manager_totals_by_position`

#### Scenario: Position totals
- **WHEN** a Manager's running backs earned 9.0 WAR in 2025 and 5.4 WAR in 2026 on the roster
- **THEN** that Manager's RB total is 9.0 for 2025, 5.4 for 2026 and 14.4 for all seasons

### Requirement: 3.3.9.4 Season-end place
A Player's credit SHALL carry the Manager's final place for that season only when he was on that Manager's roster in the season's last stored matchup week.

**Rationale:** A place belongs to the roster that finished the season, so a Player traded away mid-season takes no part in it.
**Traces to:** 3.3.9; 4.5.2
**Verified by:** Test: `tests/test_roster_war.py::test_title_goes_to_end_of_season_roster`

#### Scenario: Traded before the title
- **WHEN** a quarterback was traded from the eventual champion to the 7th place team in week 9 and stayed there
- **THEN** his credit with the 7th place team carries place 7 and his credit with the champion carries no place

### Requirement: 3.3.9.5 Player titles
Each Player SHALL list his titles: the seasons he ended on the champion's roster, with that Manager.

**Rationale:** Board R8-History: Players with the most titles.
**Traces to:** 3.3.9; 3.3.9.4; 4.5.2
**Verified by:** Test: `tests/test_roster_war.py::test_title_goes_to_end_of_season_roster`

#### Scenario: Two titles
- **WHEN** a running back ended 2023 on Manager A's champion roster and 2025 on Manager B's
- **THEN** his titles list 2023 with Manager A and 2025 with Manager B

### Requirement: 3.3.9.6 Club score
Each Manager-Player pair SHALL have a club score: its roster WAR over all seasons, plus 0.5 per season times his share of the team's meaningful games, plus a place bonus per season ended on a 1st, 2nd or 3rd place roster (3.3.9.6.4).

**Rationale:** Board F-Decisions (Calculations.txt section 31); owner decision 2026-11-29 prorates the season half point (3.3.9.6.3).
**Traces to:** 3.3.9; 3.3.9.4
**Verified by:** Test: `tests/test_roster_war.py::test_club_score`

#### Scenario: Three seasons and a title
- **WHEN** a wide receiver earned 4.2 WAR over three full seasons on one roster, starting every week, and ended one of them on that Manager's champion roster
- **THEN** the pair's club score is 4.2 + 1.5 + 1.5 = 7.2

### Requirement: 3.3.9.6.1 Club tiers
Each pair SHALL take the highest of the tiers Legend, Icon and Favorite whose rule it meets (3.3.9.6.1.5 to 3.3.9.6.1.7), each rule counted from the pair's seasons on the roster.

**Rationale:** Owner decision 2026-12-08: one club score cannot tell five average seasons from two great ones, so the tiers count seasons. The club score stays as a number.
**Traces to:** 3.3.9.6
**Verified by:** Test: `tests/test_roster_war.py::test_club_tiers`

#### Scenario: Score between cutoffs
- **WHEN** a pair's club score would have passed the Legend cutoff used before 2026-12-08 and it has two elite seasons in a dynasty league
- **THEN** it is an Icon: the club score no longer sets a tier

#### Scenario: Meets two rules
- **WHEN** a pair meets the Icon rule and the Favorite rule
- **THEN** it is an Icon

#### Scenario: Meets none
- **WHEN** a pair has one counted season with no elite season and no honour
- **THEN** it has no tier

### Requirement: 3.3.9.6.1.1 DEF and K without a tier
Pairs whose Player is a DEF or K SHALL carry their club score with no tier.

**Rationale:** Owner rule: DEF and K never count toward Player top lists or Club legend tiers.
**Traces to:** 3.3.9.6.1
**Verified by:** Test: `tests/test_roster_war.py::test_def_and_k_have_no_tier`

#### Scenario: Long-held defence
- **WHEN** a defence's pair reaches a club score of 9.0
- **THEN** the pair keeps the score 9.0 and has no tier

### Requirement: 3.3.9.7 Roster WAR file exported
The build SHALL write, per league, a roster WAR file holding the credits, Manager totals, free-agent shares, titles, club scores and tiers for every season with a WAR file, the current season through its latest scored week.

**Traces to:** 3.3.9; 6
**Verified by:** Test: `tests/test_roster_war.py::test_export_covers_every_war_season`

#### Scenario: Dynasty in week 12
- **WHEN** the build runs for dynasty with WAR files for 2022 to 2026 and 2026 scored through week 11
- **THEN** the roster WAR file covers 2022 to 2026, with 2026 credits through week 11

### Requirement: 3.3.9.7.1 Repeatable roster WAR file
Re-running the build on unchanged data SHALL write the same roster WAR file apart from its timestamp.

**Traces to:** 3.3.9.7
**Verified by:** Test: `tests/test_roster_war.py::test_export_is_deterministic`

#### Scenario: Re-run
- **WHEN** the build runs twice on the same data
- **THEN** both roster WAR files match apart from their timestamps

### Requirement: 3.3.9.6.2 Club tier analysis
The tier rules SHALL come from an analysis reporting, for each candidate rule set, the pairs per tier in each league and for each Manager.

**Rationale:** Roadmap item: the tiers need an analysis before next-managers. Redone on 2026-12-08 for the season-count rules.
**Traces to:** 3.3.9.6; 3.3.9.6.1
**Verified by:** Analysis: `tools/club_tiers_analysis.py`, its report and the owner's approval recorded in `openspec/changes/archive/2026-12-08-next-managers-a/notes.md`

#### Scenario: Cutoffs chosen
- **WHEN** the analysis reports the tier counts and the Legends for each candidate rule set
- **THEN** the chosen rules are written into Calculations.txt section 31 and used by the build

### Requirement: 3.3.9.6.3 Meaningful games share
A Player's season share SHALL be the team's meaningful games played with him on its matchup roster divided by its meaningful games played: regular-season games and the bracket games the shared bracket shows.

**Rationale:** Owner decision 2026-11-29; no 5th place or consolation games (Calculations.txt section 31).
**Traces to:** 3.3.9.6; 2.12.6.1.4
**Verified by:** Test: `tests/test_roster_war.py::test_season_share_is_prorated`

#### Scenario: Picked up at mid-season
- **WHEN** a team played 14 regular-season games and 3 winners-bracket games, and a running back was on its roster for the last 7 regular-season games and all 3 playoff games
- **THEN** his share is 10 / 17 and the season adds 0.5 × 10 / 17 = 0.29 to the pair's club score, within 0.01

#### Scenario: Consolation games left out
- **WHEN** a team missed the playoffs in a consolation-bracket league and played 2 consolation games
- **THEN** the denominator is its 14 regular-season games

### Requirement: 3.3.9.6.4 Place bonus
A season ended on a 1st, 2nd or 3rd place roster SHALL add 1.5, 1.0 or 0.5 times the Player's season share times the share of his regular-season roster weeks he started.

**Rationale:** Owner decision 2026-11-29 after the sensitivity analysis: a flat bonus gave final-week pickups as much as the core Players, and halved values let WAR lead.
**Traces to:** 3.3.9.6; 3.3.9.6.3; 3.3.9.4
**Verified by:** Test: `tests/test_roster_war.py::test_place_bonus_scales_with_share_and_starts`

#### Scenario: Mid-season pickup on the champion
- **WHEN** a receiver was on the champion's roster for 10 of its 17 meaningful games and started 4 of his 7 regular-season weeks there
- **THEN** the title adds 1.5 × 10 / 17 × 4 / 7 = 0.50 to the pair's club score, within 0.01

#### Scenario: Final-week pickup
- **WHEN** a Player joined the champion only for the final and never started a regular-season week there
- **THEN** the title adds nothing to the pair's club score

### Requirement: 3.3.9.6.1.2 Counted season
A season SHALL count toward a pair's tier when the Player was on that Manager's matchup roster for at least half of the team's meaningful games that season.

**Rationale:** A week or two on a roster is not a season with the club. The share is the one the club score uses (3.3.9.6.3).
**Traces to:** 3.3.9.6.1; 3.3.9.6.3
**Verified by:** Test: `tests/test_roster_war.py::test_counted_seasons`

#### Scenario: Traded in Week 10
- **WHEN** a Player joins a roster for 6 of its 15 meaningful games
- **THEN** that season is not counted for the pair, and a Player there for 8 of 15 has it counted

### Requirement: 3.3.9.6.1.3 Elite and solid seasons
A counted season with positive roster WAR SHALL be solid when the Player's rank at his position by season WAR is within the league's starting spots for the position, and elite when it is within the top third of them (rounded down) or he made an All-Fantasy Team or won MVP for that Manager.

**Rationale:** Owner decision 2026-12-08: the top third of starting spots is fair across positions.
**Traces to:** 3.3.9.6.1; 3.7
**Verified by:** Test: `tests/test_roster_war.py::test_elite_and_solid_seasons`

#### Scenario: Running back
- **WHEN** a league starts two running backs on each of 12 teams and a back ranks 8th, then 9th
- **THEN** the first season is elite and solid, and the second is solid only

#### Scenario: Tight end
- **WHEN** a tight end ranks 5th in a league that starts one on each of 12 teams
- **THEN** the season is solid and not elite

### Requirement: 3.3.9.6.1.4 Great season
A counted season SHALL be great when it is elite, or the Player won MVP, a First Team place or Championship MVP for that Manager, or the team won the title with him in its starting lineup for at least half of his roster weeks.

**Rationale:** Owner's wording 2026-12-08: "great accomplishments (champion, MVP, All-Fantasy team)". One season counts once, however many honours it holds.
**Traces to:** 3.3.9.6.1; 3.7
**Verified by:** Test: `tests/test_roster_war.py::test_great_seasons`

#### Scenario: MVP and First Team in one season
- **WHEN** a Player wins MVP and a First Team place in the same season
- **THEN** the pair has one great season

### Requirement: 3.3.9.6.1.5 Legend
A pair SHALL be a Legend with at least 3 counted seasons and at least 3 elite seasons in a dynasty league, and at least 3 counted seasons and at least 2 elite seasons in a redraft league.

**Rationale:** Owner 2026-12-08: jersey retirement level, and rare. Few redraft Players stay three seasons.
**Traces to:** 3.3.9.6.1; 3.3.9.6.1.3
**Verified by:** Test: `tests/test_roster_war.py::test_legend_rule`

#### Scenario: Two elite seasons in five
- **WHEN** a dynasty pair has five counted seasons, two of them elite
- **THEN** it is not a Legend

### Requirement: 3.3.9.6.1.6 Icon
A pair SHALL be an Icon with at least 2 great seasons, or with a long stay, at least 2 solid seasons and roster WAR of at least 1.5 in dynasty and 1.0 in redraft, a long stay being 4 counted seasons in dynasty and 3 in redraft.

**Rationale:** Owner 2026-12-08: a long time as a good Player, or great accomplishments in a short time.
**Traces to:** 3.3.9.6.1; 3.3.9.6.1.4
**Verified by:** Test: `tests/test_roster_war.py::test_icon_rule`

#### Scenario: One MVP season
- **WHEN** a pair has one counted season, in which the Player won MVP
- **THEN** it is a Favorite, not an Icon

#### Scenario: A long stay just above zero
- **WHEN** a dynasty pair has five counted seasons, two of them solid, and 0.31 roster WAR
- **THEN** it is not an Icon

### Requirement: 3.3.9.6.1.7 Favorite
A pair SHALL be a Favorite with a long stay and roster WAR above zero, or with at least 2 counted seasons and an elite season, or with a season in which the Player won MVP, a First Team place or Championship MVP for that Manager.

**Rationale:** Owner 2026-12-08: the long-time utility Player, and Players on their way up.
**Traces to:** 3.3.9.6.1; 3.3.9.6.1.3
**Verified by:** Test: `tests/test_roster_war.py::test_favorite_rule`

#### Scenario: Five seasons around average
- **WHEN** a dynasty pair has five counted seasons and 0.31 roster WAR
- **THEN** it is a Favorite

#### Scenario: A title only
- **WHEN** a pair has one counted season, a title as a starter, and no elite season or honour of his own
- **THEN** it has no tier

### Requirement: 3.3.9.6.1.8 One step from a tier
For each pair that would reach a higher tier with one more elite season, the build SHALL write that tier with the pair.

**Rationale:** The club page names the Player nearest the next tier (4.16.4.3); with season-count rules "nearest" is one elite season away.
**Traces to:** 3.3.9.6.1; 4.16.4.3
**Verified by:** Test: `tests/test_roster_war.py::test_one_step_from_a_tier`

#### Scenario: Two elite seasons in four
- **WHEN** a dynasty Icon has four counted seasons, two of them elite
- **THEN** the pair is marked one elite season from Legend

### Requirement: 3.3.9.3.1 Season roster rank
For each season, the roster WAR file SHALL record each Manager's rank by that season's total roster WAR among the Managers who held a roster that season, 1 for the highest.

**Rationale:** Board "Manager: Players tab": each season's heading in the WAR grid reads the roster's rank, such as "Roster 7th".
**Traces to:** 3.3.9.3
**Verified by:** Test: `tests/test_roster_war.py::test_season_roster_rank`

#### Scenario: Twelve rosters
- **WHEN** twelve Managers held a roster in 2025
- **THEN** their 2025 ranks run 1 to 12, the highest WAR first

#### Scenario: A Manager who joined later
- **WHEN** a Manager held no roster in 2022
- **THEN** that Manager has no 2022 rank
