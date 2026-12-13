# league-trades-page Specification

## Purpose
The League sub-tab's Trades tab: every trade newest first, the Managers' trade rankings, and for any trade picked, its two sides with Initial and Full Chain WAR and each Manager's trade tree, on desktop and phones. It serves need 4, Manager History, with the values in `league-trades`, and its layout serves need 9, Usable by Every Manager.

## Requirements

### Requirement: 4.9.9 Trades tab
The League sub-tab SHALL have a Trades tab, after Preseason, opening on the Rankings view.

**Rationale:** The maintainer chose Rankings as the first thing a visitor sees, with History one press away.
**Traces to:** 4.9; 4.13
**Verified by:** Test: `tests/layout/test_trades_page.py::test_trades_tab_opens_on_rankings`

#### Scenario: Open the tab
- **WHEN** a visitor clicks Trades on the League sub-tab
- **THEN** the Rankings view shows, with Rankings the left button of the toggle

### Requirement: 4.9.9.1 History and Rankings views
The tab SHALL switch between a History view and a Rankings view with a two-button toggle.

**Traces to:** 4.9.9
**Verified by:** Test: `tests/layout/test_trades_page.py::test_view_toggle`

#### Scenario: History
- **WHEN** a visitor presses History
- **THEN** the History list replaces the Rankings view and the toggle shows History pressed

### Requirement: 4.9.9.2 Trade filters
The History view SHALL filter trades by a Season picker and a Manager picker, both starting at all.

**Traces to:** 4.9.9; 4.9.9.1
**Verified by:** Test: `tests/layout/test_trades_page.py::test_filters`

#### Scenario: One Manager's season
- **WHEN** a visitor picks 2022 and alwaysflexin in the dynasty league
- **THEN** only alwaysflexin's 2022 trades are listed

### Requirement: 4.9.9.2.1 History order
The History view SHALL order trades newest first, by most Initial WAR or by most Full Chain WAR, valuing each trade by the picked Manager's side, or by its best side when no Manager is picked.

**Traces to:** 4.9.9.2
**Verified by:** Test: `tests/layout/test_trades_page.py::test_history_order`

#### Scenario: Most Full Chain
- **WHEN** a visitor picks alwaysflexin and sorts by Most Full Chain WAR
- **THEN** the Sep 21, 2022 trade, alwaysflexin's largest Full Chain, is listed first

### Requirement: 4.9.9.3 History rows
Each History row SHALL show the trade's date and week, and for each side the Manager, the assets got, Initial WAR, Full Chain WAR and the won-by margin or even.

**Traces to:** 4.9.9; 4.9.9.1; 4.13.6
**Verified by:** Test: `tests/layout/test_trades_page.py::test_history_rows`

#### Scenario: Sep 21, 2022
- **WHEN** the row for the Sep 21, 2022 dynasty trade shows
- **THEN** alwaysflexin's side reads +8.28 and won by 8.25

#### Scenario: Three-team trade
- **WHEN** the row for the Oct 27, 2022 trade between corygraham12, Jdeguire and khar432 shows
- **THEN** its three sides sit side by side in one row from 760 px

### Requirement: 4.9.9.3.1 History list height
The History list SHALL stop at 680 px tall, or 72% of the window when that is less, and scroll within its own box beyond that.

**Rationale:** 104 trades in one column push the trade panel far below the list.
**Traces to:** 4.9.9.3
**Verified by:** Test: `tests/layout/test_trades_page.py::test_history_scrolls_in_its_box`

#### Scenario: All trades
- **WHEN** a visitor opens History with all 104 dynasty trades
- **THEN** the list stops at 680 px and scrolls inside its box, and opening a trade keeps its place

### Requirement: 4.9.9.4 Trade panel
Choosing a trade SHALL open its panel below the views with a Trade and Tree toggle, and set the URL to name that trade.

**Rationale:** A trade can be shared by its link.
**Traces to:** 4.9.9
**Verified by:** Test: `tests/layout/test_trades_page.py::test_trade_panel_and_url`

#### Scenario: Shared link
- **WHEN** a visitor opens a link naming a trade
- **THEN** the tab opens with that trade's panel showing

### Requirement: 4.9.9.4.1 Trade sides
The Trade view SHALL show each side with its Manager, Initial and Full Chain WAR and one card per asset with the Player's name and position pill, seasons, games played and points per game, WAR, exit and a season-by-season expander.

**Traces to:** 4.9.9.4; 4.13.4; 4.13.5
**Verified by:** Test: `tests/layout/test_trades_page.py::test_trade_sides`

#### Scenario: Josh Jacobs card
- **WHEN** the Sep 21, 2022 panel shows
- **THEN** Jacobs's card reads 2022–26, 52 GP · 16.8 PPG, +6.68 and On Roster

### Requirement: 4.9.9.4.2 Pick cards
A pick's card SHALL show its round badge and either the Player drafted with it, its pick value with the basis and an Unresolved mark, or the Player it became after it was traded on.

**Traces to:** 4.9.9.4; 4.13.1.2; 4.13.4.1
**Verified by:** Test: `tests/layout/test_trades_page.py::test_pick_cards`

#### Scenario: Unused pick
- **WHEN** a side got a 2027 1st forecast into the Early third
- **THEN** its card shows R1, Early 1st (forecast), +3.38 pick value and Unresolved

### Requirement: 4.9.9.5 Trade tree view
The Tree view SHALL show one side's tree at a time, chosen by Manager, with its Initial and Full Chain WAR, the assets still on the team and a legend of trade partners.

**Traces to:** 4.9.9; 4.9.9.4; 4.13.9
**Verified by:** Test: `tests/layout/test_trades_page.py::test_tree_view`

#### Scenario: Switch side
- **WHEN** a visitor presses MattCyg in the Sep 21, 2022 tree
- **THEN** MattCyg's tree, Initial and Full Chain replace alwaysflexin's

### Requirement: 4.9.9.5.1 Desktop tree
From 768 px the tree SHALL lay each trade's returned assets in a box outlined in the trade partner's colour, generations left to right, with lines into each box in the colour of the Manager the asset went to, all trades open.

**Rationale:** Boxes show which assets came back together, and keep packages to one box with several lines.
**Traces to:** 4.9.9.5
**Verified by:** Test: `tests/layout/test_trades_page.py::test_desktop_tree_boxes`

#### Scenario: Package
- **WHEN** the alwaysflexin tree shows the Nico Collins trade
- **THEN** one box holds Collins with lines into it from Keenan Allen and Alvin Kamara

### Requirement: 4.9.9.5.1.1 Tree lines
From 768 px a tree line SHALL run straight across when its card's middle is level with the box it enters, and otherwise turn in a lane of the gap that no other line in that gap uses.

**Rationale:** Lines that share a stretch cannot be told apart; straight lines read fastest.
**Traces to:** 4.9.9.5.1
**Verified by:** Test: `tests/layout/test_trades_page.py::test_tree_lines_never_overlap`

#### Scenario: One-for-one
- **WHEN** a tree shows Austin Ekeler traded for Christian Kirk alone
- **THEN** one straight line joins Ekeler's card to the box holding Kirk

### Requirement: 4.9.9.5.1.2 Tree width
From 768 px the Tree view SHALL span the window's width less 32 ± 8 px on each side, centred, or the page column when that is wider.

**Rationale:** Trees run to eight generations; the page column shows three.
**Traces to:** 4.9.9.5.1
**Verified by:** Test: `tests/layout/test_trades_page.py::test_tree_takes_the_window_width`

#### Scenario: Wide window
- **WHEN** a visitor opens a tree in a 1,920 px window
- **THEN** the tree spans about 1,856 px, past the 1,280 px page column

### Requirement: 4.9.9.5.2 Phone tree
Below 768 px the tree SHALL be an indented list in which a card traded on shows a "Traded for" button that opens and closes what came back.

**Traces to:** 4.9.9.5
**Verified by:** Test: `tests/layout/test_trades_page.py::test_phone_tree_collapses`

#### Scenario: Open a branch
- **WHEN** a visitor at 390 px taps "Traded for 4" on CeeDee Lamb's card
- **THEN** the four assets Lamb was traded for appear indented beneath it

### Requirement: 4.9.9.6 Rankings view
The Rankings view SHALL show the superlatives as cards that open their trade, and the Managers' table with trades, record, net Initial and net Full Chain WAR, sortable by each column.

**Traces to:** 4.9.9; 4.13.7; 4.13.8
**Verified by:** Test: `tests/layout/test_trades_page.py::test_rankings_view`

#### Scenario: Open a superlative
- **WHEN** a visitor clicks the Most lopsided card
- **THEN** the panel opens on that trade

### Requirement: 4.9.9.6.1 A Manager's trades
Choosing a Manager in the Rankings table SHALL list their trades as rows beneath it: the week and season under Manager, the trade partner under Trades and Record, and net Initial and net Full Chain WAR with bars under their columns, each row opening that trade's tree for the Manager, or its Trade view in redraft.

**Traces to:** 4.9.9.6
**Verified by:** Test: `tests/layout/test_trades_page.py::test_manager_trades`

#### Scenario: alwaysflexin
- **WHEN** a visitor clicks alwaysflexin's row in the Rankings table
- **THEN** alwaysflexin's 35 trades list beneath it, the Sep 21, 2022 trade at +8.25 net Initial WAR

### Requirement: 4.9.9.7 Manager colours
Managers on the tab SHALL wear the colour the rest of the site gives them, former Managers a neutral grey.

**Traces to:** 4.9.9
**Verified by:** Test: `tests/layout/test_trades_page.py::test_manager_colours`

#### Scenario: Same colour
- **WHEN** alwaysflexin appears on the Trades tab and on the Forecasts page
- **THEN** both use the same team colour

### Requirement: 4.9.9.8 Redraft trades
For a redraft league the trade panel SHALL show the Trade view alone.

**Rationale:** Redraft rosters reset each season, so trees end within a season.
**Traces to:** 4.9.9; 4.9.9.4
**Verified by:** Test: `tests/layout/test_trades_page.py::test_redraft_has_no_tree`

#### Scenario: Redraft panel
- **WHEN** a visitor opens a redraft trade
- **THEN** no Tree toggle shows

### Requirement: 4.9.9.9 Trades tab on phones
At 360 to 440 px the tab SHALL stack each trade's sides with no sideways page scroll and no text overlapping a value.

**Traces to:** 4.9.9; 9
**Verified by:** Test: `tests/layout/test_trades_page.py::test_phone_layout`

#### Scenario: 360 px
- **WHEN** the Sep 21, 2022 panel opens at 360 px
- **THEN** the two sides stack and the page body does not scroll sideways

### Requirement: 4.9.9.10 Trades method note
The tab SHALL explain Initial WAR, Full Chain WAR, the even margin and pick values, linking to the "How Pick Values Work" page.

**Traces to:** 4.9.9; 8.3
**Verified by:** Test: `tests/layout/test_trades_page.py::test_method_note`

#### Scenario: Read the note
- **WHEN** a visitor reads the note below the Rankings table
- **THEN** it links to "How Pick Values Work"
