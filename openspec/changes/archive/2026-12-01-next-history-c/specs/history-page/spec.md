# Spec Delta

## MODIFIED Requirements

### Requirement: 4.14.1 History sub-tabs
The open sub-tab SHALL be kept in the address as `tab=`, with Overview, Record Book, Trades and Drafts each a tab of the page.

**Rationale:** Owner decision 2026-11-30: Drafts is built in next-history-c, the last History tab to leave the current site.
**Traces to:** 4.14
**Verified by:** Test: `tests/layout/test_next_history.py::test_sub_tabs`

#### Scenario: Record Book in the address
- **WHEN** a visitor opens the Record Book sub-tab on the redraft History page
- **THEN** the address holds `tab=records`, the Trades tab links to `history.html?tab=trades`, and the Drafts tab links to `history.html?tab=drafts`

## ADDED Requirements

### Requirement: 4.14.10 Drafts tab
The Drafts sub-tab SHALL show one draft of the shown league, the latest at first, with a picker listing every stored draft and the chosen draft kept in the address as `draft=`.

**Rationale:** One page holds every season's draft, this season's included (owner decision 2026-11-30; boards R10-Drafts-3 and PH-Drafts-2).
**Traces to:** 4.14; 4.11
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_drafts_tab`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/next/history.html?league=dynasty&tab=drafts`
- **THEN** the Drafts tab is marked open, the 2026 rookie draft shows, and the picker lists 2022 to 2026

#### Scenario: An earlier draft
- **WHEN** the visitor picks 2023
- **THEN** the 2023 rookie draft shows and the address holds `draft=2023`

### Requirement: 4.14.10.1 Pick cell
On the board, each pick's cell SHALL show the Manager who made the pick in a band of that Manager's colour, then the pick number, the Player's ADP rank, position, name and NFL team, and a Steal or Reach pill when the pick has that grade.

**Rationale:** Board R10-Drafts-3: who had the pick reads first; no pick-minus-ADP number (owner 2026-11-30).
**Traces to:** 4.14.10; 4.11.1; 4.11.4.1
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_pick_cell`

#### Scenario: A steal
- **WHEN** the dynasty 2026 board is shown
- **THEN** the 3.08 cell is headed Jdeguire, reads "3.08 · ADP 19", names Zachariah Branch, WR, ATL, and carries a Steal pill

### Requirement: 4.14.10.1.1 Traded pick tag
A pick made from another Manager's draft slot SHALL carry a tag naming that Manager, which links to the trade's page when the draft file names the trade.

**Traces to:** 4.14.10.1; 4.11.8; 4.14.9.5
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_traded_pick_tag`

#### Scenario: Trade on record
- **WHEN** a pick's draft file entry names a trade
- **THEN** its tag reads "from" and the slot's Manager, and opens `history.html?tab=trades&trade=<id>`

#### Scenario: Trade not on record
- **WHEN** a traded pick names no trade
- **THEN** its tag shows as plain text

### Requirement: 4.14.10.1.2 Keeper cell
A redraft keeper's cell SHALL carry a Keeper pill in place of every grade pill and take the neutral shade.

**Traces to:** 4.14.10.1; 4.11.5
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_keeper_cell`

#### Scenario: A kept Player
- **WHEN** the redraft 2026 board is shown
- **THEN** each configured keeper's cell carries the Keeper pill and no Steal, Reach, Hit, Bust or Unlucky pill

### Requirement: 4.14.10.2 Draft with no game played
Until a regular-season game of the draft's season is played, the board SHALL shade each graded cell by its ADP difference, blue for later than ADP and red for earlier.

**Rationale:** States 1 and 4 of board R10-Drafts-3.
**Traces to:** 4.14.10; 4.11.1
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_draft_before_games`

#### Scenario: Draft night
- **WHEN** the latest draft's season has no played week
- **THEN** each cell shows no WAR figure and no Hit, Bust or Unlucky pill, and the legend reads Steal to Reach

### Requirement: 4.14.10.3 Draft with games played
Once a regular-season game of the draft's season is played, the board SHALL shade each graded cell by its WAR against its slot or expected WAR and add its Hit, Bust or Unlucky pill and those two figures.

**Rationale:** States 2 and 5 of board R10-Drafts-3: both grades in one cell.
**Traces to:** 4.14.10; 4.11.2; 4.11.2.2.1
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_draft_with_games`

#### Scenario: Redraft after week 11
- **WHEN** the redraft 2026 board is shown after week 11
- **THEN** each graded cell shows its WAR and slot WAR inside the cell, hits carry a Hit pill beside any Steal or Reach pill, the legend reads Above to Below, and at 1280 px all twelve slots show without sideways scrolling

### Requirement: 4.14.10.3.1 Unlucky pill
An Unlucky pill SHALL carry the injury cross used elsewhere on the site, before the word, and the Player's games played of his team's games in the tooltip.

**Rationale:** Owner 2026-11-30: the cross marks injury on the current Draft tab's Unlucky badge and stays.
**Traces to:** 4.14.10.3; 4.11.2.3.1
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_unlucky_pill`

#### Scenario: Redraft 2026
- **WHEN** the redraft 2026 board is shown
- **THEN** every Unlucky pill, on the board, in the Table and in the phone list, starts with the cross

### Requirement: 4.14.10.4 Earlier rookie draft
For a rookie draft of an earlier season, each cell SHALL add a graph of the pick's WAR minus expected WAR after each season of its window so far, with level lines at the Hit and Bust margins.

**Rationale:** State 3 of board R10-Drafts-3. Plotting the difference keeps the two lines level and the same in every cell.
**Traces to:** 4.14.10; 4.14.10.3; 4.11.2.5
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_cell_graph`

#### Scenario: 2024 draft in 2026
- **WHEN** the dynasty 2024 board is shown during the 2026 season
- **THEN** each graded cell's graph has a point for the draft and for 2024, 2025 and 2026, a blue line at +1.0 and a red line at -1.0

### Requirement: 4.14.10.5 Table view
A Board and Table switch SHALL swap the board for a table of every pick with sortable columns, the choice kept in the address as `dview=`.

**Rationale:** The table shows every figure at once and serves a 168-pick draft; columns are listed in design.md, decision 4.
**Traces to:** 4.14.10
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_table_view`

#### Scenario: Sorting
- **WHEN** a visitor opens the Table and clicks the WAR column
- **THEN** the address holds `dview=table` and the rows run from the highest WAR to the lowest

### Requirement: 4.14.10.6 Selected picks chart
For a rookie draft of an earlier season at widths of 700 px and more, selecting a pick SHALL add it to one chart of WAR minus expected WAR by season with the Hit and Bust lines, up to six picks, the selection kept in the address as `picks=`.

**Rationale:** Owner 2026-11-30: several picks on one graph.
**Traces to:** 4.14.10; 4.14.10.4; 4.11.2.5
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_selected_picks_chart`

#### Scenario: Two picks
- **WHEN** a visitor clicks anywhere in the 1.01 and 2.11 cells on the dynasty 2023 board
- **THEN** the chart draws two labelled lines, both cells show as selected, and the address holds `picks=1.01,2.11`

#### Scenario: Seventh pick
- **WHEN** six picks are selected and the visitor selects another
- **THEN** the chart keeps six lines and a line of text says six is the most

### Requirement: 4.14.10.7 Draft day against the result
For a draft with games played, the tab SHALL show a chart with one dot per graded pick in its Manager's colour, placed across by ADP difference and up by WAR against slot or expected WAR, with the Steal, Reach, Hit and Bust margins drawn as lines.

**Rationale:** Both grades in one picture. A dot names its pick on hover; the Table serves keyboard use.
**Traces to:** 4.14.10; 4.11.1; 4.11.2
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_day_against_result`

#### Scenario: Dynasty 2023
- **WHEN** the dynasty 2023 draft is shown
- **THEN** the chart holds one dot for each pick with both an ADP difference and a WAR figure, the ten furthest from the middle carry their pick number and Player, the dot for 1.01 reads "1.01 Gibbs", and any other dot shows its pick number and Player on hover

### Requirement: 4.14.10.8 Managers in the draft
The tab SHALL list each Manager with picks in the shown draft, highest total WAR above slot or expected WAR first, with the picks made, the counts of steals, reaches, hits, busts and unlucky picks, that total, the mean per pick and the best pick.

**Rationale:** Managers graded per draft on the board's own marks (owner 2026-11-30).
**Traces to:** 4.14.10; 4.11.4
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_managers_in_draft`

#### Scenario: Dynasty 2023
- **WHEN** the dynasty 2023 draft is shown
- **THEN** the table has one row per Manager who made a pick, and each row's counts equal the pills on that Manager's cells

### Requirement: 4.14.10.8.1 Manager filter
Choosing a Manager, from the Manager picker or a row of the Managers table, SHALL outline that Manager's picks on the board, list only those picks in the Table, and keep the choice in the address as `dmgr=`.

**Traces to:** 4.14.10.8; 4.14.10.5
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_manager_filter`

#### Scenario: One Manager
- **WHEN** a visitor clicks TateFM's row on the dynasty 2023 draft
- **THEN** TateFM's cells are outlined, the Table lists only TateFM's picks, and the address holds `dmgr=` with TateFM's ID

### Requirement: 4.14.10.9 Draft classes
For a league with rookie drafts, the tab SHALL show the draft classes ranked by career WAR against expected, and a grid of each Manager's classes with that figure and the picks made, each class opening its draft.

**Rationale:** Tracking careers lets classes be ranked by year and by Manager (owner 2026-11-30).
**Traces to:** 4.14.10; 4.11.7.1
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_draft_classes`

#### Scenario: Dynasty
- **WHEN** the dynasty Drafts tab is shown
- **THEN** five classes are listed from the highest figure to the lowest, and clicking 2023 shows the 2023 draft

### Requirement: 4.14.10.10 All drafts in redraft
For a league without rookie drafts, the tab SHALL list each Manager's record across all of the league's drafts: picks, mean ADP difference, mean WAR above slot WAR, the counts of hits and busts, and the best pick.

**Traces to:** 4.14.10; 4.11.4
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_all_drafts_redraft`

#### Scenario: Redraft
- **WHEN** the redraft Drafts tab is shown
- **THEN** the All Drafts table has one row per Manager, highest mean WAR above slot WAR first, and no class ranking shows

### Requirement: 4.14.10.11 Keeper Eligible
Below the latest redraft draft, the tab SHALL show Keeper Eligible as one row per Manager and one column per price round, each eligible Player a chip in his position's colour, marked not final while the season is in progress, and below 700 px as one list per Manager.

**Rationale:** The current site's matrix reads best (owner 2026-11-30).
**Traces to:** 4.14.10; 4.11.6; 4.11.6.3
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_keeper_eligible`

#### Scenario: Latest redraft draft
- **WHEN** the redraft 2026 draft is shown during the season
- **THEN** every Manager has a row, each eligible Player sits in the column of his price round, and the section reads as not final

#### Scenario: Earlier draft
- **WHEN** the redraft 2024 draft is shown
- **THEN** no Keeper Eligible section shows

### Requirement: 4.14.10.12 Draft measures explained
The headers for Steal and Reach, for Hit and Bust, and for WAR against expected SHALL each carry a short explanation that opens on hover, focus and tap, with a link to the page How Drafts Are Graded.

**Rationale:** Captions are a threshold (owner 2026-11-30): headers, then hover text, then a page.
**Traces to:** 4.14.10; 9
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_draft_measures_explained`

#### Scenario: Keyboard
- **WHEN** a visitor tabs to the Hit and Bust explanation and presses Enter
- **THEN** its text shows, and Escape closes it

### Requirement: 4.14.10.12.1 How Drafts Are Graded page
The page `/next/drafts-graded.html` SHALL explain Steal and Reach, the grading window, slot WAR, expected WAR, Hit, Bust and Unlucky, and career WAR for each league kind, and link back to the shown league's Drafts tab.

**Traces to:** 4.14.10.12; 4.11
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_graded_page`

#### Scenario: From the tab
- **WHEN** a visitor follows the link from the dynasty Drafts tab
- **THEN** the page shows in the `/next/` shell and its link back opens `history.html?league=dynasty&tab=drafts`

### Requirement: 4.14.10.13 Drafts on a phone
At widths below 700 px, the tab SHALL show the draft as a map of one shaded square per pick, a Manager picker, and one list of picks by round in rows at least 48 px tall holding what a cell holds, with no sideways scrolling.

**Rationale:** Board PH-Drafts-2, option P2 (owner 2026-11-30). The map is a picture, not a control.
**Traces to:** 4.14.10; 4.14.8; 9.9.6
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_drafts_on_a_phone`

#### Scenario: Redraft at 390 px
- **WHEN** the redraft 2026 draft is shown at 390 px
- **THEN** the map has 14 rows of 12 squares, the list starts at round 1, the Board and Table switch is hidden, and the page does not scroll sideways

#### Scenario: One Manager
- **WHEN** a Manager is chosen on a phone
- **THEN** that Manager's squares are outlined on the map and the list holds only that Manager's picks

### Requirement: 4.14.10.14 Player names on the board
Each cell and row SHALL show the Player's full name, shortened to first initial and last name only when it does not fit, with the full name in the tooltip.

**Traces to:** 4.14.10; 4.14.10.1; 9
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_draft_names_fit`

#### Scenario: Long name at 1000 px
- **WHEN** the board is shown at 1000 px
- **THEN** no Player name is cut off and each shortened name has its full name as its tooltip

### Requirement: 4.14.10.15 Drafts without grades
The tab SHALL show a draft without stored ADP with no Steal or Reach pill and the neutral shade until games are played, and a league with no stored draft as one line saying so.

**Traces to:** 4.14.10; 4.11.1.3
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_drafts_without_grades`

#### Scenario: No drafts
- **WHEN** the league's draft file holds no season
- **THEN** the tab shows "No drafts on record yet." and no picker
