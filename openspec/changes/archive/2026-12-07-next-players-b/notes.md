# Notes

## Build Check (Tasks 1.3 and 1.9), 2026-12-07

**Stat keys (1.3):** every key in the NFL number lists and the stat columns is present in both the 2021 and the 2026 stat files for its position (checked by script over weeks 1 to 9). No swap was needed.

**Built files (1.9):**

| Check | Dynasty | Redraft |
|---|---|---|
| Profile files | 1,028 | 1,231 |
| Players with a WAR record | 1,028 | 1,231 |
| Entries in `names.json` | 1,028 | 1,231 |
| Total size | 7.6 MB | 9.7 MB |
| Largest file | 16.3 kB | 19.6 kB |
| Player seasons | 2,802 | 3,641 |

- Total 17.3 MB, under the 25 MB line of design decision 2, so the game lines stay in the one file.
- Mismatches over all 6,443 Player seasons: 0 for WAR, points per game, games, MVP score and WPA against the hub file; 0 where the Seasons rows (Managers and Free agent) do not add up to his games; 0 where they do not add up to his WAR by roster; 0 where the game lines' points differ from his weekly points; 0 seasons without a sentence fact.
- Jahmyr Gibbs, dynasty 2026 (the board's Player): first of 573 Players by WAR, RB1, second in the MVP race, drafted 1.01 in 2023 and graded a Hit, Club Legend, honours All-Rookie 2023, Champion 2023 and 2024, Championship MVP 2024, Second Team 2024, First Team 2025. The numbers moved on from the board (drawn in Week 11) with two more weeks played; ranks and honours agree.
- Sentence rules in dynasty 2026 (facts used): few 251, below 191, rookie 71, starter 55, every_start 44, line 44, missed 37, war_down 15, war_up 9, lead_pos 4, lead_all 1.
- Ratings and tiers for every Player's 2026 are in the scratchpad file `profile-ratings-2026.csv` for the owner.

**Departure from the design:** career WAR on the Summary card is his league career (every stored season), not his WAR on the current roster as the board's label "Career WAR here" read; the spec (3.9.5) asks for the league career.

## Playoff Weeks in the Game Log (Found During Task 4.1)

The WAR records stop at the last regular-season week (Week 14), so the first Game Log had no playoff weeks for the owner's filter (3.9.9.2). The build now adds each later week from the league's `playoff_week_start` that has a score in the stored matchups: the Player's points come from the matchup when he was on a roster and from his stat line in the league's scoring otherwise. WAR, the ratings, the season rows and the health counts stay on the regular season, as the WAR record is; the Game Log and the health grid show the playoff weeks. The build check was rerun: 0 mismatches, total size 19.0 MB (dynasty 8.3, redraft 10.7), largest file 22.0 kB.

## Text Fit Findings (Task 5.2)

1. **False alarm in the measuring tool, fixed in the tool.** `textfit.py` measured the text inside closed tap-to-open rows (`<details>`): browsers keep that text laid out while it is not drawn. The tool now measures a closed row by its summary alone, and the planted-fault test proves both sides (closed: not measured; open: its fault is caught).
2. **Stats table at 768 px, fixed in the layout.** With the longest values and the wide font the 15-column table ran 39.8 px past its card. The stat tables now become tap-to-open rows below 1000 px, not only below 700 px; requirement 3.9.8.2 was reworded to say so.

No `data-fit="over"` mark is used.

## Player Name Links (Tasks 6.1 to 6.5)

**Inventory (6.1).** Every place a Player's name is written on `/next/`, by a search of the page scripts:

| File | Where | Id passed | Inside a card that is a link |
|---|---|---|---|
| `players-awards.js` | Award rows, playoff awards, All-Fantasy teams | `id` | No |
| `players-standings.js` | Table rows and phone rows | `id` | No |
| `players-charts.js` | Top Pickups rows | `id` | No |
| `players-positions.js` | A Manager's best Player | `id` | No |
| `history-overview.js` | Players with the most titles | `player_id` | No |
| `history-records.js` | Record Book Player rows | `player_id` | No |
| `history-drafts.js` | Draft list and table rows, a Manager's best pick | `player.id` | No |
| `history-trades.js` | Assets in a trade row | `pid` | Yes: the row opens the trade |
| `history-trade.js` | Assets on a trade's page and tree | `pid` | Tree cards: yes |
| `week-game.js` | Lineup and bench rows | `player_id` | No |
| `week.js` | The biggest swing on a game card | `player_id` | Yes: the card opens the game |
| `home.js` | Biggest Swings rows | `player_id` | No |

Not linked: names written inside sentences (recap lines, a record card's caption, a champion card's "best Player" line) and names drawn inside charts as SVG text.

**Linked requirements (6.2).** `tools/requirements_impact.py 9.9` and `9.8` list 2.12.2.1.2 (names in the lineup columns), 3.8.13.2 (text shown whole) and the Home and Week card requirements. None changes: a link keeps the name's text, classes and fitting, and the existing page tests run unchanged.

**How it is built, and one departure from the design.** Design decision 9 planned a "stretched link" for cards that are links. Built instead: pages mark a name with the Player's id, and `names.js` turns it into a link once it is in the page. A name outside any link becomes a real link. A name inside a card that is itself a link stays plain text that opens the profile on a click or tap, and the rest of the card opens its own view (9.9.10.1 holds, tested). The difference from the design: inside such a card the name is not reachable on its own from the keyboard. A keyboard user opens the card (the trade, the game) and finds the same name as a real link on that page. Restructuring six kinds of card to stretched links would have changed markup that 90 existing tests select; this keeps every card as it was.

## Layout Shards (Task 8.6)

The shards were round robin over the collection order, which stacked the heavy text fit cases on one shard (22.1 minutes for shard 1 after next-players-a). They are now dealt by measured time: `tests/layout/weights.json` holds the seconds each test takes (written by `tools/layout_weights.py` from one full run), and `tests/conftest.py` deals the heaviest tests first, each to the shard with the least time so far. A test with no measured time counts as the median. Still eight shards; every test still runs exactly once (9.4.3.3, tested), and a new test checks the deal's balance.

## Owner Review, 2026-12-07 (Task Group 9)

1. **Find a Player list hidden.** The top bar clipped its own drop-down list. The bar no longer clips, and it sits above the tabs and cards.
2. **Season total row** (3.9.8.3): a season with two or more rows ends with "Season total".
3. **Week's rank at the position** in the Game Log (3.9.9, 3.9.11.5): 1 plus the Players at his position with more points that week. On rows below 1000 px it takes the fifth column and WPA moves into the opened stat line.
4. **Cards in a row share the row's height.**
5. **Honour medals.** Two boards on the canvas (R12-HonourIcons, then R12-HonourIcons-2 after the owner asked for glossier, coloured, tiered medals). Owner's picks: crests for the Major awards (Champion, MVP, Championship MVP, First Team, Rookie of the Year, on gold), coins for the rest (Second Team and Semi-Finals MVP on silver; All-Rookie Team, Comeback Player, Most Improved and 12th Man each in its own colour), at 32 px. All-Rookie Team is a plain R. Championship MVP was redrawn without the side star, as a football with a star cut into it (my choice; open to the owner). Drawn in `site/next/medals.js`; all original drawings.
6. **Season leads** (3.9.8.4, 3.9.11.8): a Seasons value in which he led every Player at his position is blue and bold, with a line under the table. WAR is drawn like the other values. Read as "at his position", not "of all Players", so that points and points per game are not always a quarterback's; interceptions thrown and points allowed are never marked.

## Accessibility Findings (Task 7.3)

The first whole-site run failed on two points, both fixed:
- **Medal list:** the list items carried `role="img"`, which breaks the list's structure for screen readers. The role moved to a span inside each item.
- **48 px tap areas on phones:** a linked name was too small, and my first fix (padding with a negative margin) laid its tap area over the text beside it. A linked name now has its own 48 by 48 px box on phones and its row grows with it. The ratings' "?" buttons got their 48 px back on phones.

**Cost of the tap areas, for the owner to weigh.** Phone pages at 390 px grew taller where rows hold a linked name:

| Players sub-tab | Before | After | Growth |
|---|---|---|---|
| Awards (one award shown) | 2,444 px | 3,153 px | 29% |
| Standings (10 rows) | 1,507 px | 1,762 px | 17% |
| Charts | 2,422 px | 2,700 px | 11% |
| Positions | 5,044 px | 6,766 px | 34% |

**Owner decision, 2026-12-07:** keep the old phone row heights. Names are links at 700 px and wider only (9.9.10 reworded); on a phone they are plain text and the profile is reached through Find a Player or from a wider screen. The table above is why.

**Season leads, revised by the owner the same day:** interceptions thrown and points allowed are ranked low to high, so the fewest leads; and every lead needs 6 or more weeks played, for the leader and for the Players he is measured against, so a backup with a few games leads nothing.

## Deploy Run After the Push (Task 8.8)

Site deploy run 47923657170 for commit 9ba714e0, 2026-12-07: every job passed and the site deployed.

| Job | Minutes | After next-players-a |
|---|---|---|
| unit | 4.1 | 7.8 |
| layout (1) | 13.8 | 22.1 |
| layout (2) | 11.3 | 15.7 |
| layout (3) | 11.5 | 9.0 |
| layout (4) | 12.7 | 16.9 |
| layout (5) | 15.4 | 8.9 |
| layout (6) | 12.9 | 16.4 |
| layout (7) | 12.3 | 9.2 |
| layout (8) | 12.7 | 15.0 |
| deploy | 0.7 | 1.1 |

Every layout shard finished inside 20 minutes (9.4.3.2): the longest is 15.4, against 22.1 before, with about 60 more tests in the check. The spread is 11.3 to 15.4 minutes, against 8.9 to 22.1 under round robin. The weights were measured before the last tests were added; rerun `tools/layout_weights.py` after the next batch of layout tests.

