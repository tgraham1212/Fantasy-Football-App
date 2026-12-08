# Notes

## 1.1 Requirements the Change Touches

`tools/requirements_impact.py`, run 2026-12-08:

| Requirement | Traces to it | Touched by this change |
|---|---|---|
| 4.5.7.1 Nemesis | none | the least games go from 4 to 5 |
| 4.14.5 Former Manager card | none | renamed "Former Manager address"; the card goes |
| 1.6.14 Former Managers on Season | none | the name links to the club page |
| 3.3.9.6.1 Club tiers | 3.3.9.6.1.1 (DEF and K without a tier) and the new 3.3.9.6.1.2 to 3.3.9.6.1.8 | the rule changes; 3.3.9.6.1.1 keeps its text and its test, which now checks `set_tiers` |

## 1.2 The Rival Rule

`NEMESIS_MIN_GAMES` is 5. Dynasty rivals before and after, from the built Manager file (redraft rivals are set in the configuration and did not change):

| Manager | Rival at 4 games | Rival at 5 games |
|---|---|---|
| Matt | zagaplooza | Cory |
| CheefWiggum | Matt | Cory |
| zagaplooza | Willy | Kyle |
| Z28kid86 | Cory | Sean |

The other eight dynasty Managers keep their rival. This also changes the current site's Rival tile for those four.

## 1.2a and 1.2b Club Tiers by Seasons

- `roster_war()` writes the WAR, shares, places, club score and each season's position rank, with `tier` empty. `set_tiers()` fills `tier`, `tier_counts`, `next_tier` and each season's `marks` after the awards export; `export.py` writes `roster-war.json` after that. The file's `tiers` entry is `{rules, spots}`.
- **Position rank comes from the WAR file, not the Players hub file** (design decision 12 said the hub file). Both hold the same season WAR; the WAR file is what `roster_war.py` already reads, so the tiers need no second file. The built tiers equal the exploration's on every pair (below).
- `python -X utf8 tools/club_tiers_analysis.py`, on the build of 2026-12-08 (Week 12 played):

| League | Pairs | Legends | Icons | Favorites | Typical Manager (median) |
|---|---|---|---|---|---|
| Dynasty | 1,219 | 14 | 30 | 34 | 1, 2, 3 |
| Redraft | 1,539 | 9 | 12 | 38 | 0, 1, 3 |

These equal design decision 12. The built file agrees with the tool on all 2,758 pairs. The other candidates: dynasty A (2 elite seasons for a Legend) 28, 16, 34 and C 12, 32, 27; redraft A 17, 4, 38 and C 3, 18, 38. The owner chose B on 2026-12-08.

- **One step from a tier (3.3.9.6.1.8).** Written for every pair: dynasty 16 pairs are one elite season from Legend, 43 from Icon, 509 from Favorite; redraft 30, 122, 500. Nearly every Player with one season is "one elite season from Favorite", so that line says nothing. The club page therefore shows the line only for Players on the Manager's roster today whose next tier is Legend or Icon (1 to 5 lines a Manager). Requirement 4.16.4.3 was reworded to say so. **For the owner to confirm.**

## 1.3 Records Checked Against Each Other

On the built data of 2026-12-08:

| League | Pair records | Not mirrored | Wins | Losses | Points for | Points against |
|---|---|---|---|---|---|---|
| Dynasty | 216 | 0 | 436 | 436 | 86,053.58 | 86,053.58 |
| Redraft | 132 | 0 | 527 | 527 | 111,491.76 | 111,491.76 |

The proposal's 408 and 492 were regular-season wins from the league file; these are every game in the head-to-head records, playoff games included. `test_head_to_head_mirrors` and `test_league_wins_equal_losses` run the same checks on the hand-built games and the stored dynasty league.

## 6.1 Where a Manager's Name Is Written on `/next/`

Listed by a script (session scratchpad, `manager_names_inventory.py`) that finds every line writing a Manager's name in `site/next/*.js`, 2026-12-08. A name is marked for a link with `managerHtml(name, user id)` from `names.js`; the module then makes it a link (outside any link), a tap target (inside a card that is a link) or leaves it plain (inside a button).

| Page | Marked for a link | Left as plain text, and why |
|---|---|---|
| Home (`home.js`, `movement.js`) | Game and matchup cards (inside the card's link: 9.9.11.1), the Playoff Forecast story rows | The movement chart (its rows are one picture, which cannot hold a link); recap sentences, the stakes rows (sentences inside a link), spoken labels |
| Week (`week.js`, `week-game.js`, `week-bracket.js`, `week-recap.js`) | Game cards and bye cards, the scoreboard, the lineup headings, Lineup Choices, the bracket's bye cards, the recap's standings | The movement chart; chart labels; recap sentences; the bracket's games (a click anywhere on a bracket game opens the game, which the full layout run showed a linked name would take over) |
| Season (`season.js`, `season-tables.js`) | Standings, Strength of Schedule and week-by-week rows at 700 px and wider; the champion card | The same rows' phone buttons (a button keeps its own tap); opponent names in week cells (text in a cell); record sentences |
| Players (`players-awards.js`, `players-positions.js`, `player-cards.js`, `player-against.js`) | Every Manager beside a tick: awards, standings, the pickup lists, the profile's top bar, Seasons rows and Against Managers table | The Top Movers lists and the Positions rows, where the Manager sits right under a Player's linked name (two links 17 px apart fail the 24 px target rule, WCAG 2.5.8; found by the accessibility check); the Against Managers rows on a phone (inside the row that opens); pickers |
| History (`history-overview.js`) | The all-time standings | The champion cards' runner-up and last-place lines (sentences); Record Book rows (52 px rows, as before); Trade Results and the Drafts tables (the name is a button that filters); the draft board's coloured band (the whole cell selects the pick); the trade tree (cards that open) |
| Managers (`managers.js`, `managers-h2h.js`) | The top bar's rival, every Head to Head opponent, the rival card, the titles card | Wall cards (the card is the link), the picker, the next game card (a link to the week) |

The test `test_manager_names_link` opens 14 addresses in both leagues and requires every marked name to be a link, a tap target or inside a button, with none nested in a link: 300 or more names.

## 6.4 The Former Manager Card

- `history.html?manager=<id>` replaces its own address with `managers.html?manager=<id>` before it loads anything.
- Removed: `cardHtml` and the card's text (`CARDT`, copy IDs NX-461 to NX-475 and NX-480), its styles (`.hk-sub`, `.hk-facts`, `.hk-best`, `.hk-h3`, `.hk-held`, `.hk-none`, `a.hx-former`), the `manager` address state, `managerHref` and `bestOf`. The dialog stays for the Record Book's Top 25 lists.
- The card's "League records held" list is not on the club page. It belongs to the Records tab of next-managers-b. **For the owner to note.**
- Season's `formerHref` is kept under the same name and now returns the club page's address: it still feeds the phone row's link, whose words changed from "History card" to "Club page" (NX-482).
- The layout check's view `next-history-card` is removed with the card; four club page views replace it.

## 7.2 and 8.3 Faults the Checks Found

- **Text fit (4.16.7):** on phones a roster name ran into the WAR number (the name is now a block that shortens, then wraps); with the longest name the top bar's Team Name line touched the name (line heights raised); the widest record ran 1.3 px past a wall card at 1280 px (narrower gaps); the rival card's name touched the record. All fixed in `managers.css`; no text is exempt.
- **A picture, not a check:** on a phone the roster table used half the card's width, because a group heading spanned a column that is hidden there. Fixed, and `test_club_page_on_a_phone` now checks that the table fills its card.
- **Accessibility (WCAG 2.2 AA):** two kinds of finding, both from Manager names becoming links. The movement chart is one picture (`role="img"`), which cannot hold links, so its names stay plain. On the Players page a Manager's name right under a Player's linked name made two links 17 px apart, under the 24 px target rule, so those names (Top Movers, Positions rows) stay plain. A scan of the 16 touched views at 390 and 1280 px then found nothing.

## 8.4 Pictures and Departures From the Boards

Pictures at 390 and 1280 px are in the session scratchpad under `mgr-shots`: the dynasty wall, a dynasty Manager's Overview and Head to Head, a redraft Manager with a title and a toilet bowl, the redraft wall and a former Manager.

Departures from boards R7-Overview, R7-H2H, R14-Managers and R15-ClubPage:

| Board | Built | Why |
|---|---|---|
| A row of twelve Manager chips | One picker and an "All Managers" link | Design decision 4: the chips do not fit a phone |
| A club score bar to the next tier | A line for each rostered Player one elite season from Legend or Icon | The tiers count seasons now; a line for Favorite would name nearly every Player (4.16.4.3 reworded) |
| The Playoff Forecast line ends at the latest week | The figure is the Forecast now; when that is newer than the last weekly point, a dashed step leads to a ring at today's value | The league file's Forecast moves during a week; the line and the figure would otherwise disagree |
| WAR number drawn at the end of its bar | The number in its own column beside the bar | Numbers line up down the column and can never sit on a name |
| Head to Head on a phone: seven rows, then "more" | Every row, each opening on a tap | No row is hidden |
| The rival card's note about next meetings | "Next meeting: Week N", a link to that week, only when one is on the schedule | 4.16.5.2 |
| One opponent with 5 games | Shown as the favourite at a win rate of .500 or better, else as the toughest, never both | Not on the board; one Manager cannot be both |
| A former Manager's page | No "League records held" list | It belongs to the Records tab (next-managers-b) |
| The summary reads the Manager file only | Points difference and last places come from the records file, as the History card's did | The same numbers as before |

## 9.3 and 9.4 The Whole Layout Check

- Run on 2026-12-08 in Chromium, WebKit and Firefox with every duration printed: 1,873 tests in 92 minutes 43 seconds, 1,869 passed and 4 failed. The text fit test (7.2) and both accessibility tests (8.3) passed in that run.
- The four failures, each fixed and rerun (74 tests over Home, Week, the finished and playoff weeks, Season, the name links and the journey: all pass):

| Test | Cause | Fix |
|---|---|---|
| `test_matchup_cards_with_stakes`, `test_movement_chart` (Home) | The test rounded 4.5% and 16.5% down (Python rounds a half to the even number); the page rounds a half up. Today's data is the first with a Forecast on a half | The tests' percent helper rounds a half up, as the page does (also in the Season tests) |
| `test_journey_unrecorded_change` (Player profile) | The opening-roster line holds no link to a move, and the test read that as "no link at all"; the Manager's name is a link now | The test excludes Manager name links |
| `test_bracket_game_opens_the_game` (Week) | A real fault: a click in the middle of a bracket game landed on a Manager's name and opened the club page, not the game | Names inside a bracket game are plain text again; the bye cards keep their links |

- `tests/layout/weights.json` rewritten from the run (1,095 measured entries). `tests/test_layout_shards.py`: 7 passed. The deal gives each of the eight shards 11.0 minutes of measured test time, before set-up.

## 9.5 The First Deploy Run

Site deploy run 48009362850 (commit 0a5d6b3a, 2026-12-08): unit passed (5.9 minutes); layout shards 2, 3, 4, 6, 7 and 8 passed (12.8 to 15.7 minutes as whole jobs); shards 1 (16.4) and 5 (14.8) each failed one test, so the deploy was skipped. Both tests held an assumption about the data that ended when Week 14 finished; neither showed a fault in the site:

| Test | Assumption | Fix |
|---|---|---|
| `test_look_ahead_storylines` (Home) | Next week is a regular-season week. It is now the first playoff week, which by design has no stakes stories | The test's "ahead" state stops at the last regular-season week (`ahead_week()` in `home_states.py`) |
| `test_against_small_sample` (Player profile) | One Player has an opponent with exactly 3 starts | The test takes the opponent with the fewest starts at 3 or more |

Checked on data rebuilt from the fetched records: the Home and Player tab tests (43 passed), then every test on the "ahead" state with both accessibility tests (7 passed).

## 9.6 The Second Deploy Run

Site deploy run 48014256549 (commit c536aba8, 2026-12-08): every job passed. Unit 4.2 minutes; layout shards as whole jobs 16.0, 15.6, 14.7, 13.7, 14.6, 12.7, 13.2 and 13.8 minutes (shards 1 to 8), all inside the 20 minute limit of 9.4.3.2; deploy 1.3 minutes. `https://fantasyfoosball.net/next/managers.html` then served the Managers page.

## 10 The Owner's Review of the Built Page (2026-12-08)

Four notes, built on this computer after the deploy; not yet committed.

| Note | Built | Requirement |
|---|---|---|
| The Overview is unbalanced, the right side much longer | Card heights were measured in a browser for all 24 current Managers. Before: the right column ran 130 to 620 px longer than the roster. Now: two columns from 1160 px (they were from 1000 px, where roster rows wrap and the roster ran 250 to 420 px long); Club Legends beside a roster of 18 or more Players and across the page below a shorter one, its tiers side by side. After: within 228 px at 1280 px and 203 px at 1160 px | 4.16.4.6 (new) |
| Redraft needs the keeper badge on the roster | A gold KE badge after the name from the Manager file's `keeper_eligible`; on a phone the words "Keeper eligible" in the line under the name | 4.16.4.5.2 (new) |
| Club Legends: remove the "almost" list | The lines are gone. The WAR file still writes `next_tier` (3.3.9.6.1.8), unused by the page | 4.16.4.3 (reworded) |
| Every Season as a line graph with champion and loser icons | A line of final places, 1st at the top; a point a season (blue playoffs, grey missed, a dashed ring for the season in progress); the Champion or Toilet Bowl medal as the point of a season that won one. In a narrow card the labels shorten ("12", "'25") | 4.16.4.2 (reworded), 4.16.4.2.1 (new) |

Checked: the Managers page tests (24 passed), the text fit test in Chromium, WebKit and Firefox (11 passed), then every layout test on the Managers views with both whole-site accessibility tests (59 passed). The whole layout check has not been rerun since these changes. Pictures: session scratchpad `mgr-notes`.

## 10.6 The Deploy Run After the Review

Site deploy run 48073189470 (commit d3dd1f90, 2026-12-08): every job passed. Unit 5.8 minutes; layout shards as whole jobs 15.3, 15.3, 14.8, 13.6, 14.7, 13.7, 18.8 and 13.4 minutes (shards 1 to 8); deploy 0.9 minutes. Shard 7 is 1.2 minutes inside the 20 minute limit of 9.4.3.2: the weights file predates the new and changed tests of section 10, so it is due a rewrite from the next whole layout run.
