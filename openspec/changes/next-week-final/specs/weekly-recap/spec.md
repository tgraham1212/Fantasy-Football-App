# Spec Delta

## ADDED Requirements

### Requirement: 2.13.8 Season table
Each recap SHALL hold, for every Manager, the points, the rank by points among all teams and the result of each week of the season up to the recap's week, with the record and points for after it.

**Rationale:** The Week page's season table reads one recap file instead of every week file (about 300 KB each).
**Traces to:** 2.13; 4
**Verified by:** Test: `tests/test_recap.py::test_season_table`

#### Scenario: Week 11
- **WHEN** week 11 is final
- **THEN** the recap's season table has 12 Managers, each with 11 weeks of points, rank and result, and Jdeguire's week 11 entry is 38.66 points, rank 12, a loss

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
