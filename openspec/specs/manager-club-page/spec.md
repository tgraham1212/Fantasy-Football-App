# manager-club-page Specification

## Purpose
The Managers tab at `/next/managers.html`: a wall of Manager cards, and a club page for every Manager who has held a roster in the shown league, with a top bar in the Manager's colour and the tabs Overview and Head to Head (canvas boards R7-Overview, R7-H2H and R14-Managers). The Players, Records, Trades and Drafts tabs are added by later changes.

## Requirements

### Requirement: 4.16 Managers page
The page `/next/managers.html` SHALL show the wall of Manager cards of the shown league and, when the address names a Manager with `manager=`, that Manager's club page.

**Rationale:** Owner decisions 2026-11-28 (six tabs) and 2026-12-08 (a wall, then a club page each).
**Traces to:** 4; 9.9.6
**Verified by:** Test: `tests/layout/test_next_managers.py::test_managers_page`

#### Scenario: The tab
- **WHEN** a visitor opens the Managers tab of the dynasty league
- **THEN** the wall is shown with 12 current Managers and 4 former Managers, and no placeholder text

#### Scenario: A club page
- **WHEN** a visitor picks a Manager's card
- **THEN** that Manager's club page opens on the Overview tab and the address holds `manager=` with the Manager's Sleeper user id

### Requirement: 4.16.1 Club page state in the address
The Manager and the open tab SHALL be kept in the address as `manager=` and `tab=` (`overview`, `h2h`, `players`, `records`, `trades` or `drafts`).

**Rationale:** A link or a reload returns to the same place, as on the Player profile (3.9.1).
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_page_address`

#### Scenario: Head to Head, reloaded
- **WHEN** a visitor opens a club page's Head to Head tab and reloads
- **THEN** the address holds `tab=h2h` and the same tab of the same Manager is shown

#### Scenario: Records, reloaded
- **WHEN** a visitor opens a club page's Records tab and reloads
- **THEN** the address holds `tab=records` and the same tab of the same Manager is shown

#### Scenario: Drafts, reloaded
- **WHEN** a visitor opens a club page's Drafts tab and reloads
- **THEN** the address holds `tab=drafts` and the same tab of the same Manager is shown

### Requirement: 4.16.1.1 Unknown Manager
For a `manager=` that matches no Manager of the shown league, the page SHALL show one line saying so and a link to the wall.

**Rationale:** A person in one league has no page in the other; a mistyped address should not show an empty page.
**Traces to:** 4.16.1
**Verified by:** Test: `tests/layout/test_next_managers.py::test_unknown_manager`

#### Scenario: A redraft-only Manager in dynasty
- **WHEN** a visitor opens a redraft-only Manager's id with `league=dynasty`
- **THEN** the page shows the line and the link, and no cards

### Requirement: 4.16.2 Wall of Manager cards
The wall SHALL show one card for each current Manager, in standings order, with the Manager's colour, name, Team Name, place, record, Playoff Forecast, ELO, last five results and all-time record, the whole card a link to the club page.

**Rationale:** Owner decision 2026-12-08 (board R14-Managers): the tab's landing view.
**Traces to:** 4.16; 9.9.5
**Verified by:** Test: `tests/layout/test_next_managers.py::test_wall`

#### Scenario: Standings order
- **WHEN** the dynasty wall is shown
- **THEN** the first card is the Manager in 1st place, each card's record and Playoff Forecast equal the league file, and its colour is that Manager's

### Requirement: 4.16.2.1 Former Managers on the wall
Former Managers SHALL follow the current Managers on the wall under their own heading, in the grey former colour, each with their seasons and all-time record and linking to their club page.

**Rationale:** Owner decision 2026-12-08. Grey for a former Manager is the site's rule (9.9.5).
**Traces to:** 4.16.2; 9.9.5
**Verified by:** Test: `tests/layout/test_next_managers.py::test_wall_former_managers`

#### Scenario: Dynasty
- **WHEN** the dynasty wall is shown
- **THEN** four grey cards follow the heading Former Managers, and the redraft wall has no such heading

### Requirement: 4.16.2.2 Wall on a phone
Below 700 px, the wall SHALL be a list with one row a Manager, at least 48 px high, showing place, colour, name, last five results, record and Playoff Forecast.

**Rationale:** Board R14-Managers, section 4. Twelve cards in one column would run to six screens.
**Traces to:** 4.16.2; 9.2
**Verified by:** Test: `tests/layout/test_next_managers.py::test_wall_on_a_phone`

#### Scenario: 360 px
- **WHEN** the wall is shown at 360 px
- **THEN** each Manager is one row of 48 px or more and the page does not scroll sideways

### Requirement: 4.16.3 Club page top bar
The club page SHALL open with a top bar holding a band in the Manager's colour, the Manager's name, the current Team Name and first season, and the all-time record, playoff appearances, ELO and rival.

**Rationale:** Owner decision 2026-12-08: a band and accents on the normal dark page, as on the Player profile.
**Traces to:** 4.16; 9.9.5; 4.5
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_top_bar`

#### Scenario: A current Manager
- **WHEN** a current dynasty Manager's club page is shown
- **THEN** the band is that Manager's colour and the four figures equal the Manager file

### Requirement: 4.16.3.3 Title and toilet bowl medals
The top bar SHALL show, between the Manager's name and the figures, one Champion medal for each title and one Toilet Bowl medal for each toilet bowl, each named with its season.

**Rationale:** Owner decision 2026-12-08 (board R15-ClubPage): medals in place of a Titles figure, the Champion medal being the Players' (3.9.2.2), and a toilet bowl medal drawn for this page.
**Traces to:** 4.16.3; 4.5.3
**Verified by:** Test: `tests/layout/test_next_managers.py::test_title_and_toilet_bowl_medals`

#### Scenario: A title and a toilet bowl
- **WHEN** a redraft Manager has won one title and finished in the toilet bowl once
- **THEN** one Champion medal and one Toilet Bowl medal are shown, each with its season as its name

#### Scenario: Neither
- **WHEN** a Manager has no title and no toilet bowl
- **THEN** no medal is shown and the figures keep their place

### Requirement: 4.16.3.1 Manager picker
The club page SHALL offer a picker listing every Manager of the shown league, current Managers first, that opens the picked Manager's club page on the tab already open.

**Rationale:** The board's row of twelve chips does not fit a phone; one picker serves every width.
**Traces to:** 4.16.3
**Verified by:** Test: `tests/layout/test_next_managers.py::test_manager_picker`

#### Scenario: From Head to Head
- **WHEN** a visitor on one Manager's Head to Head tab picks another Manager
- **THEN** the other Manager's Head to Head tab opens

### Requirement: 4.16.3.2 Six open tabs
The tab row SHALL show Overview, Head to Head, Players, Records, Trades and Drafts, in that order, each a link that opens its tab.

**Rationale:** Board R16-ManagerTabs: next-managers-c builds the last two tabs, so none is greyed out.
**Traces to:** 4.16.3
**Verified by:** Test: `tests/layout/test_next_managers.py::test_six_open_tabs`

#### Scenario: Six tabs
- **WHEN** a club page is shown
- **THEN** the tab row reads Overview, Head to Head, Players, Records, Trades and Drafts, and all six are links

#### Scenario: Picking another Manager
- **WHEN** a visitor on the Trades tab picks another Manager in the picker
- **THEN** that Manager's Trades tab is shown

### Requirement: 4.16.4 Overview tab
For a current Manager, the Overview tab SHALL show four cards: Roster, This Season, Every Season and Club Legends.

**Rationale:** Board R7-Overview, as revised in Round 6.
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_managers.py::test_overview_tab`

#### Scenario: A current Manager
- **WHEN** a current Manager's club page is opened
- **THEN** the Overview tab is open and the four cards are drawn

### Requirement: 4.16.4.5 Roster card
The Roster card SHALL list every Player on the Manager's roster in the groups starters, bench, injured reserve and taxi squad, each with lineup slot, name, NFL team, injury status, position rank, season WAR on a bar from the centre, and points per game.

**Rationale:** Board R7-Overview; owner, Round 6: the whole roster, not just the starters.
**Traces to:** 4.16.4; 3.8.11
**Verified by:** Test: `tests/layout/test_next_managers.py::test_roster_card`

#### Scenario: A full roster
- **WHEN** a current Manager's Overview is shown
- **THEN** the card has as many rows as the Manager file's roster, in its order, and each Player's WAR and position rank equal the Players hub file

#### Scenario: Redraft
- **WHEN** a redraft Manager's Overview is shown
- **THEN** the card has no taxi squad group

### Requirement: 4.16.4.5.2 Keeper eligible badge
On a redraft Manager's Roster card, each keeper-eligible Player SHALL carry a gold badge reading "KE" after his name at 700 px and wider, and the words "Keeper eligible" in the line under his name below 700 px.

**Rationale:** Owner review 2026-12-08: the redraft roster needs the keeper badge, as on the current site (4.4.6.5).
**Traces to:** 4.16.4.5; 4.4.6.5
**Verified by:** Test: `tests/layout/test_next_managers.py::test_keeper_eligible_badge`

#### Scenario: Redraft
- **WHEN** a redraft Manager with three keeper-eligible Players is shown at 1280 px
- **THEN** those three rows, and no others, have the badge

#### Scenario: Dynasty
- **WHEN** a dynasty Manager's roster is shown
- **THEN** no row has the badge

### Requirement: 4.16.4.6 Overview columns
At 1160 px and wider, the Overview's two columns SHALL end within 250 px of each other for every current Manager, with Club Legends beside a roster of 18 or more Players and across the page below a shorter one.

**Rationale:** Owner review 2026-12-08: the right side ran up to 620 px longer. Measured after: within 228 px.
**Traces to:** 4.16.4
**Verified by:** Test: `tests/layout/test_next_managers.py::test_overview_columns_are_even`

#### Scenario: A redraft roster
- **WHEN** a redraft Manager with 15 Players is shown at 1280 px
- **THEN** the Roster ends within 250 px of Every Season, and Club Legends runs across the page below with its three tiers side by side

### Requirement: 4.16.4.5.1 Slot colours
Each starting lineup slot on the Roster card SHALL be drawn in its position's colour, a flex slot in the colours of the three positions it can hold, an injured reserve slot tinted in the worse colour, a taxi squad slot tinted in gold, and a bench slot plain.

**Rationale:** Owner decisions 2026-12-08 (wireframe review). IR and taxi keep the current site's red and amber.
**Traces to:** 4.16.4.5; 9.7
**Verified by:** Test: `tests/layout/test_next_managers.py::test_roster_slot_colours`

#### Scenario: FLEX
- **WHEN** a roster with a FLEX starter is shown
- **THEN** the FLEX slot shows the running back, wide receiver and tight end colours side by side, and the QB slot shows the quarterback colour

#### Scenario: Injured reserve and taxi
- **WHEN** a dynasty roster with an injured reserve Player and a taxi squad Player is shown
- **THEN** the IR slot is tinted red and the TX slot amber, each a dark fill with coloured text, and the BN slots are plain

### Requirement: 4.16.4.1 This Season card
The This Season card SHALL show the current season's record, place, points for and ELO, the Playoff Forecast with its value after each week as a line, the last five results, the last result and the next game with its win probability.

**Rationale:** Board R7-Overview; owner, Round 6: a fuller This Season.
**Traces to:** 4.16.4; 1.1
**Verified by:** Test: `tests/layout/test_next_managers.py::test_this_season_card`

#### Scenario: Mid-season
- **WHEN** a current Manager's Overview is shown in Week 13
- **THEN** the four figures and the Playoff Forecast equal the league file, and the line has one point for each forecast week

### Requirement: 4.16.4.2 Every Season card
The Every Season card SHALL show one point for each season the Manager held a roster, joined by a line and placed by final place with 1st at the top, the place written above it, a playoff season in the better colour and the season in progress as a dashed ring.

**Rationale:** Owner review 2026-12-08: a line graph with medals, in place of bars.
**Traces to:** 4.16.4; 4.5.2
**Verified by:** Test: `tests/layout/test_next_managers.py::test_every_season_card`

#### Scenario: Five seasons
- **WHEN** a Manager has four finished seasons and one in progress
- **THEN** five points are shown on one line, the highest for the best place, and the fifth is a dashed ring joined by a dashed step

### Requirement: 4.16.4.2.1 Season medals
On the Every Season card, the point of a season in which the Manager won the title or the toilet bowl SHALL be that honour's medal: the Champion medal or the Toilet Bowl medal.

**Rationale:** Owner review 2026-12-08: champion and toilet bowl icons on the line.
**Traces to:** 4.16.4.2; 4.16.3.3
**Verified by:** Test: `tests/layout/test_next_managers.py::test_every_season_card`

#### Scenario: A title and a toilet bowl
- **WHEN** a Manager won the title in 2022 and the toilet bowl in 2025
- **THEN** the 2022 point is the Champion medal and the 2025 point the Toilet Bowl medal

### Requirement: 4.16.4.3 Club Legends card
The Club Legends card SHALL list the Manager's Legends, Icons and Favorites by tier, each Player with club WAR and seasons on the roster, and the words "None yet" for an empty tier.

**Rationale:** Board R7-Overview. Owner review 2026-12-08: the lines naming Players one elite season from a tier are removed.
**Traces to:** 4.16.4; 3.3.9.6
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_legends_card`

#### Scenario: Two Legends, no Favorites
- **WHEN** a Manager has two Legends, four Icons and no Favorites
- **THEN** the card lists them under their tiers, and Favorites reads "None yet"

### Requirement: 4.16.4.4 Former Manager Overview
For a former Manager, the Overview tab SHALL show, in place of the Roster and This Season cards, a summary with their seasons, record, win percentage, final places, playoff appearances, points difference, last places and best Player, beside Every Season and Club Legends.

**Rationale:** Owner decision 2026-12-08: a full page in grey, holding what the History card held.
**Traces to:** 4.16.4; 4.5.1
**Verified by:** Test: `tests/layout/test_next_managers.py::test_former_manager_page`

#### Scenario: One season
- **WHEN** the club page of a Manager who held a dynasty roster in 2022 only is shown
- **THEN** the band is grey, there is no Roster or This Season card, and the summary reads 2022, 1 season, 6–8 and 42.9%

### Requirement: 4.16.5 Head to Head tab
The Head to Head tab SHALL show one row for each Manager ever met, with the record, the playoff record, the points difference on a bar from the centre and the last meeting, ordered by points difference, highest first.

**Rationale:** Board R7-H2H; owner, Round 6: liked the head-to-head chart.
**Traces to:** 4.16; 4.5.4
**Verified by:** Test: `tests/layout/test_next_managers.py::test_head_to_head`

#### Scenario: Fifteen opponents
- **WHEN** a dynasty Manager who has met 15 Managers opens Head to Head
- **THEN** 15 rows are shown, each record equal to the Manager file, the largest positive difference first

### Requirement: 4.16.5.1 Small sample marked
A Head to Head row with fewer than 5 games SHALL show its record in the muted text colour with the words "small sample".

**Rationale:** Owner decision 2026-12-08: 5 games. 35 of 108 dynasty pairs have met fewer than 3 times.
**Traces to:** 4.16.5
**Verified by:** Test: `tests/layout/test_next_managers.py::test_h2h_small_sample`

#### Scenario: Two games
- **WHEN** a row has 2 games and another has 5
- **THEN** the first is muted and marked, the second is not

### Requirement: 4.16.5.2 Rival card
The Head to Head tab SHALL show the Manager's rival with the record against them and the next meeting where one is scheduled, and no rival card where the Manager has none.

**Rationale:** Board R7-H2H. The rival is manager-history's: the configured pair, or the nemesis over 5 games (4.5.7.1).
**Traces to:** 4.16.5; 4.5.7
**Verified by:** Test: `tests/layout/test_next_managers.py::test_rival_card`

#### Scenario: No nemesis yet
- **WHEN** a dynasty Manager has met no opponent 5 times with a losing record
- **THEN** no rival card is shown and the top bar's rival reads a dash

### Requirement: 4.16.5.3 Favourite, toughest and most played
The Head to Head tab SHALL name the favourite opponent (best win rate), the toughest opponent (worst win rate) and the most played, the first two among opponents met 5 or more times with ties broken by points difference, and a dash where none qualifies.

**Rationale:** Owner decision 2026-12-08: 5 games, so a 1–0 record cannot take a title.
**Traces to:** 4.16.5
**Verified by:** Test: `tests/layout/test_next_managers.py::test_h2h_titles`

#### Scenario: A 2–0 record
- **WHEN** a Manager is 2–0 against one opponent and 6–2 against another
- **THEN** the favourite opponent is the one met 8 times

### Requirement: 4.16.6 Club page on a phone
Below 700 px, the club page SHALL be one column: on Overview in the order This Season, Roster, Every Season, Club Legends; on Head to Head the cards first, then rows that open on a tap; on Players, Records, Trades and Drafts each card under the last, in the order of the wider page.

**Rationale:** Boards R14-Managers, section 4, and R16-ManagerTabs, section 6: now leads.
**Traces to:** 4.16; 9.2
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_page_on_a_phone`

#### Scenario: 390 px
- **WHEN** a club page is shown at 390 px
- **THEN** This Season is the first card, every row and control is 48 px high or more, and the page does not scroll sideways

#### Scenario: Records at 390 px
- **WHEN** a club page's Records tab is shown at 390 px
- **THEN** the nine report card cards are one column and the page does not scroll sideways

#### Scenario: Trades and Drafts at 360 px
- **WHEN** a club page's Trades tab and Drafts tab are shown at 360 px
- **THEN** each is one column, every row and control is 48 px high or more, and the page does not scroll sideways

### Requirement: 4.16.7 Club page text fit
Every piece of text on the wall and the club page SHALL meet the text fit requirements 3.8.13, 3.8.13.1 and 3.8.13.2 at each standard width, with the stored data and with the longest stored values in every slot.

**Rationale:** Owner's standing rule (2026-12-02): text stays inside its card, clear of other text, and whole.
**Traces to:** 4.16; 3.8.13
**Verified by:** Test: `tests/layout/test_next_managers.py::test_managers_text_fit`

#### Scenario: Longest names
- **WHEN** every Manager has a 20-character name and a 22-character Team Name and each view is shown at 360 px
- **THEN** no text leaves its card, overlaps other text or is cut off

### Requirement: 4.16.8 Players tab
For a current Manager, the Players tab SHALL show three cards: Best Lineup on Paper, WAR by Position and WAR Earned on This Roster.

**Rationale:** Board "Manager: Players tab" (canvas page Final), as reworked in Round 7.
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_players_tab`

#### Scenario: A current Manager
- **WHEN** a current Manager's Players tab is opened
- **THEN** the three cards are drawn and the address holds `tab=players`

### Requirement: 4.16.8.1 Best Lineup on Paper card
The Best Lineup on Paper card SHALL show, for each position of the lineup comparison (4.5.14), the Players chosen, the Manager's points per game above replacement, the league average and the rank among the current Managers, beside a radar with one spoke a position.

**Rationale:** Board "Manager: Players tab"; owner, Round 7: a small radar beside a table, not a large chart.
**Traces to:** 4.16.8; 4.5.14
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_best_lineup_card`

#### Scenario: Six positions
- **WHEN** a dynasty Manager's Players tab is shown
- **THEN** the table has the rows QB, RB, WR, TE, FLEX and DEF, each value, average and rank equal the Manager file, and the radar has six spokes

### Requirement: 4.16.8.2 WAR by Position card
The WAR by Position card SHALL show the Manager's all-time roster WAR at each position (3.3.9.3) on a bar from the centre, right in the better colour for a positive value and left in the worse colour for a negative one, with the value to 1 decimal place.

**Rationale:** Board "Manager: Players tab": where the roster has been strong and weak.
**Traces to:** 4.16.8; 3.3.9.3; 9.9.4
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_war_by_position_card`

#### Scenario: A weak position
- **WHEN** a Manager's all-time wide receiver WAR is below zero
- **THEN** the WR bar runs left in the worse colour and its value carries a minus sign

### Requirement: 4.16.8.3 Roster WAR grid
The WAR Earned on This Roster card SHALL list every Player the roster WAR file holds for the Manager, each with position, name, club tier, the WAR of each season on a blue-to-red cell, a line of the running total, weeks on the roster and total WAR.

**Rationale:** Owner decision 2026-12-08: every Player who has been on the roster, defences and kickers included.
**Traces to:** 4.16.8; 3.3.9; 3.3.9.6.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_roster_war_grid`

#### Scenario: Every Player
- **WHEN** the roster WAR file holds 98 Players for a Manager
- **THEN** the grid has 98 rows and each row's season cells, weeks and total equal the file

#### Scenario: A season off the roster
- **WHEN** a Player was on the roster in 2023 and 2025 only
- **THEN** his 2022, 2024 and 2026 cells are empty

### Requirement: 4.16.8.3.1 Grid order
The grid SHALL open ordered by weeks on the roster, most first, ties by total WAR, and reorder on a press of the Player, Weeks, Total or a season heading, a second press reversing the order.

**Rationale:** Owner decision 2026-12-08: default order by total time on the roster; sortable as the Player standings are (3.8.5.2).
**Traces to:** 4.16.8.3; 3.8.5.2
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_order`

#### Scenario: Default
- **WHEN** the grid is first shown
- **THEN** the first row is the Player with the most weeks on the roster and the Weeks heading is marked as the sort

#### Scenario: By a season
- **WHEN** a visitor presses the 2025 heading
- **THEN** the rows are ordered by 2025 WAR, highest first, with Players off the roster that season last

### Requirement: 4.16.8.3.2 Grid filters
The grid SHALL carry a position picker and a name search that together limit its rows, with a count of the rows shown.

**Rationale:** Owner decision 2026-12-08: a Manager has had 57 to 190 Players; the controls are the Player standings' (3.8.5.1).
**Traces to:** 4.16.8.3; 3.8.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_filters`

#### Scenario: Running backs named Taylor
- **WHEN** a visitor picks RB and types "taylor"
- **THEN** only running backs whose name holds "taylor", in any letter case, are listed and the count equals the rows

#### Scenario: Nothing matches
- **WHEN** no Player matches
- **THEN** one line says so in place of the rows

### Requirement: 4.16.8.3.3 Grid scrolling box
At 700 px and wider, the grid SHALL sit in a box 12 rows high, plus or minus 1 row, that scrolls on its own, with the heading row fixed at its top, reachable and scrollable by keyboard.

**Rationale:** Owner decision 2026-12-08: scrollable, showing a decent number at once.
**Traces to:** 4.16.8.3; 9.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_scrolls_in_its_box`

#### Scenario: 98 Players at 1280 px
- **WHEN** the grid holds 98 rows
- **THEN** 11 to 13 rows are visible, the heading row stays in view while the rows scroll, and the page itself is no longer than with 12 rows

### Requirement: 4.16.8.3.4 Grid on a phone
Below 700 px, the grid SHALL be a list of rows at least 48 px high showing Player, tier, weeks and total, the first 15 with a "Show all" button, each row opening on a tap to its seasons, with no box that scrolls on its own.

**Rationale:** Owner decision 2026-12-08 (answer 2).
**Traces to:** 4.16.8.3; 4.16.6; 9.2
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_grid_on_a_phone`

#### Scenario: 390 px
- **WHEN** the grid holds 98 Players at 390 px
- **THEN** 15 rows and a "Show all" button are shown, a tap on a row shows that Player's seasons, and "Show all" lists all 98

### Requirement: 4.16.8.4 Former Manager Players tab
For a former Manager, the Players tab SHALL show WAR by Position and WAR Earned on This Roster, without Best Lineup on Paper.

**Rationale:** Owner decision 2026-12-08: a former Manager has no roster to start.
**Traces to:** 4.16.8; 4.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_former_manager_tabs`

#### Scenario: A former Manager
- **WHEN** a former Manager's Players tab is shown
- **THEN** two cards are drawn and neither is Best Lineup on Paper

### Requirement: 4.16.9 Records tab
For a current Manager, the Records tab SHALL show Best At and Weakest At, the report card under the heading Against the League, Personal Records and Luck, in that order.

**Rationale:** Board "Manager: Records tab (with the report card)"; owner, Round 7: the report card merged into Records.
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_records_tab`

#### Scenario: A current Manager
- **WHEN** a current Manager's Records tab is opened
- **THEN** the four parts are drawn in that order and the address holds `tab=records`

### Requirement: 4.16.9.1 Report card
The report card SHALL show one card for each measure of 4.5.15, with its name, the Manager's value, the rank among the current Managers on a chip from blue (best) to red (worst), and a strip with one dot a Manager, the worst at the left and this Manager's dot larger and in their colour.

**Rationale:** Board "Manager: Records tab"; owner, Round 6: the dot strips.
**Traces to:** 4.16.9; 4.5.15; 9.9.4
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_report_card`

#### Scenario: Third of twelve
- **WHEN** a Manager's all-time win rate is the third highest of 12
- **THEN** the card reads "3rd of 12" on a blue chip and the Manager's dot is the third from the right

#### Scenario: A tie
- **WHEN** two Managers share the third highest value
- **THEN** each card reads "Tied 3rd"

#### Scenario: Whose dot
- **WHEN** a visitor points at or taps a dot on a strip
- **THEN** that Manager's name shows under the strip, between "Worst" and "Best"

### Requirement: 4.16.9.1.1 Measure without a value
For a measure the Manager file gives no value (4.5.15.2), the card SHALL show the measure's name and words saying why, with no rank and no dot for that Manager, the other Managers' dots staying.

**Rationale:** Owner decision 2026-12-08 (answer 3): the "No trades" card, with all nine cards in both leagues.
**Traces to:** 4.16.9.1; 4.5.15.2
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_report_card_without_a_value`

#### Scenario: No trades
- **WHEN** a redraft Manager has made no trade
- **THEN** the Trade Net card reads "No trades", shows no rank, and its strip has 9 dots, none larger

### Requirement: 4.16.9.2 Best At and Weakest At
The Records tab SHALL name, under Best At, up to three measures where the Manager ranks highest in the upper half of the Managers ranked and, under Weakest At, up to three where the Manager ranks lowest in the lower half, with every measure tied on the third.

**Rationale:** Owner, 2026-12-08: three each, ties named; a Manager ranked 2nd is not "weakest" at it.
**Traces to:** 4.16.9; 4.5.15.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_best_and_weakest`

#### Scenario: Ranks 1, 2, 4, 4
- **WHEN** a Manager's best ranks are 1st, 2nd and two measures at 4th
- **THEN** Best At names four measures

#### Scenario: One weak measure
- **WHEN** a Manager ranks 10th of 12 on one measure and 3rd or better on the other eight
- **THEN** Weakest At names that one measure

#### Scenario: Nothing in the lower half
- **WHEN** a Manager ranks in the upper half on every measure
- **THEN** Weakest At reads that nothing is in the lower half of the league

### Requirement: 4.16.9.3 Personal Records
The Records tab SHALL show the Manager's eight records of 4.5.5, each with its value, the week or season and opponent, and its rank in league history (4.5.5.1).

**Rationale:** Board "Manager: Records tab"; owner, Round 6: the high score moves to Records.
**Traces to:** 4.16.9; 4.5.5; 4.5.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_personal_records`

#### Scenario: High score
- **WHEN** a Manager's high score is 170.64 in Week 8 of 2025 and ranks 4th
- **THEN** the card reads 170.6, "Week 8, 2025" with the opponent's name, and "4th in league history"

### Requirement: 4.16.9.3.1 League records held
Under Personal Records, the Records tab SHALL list every Record Book list of 4.8.9 on which the Manager holds first place, with its value and season, or one line saying the Manager holds none.

**Rationale:** The former Manager card on History held this list until 2026-12-08; owner, 2026-12-08: under Personal Records.
**Traces to:** 4.16.9.3; 4.8.9
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_league_records_held`

#### Scenario: Two records
- **WHEN** a Manager is first on the highest score and the largest win lists
- **THEN** both are listed with their values and seasons

#### Scenario: None
- **WHEN** a Manager is first on no list
- **THEN** one line says so

### Requirement: 4.16.9.4 Luck
The Records tab SHALL show the Manager's luck figures of 4.5.6 and 4.5.6.1: the all-play record and, each to 1 decimal place, wins above pace, opponents' points per game against the league average and bench points, with one help tip on the heading explaining all four.

**Rationale:** Board "Manager: Records tab"; owner, 2026-12-08: explanations in the help tip.
**Traces to:** 4.16.9; 4.5.6; 4.5.6.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_luck_card`

#### Scenario: Unlucky
- **WHEN** a Manager's wins above pace is −1.91
- **THEN** the figure reads −1.9 in the worse colour

### Requirement: 4.16.9.5 Former Manager Records tab
For a former Manager, the Records tab SHALL show Personal Records, the league records held and Luck, without Best At, Weakest At and the report card.

**Rationale:** Owner decision 2026-12-08 (answer 4): the report card ranks the current Managers.
**Traces to:** 4.16.9; 4.5.1
**Verified by:** Test: `tests/layout/test_next_manager_tabs.py::test_former_manager_tabs`

#### Scenario: A former Manager
- **WHEN** a former Manager's Records tab is shown
- **THEN** Personal Records, the league records held and Luck are drawn and no report card is

### Requirement: 4.16.5.4 Scored Most Against card
The Head to Head tab SHALL show, under the opponents table, a Scored Most Against card with a row for each Player on the Manager's list: position, name linked to his profile, starts, points on a bar, points per game, difference from his usual game, the Manager's record and his highest game.

**Rationale:** Board R16-ManagerTabs, section 4.
**Traces to:** 4.16.5; 4.5.16
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_scored_most_against_card`

#### Scenario: Ten Players
- **WHEN** a current dynasty Manager's Head to Head tab is shown at 1280 px
- **THEN** the card lists ten Players, most points first, each figure equal to the Manager file, and the longest bar belongs to the first row

#### Scenario: A former Manager
- **WHEN** a former Manager's Head to Head tab is shown
- **THEN** the card lists the Players who scored most against that Manager

### Requirement: 4.16.5.4.1 Scored Most Against on a phone
Below 700 px, each row of the Scored Most Against card SHALL show the position, the Player, one line with starts, points per game and the Manager's record, and the points, in a row at least 48 px high.

**Rationale:** Board R16-ManagerTabs, section 6: eight columns do not fit a phone.
**Traces to:** 4.16.5.4; 4.16.6
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_scored_most_against_on_a_phone`

#### Scenario: 390 px
- **WHEN** the card is shown at 390 px
- **THEN** ten rows are shown, each 48 px high or more, and the page does not scroll sideways

### Requirement: 4.16.10 Trades tab
The Trades tab SHALL show, for a Manager with a trade, the trade tiles, Trade Partners, Best Trades, Worst Trades and Every Trade, in that order.

**Rationale:** Board R16-ManagerTabs, section 1; decisions board: Trades reuses the History figures for one Manager.
**Traces to:** 4.16; 4.13.7
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_trades_tab`

#### Scenario: A Manager with 27 trades
- **WHEN** that Manager's Trades tab is shown at 1280 px
- **THEN** the five parts are drawn in that order, and Every Trade counts 27

### Requirement: 4.16.10.1 Trade tiles
The Trades tab SHALL lead with tiles for the number of trades with its place by count, the record (won, lost and even), net Initial WAR with its rank and, in a league with Full Chain WAR, net Full Chain WAR with its rank, each rank read from the trades file as "1st of 15".

**Rationale:** Board R16-ManagerTabs, section 1. Owner, 2026-12-08: redraft has no Full Chain figure.
**Traces to:** 4.16.10; 4.13.7.1
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_trade_tiles`

#### Scenario: Dynasty
- **WHEN** a dynasty Manager with the league's highest net Initial WAR opens Trades
- **THEN** four tiles are shown and the net Initial WAR tile reads "1st of 15"

#### Scenario: Redraft
- **WHEN** a redraft Manager with a trade opens Trades
- **THEN** three tiles are shown and none is Full Chain WAR

### Requirement: 4.16.10.2 Trade Partners card
The Trade Partners card SHALL show one row for each Manager traded with: name as a link to their club page, trades, record and the net WAR against them on a bar from the centre, ordered by trades, most first, then by net WAR.

**Rationale:** Board R16-ManagerTabs, section 1.
**Traces to:** 4.16.10; 4.13.10
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_trade_partners_card`

#### Scenario: Ten partners
- **WHEN** a Manager has traded with ten Managers
- **THEN** ten rows are shown, each equal to the trades file, the Manager with the most trades first, and a positive net WAR's bar runs right in the better colour

### Requirement: 4.16.10.3 Best Trades and Worst Trades
The Trades tab SHALL list the three trades with the Manager's highest margins under Best Trades and the three with the lowest margins below zero under Worst Trades, each with what the Manager got, the week and season, the other Managers and the margin to 0.01 WAR.

**Rationale:** Board R16-ManagerTabs, section 1: the trades a visitor asks about first.
**Traces to:** 4.16.10; 4.13.6
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_best_and_worst_trades`

#### Scenario: Twenty-seven trades
- **WHEN** a Manager has 27 trades, six of them behind the other side
- **THEN** Best Trades lists the three highest margins, highest first, and Worst Trades the three lowest, lowest first

#### Scenario: No trade behind
- **WHEN** none of a Manager's trades has a margin below zero
- **THEN** Worst Trades reads one line saying so

### Requirement: 4.16.10.4 Every Trade list
Every Trade SHALL list the Manager's trades, newest first: week and season, the other Managers, what the Manager got and gave, Initial WAR, Full Chain WAR where the league has it, the result and the size of its tree, each row a link to that trade's page on History.

**Rationale:** Board R16-ManagerTabs, section 1: the tree stays on History.
**Traces to:** 4.16.10; 4.14.9.5; 4.13.5
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_every_trade`

#### Scenario: Opening a trade
- **WHEN** a visitor chooses the row of a trade made in week 10, 2022
- **THEN** History's trade page for that trade is shown

#### Scenario: Picks in a trade
- **WHEN** a side holds a pick that has been used
- **THEN** the row names the pick's season and slot and the Player drafted with it

### Requirement: 4.16.10.4.1 Trade pickers
Every Trade SHALL carry a Season picker and a With picker, each opening on all, that limit the list to one season, to trades with one Manager, or to both.

**Rationale:** Board R16-ManagerTabs, section 1: a Manager has up to 35 trades.
**Traces to:** 4.16.10.4
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_trade_pickers`

#### Scenario: One partner
- **WHEN** a visitor picks a Manager the page's Manager has traded with 8 times
- **THEN** 8 rows are listed, each with that Manager

#### Scenario: Nothing matches
- **WHEN** the picked season and Manager have no trade in common
- **THEN** the list reads one line saying so

### Requirement: 4.16.10.4.2 Margin on the result
Each trade's result mark SHALL give the Manager's margin to 0.01 WAR as its hover and spoken text.

**Rationale:** Review of board R16-ManagerTabs: a trade can read "Lost" beside an Initial WAR near zero, because the result compares the two sides. Captions rule: hover before a new column.
**Traces to:** 4.16.10.4; 4.13.6
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_margin_on_the_result`

#### Scenario: A narrow loss
- **WHEN** a trade's result is lost with a margin of -0.61
- **THEN** the mark reads "Lost" and its hover and spoken text read "Lost by 0.61 WAR"

### Requirement: 4.16.10.5 Manager with no trades
For a Manager with no trade in the shown league, the Trades tab SHALL show the tiles with 0 trades and dashes and one line saying the Manager has made no trades, with no other card.

**Rationale:** Board R16-ManagerTabs, section 5: three of twelve redraft Managers have not traded.
**Traces to:** 4.16.10
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_manager_with_no_trades`

#### Scenario: A redraft Manager without a trade
- **WHEN** that Manager's Trades tab is shown
- **THEN** the Trades tile reads 0, the line is shown, and Trade Partners, Best Trades, Worst Trades and Every Trade are not drawn

### Requirement: 4.16.10.6 Trades on a phone
Below 700 px, the Trades tab SHALL show the tiles two across and each trade of Every Trade as a stacked row at least 48 px high, the first 10 with a "Show all" button.

**Rationale:** Board R16-ManagerTabs, section 6.
**Traces to:** 4.16.10; 4.16.6
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_trades_on_a_phone`

#### Scenario: 390 px
- **WHEN** a Manager with 27 trades opens Trades at 390 px
- **THEN** 10 trades and a "Show all" button are shown, and "Show all" lists all 27

### Requirement: 4.16.11 Drafts tab
The Drafts tab SHALL show the draft tiles, Class by Class, Every Pick, Best Picks and Worst Picks for the Manager, in both leagues.

**Rationale:** Board R16-ManagerTabs, sections 2 and 3; decisions board: Drafts reuses the History figures for one Manager.
**Traces to:** 4.16; 4.11.4
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_drafts_tab`

#### Scenario: Dynasty and redraft
- **WHEN** a dynasty Manager's and a redraft Manager's Drafts tabs are shown at 1280 px
- **THEN** each draws the five parts

### Requirement: 4.16.11.1 Draft tiles
The Drafts tab SHALL lead with six tiles read from the draft file's all-drafts summary: picks with the number of drafts, total WAR against slot with its rank, hits and busts each with their share of picks, steals and reaches.

**Rationale:** Board R16-ManagerTabs, section 2.
**Traces to:** 4.16.11; 4.11.4.2
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_draft_tiles`

#### Scenario: Twenty-four picks
- **WHEN** a Manager has 24 picks in 5 drafts, 4 of them hits, and ranks 12th of 16
- **THEN** the tiles read 24 and "5 drafts", "12th of 16", and 4 with "17% of picks"

### Requirement: 4.16.11.2 Class by Class card
Class by Class SHALL show one cell for each of the league's drafts with the Manager's total WAR against slot, number of picks and best pick, tinted in the better colour above +0.2 WAR and the worse colour below -0.2 WAR, and a "No picks" cell for a draft the Manager made no pick in.

**Rationale:** Board R16-ManagerTabs, section 2: which drafts made or cost the Manager.
**Traces to:** 4.16.11; 4.11.4; 9.9.4
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_class_by_class`

#### Scenario: Five drafts
- **WHEN** a dynasty Manager picked in all five drafts
- **THEN** five cells are shown, oldest first, each total equal to the draft file

#### Scenario: A draft without a pick
- **WHEN** a Manager traded away every pick of one draft
- **THEN** that draft's cell reads "No picks" and carries no tint

### Requirement: 4.16.11.2.1 Class still moving
A class whose grading window is open, or whose season is in progress, SHALL be marked "Still moving" in its cell.

**Rationale:** Board R16-ManagerTabs, section 2: three of five dynasty classes are inside their 3 season window, and their figures will change.
**Traces to:** 4.16.11.2; 4.11.2.2.1
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_class_still_moving`

#### Scenario: A rookie class in its second season
- **WHEN** a dynasty class of two seasons ago is shown beside one whose window has closed
- **THEN** the first is marked "Still moving" and the second is not

### Requirement: 4.16.11.3 Best Picks and Worst Picks
The Drafts tab SHALL list the Manager's three graded picks with the highest WAR against slot under Best Picks and the three with the lowest under Worst Picks, each with its season and pick, position, Player as a link to his profile, and the figure to 0.01 WAR.

**Rationale:** Board R16-ManagerTabs, section 2.
**Traces to:** 4.16.11; 4.11.2.2
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_best_and_worst_picks`

#### Scenario: Eighty-four picks
- **WHEN** a redraft Manager with 84 picks opens Drafts
- **THEN** each list holds three picks, and no pick is on both

### Requirement: 4.16.11.4 Every Pick table
Every Pick SHALL list the Manager's picks, latest draft first and in pick order: season, pick, position, Player linked to his profile, WAR, slot WAR, WAR against slot on a bar from the centre, and marks for hit, bust, injured, steal, reach and a kept Player.

**Rationale:** Board R16-ManagerTabs, sections 2 and 3: one table for every draft.
**Traces to:** 4.16.11; 4.11.4.1; 4.11.5
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_every_pick`

#### Scenario: A hit and a reach
- **WHEN** a pick is a hit and was taken before his ADP
- **THEN** its row carries both the Hit and the Reach marks

#### Scenario: A kept Player
- **WHEN** a redraft pick was a keeper
- **THEN** its row carries the KE mark

### Requirement: 4.16.11.4.1 Pick filters and order
Every Pick SHALL carry a Season picker, a Position picker and column headings that sort, the Season picker opening on all drafts for a Manager with 30 picks or fewer and on the league's latest draft for a Manager with more.

**Rationale:** Board R16-ManagerTabs, sections 2 and 3: a dynasty Manager has 3 to 24 picks, a redraft Manager 83 to 85.
**Traces to:** 4.16.11.4
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_pick_filters`

#### Scenario: Redraft
- **WHEN** a redraft Manager with 84 picks opens Drafts
- **THEN** the Season picker reads the latest draft and 14 picks are listed

#### Scenario: Sorting
- **WHEN** a visitor chooses the WAR Against Slot heading
- **THEN** the listed picks are ordered by that figure, highest first, and the heading shows the order

### Requirement: 4.16.11.4.2 Picks scrolling box
At 700 px and wider, Every Pick SHALL sit in a box 12 rows high, plus or minus 1 row, that scrolls on its own, with the heading row fixed at its top, reachable and scrollable by keyboard.

**Rationale:** Board R16-ManagerTabs, section 3; the same box as the roster WAR grid (4.16.8.3.3).
**Traces to:** 4.16.11.4; 9.1
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_picks_scroll_in_their_box`

#### Scenario: Eighty-four picks at 1280 px
- **WHEN** the Season picker is set to all drafts for a Manager with 84 picks
- **THEN** 11 to 13 rows are visible and the heading row stays in view while the rows scroll

### Requirement: 4.16.11.5 Drafts on a phone
Below 700 px, the Drafts tab SHALL show the tiles two across, Class by Class as a strip that scrolls sideways inside its card, and each pick as a two-line row at least 48 px high, the first 15 with a "Show all" button and no box that scrolls up and down on its own.

**Rationale:** Board R16-ManagerTabs, section 6.
**Traces to:** 4.16.11; 4.16.6
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_drafts_on_a_phone`

#### Scenario: 390 px
- **WHEN** a redraft Manager's Drafts tab is shown at 390 px with the Season picker on all drafts
- **THEN** 15 picks and a "Show all" button are shown, the class strip can be reached and scrolled by keyboard, and the page itself does not scroll sideways

### Requirement: 4.16.12 Former Manager Trades and Drafts tabs
For a former Manager, the Trades tab and the Drafts tab SHALL show the same parts as for a current Manager, from that Manager's own trades and picks.

**Rationale:** Board R16-ManagerTabs, section 5: the trade rankings and draft summaries already count former Managers.
**Traces to:** 4.16; 4.16.10; 4.16.11
**Verified by:** Test: `tests/layout/test_next_manager_trades.py::test_former_manager_trades_and_drafts`

#### Scenario: A former Manager with 8 trades
- **WHEN** that Manager's Trades tab is shown
- **THEN** the tiles, Trade Partners, Best Trades, Worst Trades and Every Trade are drawn, and Every Trade counts 8

#### Scenario: A former Manager with no trade
- **WHEN** a former Manager who never traded opens Trades
- **THEN** the no-trades line is shown
