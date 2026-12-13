## MODIFIED Requirements

### Requirement: 4.14 History page
The History tab at `/history.html` SHALL show the shown league's history in the sub-tabs Overview, Record Book, Trades and Drafts.

**Rationale:** History answers "who has won, who has been best, and what are the records" (six-tab decision, round 4; boards R8-History and R8-RecordBook).
**Traces to:** 4; 9.9.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_history_page`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/history.html?league=dynasty`
- **THEN** the page shows the sub-tabs Overview, Record Book, Trades and Drafts with Overview open, and the sections Champions, All-Time Standings, League Records and Players With the Most Titles


### Requirement: 4.14.9 Trades tab
The Trades sub-tab SHALL show, in this order, the sections Standout Trades, The Longest Tree, All Trades and Trade Results for the shown league.

**Rationale:** Board R8-Trades; the board's "Trades worth a look" and "Latest trades" are one list under the owner's filter and sort decision (2026-11-30).
**Traces to:** 4.14; 4.13
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trades_tab`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/history.html?league=dynasty&tab=trades`
- **THEN** the Trades tab is marked open and the four sections show in that order


### Requirement: 4.14.9.7.1 How Trades Are Scored page
The Trades tab and every trade page SHALL link to `/trades-scored.html`, a page explaining Initial WAR, Full Chain WAR, the 0.5 WAR even margin and how used and unused picks are valued, with a link to "How Pick Values Work".

**Rationale:** Owner guidance 2026-11-30: a description page for a complex measure, pick values included.
**Traces to:** 4.14.9.7; 8.3
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_scored_page`

#### Scenario: Open the page
- **WHEN** a visitor follows "How trades are scored" from the dynasty Trades tab
- **THEN** the page shows the headings Initial WAR, Full Chain WAR, Won, Lost or Even and Picks, a link to "How Pick Values Work", and a link back to the dynasty Trades tab


### Requirement: 4.14.10 Drafts tab
The Drafts sub-tab SHALL show one draft of the shown league, the latest at first, with a picker listing every stored draft and the chosen draft kept in the address as `draft=`.

**Rationale:** One page holds every season's draft, this season's included (owner decision 2026-11-30; boards R10-Drafts-3 and PH-Drafts-2).
**Traces to:** 4.14; 4.11
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_drafts_tab`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/history.html?league=dynasty&tab=drafts`
- **THEN** the Drafts tab is marked open, the 2026 rookie draft shows, and the picker lists 2022 to 2026

#### Scenario: An earlier draft
- **WHEN** the visitor picks 2023
- **THEN** the 2023 rookie draft shows and the address holds `draft=2023`


### Requirement: 4.14.10.12.1 How Drafts Are Graded page
The page `/drafts-graded.html` SHALL explain Steal and Reach, the grading window, slot WAR, expected WAR, Hit, Bust and Unlucky, and career WAR for each league kind, and link back to the shown league's Drafts tab.

**Traces to:** 4.14.10.12; 4.11
**Verified by:** Test: `tests/layout/test_next_history_drafts.py::test_graded_page`

#### Scenario: From the tab
- **WHEN** a visitor follows the link from the dynasty Drafts tab
- **THEN** the page shows in the site's shell and its link back opens `history.html?league=dynasty&tab=drafts`
