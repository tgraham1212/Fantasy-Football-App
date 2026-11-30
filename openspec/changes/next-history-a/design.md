# Design

## Context

See proposal.md, "Why". Current state:

- **`records.json`** (`src/ffapp/league_records.py`) already holds most of what the boards draw:
  - `champions`: record, points, runner-up, last place, best Player;
  - `standings`: rank, record, win %, 1st, 2nd and 3rd counts, playoffs, points difference, current flag;
  - `weekly`: eight team lists, 25 deep, each entry with user, opponent, season, week, value, rank and `current`;
  - `players`: best games, bench games, career points and championships, per position, 25 deep;
  - `season_bests` and `managers`.

  `ranked()` cuts every list to `TOP` (25) after ranking. The full candidate lists exist before that cut (`_weekly_candidates`, `_player_games`).
- **`roster-war.json`** (`src/ffapp/roster_war.py`) holds each Player-season's WAR split by roster. The export writes it before `records.json`.
- **The `/next/` page pattern** is set by Season:
  - an HTML shell with section slots;
  - a main module that loads the files and draws through `onShell`;
  - a tables module, a text module with copy IDs, and a page stylesheet;
  - test fixtures that edit the real built files per state (`tests/layout/season_states.py`);
  - views and controls registered in `tests/layout/controls.py`.
- **Former Managers** on Season are grey plain text (season-page 1.6.14). `managers.json` gives every Manager's colour, current flag and Best Player All-Time.

## Goals / Non-Goals

**Goals:**
- Overview and Record Book as boards R8-History and R8-RecordBook show them, with every R8-States state.
- Phone layout H2.
- The two carried links.
- The records file gains only what the boards need and the file lacks.

**Non-Goals:**
- Trades and Drafts sub-tabs (next-history-b). They link to the current site.
- Manager pages for current Managers (next-managers). Current Managers' names stay plain text on History.
- Earlier-season Draft and Preseason pages.

## Decisions

1. **Files.**
   - `history.js` holds:
     - state: the open tab, category, position, season filter, Manager filter and opened rows;
     - the address;
     - loading `index.json`, the league export, `records.json`, `managers.json` and `schedule.json`;
     - the former Manager card.
   - `history-overview.js` draws the champions, the season in progress, standings, record cards and titles.
   - `history-records.js` draws the team and Player lists, filters, the phone picker and the Top 25 dialog.
   - `history-text.js` holds the copy, NX-388 and on.
   - `history.css` holds the layout.
   - Each file is kept under about 300 lines, like Season's.

2. **Address.**

   | Key | Values |
   |---|---|
   | `tab` | `overview` (default) or `records` |
   | `cat` | a team key from `records.weekly`, or `best_games`, `season_war`, `career_war`, `career`, `bench_games` or `championships` |
   | `pos` | All by default |
   | `season` | the current season, when filtered |
   | `mgr` | the Manager filter |
   | `manager` | the former Manager card |

   - Links use `withLeague()`.
   - On a desktop, `cat` scrolls its list into view and outlines it. On a phone, it sets the picker.
   - Season and Week link with `history.html?tab=records&cat=<key>` and `history.html?manager=<id>`.

3. **Former Manager card: a `<dialog>` over Overview.**
   - It is shared with the Top 25 dialog: a close button, Escape, a click outside, and focus returned to the opener.
   - Opening it sets `manager=` with `replaceState`, and closing it removes it, so the address always reopens what is shown.
   - It opens for former Managers only. The data comes from `records.standings` (record, finishes, playoffs, difference, last places), `managers.json` (best Player) and the rank-1 entries in `records.weekly` and `records.players` that the Manager holds.
   - Alternative rejected: a separate page per Manager. That would be one more page to build and test, for 4 to 5 Managers per league.

4. **Season in progress card.**
   - It shows while the league export's season has no entry in `records.champions`.
   - It reads `title` from the export's teams: the top three by Title Forecast, with Forecast in the yellow probability style.
   - Before the draft, when the export's season is new with no Forecast, the card is left out.

5. **Row marks.**
   - The #1 row of every list is gold.
   - `current` entries get the silver season tag.
   - "New this week" marks an entry whose season is the current season and whose week is the latest finished week (`played_through` in `schedule.json`, as Season reads it).
   - The same rule covers Player game lists. Season and career lists never carry it.

6. **Filters fill the lists** (owner notes on the first build, 2026-11-29).
   - A season, Manager or position filter keeps the matching entries in rank order, so each list fills its top 5 and its Top 25 with that Manager's or season's results, still showing league ranks (position ranks when a position is chosen).
   - Career WAR, career points and most titles ignore the season filter, with an "All seasons" note (owner).
   - Under a Manager, biggest blowout counts the winner; closest game and the combined scores count both Managers.

7. **Career entries by Manager.** Career points count for the Manager with the most of the Player's points on the roster, career WAR for the one with the most roster WAR credit (`roster-war.json`), and titles for the one he won most titles with. Ties go to the Manager with more weeks of him on the roster (owner).

8. **Backend** (`league_records.py`).
   - **`players.season_war`** and **`players.career_war`** in `records.json`, top 25 per position, for Overview and Season (4.8.8, 4.8.8.1).
   - **`record-book.json`,** a separate compact file the Record Book loads only when it opens (`records` index entry `book`). For each team list, and each Player list (one list holding every position), it holds each entry in the top 25 for any combination of Manager (everyone or one), season (all or the current one) and position (all or the Player's own), found in one pass over the full ranked list. Each entry carries `rank` (league) and, for Players, `prank` (position).
   - The file is about 1.4 MB per league, roughly 150 kB compressed.
   - `records_export` takes an optional `roster` argument, passed from `export.py`.

9. **Layout.**
   - **1000 px and wider (board):**
     - Overview: champion cards in one row of up to five, then standings in 7 of 12 columns, with record cards and titles in the other 5.
     - Record Book: the filter row, then team lists in a 4-column grid, then the Player section with position chips and a 3-column grid.
   - **700 to 999 px:** two columns.
   - **Below 700 px (H2):**
     - champion rows that open in place, as `<button aria-expanded>`;
     - standings in five columns (rank, Manager, record, win %, finishes), where a tap opens seasons, playoffs and difference;
     - the Record Book as a picker (`<select>` styled as a 52 px control) over one list of 10, with Show all 25 opening the dialog.
   - Touch targets are 48 px.

10. **Colours.**
    - Gold, silver and bronze use the existing tokens `--gold`, `--silver` and `--bronze`.
    - The difference bar uses `--better` and `--worse`.
    - Former Managers use `--mgr-former`.
    - Any new pair goes through `tests/test_colour_contrast.py`.

## Risks / Trade-offs

- **[The Record Book file is large]** (about 1.4 MB, 150 kB compressed) → It loads only on the Record Book, never on Overview, Season or Week.
- **[The records file grows]** by two lists × 7 positions × 25 entries and `manager_bests`, about 16 users × 11 entries → roughly 60 kB uncompressed. Acceptable.
- **[`records_export` now depends on the roster WAR export]** → It's passed in from `export.py`, and computed when absent, so tests and the old site's build still work.

## Migration Plan

Additive:
- the new page replaces the placeholder at `/next/history.html`;
- `records.json` gains keys the old site ignores;
- rollback means reverting the commit.
