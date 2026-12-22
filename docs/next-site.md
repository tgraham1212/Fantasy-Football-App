# How the Site Works

The site is dark only, with one colour language, six tabs by question (Home, Week, Season, Managers, Players, History), and charts drawn with Observable Plot. It was built at `/next/` beside the classic site and replaced it on 2026-12-13 (the `next-cutover` change): it lives in `site/` and is served at `fantasyfoosball.net/`. This document covers the foundation every tab is built on: the shell, the tokens, the Manager colours, where the data comes from, the old addresses, the checks, and where the classic site is kept. The requirements are in `openspec/specs/next-site/spec.md` (9.9 and below).

- **Code:**
  - `site/shell.js`: league and week from the address, header, tabs, league switch, phone tab bar, update check.
  - `site/timeline.js`: the season timeline, the stepper and the season sheet.
  - `site/leaders.js` and `site/leaders.css`: the leaders strip under the header ([leaders.md](leaders.md)).
  - `site/charts.js`: chart helpers.
  - `site/tokens.css`: colours, type and spacing, dark only.
  - `site/shell.css`.
  - The six tab pages in `site/`.
  - `site/forward.js`: opens a classic site address (`index.html#<league>/<page>`) as the page that now shows the same thing (see Old Addresses).
  - `site/404.html`: forwards an old `/next/` address to the same page at the root, and otherwise shows a not-found note.
  - The Week tab: `site/week.js` (list, routing, live redraw), `site/week-game.js` (one game), `site/week-util.js` (shared reading and chips), `site/names.js` (Player name fitting; Player and Manager name links), `site/week-recap.js` (a finished week's recap), `site/week-bracket.js` (the playoff bracket) and `site/week.css`.
  - Home: `site/home.js` (state, loading, drawing), `site/home-watch.js` (the record watch rules), `site/home-text.js` (its words) and `site/home.css`.
  - Season: `site/season.js` (state, loading, header, summary, live redraw), `site/season-tables.js` (Standings, Strength of Schedule, the seed table, week by week), `site/season-text.js` (its words) and `site/season.css`.
  - History: `site/history.js` (address, sub-tabs, loading, the dialog), `site/history-overview.js` (champions, standings, record cards, titles), `site/history-records.js` (the Record Book, its filters and Top 25), `site/history-text.js` (its words) and `site/history.css`.
  - History's Trades tab: `site/history-trades.js` (the standout cards, the longest tree, All Trades and its filters and sorts, Trade Results), `site/history-trade.js` (one trade: the Trade view and both trees), `site/history-trades-text.js` (its words), `site/history-trades.css`, `site/tree-layout.js` (where a tree's cards and lines go, with no imports so Node can test it), and `site/trades-scored.html` with `site/trades-scored.js` (How Trades Are Scored).
  - History's Drafts tab: `site/history-drafts.js` (the pickers, the board by state, the Table, the phone map and list, Managers, classes, all drafts, Keeper Eligible), `site/history-draft-charts.js` (the cell graph, the chart of selected picks, draft day against the result), `site/history-drafts-text.js` (its words), `site/history-drafts.css`, and `site/drafts-graded.html` with `site/drafts-graded.js` (How Drafts Are Graded).
  - `site/movement.js` and `site/movement.css`: the movement chart, shared by the Week recap, Home and Season.
  - Season's detail pages: `site/schedule.html` with `site/schedule.js` (Strength of Schedule), `site/preseason.html` with `site/preseason.js` (Preseason Grades), and `site/season-detail.css`, shared by both.
  - The method pages: `site/calibration.html` with `site/calibration.js` (How Good Are These Forecasts?), `site/pick-values.html` with `site/pick-values.js` (How Pick Values Work), and `site/method.js` with `site/method.css` (the figure, chart, value tip and table view both share).
  - `site/data.js`: `fetchData`, which reads `data/...` and the live bundle's copies.
  - `src/ffapp/export.py`: each team's `colour` and the league's `playoff_weeks`.
  - `src/ffapp/config.py`: the `managers` block (the Manager directory: each person's shown name and colour).
  - `src/ffapp/stamp.py`: stamps every page and import.
  - `src/ffapp/site_copy.py`: scans `site/*.html` and `site/*.js`.
- **Runs:** `python -m ffapp build`, and every cold run's export, write the two new fields into `site/data/`. Every deploy uploads all of `site/`, stamped by `python -m ffapp stamp-site`, so every page goes out with the data it reads.
- **Tests:**
  - `tests/test_next_site.py`: pages deployed at the root and open to search, the classic archive outside the deploy, Manager colours and playoff weeks.
  - `tests/layout/test_next_shell.py`: the shell in a browser.
  - `tests/layout/test_cutover.py`: every row of the Old Addresses table, a classic Manager address, old `/next/` addresses and the not-found note.
  - `tests/layout/test_next_week.py`: the Week tab, on the built data and the states fixture (`open_next_states` in `tests/layout/game_states.py`).
  - `tests/layout/test_next_week_final.py`: finished weeks (the recap, the results row) and playoff weeks (the bracket).
  - `tests/layout/test_next_home.py`: Home in each of its states (`install_home` in `tests/layout/home_states.py`).
  - `tests/layout/test_next_season.py`: Season in each of its states and past seasons (`install_season` in `tests/layout/season_states.py`).
  - `tests/layout/test_next_history.py`: History's Overview and Record Book, and the former Manager address (`install_history` in `tests/layout/history_states.py`).
  - `tests/layout/test_next_history_trades.py`: History's Trades tab, the trade page, both trees and How Trades Are Scored.
  - `tests/layout/test_next_history_drafts.py`: History's Drafts tab in each state, its charts, the phone layout and How Drafts Are Graded.
  - `tests/js/tree_layout.test.mjs` (Node's own test runner, `node --test`), run by `tests/test_tree_layout.py` and by the unit job: every trade tree in the built data laid out with no card over another, no line through a card and no two lines sharing a stretch.
  - `tests/layout/test_next_schedule.py` and `tests/layout/test_next_preseason.py`: Season's detail pages.
  - `tests/layout/test_next_method_pages.py`: the two method pages, their charts, their empty states and the links to them.
  - `tests/test_colour_contrast.py`: `test_next_tokens_meet_contrast` and `test_manager_text_tones`.
  - `tests/layout/test_layout.py` and `tests/layout/test_accessibility.py`: the `next-*` views, in dark mode only.
  - `tests/test_site_files.py`: stamping.
  - `tests/test_site_copy.py`: the site's pages and scripts scanned.

## Diagram

![How the site is put together: its sources, where the data is stored, the build steps, the pages and where they show](images/next-site/diagram.svg)

Read it left to right. A solid box is a record, committed to git and kept forever. A dashed box is rebuilt and never committed. The arrows in column 3 are the order of the build steps.

Redraw it after changing a source, a stored path, a build step or what the shell shows with `python -X utf8 tools/next_site_diagram.py`. Its wording must match this document.

## Where the Classic Site Is Kept

```
site/                        the site, served at /
  data/                      the data (built, not in git)
  vendor/                    D3 and Observable Plot
archive/classic-site/        the classic site's files (not deployed, not tested)
openspec/specs-archive/      the classic site's retired specs
```

- **The tag.** `classic-site-final` marks the last commit with the classic site. `git worktree add <folder> classic-site-final`, then `python -m ffapp build` and any static server in its `site/` folder, runs it as it was.
- **The folder.** `archive/classic-site/` holds the classic HTML, scripts, styles and Chart.js, with a README. No `site/` file refers into it, and nothing scans it.
- **The specs.** The 11 retired specs are in `openspec/specs-archive/classic-site/`; their requirement IDs are listed in `openspec/retired-requirements.md` and are never reused.

## Where the Data Comes From

Every page reads its data and the live bundle through the same scripts:
- `site/data.js` exports `fetchData("data/...")`, which reads the file beside the page, or the live bundle's copy of it when one has arrived.
- `site/updates.js` reads `data/index.json` and `version.json`. The update check, the live bundle swap and the new version note work on every page (see [refresh-modes.md](refresh-modes.md)).

The site needs two fields beyond what the export always wrote:

| Field | Where | What |
|---|---|---|
| `colour` | each team in `<league>.json`, each Manager in `<league>/managers.json` | The Manager's colour slot from the Manager directory in `config/leagues.yaml`, or `null` for a former Manager. |
| `playoff_weeks` | `<league>.json` | One week per bracket round from Sleeper's `playoff_week_start`, such as `[15, 16, 17]`. |

The timeline marks a week past, current or future from `<league>/games/index.json`. The current week shows **Live** while any game card in its week file is in the `scoring` or `bench_only` state.

## Tokens and Manager Colours

`site/tokens.css` holds every colour, written in OKLCH, on `:root` only. There is no light mode and no theme switch. The groups are:

| Group | Tokens | Rule |
|---|---|---|
| Surfaces | `--page`, `--card`, `--raised` | warm near-black, lightness .17, .21 and .26 |
| Text | `--ink`, `--ink-2`, `--muted`, `--ink-on-light` | at least 4.5:1 on every surface it sits on |
| Better and worse | `--better-1..3` (hue 250), `--worse-1..3` (hue 25), `--neutral` | blue is better and red is worse on every page, with grey at the reference |
| Probabilities | `--prob-1..5` | a warm brightness ramp with no blue or red |
| Season table heat | `--heat-b1..3`, `--heat-w1..3` | weekly rank, blue for the most points to red for the fewest, dark enough for `--ink` text |
| Medals | `--gold`, `--silver`, `--bronze` | gold for league records and champions, silver for season bests, bronze for third and Favorites |
| Positions | `--pos-qb`, `--pos-rb`, `--pos-wr`, `--pos-te`, `--pos-def`, `--pos-k` | pill fills with `--ink-on-light` text |
| Live | `--live`, `--live-wash` | green, used for nothing else: the Live mark, and on the Week page the tag and the score shade of a Player who is playing |
| Managers | `--mgr-h1-light` to `--mgr-h6-deep`, `--mgr-h1-text` to `--mgr-h6-text`, `--mgr-former` | see below |

**Manager colours.**
- **The palette:** six hues (60, 100, 145, 172, 300, 330) at a light step (L .695) and a deep step (L .535). Every hue is at least 20 degrees from blue and red, which already mean better and worse.
- **Assignment:** each person's slot is set once in the Manager directory, the `managers` block of `config/leagues.yaml`, keyed by Sleeper user id, so the colour follows the person through Team Name changes and across leagues. The same block sets `name_overwrite`, the first name both sites show in place of the Sleeper account name; a person without one keeps the account name. A former Manager is drawn grey (`--mgr-former`) in the league they left. The build stops, naming the Managers, when two current Managers of one league share a slot or one has none.
- **Changing one:** a one-line config edit, then a build.
- **Names written in their colour:** a deep slot is too dark for text on the card (about 3:1). A name written in a Manager's colour uses `textTone(slot)` from `week-util.js`: the light step as it is, and for a deep slot its `--mgr-hN-text` tone, the same hue and chroma raised to the lowest lightness, in steps of 0.01, that reaches 4.5:1 on both the card and the raised surface (0.62 to 0.66). `test_manager_text_tones` checks each tone is that lowest step.

**Colour-blind check** (the dataviz palette validator, dark mode, on the card surface, in slot order):
- The first values, taken from the design canvas (light .78 to .86, deep .64 to .66), failed. They sat above the dark chart lightness band, and h1-light and h1-deep were too close (ΔE 14.1, under the floor of 15).
- With lightness .695 and .535, and teal moved from hue 185 to 172, every check passes on neighbouring slots. The worst colour-blind ΔE is 15.0 and the worst normal-vision ΔE is 16.0. All 12 colours reach at least 3:1 on the card.
- Compared across all pairs, some pairs still look alike to some readers. That is unavoidable with 12 colours and no blue or red, so **a Manager colour always comes with the Manager's name**: there are no colour-only legends.

**Type:**
- Newsreader is used for headings and big numbers, Atkinson Hyperlegible for everything else. Both are self-hosted in `site/fonts/` under the SIL Open Font License, so no page asks another server for anything.
- The type scale is a perfect fourth from 16 px.

## The Shell: What a Tab Change Builds On

Each tab page is a plain HTML page that loads `tokens.css`, `shell.css` and `shell.js`. A tab change adds its own script and styles and draws into `<main>`:

```js
import { onShell, withLeague } from "./shell.js?v=__BUILD__";
import { plotDefaults, divergingScale, betterWorse, managerColour, token } from "./charts.js?v=__BUILD__";

onShell(({ index, league, leagueData, gamesIndex, week }) => {
  // runs once the data is loaded, and again whenever newer data or a live bundle is swapped in
});
```

**What the shell draws:**
- **Desktop header:** the league name, the six tabs (the open one has `aria-current="page"`) and the Dynasty/Redraft switch. The switch opens the same tab for the other league and keeps `?week` on Week.
- **Phone, below 700 px:** the tabs move to a bar fixed to the bottom of the screen, with icons and labels and touch targets of at least 48 x 48 px. The page gets bottom padding so its last line scrolls clear.
- **Timeline, on Home and Week:**
  - At 700 px and wider, a row of chips: Draft, Preseason, weeks 1 to N, then playoff rounds named Quarters, Semis and Final by rounds left.
  - Below 700 px, a stepper (previous, the shown week, next) whose label opens the season sheet, a `<dialog>` listing every chip. Choosing a chip opens that week; Escape or a tap outside closes the sheet.
  - Draft and Preseason open Season, where this season's Draft and Preseason live.
- **Leaders strip, every page at 1000 px and wider:** `leaders.js`, which the shell loads, registers with `onShell` like a tab script and draws the league's leaders file (`<league>/leaders.json`, [leaders.md](leaders.md)) in its own box after the header (`<div id="leaders">` on every page, 48 px kept from the first paint). The week's leaders scroll through once at 80 px a second, the label turns over to the season's leaders, which scroll through once, and it turns back; before the week's first kickoff and in the off-season only the season's list shows. The pass is one Web Animations API animation with a 1.8 s hold at each end. It stops under the pointer and keyboard focus (focus on the pause button itself does not hold it); the pause button's choice is kept in `sessionStorage`, so it holds on every page until the tab closes. The label is a button that turns to the other list at once. Each leader carries a dot in the Manager's colour, or a hollow gold dot for a free agent, with the Manager's name ("on the bench" when not started) or "Free agent" in the tooltip. A live update redraws the lists in place and only stretches the running pass, so the strip carries on from where it was. Under reduced motion nothing moves, the list scrolls by hand and there is no pause button. Below 1000 px the strip is left off.
- **Address:** `?league=dynasty|redraft` (default: the first league in `index.json`) and, on Week, `?week=N` (default: the current week).

**Chart helpers** (`charts.js`): charts use Observable Plot on D3, loaded from `site/vendor/` by the pages that draw charts.
- `token(name)` reads a CSS variable, so no chart carries a colour value.
- `plotDefaults()` sets the font, muted axes and no background.
- `gridMark()` draws gridlines in `--grid`.
- `divergingScale()` and `betterWorse()` apply blue, grey and red.
- `managerColour(record)` maps a `colour` slot to its token.

The unlinked `site/_charts-check.html` draws one example of each, for the layout check.

The weekly recap's text lives in `site/recap-text.js`, with the unlinked `site/_recap-check.html` printing every recap as text; both are described in [recap.md](recap.md).

## Live: the NFL Scoreboard Rule

Every page marks the current week Live by one rule, `liveState()` in `timeline.js` (next-site
9.9.9):
- The current week file carries `nfl`, the NFL scoreboard the refresh read: each game's teams, kickoff
  and state, and `fetched_at` ([games-page-states.md](games-page-states.md)).
- **Live** shows while a game is `in_progress` and the read is at most 10 minutes old.
- **Older than that** with a game still in progress, the refresh has stalled. The pages show "Updated
  3:42 PM" in place of Live.
- The hot run stores its bundle at least every 5 minutes, even when nothing changed, so halftime of a
  lone game stays Live ([refresh-modes.md](refresh-modes.md)).
- **underWay** (a game has kicked off) chooses Home's layout. Files without `nfl` fall back to any
  starter playing.

The timeline chip, the Week title (current week only) and Home's title all use it.

## Home

The requirements are in `openspec/specs/home-page/spec.md` (2.14 and below); the boards are R3-Home,
F-StatesHomeManager (Home column) and, for phones, PH-Home H1.

- **Data:** the league export (each team's Playoff Forecast, `change`, `title`, `final`, `semifinal`,
  colour and `stakes`, what its next game is worth, Calc 30), the current week file, the latest recap
  file (`recaps.latest` in `index.json`), `records.json` and, in the preseason, `preseason.json`.
- **States** (`body[data-home]`, chosen in this order):
  - **offseason:** the last playoff week is final. The champion's card in gold, the final recap card and the league records the season holds.
  - **preseason:** week 1 is current and nothing has kicked off. Grade cards, a link to the draft on Season, and preseason dots only.
  - **board:** a game of the current week has kicked off (Friday, Saturday and the gaps between slates included). The board is R3-Home:
    - game cards in two columns, closest first: ticks, scores, a win bar in the two Managers' colours, the leader's win probability and the biggest swing;
    - "Playoff Forecast, live", start of the week to now;
    - the record watch;
    - the bubble and swings storylines;
    - the last recap card.
  - **ahead:** otherwise, Tuesday to the first kickoff:
    - the recap card leads;
    - next week's matchups, with each side's Forecast win probability and "Playoffs 86% with a win, 58% with a loss" (left out when both round the same);
    - last week's movement;
    - "Most at stake this week" and the bubble teams' next games.
  - **Playoff weeks** keep board or ahead, with games under Playoffs, Consolation and Toilet bowl and the Title Forecast chart (Final and Semis beside it; Managers out of the title drop out).
- **Calibration link:** "How good are these Forecasts?" under the movement chart opens `calibration.html`.
- **Record watch** (`home-watch.js`): the recap awards' rules, live.
  - It watches the best Player game, the highest team score and each position the league's lineup allows (from the latest recap's `season_best_players`).
  - A League record (gold) is past the top of the `records.json` list; a Season best (silver) is past last week's season best, from week 4.
  - Up to 3 bands, league records first, each with its place in league history (top 25) and a bar toward the league record.
- **Layout:**
  - at 1000 px and wider, a 12-column grid: games 8, movement 4, then the watch, then storylines 8 and the recap card 4 (ahead: the recap card full width first);
  - 700 to 999 px: the movement chart below the games;
  - below 700 px: one column in board order (H1).
- **Live redraw:** the shell calls Home again on every update; it re-fetches and redraws in place, keeping the scroll position.

## Season

The requirements are in `openspec/specs/season-page/spec.md` (1.6 and below); the boards are R5-Season,
R5-SeasonStates and, for phones, PH-Season S2.

- **Data** (nothing new beyond one block):
  - `schedule.json` ([strength-of-schedule.md](strength-of-schedule.md)) for every season: records, week by week, Form, Next 3 and the Strength of Schedule bars. A week cell's `points` are the **opponent's** points that week, so a Manager's own score is read from the opponent's row for the same week (`weekTable()` in `season-tables.js`). Each finished season's `playoffs` block is its final bracket.
  - The league export: this season's records, For, Against, ELO, the Forecast columns, seed shares and, in a toilet-bowl league, each team's toilet bowl title share (`losers_title`); ELO for past seasons from `ratings` (the last rating week of that season).
  - `preseason.json`: the grade and the Playoff Forecast behind it, the "before" dot of Preseason to now (zagaplooza: D, 15%).
  - `managers.json` (final places), `records.json` (champion, runner-up, the league records a season set, `season_bests`) and, in this season's playoffs, the playoff week files.
- **States** (`body[data-season]`, from `seasonState()` in `season.js`):
  - **predraft:** the newest season has no preseason Forecast and no week played. Last season's page, complete, with the new season's Draft card first.
  - **preseason:** 0-0 records in grade order, no Form or Week by Week, the movement chart with preseason dots only.
  - **regular:** the board: Standings (rank, Manager, record, For, Against, ELO with its change, Form, Preseason Grade, Next 3 shaded by the opponent's projected weekly rank, Playoffs, Bye, Title; a dashed playoff cut), Preseason to Now (standings order) beside Strength of Schedule, Where Each Manager Finishes (TB Title first in a toilet-bowl league, then seed 12 up to 1, Playoffs, Bye, Semis, Final and Title), Week by Week (the Week recap's heat bands, a dashed opponent cell per week to play) and the Draft and Preseason cards.
  - **locked:** every regular week final and the first playoff week not under way. Lock marks on the playoff seeds; First Game (opponent or Bye) in place of Next 3.
  - **playoffs:** the bracket band under Standings (`week-bracket.js` on the playoff week files); Semis, Final and Title columns.
  - **complete:** a champion recorded, and every past season. Final Standings in regular-season order with the finishes marked (gold champion, silver runner-up, bronze 3rd, and the toilet bowl winner in a toilet-bowl league), then "How 2024 Ended": the champion's card, the final bracket (drawn by `week-bracket.js` from the `playoffs` block, games without links since past seasons have no week files), the league records set that season and the season's team and Player records (`season_bests`). A season without weekly Forecasts (2022 to 2025) has no Preseason to Now, seed table or Forecast columns. Former Managers are grey and their names open their History card (`history.html?manager=<id>`; on a phone, the opened row's History card link).
- **Detail links:** the Draft card opens that draft on History's Drafts tab (`history.html?tab=drafts&draft=<season>`). The Preseason card opens `preseason.html?season=<season>` and the Strength of Schedule link `schedule.html?season=<season>`. "How good are these Forecasts?" under the standings opens `calibration.html`.
- **Strength of Schedule** (`schedule.html`, board R17-Schedule; [strength-of-schedule.md](strength-of-schedule.md)), from `schedule.json`: a link per season, and two views kept in the address (`view`): Weekly Ranks, a row per Manager with each week's opponent shaded by where that opponent's score ranked that week (four groups, hardest darkest; upcoming weeks dashed, ranked by Forecast) and the season rank, and Schedule Swap, each Manager's record against every other Manager's schedule with its own schedule ringed in gold and an Index of wins above or below the average. Both tables sort by their headers. Names are written in their Manager's colour (`textTone`).
- **Preseason Grades** (`preseason.html`, board R18-Preseason; [preseason.md](preseason.md)), from `preseason.json`: a link per season, and a table sorted by title share (each column sorts): the grade, whose meaning shows on hover, focus or tap, the Forecast record, playoff and title shares as bars, Draft Strength when the season has it, and the finish once the season is final. Below 700 px it is a list with a sort picker.

- **Season switch:** one link per season in `schedule.json`, kept in the address as `season=` (left out for the current season).
- **Layout:** at 1000 px and wider a 12-column grid, Preseason to Now and Strength of Schedule 6 each. Below 700 px (S2) nothing scrolls sideways: a Standings row shows rank, Manager, record, Form and Playoffs and its button opens the rest; the seed table and Week by Week drop their numbers, and a Manager's name (a 48 px button) opens that row's numbers in a list under it.
- **Live redraw:** the shell calls Season again on every update; it re-fetches and redraws in place, keeping the scroll, the season and opened rows.

## History

The requirements are in `openspec/specs/history-page/spec.md` (4.14 and below); the boards are R8-History,
R8-RecordBook, R8-States and, for phones, PH-History H2.

- **Data:** `records.json` ([league-records.md](league-records.md)): champions, all-time standings, the eight team lists and the Player lists (best game, best season WAR naming the main roster holder from [roster-war.md](roster-war.md), career WAR, career points, bench games, titles), each 25 deep, and `record-book.json` (loaded only by the Record Book: every entry in a top 25 under some Manager, season and position filter, with league and position ranks); `managers.json` (colours, Best Player All-Time for the card); `schedule.json` (`played_through`, the latest finished week); the league export (the Title Forecast for the season in progress).
- **Address:** `tab` (`overview`, `records`, `trades` or `drafts`), `cat` (a Record Book list), `kind` (Players), `pos`, `season` and `mgr`; on Trades also `sort`, `dir`, `all`, `trade`, `view` and `side`; on Drafts `draft`, `dview`, `dmgr` and `picks`. Week's recap record line links to `history.html?tab=records&cat=<record>`; Season and History link former Managers to `history.html?manager=<id>`.
- **Overview:** the gold champion cards (record, points, runner-up, last place, best Player), oldest first from left to right (newest first on a phone), then a dashed card for the season in progress (the Title Forecast leader and the next two) until it has a champion; the all-time standings (rank, seasons, record, win %, gold, silver and bronze finish counts, playoffs, points difference as a blue or red bar from the centre), former Managers below a divider, grey and unranked, their names opening their card; the league record cards (highest and lowest score, biggest blowout, closest game, best Player game), each linking to its Record Book list; the Players with the most titles.
- **Former Managers:** a former Manager's name is grey and, like every Manager's name, links to the club page ([manager-club-page.md](manager-club-page.md)). `history.html?manager=<id>`, the address of the card History held until 2026-12-08, opens that club page.
- **Record Book:** Teams (eight lists) or Players (six lists, with a position filter); the #1 row gold, this season's entries tagged with the season in silver and the latest finished week's also "New this week"; a Top 25 dialog per list. A season, Manager or position filter fills each list and its Top 25 with the matching entries in rank order, league ranks kept (position ranks for a position). Career lists and titles ignore the season filter, with a note; under a Manager they count for the Manager who gained the most of them with the Player. The Top 25 dialog opens at its first row.
- **Trades tab** (4.14.9; boards R8-Trades, R8-TradeTree and PH-Trades option T2), drawn from `trades.json` ([trades.md](trades.md)), which is fetched when the tab or a trade first opens:
  - **Standout Trades:** one card per superlative the league has (Most lopsided, Blockbuster, Longest tree, Most one-sided, Most frequent), each opening its trade.
  - **The Longest Tree:** one column per step, one card per trade (partner, season, Initial WAR), and a link to the full tree.
  - **All Trades:** season and Manager pickers (`season`, `mgr`); sorts by date, Initial WAR, Full Chain WAR or tree length (`sort`), each ascending or descending (`dir`), newest first to start. A trade is valued by the picked Manager's side, or by its highest side, ties going to the newer trade. A row shows the week and season and the tree's size. A two-sided trade reads as an exchange: a Manager at each end with his Initial WAR in blue or red and each asset on its own line behind a position pill, and between them the result in words ("Willy won by 1.81" or "Even") over a balance bar (`balanceHtml()` in `history-trades.js`) that fills from its centre toward the winner in his colour, in proportion to the margin and full at 8 WAR. Below 700 px the words and bar sit above the two stacked sides. A trade of three or more sides stacks its sides, each with a Won, Lost or Even chip, and has no bar. A used pick reads "2023 1st (Jahmyr Gibbs)". The first 10 rows show (5 on a phone) with a button for the rest (`all`).
  - **Trade Results:** Managers by net Initial WAR, with trades, won-lost-even and both net totals as bars from the centre with the value in its own column. A Manager's name sets the Manager picker and moves to All Trades. The two net headers are buttons that explain the measure on hover, focus or tap.
  - **One trade** (`trade=<id>`): the page's sections give way to the trade: a link back that keeps the filters and sort, a header, and a centred Trade and Tree switch (`view`). The header of a two-sided trade is a scoreboard: each Manager's name at his end, his Initial WAR as the largest number with Full Chain WAR beneath, and the result in words over the same balance bar between them; three or more sides keep a result chip and a Full Chain WAR chip each. The Trade view is one table: a heading row per side, then each asset as a row of one height with its position, seasons held, how it left the roster, WAR, and one column per season from the trade to now (an empty cell where it was not held, three steps of blue or red where it was). Below 700 px the season cells sit on a second line in each row. A pick names the Player drafted with it, or the Player it became if traded before its draft, or shows its pick value and "Still open".
  - **Tree** (`side=<Manager>`): one side at a time, picked with the switch at the tree's top left; a side with nothing traded on is a tree of one card. At 700 px and wider the section spans the window less 32 px a side. At 700 px and wider, `treeLayout()` in `tree-layout.js` places one card per trade in columns by step from fixed sizes (300 px cards, 48 px rows), and draws a line from each traded asset's row to the trade it went into: straight when level, otherwise turning in a lane of its own; a line to a column further on drops below the cards. Each later card is edged in the colour of the Manager the trade was made with and headed by his name, the week and season, and the trade's Initial WAR as the card's largest number; each column is headed by the running total of Initial WAR through that column, summed on the page. A wide tree scrolls inside its own box. Below 700 px a traded asset's row is a button that opens the trade it went into beneath it; a trade two assets lead to is drawn once.
  - **Redraft:** no trees or Full Chain WAR in the file, so no Longest Tree, Tree view, Full Chain column or sort, or tree length sort.
  - **How Trades Are Scored** (`trades-scored.html`): Initial WAR, Full Chain WAR, the 0.5 WAR even margin and how picks are valued, linking to "How Pick Values Work" (`pick-values.html`), as How Drafts Are Graded does.
- **Drafts tab** (4.14.10; boards R10-Drafts-3 and PH-Drafts-2 option P2), drawn from `draft.json` ([draft.md](draft.md)), which is fetched when the tab first opens:
  - **One draft at a time** (`draft=<season>`, the latest to start), with a draft picker, a Manager picker (`dmgr`) and a Board and Table switch (`dview`).
  - **State, not a switch:** `stateOf()` in `history-drafts.js` reads where the draft is in its life. *Before* (no week of its season played): cells are shaded by ADP difference and carry a Steal or Reach pill. *Games* (every redraft draft once a week is played, and this season's rookie draft): shading turns to WAR against slot WAR (redraft) or expected WAR (rookie), with Hit, Bust or Unlucky pills beside Steal or Reach and both figures. *Earlier* (a rookie draft of a past season): each cell adds a graph of WAR minus expected after each season of its three-season window, between level Hit and Bust lines.
  - **The cell:** the Manager who made the pick as a band in their colour (dark text on the light and former colours, white on the deep ones), the pick number and ADP rank, the Player's full name, team and position. A pick made from another Manager's slot carries a "from" tag, a link to the trade's page when the file names the trade. A keeper carries only the Keeper pill. An Unlucky pill starts with the injury cross and tells the games played in its tooltip.
  - **Width:** at 700 px and wider the board and Keeper Eligible take the window's width less 24 px a side, so twelve slots fit without scrolling from about 1000 px; narrower than that the board scrolls inside its own box.
  - **Table:** every pick with sortable columns; an earlier rookie draft adds one column per window season and Career WAR. The sort is kept while the page is open, not in the address.
  - **One layout drawn:** `history.js` passes `df.phone` (the window is narrower than 700 px) and only that layout is put in the page; it draws again when the width crosses 700 px.
  - **Selected picks** (earlier rookie drafts, 700 px and wider): a click anywhere in a cell selects or deselects its pick (the traded pick tag aside), and the Player's button does the same for keyboards; up to six picks (`picks=1.01,2.11`) are drawn on one chart of WAR minus expected with the Hit and Bust lines, each in its Manager's colour and labelled at its end, a Manager's second and third picks dashed.
  - **Draft Day Against the Result** (any draft with games played): one dot per pick in its Manager's colour, across by ADP difference and up by WAR against slot or expected WAR, with the four margins as lines. The ten picks furthest from the middle carry their pick number and Player's last name; every other dot shows its pick number and Player on hover. The Table holds the same figures for keyboard and screen reader use.
  - **Managers in the draft:** each Manager's picks, Steals, Reaches, Hits, Busts, Unlucky, total and per-pick WAR above slot or expected WAR and best pick. A name sets the Manager picker, which outlines that Manager's picks and narrows the Table and the phone list.
  - **Dynasty:** Draft Classes, Ranked (career WAR against expected, each opening its draft) and Each Manager's Classes. **Redraft:** All Drafts (each Manager across every draft) and, under the latest draft, Keeper Eligible in the classic site's format: Managers down, price rounds across, each eligible Player a chip in his position's colour (a "K" marks one kept this season); one list per Manager below 700 px; marked not final in season.
  - **Explained:** three header buttons (Steal and Reach; Hit and Bust; WAR against expected) open a short text on hover, focus or tap, reusing the Trades tab's pattern, and `drafts-graded.html` explains the grades in full.
  - **Phones** (below 700 px): a map of the draft (one shaded square per pick, a picture, not a control), the pickers, and one list by round in rows of at least 48 px holding what a cell holds; the Board and Table switch and the chart of selected picks are not shown.
  - **Charts** are SVG text from `history-draft-charts.js`, with no chart library, styled by classes in `history-drafts.css`.
- **Layout:** at 1000 px and wider the board: champion cards in a row, standings in 7 of 12 columns beside the record cards and titles, the Record Book in four (Teams) or three (Players) columns. From 700 px two columns. Below 700 px (H2) champion rows open on a tap, the standings show rank, Manager, record, win % and finishes with a button opening the rest, and the Record Book shows one list at a time from a picker, top 10 and Show all 25.

## Players

The Players tab is described in full in [players-hub.md](players-hub.md); the requirements are in `openspec/specs/players-page/spec.md` (3.8 and below) and the boards are R11-PlayersHub and PH-Players.

- **Sub-tabs:** Awards, Standings, Charts and Positions, kept in the address as `tab`. At 700 px and wider the first three are sections of one page; below that each shows alone.
- **Data:** the hub index and the picked season's hub file (`site/data/<league>/players/`), the awards file, and the positions file when Positions opens.
- **Shared pieces:** `site/list.js` (the labelled picker, the segmented buttons and "show more") and `site/help.js` (the "?" explanation) were lifted out of the Trades tab's files; History and Players both import them, and their styles are in `shell.css`.
- **Text fit:** the page's text must stay inside its card and clear of other text. `tests/layout/textfit.py` measures it; it can be pointed at any other page.

## Player Profile and Name Links

Each Player has a page at `player.html?id=<Player>`, described in full in [player-profile.md](player-profile.md); the requirements are in the `player-profile` spec (3.9 and below) and the boards are R11-PlayerProfile, R13-ProfileTabs and PH-Players. The Players tab stays lit while it is open.

- **Tabs:** Profile (six cards), Game Log, League Journey, Against Managers and Compare, drawn by `player-cards.js`, `player-log.js`, `player-journey.js`, `player-against.js` and `player-compare.js`. The address holds `id`, `tab`, `season`, `weeks`, `sort` and `vs`.
- **Data:** the Player's own file (`site/data/<league>/players/p/<id>.json`), the hub index (Manager names and colours), the league's name list (Find a Player and Compare's search) and, on Compare, the file of each picked Player.
- **Name links (9.9.10):** `site/names.js` draws every Player's name. A page passes the Player's id as the fourth argument of `nameHtml`; the module then turns the name into a link to the profile once it is in the page, at 700 px and wider. On a phone names stay plain text. Inside a card that is itself a link the name stays plain text that opens the profile on a click or tap. Names inside sentences are not links.
- **Photos** load from Sleeper's image server in the visitor's browser; a drawn placeholder shows when one does not load.

## Managers Tab and Manager Name Links

The Managers tab at `managers.html` is a wall of Manager cards and, with `manager=<Sleeper user id>`, that Manager's club page. It is described in full in [manager-club-page.md](manager-club-page.md); the requirements are in the `manager-club-page` spec (4.16 and below) and the boards are R7-Overview, R7-H2H, R14-Managers and R15-ClubPage.

- **Views:** the wall; the club page's top bar, tabs and picker (`site/managers.js`, `site/managers-wall.js`); Overview (`site/managers-overview.js`); Head to Head (`site/managers-h2h.js`); Players (`site/managers-players.js`); Records (`site/managers-records.js`); Trades (`site/managers-trades.js`); Drafts (`site/managers-drafts.js`).
- **Data:** the league file, the Manager file, the roster WAR file, the current season's Players hub file, the schedule file and, for a former Manager, the records file. No file was added for this tab.
- **Name links (9.9.11):** a page writes a Manager's name with `managerHtml(name, user id)` from `site/names.js`; the module turns it into a link to the club page at 700 px and wider, by the rules Player names follow. Inside a card that is itself a link (a Home or Week game card) the name opens the club page and the rest of the card opens the game (9.9.11.1). Inside a button, in a sentence, in a picker, in a picture (the movement chart), right under a Player's linked name in a compact list, and on the draft board's coloured bands a name is not a link. On a phone names stay plain text.

## The Week Tab

The requirements are in `openspec/specs/week-page/spec.md` (2.12 and below); the boards are R4-Week, R4-WeekStates, R4-WeekFinal, R4-Playoffs and, for phones, PH-Week W1.

- **Data:** the shown week's file, `site/data/<league>/games/week_NN.json` (from the games index), and each team's record, Playoff Forecast and colour slot from the league export. Nothing else is read: no backend change was needed beyond `week-data`.
- **List:** every game, ordered by how close its win probability is to 50% (for a finished week, the kickoff win probability). A card shows both Managers in their colours, scores (projected before kickoff), one mark per starter in his position colour (a ring before his game, a dot that pulses while he plays and holds still under reduced motion, a tick once he has finished), the projected finals, the win bar and the starter with the largest win probability added. The win bar is a tug of war (`winBarHtml()` in `week-util.js`): the two Managers' colours meet at the win probability, with a knot there, a mark at 50% and each Manager's name and percentage at its end. Two Managers can hold alike colours, so the names at the ends say who is who. Playoff weeks group games under Playoffs, Consolation and Toilet bowl, with bye cards.
- **Game:** the scoreboard; both lineups side by side, slot by slot, each starter with his kickoff time, then a tag, and a win probability added bar (full length at 15 points either way, the number against the centre line on the side opposite the bar); both benches side by side by group, Bench open, IR and Taxi folded, with a line where a week has no IR record (`ir_known`); lineup choices; and the score ranges, drawn with Plot through `charts.js`.
- **Player rows:** starters, bench and taxi rows share one set of rules in `week-game.js` (`statusOf()`, `tagHtml()`, `scoreHtml()`). In a live week a Player who is playing carries a tag with a pulsing green dot and the quarter and clock (`clock` in the week file; the dot holds still under reduced motion), and one who has finished carries "Final"; a finished week shows no tags. The score is shaded green while he plays and neutral once he has finished, and is a dash before. His pregame Projection sits under the score in every state, or "Out" before his kickoff when the week file marks him ruled out.
- **Stat lines:** under the name of a Player who is playing or has finished, in the live week and in finished weeks, sits his stat line (`stats` in the week file, `statsHtml()` in `week-game.js`): only the stats that score in that league, only those above or below zero, no bonuses, for example "212 pass yd, 2 pass TD, 1 int". The words come from one table, `STAT_LABELS` in `week-util.js`, each with its own copy ID; a stat the table does not know shows by its Sleeper name. A defence's line ends with its points allowed. Each item stays whole when the line wraps.
- **Live Projection:** a starter who is playing shows his live Projection in place of the pregame one (`live_projected` in the week file: his points so far plus the pregame Projection for the share of his game left), in the same place and style, with the change from the pregame Projection beside it: an up mark in blue or a down mark in red and the difference to one decimal, nothing when they are equal. Bench and taxi rows keep the pregame Projection.
- **Live pill:** the open game's scoreboard carries a "Live" pill with the pulsing dot while the page is Live and a starter of that game is playing.
- **Chart:** each Forecast is a dashed line and each settled or final score a solid line, in the Manager's colour with his name and the value on it; the key under the chart names the two line styles. Once both starting lineups of a live game are finished (card states O1, O2 and O3) the chart shows the kickoff score ranges (`kickoff_hist` in the week file) in place of the live ranges, which by then are two spikes; a file without `kickoff_hist` keeps the live ranges and marks the scores only.
- **Layout by width:** at 1000 px and wider the list and the open game sit side by side, the first game open by default. Below 1000 px, `body[data-view]` shows the list or the game; the game has "All games" and previous and next buttons.
- **Finished weeks:** the recap file, `site/data/<league>/recaps/week_NN.json` ([recap.md](recap.md)), drawn above the games by `week-recap.js` (the movement chart through `movement.js`) as board R4-WeekFinal: at the top the lead story with six award cards (name, value with the Player's name for Best Player and Costliest Player, Manager; gold League record and silver Season best tags) beside how the Playoff Forecast moved (grey dot before, white dot after, a blue rise or red fall line, a dashed line under the last playoff place); then the two stories, one gold record line, only in a week that set a league record (the record and how many weekly records the season now holds, with a link to its Record Book list) and the season table (whole points on a blue to red heat by weekly rank, `--heat-b3` to `--heat-w3`, with won and lost marks, then each regular-season week still to play as a dashed cell naming the opponent, read from `schedule.json` as on the Season tab; a playoff week's recap, or a page that could not read that file, shows the played weeks only). The table's Manager column holds to the left and its Record and Points columns to the right while the weeks scroll. Beside the table at 1000 px and wider, and under it below, sit the week's top 3 Players at each position from the leaders file ([leaders.md](leaders.md)), each with points and the Manager's name, tagged Bench or Free agent; without the leaders file the recap draws without them. Without a recap file the space says the recap is being written. The result cards read "By 5.9, 48% at kickoff" under "The games", with a Final chip by the title. At 1000 px and wider they form one sticky row above a full-width game (`body[data-kind="final"]`); below 1000 px the recap sits above the cards on the list page.
- **Playoff weeks:** `week-bracket.js` (shared with Season) draws meaningful games only (no 5th place game; in a toilet bowl no 3rd or 5th place game; the consolation bracket keeps all), seed 1's bye above the first round and seed 2's below, the 3rd place winner in bronze and the toilet bowl final's lower scorer as its winner. It draws the championship bracket from the three playoff week files: rounds as columns, byes, seeds, final scores or each team's Forecast to reach that round (`playoffs`, `semifinal`, `final` from the league export), how often a projected pairing happens, the place games, the title line until the final is played and then the champion's card in gold. The consolation bracket or toilet bowl appears once its games are in the week files. A bracket game in the shown week changes the address like a card; one in another week opens that week.
- **Address:** `?game=<key>` names the open game (for example `8-12`). Cards and step buttons change it with `history.pushState`, so a link opens the same game and Back returns to the list.
- **States:** chips by card state from one table in `week-util.js` (the card states of `src/ffapp/card_states.py`), the Live badge on the current week by the scoreboard rule (`liveState()` in `timeline.js`, see above), and the time the data was generated (the scoreboard's read time when it is stale).
- **Live redraw:** the shell calls the page again whenever newer data or a live bundle arrives; the page re-fetches the week file (the bundle copy, through the overlay) and redraws in place, keeping the open game, the scroll position, open bench groups and focus.
- **Change highlight:** after each draw `highlightChanges()` in `week.js` keeps the numbers on screen (`shownNumbers()` in `week-util.js`: Player points, stat lines, team scores, win percentages). When a newer payload of the same league and current week is drawn, `changesBetween()` names what moved, and the page marks it for 4 seconds (`--flash-time` in `week.css`): green when the number rose, red when it fell. A points box fills solid; a stat line, a team score, a total and a game card's score change text colour; a stat line is marked only with its Player's points. The first load, a move to another game, another week or league, and an update that moves no number mark nothing. The live Projection, the win percentage, the clock and the win probability added bars change without a mark. Under reduced motion the colour holds and returns in one step (the shell stops every other animation; this one is let through because nothing moves). On the same update a win bar whose percentage changed is set at its old place and moves to the new one over 0.7 seconds, at once under reduced motion.

## The Method Pages

Two pages explain where numbers come from; the requirements are in the `odds-calibration` spec (7.9.3 and below) and the `pick-values-page` spec (8.3.6 and below).

- **How Good Are These Forecasts?** (`calibration.html`; [simulation.md](simulation.md)), from `calibration.json` and each league file: what was checked (seasons, simulations, the model switches, the report date and a line per headline outcome), how the Forecasts are made with each league's live replacement levels and roster drift, the season outcome chart (one dot per 10-point band of Forecast, sized by cases, against the diagonal) with its outcome switch (`outcome`) and its Brier table, the score noise chart (where each real score fell in its simulated range) with the coverage table, head-to-head games, the lineup gap and the caveats. Without `calibration` in `index.json` it says calibration has not been run.
- **How Pick Values Work** (`pick-values.html`; [pick-values.md](pick-values.md)), from `pick-values.json`: the nine pick groups, total WAR over eight seasons for a picked round (`round`), WAR in each season by round, value by draft slot, how the values are made, and the credit to Dynasty League Football and mizelle.net. Without `pick_values` in `index.json` it says pick values have not been built.
- **Charts** (`method.js`): hand-drawn SVG at the width they are shown (300 to 940 units), so their text stays 12 px on phones; they redraw when the width changes. Each has a legend above it, shows a mark's value on hover, tap or keyboard focus (one tab stop per chart, the arrow keys, Home and End step through the marks, and the live region reads them), and "Show the numbers" opens its table. Tables sit in boxes that scroll sideways on narrow screens and are tab stops themselves.

## Checks

| Check | What runs |
|---|---|
| Stamping | `stamp-site` stamps every `*.html` and `*.js` under `site/` except `data/` and `vendor/`, so every page and import gets the fingerprint. |
| Site copy | `site-copy` scans `site/*.html` and `site/*.js`, skipping files starting with `_`. Page copy IDs start `NX-`, under "Pages" in `site-copy.txt`. |
| Contrast | `test_next_tokens_meet_contrast` converts the OKLCH tokens and checks text at 4.5:1 and lines and Manager colours at 3:1, in dark mode. Every token is checked or exempt with a reason. |
| Layout | the `next-*` views load at every tested width and engine, and every control is registered in `tests/layout/controls.py`. |
| Accessibility | axe-core (WCAG 2.2 AA) and the 48 px touch target check run on the `next-*` views, in dark mode. |
| Old addresses | `tests/layout/test_cutover.py` opens every row of the table below. |

## Old Addresses

The classic site was one page with the view in the hash, so a saved link such as `fantasyfoosball.net/#dynasty/games/7` still opens Home. `site/forward.js`, loaded first by Home, reads the hash and replaces the address with the page that now shows the same thing (`L` is the league key; next-site 9.9.13). A hash that does not start with a league key leaves Home as it is.

| Classic address | Opens |
|---|---|
| `#L`, `#L/predictions`, any unknown page | `index.html?league=L` (Home) |
| `#L/games/N` | `week.html?league=L&week=N` |
| `#L/games` | `week.html?league=L` |
| `#L/war` | `players.html?league=L&tab=standings` |
| `#L/positions` | `players.html?league=L&tab=positions` |
| `#L/managers` | `managers.html?league=L` |
| `#L/managers/<name>` | `managers.html?league=L&manager=<id>` when the name matches, otherwise the wall |
| `#L/league`, `#L/league/records` | `history.html?league=L&tab=records` |
| `#L/league/records/players` | `history.html?league=L&tab=records&kind=players` |
| `#L/league/schedule[/swap][/Y]` | `schedule.html?league=L[&view=swap][&season=Y]` |
| `#L/league/draft[/table][/Y]` | `history.html?league=L&tab=drafts[&dview=table][&draft=Y]` |
| `#L/league/preseason[/Y]` | `preseason.html?league=L[&season=Y]` |
| `#L/league/trades[/history]` | `history.html?league=L&tab=trades` |
| `#L/league/trades/<tx>` | `history.html?league=L&tab=trades&trade=<tx>` |
| `#L/league/trades/<tx>/tree/<uid>` | `history.html?league=L&tab=trades&trade=<tx>&view=tree&side=<uid>` |

- **Manager names (9.9.13.1):** the name is matched, ignoring case, against the Manager's Sleeper user id, the directory name, then the Sleeper display name, in the league's managers file.
- **`/next/` addresses (9.9.14):** a `/next/` path no longer exists, so GitHub Pages answers it with `site/404.html`. Its script replaces the address with the same path at the root, keeping the query and hash (`/next/week.html?league=redraft#game-2` opens `/week.html?league=redraft#game-2`). Any other missing address shows a short not-found note with a link to Home (copy IDs `NX-1901` to `NX-1904`).

## Keeping This Document Current

Update this document and redraw the diagram in the same change whenever any of these change:
- the shell (`site/shell.js`, `site/timeline.js`, `site/leaders.js`);
- the old address forwarding (`site/forward.js`, `site/404.html`), with the Old Addresses table and `tests/layout/test_cutover.py` kept row for row;
- the chart helpers (`site/charts.js`);
- the tokens (`site/tokens.css`);
- the shared data path (`site/data.js`);
- the Week tab's files (`site/week.js`, `site/week-game.js`, `site/week-util.js`, `site/names.js`, `site/week-recap.js`, `site/week-bracket.js`).

A tab change that only adds its own page script needs a line here only if it adds to the shell's API. Keep the Manager colour section in step with `config/leagues.yaml` and with the colour-blind check when a colour changes.
