# Spec Delta

## MODIFIED Requirements

### Requirement: 4.14.1 History sub-tabs
The open sub-tab SHALL be kept in the address as `tab=`, with Drafts linking to the current site's Draft page for the shown league.

**Rationale:** Owner decision 2026-11-30: Trades is built in next-history-b; Drafts is built in next-history-c and opens the current site until then.
**Traces to:** 4.14
**Verified by:** Test: `tests/layout/test_next_history.py::test_sub_tabs`

#### Scenario: Record Book in the address
- **WHEN** a visitor opens the Record Book sub-tab on the redraft History page
- **THEN** the address holds `tab=records`, the Trades tab links to `history.html?tab=trades`, and the Drafts tab links to `../#redraft/league/draft`

## ADDED Requirements

### Requirement: 4.14.9 Trades tab
The Trades sub-tab SHALL show, in this order, the sections Standout Trades, The Longest Tree, All Trades and Trade Results for the shown league.

**Rationale:** Board R8-Trades; the board's "Trades worth a look" and "Latest trades" are one list under the owner's filter and sort decision (2026-11-30).
**Traces to:** 4.14; 4.13
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trades_tab`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/next/history.html?league=dynasty&tab=trades`
- **THEN** the Trades tab is marked open and the four sections show in that order

### Requirement: 4.14.9.1 Standout trade cards
Standout Trades SHALL show one card for each superlative the league has, among Most lopsided, Blockbuster, Longest tree, Most one-sided and Most frequent, each with its value and Managers and each opening its trade.

**Rationale:** Board R8-Trades; the superlatives come from the trades file (4.13.8).
**Traces to:** 4.14.9; 4.13.8
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_standout_cards`

#### Scenario: Most lopsided
- **WHEN** the dynasty Trades tab is shown
- **THEN** five cards show, Most lopsided names alwaysflexin over MattCyg, and clicking it opens the week 2, 2022 trade

### Requirement: 4.14.9.2 Longest tree strip
The Longest Tree SHALL show the league's longest trade tree as one column per step, each trade a card with its trade partner, season and Initial WAR, and a link that opens the full tree.

**Rationale:** Board R8-Trades.
**Traces to:** 4.14.9; 4.13.9
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_longest_tree`

#### Scenario: alwaysflexin's 2022 trade
- **WHEN** the dynasty Trades tab is shown
- **THEN** the strip holds 15 trade cards starting with alwaysflexin's week 2, 2022 trade with MattCyg, and "Open the full tree" opens that trade's Tree view on alwaysflexin's side

### Requirement: 4.14.9.3 All Trades list
All Trades SHALL list every trade matching the filters, each row giving the week and season, the number of trades in its tree when more than 1, and for each side the Manager, the assets got and a Won, Lost or Even chip with that side's Initial WAR.

**Rationale:** Round 8 feedback: the chips carry the Initial WAR amount; the result comes from the trades file (4.13.6).
**Traces to:** 4.14.9; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_all_trades_rows`

#### Scenario: The Gibbs trade
- **WHEN** the row for the week 10, 2022 dynasty trade shows
- **THEN** it reads "4 trades in the tree", Gixxersean1's side carries a Won chip with its Initial WAR, and corygraham12's side reads Austin Ekeler with a Lost chip

#### Scenario: Three-team trade
- **WHEN** the row for the October 27, 2022 trade between corygraham12, Jdeguire and khar432 shows
- **THEN** it shows three sides

### Requirement: 4.14.9.3.1 Trade filters
All Trades SHALL filter by a season picker and a Manager picker, both starting at all, with both choices kept in the address as `season=` and `mgr=`.

**Rationale:** Owner decision 2026-11-30: season and Manager are the main filters. The Manager page will link here with a Manager already picked.
**Traces to:** 4.14.9.3
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_filters`

#### Scenario: One Manager's season
- **WHEN** a visitor picks 2023 and Gixxersean1 on the dynasty Trades tab
- **THEN** the list shows Gixxersean1's 9 trades of 2023 and the address holds `season=2023` and `mgr=780972667925991424`

#### Scenario: No trades match
- **WHEN** the picked Manager made no trade in the picked season
- **THEN** the list shows one line saying no trades match, with the filters still in place

### Requirement: 4.14.9.3.2 Trade sorts
All Trades SHALL sort by date, Initial WAR, Full Chain WAR or tree length, in descending or ascending order, starting at date descending, with the choice kept in the address as `sort=` and `dir=`.

**Rationale:** Owner decision 2026-11-30: four sorts, each switchable between ascending and descending.
**Traces to:** 4.14.9.3
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_sorts`

#### Scenario: Oldest first
- **WHEN** a visitor on the unfiltered dynasty list switches the date sort to ascending
- **THEN** the April 28, 2022 trade is first and the address holds `dir=asc`

#### Scenario: Longest trees
- **WHEN** a visitor sorts the unfiltered dynasty list by tree length, descending
- **THEN** the week 2, 2022 trade between alwaysflexin and MattCyg, with 15 trades in its tree, is first

### Requirement: 4.14.9.3.3 Value a trade is sorted by
A trade SHALL be sorted by the picked Manager's side when a Manager is picked and by its highest side otherwise, equal values falling back to the newer trade first.

**Rationale:** The current site's rule (league-trades-page 4.9.9.2.1), kept.
**Traces to:** 4.14.9.3; 4.14.9.3.2
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_sorts`

#### Scenario: MattCyg's side
- **WHEN** a visitor picks MattCyg and sorts by Initial WAR, ascending
- **THEN** the trade in which MattCyg's own side has the lowest Initial WAR is first

### Requirement: 4.14.9.3.4 List length
All Trades SHALL show the first 10 matching trades at 700 px and wider and the first 5 below, with a button that shows the rest.

**Rationale:** 104 trades in one column would push Trade Results off the page.
**Traces to:** 4.14.9.3
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_list_length`

#### Scenario: All dynasty trades
- **WHEN** the unfiltered dynasty list shows at 1280 px
- **THEN** 10 rows show with a "Show all 104 trades" button, and pressing it shows 104 rows

### Requirement: 4.14.9.3.5 Picks in a trade row
A pick in a trade row SHALL read as its season and round, followed in brackets by the Player drafted with it once it has been used.

**Rationale:** A used pick shown only as a Player reads as if that Player was traded before he was drafted.
**Traces to:** 4.14.9.3; 4.13.1.1
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_all_trades_rows`

#### Scenario: A used first
- **WHEN** Gixxersean1's side of the week 10, 2022 trade shows
- **THEN** the 2023 first-round pick reads "2023 1st (Jahmyr Gibbs)"

### Requirement: 4.14.9.4 Trade Results
The Trade Results section SHALL list every Manager with a trade in order of net Initial WAR, with their trades, won–lost–even record, and net Initial WAR and net Full Chain WAR each as a bar from the centre with its value in its own column.

**Rationale:** Round 8 feedback: values in their own columns. Named Trade Results by the owner (2026-11-30).
**Traces to:** 4.14.9; 4.13.7
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_who_has_won`

#### Scenario: Gixxersean1
- **WHEN** the dynasty table shows
- **THEN** Gixxersean1 is first with 27 trades and blue bars for both totals, and the former Manager DeekBurg's row is grey

### Requirement: 4.14.9.4.1 A Manager's trades from the table
Choosing a Manager's row in Trade Results SHALL set the Manager filter to that Manager and move to All Trades.

**Rationale:** The current site lists a Manager's trades under their row (league-trades-page 4.9.9.6.1); the filtered list does the same job with the sorts available.
**Traces to:** 4.14.9.4; 4.14.9.3.1
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_who_has_won`

#### Scenario: alwaysflexin
- **WHEN** a visitor chooses alwaysflexin's row
- **THEN** All Trades shows alwaysflexin's 35 trades and the Manager picker reads alwaysflexin

### Requirement: 4.14.9.5 Trade page
`history.html?tab=trades&trade=<id>` SHALL show that trade in place of the tab's sections, with its week and season and a Trade and Tree switch, centred on the page, kept in the address as `view=`.

**Rationale:** Board R8-TradeTree; a trade can be shared by its link. Owner note on the first build (2026-11-30): the switch is centred.
**Traces to:** 4.14.9
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_page`

#### Scenario: Shared link
- **WHEN** a visitor opens `history.html?league=dynasty&tab=trades&trade=896122270311948288`
- **THEN** the page shows week 10, 2022 in the Trade view, and choosing Tree puts `view=tree` in the address

### Requirement: 4.14.9.5.4 Trade page header
The trade page SHALL head the trade with each side's Manager, a Won, Lost or Even chip with that side's Initial WAR and a Full Chain WAR chip, above a link back to All Trades that keeps the filters and sort.

**Rationale:** Board R8-TradeTree; the result comes from the trades file.
**Traces to:** 4.14.9.5; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_page`

#### Scenario: Two sides
- **WHEN** the week 10, 2022 dynasty trade shows
- **THEN** Gixxersean1 carries a Won chip and corygraham12 a Lost chip, each with a Full Chain WAR chip

#### Scenario: Back to the list
- **WHEN** a visitor who filtered to 2022 opens that trade and follows the link back
- **THEN** All Trades shows with 2022 still picked

### Requirement: 4.14.9.5.1 Trade view
The Trade view SHALL show every side in one table, each asset a row of one height with its position, seasons held, exit (On roster, Traded, Dropped, Kept or Gone), WAR while held, and WAR in one column per season from the trade to now.

**Rationale:** Owner note (2026-11-30): rows that line up, not cards; blue for a gain, red for a loss.
**Traces to:** 4.14.9.5; 4.13.4; 4.13.5
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_view`

#### Scenario: Jahmyr Gibbs
- **WHEN** the week 10, 2022 trade shows in the Trade view
- **THEN** Gixxersean1's rows list Jahmyr Gibbs as a 2023 first-round pick, On roster, with one WAR figure in each column from 2023 to 2026 and an empty 2022 cell, every row of both sides the same height

### Requirement: 4.14.9.5.2 Picks on the trade page
A pick on the trade page SHALL show the Player drafted with it when the side used it, the Player it became when it was traded before its draft, and otherwise its pick value with its basis and a Still open mark.

**Rationale:** R8-States, "Trades pending"; the values come from the trades file.
**Traces to:** 4.14.9.5; 4.13.1.2; 4.13.4.1
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_pick_assets`

#### Scenario: Traded before its draft
- **WHEN** the week 10, 2022 trade shows
- **THEN** Gixxersean1's 2024 third-round pick names Brenden Rice, reads Traded and shows a dash for WAR

#### Scenario: Not yet used
- **WHEN** a side holds a 2027 first-round pick forecast into the Early third
- **THEN** the pick shows its pick value, "Early 1st (forecast)" and Still open

### Requirement: 4.14.9.5.3 Tree view
The Tree view SHALL show one side's trade tree at a time, chosen with a side switch at its top left kept in the address as `side=`, starting on the side the visitor came from or the first side.

**Rationale:** Board R8-TradeTree; owner note (2026-11-30): the switch replaces the heading.
**Traces to:** 4.14.9.5; 4.13.9
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_tree_view`

#### Scenario: Switch side
- **WHEN** a visitor in the week 10, 2022 tree presses corygraham12's side
- **THEN** corygraham12's tree replaces Gixxersean1's and the address holds corygraham12's ID in `side=`


### Requirement: 4.14.9.5.3.1 Desktop tree
At 700 px and wider the tree SHALL place one card per trade in columns by step, the first trade outlined in its Manager's colour, each card listing the assets got with position, WAR and exit, and a line running from each traded asset's row to the trade it went into.

**Rationale:** Board R8-TradeTree and round 8 feedback: lines run from a traded asset row into the next trade.
**Traces to:** 4.14.9.5.3
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_desktop_tree`

#### Scenario: The Gibbs tree
- **WHEN** Gixxersean1's side of the week 10, 2022 trade shows at 1280 px
- **THEN** four cards sit in three columns, a line runs from Rachaad White's row to the week 1, 2023 trade with alwaysflexin, and two lines enter the week 1, 2024 trade with MattCyg

### Requirement: 4.14.9.5.3.5 Tree lines kept apart
Each tree line SHALL run clear of every card and of every other line, entering a card at least 10 px from any other line into it.

**Rationale:** Lines that share a stretch or pass behind a card cannot be told apart (league-trades-page 4.9.9.5.1.1). A line to a trade more than one step on runs below the cards.
**Traces to:** 4.14.9.5.3; 4.14.9.5.3.1
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_desktop_tree`

#### Scenario: A pick traded two steps later
- **WHEN** Gixxersean1's week 10, 2022 tree shows at 1280 px
- **THEN** the line from the 2024 third-round pick runs below the week 1, 2023 card to the week 1, 2024 trade, apart from the line that trade's other asset sends

### Requirement: 4.14.9.5.3.2 Wide trees
A tree wider than its section SHALL scroll sideways inside the section, the page itself staying still.

**Rationale:** The longest dynasty tree has eight steps, about 3,100 px of cards.
**Traces to:** 4.14.9.5.3; 4.14.9.5.3.1
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_wide_tree`

#### Scenario: Fifteen trades
- **WHEN** alwaysflexin's week 2, 2022 tree shows at 1280 px
- **THEN** the tree section scrolls sideways and the page body does not


### Requirement: 4.14.9.5.3.6 Tree of one trade
A side with nothing traded on SHALL show a tree of one card.

**Rationale:** Owner note on the first build (2026-11-30): trees always show, even at a depth of one.
**Traces to:** 4.14.9.5.3
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_single_trade_tree`

#### Scenario: Nothing traded on
- **WHEN** a visitor opens the Tree view of a side whose assets were never traded on
- **THEN** the tree is that one trade's card, with no lines

### Requirement: 4.14.9.5.3.7 Tree section width
At 700 px and wider the tree's section SHALL span the window's width less 32 ± 16 px on each side.

**Rationale:** Owner note on the first build (2026-11-30): the tree takes the window's margins so it scrolls less, as on the current site (league-trades-page 4.9.9.5.1.2).
**Traces to:** 4.14.9.5.3; 4.14.9.5.3.2
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_tree_takes_the_window`

#### Scenario: Wide window
- **WHEN** the 15-trade tree shows in a 1,920 px window
- **THEN** the section spans about 1,856 px, past the page column

### Requirement: 4.14.9.5.3.3 Phone tree
Below 700 px the tree SHALL show the first trade's card, each traded asset's row being a button of at least 48 px that opens and closes the trade it went into, indented directly beneath it.

**Rationale:** Owner decision 2026-11-30: PH-Trades option T2, the way the current site's phone tree works (league-trades-page 4.9.9.5.2).
**Traces to:** 4.14.9.5.3; 4.14.9.8
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_phone_tree`

#### Scenario: Open a branch
- **WHEN** a visitor at 390 px taps Rachaad White's row in Gixxersean1's week 10, 2022 tree
- **THEN** the week 1, 2023 trade with alwaysflexin opens beneath that row, and a second tap closes it

### Requirement: 4.14.9.5.3.4 A trade reached twice
On a phone, a trade reached from two assets SHALL open under the first and be named under the second with a note that it is shown above.

**Rationale:** Two assets can go into one trade as a package (4.13.3.1); drawing it twice would double its assets.
**Traces to:** 4.14.9.5.3; 4.14.9.5.3.3; 4.13.3.1
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_phone_tree`

#### Scenario: Two picks into one trade
- **WHEN** every branch of Gixxersean1's week 10, 2022 tree is open at 390 px
- **THEN** the week 1, 2024 trade with MattCyg shows once

### Requirement: 4.14.9.6 Redraft trades
For a redraft league the Trades tab SHALL leave out The Longest Tree, the Tree view, the Full Chain WAR column, chips and sort, and the tree length sort.

**Rationale:** Redraft rosters reset each season, so the trades file holds no trees or Full Chain WAR for it (league-trades-page 4.9.9.8).
**Traces to:** 4.14.9; 4.13.9
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_redraft_trades`

#### Scenario: Redraft
- **WHEN** a visitor opens the redraft Trades tab
- **THEN** three standout cards show, All Trades lists 13 trades sortable by date and Initial WAR, and a trade opens with no Tree switch

### Requirement: 4.14.9.6.1 League with no trades
A league with no trades SHALL show one line saying so in place of the tab's sections.

**Rationale:** R8-States, "First season of a league".
**Traces to:** 4.14.9.6; 4.14.7
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_no_trades`

#### Scenario: Empty file
- **WHEN** the trades file holds no trades
- **THEN** the tab shows the one line and no empty section

### Requirement: 4.14.9.7 Measures explained on the tab
Each Initial WAR and Full Chain WAR column header on the Trades tab SHALL be a button that shows a one-sentence explanation of the measure on hover, focus or tap.

**Rationale:** Owner guidance 2026-11-30: where headers alone leave a measure unclear, hover text or a legend comes before a caption.
**Traces to:** 4.14.9; 9
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_measures_explained`

#### Scenario: Full Chain WAR
- **WHEN** a visitor focuses the Net Full Chain WAR header with the keyboard
- **THEN** a sentence explaining Full Chain WAR shows, and Escape hides it

### Requirement: 4.14.9.7.1 How Trades Are Scored page
The Trades tab and every trade page SHALL link to `/next/trades-scored.html`, a page explaining Initial WAR, Full Chain WAR, the 0.5 WAR even margin and how used and unused picks are valued, with a link to "How Pick Values Work".

**Rationale:** Owner guidance 2026-11-30: a description page for a complex measure, pick values included.
**Traces to:** 4.14.9.7; 8.3
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_scored_page`

#### Scenario: Open the page
- **WHEN** a visitor follows "How trades are scored" from the dynasty Trades tab
- **THEN** the page shows the headings Initial WAR, Full Chain WAR, Won, Lost or Even and Picks, a link to "How Pick Values Work", and a link back to the dynasty Trades tab

### Requirement: 4.14.9.8 Trades layout by width
The Trades tab and the trade page SHALL lay out in one column below 700 px, with every control and every row that opens something at least 48 px tall and no sideways page scrolling at 360 to 440 px.

**Rationale:** Phone widths and touch targets in the project standards; board PH-Trades.
**Traces to:** 4.14.9; 4.14.8; 9.9.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trades_layout`

#### Scenario: 360 px
- **WHEN** the week 10, 2022 trade shows at 360 px
- **THEN** the two sides stack and the page body does not scroll sideways

### Requirement: 4.14.9.8.1 Rankings on a phone
Below 700 px, Trade Results SHALL show the Manager, the won–lost–even record and the two net totals as blue or red numbers without bars.

**Rationale:** Board PH-Trades: two bars and two values do not fit 390 px.
**Traces to:** 4.14.9.8; 4.14.9.4
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trades_layout`

#### Scenario: 390 px
- **WHEN** the dynasty table shows at 390 px
- **THEN** each row holds four cells and no bar

### Requirement: 4.14.9.9 Player names on Trades
Player names on the Trades tab and the trade page SHALL wrap or shorten to first initial and last name to fit, with the full name in the tooltip.

**Rationale:** The project's Player name standard; trade rows list several Players on one line.
**Traces to:** 4.14.9; 9
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_names_fit`

#### Scenario: A long side
- **WHEN** a side that got four Players shows at 360 px
- **THEN** every name is whole or shortened with its full name in the tooltip, and none is clipped
