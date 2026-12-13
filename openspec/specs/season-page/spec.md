# season-page Specification

## Purpose

The Season tab of the redesigned site at `/next/`: how a season is going and how it will end. It shows the standings with the Forecast beside them, how each Manager has moved since the preseason, strength of schedule, where each Manager finishes, every week's results, and this season's Draft and Preseason, for the current season and every stored past season (canvas boards R5-Season, R5-SeasonStates and PH-Season option S2).

## Requirements

### Requirement: 1.6 Season page
The Season tab at `/next/season.html` SHALL show one season of the shown league: its standings, Preseason to now, Strength of Schedule, where each Manager finishes, week by week, and the Draft and Preseason cards.

**Rationale:** Season answers "how is this season going, and how will it end" (six-tab decision, round 4; board R5-Season).
**Traces to:** 1; 9.9.6
**Verified by:** Test: `tests/layout/test_next_season.py::test_season_page`

#### Scenario: Dynasty after week 11
- **WHEN** a visitor opens `/next/season.html?league=dynasty` after week 11 of 2026
- **THEN** the page shows "2026 Season", "After week 11 of 14. Six make the playoffs, weeks 15 to 17.", and the sections Standings, Preseason to Now, Strength of Schedule, Where Each Manager Finishes, Week by Week, and the 2026 Draft and 2026 Preseason Grades cards

### Requirement: 1.6.1 Season switch
Season SHALL offer every stored season of the league, newest last, show the chosen season and keep it in the address as `season=` so the page reopens on it.

**Rationale:** Board R5-Season's season switch; past seasons use the same layout (R5-SeasonStates, "Past seasons").
**Traces to:** 1.6
**Verified by:** Test: `tests/layout/test_next_season.py::test_season_switch`

#### Scenario: Redraft 2023
- **WHEN** a visitor picks 2023 on the redraft Season page
- **THEN** the switch lists 2021 to 2026, the page shows "2023 Season" and the address holds `season=2023`

### Requirement: 1.6.2 Standings
Standings SHALL list the Managers in standings order, each row giving rank, Manager, record, points for, points against, ELO with its weekly change, Form, Preseason Grade, Next 3, and the Playoffs, Bye and Title Forecasts, all rows one height.

**Rationale:** The owner liked the merged table (round 5); one row height and the wrapped "Preseason Grade" header follow the round 5 notes.
**Traces to:** 1.6; 1.1.7; 4.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_standings`

#### Scenario: tg1212 after week 11
- **WHEN** tg1212 is 6-5 with 990.0 points for, 1008.8 against, ELO 966 after an 8-point drop, graded C, and a 55% Playoff Forecast
- **THEN** tg1212's row reads 7, 6-5, 990.0, 1008.8, 966 −8, the C grade, three opponents and 55% under Playoffs

### Requirement: 1.6.2.1 Playoff cut
Standings SHALL draw a dashed line between the last playoff place and the first place below it.

**Rationale:** Board R5-Season; the same cut as the movement chart (9.9.8).
**Traces to:** 1.6.2
**Verified by:** Test: `tests/layout/test_next_season.py::test_standings`

#### Scenario: Six playoff places
- **WHEN** the league sends six teams to the playoffs
- **THEN** the dashed line sits between the sixth and seventh rows

### Requirement: 1.6.2.2 Form
Form SHALL show a Manager's last five regular-season results, newest first, as W, L or T squares, blue for a win and red for a loss, and as many squares as weeks played when fewer than five.

**Rationale:** Board R5-Season and R5-SeasonStates, "Early season".
**Traces to:** 1.6.2; 9.9.4
**Verified by:** Test: `tests/layout/test_next_season.py::test_form`

#### Scenario: Week 3
- **WHEN** three weeks are final and a Manager won weeks 1 and 3 and lost week 2
- **THEN** their Form reads W, L, W

### Requirement: 1.6.2.3 Next 3
Next 3 SHALL name a Manager's next three regular-season opponents, each shaded by the opponent's projected weekly rank that week: red for ranks 1 to 4, grey for 5 to 8, blue for 9 to 12.

**Rationale:** Board R5-Season; the same weekly rank as the Strength of Schedule export, so the two agree.
**Traces to:** 1.6.2; 4.10.3
**Verified by:** Test: `tests/layout/test_next_season.py::test_next_three`

#### Scenario: tg1212
- **WHEN** tg1212's next opponents are CheefWiggum (projected 8th that week), khar432 (2nd) and gonzas (11th)
- **THEN** Next 3 shows CheefWiggum grey, khar432 red and gonzas blue

### Requirement: 1.6.3 Preseason to now
Season SHALL draw the movement chart from each Manager's Playoff Forecast in the season's preseason Forecast to the latest one, with the Preseason Grade beside each name, in standings order.

**Rationale:** The signature movement chart (owner, round 3), as drawn on R5-Season; standings order lines it up with the table above (owner 2026-11-29).
**Traces to:** 1.6; 1.5; 9.9.8
**Verified by:** Test: `tests/layout/test_next_season.py::test_preseason_to_now`

#### Scenario: zagaplooza
- **WHEN** zagaplooza was graded D with a 15% Playoff Forecast in the preseason Forecast, is at 100% after week 11 and second in the standings
- **THEN** the second row is zagaplooza with a D, a faint dot at 15%, a solid dot at 100% and "+85"

### Requirement: 1.6.3.1 Biggest climb
Under Preseason to now, Season SHALL show one sentence naming the Manager with the largest climb since the preseason, their grade, their preseason Playoff Forecast and their latest one, and no sentence when no Manager climbed 10 points or more.

**Rationale:** The curated note the owner liked (round 1, direction B), kept as a story rather than a caption.
**Traces to:** 1.6.3
**Verified by:** Test: `tests/layout/test_next_season.py::test_preseason_to_now`

#### Scenario: zagaplooza
- **WHEN** zagaplooza's 85-point climb is the largest
- **THEN** the sentence reads "zagaplooza was graded D in August, with a 15% Playoff Forecast. They are at 100% now."

### Requirement: 1.6.4 Strength of Schedule
Season SHALL show, for each Manager, bars for the average weekly rank of the opponents already played and of those still to play, and the season figure, ordered toughest first, with a link to the shown season's Strength of Schedule page (1.6.4.1).

**Rationale:** Board R5-Season; the full tab moves from the classic site to its own `/next/` page before the cutover (owner 2026-12-12).
**Traces to:** 1.6; 4.10.2.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_strength_of_schedule`

#### Scenario: CheefWiggum
- **WHEN** CheefWiggum's opponents averaged weekly rank 4.91 so far, 4.67 still to play and 4.86 for the season, the lowest season figure
- **THEN** CheefWiggum is first, with bars marked 4.9 and 4.7, the season figure 4.9, and the link opens `schedule.html?league=dynasty&season=2026`

### Requirement: 1.6.5 Where each Manager finishes
Season SHALL show each Manager's seed shares from seed 12 up to seed 1, then the Playoffs, Bye, Semis, Final and Title Forecasts, on the probability scale, with a mark at the playoff cut.

**Rationale:** The seed table reads 12 up to 1 (owner, round 2); the bottom places are already the seed 11 and 12 columns, so no #1 Pick or Avoid Loser's Bye column (owner 2026-11-29).
**Traces to:** 1.6; 1.1.9
**Verified by:** Test: `tests/layout/test_next_season.py::test_seed_table`

#### Scenario: Dynasty
- **WHEN** Gixxersean1 takes seed 1 in 95% of runs
- **THEN** the Seed 1 cell of their row reads 95, and the last column is Title

### Requirement: 1.6.5.1 Toilet bowl title
In a toilet-bowl league, the seed table SHALL begin with a TB Title column, left of seed 12, giving each Manager's share of runs in which they win the toilet bowl.

**Rationale:** Redraft's losers bracket is a toilet bowl; its "title" is the one Forecast the seed columns do not show (owner 2026-11-29).
**Traces to:** 1.6.5; 1.1.9.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_seed_table`

#### Scenario: Redraft
- **WHEN** the redraft Season page is open
- **THEN** the first column after the Managers is headed "TB Title", and the dynasty page has no such column

### Requirement: 1.6.6 Week by week
Season SHALL show each Manager's points in every played regular-season week, shaded from the week's most points in blue to the fewest in red, with a filled dot for a win and a ring for a loss, and that week's opponent in a dashed cell for each week still to play.

**Rationale:** The heat table the owner liked (round 2), extended to week 14 on R5-Season.
**Traces to:** 1.6; 4.10.2
**Verified by:** Test: `tests/layout/test_next_season.py::test_week_by_week`

#### Scenario: After week 11
- **WHEN** 11 of 14 regular weeks are final
- **THEN** each row has 11 shaded cells with a dot or ring and 3 dashed cells naming the opponents of weeks 12 to 14

### Requirement: 1.6.7 Draft and Preseason cards
Season SHALL end with a card for the shown season's draft, opening that draft on History's Drafts tab, and a card for its preseason grades, opening that season on the Preseason Grades page (1.6.7.1).

**Rationale:** Every draft has its `/next/` home on History (owner 2026-11-30); the preseason grades get theirs before the cutover (owner 2026-12-12).
**Traces to:** 1.6; 4.11; 1.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_detail_cards`

#### Scenario: 2026
- **WHEN** the dynasty Season page shows 2026
- **THEN** "2026 Draft" opens `history.html?league=dynasty&tab=drafts&draft=2026` and "2026 Preseason Grades" opens `preseason.html?league=dynasty&season=2026`

### Requirement: 1.6.8 Before the draft
Between the final of one season and the next season's draft, Season SHALL show the finished season's final table and lead with the Draft card.

**Rationale:** R5-SeasonStates, "Before the draft".
**Traces to:** 1.6
**Verified by:** Test: `tests/layout/test_next_season.py::test_before_the_draft`

#### Scenario: June
- **WHEN** the 2026 final is played and the 2027 draft has not happened
- **THEN** Season shows the 2026 final places with the Draft card first

### Requirement: 1.6.9 After the draft, before week 1
After the draft and before week 1 kicks off, Season SHALL list the Managers with empty records in Preseason Grade order, leave out Form and the played bars, and draw Preseason to now with only the preseason dots.

**Rationale:** R5-SeasonStates, "After the draft, before week 1".
**Traces to:** 1.6; 1.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_preseason_state`

#### Scenario: August
- **WHEN** the preseason Forecast exists and no week 1 game has kicked off
- **THEN** every record reads 0-0, the A+ Managers come first, and the movement chart has one dot per Manager

### Requirement: 1.6.10 Seeds locked
After the last regular-season week is final, Standings SHALL mark each playoff seed with a lock and show each playoff team's first playoff opponent, or Bye, in place of Next 3.

**Rationale:** R5-SeasonStates, "Seeds locked".
**Traces to:** 1.6; 1.6.2
**Verified by:** Test: `tests/layout/test_next_season.py::test_seeds_locked`

#### Scenario: After week 14
- **WHEN** week 14 is final and seeds 1 and 2 have byes
- **THEN** rows 1 to 6 carry the lock mark, rows 1 and 2 read Bye, and rows 3 to 6 name their week 15 opponents

### Requirement: 1.6.11 Playoffs
In a playoff week, Season SHALL show the playoff bracket under Standings, drawn as on the Week page, and show only the Semis, Final and Title Forecast columns.

**Rationale:** R5-SeasonStates, "Playoffs".
**Traces to:** 1.6; 2.12.6.1
**Verified by:** Test: `tests/layout/test_next_season.py::test_playoffs`

#### Scenario: Week 16
- **WHEN** week 16 is under way
- **THEN** the championship bracket sits under Standings and the Forecast columns read Semis, Final and Title

### Requirement: 1.6.12 Season complete
After the championship final, Season SHALL keep Standings in final regular-season order and, in place of the Forecast sections, show a summary with the champion's card, the final bracket and the season's records.

**Rationale:** R5-SeasonStates, "Season complete"; the table stays the regular season's, with the finishes marked on it (owner 2026-11-29).
**Traces to:** 1.6; 4.8
**Verified by:** Test: `tests/layout/test_next_season.py::test_season_complete`

#### Scenario: 2025
- **WHEN** the dynasty Season page shows 2025
- **THEN** Final Standings follow the 2025 regular-season order, and the summary shows the champion's card naming corygraham12, The Kuppets, 8-6, then the final bracket, then the 2025 records

### Requirement: 1.6.12.1 Final places
In a completed season, Final Standings SHALL mark the champion's row in gold, the runner-up's in silver, the 3rd place winner's in bronze and, in a toilet-bowl league, the toilet bowl winner's row.

**Rationale:** Gold, silver and bronze mark 1st, 2nd and 3rd (colour roles, board F-Decisions); the toilet bowl winner is the league's other result (owner 2026-11-29).
**Traces to:** 1.6.12; 9.9.4
**Verified by:** Test: `tests/layout/test_next_season.py::test_season_complete`

#### Scenario: Redraft 2024
- **WHEN** NickLove17 won 2024, jrizzo15 was runner-up, kjern17 won the 3rd place game and TateFM won the toilet bowl
- **THEN** those four rows carry the Champion, Runner-up, 3rd Place and Toilet Bowl marks in their regular-season places

### Requirement: 1.6.12.2 Final bracket for every season
For every completed season, the season summary SHALL draw the final championship bracket, and the consolation bracket or toilet bowl, from that season's stored bracket.

**Rationale:** Brackets are stored for every season, so past seasons get theirs too (owner 2026-11-29).
**Traces to:** 1.6.12; 4.10.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_bracket`

#### Scenario: 2024
- **WHEN** the dynasty Season page shows 2024
- **THEN** the summary shows the 2024 championship bracket with seeds, scores and the champion in gold, and the consolation bracket below it

### Requirement: 1.6.12.3 Season records
The season summary SHALL list, under any league records the season set, the season's best entry in each weekly team record and the best Player game overall and at each position the lineup starts, each tagged League record or Season best.

**Rationale:** The in-season team and Player records the site tracks, as in the recap awards (owner 2026-11-29).
**Traces to:** 1.6.12; 4.8.7
**Verified by:** Test: `tests/layout/test_next_season.py::test_season_records`

#### Scenario: Redraft 2024
- **WHEN** the redraft Season page shows 2024
- **THEN** "2024 Season Records" lists the eight team records, such as "Highest Team Score: jrizzo15, 171.7, week 6", then the best Player game and the best QB, RB, WR, TE, K and DEF games, with Ja'Marr Chase's 49.9 tagged League record

### Requirement: 1.6.13 Seasons without weekly Forecasts
For a season with no stored weekly Forecasts, Season SHALL leave out Preseason to now, the seed table and the Forecast columns.

**Rationale:** R5-SeasonStates, "Past seasons": hide rather than show empty. Weekly Forecasts start in 2026.
**Traces to:** 1.6; 1.2
**Verified by:** Test: `tests/layout/test_next_season.py::test_past_season`

#### Scenario: 2023
- **WHEN** the dynasty Season page shows 2023
- **THEN** it shows Standings without Playoffs, Bye and Title, Strength of Schedule, Week by Week, the season summary and the two cards, and no Preseason to Now or seed table

### Requirement: 1.6.14 Former Managers
In past seasons, a Manager no longer in the league SHALL appear in the grey former colour, the name linking to their club page.

**Rationale:** R5-SeasonStates, "Former Managers". Owner decision 2026-12-08: a former Manager has a club page, which replaces the History card.
**Traces to:** 1.6; 9.9.5; 4.16
**Verified by:** Test: `tests/layout/test_next_season.py::test_former_managers`

#### Scenario: A former Manager
- **WHEN** the dynasty Season page shows 2022, when KoPe17 was in the league
- **THEN** KoPe17's tick is the former grey and the name links to KoPe17's club page

### Requirement: 1.6.15 Layout by width
Season SHALL place Preseason to now beside Strength of Schedule at 1000 px and wider, and every section in one column below 700 px in board order, with no table scrolling sideways.

**Rationale:** Desktop board R5-Season; phone option S2 (owner 2026-11-29).
**Traces to:** 1.6; 9.9
**Verified by:** Test: `tests/layout/test_next_season.py::test_layout_by_width`

#### Scenario: Phone
- **WHEN** a visitor at 360 px opens Season
- **THEN** the sections follow each other in one column and no table or page scrolls sideways

### Requirement: 1.6.15.1 Phone standings
Below 700 px, each Standings row SHALL show rank, Manager, record, Form and the Playoffs Forecast, and open on a tap to show the row's other columns.

**Rationale:** Phone option S2.
**Traces to:** 1.6.15; 1.6.2
**Verified by:** Test: `tests/layout/test_next_season.py::test_phone_standings`

#### Scenario: Opening tg1212
- **WHEN** a visitor at 390 px taps tg1212's row
- **THEN** the row opens to show 990.0, 1008.8, ELO 966 −8, the C grade, Bye, Title and the next three opponents, and reports itself expanded

### Requirement: 1.6.15.2 Phone heat strips
Below 700 px, the seed table and week by week SHALL draw their cells without printed numbers and, when a Manager's name is tapped, list that Manager's numbers for the table under the row.

**Rationale:** Phone option S2; the row is the tap target since single cells are narrower than 48 px (owner 2026-11-29).
**Traces to:** 1.6.15; 1.6.6; 9.4.5
**Verified by:** Test: `tests/layout/test_next_season.py::test_phone_heat_strips`

#### Scenario: Gixxersean1's weeks
- **WHEN** a visitor at 390 px taps Gixxersean1 in Week by Week
- **THEN** a list opens under the row with each week's points, result and opponent, such as "Week 3: 182.1, won v khar432", and the name reports itself expanded

### Requirement: 1.6.16 Season live updates
When the update check brings newer data, Season SHALL redraw with it within 2 seconds, keeping the scroll position, the chosen season and any opened row.

**Rationale:** Same behaviour as Home and Week (2.14.11, 2.12.4).
**Traces to:** 1.6; 5.3
**Verified by:** Test: `tests/layout/test_next_season.py::test_live_bundle_redraws_in_place`

#### Scenario: A new Forecast
- **WHEN** a refreshed league file raises tg1212's Playoff Forecast to 58%
- **THEN** within 2 seconds the Playoffs cell reads 58% and the page stays where it was scrolled

### Requirement: 1.6.4.1 Strength of Schedule page
The page `/next/schedule.html` SHALL show the shown league's strength of schedule for one season in a Weekly Ranks view and a Schedule Swap view, switched by a two-button control.

**Rationale:** Board R18-ScheduleStrength (owner 2026-12-12); it replaces the classic League tab before the cutover.
**Traces to:** 1.6.4; 4.10
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_page_and_views`

#### Scenario: Switch to Schedule Swap
- **WHEN** a visitor opens `schedule.html?league=dynasty&season=2026` and presses Schedule Swap
- **THEN** the Schedule Swap table replaces the Weekly Ranks table and the Schedule Swap button is marked pressed

### Requirement: 1.6.4.1.1 Schedule seasons
The Strength of Schedule page SHALL offer every stored season of the league as a link, the current season shown on opening.

**Traces to:** 1.6.4.1
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_season_links`

#### Scenario: Dynasty
- **WHEN** a visitor opens the dynasty Strength of Schedule page with no season named
- **THEN** links for 2022 to 2026 show, with 2026 marked as the shown season

### Requirement: 1.6.4.1.2 Schedule season and view in the address
The Strength of Schedule page address SHALL name the shown season and view, so that opening the address shows them.

**Traces to:** 1.6.4.1
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_address_names_season_and_view`

#### Scenario: A shared link
- **WHEN** a visitor opens `schedule.html?league=dynasty&season=2024&view=swap`
- **THEN** the 2024 Schedule Swap table shows

### Requirement: 1.6.4.1.3 Weekly Ranks table
The Weekly Ranks table SHALL have one row per Manager in Weekly Ranks order, giving the Manager's record, their rank as "1st Hardest" and the like, their Season and Played mean opponent ranks, and one cell per regular-season week.

**Traces to:** 1.6.4.1; 4.10.2.1; 4.10.2.2
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_weekly_ranks_table`

#### Scenario: 2026 through week 13
- **WHEN** the dynasty 2026 Weekly Ranks table shows with 13 weeks played
- **THEN** CheefWiggum's row is first, reads "1st Hardest", 1–12, Season 5.07 and Played 4.92, and has 14 week cells

### Requirement: 1.6.4.1.3.1 Week cell
Each week cell SHALL show the opponent's rank by points that week, with the opponent's name and points on hover and keyboard focus.

**Rationale:** Owner 2026-12-12: points, rank and the opponent's dot in one cell were too busy.
**Traces to:** 1.6.4.1.3
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_week_cell`

#### Scenario: CheefWiggum, week 1
- **WHEN** a visitor points at CheefWiggum's week 1 cell
- **THEN** the cell reads 2 and its tip names Tim and 140.0 points

### Requirement: 1.6.4.1.3.2 Week cell colours
Each played week's cell SHALL be filled by the opponent's weekly rank in four equal groups of the league's teams, from the Season page week table's deepest blue for the top scorers to its deepest red for the lowest.

**Rationale:** Owner 2026-12-12: match the Season table, where blue means the most points.
**Traces to:** 1.6.4.1.3; 9.9
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_week_cell_colours`

#### Scenario: A rank-2 opponent
- **WHEN** a dynasty week cell holds rank 2 of 12
- **THEN** it has the deepest blue fill, and a rank-11 cell has the deepest red

### Requirement: 1.6.4.1.3.3 Forecast weeks on Weekly Ranks
Each upcoming week's cell SHALL have no fill and a dashed edge, under a week heading marked "Forecast".

**Traces to:** 1.6.4.1.3; 4.10.3
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_forecast_weeks`

#### Scenario: Week 14
- **WHEN** the 2026 table shows before week 14 is played
- **THEN** every week 14 cell is unfilled with a dashed edge, and its heading reads 14 over "Forecast"

### Requirement: 1.6.4.1.4 Schedule Swap table
The Schedule Swap table SHALL have one row and one schedule column per Manager, both in Schedule Swap order, giving each row's rank as "1st Hardest" and the like, wins under each schedule to one decimal with the row's own schedule ringed in gold, and Own, Average and Index columns.

**Rationale:** Owner 2026-12-12: no Range column.
**Traces to:** 1.6.4.1; 4.10.4.3; 4.10.4.4
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_schedule_swap_table`

#### Scenario: CheefWiggum in 2026
- **WHEN** the 2026 Schedule Swap table shows
- **THEN** CheefWiggum's row is first, its own-schedule cell reads 1.4 in a gold ring, and its Own, Average and Index read 1.4, 3.8 and +2.4

### Requirement: 1.6.4.1.4.1 Schedule Swap colours
Each swap cell other than the row's own SHALL be filled blue when its wins exceed the row's own-schedule wins by more than 0.25 and red when they fall short by more than 0.25, deeper at 1 and at 2 wins apart, and left unfilled otherwise.

**Traces to:** 1.6.4.1.4
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_schedule_swap_colours`

#### Scenario: Two cells of one row
- **WHEN** a row's own-schedule wins are 6.6 and two of its cells read 9.4 and 6.7
- **THEN** the 9.4 cell has the deepest blue and the 6.7 cell is unfilled

### Requirement: 1.6.4.1.5 Sortable schedule columns
The Rank, Season and Played headers of Weekly Ranks and the Rank, Own, Average and Index headers of Schedule Swap SHALL sort their table when pressed.

**Traces to:** 1.6.4.1; 1.6.4.1.3; 1.6.4.1.4
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_sortable_columns`

#### Scenario: Sort by Played
- **WHEN** a visitor presses Played on the 2026 Weekly Ranks table
- **THEN** the rows order by Played mean, lowest first, and the header shows the sort direction

### Requirement: 1.6.4.1.6 Schedule measures explained
Each view SHALL say above its table what its cells hold and which end is the hardest schedule.

**Traces to:** 1.6.4.1; 8
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_measures_explained`

#### Scenario: Schedule Swap
- **WHEN** the Schedule Swap view shows
- **THEN** the text above the table says each row is that Manager's weekly scores against every schedule and that the highest Index is the hardest schedule

### Requirement: 1.6.4.1.7 Pinned Manager column below 700 px
Below 700 px each Strength of Schedule table SHALL scroll sideways inside its box, with the Manager column pinned at its left edge and each name on one line.

**Traces to:** 1.6.4.1; 9.2.1
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_manager_column_pinned_on_phones`

#### Scenario: 390 px
- **WHEN** a visitor scrolls the Weekly Ranks table sideways at 390 px
- **THEN** the Manager names stay in view, "CheefWiggum" on one line, and the page itself does not scroll sideways

### Requirement: 1.6.4.1.7.1 Summary columns first below 700 px
Below 700 px the only columns between the Manager column and the cells SHALL be the rank and the Season mean (Weekly Ranks) or the rank and Index (Schedule Swap).

**Rationale:** The ranking then reads without scrolling.
**Traces to:** 1.6.4.1.7
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_summary_columns_first_on_phones`

#### Scenario: Schedule Swap at 390 px
- **WHEN** the Schedule Swap table shows at 390 px
- **THEN** its columns read Manager, Rank, Index, then the schedule columns

### Requirement: 1.6.4.1.8 Manager names on the schedule page
Each Manager name on the Strength of Schedule page SHALL be written in that Manager's text tone (9.9.5.3), with no colour dot.

**Rationale:** Owner 2026-12-12: write the names in their colours instead of adding dots.
**Traces to:** 1.6.4.1; 9.9.5.3
**Verified by:** Test: `tests/layout/test_next_schedule.py::test_names_in_manager_colours`

#### Scenario: Schedule Swap headers
- **WHEN** the Schedule Swap table shows
- **THEN** each row's Manager name and each schedule column's name is in that Manager's text tone, and the table holds no colour dots

### Requirement: 1.6.7.1 Preseason Grades page
The page `/next/preseason.html` SHALL show one season's preseason Forecast for the shown league as a table with one row per team.

**Rationale:** Board R17-PreseasonGrades (owner 2026-12-12); it replaces the classic League tab before the cutover.
**Traces to:** 1.6.7; 1.5
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_page_shows_a_season`

#### Scenario: Dynasty 2025
- **WHEN** a visitor opens `preseason.html?league=dynasty&season=2025`
- **THEN** the heading reads "2025 Preseason Grades" over a table of 12 teams

### Requirement: 1.6.7.1.1 Preseason seasons
The Preseason Grades page SHALL offer every season with a preseason Forecast as a link, the latest shown on opening.

**Traces to:** 1.6.7.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_season_links`

#### Scenario: Dynasty
- **WHEN** a visitor opens the dynasty Preseason Grades page with no season named
- **THEN** links for 2022 to 2026 show, with 2026 marked as the shown season

### Requirement: 1.6.7.1.2 Preseason season in the address
The Preseason Grades page address SHALL name the shown season, so that opening the address shows it.

**Traces to:** 1.6.7.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_address_names_the_season`

#### Scenario: Pick 2023
- **WHEN** a visitor picks 2023
- **THEN** the address reads `season=2023` and reopening it shows 2023

### Requirement: 1.6.7.1.3 Preseason table
The preseason table SHALL have the columns Grade, Manager, Title, Playoffs, Last Place, Forecast Record, Points a Week, Wins Saved and Finish, ordered by title share, highest first, on opening.

**Rationale:** Owner 2026-12-12: sorted by title share.
**Traces to:** 1.6.7.1; 1.5.4
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_table_columns_and_order`

#### Scenario: Dynasty 2025
- **WHEN** the 2025 table opens
- **THEN** Sean (35%) is first and Cory (25%) second

### Requirement: 1.6.7.1.3.1 Preseason share bars
Each Title, Playoffs and Last Place cell SHALL show its share as a percentage and as a bar whose length is the share of the bar's full width.

**Traces to:** 1.6.7.1.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_share_bars`

#### Scenario: Sean's playoffs
- **WHEN** Sean's 2025 Playoffs cell shows 96%
- **THEN** its bar fills 96% (+/-2) of its track

### Requirement: 1.6.7.1.3.2 Sortable preseason table
Each column header of the preseason table SHALL sort the table when pressed.

**Traces to:** 1.6.7.1.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_table_sorting`

#### Scenario: Sort by Finish
- **WHEN** a visitor presses Finish on the 2025 table
- **THEN** Cory (1st) is first and Z28kid86 (2nd) second

### Requirement: 1.6.7.1.3.3 Draft Strength column on the page
For a redraft season the preseason table SHALL add a Draft Strength column after Points a Week, giving each team's draft strength rank as an ordinal.

**Rationale:** Owner 2026-12-12: the column stays, without the classic note under the table.
**Traces to:** 1.6.7.1.3; 1.5.6.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_draft_strength_column`

#### Scenario: Redraft and dynasty
- **WHEN** the redraft 2025 table and the dynasty 2025 table show
- **THEN** the redraft table has a Draft Strength column of ordinals and the dynasty table has none

### Requirement: 1.6.7.1.3.4 Finish
The Finish column SHALL give each team's final place as an ordinal, marked gold, silver and bronze for 1st to 3rd, and stay blank for a season not yet finished.

**Traces to:** 1.6.7.1.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_finish_column`

#### Scenario: 2025 and 2026
- **WHEN** the 2025 table and the 2026 table show
- **THEN** Cory's 2025 finish reads 1st in gold and every 2026 finish is blank

### Requirement: 1.6.7.1.4 Grade explained on the grade
Each grade on the page SHALL show, on hover, keyboard focus or tap, the band its letter stands for.

**Rationale:** Owner 2026-12-12: no key under the table; a grade explains itself.
**Traces to:** 1.6.7.1; 1.5.5
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_grade_explained`

#### Scenario: Cory's A
- **WHEN** a visitor points at Cory's 2025 grade A
- **THEN** a tip reads that A is a Title Contender, a title share of 15% or more

### Requirement: 1.6.7.1.5 Season not yet finished
For a season not yet finished the page SHALL say that Finish fills in when the season ends, with a link to the Season page.

**Traces to:** 1.6.7.1; 1.6.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_season_in_progress`

#### Scenario: 2026
- **WHEN** the 2026 page shows during week 14
- **THEN** the text under the heading says Finish fills in when the season ends and links to the 2026 Season page

### Requirement: 1.6.7.1.6 Preseason list below 700 px
Below 700 px the page SHALL show each team as a list row with its grade, Manager and finish, then its title and playoffs shares, Forecast record and points a week, ordered by a Sort control.

**Traces to:** 1.6.7.1; 1.6.7.1.3; 9.2.1
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_phone_list`

#### Scenario: 390 px
- **WHEN** the 2025 page shows at 390 px
- **THEN** 12 list rows show, Sean's first with A+, 3rd, Title 35% and Playoffs 96%, and the Sort control is at least 48 px tall

### Requirement: 1.6.7.1.7 Manager names on the preseason page
Each Manager name on the Preseason Grades page SHALL be written in that Manager's text tone (9.9.5.3), with no colour dot.

**Rationale:** Owner 2026-12-12: write the names in their colours instead of adding dots.
**Traces to:** 1.6.7.1; 9.9.5.3
**Verified by:** Test: `tests/layout/test_next_preseason.py::test_names_in_manager_colours`

#### Scenario: Sean
- **WHEN** the 2025 table shows
- **THEN** Sean's name is in his text tone and the table holds no colour dots
