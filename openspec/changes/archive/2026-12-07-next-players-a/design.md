# Design

## Context

- `site/next/players.html` is a placeholder inside the `/next/` shell (`shell.js`, `tokens.css`, `shell.css`). The History page (`history.js` and its part files) is the model for a page with sub-tabs, address state and a league switch.
- The build already writes what most of the hub shows: `awards.json` (five leaders an award, teams, playoff awards, Manager of the Year; 3.7, 4.15), `war/<season>.json` (season WAR, games, points, Manager), `positions/<season>.json` (the Positions charts), `managers.json` (each pickup with its WAR).
- What the hub needs and no file holds: a Player's points week by week, his spread, his season WPA, the MVP score for Players outside the first five, the top pickup lists in one place, and the age curves. The board's numbers came from a script that read 12 week files.
- Stored WAR records (`data/war/<league>/<season>.json`) hold each Player's weekly scores for every season. WPA is in the week files, which exist for 2026 only.
- Charts at `/next/` use Observable Plot through `charts.js` (9.9.8). Player names use `names.js` (`nameHtml`, `fitNames`; 9.8).
- The Trades tab holds the filter-and-sort list and the "?" explanation (`helpHtml`) inside `history-trades.js`; the owner asked for both to be shared pieces in this change.

### Longest Values in the Stored Data

Measured over both leagues, every season:

| Slot | Longest stored value | Characters | On the board |
|---|---|---|---|
| Player name | Marquez Valdes-Scantling, Dorian Thompson-Robinson | 24 | 18 |
| Player name, short form | M. Valdes-Scantling | 19 | none |
| Defence | Washington Commanders | 21 | 17 |
| Manager name | micaelaconnors, Hildebrand009 | 14, 13 | 12 |
| Team Name | Olivia Culpo's Husband | 22 | not shown |
| MVP score | 10.65 (2022) | 5 | 4 |
| Most Improved | "+2.29", "-0.30 to 0.90" | 5, 13 | same |

Half of all Player names are 13 characters or fewer, 90% are 17 or fewer and 99% are 21 or fewer.

## Goals / Non-Goals

**Goals:**
- The hub as drawn on R11-PlayersHub (700 px and wider) and PH-Players (phones), from real data, for both leagues and every stored season.
- Text that cannot leave its card or run into other text, proven in a browser at seven widths with the longest stored values.
- One data file a season for the page.
- The Trades tab's list and "?" pieces shared, with the Trades tab unchanged for the visitor.

**Non-Goals:**
- The Player profile, and links from Player names to it (next-players-b). Names are plain text in this change.
- Pickup, Steal, Bust and Trade of the Year, and "Manager killers" (next-managers).
- The Pick Values page. It stays on the current site; where it lives at `/next/` is a cutover item.
- Applying the text fit test to the other `/next/` pages. The helper is written so it can be pointed at them later.
- Any change to how awards, WAR or WPA are worked out.

## Decisions

### 1. One Hub File a Season, Built by a New Module

`src/ffapp/players_hub.py` builds, and `export.py` writes after the awards export:

- `site/data/<league>/players/<season>.json`: `{league_key, season, status, through_week, weeks, has_wpa, players[]}`. Each Player: `id, name, position, team, manager (user id or null), games, points, ppg, war, mvp_score (null for DEF and K), spread (null under 2 weeks played), wpa (null without WPA), weekly (points by week, null where he did not play)`.
- `site/data/<league>/players/index.json`: `{seasons[], pickups: {all_time[], by_season{}}, age_curves: {QB[], RB[], WR[], TE[]}}`, each age point `{age, ppg, n}` (points per game; revised 2026-12-07).
- A `players` entry for each league in `site/data/index.json`, `null` when nothing was built (3.8.12).

The MVP score calls `awards.mvp_scores` so the two files cannot disagree (3.8.11.5). Weekly points come from the stored WAR records; WPA from the season's week files.

*Alternative:* have the page read the week files and work the numbers out in the browser. Rejected: 17 downloads, and the calculations would then live in JavaScript outside `Calculations.txt` and the unit tests.

About 573 Players and 17 weeks give a file near 120 KB a season; only the picked season is downloaded.

### 2. Four Sub-Tabs on a Phone; Overview and Positions When Wide

Revised 2026-12-07 on the owner's review: a sub-tab that only scrolls the page it is already on is not a tab. Below 700 px the strip reads Awards, Standings, Charts, Positions and each shows its own sections. At 700 px and wider Awards, Standings and Charts are sections of one page under one sub-tab, Overview; Positions is its own view at every width. A phone's link with `tab=standings` opens the Overview page when wide.

*Earlier decision, replaced:* four tabs at every width, three of them scrolling one page.

### 3. One Season Picker for the Page

The board draws a season picker in three panels. The page has one, beside the sub-tabs, kept as `season=`. Age Curves and the all-time pickup list do not follow it and say "All Seasons" in their headings.

### 4. Explanations Behind "?", Not Under Every Title

The board prints a sentence under each card title. Following the owner's standing guidance (headers first, then legend or hover, then a link), each award card and chart title carries the shared "?" control with that sentence, and the section headings keep one line. This removes about 15 wrapped captions, which is also the largest single source of fit risk on a phone.

### 5. Fit by Construction, Then Measured

Rules every Players stylesheet rule follows:

- **Grids, not floats or absolute positions.** Every row is a CSS grid whose text tracks are `minmax(0, 1fr)` and whose number tracks are sized in `ch` from the widest stored value (table above) plus one character.
- **Player names:** `nameHtml` and `fitNames`, on one line; the short form when the full name does not fit; a short form that still does not fit wraps onto a second line (9.8). Rows have a minimum height, not a fixed height, so a wrapped name pushes its row taller and moves nothing sideways.
- **Manager names and labels:** `overflow-wrap: anywhere`, never `nowrap`, in any track that can be narrower than its longest value.
- **No ellipsis and no clipping:** `text-overflow: ellipsis` and `overflow: hidden` are not used on text elements of this page (3.8.13.2).
- **Numbers:** tabular figures, right aligned, in fixed `ch` tracks, so columns line up and a wider value cannot push its neighbour.
- **Pills** (position, Winner, Lead) are `flex: none` and sit after the name; the name track gives way, the pill does not shrink.
- **Chart text:** axis ticks and the key only inside the plot. Line charts carry no written labels on the lines; each position's leading value is in the key (3.8.6). Steady or Streaky writes at most five names, placed by a function that drops any label whose box would cross another label, a tick or the plot frame (3.8.13.1); every dot still names its Player on hover, focus and tap (3.8.7.1).

### 6. The Text Fit Test

`tests/layout/textfit.py` holds one browser script and three assertions, used by `tests/layout/test_next_players.py`:

- **What is measured:** for every visible element that directly holds text, and every SVG `text`, the rectangles of the drawn text itself (a DOM `Range` over its text nodes), not the element's box.
- **Inside its card (3.8.13):** each rectangle lies within the nearest ancestor marked `[data-card]`, to 0.5 px. Text in a scroll box is compared with the box.
- **Clear of other text (3.8.13.1):** no two rectangles from different elements share more than 0.5 px in both directions. Ancestors and descendants are not compared with each other.
- **Shown whole (3.8.13.2):** no text element has `scrollWidth` greater than `clientWidth` by more than 0.5 px, a computed `text-overflow: ellipsis`, or a line clamp.
- **Failure message:** names each offending text, its card and by how many pixels, so a failure in CI can be fixed without a screenshot.

**Cases:** the four sub-tabs, plus the phone award picker on each award, at the seven standard widths in Chromium, and at 440 and 1280 px in WebKit and Firefox. Each case runs twice: stored data with the normal font, and the "longest" state with the wide font (`WIDE_FONT`, the Linux runner's metrics).

**The "longest" state** (`tests/layout/players_states.py`, in the manner of `history_states.py`): the hub, awards, positions and Manager files are served with every Player named "Marquez Valdes-Scantling" (defences "Washington Commanders"), every Manager "micaelaconnors", every score "10.65", every gain "+10.65" and every range "-10.65 to 10.65".

*Alternative:* compare screenshots with the board. Rejected: it flags every pixel of difference, needs a stored picture for each width and engine, and says nothing about data that is not in the picture.

### 7. Shared List and Help Pieces

- `site/next/help.js`: `helpHtml` and its open, close and placement behaviour, moved from `history-trades.js`. Class names stay (`tx-help`, `tx-tip`) so the Trades, Trade and Drafts styles and tests keep working.
- `site/next/list.js`: the picker (`rb-select`), the segmented buttons (`rb-seg`), the sortable header and "show more", as functions that return HTML and a single `wireList(root, onChange)`. The Trades list and the Drafts table call them.
- The shared styles move from `history-trades.css` to `shell.css`.

The move is a refactor: no History requirement changes, and the History layout tests are run unchanged as the proof.

### 8. Positions Read the Existing File

`players-positions.js` draws `positions/<season>.json` with Plot: one chart a position, a row a Manager, dots on a shared points-per-game axis, the replacement line, taxi and injury markers. Dots that would cover each other are offset as on the current site (3.1.9). Each dot is focusable and opens the shared note. Charts are two across at 1000 px and wider, and one across below.

### 9. Address State and Files

- Address keys: `league`, `tab`, `season`, `award` (phone award picker), `pos`, `mgr`, `held` (`all`, `rostered`, `free`), `q`, `sort`, `dir`, `measure` (`war`, `wpa`), `rows`.
- `players.js` owns state, the address and loading; `players-awards.js`, `players-standings.js`, `players-charts.js` and `players-positions.js` each return HTML for their sections; `players-text.js` holds every string with a copy ID (from NX-733); `players.css` holds the layout. Every new reference carries `?v=__BUILD__`.

### 10. Feature Docs

- New `docs/players-hub.md` (Code, Runs, Tests; Diagram; sources, storage, calculations, where it shows; Keeping This Document Current) with `tools/players_hub_diagram.py`, registered in `tests/test_feature_docs.py` with `players_hub.py` and the `players*.js` files.
- `docs/next-site.md` gains a Players section and the shared `list.js` and `help.js`; its diagram is redrawn.
- `docs/player-awards.md`: "where it shows" now names the Players page; its diagram is redrawn.
- `Calculations.txt` section 33, Players Hub Measures: spread, season WPA, age curves, pickup lists.

## Risks / Trade-offs

- **The change is large** (a page with four sub-tabs, a build export and a new kind of test). → Tasks are grouped so each group ends with passing tests; Positions is the last site group and can be split off into its own change with no rework if the owner prefers.
- **Layout check run time.** About 90 more page loads. → The cases are spread across the eight shards by the existing rule (9.4.3.3), and the task list checks the 20-minute limit (9.4.3.2) on the first CI run.
- **The text fit test could flag harmless contact** (a superscript, a label inside a bar). → The 0.5 px tolerance, and an explicit `data-fit="over"` mark for text meant to sit on a bar, listed in the test so the exemptions can be counted.
- **Age curves from five seasons are thin.** Some ages have few Player seasons, and a league's curve reflects who was rostered. → Ages under five Player seasons are left out, and each point carries its count for the hover note. The limits (8 games, 5 Player seasons) are open to change once the owner sees the first drawing.
- **Wrapped names make rows uneven.** A 24-character name at 360 px can take two lines. → Accepted: the Player name standard prefers a taller row to a cut name; number columns stay aligned because they are fixed tracks.
- **Pickup WAR counts every roster week**, while Manager of the Year counts started weeks (owner decision 2026-12-02). → The list shows the top five only, where the two measures differ little; the "?" says which is shown. Changing it is one line in the build.
