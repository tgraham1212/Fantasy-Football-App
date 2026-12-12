# Spec Delta

## MODIFIED Requirements

### Requirement: 3.9.5 Summary card
The Profile tab SHALL show a Summary card with the picked season's WAR, the Player's rank among all Players and at his position, his place and score in the MVP race, his career WAR in the league, his draft grade and one entry for each honour he has won, with the seasons he won it together.

**Rationale:** Board R11-PlayerProfile, third card: the answers a visitor wants before reading the tables. Owner decision 2026-12-11: an honour won twice is one entry.
**Traces to:** 3.9; 3.3; 3.7
**Verified by:** Test: `tests/layout/test_next_player.py::test_summary_card`

#### Scenario: Ranks match the hub
- **WHEN** a dynasty Player's 2026 summary is shown
- **THEN** his WAR and his rank among all Players equal his row in the Players page standings sorted by WAR

#### Scenario: An honour won twice
- **WHEN** a Player's file holds Championship MVP for 2021 and 2024 and First Team for 2023
- **THEN** the card shows two entries in this order: "'21, '24 Championship MVP" and "'23 First Team"

### Requirement: 3.9.9.1 Week not played
A Game Log row for a week the Player did not play SHALL show why (out, injured reserve, or bye or did not play) in place of a stat line.

**Rationale:** A blank row reads as missing data; the health record already holds the reason.
**Traces to:** 3.9.9; 3.9.11.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_game_log_week_not_played`

#### Scenario: Injured reserve
- **WHEN** the Player was on injured reserve in Week 6
- **THEN** the Week 6 row reads "Injured reserve" and holds no numbers

#### Scenario: Bye week
- **WHEN** the Player's NFL team had no game in Week 9
- **THEN** the Week 9 row reads "Bye or didn't play" and holds no numbers
