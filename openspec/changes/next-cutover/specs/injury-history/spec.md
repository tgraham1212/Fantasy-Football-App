## MODIFIED Requirements

### Requirement: 6.6.2 Shared out statuses
The out statuses SHALL be one list shared by the whole system: Out, Doubtful, IR, PUP, Sus, NA and DNR, labelled Out, Doubtful, IR, PUP, Suspended, Not active and Did not report.

**Rationale:** Doubtful counts as out because such Players almost never play (Calculations.txt section 3).
**Traces to:** 6.6
**Verified by:** Test: `tests/test_injuries.py::test_shared_out_statuses_and_labels`

#### Scenario: Not active
- **WHEN** week 11 has a saved status of NA for a rostered quarterback whose team plays
- **THEN** he is listed as Not active


### Requirement: 6.6.3 Not playing in a week
For a team in a week, the system SHALL list each rostered Player expected not to play: on bye when his NFL team has no game, otherwise when his saved status is an out status.

**Traces to:** 6.6
**Verified by:** Test: `tests/test_injuries.py::test_saved_statuses_and_bye_take_precedence`; Test: `tests/test_injuries.py::test_defense_bye_by_team_key`

#### Scenario: Bye
- **WHEN** a rostered Player's team has no game in week 9
- **THEN** he is listed as on bye regardless of any status


### Requirement: 6.6.4 Weekly Player details saved
Alongside each week's statuses, each run SHALL save, for every fantasy-position Player on a league roster, Sleeper's injury body part, practice participation and depth-chart order when set, replacing the week's earlier save and keeping earlier weeks.

**Traces to:** 6.6
**Verified by:** Test: `tests/test_player_details.py::test_details_keep_rostered_fantasy_players_with_something_set`; Test: `tests/test_player_details.py::test_last_save_of_the_week_wins_and_earlier_weeks_stay`

#### Scenario: Depth chart change
- **WHEN** a running back's depth-chart order moves from 2 to 1 between weeks 10 and 11
- **THEN** week 10's saved details keep 2 and week 11's record 1
