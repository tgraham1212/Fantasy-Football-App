# history-page Specification

## Purpose

The History tab of the redesigned site at `/next/`: the league's memory. Its Overview shows the champions, the all-time standings, the league records and the Players with the most titles; its Record Book ranks every team and Player record with filters; a former Manager's card stands in for the Manager page they no longer have (canvas boards R8-History, R8-RecordBook, R8-States and PH-History option H2). Its Trades tab shows the standout trades, the longest trade tree, every trade under filters and sorts and the Trade Results, and opens any trade with its Trade and Tree views (boards R8-Trades, R8-TradeTree and PH-Trades option T2).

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
The open sub-tab SHALL be kept in the address as `tab=`, with Overview, Record Book, Trades and Drafts each a tab of the page.

**Rationale:** Owner decision 2026-11-30: Drafts is built in next-history-c, the last History tab to leave the current site.
**Traces to:** 4.14
**Verified by:** Test: `tests/layout/test_next_history.py::test_sub_tabs`

#### Scenario: Record Book in the address
- **WHEN** a visitor opens the Record Book sub-tab on the redraft History page
- **THEN** the address holds `tab=records`, the Trades tab links to `history.html?tab=trades`, and the Drafts tab links to `history.html?tab=drafts`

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

### Requirement: 4.14.5 Former Manager address
`history.html?manager=<id>` SHALL open that Manager's club page in the shown league.

**Rationale:** Owner decision 2026-12-08: a former Manager has a full club page (4.16.4.4), which holds what the History card held. The address is kept so saved links work.
**Traces to:** 4.14; 4.16
**Verified by:** Test: `tests/layout/test_next_history.py::test_former_manager_address`

#### Scenario: Hildebrand009
- **WHEN** a visitor opens `history.html?league=dynasty&manager=795789754338783232`
- **THEN** the club page of that Manager opens with `league=dynasty`, reading 2022, 1 season, 6–8 and 42.9%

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
All Trades SHALL list every trade matching the filters, each row giving the week and season, the number of trades in its tree when more than 1, and for each side the Manager, the assets got, with a position pill on each Player, and that side's Initial WAR in blue when above zero and red when below.

**Rationale:** Design Pass Mockup (owner 2026-12-12); the result is in 4.14.9.3.6.
**Traces to:** 4.14.9; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_all_trades_rows`

#### Scenario: The Gibbs trade
- **WHEN** the row for the week 10, 2022 dynasty trade shows
- **THEN** it reads "4 trades in the tree", Gixxersean1's side carries its Initial WAR in blue, and corygraham12's side reads Austin Ekeler with an RB pill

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
The trade page SHALL head a two-sided trade with each Manager's name at his own end in type of 22 px or larger, his Initial WAR as the header's largest number, his Full Chain WAR beneath it and the result in words between the sides, above a link back to All Trades that keeps the filters and sort.

**Rationale:** Design Pass Mockup (owner 2026-12-12): the header reads as a scoreboard.
**Traces to:** 4.14.9.5; 4.13.6
**Verified by:** Test: `tests/layout/test_next_history_trades.py::test_trade_page`

#### Scenario: Two sides
- **WHEN** the week 10, 2022 dynasty trade shows at 1280 px
- **THEN** Gixxersean1 sits at the left end and corygraham12 at the right, each Initial WAR is set larger than every other number in the header, each side carries its Full Chain WAR, and the words between them name Gixxersean1 as the winner with the margin

#### Scenario: Back to the list
- **WHEN** a visitor who filtered to 2022 opens that trade and follows the link back
- **THEN** All Trades shows with 2022 still picked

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

### Requirement: 4.14.9.5.3.5.1 Every tree checked
Every trade tree of both leagues SHALL be checked against 4.14.9.5.3.5 with the site's own tree layout, outside a browser, on each test run.

**Rationale:** The browser check covers two trees; this covers all (before-cutover item, owner 2026-11-30).
**Traces to:** 4.14.9.5.3.5
**Verified by:** Test: `tests/test_tree_layout.py::test_every_tree_laid_out`

#### Scenario: A new trade
- **WHEN** a new dynasty trade extends a tree so that two of its lines would share a stretch
- **THEN** the test fails, naming the league, the tree's first trade and the two lines
