# player-awards Specification

## Purpose

The league's season awards for Players and Managers, and the award races of the season in progress: who is eligible, how each is scored, how ties fall, which Manager is credited, and the file the build exports for the redesigned Players, Manager and History pages (canvas boards R11-PlayersHub and R11-PlayerProfile).

## Requirements

### Requirement: 3.7 Season awards
For each stored season of each configured league, the system SHALL name the winners of the awards this capability defines.

**Rationale:** Owner decisions 2026-12-01 (Players explore): the award list, and awards worked out for every season back to 2021.
**Traces to:** 3
**Verified by:** Test: `tests/test_awards.py::test_every_finished_season_has_every_award`

#### Scenario: A finished season
- **WHEN** the redraft league's 2023 season is stored through its championship game
- **THEN** that season has a Most Valuable Player, two All-Fantasy teams, a Rookie of the Year, an All-Rookie Team, a Comeback Player, a Most Improved Player, a 12th Man, a Championship MVP, two Semi-Finals MVPs and a Manager of the Year

### Requirement: 3.7.1 MVP score
Each quarterback, running back, wide receiver and tight end with a season WAR SHALL get an MVP score to 0.01: his WAR minus the mean WAR of his position's starter pool, divided by that pool's standard deviation.

**Rationale:** Raw WAR named a running back MVP in each of the dynasty league's five seasons; the score spreads the award across positions (owner decision 2026-12-01).
**Traces to:** 3.7; 3.3
**Verified by:** Test: `tests/test_awards.py::test_mvp_score_is_war_in_pool_standard_deviations`

#### Scenario: Score against the pool
- **WHEN** a wide receiver has 2.45 WAR and his starter pool has a mean of 0.69 WAR and a standard deviation of 0.40
- **THEN** his MVP score is 4.40, within 0.01

### Requirement: 3.7.1.1 Starter pool
A Player's starter pool SHALL be the highest season WARs at his position other than his own, numbering the league's starting slots for that position times its number of teams.

**Rationale:** Owner decision 2026-12-01: the pools are small, so one Player's own WAR moves the mean and the spread; flex slots belong to no one position.
**Traces to:** 3.7.1
**Verified by:** Test: `tests/test_awards.py::test_pool_leaves_the_player_out`

#### Scenario: Twelve teams, two running back slots
- **WHEN** a 12-team league starts two running backs and a running back ranks 1st at his position by WAR
- **THEN** his pool is the running backs ranked 2nd to 25th by WAR

### Requirement: 3.7.1.2 Most Valuable Player
The Most Valuable Player of a season SHALL be the Player with the highest MVP score, on a league roster or not, the higher WAR winning a tie.

**Traces to:** 3.7.1
**Verified by:** Test: `tests/test_awards.py::test_mvp_is_the_highest_score_with_war_breaking_ties`

#### Scenario: Two positions compared
- **WHEN** a wide receiver scores 4.39 and a running back with more WAR scores 3.66
- **THEN** the wide receiver is the Most Valuable Player

### Requirement: 3.7.2 All-Fantasy teams
The First and Second Team All-Fantasy SHALL each fill the league's starting slots with the eligible Player of highest season WAR not yet chosen, the first team choosing every slot before the second.

**Rationale:** The slots are the league's own, so the redraft league's team has a kicker and the dynasty league's has none. A flex slot is filled after the position slots.
**Traces to:** 3.7; 3.3
**Verified by:** Test: `tests/test_awards.py::test_all_fantasy_teams_follow_the_lineup_slots`

#### Scenario: Flex goes to the best Player left
- **WHEN** the first team's position slots hold the two running backs of highest WAR and the third running back has more WAR than every remaining wide receiver and tight end
- **THEN** the third running back takes the first team's flex slot and the fourth running back leads the second team

### Requirement: 3.7.3 Rookie of the Year
The Rookie of the Year SHALL be the Player with the highest season WAR among Players in their rookie season (6.8.1), team defences excluded.

**Traces to:** 3.7; 6.8.1
**Verified by:** Test: `tests/test_awards.py::test_rookie_of_the_year_is_the_best_first_season_war`

#### Scenario: A veteran has more WAR
- **WHEN** a 2026 rookie has 0.90 WAR, another has 0.75 and a third-season Player has 3.56
- **THEN** the 0.90 WAR rookie is the 2026 Rookie of the Year

### Requirement: 3.7.3.1 All-Rookie Team
The All-Rookie Team SHALL hold the rookies with the most season fantasy points at one quarterback, two running back, two wide receiver and one tight end slot.

**Rationale:** Few rookies finish above replacement, so points rank them more usefully than WAR (6 of 29 dynasty rookies were above zero WAR through Week 12 of 2026).
**Traces to:** 3.7.3
**Verified by:** Test: `tests/test_awards.py::test_all_rookie_team_ranks_by_points`

#### Scenario: Below replacement but most points
- **WHEN** the rookie quarterback with the most points has −0.30 WAR
- **THEN** he holds the All-Rookie Team's quarterback slot

### Requirement: 3.7.4 Comeback Player
The Comeback Player SHALL be the Player with the highest season WAR among those who played 8 or fewer games in the previous season and had 1.0 WAR or more in an earlier season.

**Rationale:** The earlier-season condition separates a return from injury from a first good season, which Most Improved covers.
**Traces to:** 3.7; 3.3
**Verified by:** Test: `tests/test_awards.py::test_comeback_needs_a_short_season_and_an_earlier_good_one`

#### Scenario: Short season without an earlier good one
- **WHEN** Player A had 4 games last season and 1.8 WAR two seasons ago, and Player B had 6 games last season and no season at 1.0 WAR
- **THEN** Player A is eligible and Player B is not

### Requirement: 3.7.5 Most Improved
The Most Improved Player SHALL be the Player with the largest gain in season WAR over the previous season among those in their third season or later with 10 or more games in both seasons, that season's Comeback Player excluded.

**Rationale:** Second-season Players improve as a rule. WAR gain was chosen over MVP-score gain on 2026-12-02: the score gain named that season's MVP in 7 of 11 seasons.
**Traces to:** 3.7; 3.3
**Verified by:** Test: `tests/test_awards.py::test_most_improved_rules`

#### Scenario: Largest gain
- **WHEN** a fourth-season running back went from 0.20 WAR in 11 games to 2.49 WAR in 11 games, the largest gain among eligible Players
- **THEN** he is the Most Improved Player with a gain of 2.29

### Requirement: 3.7.6 12th Man
The 12th Man SHALL be the Player with the largest season total, to 0.1 point, of points above his position's season replacement level over the weeks he sat on a Manager's bench, a week below that level counting as zero.

**Rationale:** Raw bench points named three quarterbacks; good weeks only was chosen 2026-12-01.
**Traces to:** 3.7; 3.5
**Verified by:** Test: `tests/test_awards.py::test_twelfth_man_counts_good_bench_weeks_only`

#### Scenario: A poor week counts as zero
- **WHEN** a running back's replacement level is 8.0 points and he scores 20.0, 3.0 and 14.0 in three weeks on a bench
- **THEN** his total is 18.0 points

### Requirement: 3.7.6.1 Bench weeks
A bench week SHALL be a week the Player was on a Manager's matchup roster outside the starting lineup, the injured reserve slot and the taxi squad.

**Traces to:** 3.7.6; 2.11
**Verified by:** Test: `tests/test_awards.py::test_ir_and_taxi_weeks_are_not_bench_weeks`

#### Scenario: A week in the injured reserve slot
- **WHEN** a Player scores 25.0 points in a week he is in a Manager's injured reserve slot
- **THEN** that week adds nothing to his 12th Man total

### Requirement: 3.7.7 Playoff game MVP
For the championship game and each semi-final of the winners bracket, the system SHALL name as the game's MVP the winning side's starter with the most points above his position's season replacement level.

**Rationale:** Owner decisions 2026-12-01: one Championship MVP and one Semi-Finals MVP for each semi-final, two a season.
**Traces to:** 3.7; 3.5
**Verified by:** Test: `tests/test_awards.py::test_playoff_mvps_come_from_the_winning_side`

#### Scenario: Two semi-finals and a final
- **WHEN** a season's winners bracket is final
- **THEN** the season has one Championship MVP and two Semi-Finals MVPs, each a starter of that game's winner

### Requirement: 3.7.7.1 Losing-side MVP
A losing-side starter SHALL be named a playoff game's MVP when his points above replacement exceed the best winning-side starter's by 15.0 points or more.

**Rationale:** Owner decisions 2026-12-01 and 2026-12-02: the award comes from the winning side except in extreme circumstances; 15.0 points applied in 1 of 27 stored games.
**Traces to:** 3.7.7
**Verified by:** Test: `tests/test_awards.py::test_losing_side_mvp_needs_the_margin`

#### Scenario: Not enough of a margin
- **WHEN** the best winning-side starter is 22.0 points above replacement and a losing-side starter is 30.0 above
- **THEN** the winning-side starter is the game's MVP

### Requirement: 3.7.8 Award credit
Each season-long Player award SHALL record the Manager whose matchup roster held the Player in that season's last stored week.

**Rationale:** Owner decision 2026-12-01: a traded Player's honour goes to the Manager at the season's end.
**Traces to:** 3.7; 4.5
**Verified by:** Test: `tests/test_awards.py::test_award_is_credited_to_the_season_end_manager`

#### Scenario: Traded in Week 9
- **WHEN** the Most Valuable Player was traded from Manager A to Manager B in Week 9 and stayed there
- **THEN** the award records Manager B

#### Scenario: On no roster
- **WHEN** an All-Fantasy Player was on no league roster in the last stored week
- **THEN** the award records no Manager

### Requirement: 3.7.8.1 Playoff MVP credit
A playoff game MVP SHALL record the Manager who started the Player in that game.

**Traces to:** 3.7.8; 3.7.7
**Verified by:** Test: `tests/test_awards.py::test_playoff_mvp_is_credited_to_the_starting_manager`

#### Scenario: Championship MVP
- **WHEN** Manager A wins the championship game with the game's MVP in the starting lineup
- **THEN** the Championship MVP records Manager A

### Requirement: 3.7.9 Award races
For the season in progress, each season-long award SHALL list its five leaders with their scores and the gap between first and second, worked out through the last completed week.

**Rationale:** Board R11-PlayersHub opens on the races.
**Traces to:** 3.7
**Verified by:** Test: `tests/test_awards.py::test_races_list_five_leaders_and_the_gap`

#### Scenario: Through Week 12
- **WHEN** 12 weeks of the season are complete and the two highest MVP scores are 4.39 and 3.66
- **THEN** the MVP race lists five Players, the first at 4.39, with a gap of 0.73

### Requirement: 3.7.9.1 Playoff awards pending
A playoff game MVP SHALL be named only once that game is final, the award showing as pending with its week until then.

**Traces to:** 3.7.9; 3.7.7
**Verified by:** Test: `tests/test_awards.py::test_playoff_awards_are_pending_until_final`

#### Scenario: Before the semi-finals
- **WHEN** the season in progress has not reached its semi-final week
- **THEN** both Semi-Finals MVPs and the Championship MVP are pending, each with the week it is decided

### Requirement: 3.7.10 Awards file exported
The build SHALL write one awards file per league holding, for each season, its status, the week it runs through, every award's winners with their scores and credited Managers, and the races of the season in progress.

**Traces to:** 3.7; 6
**Verified by:** Test: `tests/test_awards.py::test_awards_file_shape`

#### Scenario: Build
- **WHEN** `python -m ffapp build` runs with both leagues stored
- **THEN** `site/data/dynasty/awards.json` and `site/data/redraft/awards.json` exist and each league's index entry names its file

### Requirement: 3.7.10.1 Repeatable awards file
Two builds from the same stored records SHALL write awards files that are identical apart from the time generated.

**Traces to:** 3.7.10
**Verified by:** Test: `tests/test_awards.py::test_awards_file_is_repeatable`

#### Scenario: Built twice
- **WHEN** the build runs twice with no change to the stored records
- **THEN** the two awards files differ only in their generated time

### Requirement: 4.15 Manager of the Year
The Manager of the Year SHALL be the Manager with the highest sum, to 0.01 WAR, of four parts for the season: lineup choices, trades, draft picks and pickups.

**Rationale:** Owner decision 2026-12-01: the parts are all in WAR, so they add without weights; wins are the result of the parts and are stored beside the total.
**Traces to:** 4; 3.7
**Verified by:** Test: `tests/test_awards.py::test_manager_of_the_year_is_the_sum_of_four_parts`

#### Scenario: Sum of parts
- **WHEN** a Manager's parts for a season are +0.40 lineup choices, +1.20 trades, +0.90 draft picks and +0.65 pickups
- **THEN** that Manager's total is 3.15 WAR

### Requirement: 4.15.1 Lineup choices part
The lineup choices part SHALL be the Manager's lineup-choice points (2.8) summed over the season's regular-season games, times the season's wins per point: 1 divided by the product of the season's opponent score spread and the square root of 2π.

**Rationale:** The rate turns points into the unit of the other parts.
**Traces to:** 4.15; 2.8
**Verified by:** Test: `tests/test_awards.py::test_lineup_part_converts_points_to_wins`

#### Scenario: Points to wins
- **WHEN** a Manager's lineup choices total +24.0 points and the season's rate is 0.017 wins per point
- **THEN** the lineup choices part is +0.41 WAR, within 0.01

### Requirement: 4.15.2 Trades part
The trades part SHALL be the season WAR of the assets the Manager received in that season's trades minus the season WAR of the assets given, counted from each trade's week.

**Traces to:** 4.15; 4.13
**Verified by:** Test: `tests/test_awards.py::test_trades_part_is_war_received_minus_given`

#### Scenario: One trade
- **WHEN** a Manager's one trade of the season brought a Player who then earned 1.5 WAR and sent away a Player who then earned 0.3 WAR
- **THEN** the trades part is +1.20 WAR

### Requirement: 4.15.3 Draft picks part
The draft picks part SHALL be, summed over the Manager's picks in that season's draft, each drafted Player's season WAR on that Manager's roster minus the expected WAR of his draft slot.

**Traces to:** 4.15; 4.11
**Verified by:** Test: `tests/test_awards.py::test_draft_part_is_war_over_expected`

#### Scenario: Above and below the slot
- **WHEN** a Manager's two picks earned 1.4 and 0.1 WAR against expected 0.5 and 0.4
- **THEN** the draft picks part is +0.60 WAR

### Requirement: 4.15.4 Pickups part
The pickups part SHALL be the WAR earned in that season in the Manager's starting lineup by the Players the Manager added from waivers and free agency that season.

**Rationale:** Owner decision 2026-12-02: a backup held on the bench costs his Manager nothing, so only started weeks count.
**Traces to:** 4.15; 4.5.10
**Verified by:** Test: `tests/test_awards.py::test_pickups_part_is_same_season_war`

#### Scenario: Carried into next season
- **WHEN** a Player added in Week 3 of 2025 earned 0.8 WAR in the 2025 weeks his Manager started him and 2.0 WAR in 2026 on the same roster
- **THEN** he adds 0.8 WAR to the Manager's 2025 pickups part and nothing to the 2026 part

#### Scenario: A backup on the bench
- **WHEN** a running back added in Week 2 sits on the bench for ten weeks at −0.6 WAR and is never started
- **THEN** he adds nothing to the Manager's pickups part

### Requirement: 4.15.5 Wins beside the total
Each Manager's Manager of the Year entry SHALL carry the season's wins and losses beside the four parts and their total.

**Traces to:** 4.15
**Verified by:** Test: `tests/test_awards.py::test_manager_entry_carries_the_record`

#### Scenario: Entry contents
- **WHEN** a season's Manager of the Year entries are exported
- **THEN** each entry has four parts, a total, wins and losses
