# Design

## Context

- **The shell** (`site/next/shell.js`) loads the index, the league export and the games index, then calls each page's `onShell(fn)` callback. It calls it again whenever the update check swaps in newer deployed data or a live bundle (`site/updates.js` puts bundle files into `fetchData`'s overlay). On Week it sets `week` from `?week`, or the current week.
- **Week files** (`site/data/<league>/games/week_NN.json`) hold everything the page shows:
  - per game: `key` ("8-12"), `state` (card state), `bracket`, `winner`, `leader`, `hist` (start, width, two share lists);
  - per team: `display_name`, `team_name`, `points_so_far`, `actual`, `mean`, `win_prob`, `to_play`, `lineup_choices`, `lineup` (slot, name, position, projected, status, points, clock, kickoff, wpa), and `bench` with `ir_known` (week-data);
  - per week: `kind`, `live`, `playoffs`, `generated_at` and `byes`.
- **The league export** gives each team's record, Playoff Forecast and `colour` slot (next-foundation).
- **Shared pieces:**
  - `charts.js` has `plotDefaults`, `token` and `managerColour` (Observable Plot 0.6.16 is vendored);
  - `timeline.js` already uses the Live rule (states `scoring`, `bench_only`).
- **Name fitting:** the current site's helpers (`shortPlayerName`, `nameAttrs`, `fitNames` in `site/games.js`) are private to that file.
- **Card states:** the 11 states and their chip rules are the current Games page's (2.10, 2.1.19).

## Goals / Non-Goals

**Goals:**
- One page file and two small scripts, each under about 400 lines, so later changes can read them cheaply.
- No backend change: every value is read from the week file and the league export.

**Non-Goals:**
- The recap, the Forecast movement chart, the season grid and the bracket diagram (`next-week-final` and its boards).
- The Model view.
- Earlier seasons' weeks.
- The Live badge timeout (still open on the Decisions board).

## Decisions

### 1. One page, two views, CSS decides the layout
`week.html` holds the timeline, a header (title, Live badge, time of the data), `#game-list` and `#game-view`. Both are always drawn.
- At 1000 px and wider, a two-column grid shows both. The list column is about 400 px; the view takes the rest.
- Below 1000 px, `body[data-view="list"|"game"]` shows one of them.
- The open game is `?game=<key>`.
  - At 1000 px and wider with no `game`, the first game in the list is shown, and the address is not rewritten.
  - Below that, no `game` means the list.
- A card is a real link (`week.html?league=…&week=…&game=8-12`). The click is handled with `history.pushState`, and `popstate` redraws, so Back works and a link can be opened in a new tab (2.12.3.1).

**Alternative:** separate `game.html`. That would load the week file twice, and the desktop two-pane view would need both pages at once.

### 2. Files
- **`week.js`:**
  - fetches the week file;
  - sorts games (`|win_prob − 0.5|`; finished weeks by kickoff win probability);
  - draws the header, the cards, the playoff groups and bye cards;
  - handles routing and the redraw on update.
- **`week-game.js`:** exports `renderGame(container, game, ctx)`, which draws the scoreboard, starters, benches, lineup choices and score ranges.
- **`names.js`:** a short port of the current site's name fitting (full name, else "A. St. Brown", a defence by its nickname, tooltip, refit on resize). The old site's copy goes at cutover.
- **`week.css`:** the page's styles. All colours come from `tokens.css`.

### 3. Lineups side by side
- One CSS grid per row with five columns: name cell | points | slot | points | name cell. The slot labels are QB, RB, WR, TE, FLX, DEF, K.
- The right-hand name cell is mirrored. Each name cell has three lines:
  - the name, with a green playing dot while the Player's game is in progress;
  - "Proj 12.5", plus the kickoff time while his game is scheduled;
  - the win probability added bar with its value.
- The same grid is used at every width. Above 1000 px the bar is wider (120 px against 64 px) and the name line has more room.

**Bars:** a 1 px centre line. The fill width is `min(|wpa| / 0.4, 1) × half`, blue (`--better-2`) to the right and red (`--worse-2`) to the left (2.12.2.1.1). The value reads "+35" or "−12". A starter with no value yet gets the centre line only.

**Benches:** the same columns, one `<details>` per group (Bench open, IR and Taxi closed). Rows pair the two teams by index. A team with `ir_known: false` shows a line in place of its IR rows (2.12.2.2.1). Open or closed groups are remembered across redraws by group key.

### 4. Cards
Each card is a link with:
- two rows: Manager colour tick, name, dots, score;
- the projected final, right-aligned;
- a win bar (blue share = first team's win probability, red the rest) with the percentage;
- the biggest-swing line: the starter with the largest |wpa| across both lineups, "Blake Corum +35", or nothing before kickoff.

**Dots:** one per starter in lineup order, in the position colour, filled when the status is in progress or final. They are shown only in states with games under way or over; F1, F2 and C have none (2.12.5.1).

Before kickoff, scores read the projected means, and the win bar is the Forecast's.

### 5. Chips and states
A table keyed by `game.state` gives the chips for both card and view (2.12.5). It mirrors `CARD_LOOK` in `site/games.js`, so both pages say the same. Chip text gets copy IDs.
- **P1/P2 next kickoff:** the earliest `kickoff` among unplayed starters of both teams, formatted in the visitor's time zone.
- **Live badge:** shown when any game is `scoring` or `bench_only`, the same set as `timeline.js` (imported from there, not copied).
- **Time of the data:** the week file's `generated_at`, with `Intl.DateTimeFormat` to the minute.
- **Finished weeks:** final scores, plus an "Upset" chip when the winner's `win_prob` (kickoff) is under 0.5.

### 6. Score ranges
A Plot area chart of the two `hist` share lists, in Manager colours (the second dashed), with rule marks at each projection (live) or final score (finished). It uses `plotDefaults()` and `gridMark()` from `charts.js` (9.9.8). If the chart cannot be drawn (no `hist`), the section is left out rather than drawn empty.

### 7. Live redraw without a jump
The `onShell` callback re-fetches the week file (the overlay answers with the bundle copy) and redraws the list and the view into the same containers. To keep the scroll position:
- remember `scrollY` and the open game key;
- redraw;
- restore `scrollY` when the document height allows;
- keep focus on the same element by `data-focus-key`.

A card that moves to the top on re-sort is not focused or scrolled to. A redraw finishes in one animation frame, well within 2 s (2.12.4).

### 8. Playoff weeks
Games are grouped by `bracket`, in the order winners, losers and consolation. The headings are Playoffs, Toilet bowl and Consolation (the league's `toilet_bowl` flag decides the second name). Bye cards come from `byes`, each with seed and Manager. Projected playoff games (`projected: true`) carry their pairing frequency, as the current page does.

### 9. Tests
`tests/layout/test_next_week.py` runs two kinds of test:
- **On the built data** (dynasty, the current week and a finished week): list, view, side-by-side rows, names, layout by width, address, arrows, playoff week, upcoming week.
- **On a states fixture:** `tests/layout/game_states.py` already builds a week with one card in every state. A `install_next(page)` variant serves it at the next page's data path, for chips, dots and the Live badge. A live-bundle test reuses the relay stub in `tests/layout/conftest.py`.

The views (`next-week` list, `next-week-game`) and controls (cards, All games, previous/next game, bench groups) join `tests/layout/controls.py`, so the existing every-control, layout and accessibility checks cover them at every width and in all three engines.

## Risks / Trade-offs

- **[Side-by-side at 360 px]** Each name column is about 105 px. → Name fitting (2.12.2.1.2) shortens names; the meta line is 11 px; a test checks nothing is cut off and no row scrolls sideways at 360 px.
- **[Duplicated chip and name rules]** Both pages hold the same rules until cutover. → Both read the same week-file fields, and the states fixture checks the new page against the same expectations table.
- **[Layout check time]** New views add browser tests to the sharded run. → About 2 views × 11 widths and engines; the 8 shards absorb it. Timing is noted after the first push.
- **[Bundle and deployed data disagree]** The overlay can briefly differ. → The page always draws whatever `fetchData` returns, as the current site does.

## Migration Plan

Additive: only `site/next/` and tests change. The current site is untouched. Rollback is a revert.

## Open Questions

- Whether the desktop list should also show the swing line at 1000 to 1200 px, or drop it to keep cards short. This is settled by eye on the first build, within the tests' limits.
