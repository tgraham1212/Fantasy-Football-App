# weekly-recap Specification

## Purpose

The written recap of each finished week: findings scored for how unusual they are, the lead story and two stories chosen from them, awards with record tags, the record band and Forecast movement, saved as one data file per week with templates that turn it into text.

## Requirements

### Requirement: 2.13 Weekly recap
The system SHALL write a recap file for every finished week of each league's current season.

**Rationale:** The Week page shows a recap above the games once a week is final, and Home links to the latest one (boards R3-Recap, R4-WeekFinal, F-StatesHomeManager).
**Traces to:** 2; 4
**Verified by:** Test: `tests/test_recap.py::test_every_finished_week_has_a_recap`

#### Scenario: Week 12 in progress
- **WHEN** the dynasty league's weeks 1 to 11 are final and week 12 is in progress
- **THEN** `site/data/dynasty/recaps/` holds `week_01.json` to `week_11.json`, no file for week 12, and `index.json` names week 11 as the latest

### Requirement: 2.13.1 Findings
Each recap SHALL hold the week's findings, each with its kind, the Managers and Players it names, its values and a score from 0 to 1.

**Rationale:** Choosing stories by score keeps the choice testable and repeatable (board R2-Recap, "Find the facts").
**Traces to:** 2.13
**Verified by:** Test: `tests/test_recap.py::test_findings_carry_kind_names_values_and_score`

#### Scenario: One finding
- **WHEN** Z28kid86 beats khar432 87.1 to 81.2 with a kickoff win probability of 40%
- **THEN** the recap holds an upset finding naming Z28kid86 and khar432, with both scores, the 40% and a score of 0.20

### Requirement: 2.13.1.1 Upset finding
A game won by a Manager whose win probability at kickoff was under 50% SHALL produce an upset finding scored (0.5 − p) / 0.5, where p is that win probability, to within 0.01.

**Traces to:** 2.13.1
**Verified by:** Test: `tests/test_recap.py::test_upset_finding`

#### Scenario: Underdog wins
- **WHEN** tg1212 wins at a 47% kickoff win probability
- **THEN** an upset finding names tg1212 with a score of 0.06

### Requirement: 2.13.1.2 Forecast move finding
A regular-season week that changes a Manager's Playoff Forecast by at least 10 points SHALL produce a Forecast move finding with the before and after values, the season's lowest or highest earlier value, and a score of min(|change| / 50 points, 1), to within 0.01.

**Rationale:** The lead story on R3-Recap adds "Z28kid86 was at 11% after week 5".
**Traces to:** 2.13.1; 1
**Verified by:** Test: `tests/test_recap.py::test_forecast_move_finding`

#### Scenario: Climb from a season low
- **WHEN** Z28kid86's Playoff Forecast goes from 56% before week 11 to 84% after it, and was 11% after week 5
- **THEN** a Forecast move finding holds 56%, 84%, the season low of 11% at week 5, and a score of 0.56

### Requirement: 2.13.1.3 Clinched or out finding
A Manager whose Playoff Forecast reaches 100% or 0% for the first time that season SHALL produce a clinched or out finding with a score of 0.3.

**Rationale:** 100% and 0% mean the playoffs in every simulation or in none; the first week is the news.
**Traces to:** 2.13.1; 1
**Verified by:** Test: `tests/test_recap.py::test_clinched_and_out_findings`

#### Scenario: Clinched
- **WHEN** zagaplooza's Playoff Forecast is 99% before week 11 and 100% after it
- **THEN** a clinched finding names zagaplooza, and no clinched finding names zagaplooza in later weeks

### Requirement: 2.13.1.4 Streak finding
A run of at least 3 wins or 3 losses in a row ending in the week SHALL produce a streak finding with its length and a score of min((length − 2) / 10, 1), to within 0.01.

**Traces to:** 2.13.1; 4
**Verified by:** Test: `tests/test_recap.py::test_streak_finding`

#### Scenario: Fourth win in a row
- **WHEN** zagaplooza wins weeks 8, 9, 10 and 11
- **THEN** week 11 holds a streak finding for zagaplooza of 4 wins with a score of 0.20

### Requirement: 2.13.1.5 Lineup choices finding
A Manager whose lineup choices gained or cost at least 10.0 points against starting the top Projections SHALL produce a lineup choices finding with the points and a score of min(|points| / 60, 1), to within 0.01.

**Traces to:** 2.13.1; 2.8
**Verified by:** Test: `tests/test_recap.py::test_lineup_choices_finding`

#### Scenario: Costly choices
- **WHEN** zagaplooza's lineup choices are −18.8 points
- **THEN** a lineup choices finding names zagaplooza with −18.8 and a score of 0.31

### Requirement: 2.13.1.6 Close game finding
A game decided by under 5.0 points SHALL produce a close game finding with the margin and a score of 1 − margin / 5, to within 0.01.

**Traces to:** 2.13.1
**Verified by:** Test: `tests/test_recap.py::test_close_game_finding`

#### Scenario: Under a point
- **WHEN** a game ends 101.4 to 100.9
- **THEN** a close game finding names the winner and the loser with a margin of 0.5 and a score of 0.90

### Requirement: 2.13.1.7 Champion finding
The week of the league final SHALL produce a champion finding for its winner with a score of 1.

**Traces to:** 2.13.1; 4
**Verified by:** Test: `tests/test_recap.py::test_champion_finding`

#### Scenario: The final
- **WHEN** Gixxersean1 wins the week 17 final
- **THEN** the week 17 recap holds a champion finding for Gixxersean1, and it is the lead

### Requirement: 2.13.2 Stories
The recap SHALL group the findings by the Manager they lead with, score each group as its top finding plus half of its second, and make the highest group the lead and the next two the stories.

**Rationale:** One lead story per recap (owner, round 3), with no Manager featured twice (board R2-Recap, "Pick the stories").
**Traces to:** 2.13
**Verified by:** Test: `tests/test_recap.py::test_stories_grouped_by_manager`

#### Scenario: Upset and climb for one Manager
- **WHEN** Z28kid86 has an upset finding (0.20) and a Forecast move finding (0.56), and no other group scores above 0.66
- **THEN** the lead is Z28kid86's group, led by the Forecast move with the upset as its second finding, and neither story names Z28kid86 first

### Requirement: 2.13.3 Awards
Each recap SHALL give six awards, each with its Manager and value: Top score, Lowest score, Best Player, Best lineup choices, Costliest Player and Closest game.

**Rationale:** Award set from board R3-Recap, with Best Player added in round 3.
**Traces to:** 2.13
**Verified by:** Test: `tests/test_recap.py::test_six_awards`

#### Scenario: Week 11
- **WHEN** week 11 is final
- **THEN** the awards are Top score 131.6 (zagaplooza), Lowest score 38.7 (Jdeguire), Best Player with that Player's name, points and Projection, Best lineup choices, Costliest Player with his win probability added, and Closest game with its margin

### Requirement: 2.13.3.1 Costliest Player without win probability added
The Costliest Player award SHALL be left out of a week where no starter has a win probability added value.

**Traces to:** 2.13.3; 2.1.12
**Verified by:** Test: `tests/test_recap.py::test_costliest_player_needs_wpa`

#### Scenario: No values
- **WHEN** no starter of the week has a win probability added value
- **THEN** the recap holds five awards and no Costliest Player

### Requirement: 2.13.3.2 League record tag
An award whose value is first in the matching league record list, set that week, SHALL carry a League record tag.

**Rationale:** Gold marks league records as well as champions (owner, round 3).
**Traces to:** 2.13.3; 4.8
**Verified by:** Test: `tests/test_recap.py::test_league_record_tag`

#### Scenario: Lowest score in league history
- **WHEN** Jdeguire's 38.7 in week 11 is first in the league's lowest team score list
- **THEN** the Lowest score award carries the League record tag

### Requirement: 2.13.3.3 Season best tag
An award from the season's fourth week on whose value is the best of the season so far, without a League record tag, SHALL carry a Season best tag.

**Rationale:** Silver marks season bests (owner, round 3). Before week 4 there are too few weeks for a best to mean much.
**Traces to:** 2.13.3
**Verified by:** Test: `tests/test_recap.py::test_season_best_tag`

#### Scenario: Season high but not a league record
- **WHEN** week 5's top score of 175.4 beats every earlier score this season but not the league record
- **THEN** the Top score award carries the Season best tag and no League record tag

### Requirement: 2.13.3.4 Player record awards
For each position with its own lineup slot, flex slots left out, a week whose best starter at that position set the position's best game in league history, or from week 4 on its best game of the season, SHALL give that Player an extra award with a League record or Season best tag.

**Rationale:** Player records count as well as team records (owner, round 3); the positions follow each league's lineup, so kickers count in the redraft league and not in the dynasty league (owner, 2026-11-29).
**Traces to:** 2.13.3; 3
**Verified by:** Test: `tests/test_recap.py::test_player_record_awards`

#### Scenario: A season best at receiver
- **WHEN** Tetairoa McMillan scores 40.2 as Z28kid86's receiver in dynasty week 4, more than any starting receiver in weeks 1 to 3 and short of the league's record
- **THEN** the week 4 recap holds a Player record award for Tetairoa McMillan at receiver, 40.2, Z28kid86, with the Season best tag

#### Scenario: Kickers follow the lineup
- **WHEN** the redraft league starts a kicker and the dynasty league does not
- **THEN** only the redraft league's recaps can hold a Player record award at kicker

#### Scenario: Same record as Best Player
- **WHEN** the week's Best Player award already carries the League record tag for the same Player
- **THEN** no extra Player record award repeats it

### Requirement: 2.13.4 League records held this season
The recap SHALL list each weekly league record whose first entry comes from the current season, marking the ones set that week.

**Traces to:** 2.13; 4.8
**Verified by:** Test: `tests/test_recap.py::test_records_held_this_season`

#### Scenario: Four records
- **WHEN** after week 11 the current season holds the lowest score, highest score, lowest winning score and highest losing score, and the lowest score was set in week 11
- **THEN** the recap lists those four records with their values, Managers and weeks, with the lowest score marked as set that week

### Requirement: 2.13.4.1 Season-best Player games
The recap SHALL list the season's best Player game so far overall and at QB, RB, WR and TE, each with the Player, points, Manager and week, marking the ones set that week.

**Rationale:** Player records count too (owner, round 3).
**Traces to:** 2.13.4; 3
**Verified by:** Test: `tests/test_recap.py::test_season_best_player_games`

#### Scenario: A new best at quarterback
- **WHEN** a quarterback scores 41.5 as a starter in week 8, the most by a quarterback this season
- **THEN** the week 8 recap lists him as the best quarterback game, marked as set that week, and later recaps list him without the mark until it is beaten

### Requirement: 2.13.5 Forecast movement
Each regular-season recap SHALL hold every Manager's Playoff Forecast before and after the week.

**Rationale:** The movement chart is the site's signature chart (owner, round 3).
**Traces to:** 2.13; 1
**Verified by:** Test: `tests/test_recap.py::test_forecast_movement`

#### Scenario: Week 11
- **WHEN** week 11 is final
- **THEN** the recap holds 12 Managers, each with the Playoff Forecast as of week 10 and as of week 11

### Requirement: 2.13.6 Recap text
Each finding kind and award SHALL have a template with a copy ID that writes its text from the finding's or award's own values.

**Rationale:** You can reword every template in `site-copy.txt`, and the text never states a name or number that is not in the recap file (decision "Weekly recap").
**Traces to:** 2.13; 10.16
**Verified by:** Test: `tests/layout/test_recap_text.py::test_every_kind_has_a_template`

#### Scenario: Every kind in the season
- **WHEN** the recap check page shows every recap of the current season
- **THEN** every finding and award has text, and no text contains "undefined", "NaN" or an empty value

### Requirement: 2.13.7 Same recap on rebuild
Rebuilding a week's recap from the same committed records SHALL give the same file, apart from its generation time.

**Rationale:** The recap is derived data, rebuilt by every cold run and by `python -m ffapp build` (need 6).
**Traces to:** 2.13; 6
**Verified by:** Test: `tests/test_recap.py::test_rebuild_gives_the_same_recap`

#### Scenario: Two builds
- **WHEN** `python -m ffapp build` runs twice with no change to `data/`
- **THEN** every recap file is the same both times except `generated_at`

### Requirement: 2.13.8 Season table
Each recap SHALL hold, for every Manager, the points, the rank by points among all teams and the result of each week of the season up to the recap's week, with the record and points for after it.

**Rationale:** The Week page's season table reads one recap file instead of every week file (about 300 KB each).
**Traces to:** 2.13; 4
**Verified by:** Test: `tests/test_recap.py::test_season_table`

#### Scenario: Week 11
- **WHEN** week 11 is final
- **THEN** the recap's season table has 12 Managers, each with 11 weeks of points, rank and result, and Jdeguire's week 11 entry is 38.66 points, rank 12, a loss
