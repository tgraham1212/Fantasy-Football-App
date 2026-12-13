# next-site Specification

## Purpose
The redesigned site, served at `/next/` beside the current site until it replaces it: its dark-only look, fixed Manager colours, six-tab navigation, league switch, season timeline and phone navigation, on the same data as the current site. It serves need 9, Usable by Every Manager.

## Requirements

### Requirement: 9.9 Redesigned site at the root
The redesigned site SHALL be served at the site root, each page at its own address, from one deploy of `site/`.

**Rationale:** The redesign replaced the classic site at the cutover (owner, 2026-12-13), so it takes the addresses visitors already use.
**Traces to:** 9; 10
**Verified by:** Test: `tests/test_next_site.py::test_pages_deploy_at_the_root`

#### Scenario: Deploy at the root
- **WHEN** a deploy uploads `site/`
- **THEN** `/` serves Home and each of the other pages is served at `/<page>.html`, with no `/next/` folder

### Requirement: 9.9.3 Dark only
Every page SHALL draw in its one dark theme whatever the visitor's system colour preference.

**Rationale:** The redesign is dark only, so contrast is checked once, on dark surfaces.
**Traces to:** 9.9; 9.7
**Verified by:** Test: `tests/layout/test_next_shell.py::test_dark_whatever_the_preference`

#### Scenario: Light system preference
- **WHEN** a visitor whose system prefers light mode opens `/`
- **THEN** the page background has an OKLCH lightness of 0.17 (+/-0.03)

### Requirement: 9.9.4 Blue for better, red for worse
On every page, a value shown as better or worse than a reference SHALL be coloured blue (OKLCH hue 250, +/-10) when better and red (hue 25, +/-10) when worse, with grey at the reference.

**Traces to:** 9.9; 9.7
**Verified by:** Inspection: `site/tokens.css`, the diverging tokens and their use in `site/charts.js`

#### Scenario: WAR above and below replacement
- **WHEN** a chart shows a Player at +2.1 WAR and another at -1.4 WAR
- **THEN** the first bar is blue and the second red

### Requirement: 9.9.5 Fixed Manager colours
Each current Manager SHALL keep one colour on every page, league view and season, set once for the person in the Manager directory and chosen from 6 hues in 2 lightnesses, with no hue within 20 degrees of blue (250) or red (25), and former Managers shown in grey.

**Rationale:** Blue and red mean better and worse. Owner, 2026-12-08: one colour a person.
**Traces to:** 9.9; 9.7
**Verified by:** Test: `tests/test_next_site.py::test_manager_colours_fixed_and_clear_of_blue_and_red`

#### Scenario: Same Manager, two seasons
- **WHEN** a Manager appears in the 2024 and 2026 seasons
- **THEN** both show the colour set for that Manager in the Manager directory

#### Scenario: Same person, two leagues
- **WHEN** a person holds a roster in the dynasty league and in the redraft league
- **THEN** both leagues show that person in the same colour

#### Scenario: Manager left the league
- **WHEN** a former Manager appears in a past season
- **THEN** that Manager is drawn in grey

### Requirement: 9.9.5.1 Manager colour contrast
Every Manager colour SHALL have at least 3:1 contrast with the page and card backgrounds.

**Traces to:** 9.9.5; 9.7.1
**Verified by:** Test: `tests/test_colour_contrast.py::test_next_tokens_meet_contrast`

#### Scenario: Deep colour on a card
- **WHEN** a deep Manager colour is drawn as a line on a card
- **THEN** its contrast with the card is at least 3:1

### Requirement: 9.9.6 Six tabs
Every page SHALL show links to Home, Week, Season, Managers, Players and History, in that order, with the open tab marked as the current page.

**Traces to:** 9.9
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
Every page SHALL offer a Dynasty and Redraft switch that opens the same tab for the other league, with the league in the page address.

**Traces to:** 9.9.6
**Verified by:** Test: `tests/layout/test_next_shell.py::test_league_switch_keeps_the_tab`

#### Scenario: Switch on Week
- **WHEN** a visitor on Dynasty's Week page picks Redraft
- **THEN** Redraft's Week page opens and a reload keeps Redraft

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
Charts SHALL take their colours, type and gridlines from the site's tokens.

**Traces to:** 9.9; 9.7
**Verified by:** Inspection: `site/charts.js`, every axis, grid and series colour read from the tokens

#### Scenario: New chart in a later change
- **WHEN** a later change adds a chart to a page
- **THEN** it uses the shared chart helpers and its colours come from the tokens

### Requirement: 9.9.9 Live from the NFL scoreboard
Every page SHALL mark the current week Live while the NFL scoreboard read by the last refresh shows a game in progress.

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

### Requirement: 9.9.10 Player names link to the profile
At 700 px and wider, on every page, a Player's name SHALL be a link to that Player's profile in the shown league.

**Rationale:** Owner decisions 2026-12-07: names link on Home, Week, Season, Players and History. Below 700 px they stay plain text: a link in every list row needs a 48 px tap area, which made the phone lists 11 to 34 percent taller.
**Traces to:** 9.9; 3.9
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_player_names_link`

#### Scenario: Standings row
- **WHEN** a visitor at 1280 px picks a Player's name in the Players page standings of the redraft league
- **THEN** that Player's profile opens with `league=redraft`

#### Scenario: Every page
- **WHEN** each page is drawn with stored data at 1280 px
- **THEN** every element that shows a Player's name and holds his id is a link to his profile

#### Scenario: Phone
- **WHEN** the Players page is drawn at 390 px
- **THEN** no Player name is a link, and the profile is reached through Find a Player on a profile or from a wider screen

### Requirement: 9.9.10.1 Name inside a card that is a link
Where a Player's name sits inside a card that itself opens another view, picking the name SHALL open the profile, with every other part of the card still opening the card's own view.

**Rationale:** Home and Week game cards open a game. A link inside a link is invalid HTML and has no defined behaviour.
**Traces to:** 9.9.10
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_names_in_linked_cards`

#### Scenario: Game card
- **WHEN** a visitor picks a Player's name on a Home game card
- **THEN** the profile opens, and picking the score on the same card opens the game

### Requirement: 9.9.10.2 Linked names keep the name standard
A linked Player name SHALL follow the Player name standard (9.8): full name, the short form only when the full name does not fit, the full name in the tooltip, and never cut off.

**Rationale:** Turning a name into a link changes its element, not its text; the fitting of 9.8 still applies.
**Traces to:** 9.9.10; 9.8
**Verified by:** Test: `tests/layout/test_next_player_links.py::test_linked_names_fit`

#### Scenario: Long name in a narrow row
- **WHEN** "Marquez Valdes-Scantling" is drawn as a link in a row too narrow for it
- **THEN** it reads "M. Valdes-Scantling" with the full name in its tooltip, and still opens his profile

### Requirement: 9.9.5.2 Colours distinct within a league
The build SHALL stop, with a message naming the league and the Managers, when two current Managers of one league have the same colour slot or a current Manager has none.

**Rationale:** One directory serves both leagues, so the once-per-league rule can no longer be checked when the configuration is read; it needs the rosters.
**Traces to:** 9.9.5; 4.5.13
**Verified by:** Test: `tests/test_manager_directory.py::test_colours_distinct_within_a_league`

#### Scenario: Two current Managers in one slot
- **WHEN** two current Managers of the dynasty league both have h1-light
- **THEN** the build stops and names both

#### Scenario: A slot shared across leagues
- **WHEN** a dynasty-only Manager and a redraft-only Manager both have h2-deep
- **THEN** the build runs

### Requirement: 9.9.11 Manager names link to the club page
At 700 px and wider, on every page, a Manager's name SHALL be a link to that Manager's club page in the shown league.

**Rationale:** Owner decision 2026-12-08: the rule Player names follow (9.9.10), so the club pages have a way in from every page. Below 700 px names stay plain text, for the reason given in 9.9.10.
**Traces to:** 9.9; 4.16
**Verified by:** Test: `tests/layout/test_next_manager_links.py::test_manager_names_link`

#### Scenario: Standings row
- **WHEN** a visitor at 1280 px picks a Manager's name in the Season page standings of the redraft league
- **THEN** that Manager's club page opens with `league=redraft`

#### Scenario: Every page
- **WHEN** each page is drawn with stored data at 1280 px
- **THEN** every element that shows a Manager's name and holds the Manager's id is a link to the club page

#### Scenario: Phone
- **WHEN** the Season page is drawn at 390 px
- **THEN** no Manager name is a link, and the club pages are reached through the Managers tab

### Requirement: 9.9.11.1 Manager name inside a card that is a link
A Manager's name inside a card that is itself a link SHALL open the club page when picked, while the rest of the card opens what it opened before.

**Rationale:** A link cannot hold a link; the same rule as a Player's name in such a card (9.9.10.1). The Home and Week game cards are links to the game.
**Traces to:** 9.9.11
**Verified by:** Test: `tests/layout/test_next_manager_links.py::test_manager_names_in_linked_cards`

#### Scenario: Home game card
- **WHEN** a visitor at 1280 px picks a Manager's name on a Home game card
- **THEN** the club page opens, and picking the score opens the game

### Requirement: 9.9.12 Leaders strip
At 1000 px and wider, every page SHALL show under its header a strip of the shown league's leaders file: each position's 5 leaders with rank, name and points, the positions in the order QB, RB, WR, TE, K, DEF.

**Rationale:** The owner's sports-channel ticker idea (2026-12-12, Design Pass Mockup); below 1000 px the strip is left off (owner 2026-12-12).
**Traces to:** 9.9; 6.4.3.1
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_strip_on_every_page`

#### Scenario: Season page at 1280 px
- **WHEN** a visitor opens Season in the dynasty league at 1280 px during week 14
- **THEN** a strip under the header lists 5 leaders each for QB, RB, WR, TE and DEF with their points

#### Scenario: Tablet
- **WHEN** a visitor opens any page at 768 px
- **THEN** no leaders strip shows

### Requirement: 9.9.12.1 Week, then season
The strip SHALL scroll through the current week's leaders once, then turn its label over to the season's leaders and scroll through them once, and repeat, at 80 px a second (+/-10).

**Rationale:** Owner 2026-12-12: "Week flips to Season. Season scrolls through. Season flips to week."
**Traces to:** 9.9.12
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_week_then_season`

#### Scenario: One cycle
- **WHEN** the strip has shown the last of the week's defences
- **THEN** its label reads the season's leaders and the season's quarterbacks start to scroll in

### Requirement: 9.9.12.1.1 Season only before kickoff
Before the first game of the current week kicks off, and in the off-season, the strip SHALL show the season's leaders without turning over.

**Rationale:** A week with no games played has no leaders; in the off-season the season is the last one played.
**Traces to:** 9.9.12.1
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_season_only_before_kickoff`

#### Scenario: Wednesday
- **WHEN** a visitor opens Home on the Wednesday before week 14's first game
- **THEN** the strip's label reads the season's leaders and stays so after a full pass

### Requirement: 9.9.12.2 Strip stops and pauses
The strip SHALL stop moving while the pointer is over it or keyboard focus is in it, and carry a pause button of at least 48 x 48 px whose choice holds on every page until the browser tab closes.

**Rationale:** WCAG 2.2 success criterion 2.2.2 (Pause, Stop, Hide) for moving content that lasts over 5 seconds; Material Design 3 touch targets.
**Traces to:** 9.9.12; 9.4.4
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_strip_stops_and_pauses`

#### Scenario: Paused, then another page
- **WHEN** a visitor pauses the strip on Home and opens Season
- **THEN** the strip on Season is still and its button offers Play

### Requirement: 9.9.12.3 Label switches the list
The strip's label SHALL be a button that turns the strip to the other list at once.

**Rationale:** A visitor who wants the season's leaders need not wait a full pass (Design Pass Mockup).
**Traces to:** 9.9.12; 9.9.12.1
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_label_switches_the_list`

#### Scenario: Press the label
- **WHEN** a visitor presses the label while the week's running backs scroll
- **THEN** the strip shows the season's leaders from the quarterbacks

### Requirement: 9.9.12.4 Still under reduced motion
For a visitor whose device asks for reduced motion the strip SHALL hold still, with no movement, turn or animation, and with a list that scrolls by hand.

**Rationale:** WCAG 2.2 success criterion 2.3.3; the label button still switches lists.
**Traces to:** 9.9.12; 9.4.4
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_still_under_reduced_motion`

#### Scenario: Reduced motion
- **WHEN** a visitor with reduced motion set waits 60 seconds on Home
- **THEN** the strip is where it started and its label has not changed

### Requirement: 9.9.12.5 Where a leader is, on the strip
Each leader on the strip SHALL carry a dot in his Manager's colour, or a hollow gold dot for a free agent, and a tooltip naming his Manager with "on the bench" for a Player not started, or "Free agent".

**Rationale:** Owner 2026-12-12: free agents and benched Players tagged as such.
**Traces to:** 9.9.12; 6.4.3.1.3; 9.9.5
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_where_a_leader_is`

#### Scenario: A free agent
- **WHEN** a free agent is the week's third quarterback
- **THEN** his entry carries a hollow gold dot and the tooltip "Free agent"

### Requirement: 9.9.12.6 Strip follows live updates
The strip SHALL take its lists from the newest data the page has, the live bundle included, and redraw when a live update arrives without restarting its pass.

**Rationale:** Owner 2026-12-12: the strip is live.
**Traces to:** 9.9.12; 5.2.3.2
**Verified by:** Test: `tests/layout/test_next_leaders.py::test_strip_follows_live_updates`

#### Scenario: A new leader mid-pass
- **WHEN** a live update puts a new running back first while the strip shows the week's wide receivers
- **THEN** the running backs' group, when next shown, lists him first, and the wide receivers keep scrolling from where they were

### Requirement: 9.9.5.3 Manager colours as text
Each Manager colour SHALL have a text tone with at least 4.5:1 contrast on the card and raised backgrounds, a deep colour raised to the lowest lightness, in steps of 0.01, that reaches it, hue and chroma kept.

**Rationale:** Owner 2026-12-12: names in their colours, not dots. Deep colours (lightness 0.535) fall below 4.5:1 as text; the tones land at 0.62 to 0.66.
**Traces to:** 9.9.5; 9.7
**Verified by:** Test: `tests/test_colour_contrast.py::test_manager_text_tones`

#### Scenario: A deep colour
- **WHEN** Willy's colour is the deep tone of hue 100
- **THEN** his name is written at lightness 0.64, chroma 0.13, hue 100, with at least 4.5:1 contrast on a card and on a raised row

### Requirement: 9.2 Fits a phone
Every page SHALL fit each tested phone width, down to 360 px, without the page scrolling sideways.

**Rationale:** Moved from league-odds-site by next-cutover; it now covers every page of the site.
**Traces to:** 9
**Verified by:** Test: `tests/layout/test_layout.py::test_control_keeps_the_layout`; Test: `tests/layout/test_layout.py::test_wide_fonts_do_not_scroll_sideways`

#### Scenario: Narrowest phone
- **WHEN** any page opens at 360 px
- **THEN** the page does not scroll sideways

### Requirement: 9.3 Public pages
Anyone with the link SHALL be able to view every page without signing in.

**Rationale:** Moved from league-odds-site by next-cutover.
**Traces to:** 9
**Verified by:** Inspection: the live site opened in a private browser window shows every page

#### Scenario: Private window
- **WHEN** a visitor opens any page in a private window
- **THEN** the page shows without a sign-in

### Requirement: 11.1 Static site
The site SHALL be static files, with no server code, no sign-in and no calls to Sleeper from the visitor's browser.

**Rationale:** Moved from league-odds-site by next-cutover.
**Traces to:** 11; 12
**Verified by:** Inspection: `site/` holds only HTML, CSS, JavaScript and data files, and its scripts fetch only `site/data/` and the relay

#### Scenario: Scripts fetch
- **WHEN** the site's scripts are inspected
- **THEN** they fetch only the site's data files and the relay

### Requirement: 11.1.1 Works without the relay
Every page SHALL show its published data when the refresh relay is not configured or does not answer.

**Rationale:** Moved from league-odds-site by next-cutover; its test now loads the site's pages.
**Traces to:** 11.1
**Verified by:** Test: `tests/layout/test_layout.py::test_older_bundle_and_relay_down_are_ignored`

#### Scenario: Relay down
- **WHEN** the relay does not answer
- **THEN** the page shows its published data

### Requirement: 9.9.13 Classic addresses forwarded
The site's root page SHALL open each classic address `#<league>/<page>/<extra>` as the page and address state listed for it in the forwarding table of `docs/next-site.md`, and any other classic address as that league's Home.

**Rationale:** Owner decision for next-cutover: forward old links, and the classic default (the Forecasts table) opens Home.
**Traces to:** 9.9; 9
**Verified by:** Test: `tests/layout/test_cutover.py::test_classic_addresses_forward`

#### Scenario: Classic Games week
- **WHEN** a visitor opens `/#dynasty/games/7`
- **THEN** the Week page opens with league dynasty and week 7

#### Scenario: Classic default
- **WHEN** a visitor opens `/#redraft`
- **THEN** Home opens for the redraft league

### Requirement: 9.9.13.1 Manager names in classic addresses
A classic Managers address SHALL open that Manager's club page when its name matches a directory or Sleeper name in the league, and the Managers wall otherwise.

**Traces to:** 9.9.13; 4.5.13
**Verified by:** Test: `tests/layout/test_cutover.py::test_classic_manager_address`

#### Scenario: Known name
- **WHEN** a visitor opens a classic Managers address with a current Manager's name
- **THEN** that Manager's club page opens

#### Scenario: Unknown name
- **WHEN** the name matches no Manager
- **THEN** the Managers wall opens

### Requirement: 9.9.14 Redesign addresses forwarded
A request for an address under `/next/` SHALL open the same page and query at the site root.

**Rationale:** Owner decision for next-cutover: forward both the classic and the `/next/` addresses.
**Traces to:** 9.9; 9
**Verified by:** Test: `tests/layout/test_cutover.py::test_next_addresses_forward`

#### Scenario: Bookmarked redesign page
- **WHEN** a visitor opens `/next/week.html?league=dynasty&week=7`
- **THEN** `/week.html?league=dynasty&week=7` opens

### Requirement: 9.9.15 Every link resolves
Every link, script, stylesheet and image reference in the deployed site SHALL resolve to a file in the deploy.

**Traces to:** 9.9; 9
**Verified by:** Test: `tests/test_site_links.py::test_every_reference_resolves`

#### Scenario: Moved files
- **WHEN** the site is built after the move to the root
- **THEN** no page refers to a missing file

### Requirement: 9.9.16 Classic site kept at a tag
The last classic site SHALL stay runnable from the git tag `classic-site-final`.

**Rationale:** Owner decision in the next-cutover explore: archive, not delete.
**Traces to:** 9.9; 10
**Verified by:** Inspection: `git checkout classic-site-final`, then `python -m ffapp build` and a local server show the classic Forecasts page

#### Scenario: Tag checked out
- **WHEN** the tag is checked out and built
- **THEN** the classic site runs locally

### Requirement: 9.9.16.1 Classic files in the archive folder
The classic site's files SHALL be kept under `archive/classic-site/`, outside the deploy and skipped by the site's scanners and tests.

**Traces to:** 9.9.16
**Verified by:** Test: `tests/test_next_site.py::test_classic_archive_outside_the_deploy`

#### Scenario: Deploy built
- **WHEN** the deploy uploads `site/`
- **THEN** no classic file is in it

### Requirement: 9.9.17 Open to search
No page SHALL carry a `noindex` robots tag.

**Rationale:** Replaces 9.9.1: the redesign was kept out of search only while it stood beside the classic site.
**Traces to:** 9.9; 9.3
**Verified by:** Test: `tests/test_next_site.py::test_pages_open_to_search`

#### Scenario: Any page
- **WHEN** any page's head is read
- **THEN** it has no noindex robots tag
