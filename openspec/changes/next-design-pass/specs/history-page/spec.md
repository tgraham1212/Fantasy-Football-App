# Spec Delta

## MODIFIED Requirements

### Requirement: 4.14.9.3 All Trades list
All Trades SHALL list every trade matching the filters, each row giving the week and season, the number of trades in its tree when more than 1, and for each side the Manager, the assets got, with a position pill on each Player, and that side's Initial WAR in blue when above zero and red when below.

**Rationale:** Design Pass Mockup (owner 2026-12-12): the row reads as an exchange; the result moves to the balance between the sides (4.14.9.3.6). The Initial WAR comes from the trades file (4.13.6).
**Traces to:** 4.14.9; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_all_trades_rows`

#### Scenario: The Gibbs trade
- **WHEN** the row for the week 10, 2022 dynasty trade shows
- **THEN** it reads "4 trades in the tree", Gixxersean1's side carries its Initial WAR in blue, and corygraham12's side reads Austin Ekeler with an RB pill

#### Scenario: Three-team trade
- **WHEN** the row for the October 27, 2022 trade between corygraham12, Jdeguire and khar432 shows
- **THEN** it shows three sides

### Requirement: 4.14.9.5.4 Trade page header
The trade page SHALL head a two-sided trade with each Manager's name at his own end in type of 22 px or larger, his Initial WAR as the header's largest number, his Full Chain WAR beneath it and the result in words between the sides, above a link back to All Trades that keeps the filters and sort.

**Rationale:** Design Pass Mockup (owner 2026-12-12): the header reads as a scoreboard. Board R8-TradeTree; the result comes from the trades file.
**Traces to:** 4.14.9.5; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_page`

#### Scenario: Two sides
- **WHEN** the week 10, 2022 dynasty trade shows at 1280 px
- **THEN** Gixxersean1 sits at the left end and corygraham12 at the right, each Initial WAR is set larger than every other number in the header, each side carries its Full Chain WAR, and the words between them name Gixxersean1 as the winner with the margin

#### Scenario: Back to the list
- **WHEN** a visitor who filtered to 2022 opens that trade and follows the link back
- **THEN** All Trades shows with 2022 still picked

## ADDED Requirements

### Requirement: 4.14.9.3.6 Trade balance
A two-sided row of All Trades SHALL show, between its two Managers, the result as "<Manager> won by <margin>" or "Even" over a bar filling from its centre toward the winner, in his colour, in proportion to the margin and full at 8 WAR (+/-0.1).

**Rationale:** Design Pass Mockup (owner 2026-12-12); the largest dynasty margin is 8.31.
**Traces to:** 4.14.9.3; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_balance`

#### Scenario: A narrow win
- **WHEN** the week 6, 2026 dynasty trade that Willy won by 1.81 shows at 1280 px
- **THEN** the words read "Willy won by 1.81" and the bar fills from the centre toward Willy's end in Willy's colour across 23% (+/-2) of that half

#### Scenario: An even trade
- **WHEN** a trade whose result is even shows
- **THEN** the words read "Even" and the bar is empty

#### Scenario: A phone
- **WHEN** a two-sided row shows at 390 px
- **THEN** the words and the bar sit above the two sides, which stack one under the other

### Requirement: 4.14.9.3.7 Rows of three or more sides
A row of All Trades with three or more sides SHALL list its sides one under another, each with a Won, Lost or Even chip, and carry no balance bar.

**Rationale:** A bar with two ends cannot show three results; the chips of the earlier design do (round 8 feedback).
**Traces to:** 4.14.9.3; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_all_trades_rows`

#### Scenario: Three-team trade
- **WHEN** the row for the October 27, 2022 trade between corygraham12, Jdeguire and khar432 shows
- **THEN** three sides stack, each with a chip, and the row holds no bar

### Requirement: 4.14.9.5.4.1 Header balance bar
The header of a two-sided trade page SHALL carry, under the result in words, the balance bar of 4.14.9.3.6.

**Rationale:** Design Pass Mockup (owner 2026-12-12): the list and the page show a result the same way.
**Traces to:** 4.14.9.5.4; 4.14.9.3.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_page`

#### Scenario: The longest tree's trade
- **WHEN** the week 2, 2022 dynasty trade that Willy won by 8.31 shows
- **THEN** the bar fills the whole of Willy's half in Willy's colour

### Requirement: 4.14.9.5.4.2 Header of three or more sides
The trade page SHALL head a trade of three or more sides with each side's Manager, a Won, Lost or Even chip with that side's Initial WAR and a Full Chain WAR chip.

**Rationale:** The scoreboard header has two ends; three sides keep the header of board R8-TradeTree.
**Traces to:** 4.14.9.5.4; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_page`

#### Scenario: Three-team trade
- **WHEN** the October 27, 2022 trade between corygraham12, Jdeguire and khar432 shows
- **THEN** the header lists three sides, each with two chips, and holds no bar

### Requirement: 4.14.9.5.3.8 Tree card head
Each card of the desktop tree after the first SHALL carry an edge in the colour of the Manager the trade was made with, that Manager's name, the week and season, and the trade's Initial WAR for the tree's side as the card's largest number.

**Rationale:** Design Pass Mockup (owner 2026-12-12): the partner and the worth read before the assets.
**Traces to:** 4.14.9.5.3; 4.14.9.5.3.1; 4.13.2
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_tree_card_heads`

#### Scenario: A later trade
- **WHEN** Willy's side of the week 2, 2022 dynasty tree shows at 1280 px
- **THEN** the week 1, 2023 card reads "with Sean" with an edge in Sean's colour and "+0.27" set larger than every asset's WAR on the card

### Requirement: 4.14.9.5.3.9 Tree running total
Each column of the desktop tree SHALL be headed by the sum of the Initial WAR of the trades in that column and in every column before it, to 2 decimals.

**Rationale:** Design Pass Mockup (owner 2026-12-12): the columns show how the chain's value built up step by step.
**Traces to:** 4.14.9.5.3; 4.14.9.5.3.1; 4.13.2
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_tree_running_totals`

#### Scenario: The second column
- **WHEN** Willy's side of the week 2, 2022 dynasty tree shows at 1280 px
- **THEN** the first column is headed "+8.34" and the second "+8.24", the first plus that column's +0.27 and −0.37
