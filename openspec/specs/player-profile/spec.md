# player-profile Specification

## Purpose

The Player profile at `/next/player.html`: one page that draws any Player of the shown league from his own data file. It holds the top bar, the Profile tab's six cards (Personal Details, Fantasy Ratings, Summary, Percentile Rankings, Status and Health, Stats), the Game Log, League Journey, Against Managers and Compare tabs, the build export the page reads, and the rules for ratings, percentiles, health, In a Sentence, the journey and the record against Managers (canvas boards R11-PlayerProfile, R13-ProfileTabs and PH-Players).

## Requirements

### Requirement: 3.9 Player profile page
The page `/next/player.html` SHALL show one Player of the shown league, named by `id=` in the address, under a top bar with the tabs Profile, Game Log, League Journey, Against Managers and Compare, each a link.

**Rationale:** Owner decisions 2026-12-01 and 2026-12-07: every Player gets a profile drawn from a small data file; next-players-c opens the last three tabs.
**Traces to:** 3; 9.9.6
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_page`

#### Scenario: A running back
- **WHEN** a visitor opens `/next/player.html?league=dynasty&id=9221`
- **THEN** the page shows Jahmyr Gibbs with the Profile tab open and the six cards drawn

#### Scenario: Five tabs open
- **WHEN** the profile is shown
- **THEN** the tab row reads Profile, Game Log, League Journey, Against Managers and Compare, and picking each one shows that tab

### Requirement: 3.9.1 Profile state in the address
The Player, the open tab, the picked season, the Game Log's week filter, the Against Managers sort and the compared Players SHALL be kept in the address as `id=`, `tab=` (`profile`, `log`, `journey`, `against` or `compare`), `season=`, `weeks=`, `sort=` and `vs=`.

**Rationale:** A link or a reload returns to the same place, as on the Players page (3.8.1).
**Traces to:** 3.9
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_address`

#### Scenario: Game Log of an earlier season
- **WHEN** a visitor opens the Game Log and picks 2024
- **THEN** the address holds `tab=log` and `season=2024`, and reloading shows the 2024 Game Log

#### Scenario: A comparison
- **WHEN** a visitor opens Compare on a running back and picks a wide receiver in the right slot
- **THEN** the address holds `tab=compare` and `vs=` with the wide receiver's id in the second place, and reloading shows him in the right slot

### Requirement: 3.9.1.1 Unknown Player
When the address names no Player, or one with no profile file in the shown league, the page SHALL show a message saying so with a link to the Players page.

**Rationale:** A Player can have a profile in one league and none in the other; a stale link is told so.
**Traces to:** 3.9.1
**Verified by:** Test: `tests/layout/test_next_player.py::test_unknown_player`

#### Scenario: No such Player
- **WHEN** a visitor opens `/next/player.html?league=dynasty&id=nobody`
- **THEN** the page shows the message and the link, and no empty cards

### Requirement: 3.9.2 Top bar
The top bar SHALL show the Player's full name, position, NFL team, age, height, weight, season of experience, his Manager and Team Name or "Free agent", and this week's health status and lineup slot.

**Rationale:** Board R11-PlayerProfile: who he is and where he stands this week, before any card.
**Traces to:** 3.9; 6.8; 9.8
**Verified by:** Test: `tests/layout/test_next_player.py::test_top_bar`

#### Scenario: Rostered and healthy
- **WHEN** the dynasty profile of a Player on a roster with no injury status is shown
- **THEN** the top bar names his Manager and Team Name and reads "Healthy" with his lineup slot of the latest week

### Requirement: 3.9.2.1 Photo
The top bar SHALL show the Player's photo from Sleeper's image server, a defence's team logo in its place, and a drawn placeholder of the same size when the image does not load.

**Rationale:** Owner decision 2026-12-02: Sleeper photos and team logos are approved. A retired Player's photo may be gone.
**Traces to:** 3.9.2
**Verified by:** Test: `tests/layout/test_next_player.py::test_photo_fallback`

#### Scenario: Image blocked
- **WHEN** the image request fails
- **THEN** the placeholder is drawn in the photo's box and no text moves

### Requirement: 3.9.2.2 Honour medals
The top bar SHALL show one medal for each of the Player's honours in the shown league, each with its season and name as its accessible name.

**Rationale:** Board R11-PlayerProfile: honours are seen at a glance; the Summary card lists them in words.
**Traces to:** 3.9.2; 3.7
**Verified by:** Test: `tests/layout/test_next_player.py::test_medals`

#### Scenario: Two titles and a First Team
- **WHEN** a Player's file holds three honours
- **THEN** three medals are drawn, each named by its season and honour

### Requirement: 3.9.2.3 Find a Player
The top bar SHALL hold a search box that lists the shown league's Players whose names contain the typed text, each opening that Player's profile.

**Rationale:** Board R11-PlayerProfile: moving from one profile to another without going back to the hub.
**Traces to:** 3.9.2
**Verified by:** Test: `tests/layout/test_next_player.py::test_find_a_player`

#### Scenario: Typed name
- **WHEN** a visitor types "burrow"
- **THEN** Joe Burrow is listed, and picking him opens his profile

### Requirement: 3.9.3 Personal Details card
The Profile tab SHALL show a Personal Details card with the Player's age, date of birth, college, height and weight, NFL team, position, experience, Manager, Team Name, how he was acquired, the season he joined the roster and his club standing.

**Rationale:** Board R11-PlayerProfile, first card, after the baseball game's Personal Details.
**Traces to:** 3.9; 6.8
**Verified by:** Test: `tests/layout/test_next_player.py::test_personal_details`

#### Scenario: Drafted Player
- **WHEN** the dynasty profile of a Player drafted by his Manager is shown
- **THEN** Acquired reads the draft season and pick, and On This Roster reads the first season

### Requirement: 3.9.3.1 Detail not stored
A Personal Details row whose value the data does not hold SHALL show a dash.

**Rationale:** A defence has no birth date or college; a free agent has no Manager. An empty row would read as a fault.
**Traces to:** 3.9.3
**Verified by:** Test: `tests/layout/test_next_player.py::test_detail_not_stored`

#### Scenario: A defence
- **WHEN** a defence's profile is shown
- **THEN** Age, Date of Birth, College and Height and Weight each show a dash

### Requirement: 3.9.4 Fantasy Ratings card
For the picked season, the Profile tab SHALL show Fantasy Ratings in three groups, Scoring (points per game, floor, ceiling, consistency), Value (WAR, win probability added) and Availability (weeks played), each row with its value, a bar at its percentile and its tier.

**Rationale:** Board R11-PlayerProfile: ratings in this league's scoring, against his position.
**Traces to:** 3.9; 3.9.11.1
**Verified by:** Test: `tests/layout/test_next_player.py::test_fantasy_ratings`

#### Scenario: Seven rows
- **WHEN** the dynasty profile of a running back with 11 weeks played in 2026 is shown
- **THEN** the card has seven rows in three groups, each with the value and percentile in his file

### Requirement: 3.9.4.1 Tier in words
Each Fantasy Ratings row SHALL name its tier in words: Elite at the 90th percentile and above, Strong from the 70th, Average from the 40th, Weak from the 15th, and Poor below the 15th.

**Rationale:** Owner decision 2026-12-02 (the tags and their limits). Words, so that the tier does not rest on colour alone (WCAG 1.4.1).
**Traces to:** 3.9.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_rating_tiers`

#### Scenario: Limits
- **WHEN** rows hold the percentiles 90, 89.9, 70, 40, 15 and 14.9
- **THEN** they read Elite, Strong, Strong, Average, Weak and Poor

### Requirement: 3.9.4.2 Too few weeks for a percentile
For a season in which the Player has fewer than 6 weeks played, the Fantasy Ratings card SHALL show his values without bars or tiers, and a line saying a percentile needs 6 weeks played.

**Rationale:** A percentile from two games ranks luck. The values are still his.
**Traces to:** 3.9.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_ratings_too_few_weeks`

#### Scenario: Three weeks played
- **WHEN** a Player with three weeks played in the picked season is shown
- **THEN** the rows show his values, no bar and no tier, and the line is shown

### Requirement: 3.9.4.3 Season without win probability added
For a season with no stored win probability added, the Fantasy Ratings card SHALL leave the win probability added row out.

**Rationale:** Win probability added is stored from 2026 (3.8.5.5). A row of dashes for every earlier season adds nothing.
**Traces to:** 3.9.4; 3.8.5.5
**Verified by:** Test: `tests/layout/test_next_player.py::test_ratings_without_wpa`

#### Scenario: 2024
- **WHEN** the picked season is 2024
- **THEN** the Value group holds WAR alone

### Requirement: 3.9.4.4 Ratings explained
Each Fantasy Ratings measure SHALL carry a "?" that opens what the measure means and the group of Players the percentile is taken against.

**Rationale:** Owner rule: explanations sit behind a "?", not under the title. Floor, ceiling and consistency are this site's own measures.
**Traces to:** 3.9.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_ratings_explained`

#### Scenario: Floor
- **WHEN** a visitor opens the "?" beside Floor
- **THEN** the note says it is the score he beats in four weeks out of five

### Requirement: 3.9.5 Summary card
The Profile tab SHALL show a Summary card with the picked season's WAR, the Player's rank among all Players and at his position, his place and score in the MVP race, his career WAR in the league, his draft grade and one entry for each honour with the seasons he won it.

**Rationale:** Board R11-PlayerProfile, third card. Owner decision 2026-12-11: an honour won twice is one entry.
**Traces to:** 3.9; 3.3; 3.7
**Verified by:** Test: `tests/layout/test_next_player.py::test_summary_card`

#### Scenario: Ranks match the hub
- **WHEN** a dynasty Player's 2026 summary is shown
- **THEN** his WAR and his rank among all Players equal his row in the Players page standings sorted by WAR

#### Scenario: An honour won twice
- **WHEN** a Player's file holds Championship MVP for 2021 and 2024 and First Team for 2023
- **THEN** the card shows two entries in this order: "'21, '24 Championship MVP" and "'23 First Team"

### Requirement: 3.9.5.1 In a Sentence
The Summary card SHALL show In a Sentence: the one or two sentences in the Player's file for the picked season.

**Rationale:** Owner decision 2026-12-07: built now, written from the numbers as the weekly recap is.
**Traces to:** 3.9.5; 3.9.11.6
**Verified by:** Test: `tests/layout/test_next_player.py::test_in_a_sentence`

#### Scenario: Position leader
- **WHEN** the profile of a Player who leads his position in WAR, and not the league, is shown
- **THEN** In a Sentence says he leads every Player at that position in WAR

### Requirement: 3.9.6 Percentile Rankings card
For the picked season, the Profile tab SHALL show the Player's NFL numbers for his position, each with its value and a bar at its percentile among the Players at his position with 6 or more games.

**Rationale:** Board R11-PlayerProfile, fourth card: how he gets his points (volume, efficiency, role), apart from fantasy scoring.
**Traces to:** 3.9; 3.9.11.3
**Verified by:** Test: `tests/layout/test_next_player.py::test_percentile_rankings`

#### Scenario: Running back
- **WHEN** a running back's 2026 profile is shown
- **THEN** the card lists carries a game, rushing yards a game, yards per carry, targets a game, receiving yards a game, red zone carries a game, touchdowns, fumbles and snap share

### Requirement: 3.9.7 Status and Health card
The Profile tab SHALL show the Player's current health status, his games missed in the picked season and in all stored seasons, his weeks on injured reserve and his weeks listed Questionable, with one square a week for each stored season coloured and named by that week's state.

**Rationale:** Board R11-PlayerProfile: injury history from the stored reports.
**Traces to:** 3.9; 3.9.11.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_status_and_health`

#### Scenario: Player with injuries
- **WHEN** Joe Burrow's dynasty profile is shown
- **THEN** games missed equals the Out and injured reserve weeks in his file, and each season has one square for each week played so far

### Requirement: 3.9.7.1 Health squares named
Each health square SHALL give its season, week and state in words on hover, on tap and to a screen reader.

**Rationale:** Five states differ by colour; the state is also given in words (WCAG 1.4.1), and the card's key names each colour.
**Traces to:** 3.9.7
**Verified by:** Test: `tests/layout/test_next_player.py::test_health_squares_named`

#### Scenario: Tap
- **WHEN** a visitor taps the Week 6 square of 2025
- **THEN** a line under the grid reads the season, the week and the state

### Requirement: 3.9.8 Stats card
The Profile tab SHALL show a Stats card with a Seasons view (one row for each season and Manager: games, points per game, points, the position's stat columns, WAR and rank at the position) and a Games view (his last three games with opponent, lineup slot, points and the stat columns).

**Rationale:** Board R11-PlayerProfile: the career table beside the health card.
**Traces to:** 3.9; 3.3
**Verified by:** Test: `tests/layout/test_next_player.py::test_stats_card`

#### Scenario: Four seasons
- **WHEN** a Player with WAR records in 2023 to 2026 is shown
- **THEN** the Seasons view has four rows, newest first, and each row's WAR equals that season's WAR record

### Requirement: 3.9.8.1 A row for each Manager
Each season SHALL have one Seasons row for each Manager whose roster held the Player, and a row named "Free agent" for the games he played on no roster, each with the games and WAR of that stretch.

**Rationale:** Board R11-PlayerProfile: a row for each Manager. Owner decision 2026-12-07: every week he played is shown, free agent weeks included.
**Traces to:** 3.9.8
**Verified by:** Test: `tests/layout/test_next_player.py::test_stint_rows`

#### Scenario: Traded in October
- **WHEN** a Player traded during 2025 is shown
- **THEN** 2025 has two rows, and their WAR adds up to his 2025 WAR on rosters

#### Scenario: Picked up in Week 8
- **WHEN** a Player played seven games as a free agent in 2025 and five on a roster
- **THEN** 2025 has a Free agent row with 7 games and a Manager row with 5, and the games add up to his 2025 games

### Requirement: 3.9.8.3 Season total row
A season with two or more Seasons rows SHALL end with a further row, named "Season total", holding the season's games, starts, points per game, points, stat columns and WAR over all of them.

**Rationale:** Owner decision 2026-12-07: a Player on several rosters (or a free agent for part of the season) needs the year's sum under his rows.
**Traces to:** 3.9.8; 3.9.8.1
**Verified by:** Test: `tests/layout/test_next_player.py::test_season_total_row`

#### Scenario: Two Managers
- **WHEN** a Player has two Seasons rows in 2025
- **THEN** a third row reads "Season total" with his 2025 games and stat totals, and a season with one row has no such row

### Requirement: 3.9.8.4 Season leads marked
In the Seasons view, each value in which the Player led every Player at his position that season SHALL be shown in the better colour and in bold, with a line under the table saying what the mark means.

**Rationale:** Owner decision 2026-12-07: blue means a lead, so WAR is drawn like the other values. Bold and the line keep the mark from resting on colour alone.
**Traces to:** 3.9.8; 3.9.11.8; 9.9.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_season_leads_marked`

#### Scenario: Rushing leader
- **WHEN** a running back led every running back in rushing yards in 2025
- **THEN** his 2025 rushing yards are blue and bold, his other 2025 values are drawn as plain text, and the line under the table names the mark

### Requirement: 3.9.8.2 Stats on a phone
Below 1000 px, each Stats row SHALL show five columns (season or week, Manager or opponent, games or slot, points per game or points, WAR), with the full stat line shown when the row is tapped.

**Rationale:** Board PH-Players. Fifteen columns do not fit: measured 40 px past the card at 768 px with the longest values.
**Traces to:** 3.9.8
**Verified by:** Test: `tests/layout/test_next_player.py::test_stats_on_a_phone`

#### Scenario: Tap a season
- **WHEN** the card is shown at 390 px and a visitor taps the 2025 row
- **THEN** the 2025 stat line opens under the row and the page does not scroll sideways

### Requirement: 3.9.9 Game Log tab
For the picked season, the Game Log tab SHALL list every scored week with the week, NFL opponent, the Player's lineup slot or roster state, points, his rank at his position that week, his stat line, and his win probability added where stored.

**Rationale:** Owner decisions 2026-12-07: the Game Log is in this change, with the week's rank at the position (RB1, WR25).
**Traces to:** 3.9; 3.9.11.5
**Verified by:** Test: `tests/layout/test_next_player.py::test_game_log`

#### Scenario: 2026
- **WHEN** a dynasty Player's 2026 Game Log is shown
- **THEN** it has one row for each scored week, and each played week's points equal his weekly score in the WAR record

### Requirement: 3.9.9.1 Week not played
A Game Log row for a week the Player did not play SHALL show why (out, injured reserve, or bye or did not play) in place of a stat line.

**Rationale:** A blank row reads as missing data; the health record already holds the reason.
**Traces to:** 3.9.9; 3.9.11.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_game_log_week_not_played`

#### Scenario: Injured reserve
- **WHEN** the Player was on injured reserve in Week 6
- **THEN** the Week 6 row reads "Injured reserve" and holds no numbers

#### Scenario: Bye week
- **WHEN** the Player's NFL team had no game in Week 9
- **THEN** the Week 9 row reads "Bye or didn't play" and holds no numbers

### Requirement: 3.9.9.2 Regular season or playoffs
The Game Log SHALL have a filter with the choices All Weeks, Regular Season and Playoffs, showing only the weeks of that part of the league's season.

**Rationale:** Owner decision 2026-12-07. Playoff weeks are the league's own, from its stored settings, so the two leagues can differ.
**Traces to:** 3.9.9
**Verified by:** Test: `tests/layout/test_next_player.py::test_game_log_filter`

#### Scenario: Playoffs
- **WHEN** a visitor picks Playoffs for a finished season whose league playoffs began in Week 15
- **THEN** only the rows for Week 15 and later are shown, and the address holds `weeks=playoffs`

#### Scenario: Playoffs not reached
- **WHEN** a visitor picks Playoffs for a season still in its regular season
- **THEN** a line says the playoffs have not started, and no rows are shown

### Requirement: 3.9.10 Profile on a phone
Below 700 px, the Profile tab SHALL be one column in the order Fantasy Ratings, Summary, Percentile Rankings, Status and Health, Stats, with Personal Details opened from a row under the Fantasy Ratings.

**Rationale:** Board PH-Players (owner approved 2026-12-02): the ratings lead on a phone, and the details are a tap away.
**Traces to:** 3.9
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_on_a_phone`

#### Scenario: 390 px
- **WHEN** the profile is shown at 390 px
- **THEN** Fantasy Ratings is the first card, Personal Details opens on a tap, and the page does not scroll sideways

### Requirement: 3.9.10.1 League Journey on a phone
Below 700 px, each League Journey event SHALL be drawn as a block with its date above its text, in one column.

**Rationale:** A date column beside the text leaves under 250 px for the text at 360 px.
**Traces to:** 3.9.10; 3.9.14
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_journey_on_a_phone`

#### Scenario: 360 px
- **WHEN** the League Journey of a Player with a trade event is shown at 360 px
- **THEN** each event's date sits above its text and the page does not scroll sideways

### Requirement: 3.9.10.2 Against Managers on a phone
Below 700 px, each Against Managers row SHALL show the Manager, the starts and the points, with the remaining columns in the part that opens on a tap.

**Rationale:** Six columns do not fit 360 px; the two the board shows stay in view.
**Traces to:** 3.9.10; 3.9.15
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_against_on_a_phone`

#### Scenario: 390 px
- **WHEN** the Against Managers tab is shown at 390 px and a row is tapped
- **THEN** the row opens to show points per game, the difference from his usual game, the record and the games

### Requirement: 3.9.10.3 Compare on a phone
Below 700 px, the Compare tab SHALL keep its three columns side by side, with each measure's name on a line above its row of cells.

**Rationale:** Board R13-ProfileTabs: the name column is what does not fit 360 px; three cells of 100 px or more do.
**Traces to:** 3.9.10; 3.9.16
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_on_a_phone`

#### Scenario: Three Players at 360 px
- **WHEN** three Players are compared at 360 px
- **THEN** each measure shows its name above three cells, one a Player, and the page does not scroll sideways

### Requirement: 3.9.11 Profile files exported
For each configured league, the build SHALL write one file for every Player with a WAR record in that league, `players/p/<id>.json`, holding what the profile shows for him, and one list of every such Player's id, name, position and NFL team, `players/names.json`.

**Rationale:** One small file a Player keeps the page to one request; the list serves Find a Player (3.9.2.3).
**Traces to:** 3.9; 3.8.11
**Verified by:** Test: `tests/test_player_profile.py::test_profile_files`

#### Scenario: Both leagues
- **WHEN** the build runs
- **THEN** the dynasty folder holds a file for each of its Players with a WAR record, the redraft folder likewise, and each list has as many entries as its folder has files

### Requirement: 3.9.11.1 Rating percentiles
A Player's percentile for a rating in a season SHALL be the share, from 0 to 100, of the Players at his position with 6 or more weeks played that season whose value is at or below his, with consistency ranked so that a smaller spread scores higher.

**Rationale:** "At or below" puts the best Player at 100. Six weeks is the board's pool rule.
**Traces to:** 3.9.11; 3.3
**Verified by:** Test: `tests/test_player_profile.py::test_rating_percentiles`

#### Scenario: Best of ten
- **WHEN** ten running backs have 6 or more weeks played and one has the most points per game
- **THEN** his points per game percentile is 100 and the lowest scorer's is 10

### Requirement: 3.9.11.2 Floor, ceiling and consistency
The build SHALL write a Player's floor as the 20th percentile of his weekly points in weeks played, his ceiling as the 80th, each to 0.1 point, and his consistency as his spread divided by his points per game, to 0.01.

**Rationale:** Floor and ceiling as "four weeks in five" readings; consistency compares spread across scoring levels (3.8.7.2).
**Traces to:** 3.9.11; 3.9.11.1; 3.8.11.1
**Verified by:** Test: `tests/test_player_profile.py::test_floor_ceiling_consistency`

#### Scenario: Ten weeks
- **WHEN** a Player scored 2, 4, 6, 8, 10, 12, 14, 16, 18 and 20 points
- **THEN** his floor and ceiling are the 20th and 80th percentiles of those ten scores by the method in `Calculations.txt`, and his consistency is his spread over 11.0

### Requirement: 3.9.11.3 NFL stat percentiles
For each season, the build SHALL write each NFL number in his position's list with its value and its percentile among the Players at his position with 6 or more games, with fumbles and interceptions thrown ranked so that fewer scores higher.

**Rationale:** The lists (one a position, in `design.md`) use only stat keys stored for every season from 2021.
**Traces to:** 3.9.11
**Verified by:** Test: `tests/test_player_profile.py::test_stat_percentiles`

#### Scenario: Fewest fumbles
- **WHEN** a running back has no fumbles and every other running back in the pool has one or more
- **THEN** his fumbles percentile is 100

### Requirement: 3.9.11.4 Health record
For each stored season, the build SHALL write one state for each week from 1 to the last scored week: played, played while listed Questionable, out, injured reserve, or none, from the stored NFL injury reports and the stored stat lines.

**Rationale:** The reports hold IR, PUP and Out from 2021; Questionable is stored from Week 11 of 2026, so it starts there.
**Traces to:** 3.9.11
**Verified by:** Test: `tests/test_player_profile.py::test_health_record`

#### Scenario: Reported and did not play
- **WHEN** the Week 6 report lists the Player as IR and he has no stat line that week
- **THEN** Week 6 is injured reserve, and it counts as a game missed

### Requirement: 3.9.11.5 Game lines
For each stored season, the build SHALL write one line for each scored week: opponent, league points, his position's stat columns, his rank at his position that week by points, his lineup slot or roster state and win probability added where stored, and whether it is a league playoff week.

**Rationale:** Slots and win probability added exist from 2026.
**Traces to:** 3.9.11; 3.8.11.2
**Verified by:** Test: `tests/test_player_profile.py::test_game_lines`

#### Scenario: Points agree
- **WHEN** a season's lines are written
- **THEN** each played week's points equal that week's score in the WAR record, within 0.05

### Requirement: 3.9.11.6 Sentence facts
For each season, the build SHALL write up to two facts for In a Sentence, taken in the fixed order of the rule table in `Calculations.txt`, each as a rule name with its numbers.

**Rationale:** The build picks the facts and the page holds the words, so every sentence has a copy ID and the wording can be edited without a rebuild.
**Traces to:** 3.9.11
**Verified by:** Test: `tests/test_player_profile.py::test_sentence_facts`

#### Scenario: Leader who missed no games
- **WHEN** a Player leads his position in WAR and has started every game he played
- **THEN** his facts are the position lead and the starts, in that order

### Requirement: 3.9.11.7 Honours
The build SHALL write each Player's honours in the league: each season's awards he won, his places on the First, Second and All-Rookie Teams, and each title won while on the champion's roster, each with its season.

**Rationale:** The awards file and the titles in the roster WAR file already hold them; the profile reads one list.
**Traces to:** 3.9.11; 3.7
**Verified by:** Test: `tests/test_player_profile.py::test_honours`

#### Scenario: MVP and a title
- **WHEN** a Player won the 2025 MVP and was on the 2025 champion's roster
- **THEN** his honours hold both, each with 2025

### Requirement: 3.9.11.8 Season leads
For each season, the build SHALL write the measures in which a Player with 6 or more weeks played had the best value of every such Player at his position: the highest points, points per game, WAR and stat column, or the lowest where fewer is better.

**Rationale:** Owner decisions 2026-12-07: fewer interceptions and points allowed lead; a backup leads nothing.
**Traces to:** 3.9.11; 3.9.11.1
**Verified by:** Test: `tests/test_player_profile.py::test_season_leads`

#### Scenario: Fewest interceptions
- **WHEN** a quarterback with 10 weeks played threw 1 interception and every other quarterback with 6 or more weeks played threw more
- **THEN** interceptions is among his leads, and a quarterback with 3 weeks played and none thrown has no leads

### Requirement: 3.9.11.9 Journey events
The build SHALL write each Player's journey in the league: one event for each draft pick, keeper choice, waiver claim, free agent pickup, drop, trade, award, All-League place and title, each with its season, its date or week, and the Managers involved, in time order.

**Rationale:** Owner decision 2026-12-07 (board R11-PlayerProfile). One list in his file keeps the tab to one request.
**Traces to:** 3.9.11; 3.9.14
**Verified by:** Test: `tests/test_player_journey.py::test_journey_events`

#### Scenario: Drafted, traded, dropped and claimed
- **WHEN** a Player was drafted in 2023, traded in Week 6 of 2024, dropped in Week 3 of 2025 and claimed on waivers the same week
- **THEN** his journey holds those four events in that order, each with its season and week and the Managers involved

### Requirement: 3.9.11.9.1 Journey agrees with the weekly rosters
For every Player, each stint in the stored weekly rosters (a run of stored weeks on one Manager's roster) SHALL begin with a journey event that puts him on that roster: stored, or unrecorded-change where none is stored.

**Rationale:** The weekly rosters are the independent record (counts in `notes.md`).
**Traces to:** 3.9.11.9
**Verified by:** Test: `tests/test_player_journey.py::test_journey_agrees_with_rosters`; Analysis: `tools/player_profile_check.py`

#### Scenario: Opening roster
- **WHEN** a Player is on a dynasty roster in Week 1 of 2022 and no draft pick or transaction put him there
- **THEN** his journey begins with an unrecorded-change event of the kind "opening roster" naming that Manager

#### Scenario: Roster taken over
- **WHEN** a Manager takes over another Manager's roster between two seasons with the Player on it
- **THEN** his journey holds a takeover event naming both Managers at the start of the new season

#### Scenario: Every Player
- **WHEN** the check runs over every Player in both leagues
- **THEN** every stint begins with an event naming its Manager

### Requirement: 3.9.11.9.2 Waiver claim detail
For each waiver claim, the build SHALL write the winning bid and the number of other Managers whose claim for the same Player failed in the same waiver run.

**Rationale:** Owner decision 2026-12-07: bid amounts belong on the journey. The failed claims are stored beside the winning one.
**Traces to:** 3.9.11.9
**Verified by:** Test: `tests/test_player_journey.py::test_waiver_claim_detail`

#### Scenario: Contested claim
- **WHEN** a Manager wins a Player for 31 while two other Managers' claims for him fail in the same run
- **THEN** the event holds a bid of 31 and 2 other bidders

### Requirement: 3.9.11.9.3 Pick traded before the draft
Where the pick that drafted a Player changed hands before the draft, the build SHALL write an event for each such trade, before his draft event, naming the Manager who received the pick.

**Rationale:** Board R11-PlayerProfile opens Jahmyr Gibbs's journey with the trade for the pick that became him. The trades export already follows each pick.
**Traces to:** 3.9.11.9; 4.13
**Verified by:** Test: `tests/test_player_journey.py::test_pick_traded_before_draft`

#### Scenario: A traded first-round pick
- **WHEN** a Manager traded for the 2023 first-round pick in November 2022 and used it on a Player
- **THEN** his journey holds a pick-acquired event in 2022 before the 2023 draft event, with the trade it belongs to

### Requirement: 3.9.11.10 Record against each Manager
The build SHALL write, for each Manager a Player started against in a Meaningful Game (4.8.1), each such game with its season, week, kind, his points, the Manager he played for and the result for his team.

**Rationale:** Owner decision 2026-12-07: Meaningful Games, as in the league records. Single games let totals be checked.
**Traces to:** 3.9.11; 3.9.15; 4.8.1
**Verified by:** Test: `tests/test_player_journey.py::test_record_against_managers`

#### Scenario: Seven starts against one Manager
- **WHEN** a Player started 7 Meaningful Games against one Manager over four seasons
- **THEN** that Manager's record holds 7 games, and their points add up to his points in those seven weeks of the Game Log, to within 0.05

#### Scenario: A consolation game
- **WHEN** he started a placement game for 5th place
- **THEN** that game is in no Manager's record

### Requirement: 3.9.11.10.1 Difference from his usual game
For each game against a Manager, the build SHALL write his points less his points per game in that season, and for each Manager the mean of those differences, rounded to 0.1.

**Rationale:** A plain average against one Manager mixes his rookie season with his best one; taking each game against its own season removes that. Formula in `Calculations.txt` section 35.
**Traces to:** 3.9.11.10; 3.9.11.1
**Verified by:** Test: `tests/test_player_journey.py::test_difference_from_usual`

#### Scenario: Two games in different seasons
- **WHEN** he scored 20.0 against a Manager in a season he averaged 12.0, and 20.0 in a season he averaged 24.0
- **THEN** the differences are +8.0 and -4.0, and the Manager's value is +2.0

### Requirement: 3.9.11.10.2 Points against Managers agree with the Game Log
For each game in a Player's record against Managers, his points SHALL equal his points in that week's game line to within 0.05, the rounding of a game line, where that game line holds points.

**Rationale:** The game lines are built by another path (WAR records, stat lines); agreement shows both are right.
**Traces to:** 3.9.11.10; 3.9.11.5
**Verified by:** Test: `tests/test_player_journey.py::test_points_against_agree_with_game_log`; Analysis: `tools/player_profile_check.py`

#### Scenario: A started game
- **WHEN** he scored 18.46 in a started game against a Manager
- **THEN** that week's game line reads 18.5 and is marked as started for the same Manager he played for

### Requirement: 3.9.11.11 Percentiles for Compare
For each season, the build SHALL write a Player's percentile for season points, position rank and each stat total against the Players at his position with 6 or more weeks played, the lowest value ranked highest where fewer is better.

**Rationale:** Compare places every bubble by percentile; the rating measures have one already (3.9.11.1).
**Traces to:** 3.9.11; 3.9.11.1
**Verified by:** Test: `tests/test_player_profile.py::test_compare_percentiles`

#### Scenario: Most receiving yards
- **WHEN** a wide receiver with 11 weeks played has the most receiving yards of the wide receivers with 6 or more weeks played
- **THEN** his receiving yards percentile is 100, and a wide receiver with 3 weeks played has none

### Requirement: 3.9.12 Profile text fit
Every piece of text on the profile SHALL meet the text fit requirements 3.8.13, 3.8.13.1 and 3.8.13.2 at each standard width, with the stored data and with the longest stored values in every slot.

**Rationale:** Owner's standing rule for the Players pages (2026-12-02). The later tabs have their own run.
**Traces to:** 3.9; 3.8.13
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_text_fit`; Test: `tests/layout/test_next_player.py::test_profile_tabs_text_fit`

#### Scenario: Longest name
- **WHEN** the Player is named "Marquez Valdes-Scantling", his Team Name has 22 characters, and each tab is shown at 360 px
- **THEN** no text leaves its card, overlaps other text or is cut off

#### Scenario: Busiest journey
- **WHEN** the League Journey of the redraft defence with the most events is shown at 360 px with the wider font
- **THEN** no text leaves its card, overlaps other text or is cut off

### Requirement: 3.9.14 League Journey tab
The League Journey tab SHALL list every journey event of the Player in the shown league, oldest first, under a heading for each season, each with its date, its kind in words and the Managers involved.

**Rationale:** Board R11-PlayerProfile (League Journey): every move in this league. Season headings keep a 42-event journey readable.
**Traces to:** 3.9; 4.14
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_league_journey`

#### Scenario: Jahmyr Gibbs in dynasty
- **WHEN** the League Journey of Player 9221 in dynasty is shown
- **THEN** it reads, in order: the pick acquired in 2022, drafted 1.01 in 2023, the 2023 honours and title, the 2024 honours and title, and the 2025 honours

### Requirement: 3.9.14.1 Journey events link out
Each trade event SHALL link to that trade on the History page, each draft event to that season's draft, and each title event to that season's Season page.

**Rationale:** Board: "Opens the trade", "Opens the draft", "Opens the bracket". The journey is an index into pages that already hold the detail.
**Traces to:** 3.9.14; 4.14
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_journey_links`

#### Scenario: A trade
- **WHEN** a visitor follows a trade event's link
- **THEN** the History page opens with that trade shown

### Requirement: 3.9.14.2 Claims show the bid
A waiver claim event SHALL show the winning bid and how many other Managers bid for him in that run.

**Rationale:** Owner decision 2026-12-07.
**Traces to:** 3.9.14; 3.9.11.9.2
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_journey_claim_bid`

#### Scenario: Contested claim
- **WHEN** a claim was won for 31 against two other bids
- **THEN** the event reads that the Manager claimed him for $31 with 2 other Managers bidding

### Requirement: 3.9.14.3 Honours on the journey
Each award, All-League place and title event SHALL be drawn with the medal of that honour and the honour's name in words.

**Rationale:** Owner decision 2026-12-07: awards and honours belong on the journey; the medals are the ones above his name (3.9.2.2).
**Traces to:** 3.9.14; 3.9.2.2
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_journey_honours`

#### Scenario: First Team in 2025
- **WHEN** he made the 2025 First Team
- **THEN** the 2025 group holds an event with the First Team medal and the words "First Team"

### Requirement: 3.9.14.4 Unrecorded change stated
An unrecorded-change event SHALL be drawn as a line that names the roster and, except for a roster taken over by a new Manager, says that no record of the move is stored.

**Rationale:** 8% of dynasty and 6% of redraft roster changes have no stored event (probe 2026-12-07); a stated line is honest where a gap would read as an error.
**Traces to:** 3.9.14; 3.9.11.9.1
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_journey_unrecorded_change`

#### Scenario: Opening roster
- **WHEN** a Player was on a dynasty roster when the league began in 2022
- **THEN** his journey begins "On the opening roster of" that Manager

#### Scenario: Roster taken over
- **WHEN** his roster passed from one Manager to another before 2023
- **THEN** the 2023 group begins with a line naming the Manager who took the roster over and the Manager it came from

### Requirement: 3.9.14.5 No events
For a Player with no journey events in the shown league, the League Journey tab SHALL show one line saying he has not been on a roster in this league.

**Rationale:** A Player can have a WAR record without ever being rostered; an empty tab would look broken.
**Traces to:** 3.9.14
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_journey_without_events`

#### Scenario: Never rostered
- **WHEN** the League Journey of a Player never rostered in the league is shown
- **THEN** the tab shows the one line and no season heading

### Requirement: 3.9.15 Against Managers tab
The Against Managers tab SHALL show one row for each Manager the Player started against over every season, with starts, points and a bar, points per game, the difference from his usual game and his team's record, ordered by points, highest first.

**Rationale:** Owner decision 2026-12-07: total points with context, since a Player meets a Manager 1 to 7 times.
**Traces to:** 3.9; 3.9.11.10
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_against_managers`

#### Scenario: Jahmyr Gibbs in dynasty
- **WHEN** the Against Managers tab of Player 9221 in dynasty is shown
- **THEN** the first row is the Manager he has scored the most points against, each row's starts and points equal his file, and the longest bar belongs to the first row

### Requirement: 3.9.15.1 Sort by any column
Picking a column heading on the Against Managers tab SHALL order the rows by that column, highest first, with that heading marked as the sorted column.

**Rationale:** Owner decision 2026-12-07: sortable by any column. The sorted heading carries `aria-sort`.
**Traces to:** 3.9.15; 3.9.1
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_against_sort`

#### Scenario: Sort by points per game
- **WHEN** a visitor picks the Per Game heading
- **THEN** the rows are ordered by points per game, highest first, the heading is marked as sorted descending, and the address holds `sort=ppg`

### Requirement: 3.9.15.2 Games behind a row
Each Against Managers row SHALL open to list the games it counts: season, week, his points, the Manager he played for and the result for his team.

**Rationale:** With 1 to 7 games behind a number, the games themselves are the best explanation of it.
**Traces to:** 3.9.15
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_against_games`

#### Scenario: Open a row
- **WHEN** a visitor opens the row of a Manager with 7 starts
- **THEN** 7 games are listed, newest first, each with its kind where it is a bracket game, and their points add up to the row's points

### Requirement: 3.9.15.3 Small sample marked
A row with fewer than 3 starts SHALL show its points per game and its difference from his usual game in the muted text colour with the words "small sample".

**Rationale:** One or two games say little about a pairing; the mark stops a 1-game figure from reading as a trait.
**Traces to:** 3.9.15
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_against_small_sample`

#### Scenario: One start
- **WHEN** a Manager's row has 1 start
- **THEN** its per-game figures are muted and marked "small sample", and a row with 3 starts is not marked

### Requirement: 3.9.15.4 Never started
For a Player with no counted start in the shown league, the Against Managers tab SHALL show one line saying he has not started a game in this league.

**Rationale:** 423 of 1,028 dynasty Players have ever started; the rest need a stated empty tab.
**Traces to:** 3.9.15
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_against_without_starts`

#### Scenario: Bench only
- **WHEN** the tab of a Player who never started is shown
- **THEN** it shows the one line and no table

### Requirement: 3.9.16 Compare tab
The Compare tab SHALL show three columns, the profile's Player in the middle and a picked Player in each outer column, each under his picture, name, season and NFL team, with the measures in the groups Value, Scoring and Stats.

**Rationale:** Owner decisions 2026-12-07: three Players, laid out after the Baseball Savant comparison tool (board R13-ProfileTabs).
**Traces to:** 3.9; 3.9.4
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_tab`

#### Scenario: Two running backs
- **WHEN** Jahmyr Gibbs is compared with another running back for 2026
- **THEN** Gibbs is in the middle column, the other Player in the column he was picked in, the groups Value, Scoring and Stats are shown, and each value equals the same value on that Player's Profile tab

### Requirement: 3.9.16.1 Who can be compared
The Compare search SHALL offer only Players of the same comparison group as the profile's Player, the profile's Player included: quarterbacks; running backs, wide receivers and tight ends together; kickers; defences.

**Rationale:** Owner decisions 2026-12-07: the groups; and a Player set beside himself in another season is a valid use.
**Traces to:** 3.9.16; 3.9.2.3
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_groups`

#### Scenario: A running back's search
- **WHEN** a visitor types a name on a running back's Compare tab
- **THEN** the results hold running backs, wide receivers and tight ends, and no quarterback, kicker or defence

#### Scenario: The same Player in another season
- **WHEN** a visitor picks Jahmyr Gibbs in an outer column of Jahmyr Gibbs's Compare tab and sets that column to 2024
- **THEN** the column shows his 2024 values beside his 2026 values in the middle

#### Scenario: A foreign id in the address
- **WHEN** the address of a running back's Compare tab names a quarterback in `vs=`
- **THEN** the quarterback is left out and the tab shows the Players that remain

### Requirement: 3.9.16.2 A season for each Player
Each compared Player SHALL have his own season picker listing the seasons in his file, opening on the league's current season where he has it and that season is not already shown for him, and on his latest season not yet shown otherwise.

**Rationale:** Owner decision 2026-12-07: current season first. A Player picked twice opens on another season.
**Traces to:** 3.9.16; 3.9.1
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_seasons`

#### Scenario: Different seasons
- **WHEN** a visitor sets an added Player to 2024 while the middle Player shows 2026
- **THEN** that column shows his 2024 values, the address keeps that season with his id, and a reload shows the same

#### Scenario: Retired Player
- **WHEN** an added Player's file ends in 2024 and the current season is 2026
- **THEN** his picker opens on 2024

#### Scenario: Himself
- **WHEN** the middle column shows the profile's Player in 2026 and a visitor picks him in an outer column
- **THEN** that column opens on 2025

### Requirement: 3.9.16.3 Best value marked
In each Compare row, the best value among the compared Players SHALL be drawn in bold, where the lowest value is best for the measures in which fewer is better.

**Rationale:** Colour carries the percentile (3.9.16.8), so the best of the three is carried by weight alone.
**Traces to:** 3.9.16
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_best_marked`

#### Scenario: Consistency
- **WHEN** two Players have spreads of 39% and 46%
- **THEN** 39% is bold, and where two values are equal neither is bold

### Requirement: 3.9.16.4 Shared stat rows
Below the rating rows, the Compare tab SHALL show a row for each stat column that every compared Player's position has, with each Player's season total.

**Rationale:** A running back and a wide receiver share targets, receptions, receiving yards and rushing yards; a column only one of them has would leave a blank cell.
**Traces to:** 3.9.16; 3.9.8
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_stat_rows`

#### Scenario: Running back against wide receiver
- **WHEN** a running back is compared with a wide receiver
- **THEN** the stat rows are the columns both positions have, and each total equals that Player's Stats card for the season

### Requirement: 3.9.16.5 Add and remove a Player
Each outer Compare slot SHALL hold a search while it is empty and, once a Player is picked, that Player with a named button that empties the slot.

**Rationale:** Owner decision 2026-12-07: search bars in the two slots beside the profile's Player. Two slots make three the limit with no error message.
**Traces to:** 3.9.16
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_add_remove`

#### Scenario: Fill and empty the right slot
- **WHEN** a visitor picks a Player in the right slot's search and then presses his Remove button
- **THEN** the Player is drawn in the right slot, and after the button the right slot holds its search again while the left slot is unchanged

### Requirement: 3.9.16.6 No Player picked
With both outer columns empty, the Compare tab SHALL show the profile's Player's column, a search in each outer column, and one line asking for a Player to compare.

**Rationale:** The tab is useful from the first view: his values and percentiles are there, and the next step is stated.
**Traces to:** 3.9.16
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_empty`

#### Scenario: First visit
- **WHEN** a visitor opens Compare with no `vs=` in the address
- **THEN** the middle column, two searches and the line are shown

### Requirement: 3.9.16.7 Too few weeks on Compare
For a compared Player with fewer than 6 weeks played in his picked season, the Compare tab SHALL show his values on tracks with no bar, and the words "too few weeks for a percentile" under his season picker.

**Rationale:** The same rule as the Fantasy Ratings card (3.9.4.2): a Player who is not qualified has no percentile.
**Traces to:** 3.9.16; 3.9.4.2
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_too_few_weeks`

#### Scenario: Three games
- **WHEN** a compared Player has 3 weeks played in the picked season
- **THEN** his column shows values, no bars and the words

### Requirement: 3.9.16.8 Bubble placed by percentile
Each Compare cell SHALL show the value in a bubble at the end of a bar whose length and colour are the Player's percentile for that measure in his picked season, from the worse colour at 0 through grey at 50 to the better colour at 100.

**Rationale:** Owner decision 2026-12-07 (wireframe review): percentile against that year's qualified Players.
**Traces to:** 3.9.16; 3.9.11.11; 9.9.4
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_bubbles`

#### Scenario: 90th percentile
- **WHEN** a Player's points per game are at the 90th percentile
- **THEN** his bar covers 90% of the track, to within 2 px, in the better colour, and the bubble at its end reads his points per game

#### Scenario: Position rank
- **WHEN** a running back ranked 45th and a wide receiver ranked 185th are compared
- **THEN** each rank is in a bubble placed by that Player's percentile at his own position
