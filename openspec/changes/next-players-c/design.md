# Design

## Context

The Player profile at `/next/player.html` has five tabs; Profile and Game Log are built, and League Journey, Against Managers and Compare are greyed-out text (`player.js`, `T.soon`). Each Player has one data file, `site/data/<league>/players/p/<id>.json`, written by `src/ffapp/player_profile.py` (2,259 files, about 19 MB). Board R11-PlayerProfile sketches the three tabs for one running back; this design turns the sketches into rules for every Player.

**What the stored records hold** (probe of 2026-12-07, scripts `probe_players_c.py` and `probe_journey_recon.py` in the session scratchpad):

| | Dynasty (2022 to 2026) | Redraft (2021 to 2026) |
|---|---|---|
| Completed transactions a season | 279 to 415 | 255 to 395 |
| Draft picks stored | 180 (rookie drafts, 36 a season) | 1,008 |
| Players with any event | 613 | 606 |
| Events a Player: median, 90th percentile, most | 3, 11, 33 | 6, 16, 42 |
| Players who ever started | 423 | 511 |
| Managers faced: median, most | 8, 16 | 7, 12 |
| Starts: median, 90th percentile, most | 9, 46, 72 | 10, 51, 81 |
| Roster changes between stored weeks | 2,772 | 4,128 |
| ... explained by a stored event | 2,543 (91.7%) | 3,886 (94.1%) |

The unexplained changes, by kind:
- Dynasty, joins at the start of 2022: 160. The league's startup draft is not stored; these are the opening rosters.
- Redraft, leaves at the start of each season: 41 to 55 a season. Rosters are emptied before the draft; only kept Players stay.
- Dynasty, off-season joins and leaves in 2023 and 2024: 67. Off-season transactions are stored under Week 1 of the new season; the probe's window may have missed some, and a roster that changed Manager shows as a change. Task 1.2 lists each one and settles its kind.
- Dynasty, in season: 2.

**Where each tab's content comes from** (nothing needs a new download):

| Content | Stored source |
|---|---|
| Claims, pickups, drops, trades, bids, failed claims | `data/leagues/<league>/<season>/transactions/week_NN.json` |
| Draft picks, keeper flags | `draft.json` (build), which already applies the configured keepers for 2025 on |
| The trade that moved a pick before the draft | the `trade` field of the pick in `draft.json`; `trades.json` for the trade itself |
| Awards and All-League places | `awards.json` (build) |
| Titles | `roster-war.json` (build), as the top bar's medals use |
| Weekly rosters and starters | stored matchups, through `managers.roster_weeks` and `managers.started_weeks` |
| Games, opponents and results | the Meaningful Games of `league_records.py` (4.8.1): regular season, winners bracket on the path to the title, championship, 3rd place game, and the toilet bowl path where the league has one |
| Compare values | the compared Players' own profile files |

## Goals / Non-Goals

**Goals**
- The three tabs read the Player's one file; Compare reads one more file for each added Player.
- Every number is reconciled against a record built by another path (weekly rosters, Game Log, the Profile tab).
- Small samples are labelled where they are shown.
- The page says what it does not know in a line of text.

**Non-Goals**
- A week-by-week chart on Compare (owner: not needed, 2026-12-07), and career comparisons.
- New measures: Compare shows the measures the Profile tab already has. Three of them gain a percentile (3.9.11.11).
- Changes to how trades, drafts, awards or WAR are worked out.
- Manager pages (next-managers). A Manager's name links where a `/next/` page for him exists today (the History page for a former Manager) and is plain text otherwise.

## Decisions

### 1. Tabs and the Address

`tab=` gains `journey`, `against` and `compare`. `T.soon` and the `is-soon` style are deleted. The season picker in the tab row is shown on Profile and Game Log only: the Journey and Against Managers cover every season, and Compare has a picker in each column.

New keys: `sort=` on Against Managers (`points` by default, left out of the address; `starts`, `ppg`, `usual`, `record`, `manager`), and `vs=` on Compare, two places separated by a comma, the left column then the right, each empty or of the form `<id>` or `<id>:<season>` (`vs=,4034` fills the right column only; `vs=9221:2024` on Player 9221 sets him beside himself). An entry that names an unknown Player or a Player of another comparison group, and any third entry, is dropped without an error. The middle Player's season is `season=`.

### 2. Journey Events Come from the Raw Transactions

A new module, `src/ffapp/player_journey.py`, reads the stored transactions, not the Managers export's moves: the export is cut by Manager and season and drops the timestamp and the transaction id, and the journey needs both (order within a week, the link to the trade).

Event kinds and their sources:

| Kind | Source | Carries |
|---|---|---|
| `pick` | the pick's `trade` in `draft.json` | season of the trade, the Manager who got the pick, round, the trade's id |
| `draft` | `draft.json` pick, not a keeper | season, pick label, Manager, grade (Hit, Bust or none), ADP rank |
| `keeper` | `draft.json` pick marked keeper | season, Manager |
| `claim` | a completed `waiver` transaction's add | date, week, Manager, bid, other bidders |
| `pickup` | a completed `free_agent` or `commissioner` add | date, week, Manager |
| `drop` | a completed drop outside a trade | date, week, Manager |
| `trade` | a completed `trade` | date, week, from, to, the trade's id |
| `award`, `team`, `title` | `awards.json`, `roster-war.json` | season, the honour kind |
| `opening`, `joined`, `left` | the weekly rosters, where no event explains a change | season, week, Manager |

A drop and an add of the same Player in the same transaction by two Managers cannot happen outside a trade; a drop followed by another Manager's claim stays two events.

**Order.** Events sort by (season, phase, timestamp). Phases in a season: pick trades and transactions before the draft by timestamp, the draft and keepers at the draft's start time, in-season transactions by timestamp, then the season's honours and title after the last week. Honours are written only for a finished season, as the top bar does.

**Dates.** A transaction shows its month and year and its week ("Oct 2026, Week 6"). A draft shows "2023 draft". An honour shows its season.

### 3. Reconciling the Journey with the Weekly Rosters

The weekly rosters are the independent record. A *stint* is a run of consecutive stored weeks on one Manager's roster. The build walks each Player's stints and events together:

1. A stint must begin with an event that puts him on that Manager's roster (`draft`, `keeper`, `claim`, `pickup`, `trade`) dated after the previous stint ended and no later than one week after the stint's first week.
2. Where none exists, an unrecorded-change event is written: `opening` when the stint starts in the first stored week of the league's first season, `joined` otherwise.
3. Where a stint ends before the league's latest stored week, with no `drop` or `trade` event and no later stint, a `left` event is written. In redraft, a stint that ends with the season's last week is not a change: the rosters are emptied for the draft, and the journey says nothing unless he was kept.

`test_journey_agrees_with_rosters` runs rule 1 over every Player in both leagues and fails on a stint with no event. The count of unrecorded-change events for each league and kind is written to `notes.md`, and the test holds each count at or below the measured one, so a later data problem shows as a rise.

*Alternative:* build the journey from the stints alone. Rejected: the rosters cannot tell a claim from a trade, and hold no bids.

### 4. The Record Against Managers

For each Meaningful Game (4.8.1, the list `league_records.py` already builds; owner decision 2026-12-07), each Player in a roster's `starters` gets a game against that roster's opponent: his points from the matchup's `players_points`, the Manager he played for, his team's result, and the game's kind (Playoffs, Championship, 3rd Place, Toilet Bowl) where it is a bracket game. Placement games for other places are left out, as in the league records; the tab's first line names what is counted.

The file holds, for each opponent, the list of games. The page works out starts, points and points per game from the list. Two values come from the build because they need his season averages:
- **Difference from his usual game:** for each game, points less his points per game that season (the `ppg` of that season in his file, which counts every week he played, started or not). The Manager's value is the mean of the differences, to 0.1. Worked example in `Calculations.txt` section 35.
- **Record:** wins, losses and ties of his team in those games.

**Sample size.** The probe shows 1 to 7 starts against a Manager. Rows with fewer than 3 starts print points per game and the difference in the muted text colour with "small sample". The difference is drawn with a sign and the better or worse colour (9.9.4) at 3 starts or more only.

**Check.** A season's points over all opponents equal the sum of `pts` over his game lines in the same weeks where `started` is true (3.9.11.10.2). The game lines come from the WAR records and stat lines; the record against Managers comes from the matchups' `players_points`. A mismatch above 0.05 fails the build's test and is investigated, not rounded away.

*Alternative considered:* rank by points per game with a 3-start floor. The owner chose total points with context (2026-12-07).

### 5. Against Managers Table

Columns: Manager (Team Name above the Manager's name, as on the Players page), Starts, Points (number and bar; the bar's full length is the largest total), Per Game, vs Usual, Record. The heading of each column is a button; the sorted one carries `aria-sort` and an arrow. Default order: points, highest first; ties by starts, then name.

At 700 px and wider it is a table, so `aria-sort` sits on real column headings; a button in each row opens the games list (season, week, points, "for" Manager, result, the bracket game's kind), newest first, in the row below. Below 700 px each Manager is a `<details>` row whose summary shows Manager, Starts and Points; the opened part begins with Per Game, vs Usual and Record (3.9.10.2), and a "Sort by" list stands in for the three headings that are out of view.

### 6. Compare

Laid out after the Baseball Savant comparison tool the owner supplied (2026-12-07); drawn on board R13-ProfileTabs.

**Groups.** `QB`; `RB`, `WR`, `TE`; `K`; `DEF`. The search reuses Find a Player's list (`players/names.json`) filtered to the group. It includes the profile's own Player, so he can be set beside himself in another season (owner: a valid use).

**Columns.** Three, side by side: left, middle, right. The profile's Player is always in the middle. An empty outer column holds a search; a filled one holds the picked Player. Each column head, centred: photo or logo in a circle, name (a link to his profile at 700 px and wider), a season picker, position and NFL team, and a Remove button for a picked Player (accessible name "Remove <name>"). A picker opens on the league's current season where he has it and it is not already shown for him, and on his latest season not yet shown otherwise. The middle Player's picker is the page's `season=`.

**Rows.** A right-aligned name column, then one cell a Player. Three groups, each under a heading with an icon:
- *Value:* WAR, win probability added (only where every compared season has it), season points, position rank.
- *Scoring:* points per game, floor, ceiling, consistency, weeks played.
- *Stats:* the stat columns shared by the compared positions (the intersection of each position's `columns`), from `totals`.

**Cell.** A track; a bar whose length is the Player's percentile for the measure that season against the qualified Players at his position (6 or more weeks played); and the value itself in a bubble at the bar's end (owner decision at the wireframe review). The bar and bubble take one colour from the percentile: `--pct-low` at 0, `--neutral` at 50 and `--better-3` at 100, mixed in OKLab by the stylesheet (`color-mix`). The three tokens share one lightness (0.62), so the bubble's dark text (`--ink-on-light`) keeps 4.5:1 and the bar keeps 3:1 on its track at every step (checked in `tests/test_colour_contrast.py`). A bar has a least length that holds its bubble. The accessible text of a cell is the value and the percentile in words.

The percentiles for the rating measures are in the file already. The build adds them for season points, position rank and each stat total (3.9.11.11), with the same pool and the same reversal for fewer-is-better measures. A Player with fewer than 6 weeks played has no percentile: his values sit on empty tracks with "too few weeks for a percentile" under his season picker (3.9.16.7).

**Best value.** Bold on the best raw value in a row (the lowest for consistency, position rank at one position, and the fewer-is-better stat columns). Colour is taken by the percentile, so the mark is weight alone. Equal best values are not marked. Position ranks of different positions are not marked.

**Loading.** One request for each added Player's file (none when he is the profile's Player). A file that fails to load shows "Could not load <name>" in his column with a Remove button; the other columns are drawn.

*Alternatives:* any Player against any other (the first proposal): the owner chose groups. Bars measured against the picked Players (the owner's first answer): replaced at the wireframe review by percentile placement, which also lets a rank be drawn. A percentile number in the bubble, as on Savant: the owner chose the value. Savant's red for good: this site's rule is blue for better (9.9.4). Four columns, as on Savant: the owner kept three.

### 7. Phone Layouts

- Journey: date above text, one column (3.9.10.1).
- Against Managers: three columns in the row, the rest behind the tap (3.9.10.2).
- Compare: the three columns stay side by side; the name column goes, and each measure's name sits on a line above its three cells (3.9.10.3). Heads show a 44 px picture, the short name and the season picker; every control is 48 px high.

### 8. File Size

Events are about 80 bytes each and games about 60. At the 90th percentile (16 events, 51 starts) a file grows by about 4 kB; at the median by under 1 kB. Estimate for both leagues: 2 to 3 MB on 19 MB. Task 1.8 measures it. If the total passes 25 MB (the line set in next-players-b), the journey and the record move to a second file loaded when one of the two tabs opens.

### 9. Text Fit and States

`tests/layout/player_states.py` gains: a Player with the longest journey (a defence in redraft), a Player with a traded pick and titles, a Player never rostered, a Player who never started, a row with one start, a Compare of three Players with the longest stored names, a Compare with a Player of fewer than 6 weeks played, a Compare with only the left column filled, a Compare of one Player in three seasons, and a Compare where one picked Player's file fails to load. `test_profile_text_fit` (3.9.12) runs over the three new tabs in these states at every standard width.

### 10. Layout Check Run Time

About 35 new layout tests. After they pass, the whole layout check is run once with every duration printed and `tools/layout_weights.py` rewrites `tests/layout/weights.json`, as its header says. The Site deploy run after the push is read to confirm every shard is inside 20 minutes (9.4.3.2).

### 11. Documents

Feature docs affected: `docs/player-profile.md` (three tabs, the new module, the reconciliation checks; diagram redrawn by `tools/player_profile_diagram.py`). `docs/next-site.md` gains one line for the new script files. No other feature doc is affected. `Calculations.txt` gains section 35. The glossary gains Journey and Stint.

## Risks / Trade-offs

- **Off-season changes with no record (67 in dynasty)** → Task 1.2 lists each before any page code is written; if a rule explains them (a roster that changed Manager, a transaction stored under another week), the rule goes into the build and the count drops. The rest are stated lines.
- **A stated line reads as a fault** → the wording says what is known ("On the opening roster of ...") and that no record is stored; the owner reviews the lines in task 2.5.
- **Totals against Managers favour the Manager met most often** → starts and points per game sit beside the total, and any column sorts.
- **Bars of two positions side by side** (a wide receiver's carries rank high among wide receivers) → the value is in the bubble, and a line under the table says each bar is the percentile at the Player's own position.
- **Compare makes up to two more requests** → files are about 8 kB each; a failed one does not block the others.
- **Layout shard time** → weights measured again (decision 10).

## Open Questions

None. The owner settled these on 2026-12-07: a season picker each, opening on the current season; the profile's Player in the middle with a search on each side; Meaningful Games for the record against Managers (decision 4); no week-by-week chart; and, at the wireframe review, Compare after the Baseball Savant tool with bubbles placed and coloured by percentile, the same Player allowed in other seasons, three columns (decision 6).
