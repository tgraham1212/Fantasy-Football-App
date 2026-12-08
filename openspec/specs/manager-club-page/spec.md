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
The Manager and the open tab SHALL be kept in the address as `manager=` and `tab=` (`overview` or `h2h`).

**Rationale:** A link or a reload returns to the same place, as on the Player profile (3.9.1).
**Traces to:** 4.16
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_page_address`

#### Scenario: Head to Head, reloaded
- **WHEN** a visitor opens a club page's Head to Head tab and reloads
- **THEN** the address holds `tab=h2h` and the same tab of the same Manager is shown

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

### Requirement: 4.16.3.2 Tabs to come
The tab row SHALL show Players, Records, Trades and Drafts after Overview and Head to Head as greyed-out tabs that open nothing and are announced as unavailable.

**Rationale:** Owner decision 2026-12-08: greyed out until next-managers-b and -c build them.
**Traces to:** 4.16.3
**Verified by:** Test: `tests/layout/test_next_managers.py::test_tabs_to_come`

#### Scenario: Six tabs
- **WHEN** a club page is shown
- **THEN** the tab row reads Overview, Head to Head, Players, Records, Trades and Drafts, and the last four are not links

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
Below 700 px, the club page SHALL be one column: on Overview in the order This Season, Roster, Every Season, Club Legends; on Head to Head the cards first, then rows showing the opponent, record and points difference, with the playoff record and last meeting in the part that opens on a tap.

**Rationale:** Board R14-Managers, section 4: what is happening now leads on a phone.
**Traces to:** 4.16; 9.2
**Verified by:** Test: `tests/layout/test_next_managers.py::test_club_page_on_a_phone`

#### Scenario: 390 px
- **WHEN** a club page is shown at 390 px
- **THEN** This Season is the first card, every row and control is 48 px high or more, and the page does not scroll sideways

### Requirement: 4.16.7 Club page text fit
Every piece of text on the wall and the club page SHALL meet the text fit requirements 3.8.13, 3.8.13.1 and 3.8.13.2 at each standard width, with the stored data and with the longest stored values in every slot.

**Rationale:** Owner's standing rule (2026-12-02): text stays inside its card, clear of other text, and whole.
**Traces to:** 4.16; 3.8.13
**Verified by:** Test: `tests/layout/test_next_managers.py::test_managers_text_fit`

#### Scenario: Longest names
- **WHEN** every Manager has a 20-character name and a 22-character Team Name and each view is shown at 360 px
- **THEN** no text leaves its card, overlaps other text or is cut off
