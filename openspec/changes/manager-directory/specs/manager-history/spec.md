# Spec Delta

## MODIFIED Requirements

### Requirement: 4.5 Manager identity
A Manager SHALL be identified by Sleeper user id across seasons, a vacant roster counting as the Manager who held it before, and shown under the name set for them in the Manager directory or, where none is set, their latest Sleeper display name.

**Rationale:** Calculations.txt section 19. Owner decision 2026-11-30: first names in place of account names.
**Traces to:** 4; 4.4
**Verified by:** Test: `tests/test_vacant_owner.py::test_owner_quit_before_the_year_ended`; Test: `tests/test_manager_directory.py::test_directory_name_replaces_the_sleeper_name`

#### Scenario: Renamed account
- **WHEN** the account shown as SpookyCast in 2021 is shown as Jdeguire from 2022 and the directory names that account Jake
- **THEN** it is one Manager, listed as Jake, with seasons from 2021

#### Scenario: No name set
- **WHEN** the directory has no name for the account zagaplooza
- **THEN** that Manager is listed as zagaplooza

## ADDED Requirements

### Requirement: 4.5.13 Manager directory
The league configuration SHALL hold one Manager directory, keyed by Sleeper user id, in which each entry can set a name and a colour slot that apply to that person in every configured league.

**Rationale:** Owner decisions 2026-11-30 and 2026-12-08: one block for both leagues, so a person is named and coloured once.
**Traces to:** 4.5
**Verified by:** Test: `tests/test_manager_directory.py::test_directory_is_read`

#### Scenario: A person in both leagues
- **WHEN** the directory gives one account the name Tim and the slot h6-light
- **THEN** that Manager is Tim, in h6-light, in the dynasty league and in the redraft league

### Requirement: 4.5.13.1 Directory names on every page
Every page of the current site and of `/next/` SHALL show a Manager under the directory name wherever it shows that Manager's name, for every stored season and week.

**Rationale:** Owner decision 2026-11-30: both sites. Records stored before the directory hold account names, so the export replaces a name by its user id.
**Traces to:** 4.5.13; 9.1
**Verified by:** Test: `tests/test_manager_directory.py::test_exports_carry_directory_names`

#### Scenario: A week stored before the directory
- **WHEN** the Season page shows Week 3 of 2024, stored under the account name Gixxersean1, and the directory names that account Sean
- **THEN** the page shows Sean

#### Scenario: Every built file
- **WHEN** the site data is built
- **THEN** no built file holds the account name of a Manager who has a directory name, other than in the field kept for it (4.5.13.2)

### Requirement: 4.5.13.2 Sleeper name kept
The Manager file SHALL hold each Manager's latest Sleeper display name beside the shown name.

**Rationale:** A shown name must be traceable to its account, for the owner and for anyone checking a record against Sleeper.
**Traces to:** 4.5.13; 4.5.12
**Verified by:** Test: `tests/test_manager_directory.py::test_sleeper_name_kept`

#### Scenario: Named Manager
- **WHEN** the directory names the account KingDso Derrick
- **THEN** his entry in the Manager file has the name Derrick and the Sleeper name KingDso

### Requirement: 4.5.13.3 Duplicate names rejected
The configuration SHALL be rejected, with a message naming both entries, when two directory entries set the same name, compared without regard to letter case.

**Rationale:** Two Managers under one name cannot be told apart in a table; the owner's list uses "Nick L" and "Nick T" for this reason.
**Traces to:** 4.5.13
**Verified by:** Test: `tests/test_manager_directory.py::test_duplicate_names_rejected`

#### Scenario: Two entries named Nick
- **WHEN** two entries both set the name Nick
- **THEN** loading the configuration fails and the message names both user ids

### Requirement: 4.5.13.4 Invalid entries rejected
The configuration SHALL be rejected when a directory entry has a key that is not a Sleeper user id, a field other than the name and the colour, a name that is empty or longer than 20 characters, or a colour that is not one of the 12 slots.

**Rationale:** A mistyped entry would otherwise fail silently. The longest account name has 14 characters.
**Traces to:** 4.5.13
**Verified by:** Test: `tests/test_manager_directory.py::test_invalid_entries_rejected`

#### Scenario: Unknown field
- **WHEN** an entry sets `nickname`
- **THEN** loading the configuration fails and the message names the entry and the field

#### Scenario: Name too long
- **WHEN** an entry sets a name of 21 characters
- **THEN** loading the configuration fails
