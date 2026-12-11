## ADDED Requirements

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
