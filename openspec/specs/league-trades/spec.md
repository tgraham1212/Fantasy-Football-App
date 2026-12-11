# league-trades Specification

## Purpose
Trade values for every completed trade in a league: the WAR each traded asset gave the Manager who got it, picks counted as the Players they became or by their pick value, each side's Initial and Full Chain WAR, where every asset went, who won, the Managers' trade rankings and each side's trade tree. It serves need 4, Manager History, through `league-trades-page`; the formulas are in `Calculations.txt`.

## Requirements

### Requirement: 4.13 Trades export
The export SHALL write one trades file per league holding every completed trade with each side's assets and values, the trade's result, the Managers' rankings, the superlatives and each side's tree.

**Traces to:** 4
**Verified by:** Test: `tests/test_trades.py::test_export_writes_trades_file`

#### Scenario: Build
- **WHEN** `python -m ffapp build` runs with the dynasty league's 104 stored trades
- **THEN** `site/data/dynasty/trades.json` holds 104 trades, each with its sides, values and result

### Requirement: 4.13.1 Asset WAR while held
A traded Player's WAR for the side that got him SHALL be the WAR of his move window with that Manager starting at the trade, as the Moves card counts it.

**Rationale:** The Trades tab and the Moves card must agree on the same trade.
**Traces to:** 4.13; 3.3
**Verified by:** Test: `tests/test_trades.py::test_asset_war_matches_moves`

#### Scenario: Kept Player
- **WHEN** alwaysflexin got Josh Jacobs in the Sep 21, 2022 trade and he played 52 games for them through 2026
- **THEN** his asset WAR for that side is +6.68, the same as the Moves card's, to 0.01

### Requirement: 4.13.1.1 Used picks
A pick its receiving Manager still held at its draft SHALL count as the Player drafted with it, from week 1 of the draft season.

**Traces to:** 4.13.1
**Verified by:** Test: `tests/test_trades.py::test_used_pick_counts_as_player`

#### Scenario: Kept pick
- **WHEN** a Manager got a 2026 3rd in a trade and drafted Demond Claiborne with it
- **THEN** the pick counts Claiborne's WAR for that Manager from 2026 week 1

### Requirement: 4.13.1.2 Unused dynasty picks
An unused dynasty pick SHALL count its pick value, live from the pick value model.

**Traces to:** 4.13.1; 4.12.4
**Verified by:** Test: `tests/test_trades.py::test_unused_pick_value`

#### Scenario: Two 2027 2nds
- **WHEN** a side got two 2027 2nds during the 2026 season
- **THEN** they count −0.75 each, −1.50 together

### Requirement: 4.13.1.3 Unused redraft picks
An unused redraft pick SHALL count the mean slot WAR of its round in that league's redraft drafts.

**Rationale:** Redraft has no rookie pick model; the Draft tab's slot WAR is the closest measure.
**Traces to:** 4.13.1
**Verified by:** Test: `tests/test_trades.py::test_unused_redraft_pick`

#### Scenario: Next season's 3rd
- **WHEN** a redraft trade moves next season's 3rd and that round's slot WAR averages +0.42
- **THEN** the pick counts +0.42

### Requirement: 4.13.2 Initial WAR
A trade side's Initial WAR SHALL be the sum of its assets' WAR and its unused picks' values.

**Traces to:** 4.13
**Verified by:** Test: `tests/test_trades.py::test_initial_war`

#### Scenario: Sep 21, 2022
- **WHEN** alwaysflexin got Alvin Kamara (+0.79), Josh Jacobs (+6.68) and CeeDee Lamb (+0.81)
- **THEN** that side's Initial WAR is +8.28

### Requirement: 4.13.3 Full Chain WAR
A trade side's Full Chain WAR SHALL be its Initial WAR plus the Initial WAR of each distinct later trade side its Manager reached by trading on an asset from it, counted once per chain and applied recursively.

**Rationale:** What a trade turned into after its assets were flipped again.
**Traces to:** 4.13; 4.13.2
**Verified by:** Test: `tests/test_trades.py::test_full_chain_war`

#### Scenario: Longest chain
- **WHEN** alwaysflexin's assets from the Sep 21, 2022 trade led to 14 later trades
- **THEN** that side's Full Chain WAR is +14.16, over 15 trade sides

### Requirement: 4.13.3.1 Packages in a chain
A later trade side fed by several assets from one chain SHALL count once in that chain, and in full in every other chain that fed it.

**Rationale:** Full credit for packages, chosen by the maintainer and confirmed after the build.
**Traces to:** 4.13.3
**Verified by:** Test: `tests/test_trades.py::test_package_counts_once_per_chain`

#### Scenario: Allen and Kamara
- **WHEN** Keenan Allen and Alvin Kamara, both from the same chain, were traded together for Nico Collins
- **THEN** that chain counts Collins's side once

### Requirement: 4.13.4 Asset exit
Each traded asset SHALL carry how it left the Manager who got it: traded with the Manager it went to and the week, dropped with the week, or still on the roster.

**Traces to:** 4.13
**Verified by:** Test: `tests/test_trades.py::test_asset_exit`

#### Scenario: Flipped
- **WHEN** alwaysflexin traded CeeDee Lamb to Gixxersean1 in 2023 week 1
- **THEN** Lamb's exit reads traded to Gixxersean1, 2023 week 1

### Requirement: 4.13.4.1 Pick traded before its draft
A pick traded on before its draft SHALL name the Player drafted with it, his pick number and the Manager who drafted him, once that draft has happened.

**Rationale:** Managers want to see what the pick became even though it never played for them.
**Traces to:** 4.13.4
**Verified by:** Test: `tests/test_trades.py::test_pick_became`

#### Scenario: 2024 2nd
- **WHEN** a 2024 2nd was traded on in 2023 and MattCyg drafted Xavier Legette with it at 2.06
- **THEN** the pick shows Xavier Legette, pick 2.06, drafted by MattCyg

### Requirement: 4.13.5 Asset line
Each traded Player SHALL carry the seasons, games played and points per game of his time with the Manager who got him.

**Traces to:** 4.13; 4.13.1
**Verified by:** Test: `tests/test_trades.py::test_asset_line`

#### Scenario: Josh Jacobs
- **WHEN** Jacobs played 52 games for alwaysflexin from 2022 to 2026 averaging 16.8 points
- **THEN** his line reads 2022–26, 52 GP, 16.8 PPG

### Requirement: 4.13.6 Trade result
A side SHALL win a trade when its Initial WAR beats every other side's by 0.5 or more, the trade being even when no side does.

**Rationale:** Smaller gaps are within what one good or bad week moves.
**Traces to:** 4.13; 4.13.2
**Verified by:** Test: `tests/test_trades.py::test_trade_result`

#### Scenario: Close trade
- **WHEN** one side's Initial is +0.40 and the other's +0.04
- **THEN** the trade is even

### Requirement: 4.13.7 Manager trade rankings
Each Manager SHALL be ranked by net Initial WAR, their sides' Initial minus the mean of the other sides', with their trade count, record (W-L-Even) and net Full Chain WAR.

**Traces to:** 4.13; 4.13.6
**Verified by:** Test: `tests/test_trades.py::test_manager_rankings`

#### Scenario: One trade
- **WHEN** a Manager's only trade gave them +2.00 Initial and the other side +0.50
- **THEN** their net Initial is +1.50 and their record 1-0-0

### Requirement: 4.13.8 Trade superlatives
The trades file SHALL name the most lopsided trade, the largest blockbuster, the longest tree, the biggest Full Chain, the most one-sided partners over 3 or more trades and the most frequent partners.

**Rationale:** Most lopsided is the largest Initial gap; largest blockbuster the largest sum of both sides' absolute Initial.
**Traces to:** 4.13
**Verified by:** Test: `tests/test_trades.py::test_superlatives`

#### Scenario: Most lopsided
- **WHEN** the dynasty trades are exported
- **THEN** the most lopsided trade is Sep 21, 2022, alwaysflexin over MattCyg by 8.25

### Requirement: 4.13.9 Trade tree
Each trade side SHALL carry its tree: every later trade side of its Full Chain, with the asset or assets that led to each.

**Traces to:** 4.13; 4.13.3
**Verified by:** Test: `tests/test_trades.py::test_trade_tree`

#### Scenario: Package in a tree
- **WHEN** the Nico Collins trade was fed by Keenan Allen and Alvin Kamara from one tree
- **THEN** that tree lists the Collins trade once, with both as the assets that led to it

### Requirement: 4.13.7.1 Manager trade ranks
Each row of the Manager trade rankings SHALL carry the Manager's rank by net Initial WAR, by net Full Chain WAR where the league has one, and by number of trades, each counted among the Managers with a trade, highest first, equal values sharing a rank.

**Rationale:** Board R16-ManagerTabs, section 1: the tiles read "1st of 15". The page draws ranks the build writes.
**Traces to:** 4.13.7
**Verified by:** Test: `tests/test_trades.py::test_manager_trade_ranks`

#### Scenario: Fifteen Managers
- **WHEN** fifteen Managers have traded and one has the highest net Initial WAR
- **THEN** that Manager's net Initial rank is 1 of 15

#### Scenario: Equal trade counts
- **WHEN** two Managers have each made 13 trades and four Managers have made more
- **THEN** both carry rank 5 by number of trades

#### Scenario: A league without Full Chain WAR
- **WHEN** the redraft league's rankings are built
- **THEN** no row carries a Full Chain rank

### Requirement: 4.13.10 Trade partners
For each Manager with a trade, the trades file SHALL list each Manager on another side of their trades with the number of trades between them, the Manager's record in them (won, lost, even) and the sum of the Manager's margins in them, to 0.01 WAR.

**Rationale:** Board R16-ManagerTabs, section 1, Trade Partners: who a Manager deals with and who comes out ahead.
**Traces to:** 4.13; 4.13.7; 4.13.6
**Verified by:** Test: `tests/test_trades.py::test_trade_partners`

#### Scenario: Three trades with one Manager
- **WHEN** a Manager's trades with one other Manager had margins of +2.00, -0.50 and +0.20, the last inside the even margin
- **THEN** that partner's row reads 3 trades, 1 won, 1 lost, 1 even and +1.70

#### Scenario: A three-sided trade
- **WHEN** a Manager's trade has two other sides
- **THEN** it counts once under each of the two other Managers, with the Manager's margin in that trade
