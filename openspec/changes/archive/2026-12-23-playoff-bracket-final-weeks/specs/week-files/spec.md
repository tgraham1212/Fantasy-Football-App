## ADDED Requirements

### Requirement: 2.2.4 Bracket details in finished playoff weeks
Each bracket game in a finished playoff week's file SHALL carry its bracket key, round, match, place and both teams' seeds, from Sleeper's bracket and the final regular-season standings.

**Rationale:** The bracket's seeds (2.12.6.1), its links (2.12.6.1.1) and the recap's final (2.13.1.7) read these fields.
**Traces to:** 2.2; 2.12.6.1
**Verified by:** Test: `tests/test_games_export.py::test_final_playoff_week_keeps_its_bracket`

#### Scenario: Dynasty quarterfinals final
- **WHEN** the dynasty league's week 15 is final
- **THEN** its file holds `winners-r1-m1` (seeds 4 and 5) and `winners-r1-m2` (seeds 3 and 6), both in round 1, each seed beside its own team

#### Scenario: Same key from live to final
- **WHEN** a visitor copies the link to a week 16 semifinal while the week is live and opens it after the week is final
- **THEN** the Week page opens that semifinal

#### Scenario: League final
- **WHEN** week 17 is final
- **THEN** the championship game carries place 1, and the week 17 recap holds the champion finding

### Requirement: 2.2.4.1 Byes in the finished first playoff week
The first playoff week's file SHALL list each bracket's two first-round byes, with their seeds, once the week is final.

**Rationale:** Seed 1's bye sits above round 1 and seed 2's below it (2.12.6.1.5); before this, the byes disappeared from the file when the week went final.
**Traces to:** 2.2.4; 2.12.6.1.5
**Verified by:** Test: `tests/test_games_export.py::test_final_first_playoff_week_lists_the_byes`

#### Scenario: Redraft week 15 final
- **WHEN** the redraft league's week 15 is final
- **THEN** its file lists the byes for seeds 1 and 2 of the championship bracket and of the toilet bowl
