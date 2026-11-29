# Spec Delta

## MODIFIED Requirements

### Requirement: 9.9.7 Season timeline
At 700 px and wider, Home and Week SHALL show one chip each for the Draft, the Preseason, every regular-season week and every playoff week, marking past, current and future weeks, with the current week marked Live by the rule of 9.9.9.

**Traces to:** 9.9; 1; 2
**Verified by:** Test: `tests/layout/test_next_shell.py::test_timeline_chips`

#### Scenario: Week 12 in progress
- **WHEN** week 12 of 14 is being played in the dynasty league and the last refresh saw an NFL game in progress
- **THEN** the timeline shows 19 chips, weeks 1 to 11 as past and week 12 as Live

#### Scenario: Between slates
- **WHEN** week 12 is under way and no NFL game is in progress
- **THEN** the week 12 chip is current without the Live mark

## ADDED Requirements

### Requirement: 9.9.9 Live from the NFL scoreboard
Every page at `/next/` SHALL mark the current week Live while the NFL scoreboard read by the last refresh shows a game in progress.

**Rationale:** One rule for Live everywhere on the redesign, from ESPN's game states rather than from rostered Players alone (owner 2026-11-29).
**Traces to:** 9.9; 5.3
**Verified by:** Test: `tests/layout/test_next_shell.py::test_live_from_the_scoreboard`

#### Scenario: Sunday 1 PM slate
- **WHEN** the current week file's scoreboard, read 2 minutes ago, shows 9 games in progress
- **THEN** Home's title, the timeline chip and the Week title all show Live

#### Scenario: Monday afternoon
- **WHEN** the scoreboard shows every game final or scheduled
- **THEN** no page shows Live

### Requirement: 9.9.9.1 Stale scoreboard
When the scoreboard was read more than 10 minutes before the page's clock, the pages SHALL show the time of the last update in place of the Live mark.

**Rationale:** With a bundle stored at least every 5 minutes (9.9.9.1.1), a scoreboard 10 minutes old means the refresh has stalled (board F-StatesHomeManager, "Out of date"; owner 2026-11-29).
**Traces to:** 9.9.9
**Verified by:** Test: `tests/layout/test_next_shell.py::test_stale_scoreboard`

#### Scenario: Refresh stalled
- **WHEN** the scoreboard read at 3:42 PM still shows games in progress and the page's clock reads 3:55 PM
- **THEN** the pages show "Updated 3:42 PM" and no Live mark

### Requirement: 9.9.9.1.1 Five-minute heartbeat
The hot run SHALL store its bundle at least once in every 5-minute slot in which it runs, whether or not the content changed.

**Rationale:** The relay stores only changed bundles, so halftime of a lone game would otherwise look stalled (owner 2026-11-29). At most 12 extra writes an hour.
**Traces to:** 9.9.9.1; 5.3
**Verified by:** Test: `tests/test_hot.py::test_unchanged_bundle_gets_a_heartbeat_every_five_minutes`

#### Scenario: Halftime
- **WHEN** two hot runs at 8:01 and 8:04 PM give the same scores and game states, and a third at 8:05 PM gives them again
- **THEN** the 8:04 bundle is not stored again and the 8:05 bundle is, with its new scoreboard read time

### Requirement: 9.9.9.2 Scoreboard in the current week file
The current week's file SHALL carry the NFL scoreboard it was built with: each game's teams, kickoff time and state, and the time the scoreboard was read.

**Rationale:** The pages need the same scoreboard whether the data comes from the deployed files or a live bundle (9.9.2).
**Traces to:** 9.9.9; 2.2
**Verified by:** Test: `tests/test_games_export.py::test_current_week_carries_the_scoreboard`

#### Scenario: Week 12
- **WHEN** the export writes week 12 of 2026 as the current week
- **THEN** its file holds the 2026 NFL week 12 games with their kickoffs and states and the scoreboard's read time, and finished weeks' files hold no scoreboard
