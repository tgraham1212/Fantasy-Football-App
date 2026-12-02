# player-bios Specification

## Purpose

Sleeper's details for each fantasy Player (birth date, college, height, weight, jersey number, experience) kept as a durable record, with the rookie season derived from them, for the awards, age curves and the Player profile's top bar and Personal Details card (canvas board R11-PlayerProfile).

## Requirements

### Requirement: 6.8 Player bios stored
The store SHALL hold one bio for each fantasy-position Player in Sleeper's Player list: birth date, college, height, weight, jersey number, NFL team, position and years of experience, each as Sleeper gives it.

**Rationale:** The Player profile and the age curves need them; a retired Player leaves Sleeper's list in time, so the record is kept (need 6).
**Traces to:** 6
**Verified by:** Test: `tests/test_bios.py::test_bios_keep_fantasy_positions_and_the_listed_fields`

#### Scenario: A running back in the list
- **WHEN** Sleeper's Player list holds a running back with a birth date, a college, a height of 69 inches and 3 years of experience
- **THEN** his stored bio carries those four values

#### Scenario: A field Sleeper leaves empty
- **WHEN** Sleeper gives no college for a Player
- **THEN** his stored bio has no college and keeps its other fields

### Requirement: 6.8.1 Rookie season
Each bio SHALL carry the Player's rookie season: the season of the save minus his years of experience at that save, set once and kept on later saves.

**Rationale:** Years of experience grows each season, so the rookie season is fixed the first time it is known. Rookie of the Year, the All-Rookie Team and Most Improved read it.
**Traces to:** 6.8; 3.7.3
**Verified by:** Test: `tests/test_bios.py::test_rookie_season_is_set_once`

#### Scenario: Saved in two seasons
- **WHEN** a Player is saved in 2026 with 3 years of experience and again in 2027 with 4
- **THEN** his rookie season is 2023 after both saves

### Requirement: 6.8.2 Bios kept
A Player absent from a later Player list SHALL keep his stored bio unchanged.

**Traces to:** 6.8
**Verified by:** Test: `tests/test_bios.py::test_a_player_who_leaves_the_list_keeps_his_bio`

#### Scenario: Retired Player
- **WHEN** a Player with a stored bio is missing from the next Player list
- **THEN** his bio is still stored with the values of its last save

### Requirement: 6.8.3 Bio save schedule
The bios SHALL be saved from the Player list the refresh already downloads, at most once in each 7 days.

**Rationale:** Bio fields change a few times a year; a weekly save keeps the committed record from changing on every refresh (need 11: no extra request to Sleeper).
**Traces to:** 6.8; 5
**Verified by:** Test: `tests/test_bios.py::test_bios_are_saved_at_most_weekly`

#### Scenario: Two refreshes a day apart
- **WHEN** the bios were saved yesterday and a refresh runs today
- **THEN** the stored bios are left as they are

### Requirement: 6.8.4 Bio save failure
A refresh that cannot read the Player list SHALL leave the stored bios unchanged and report the failure in its run report.

**Traces to:** 6.8; 5
**Verified by:** Test: `tests/test_bios.py::test_failed_fetch_leaves_bios_unchanged`

#### Scenario: Sleeper unreachable
- **WHEN** the Player list request fails during a refresh
- **THEN** the stored bios are unchanged and the run report names the failure

### Requirement: 6.8.1.1 Rookie season before the first save
For a Player with no bio, the rookie season SHALL be the season of the first league draft that lists him with zero years of experience, a Player in no such draft having no rookie season.

**Rationale:** Players who left the NFL before the first save are in no Player list.
**Traces to:** 6.8.1; 4.11
**Verified by:** Test: `tests/test_bios.py::test_rookie_season_falls_back_to_the_draft`

#### Scenario: Drafted as a rookie, since retired
- **WHEN** a Player with no bio was drafted in the 2022 draft with zero years of experience
- **THEN** his rookie season is 2022

#### Scenario: A veteran with no bio
- **WHEN** a Player with no bio appears in no draft with zero years of experience
- **THEN** he has no rookie season and is eligible for no rookie award
