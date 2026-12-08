# Spec Delta

## MODIFIED Requirements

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

### Requirement: 3.9.12 Profile text fit
Every piece of text on the profile SHALL meet the text fit requirements 3.8.13, 3.8.13.1 and 3.8.13.2 at each standard width, with the stored data and with the longest stored values in every slot.

**Rationale:** Owner's standing rule for the Players pages (2026-12-02): text stays inside its card, clear of other text, and whole. The three later tabs have their own run of the same check.
**Traces to:** 3.9; 3.8.13
**Verified by:** Test: `tests/layout/test_next_player.py::test_profile_text_fit`; Test: `tests/layout/test_next_player.py::test_profile_tabs_text_fit`

#### Scenario: Longest name
- **WHEN** the Player is named "Marquez Valdes-Scantling", his Team Name has 22 characters, and each tab is shown at 360 px
- **THEN** no text leaves its card, overlaps other text or is cut off

#### Scenario: Busiest journey
- **WHEN** the League Journey of the redraft defence with the most events is shown at 360 px with the wider font
- **THEN** no text leaves its card, overlaps other text or is cut off

## REMOVED Requirements

### Requirement: 3.9.13 Tabs to come
**Reason:** League Journey, Against Managers and Compare are built by this change, so no tab is greyed out.
**Migration:** The tab row is covered by 3.9 (five tabs, each a link). `test_tabs_to_come` is removed with the requirement.

## ADDED Requirements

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

### Requirement: 3.9.11.11 Percentiles for Compare
For each season, the build SHALL write a Player's percentile for season points, position rank and each stat total against the Players at his position with 6 or more weeks played, the lowest value ranked highest where fewer is better.

**Rationale:** Compare places every bubble by percentile; the rating measures have one already (3.9.11.1).
**Traces to:** 3.9.11; 3.9.11.1
**Verified by:** Test: `tests/test_player_profile.py::test_compare_percentiles`

#### Scenario: Most receiving yards
- **WHEN** a wide receiver with 11 weeks played has the most receiving yards of the wide receivers with 6 or more weeks played
- **THEN** his receiving yards percentile is 100, and a wide receiver with 3 weeks played has none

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

**Rationale:** Owner decision 2026-12-07 (wireframe review): percentile against that year's qualified Players, so a rank can be drawn too.
**Traces to:** 3.9.16; 3.9.11.11; 9.9.4
**Verified by:** Test: `tests/layout/test_next_player_tabs.py::test_compare_bubbles`

#### Scenario: 90th percentile
- **WHEN** a Player's points per game are at the 90th percentile
- **THEN** his bar covers 90% of the track, to within 2 px, in the better colour, and the bubble at its end reads his points per game

#### Scenario: Position rank
- **WHEN** a running back ranked 45th and a wide receiver ranked 185th are compared
- **THEN** each rank is in a bubble placed by that Player's percentile at his own position
