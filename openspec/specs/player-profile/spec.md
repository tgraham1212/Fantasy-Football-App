# player-profile Specification

## Purpose

The Player profile at `/next/player.html`: one page that draws any Player of the shown league from his own data file. It holds the top bar, the Profile tab's six cards (Personal Details, Fantasy Ratings, Summary, Percentile Rankings, Status and Health, Stats), the Game Log tab, the build export the page reads, and the rules for ratings, percentiles, health and In a Sentence (canvas boards R11-PlayerProfile and PH-Players).

## Requirements

### Requirement: 3.9 Player profile page
The page `/next/player.html` SHALL show one Player of the shown league, named by `id=` in the address, under a top bar with the tabs Profile and Game Log.

**Rationale:** Owner decisions 2026-12-01 and 2026-12-07: every Player gets a profile drawn from a small data file; Profile and Game Log come first.
**Traces to:** 3; 9.9.6
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_page`

#### Scenario: A running back
- **WHEN** a visitor opens `/next/player.html?league=dynasty&id=9221`
- **THEN** the page shows Jahmyr Gibbs with the Profile tab open and the six cards drawn

### Requirement: 3.9.1 Profile state in the address
The Player, the open tab, the picked season and the Game Log's week filter SHALL be kept in the address as `id=`, `tab=` (`profile` or `log`), `season=` and `weeks=`.

**Rationale:** A link or a reload returns to the same place, as on the Players page (3.8.1).
**Traces to:** 3.9
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_address`

#### Scenario: Game Log of an earlier season
- **WHEN** a visitor opens the Game Log and picks 2024
- **THEN** the address holds `tab=log` and `season=2024`, and reloading shows the 2024 Game Log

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
The Profile tab SHALL show a Summary card with the picked season's WAR, the Player's rank among all Players and at his position, his place and score in the MVP race, his career WAR in the league, his draft grade and his honours by season.

**Rationale:** Board R11-PlayerProfile, third card: the answers a visitor wants before reading the tables.
**Traces to:** 3.9; 3.3; 3.7
**Verified by:** Test: `tests/layout/test_next_player.py::test_summary_card`

#### Scenario: Ranks match the hub
- **WHEN** a dynasty Player's 2026 summary is shown
- **THEN** his WAR and his rank among all Players equal his row in the Players page standings sorted by WAR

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
A Game Log row for a week the Player did not play SHALL show why (bye, out, injured reserve, or no game on record) in place of a stat line.

**Rationale:** A blank row reads as missing data; the health record already holds the reason.
**Traces to:** 3.9.9; 3.9.11.4
**Verified by:** Test: `tests/layout/test_next_player.py::test_game_log_week_not_played`

#### Scenario: Injured reserve
- **WHEN** the Player was on injured reserve in Week 6
- **THEN** the Week 6 row reads "Injured reserve" and holds no numbers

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

### Requirement: 3.9.12 Profile text fit
Every piece of text on the profile SHALL meet the text fit requirements 3.8.13, 3.8.13.1 and 3.8.13.2 at each standard width, with the stored data and with the longest stored values in every slot.

**Rationale:** Owner's standing rule for the Players pages (2026-12-02): text stays inside its card, clear of other text, and whole.
**Traces to:** 3.9; 3.8.13
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_text_fit`

#### Scenario: Longest name
- **WHEN** the Player is named "Marquez Valdes-Scantling", his Team Name has 22 characters, and each tab is shown at 360 px
- **THEN** no text leaves its card, overlaps other text or is cut off

### Requirement: 3.9.13 Tabs to come
The tab row SHALL show League Journey, Against Managers and Compare after Profile and Game Log as greyed-out tabs that open nothing and are announced as unavailable.

**Rationale:** Owner decision 2026-12-07: show them greyed out until next-players-c builds them, so the page's shape is known.
**Traces to:** 3.9
**Verified by:** Test: `tests/layout/test_next_player.py::test_tabs_to_come`

#### Scenario: Five tabs
- **WHEN** the profile is shown
- **THEN** the tab row reads Profile, Game Log, League Journey, Against Managers and Compare, the last three are not links, and picking one changes nothing
