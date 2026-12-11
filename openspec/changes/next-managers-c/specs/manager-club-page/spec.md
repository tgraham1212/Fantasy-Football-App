## RENAMED Requirements

- FROM: `### Requirement: 4.16.3.2 Tabs to come`
- TO: `### Requirement: 4.16.3.2 Six open tabs`

## MODIFIED Requirements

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

### Requirement: 4.16.6 Club page on a phone
Below 700 px, the club page SHALL be one column: on Overview in the order This Season, Roster, Every Season, Club Legends; on Head to Head the cards first, then rows that open on a tap; on Players, Records, Trades and Drafts each card under the last, in the order of the wider page.

**Rationale:** Board R14-Managers, section 4: what is happening now leads on a phone. Board R16-ManagerTabs, section 6, for Trades and Drafts.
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

## ADDED Requirements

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
