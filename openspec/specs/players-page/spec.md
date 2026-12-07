# players-page Specification

## Purpose

The Players hub at `/next/players.html`: the award races and winners, the All-Fantasy teams, the Player standings, the value, spread, pickup and age charts, the Positions charts, the build export the page reads, and the rule that its text stays inside its card and clear of other text (canvas boards R11-PlayersHub and PH-Players).

## Requirements

### Requirement: 3.8 Players page
The Players tab at `/next/players.html` SHALL show the shown league's Players in four views: Awards, Standings, Charts and Positions.

**Rationale:** Owner decision 2026-12-01: the Players tab is the central place for Player data (boards R11-PlayersHub and PH-Players).
**Traces to:** 3; 9.9.6
**Verified by:** Test: `tests/layout/test_next_players.py::test_players_page`

#### Scenario: Dynasty
- **WHEN** a visitor opens `/next/players.html?league=dynasty`
- **THEN** the page holds the award cards, the standings, the charts and, under Positions, the Positions charts

### Requirement: 3.8.1 Sub-tab in the address
The open view SHALL be kept in the address as `tab=` with the values `awards`, `standings`, `charts` and `positions`.

**Rationale:** A link or a reload returns to the same place, as on the History page (4.14.1).
**Traces to:** 3.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_sub_tabs`

#### Scenario: Standings in the address
- **WHEN** a visitor opens the Standings sub-tab
- **THEN** the address holds `tab=standings`, and reloading shows Standings

### Requirement: 3.8.1.1 One page at 700 px and wider
At 700 px and wider, the page SHALL show Awards, Standings and Charts as sections of one page under one sub-tab, Overview, beside the Positions sub-tab.

**Rationale:** Boards R11-PlayersHub and PH-Players. Owner decision 2026-12-07: a sub-tab opens a different view, so three views on one page share one sub-tab.
**Traces to:** 3.8.1
**Verified by:** Test: `tests/layout/test_next_players.py::test_one_page_when_wide`

#### Scenario: Desktop
- **WHEN** the page is shown at 1280 px
- **THEN** the sub-tabs are Overview and Positions, and the award cards, the standings and the charts are all in the page

#### Scenario: Phone
- **WHEN** the page is shown at 390 px with `tab=standings`
- **THEN** the sub-tabs are Awards, Standings, Charts and Positions, and only the standings are shown

### Requirement: 3.8.2 Season picker
The page SHALL open on the season in progress and show any season in the league's awards file when picked, keeping the pick in the address as `season=`.

**Rationale:** Awards are worked out for every stored season (3.7); the board's panels each follow one season.
**Traces to:** 3.8; 3.7
**Verified by:** Test: `tests/layout/test_next_players.py::test_season_picker`

#### Scenario: Earlier season
- **WHEN** a visitor picks 2024 on the dynasty page
- **THEN** the address holds `season=2024` and the awards, teams, standings and season charts show 2024

### Requirement: 3.8.3 Award race cards
For the picked season, the Awards sub-tab SHALL show one card each for Most Valuable Player, Rookie of the Year, Comeback Player, Most Improved and 12th Man, each listing the award's leaders from the awards file in order with each Player's name, position, Manager and score.

**Rationale:** Owner decision 2026-12-01: award races open the page. The file holds five leaders an award (3.7.9).
**Traces to:** 3.8; 3.7.9
**Verified by:** Test: `tests/layout/test_next_players.py::test_award_race_cards`

#### Scenario: Season in progress
- **WHEN** the dynasty page shows 2026
- **THEN** the Most Valuable Player card lists five Players in the file's order, each with name, position, Manager and MVP score to two decimals

### Requirement: 3.8.3.1 Lead or winner
An award card SHALL show the gap between first and second as "Lead" while the season is in progress, and mark the first Player "Winner" once the season is final.

**Rationale:** Board R11-PlayersHub: "Each card shows the leaders and the gap … Earlier seasons show the winners."
**Traces to:** 3.8.3
**Verified by:** Test: `tests/layout/test_next_players.py::test_lead_or_winner`

#### Scenario: Final season
- **WHEN** the page shows a season whose status is final
- **THEN** each award card marks its first Player "Winner" and shows no "Lead"

### Requirement: 3.8.3.2 Award not given
For an award with no leaders in the picked season, its card SHALL state that the award was not given that season.

**Rationale:** The first stored season of each league has no Comeback Player or Most Improved (owner accepted 2026-12-02).
**Traces to:** 3.8.3
**Verified by:** Test: `tests/layout/test_next_players.py::test_award_not_given`

#### Scenario: Dynasty 2022
- **WHEN** the dynasty page shows 2022
- **THEN** the Comeback Player and Most Improved cards each state that the award was not given

### Requirement: 3.8.3.3 Playoff awards card
The Awards sub-tab SHALL show the Championship MVP and each Semi-Finals MVP of the picked season: the Player, Manager and points for a final game, and the game's week for a game still to be played.

**Rationale:** Owner decision 2026-12-01: one Semi-Finals MVP for each semi-final and a Championship MVP (3.7.7).
**Traces to:** 3.8.3; 3.7.7
**Verified by:** Test: `tests/layout/test_next_players.py::test_playoff_awards_card`

#### Scenario: Games to come
- **WHEN** the page shows a season whose playoff games are pending
- **THEN** the card lists two Semi-Finals MVP rows and one Championship MVP row, each with its week and no Player

### Requirement: 3.8.3.4 Manager of the Year card
The Awards sub-tab SHALL show the picked season's first five Managers for Manager of the Year, each with total WAR and win-loss record, and the first Manager's lineup choices, trades, draft and pickups parts.

**Rationale:** Owner decision 2026-12-01: a WAR sum of four parts with the record shown beside it (4.15).
**Traces to:** 3.8.3; 4.15
**Verified by:** Test: `tests/layout/test_next_players.py::test_manager_of_the_year_card`

#### Scenario: Leader's parts
- **WHEN** the dynasty page shows 2026
- **THEN** the card lists five Managers by total, and the first row shows four parts that add up to its total within 0.01 WAR

### Requirement: 3.8.3.5 One award at a time on a phone
Below 700 px, the Awards sub-tab SHALL show one award card at a time, chosen from a picker that lists every award.

**Rationale:** Board PH-Players, Hub: Awards.
**Traces to:** 3.8.3; 9.2
**Verified by:** Test: `tests/layout/test_next_players.py::test_awards_on_a_phone`

#### Scenario: Picking an award
- **WHEN** a visitor at 390 px picks 12th Man
- **THEN** the 12th Man card is the only award card shown

### Requirement: 3.8.4 All-Fantasy teams
The Awards sub-tab SHALL show the picked season's First Team, Second Team and All-Rookie Team, each row with its lineup slot, Player and Manager, and WAR for the First and Second Teams or points for the All-Rookie Team.

**Rationale:** Owner decision 2026-12-01 (3.7.2, 3.7.4). The All-Rookie Team is picked by points, so it shows points.
**Traces to:** 3.8; 3.7.2; 3.7.4
**Verified by:** Test: `tests/layout/test_next_players.py::test_all_fantasy_teams`

#### Scenario: First Team
- **WHEN** the dynasty page shows 2026
- **THEN** the First Team lists one row for each slot in the awards file, in the file's order

### Requirement: 3.8.5 Player standings
The Standings sub-tab SHALL list every Player in the picked season's hub file with rank, name, position, NFL team, Manager, games, points per game, WAR, MVP score, WPA and a strip of weekly points.

**Rationale:** Owner decision 2026-12-01: WAR and WPA standings (board R11-PlayersHub, Player Standings).
**Traces to:** 3.8; 3.8.11
**Verified by:** Test: `tests/layout/test_next_players.py::test_player_standings`

#### Scenario: First row
- **WHEN** the dynasty Standings show 2026 sorted by WAR
- **THEN** the first row is the Player with the highest WAR in the hub file, with every column filled

### Requirement: 3.8.5.1 Standings filters
The standings SHALL narrow to the picked position, the picked Manager, the picked roster state (All Players, On a Roster, Free Agents) and the Players whose name contains the typed text.

**Rationale:** Board R11-PlayersHub filter row; the list is the shared one lifted from the Trades tab (owner decision 2026-11-30).
**Traces to:** 3.8.5
**Verified by:** Test: `tests/layout/test_next_players.py::test_standings_filters`

#### Scenario: Position and Manager
- **WHEN** a visitor picks RB and one Manager
- **THEN** every listed Player is a running back held by that Manager, ranked from 1

### Requirement: 3.8.5.2 Standings sorting
Picking a column header SHALL sort the standings by that column, from its highest value down on the first pick and reversed on each pick after.

**Rationale:** Board R11-PlayersHub: "Any column header sorts."
**Traces to:** 3.8.5
**Verified by:** Test: `tests/layout/test_next_players.py::test_standings_sorting`

#### Scenario: Points per game
- **WHEN** a visitor picks the PPG header
- **THEN** the rows run from the highest points per game down, and the header is marked as the sort

### Requirement: 3.8.5.3 Ten rows, then more
The standings SHALL show 10 rows, with a control that adds 25 more each time it is used.

**Rationale:** Board R11-PlayersHub ("Show 25 more"); a season holds over 500 Players.
**Traces to:** 3.8.5
**Verified by:** Test: `tests/layout/test_next_players.py::test_show_more`

#### Scenario: Show more
- **WHEN** a visitor uses Show 25 More once
- **THEN** 35 rows are shown

### Requirement: 3.8.5.4 Measures explained
The WAR, MVP score and WPA headers SHALL each carry a "?" control that shows what the measure means, on hover, focus and tap.

**Rationale:** Owner guidance: charts explain themselves through headers and hover before captions; the "?" is the shared piece from the Trades tab.
**Traces to:** 3.8.5
**Verified by:** Test: `tests/layout/test_next_players.py::test_measures_explained`

#### Scenario: MVP score
- **WHEN** a visitor focuses the "?" on the MVP score header
- **THEN** a note explains the score as standard deviations above the starters at the Player's position

### Requirement: 3.8.5.5 Season without WPA
For a season whose hub file holds no WPA, the standings SHALL leave out the WPA column and the WPA switch.

**Rationale:** WPA is stored from 2026; earlier seasons have none.
**Traces to:** 3.8.5; 2.9.6
**Verified by:** Test: `tests/layout/test_next_players.py::test_season_without_wpa`

#### Scenario: 2024
- **WHEN** the standings show 2024
- **THEN** there is no WPA column and no WPA switch

### Requirement: 3.8.5.6 Standings on a phone
Below 700 px, each standings row SHALL show rank, name, position, Manager, points per game and the sorted measure on two lines at least 48 px tall, with the filters as pickers.

**Rationale:** Board PH-Players, Hub: Standings.
**Traces to:** 3.8.5; 9.2
**Verified by:** Test: `tests/layout/test_next_players.py::test_standings_on_a_phone`

#### Scenario: 360 px
- **WHEN** the standings are shown at 360 px
- **THEN** every row is at least 48 px tall and the page does not scroll sideways

### Requirement: 3.8.6 Value by position rank
The Charts sub-tab SHALL draw, for the picked season, WAR against rank at the position for the first 36 Players of each position, one line a position, with each position's leading WAR in the key.

**Rationale:** Owner decision 2026-12-01: "Value curve sounds interesting" (board panel What a Roster Spot Is Worth).
**Traces to:** 3.8; 9.9.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_value_by_rank`

#### Scenario: Lines
- **WHEN** the dynasty Charts show 2026
- **THEN** the chart has one line for each of QB, RB, WR, TE and DEF, and the key gives each position's leading WAR

### Requirement: 3.8.7 Steady or Streaky
The Charts sub-tab SHALL draw one dot for each Player with 8 or more weeks played in the picked season, at his points per game across and his spread up, coloured by position.

**Rationale:** Owner decision 2026-12-01: "someway to show ppg vs standard deviation".
**Traces to:** 3.8; 3.8.11.1
**Verified by:** Test: `tests/layout/test_next_players.py::test_steady_or_streaky`

#### Scenario: Dots
- **WHEN** the dynasty Charts show 2026
- **THEN** the number of dots equals the number of Players in the hub file with 8 or more weeks played

### Requirement: 3.8.7.1 Dots name their Player
Each dot SHALL give its Player's name, points per game and spread on hover, focus and tap.

**Rationale:** Only a few dots carry a written label (3.8.13.1), so every other dot answers "who is this" on demand.
**Traces to:** 3.8.7
**Verified by:** Test: `tests/layout/test_next_players.py::test_dots_name_their_player`

#### Scenario: Tap
- **WHEN** a visitor taps a dot
- **THEN** a note shows that Player's full name, points per game and spread

### Requirement: 3.8.7.2 Usual spread line
The Steady or Streaky chart SHALL draw the least-squares line of spread on points per game across its dots, with the area above the line labelled "Streakier than usual" and the area below it "Steadier than usual".

**Rationale:** Owner feedback 2026-12-07. Spread grows with scoring, so a dot reads as steady or streaky only against the usual spread at its scoring.
**Traces to:** 3.8.7
**Verified by:** Test: `tests/layout/test_next_players.py::test_usual_spread_line`

#### Scenario: Line and labels
- **WHEN** the dynasty Charts show 2026
- **THEN** the chart has one dashed line whose slope and intercept match the least-squares fit of the dots within 0.001, the key names it, and the two labels are drawn

### Requirement: 3.8.7.3 Names clear of dots
Each name written on the Steady or Streaky chart SHALL cover no more than one dot.

**Rationale:** Owner feedback 2026-12-07: names sat on top of other dots. A name with no such spot around its dot is left out; the dot still names its Player (3.8.7.1).
**Traces to:** 3.8.7
**Verified by:** Test: `tests/layout/test_next_players.py::test_names_avoid_dots`

#### Scenario: Four widths
- **WHEN** the dynasty Charts show 2026 at 390, 768, 1000 and 1280 px
- **THEN** no written name covers more than one dot

### Requirement: 3.8.8 Top pickups
The Charts sub-tab SHALL list the five pickups with the most WAR in the picked season and the five with the most in all stored seasons, each with Player, position, Manager, week, season, bid and WAR.

**Rationale:** Owner decision 2026-12-01: a season list plus an all-time list. The named award goes to next-managers.
**Traces to:** 3.8; 3.8.11.4
**Verified by:** Test: `tests/layout/test_next_players.py::test_top_pickups`

#### Scenario: Two lists
- **WHEN** the dynasty Charts show 2026
- **THEN** the season list holds five 2026 pickups and the all-time list five pickups, both from the highest WAR down

### Requirement: 3.8.8.1 Pickup rows aligned
Where the two pickup lists sit side by side, each row SHALL start level with, and be as tall as, the row beside it, within 0.5 px.

**Rationale:** Owner feedback 2026-12-07: a wrapped line in one list left its rows out of step with the other list.
**Traces to:** 3.8.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_pickup_rows_aligned`

#### Scenario: Longest names
- **WHEN** the lists are shown at 1280 px with the longest stored names
- **THEN** each of the five rows of one list has the top and the height of the row beside it

### Requirement: 3.8.9 Age curves
The Charts sub-tab SHALL draw points per game by age for QB, RB, WR and TE, one line a position on an axis from 0, from the age curves in the hub index.

**Rationale:** Owner decision 2026-12-01: "I like age curves", by birth date (6.8). Owner decisions 2026-12-07: points per game, so that seasons before the league count; plain points per game, not change from an age.
**Traces to:** 3.8; 3.8.11.3
**Verified by:** Test: `tests/layout/test_next_players.py::test_age_curves`

#### Scenario: Lines
- **WHEN** the dynasty Charts are shown
- **THEN** the chart has one line for each of QB, RB, WR and TE through the ages in the hub index, and its title names the first and last season used

### Requirement: 3.8.10 Positions charts
The Positions sub-tab SHALL draw, for the picked season, one chart a position with a row for each Manager, each of that Manager's Players as a dot on a points-per-game axis, and the position's replacement line.

**Rationale:** Board R11-PlayersHub: the depth chart by Manager stays as on the current site (3.1.2 to 3.1.5), redrawn in the `/next/` style.
**Traces to:** 3.8; 3.1.2; 9.9.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_positions_charts`

#### Scenario: Dynasty
- **WHEN** the dynasty Positions sub-tab shows 2026
- **THEN** each position in the positions file has a chart with one row for each current Manager and a replacement line

### Requirement: 3.8.10.1 Position dot note
Each Positions dot SHALL give its Player's name, points per game and, where stored, injury status and taxi squad on hover, on tap and, from the keyboard, with the left and right arrow keys on its Manager's row.

**Rationale:** Keeps the current site's dot popup (3.1.10). Owner decision 2026-12-07: no step buttons; a row is the focus target (9.4.5).
**Traces to:** 3.8.10; 3.1.10
**Verified by:** Test: `tests/layout/test_next_players.py::test_position_dot_note`

#### Scenario: Tap
- **WHEN** a visitor taps a dot
- **THEN** a note shows that Player's full name and points per game

#### Scenario: Keyboard
- **WHEN** a Manager's row has focus and the visitor presses the left arrow key
- **THEN** the note moves from that Manager's best Player to his next

### Requirement: 3.8.10.2 Injured Players marked
A Positions dot for a Player the positions file marks injured SHALL be drawn as the site's red cross.

**Rationale:** Owner decision 2026-12-07: the red cross already means "injured" on the Drafts tab; a ring around a dot did not read.
**Traces to:** 3.8.10
**Verified by:** Test: `tests/layout/test_next_players.py::test_hurt_players_cross`

#### Scenario: Injured
- **WHEN** the dynasty Positions sub-tab shows 2026
- **THEN** the dots drawn as a red cross are exactly the Players the positions file marks injured

### Requirement: 3.8.11 Hub data exported
For each stored season of each configured league, the build SHALL write `players/<season>.json` holding, for every Player with a WAR record, id, name, position, NFL team, Manager, games, points, WAR, MVP score, spread, season WPA and points by week.

**Rationale:** The page reads one file a season in place of 17 week files; the board's numbers were worked out by hand from those.
**Traces to:** 3.8; 3.3; 3.7.1
**Verified by:** Test: `tests/test_players_hub.py::test_hub_file`

#### Scenario: File contents
- **WHEN** the build runs with WAR stored for dynasty 2026
- **THEN** `site/data/dynasty/players/2026.json` holds one record for each Player in that season's WAR file, each with the listed fields

### Requirement: 3.8.11.1 Spread
A Player's spread SHALL be the population standard deviation of his points in the weeks he played that season, to 0.01 point.

**Rationale:** The owner's "ppg vs standard deviation"; weeks not played are left out so a missed week does not read as a low score.
**Traces to:** 3.8.11
**Verified by:** Test: `tests/test_players_hub.py::test_spread`

#### Scenario: Three weeks
- **WHEN** a Player scored 10.0, 20.0 and 30.0 in the weeks he played
- **THEN** his spread is 8.16

### Requirement: 3.8.11.2 Season WPA
A Player's season WPA SHALL be the sum of his stored WPA over the season's finished weeks, to 0.001, and empty for a season with no stored WPA.

**Rationale:** WPA is stored for each starter of a finished week (2.9.6.1); the standings rank Players by its season total.
**Traces to:** 3.8.11; 2.9.6.1
**Verified by:** Test: `tests/test_players_hub.py::test_season_wpa`

#### Scenario: Two starts
- **WHEN** a Player's stored WPA is +0.120 in one week and -0.050 in another
- **THEN** his season WPA is +0.070

### Requirement: 3.8.11.3 Age curves
The build SHALL write, for each of QB, RB, WR and TE, points per game at each age: the mean change from each age to the next among Players with 8 or more games in both seasons, added up for each age in turn with 10 or more such Players, set to the mean points per game at the anchor age.

**Rationale:** The same Player's change is free of survivor bias. The anchor is the age with the most Player seasons.
**Traces to:** 3.8.11; 6.8
**Verified by:** Test: `tests/test_players_hub.py::test_age_curves`

#### Scenario: Chained steps
- **WHEN** eleven running backs score 10.0 a game at 24, ten of them 12.0 at 25, and nine 11.0 at 26
- **THEN** the running back curve is 10.0 at 24 and 12.0 at 25, and ends there

### Requirement: 3.8.11.3.1 Seasons before the league
The age curves SHALL count every stored NFL season from 2012 on, scoring seasons before the league's first WAR record from the stored stat history with the league's latest scoring rules.

**Rationale:** Owner decisions 2026-12-07: league seasons alone are too few; 2009 to 2011 are left out because Sleeper kept only Players who went on playing.
**Traces to:** 3.8.11.3; 4.12.2.1
**Verified by:** Test: `tests/test_players_hub.py::test_history_totals`

#### Scenario: History season
- **WHEN** the stat history holds 2011 and 2015 weeks and the league's first WAR record is 2022
- **THEN** the 2015 Player's games and points, scored with the league's rules, enter the age curves and the 2011 Player's do not

### Requirement: 3.8.11.3.1.1 Stat history before 2013
The command `python -m ffapp age-history-fetch` SHALL store Sleeper's weekly stat lines for weeks 1 to 14 of 2009 to 2012 under `data/history/stats/`, in the form of the 2013 to 2021 history, leaving weeks already stored as they are.

**Rationale:** Owner decision 2026-12-07. Run by hand, once; pick values read 2013 to 2021 only.
**Traces to:** 3.8.11.3.1; 4.12.2.1
**Verified by:** Test: `tests/test_players_hub.py::test_early_history_fetch`

#### Scenario: Second run
- **WHEN** the command runs with every week of 2009 to 2012 stored
- **THEN** nothing is downloaded and no file changes

### Requirement: 3.8.11.4 Pickup lists
The build SHALL write each season's five pickups with the most WAR and the five with the most over all stored seasons, each with Player, position, Manager, season, week, bid and WAR.

**Rationale:** Uses the WAR already worked out for each pickup in the Manager records (WAR on the adding Manager's roster until he let the Player go).
**Traces to:** 3.8.11; 4.5.10
**Verified by:** Test: `tests/test_players_hub.py::test_pickup_lists`

#### Scenario: Order
- **WHEN** a season has pickups worth 0.66, 0.65 and 0.43 WAR
- **THEN** the season list holds them in that order

### Requirement: 3.8.11.5 MVP score for every Player
The hub file SHALL give the MVP score (3.7.1) of every Player at an MVP position, to 0.01.

**Rationale:** The awards file holds the first five only; the standings show the score for all (owner check 2026-12-01 that it is not always one position).
**Traces to:** 3.8.11; 3.7.1
**Verified by:** Test: `tests/test_players_hub.py::test_mvp_score_matches_awards`

#### Scenario: Same as the awards file
- **WHEN** the hub file and the awards file are built for one season
- **THEN** the five MVP leaders have the same score in both

### Requirement: 3.8.12 League without hub data
For a league with no hub file, the Players page SHALL state that Player data is not built yet and link to the current site.

**Rationale:** A fresh checkout or a failed build still gives a page that says what is missing.
**Traces to:** 3.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_no_hub_data`

#### Scenario: No file
- **WHEN** the league's entry in `data/index.json` has no hub files
- **THEN** the page shows the message and the link, and no empty cards

### Requirement: 3.8.13 Text inside its card
At 360, 390, 414, 440, 768, 1000 and 1280 px, the drawn text of every element on the Players page SHALL lie inside its card, to within 0.5 px, with the longest stored Player name, Manager name and widest stored number in every slot.

**Rationale:** Owner instruction 2026-12-02; stored names reach 24 characters, the board's samples 18.
**Traces to:** 3.8; 9.2
**Verified by:** Test: `tests/layout/test_next_players.py::test_text_inside_its_card`

#### Scenario: Longest names at 360 px
- **WHEN** every Player is named "Marquez Valdes-Scantling" and each sub-tab is shown at 360 px
- **THEN** no text reaches past the edge of its card

#### Scenario: Wider font
- **WHEN** the same pages are drawn with the wider font of the Linux test runner
- **THEN** no text reaches past the edge of its card

### Requirement: 3.8.13.1 Text clear of other text
At the same widths and with the same longest values, the drawn text of one element on the Players page SHALL share no area larger than 0.5 px by 0.5 px with the drawn text of another, chart labels included.

**Rationale:** Same owner instruction. Chart labels collided on the first board drawing.
**Traces to:** 3.8.13
**Verified by:** Test: `tests/layout/test_next_players.py::test_text_clear_of_other_text`

#### Scenario: Crowded chart
- **WHEN** two labelled dots of Steady or Streaky are 4 px apart
- **THEN** at most one of them carries a written label, and no two labels touch

### Requirement: 3.8.13.2 Text shown whole
Every element of the Players page SHALL show its whole text, with no ellipsis and no clipping.

**Rationale:** A cut-off name passes "inside its card" while hiding text; the Player name standard forbids it (9.8).
**Traces to:** 3.8.13; 9.8
**Verified by:** Test: `tests/layout/test_next_players.py::test_text_shown_whole`

#### Scenario: Long name in a narrow row
- **WHEN** "Marquez Valdes-Scantling" does not fit its row at 360 px
- **THEN** the row shows "M. Valdes-Scantling" whole, with the full name in the tooltip
