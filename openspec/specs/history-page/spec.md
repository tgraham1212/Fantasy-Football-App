# history-page Specification

## Purpose

The History tab of the redesigned site at `/next/`: the league's memory. Its Overview shows the champions, the all-time standings, the league records and the Players with the most titles; its Record Book ranks every team and Player record with filters; a former Manager's card stands in for the Manager page they no longer have (canvas boards R8-History, R8-RecordBook, R8-States and PH-History option H2).

## Requirements

### Requirement: 4.14 History page
The History tab at `/next/history.html` SHALL show the shown league's history in the sub-tabs Overview, Record Book, Trades and Drafts.

**Rationale:** History answers "who has won, who has been best, and what are the records" (six-tab decision, round 4; boards R8-History and R8-RecordBook).
**Traces to:** 4; 9.9.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_history_page`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/next/history.html?league=dynasty`
- **THEN** the page shows the sub-tabs Overview, Record Book, Trades and Drafts with Overview open, and the sections Champions, All-Time Standings, League Records and Players With the Most Titles

### Requirement: 4.14.1 History sub-tabs
The open sub-tab SHALL be kept in the address as `tab=`, with Trades and Drafts linking to the current site's Trades and Draft pages for the shown league.

**Rationale:** Owner decision 2026-11-29: Trades and Drafts are built in next-history-b and open the current site until then.
**Traces to:** 4.14
**Verified by:** Test: `tests/layout/test_next_history.py::test_sub_tabs`

#### Scenario: Record Book in the address
- **WHEN** a visitor opens the Record Book sub-tab on the redraft History page
- **THEN** the address holds `tab=records`, and the Trades tab links to `../#redraft/league/trades`

### Requirement: 4.14.2 Champion cards
Overview SHALL give each finished season a gold champion card, oldest first from left to right at 700 px and wider, with the champion, Team Name, record, points, runner-up, last place and the season's best Player with his WAR.

**Rationale:** Board R8-History; owner notes put the oldest season on the left; redraft's last place is the toilet bowl's.
**Traces to:** 4.14; 4.8.3
**Verified by:** Test: `tests/layout/test_next_history.py::test_champion_cards`

#### Scenario: Dynasty 2022
- **WHEN** the dynasty Overview is shown
- **THEN** the 2022 card reads alwaysflexin, Team alwaysflexin, 9–5, 1,505.5 points, Runner-up corygraham12, Last DeekBurg, Best Player Josh Jacobs 2.64 WAR

### Requirement: 4.14.2.1 Season in progress card
While the current season has no champion, Overview SHALL show a dashed card after the champion cards naming the Title Forecast favourite with its Title Forecast and the next two Managers with theirs.

**Rationale:** R8-States, "Season in progress": the card becomes a gold champion card once the final is played.
**Traces to:** 4.14.2; 1.1
**Verified by:** Test: `tests/layout/test_next_history.py::test_season_in_progress`

#### Scenario: Dynasty 2026
- **WHEN** Gixxersean1 leads the 2026 Title Forecast at 48.2%, ahead of zagaplooza and khar432
- **THEN** a dashed 2026 card tagged In progress names Gixxersean1 at 48.2% and the next two with their Title Forecasts

### Requirement: 4.14.3 All-time standings
Overview SHALL list every Manager in all-time standings order with rank, seasons, record, win %, 1st, 2nd and 3rd place counts, playoff appearances and points difference as a bar from the centre.

**Rationale:** Board R8-History; gold, silver and bronze mark 1st, 2nd and 3rd finishes (F-Decisions colour roles).
**Traces to:** 4.14; 4.8.4
**Verified by:** Test: `tests/layout/test_next_history.py::test_all_time_standings`

#### Scenario: Gixxersean1
- **WHEN** the dynasty standings are shown
- **THEN** the first row reads 1, Gixxersean1, 5 seasons, 49–18, 73.1%, a gold 2 and a bronze 1, 4 playoffs and +1,079 on a blue bar

### Requirement: 4.14.3.1 Former Managers listed last
Former Managers SHALL follow the current Managers below a divider, in the grey former colour and without a rank.

**Rationale:** R8-States, "Former Managers".
**Traces to:** 4.14.3; 9.9.5
**Verified by:** Test: `tests/layout/test_next_history.py::test_all_time_standings`

#### Scenario: Dynasty former Managers
- **WHEN** the dynasty standings are shown
- **THEN** Hildebrand009, TateFM, KoPe17 and DeekBurg follow the twelve current Managers below the divider, in grey

### Requirement: 4.14.3.2 Shared ranks
Managers with equal records SHALL share a rank in the standings and in every Record Book list.

**Rationale:** R8-States, "Ties"; the ranks come from the league records file (4.8.2).
**Traces to:** 4.14.3; 4.8.2
**Verified by:** Test: `tests/layout/test_next_history.py::test_shared_ranks`

#### Scenario: Equal scores
- **WHEN** two Managers hold equal highest scores at rank 4
- **THEN** both rows show rank 4 and the next row shows rank 6

### Requirement: 4.14.4 League record cards
Overview SHALL show the league's highest score, lowest score, biggest blowout, closest game and best Player game, each with its holder and season and a link to its Record Book category.

**Rationale:** Board R8-History; gold marks league records (F-Decisions).
**Traces to:** 4.14; 4.8.5
**Verified by:** Test: `tests/layout/test_next_history.py::test_league_record_cards`

#### Scenario: Highest score
- **WHEN** the dynasty Overview is shown
- **THEN** the Highest score card reads 182.1, Gixxersean1, week 3, 2026, and links to the Record Book on Highest score

### Requirement: 4.14.4.1 Most titles
Overview SHALL list the five Players with the most titles, one gold dot per title.

**Rationale:** Board R8-History; titles count seasons ended on the champion's roster (3.6, roster-war 3.3.9.5).
**Traces to:** 4.14.4; 3.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_most_titles`

#### Scenario: CeeDee Lamb
- **WHEN** the dynasty Overview is shown
- **THEN** CeeDee Lamb leads with three gold dots

### Requirement: 4.14.5 Former Manager card
`history.html?manager=<id>` SHALL open that Manager's History card with their seasons, record, win %, finishes, playoff appearances, points difference, last places, best Player and the league records they hold.

**Rationale:** Owner decision 2026-11-29: former Managers have no Manager page, so their record lives on History Overview with its own address.
**Traces to:** 4.14; 4.8.4; 4.5.9
**Verified by:** Test: `tests/layout/test_next_history.py::test_former_manager_card`

#### Scenario: Hildebrand009
- **WHEN** a visitor opens `history.html?league=dynasty&manager=795789754338783232`
- **THEN** Hildebrand009's card opens, reading 2022, 1 season, 6–8, 42.9%, no playoffs and −139 points difference

### Requirement: 4.14.6 Record Book team categories
The Record Book SHALL list the top five of highest score, lowest score, biggest blowout, closest game, highest losing score, lowest winning score, highest combined and lowest combined, each row giving rank, Manager, week, season, opponent and value.

**Rationale:** Board R8-RecordBook.
**Traces to:** 4.14; 4.8.5
**Verified by:** Test: `tests/layout/test_next_history.py::test_record_book_teams`

#### Scenario: Lowest score
- **WHEN** the dynasty Record Book is shown
- **THEN** Lowest score starts with Jdeguire's 38.7 in week 11 of 2026 against Gixxersean1

### Requirement: 4.14.6.1 Record Book Player categories
The Record Book SHALL list the top five of best game, best season WAR and best game on a bench, then career WAR, career points and most titles, filtered to all positions or one lineup position.

**Rationale:** Board R8-RecordBook and round 8 feedback; owner notes put the career lists on one row.
**Traces to:** 4.14.6; 3.6; 4.8.8
**Verified by:** Test: `tests/layout/test_next_history.py::test_record_book_players`

#### Scenario: RB best season WAR
- **WHEN** a visitor picks Players and RB on the dynasty Record Book
- **THEN** Best season WAR starts with Christian McCaffrey, 3.21, khar432, 2025

### Requirement: 4.14.6.2 Record row marks
Each list SHALL mark its first row gold, current-season entries with a silver season tag, and entries from the latest finished week with a New this week tag as well.

**Rationale:** R8-States, "A record broken this season" and "Record broken this week"; gold for league records and silver for this season (F-Decisions).
**Traces to:** 4.14.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_record_marks`

#### Scenario: Set this week
- **WHEN** week 11 is the latest finished week and Jdeguire's 38.7 came in week 11 of 2026
- **THEN** the row is gold and carries the 2026 tag and New this week

### Requirement: 4.14.6.3 Top 25 dialog
Each Record Book list SHALL open its top 25 under the filters in a dialog scrolled to its first row, closing with its close button, Escape or a click outside it and returning focus to the opener.

**Rationale:** Round 8 feedback: a low-profile Top 25 button on every list opens a popup.
**Traces to:** 4.14.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_top_25_dialog`

#### Scenario: Highest score
- **WHEN** a visitor opens Top 25 on Highest score
- **THEN** a dialog lists 25 rows from 182.1 down, scrolled to the first, and Escape closes it, focus back on the button

### Requirement: 4.14.6.4 Record Book filters
Under a season, Manager or position filter, each Record Book list and its top 25 SHALL show the matching entries in rank order with their league ranks (position ranks for a position).

**Rationale:** Owner notes on the first build (2026-11-29): filters fill the lists, still ranked overall.
**Traces to:** 4.14.6; 4.8.9
**Verified by:** Test: `tests/layout/test_next_history.py::test_record_filters`

#### Scenario: One Manager
- **WHEN** a visitor picks tg1212 on the dynasty Record Book
- **THEN** Highest score lists tg1212's five highest scores, starting 170.9 at rank 3 and continuing with ranks such as 35 and 38

#### Scenario: Current season
- **WHEN** a visitor picks 2026
- **THEN** every team list shows its five best 2026 entries with their league ranks

### Requirement: 4.14.6.4.1 Career lists and the season filter
Career WAR, career points and most titles SHALL ignore the season filter and say they cover all seasons.

**Rationale:** Owner decision 2026-11-29: a career total belongs to no single season.
**Traces to:** 4.14.6.4
**Verified by:** Test: `tests/layout/test_next_history.py::test_record_filters`

#### Scenario: 2026 picked
- **WHEN** a visitor picks Players and 2026
- **THEN** Career points lists the same Players as under All seasons, noted "All seasons"

### Requirement: 4.14.6.5 Category in the address
The Record Book SHALL keep the chosen category in the address as `cat=` and open on it.

**Rationale:** The Week recap's record line and the Overview record cards link straight to a category (2.12.7.4.1, 4.14.4).
**Traces to:** 4.14.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_category_address`

#### Scenario: Lowest score
- **WHEN** a visitor opens `history.html?tab=records&cat=low_team`
- **THEN** the Record Book shows Lowest score (on a phone, the picker is set to it; on a desktop, the page scrolls to it)

### Requirement: 4.14.7 First season of a league
A league with one finished season SHALL show one champion card and record lists with only the entries that exist, never padded to five rows.

**Rationale:** R8-States, "First season of a league".
**Traces to:** 4.14
**Verified by:** Test: `tests/layout/test_next_history.py::test_first_season`

#### Scenario: Three entries
- **WHEN** a list has three entries
- **THEN** it shows three rows

### Requirement: 4.14.8 History layout by width
History SHALL lay out Overview and the Record Book in the board's grid at 1000 px and wider and in one column below 700 px, with no sideways scrolling at 360 to 440 px.

**Rationale:** Phone widths in the project standards; board PH-History option H2 (owner, 2026-11-29).
**Traces to:** 4.14; 9.9.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_history_layout`

#### Scenario: 360 px
- **WHEN** History is shown 360 px wide
- **THEN** every section is one column and the page does not scroll sideways

### Requirement: 4.14.8.1 Phone champion rows
Below 700 px, the champions SHALL be one 48 px row per season that opens on a tap to show the Team Name, points, runner-up, last place and best Player.

**Rationale:** PH-History H2: the standings reach the first screen.
**Traces to:** 4.14.8; 4.14.2
**Verified by:** Test: `tests/layout/test_next_history.py::test_phone_champions`

#### Scenario: Open 2025
- **WHEN** a visitor taps the 2025 row on a 390 px phone
- **THEN** the row opens to show The Kuppets, 1,536.9 points, Runner-up Z28kid86, Last CheefWiggum and Best Player Puka Nacua

### Requirement: 4.14.8.2 Phone category picker
Below 700 px, the Record Book SHALL show one category at a time, chosen from a picker, with its top 10 and a Show all 25 button.

**Rationale:** PH-History H2.
**Traces to:** 4.14.8; 4.14.6
**Verified by:** Test: `tests/layout/test_next_history.py::test_phone_picker`

#### Scenario: Pick Closest game
- **WHEN** a visitor picks Closest game on a 390 px phone
- **THEN** the page shows Closest game's top 10 and Show all 25
