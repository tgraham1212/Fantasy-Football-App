# next-site Specification

## Purpose
The redesigned site, served at `/next/` beside the current site until it replaces it: its dark-only look, fixed Manager colours, six-tab navigation, league switch, season timeline and phone navigation, on the same data as the current site. It serves need 9, Usable by Every Manager.

## Requirements

### Requirement: 9.9 Redesigned site beside the current one
The redesigned site SHALL be served under `/next/`, from the same deploy as the current site, with every page of the current site served unchanged at its own address.

**Rationale:** The owner wants the redesign finished on desktop and phone before it replaces the current site.
**Traces to:** 9; 10
**Verified by:** Test: `tests/test_next_site.py::test_next_pages_deploy_beside_current`

#### Scenario: Deploy with both sites
- **WHEN** a deploy uploads the site
- **THEN** `/next/` serves the six tab pages and `/` serves the current site as before

### Requirement: 9.9.1 Kept out of search
Every `/next/` page SHALL carry a `noindex` robots tag and be reachable only by its address, with no link from any current-site page.

**Traces to:** 9.9
**Verified by:** Test: `tests/test_next_site.py::test_next_pages_noindex_and_unlinked`

#### Scenario: Unfinished page
- **WHEN** a search engine reaches a `/next/` page
- **THEN** the page asks not to be indexed

### Requirement: 9.9.2 Same data as the current site
The `/next/` pages SHALL read the same deployed data files and the same live bundle as the current site, showing the newer of the two by the current site's rules.

**Traces to:** 9.9; 5.3.4
**Verified by:** Test: `tests/layout/test_next_shell.py::test_live_bundle_reaches_next`

#### Scenario: Live game in progress
- **WHEN** the relay holds a bundle newer than the deployed files during week 12
- **THEN** the `/next/` timeline marks week 12 as Live from the bundle

### Requirement: 9.9.2.1 New version note
When the deployed site code differs from the page's own, a `/next/` page SHALL show the current site's new version note with its Refresh button.

**Traces to:** 9.9.2; 5.3.5
**Verified by:** Test: `tests/layout/test_next_shell.py::test_new_version_note_on_next`

#### Scenario: Code deployed while open
- **WHEN** a deploy changes the site code while a `/next/` page is open
- **THEN** the page shows the new version note

### Requirement: 9.9.3 Dark only
Every `/next/` page SHALL draw in its one dark theme whatever the visitor's system colour preference.

**Rationale:** The redesign is dark only, so contrast is checked once, on dark surfaces.
**Traces to:** 9.9; 9.7
**Verified by:** Test: `tests/layout/test_next_shell.py::test_dark_whatever_the_preference`

#### Scenario: Light system preference
- **WHEN** a visitor whose system prefers light mode opens `/next/`
- **THEN** the page background has an OKLCH lightness of 0.17 (+/-0.03)

### Requirement: 9.9.4 Blue for better, red for worse
On `/next/` pages, a value shown as better or worse than a reference SHALL be coloured blue (OKLCH hue 250, +/-10) when better and red (hue 25, +/-10) when worse, with grey at the reference.

**Traces to:** 9.9; 9.7
**Verified by:** Inspection: `site/next/tokens.css`, the diverging tokens and their use in `site/next/charts.js`

#### Scenario: WAR above and below replacement
- **WHEN** a chart shows a Player at +2.1 WAR and another at -1.4 WAR
- **THEN** the first bar is blue and the second red

### Requirement: 9.9.5 Fixed Manager colours
Each current Manager SHALL keep one colour on every `/next/` page, league view and season, chosen from 6 hues in 2 lightnesses, with no hue within 20 degrees of blue (250) or red (25), and former Managers shown in grey.

**Rationale:** Blue and red already mean better and worse.
**Traces to:** 9.9; 9.7
**Verified by:** Test: `tests/test_next_site.py::test_manager_colours_fixed_and_clear_of_blue_and_red`

#### Scenario: Same Manager, two seasons
- **WHEN** a Manager appears in the 2024 and 2026 seasons
- **THEN** both show the colour set for that Manager in the league configuration

#### Scenario: Manager left the league
- **WHEN** a former Manager appears in a past season
- **THEN** that Manager is drawn in grey

### Requirement: 9.9.5.1 Manager colour contrast
Every Manager colour SHALL have at least 3:1 contrast with the `/next/` page and card backgrounds.

**Traces to:** 9.9.5; 9.7.1
**Verified by:** Test: `tests/test_colour_contrast.py::test_next_tokens_meet_contrast`

#### Scenario: Deep colour on a card
- **WHEN** a deep Manager colour is drawn as a line on a card
- **THEN** its contrast with the card is at least 3:1

### Requirement: 9.9.6 Six tabs
Every `/next/` page SHALL show links to Home, Week, Season, Managers, Players and History, in that order, with the open tab marked as the current page.

**Traces to:** 9.9; 9.1
**Verified by:** Test: `tests/layout/test_next_shell.py::test_six_tabs_in_order`

#### Scenario: Open the Season tab
- **WHEN** a visitor opens Season
- **THEN** the Season link is marked as the current page and the other five are links

### Requirement: 9.9.6.1 Phone tab bar
At widths below 700 px, the six tabs SHALL sit in a bar fixed to the bottom of the screen, each with a touch target of at least 48 x 48 px, with room below the page's last line for the end of the page to scroll clear of the bar.

**Traces to:** 9.9.6; 9.6
**Verified by:** Test: `tests/layout/test_next_shell.py::test_phone_tab_bar`

#### Scenario: Last line of a page
- **WHEN** a visitor at 390 px scrolls to the end of a page
- **THEN** the last line shows fully above the tab bar

### Requirement: 9.9.6.2 League switch
Every `/next/` page SHALL offer a Dynasty and Redraft switch that opens the same tab for the other league, with the league in the page address.

**Traces to:** 9.9.6; 9.1
**Verified by:** Test: `tests/layout/test_next_shell.py::test_league_switch_keeps_the_tab`

#### Scenario: Switch on Week
- **WHEN** a visitor on Dynasty's Week page picks Redraft
- **THEN** Redraft's Week page opens and a reload keeps Redraft

### Requirement: 9.9.7 Season timeline
At 700 px and wider, Home and Week SHALL show one chip each for the Draft, the Preseason, every regular-season week and every playoff week, marking past, current and future weeks, with the current week marked Live while its games are being played.

**Traces to:** 9.9; 1; 2
**Verified by:** Test: `tests/layout/test_next_shell.py::test_timeline_chips`

#### Scenario: Week 12 in progress
- **WHEN** week 12 of 14 is being played in the dynasty league
- **THEN** the timeline shows 19 chips, weeks 1 to 11 as past and week 12 as Live

### Requirement: 9.9.7.1 Playoff weeks from the league
The timeline SHALL show as many playoff chips as the league's settings have playoff weeks.

**Traces to:** 9.9.7
**Verified by:** Test: `tests/test_next_site.py::test_playoff_chips_follow_league_settings`

#### Scenario: Three playoff weeks
- **WHEN** a league's playoffs run in weeks 15, 16 and 17
- **THEN** the timeline ends with three playoff chips

### Requirement: 9.9.7.2 Week stepper and season sheet
Below 700 px, the timeline SHALL become a stepper naming the shown week, with previous and next buttons and a sheet listing every timeline chip, where choosing a chip closes the sheet and opens that week.

**Traces to:** 9.9.7; 9.6
**Verified by:** Test: `tests/layout/test_next_shell.py::test_week_stepper_and_sheet`

#### Scenario: Jump to week 3
- **WHEN** a visitor at 390 px opens the sheet on week 12 and picks week 3
- **THEN** the sheet closes and the stepper names week 3

### Requirement: 9.9.8 One chart style
Charts on `/next/` pages SHALL take their colours, type and gridlines from the `/next/` tokens.

**Traces to:** 9.9; 9.7
**Verified by:** Inspection: `site/next/charts.js`, every axis, grid and series colour read from the tokens

#### Scenario: New chart in a later change
- **WHEN** a later change adds a chart to a `/next/` page
- **THEN** it uses the shared chart helpers and its colours come from the tokens
