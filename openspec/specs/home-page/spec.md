# home-page Specification

## Purpose

The Home tab of the redesigned site at `/next/`: what is happening in the league now. It shows the current week's games, how the Playoff Forecast is moving, records being chased live, the week's storylines and the last recap, and it changes with the week and the season (canvas boards R3-Home, F-StatesHomeManager and PH-Home option H1).

## Requirements

### Requirement: 2.14 Home page
The Home tab at `/next/` SHALL show the current week of the shown league: its games, the Playoff Forecast movement, the record watch, the storylines and the last recap.

**Rationale:** Home answers "what is happening now" (owner, round 3; six-tab decision, round 4; board R3-Home).
**Traces to:** 2; 9.9.6
**Verified by:** Test: `tests/layout/test_next_home.py::test_game_board`

#### Scenario: Week 12 of the dynasty league, live
- **WHEN** a visitor opens `/next/index.html?league=dynasty` while week 12 is being played
- **THEN** the page shows "Week 12" with the Live badge, the 6 games of week 12, "Playoff Forecast, live", the record watch, "This week's storylines" and the week 11 recap card

### Requirement: 2.14.1 Layout follows the week
Home SHALL show the game board from the first kickoff of the current week until the week closes, and the before-kickoff layout from the close of the previous week until that first kickoff.

**Rationale:** Between game days the same places change job (board R3-Home; owner 2026-11-29: Friday, Saturday and the gaps between slates keep the game board, since points are already in).
**Traces to:** 2.14; 9.9.9
**Verified by:** Test: `tests/layout/test_next_home.py::test_layout_follows_the_week`

#### Scenario: Saturday after a Thursday game
- **WHEN** week 12's Thursday game is final and no NFL game is in progress
- **THEN** Home shows the game board with Thursday's points and no Live badge

#### Scenario: Tuesday
- **WHEN** week 11 has closed and no week 12 game has kicked off
- **THEN** Home leads with the week 11 recap card, then the week 12 matchups

### Requirement: 2.14.2 Game cards
On the game board each game SHALL be a card with both Managers' colour ticks, names and scores, the win bar, the leader's win probability and the biggest swing, ordered closest game first and linking to that game on the Week tab.

**Rationale:** The R3-Home cards keep Home a glance; detail lives on the Week tab (owner 2026-11-29).
**Traces to:** 2.14; 2.12.1; 9.9.5
**Verified by:** Test: `tests/layout/test_next_home.py::test_game_cards`

#### Scenario: Closest game
- **WHEN** tg1212 leads CheefWiggum 45.8 to 41.2 with 57% to win, the closest game of the week
- **THEN** the first card shows both scores, "57% tg1212" and the swing "Blake Corum 29.5, +36%", and a tap opens `week.html?week=12&game=` with that game's key

### Requirement: 2.14.2.1 Matchup cards before kickoff
Before kickoff each game SHALL be a card with both Managers' Forecast win probability and, for each Manager whose two figures differ when rounded, the Playoff Forecast with a win and with a loss.

**Rationale:** What each game is worth is the question before a week starts (board R3-Home note; owner 2026-11-29).
**Traces to:** 2.14.2; 2.14.1; 1.1.9.4
**Verified by:** Test: `tests/layout/test_next_home.py::test_matchup_cards_with_stakes`

#### Scenario: A bubble team
- **WHEN** tg1212 meets khar432 in week 13 with a 20% win probability and the Forecast gives tg1212 66% with a win and 44% with a loss
- **THEN** tg1212's row reads 20% with "Playoffs 66% with a win, 44% with a loss" below it

#### Scenario: Clinched
- **WHEN** Gixxersean1's Playoff Forecast is 100% with a win and with a loss
- **THEN** Gixxersean1's row shows the win probability and no Playoffs line

### Requirement: 2.14.3 Movement chart on Home
Home SHALL draw each Manager's Playoff Forecast as a movement chart: from the start of the week to now once the week is under way, and over the previous week before kickoff, with a dashed line below the last playoff place.

**Rationale:** The movement chart is the site's signature chart, repeated on Home (owner, round 3).
**Traces to:** 2.14; 9.9.8
**Verified by:** Test: `tests/layout/test_next_home.py::test_movement_chart`

#### Scenario: Live
- **WHEN** Z28kid86 started week 12 at 84% and the live Forecast gives 72%
- **THEN** Z28kid86's row shows a grey dot at 84%, a white dot at 72%, a red line between them and "−12"

### Requirement: 2.14.4 Record watch
While the week is under way, Home SHALL show one band for each record this week's points have set, up to 3, league records before season bests.

**Rationale:** Records are called out as they happen, gold for league records and silver for season bests (owner, round 3).
**Traces to:** 2.14; 2.13.3
**Verified by:** Test: `tests/layout/test_next_home.py::test_record_watch`

#### Scenario: Gibbs in week 12
- **WHEN** Jahmyr Gibbs has 47.7 points, above 2026's best Player game of 46.3 and below the league record of 55.1
- **THEN** a silver "Season best, live" band names Gibbs, Gixxersean1 and the 46.3 it passed

#### Scenario: Nothing being chased
- **WHEN** no starter or team has passed a season best or league record this week
- **THEN** Home shows no record watch

### Requirement: 2.14.4.2 Records watched
The record watch SHALL check the best Player game, the highest team score and each position's best game, by the recap awards' rules, with season bests from week 4.

**Rationale:** The same records as the recap awards, so a band seen live becomes that week's award (owner 2026-11-29).
**Traces to:** 2.14.4; 2.13.3.4
**Verified by:** Test: `tests/layout/test_next_home.py::test_records_watched`

#### Scenario: A position record
- **WHEN** a dynasty starting tight end has more points than any tight end game of 2026, in week 12
- **THEN** a silver band names him as the season's best TE game; a kicker never gets a band in the dynasty league, which has no kicker slot

### Requirement: 2.14.4.1 Place in league history
Each record watch band SHALL give the points' place in league history when in the top 25, with a bar from 0 to the league record.

**Rationale:** Shows how close a live game is to the league record (board R3-Home).
**Traces to:** 2.14.4
**Verified by:** Test: `tests/layout/test_next_home.py::test_record_watch`

#### Scenario: Seventh
- **WHEN** Gibbs's 47.7 would rank seventh among the league's best Player games
- **THEN** the band reads "Seventh in league history so far" and "League record 55.1", with the bar filled to 86.6% (± 0.5%)

### Requirement: 2.14.5 Game-day storylines
While the week is under way, Home SHALL show two storylines: the bubble Managers' games (those whose Playoff Forecast started the week from 15% to 85%), and the 4 starters whose win probability added this week is largest in size, helped or hurt.

**Rationale:** Board R3-Home, "This week's storylines".
**Traces to:** 2.14; 2.9
**Verified by:** Test: `tests/layout/test_next_home.py::test_storylines`

#### Scenario: Four bubble teams
- **WHEN** Z28kid86, tg1212, KingDso and Jdeguire started week 12 between 15% and 85%
- **THEN** the bubble storyline lists those four with their Forecast, Leading or Trailing, and their live score and win probability

### Requirement: 2.14.5.1 Look-ahead storylines
Before kickoff, Home SHALL show two storylines: the 3 games with the widest gap between a Manager's Playoff Forecast with a win and with a loss, and the bubble Managers' upcoming games with their Forecast win probability.

**Rationale:** Between game days the storylines look ahead (board F-StatesHomeManager; owner 2026-11-29).
**Traces to:** 2.14.5; 1.1.9.4
**Verified by:** Test: `tests/layout/test_next_home.py::test_look_ahead_storylines`

#### Scenario: Week 13
- **WHEN** week 12 has closed and Z28kid86 has the widest gap, 86% with a win and 58% with a loss
- **THEN** "Most at stake this week" lists MattCyg against Z28kid86 first, with Z28kid86's two figures

### Requirement: 2.14.6 Last recap card
Home SHALL show a card for the latest recap with its lead headline, a line naming up to 3 of its other findings, and a link to that week on the Week tab.

**Rationale:** Board R3-Home, "Last week's recap".
**Traces to:** 2.14; 2.13
**Verified by:** Test: `tests/layout/test_next_home.py::test_last_recap_card`

#### Scenario: Week 11's recap
- **WHEN** the latest recap is week 11's
- **THEN** the card shows week 11's lead headline and links to `week.html?week=11`

### Requirement: 2.14.6.1 Where the recap card sits
The last recap card SHALL lead the page before kickoff and close the game board once the week is under way.

**Rationale:** "Week just finished: the last recap card leads" (board F-StatesHomeManager); on game day it sits last (board R3-Home).
**Traces to:** 2.14.6; 2.14.1
**Verified by:** Test: `tests/layout/test_next_home.py::test_layout_follows_the_week`

#### Scenario: Sunday
- **WHEN** week 12 is under way
- **THEN** the week 11 recap card is the last section of Home

### Requirement: 2.14.7 Preseason
Before week 1 kicks off, Home SHALL show each Manager's preseason grade and Playoff Forecast in place of the games, a link to this season's draft on the Season tab, and the movement chart with only the preseason dots.

**Rationale:** Board F-StatesHomeManager, "Preseason".
**Traces to:** 2.14; 1.1
**Verified by:** Test: `tests/layout/test_next_home.py::test_preseason`

#### Scenario: August
- **WHEN** the season's preseason Forecast exists and no week 1 game has kicked off
- **THEN** Home shows 12 grade cards, a draft link card and a movement chart with one dot per Manager

### Requirement: 2.14.8 Playoffs
In a playoff week, Home SHALL group the games by bracket round and draw the movement chart with each Manager still in the championship bracket's Title Forecast, showing their Final and Semis Forecasts beside it.

**Rationale:** Board F-StatesHomeManager, "Playoffs"; Title movement chosen by the owner (2026-11-29).
**Traces to:** 2.14; 2.12.6
**Verified by:** Test: `tests/layout/test_next_home.py::test_playoffs`

#### Scenario: Semifinals
- **WHEN** week 16 is under way with four Managers left in the championship bracket
- **THEN** the movement chart has four rows of Title Forecast, and the eliminated Managers have none

### Requirement: 2.14.9 Off-season
After the championship final, Home SHALL lead with the champion's card, then the final week's recap card and the league records the season set.

**Rationale:** Board F-StatesHomeManager, "Off-season".
**Traces to:** 2.14; 2.13.4
**Verified by:** Test: `tests/layout/test_next_home.py::test_off_season`

#### Scenario: After week 17
- **WHEN** week 17 is final
- **THEN** Home shows the champion's card in gold first, then the week 17 recap card and the season's league records

### Requirement: 2.14.10 Layout by width
Home SHALL place the game cards in two columns beside the movement chart at 1000 px and wider, and every section in one column below 700 px, in board order.

**Rationale:** Desktop board R3-Home; phone option H1 (owner 2026-11-29).
**Traces to:** 2.14; 9.9
**Verified by:** Test: `tests/layout/test_next_home.py::test_layout_by_width`

#### Scenario: Phone
- **WHEN** a visitor at 390 px opens Home on game day
- **THEN** the games, movement chart, record watch, storylines and last recap follow each other in one column, with no sideways page scroll

### Requirement: 2.14.11 Home live updates
When the update check brings newer data, Home SHALL redraw with it within 2 seconds, keeping the scroll position, and show the time its data was generated.

**Rationale:** Same behaviour as the Week page (2.12.4).
**Traces to:** 2.14; 5.3
**Verified by:** Test: `tests/layout/test_next_home.py::test_live_bundle_redraws_in_place`

#### Scenario: A touchdown
- **WHEN** a live bundle raises Gibbs to 53.7
- **THEN** within 2 seconds his card and record watch band show 53.7 and the page stays where it was scrolled
