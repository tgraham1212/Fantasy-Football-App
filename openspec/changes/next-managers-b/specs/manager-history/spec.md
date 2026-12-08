# Spec Delta

## ADDED Requirements

### Requirement: 4.5.14 Lineup comparison
For each current Manager, the build SHALL fill the league's starting lineup slots with the roster's eligible Players of the highest points per game this season, flex slots last, and record at each position the Players chosen and the sum of their points per game above replacement, to 2 decimal places.

**Rationale:** Owner, 2026-12-08 (board "Manager: Players tab").
**Traces to:** 4.5; 3.4; 3.4.8
**Verified by:** Test: `tests/test_managers.py::test_lineup_comparison`

#### Scenario: Two running back slots and a flex
- **WHEN** a roster's running backs average 18.0, 15.0 and 12.0 points, replacement is 8.0 and the third is the best Player left for the flex
- **THEN** RB reads 17.00 with two Players and FLEX reads 4.00 with one

### Requirement: 4.5.14.1 Who may fill a slot
A Player SHALL be eligible for the lineup comparison when he is on the roster, is on neither injured reserve nor the taxi squad, and has played at least 3 games this season.

**Rationale:** Owner decision 2026-12-08 (answer 5, option Z): the lineup that can be started today, and no one-game fluke.
**Traces to:** 4.5.14; 3.4.6.1
**Verified by:** Test: `tests/test_managers.py::test_lineup_eligibility`

#### Scenario: A star on injured reserve
- **WHEN** a roster's best quarterback is on injured reserve
- **THEN** the QB slot is filled by the next quarterback with 3 games or more

#### Scenario: Nobody eligible
- **WHEN** a roster has no eligible tight end
- **THEN** TE reads no Player and a value of none

### Requirement: 4.5.14.2 League average and rank
The build SHALL record beside each position's value the mean of that value over the current Managers who have one, to 2 decimal places, and the Manager's rank among them, 1 for the highest.

**Rationale:** Board "Manager: Players tab": the Manager, the league and a rank at each position.
**Traces to:** 4.5.14
**Verified by:** Test: `tests/test_managers.py::test_lineup_average_and_rank`

#### Scenario: Twelve Managers
- **WHEN** twelve Managers have a QB value
- **THEN** the ranks run 1 to 12 and the average is the mean of the twelve

### Requirement: 4.5.15 Report card measures
For each current Manager, the build SHALL record nine measures: all-time win rate, the WAR of the best Player, FAAB overpaid this season, all-play win rate, wins above pace, share of finished seasons in the playoffs, trade net in Initial WAR, the displayed rating and playoff win rate.

**Rationale:** Board "Manager: Records tab"; each is already worked out elsewhere.
**Traces to:** 4.5; 4.13.7; 4.6.2.1
**Verified by:** Test: `tests/test_managers.py::test_report_card_measures`

#### Scenario: Values from the Manager's own figures
- **WHEN** a Manager's all-time record is 40–29 and the all-play record is 461–298
- **THEN** the win rate measure is 0.5797 and the all-play measure is 0.6074, each plus or minus 0.0001

### Requirement: 4.5.15.1 Rank and ties
Each measure SHALL carry the Manager's rank among the current Managers who have a value, 1 for the best, a lower value being better for FAAB overpaid only, with Managers of equal value sharing the rank and marked as tied, and the count of Managers ranked.

**Rationale:** Board "Manager: Records tab" ("Tied 3rd", "5th of 12"). Overpaying is the one measure where less is better.
**Traces to:** 4.5.15
**Verified by:** Test: `tests/test_managers.py::test_report_card_ranks_and_ties`

#### Scenario: Three Managers at 3 of 4
- **WHEN** one Manager made the playoffs in 4 of 4 seasons and three in 3 of 4
- **THEN** the three share rank 2, each marked tied, and the next Manager is rank 5

### Requirement: 4.5.15.2 Measure without a value
A measure SHALL have no value, no rank and no part in the measure's count for a Manager with no trade on record (trade net), no playoff game (playoff win rate), no finished season (playoff share) or no rating (displayed rating).

**Rationale:** Owner, 2026-12-08 (answer 3): three redraft Managers have never traded.
**Traces to:** 4.5.15
**Verified by:** Test: `tests/test_managers.py::test_report_card_without_a_value`

#### Scenario: Nine of twelve have traded
- **WHEN** three of twelve Managers have no trade
- **THEN** those three have no trade net rank and the other nine are ranked 1 to 9 of 9
