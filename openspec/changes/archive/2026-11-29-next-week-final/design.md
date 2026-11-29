# Design

## Context

- **The Week page** (`next-week-live`):
  - `week.html` has the header, `#game-list` and `#game-view` inside `.week-panes`.
  - `week.js` loads the week file through `onShell`, orders the games, draws cards and routes with `?game=`.
  - `week-game.js` draws one game, including the score ranges, which already mark final scores on finished weeks.
  - At 1000 px and wider, `.week-panes` is a two-column grid. Below that, `body[data-view]` shows one pane.
- **The recap** (`recap-engine`):
  - `site/data/<league>/recaps/week_NN.json` holds `lead`, `stories`, `findings`, `awards`, `records_held`, `season_best_players` and `movement` (regular season only);
  - `recaps/index.json` lists the weeks;
  - `site/next/recap-text.js` exports `storyText`, `awardText`, `TAG_TEXT`, `RECORD_TEXT` and `BEST_PLAYER_TEXT`.
- **Playoff data:**
  - Week files 15 to 17 hold the championship games with `bracket`, `round`, `match`, `seeds`, `place`, `projected`, `frequency`, `winner` and `teams`, plus `byes` with seeds.
  - The consolation and toilet bowl games appear in the week files only once Sleeper schedules them.
  - The league export gives each team `playoffs`, `bye`, `semifinal`, `final` and `title`, plus `playoff_teams` and `playoff_weeks`.
- **Tokens and charts:** `--gold` and `--silver` (medals), `--better-*` and `--worse-*`, and Manager colours by `colour` slot (`managerColour`). `charts.js` has `plotDefaults` and `gridMark`.

## Goals / Non-Goals

**Goals:**
- Two new modules, each under about 300 lines, called from `week.js`. `week.js` itself grows by only the loading and the layout switch.
- The page fetches only small files on top of today's: one recap file, and on playoff weeks the other playoff week files.

**Non-Goals:**
- Earlier seasons (owner, 2026-11-29); their own data change adds week files and recaps.
- The win probability added baseline fix.
- A link to the record book, which arrives with History (`next-history-a`). The band names the records and does not link yet.
- The Live badge timeout.
- Projected consolation or toilet bowl pairings before Sleeper schedules them.

## Decisions

### 1. Where the recap goes
`week.html` gains `<section id="week-recap">` and `<section id="week-bracket">` above `.week-panes`, so the bracket has the full width.
- `week.js` sets `body[data-kind]` from the week file (`final`, `live`, `upcoming`).
- **Below 1000 px:** the recap shows only in the list view (`data-view="list"`), so a game page starts with its scoreboard.
- **At 1000 px and wider on a finished week** (`data-kind="final"`), CSS changes `.week-panes` to one column:
  - `#game-list` becomes a horizontal row of result cards, `position: sticky` under the header. On a playoff week it may wrap to two rows.
  - `#game-view` takes the full width below.

  Live and upcoming weeks keep the two panes. The change is CSS only, so routing, focus and the redraw are untouched.

**Alternative:** keep two panes under the recap. That is rejected because the board gives the full-width game room for both lineups, bars and ranges without crowding.

### 2. Loading
On a finished week, `load()` fetches `recaps/week_NN.json` alongside the week file through `fetchData`.
- **Missing file (404):** the recap slot shows the "being written" line (2.12.7.1).
- **Updates:** the recap is redrawn only when the week number changes or a newer deployed version arrives. The live bundle carries no recap, and a live week has none.

### 3. `week-recap.js`
It exports `renderRecap(container, recap, ctx)`, laid out as board R4-WeekFinal. `ctx` carries `names`, `colourOf`, `nameOf` and `playoffTeams`.
- **Top:** two columns at 1000 px and wider. Below that, they stack.
  - **Left:** the lead (`storyText(lead)` as an `h2` and a paragraph) and six award cards, 3 × 2 (2 × 3 below 700 px). Each card shows:
    - the title, with the tag pill at the right (gold with dark text for League record, silver for Season best);
    - the value in the display face. Best Player and Costliest Player put the Player's name in the value ("Dak Prescott 37.9"). Costliest Player is in `--worse-2`, and Best lineup choices in `--better-2` when positive;
    - the Manager with a dot in their colour.

    The award's sentence from `recap-text.js` becomes the card's tooltip.
  - **Right:** the movement chart, one HTML row per Manager:
    - grid of name | track | after % | change;
    - the track is positioned in percent on a fixed 0 to 100% scale;
    - a grey dot (`--neutral`) for before and a white dot (`--ink`) for after, joined by a `--better-2` or `--worse-2` line;
    - rows sort by after value, with a dashed rule after row `playoffTeams`;
    - `role="img"` with an `aria-label` that lists each move.

    **Why not Plot:** dumbbell rows aligned with names are simpler as HTML. They take their colours and type from the tokens (9.9.8). The board's caption under the chart is left out, by the rule that charts explain themselves.
- **Stories:** two `article`s side by side.
- **Record line:** one band.
  - When the week set a league record, it shows a gold League record tag and "Jdeguire's 38.7 is the lowest score in league history. This season now holds five of the league's weekly records."
  - A week without a new record has no line (owner, 2026-11-29).
  - The season-best Player games stay in the recap file for later pages, but are not drawn here. "Open the record book" waits for History.
- **Season table:**
  - **Rows:** Managers in the table's order; **columns:** W1 to WN, then Record and Points. This week's column is outlined.
  - **Cells:** whole points on a blue to red heat by weekly rank. Seven steps: `--heat-b3` to `--heat-b1`, `--raised` in the middle, then `--heat-w1` to `--heat-w3`. The `--heat-*` tokens use the better and worse hues at lightness low enough for `--ink` at 4.5:1, which `tests/test_colour_contrast.py` checks.
  - **Result mark:** a filled dot (won) or a ring (lost) in each cell's corner, with hidden text.
  - **Key:** a small one beside the title (the ramp, won and lost).
  - **Scrolling:** the table sits in a box that scrolls sideways, with the Manager column pinned.
- **Result cards on a finished week:** "By 5.9, 48% at kickoff" (the margin and the winner's kickoff win probability) with the Upset chip, in place of the win bar. "The games" heads them, and a Final chip sits beside the week title.

### 4. Season table data (2.13.8)
`recap.py` gains `season_table(n, weeks, users)`:
- `[{user, weeks: [{week, points, rank, result}], record: {w, l, t}, points_for}]` over finished weeks up to n;
- rank = 1 + the number of teams with more points that week;
- sorted by wins, then points for;
- regular season and playoff weeks alike (a playoff week ranks only the teams that played).

Calculations section 29 gains this paragraph. The recap file grows by about 5 KB.

### 5. `week-bracket.js`
It exports `renderBracket(container, games15to17, byes, ctx)`. `week.js` fetches the three playoff week files on a playoff week (`playoff_weeks` from the league export); the browser and `fetchData` cache repeats.
- **Columns** are rounds 1 to 3 by `round`, games ordered by `match`. The byes go at the top of round 1 as single cards with "bye".
- **Each team row:** seed, Manager tick and name, then one of:
  - the score when `winner` is set (bold for the winner);
  - the team's Forecast to reach that round (`playoffs` in round 1, `semifinal` in round 2, `final` in round 3) when the game is projected or scheduled.
- A projected game shows how often its pairing happens in the Forecasts, as the cards do.
- **Place games** (3rd place, 5th place) sit under the final, labelled by `place`.
- **Title line:** under the bracket, the three highest `title` values ("Gixxersean1 49%, zagaplooza 23%, khar432 15%"), shown until the final has a winner. After that, the champion's card gets `--gold` and the line is gone.
- **Links:** each game is an `<a>` to `week.html?…&week=W&game=KEY`, handled by the same click router as the cards.
- **Second bracket:** losers-bracket games (`bracket: "losers"`) form one under the heading Consolation or Toilet bowl (`toilet_bowl`), with the same columns, once any exist.
- **Narrow widths:** the bracket scrolls sideways inside its own box at 360 px. Columns are 220 px or more.

### 6. Tests and registry
- **Views** in `tests/layout/controls.py`:
  - `next-week-final` (week `FINAL_WEEK`, no game);
  - `next-week-playoffs` (week 15).
- **Control:** "next bracket games", the links, with `grow` false and the effect "navigates".
- **`tests/layout/test_next_week_final.py`:**
  - most tests run on the built data;
  - "being written" uses `page.route` to answer the recap file with 404;
  - the champion and second-bracket tests serve a modified week 17 or week 15 through `page.route`, built from the real file (the same approach as `open_next_states`).

## Feature Docs

- `docs/next-site.md` gains the finished-week and playoff parts of the Week section, and `tools/next_site_diagram.py` redraws. `week-recap.js` and `week-bracket.js` are registered for it in `tests/test_feature_docs.py`.
- `docs/recap.md` gains the season table and where the recap now shows, and `tools/recap_diagram.py` redraws.

## Risks / Trade-offs

- **[Sticky results row covers content]** → It is declared in the layout check's `regions`. The row is one line of cards, about 96 px. The game's anchor scroll offsets by the row's height.
- **[Season table colour contrast]** Shades by rank must keep text at 4.5:1. → Text colour per cell from lightness; the contrast test samples the darkest and lightest cells.
- **[Three extra files on playoff weeks]** About 70 to 170 KB each. → Fetched only on playoff weeks, and cached.
- **[Recap and week file disagree after a stat correction]** Both are rebuilt in the same export, so they change together.

## Migration Plan

Additive: `/next/` files and one new field in the recap files. Rollback is a revert.

## Open Questions

None.
