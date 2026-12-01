# Proposal

## Why

History's Drafts tab at `/next/` still opens the current site, and so does the Season page's Draft card. The current Draft tab also splits a pick's two grades across a switch: Steal or Reach on one view, Hit or Bust on the other.

The owner decided (2026-11-30, boards R10-Drafts-3 and PH-Drafts-2):
- **One page for every draft.** History's Drafts tab holds every season's draft, this season's included. The Season page's Draft card opens it.
- **No switch between grades, and no time switch.** What a draft's board shows follows from where the draft is in its life:
  - **Drafted, no games played** (both leagues): who picked, whom, the Player's ADP rank and a Steal or Reach pill.
  - **Games played** (this season's rookie draft; every redraft draft): the same cell, shaded by WAR against expected, with Hit, Bust or Unlucky pills beside Steal or Reach.
  - **A rookie draft from an earlier season:** each cell adds a graph of the pick against its Hit and Bust lines. It keeps updating until the pick's window ends.
- **Rookie picks are graded over three seasons against expected WAR.** A rookie pick's Hit or Bust compares its WAR since the draft with the WAR a pick in its round and third of the round is expected to have built up by then (the pick value curves). The margin stays 1.0 WAR. The season in progress counts by the weeks played.
- **Redraft keeps its rule:** one season against the draft slot's usual WAR in this league, margin 0.75.
- **Careers are tracked** for rookie picks, on every roster and on the drafting Manager's roster, so draft classes can be ranked by year and by Manager.
- **Managers are graded per draft** on the same marks: Steals, Reaches, Hits, Busts, Unlucky and WAR above expected.
- **Charts:** a chart of selected picks (up to six) against expected, and a scatter of draft day against the result.
- **Traded picks** carry a "from Manager" tag that opens the trade's page where that trade is on record.
- **Phone:** option P2. A map of the whole draft, a Manager picker and the list of picks.
- **Unlucky** pills keep the injury cross the current Draft tab uses.
- **In place:** the rookie grade changes in the shared draft file, so the current site shows it too.
- **One change:** the calculation and the page ship together.

Checks made before proposing:
- **Raw picks.** All 1,188 picks in the stored Sleeper draft records match `draft.json` on Player.
- **Hit and Bust lines.** A fixed 1.0 WAR margin and a margin growing by a third of a WAR per season were tried on all 180 rookie picks. Both give 17% Hits and 26% Busts after three seasons. The growing margin called 30% of picks a Bust after one season and later took 23 of them back; the fixed margin took back 5 labels in all. The owner chose fixed.
- **Against today's labels.** Of the 52 rookie picks that have a Hit, Bust or Unlucky today, 38 keep the same call and 14 lose it. Another 20 picks with no label today gain one (16 Busts, 4 Hits).
- **Traded picks.** 73 of 74 traded dynasty picks match a trade in `trades.json`; 4 of 20 redraft ones do (the 2021 and 2022 redraft trades are not in the trades file; the cause is not investigated here).

## What Changes

- **Rookie draft grading** (`src/ffapp/draft.py`, `draft.json`):
  - the window grows from two seasons to three;
  - Hit and Bust compare against expected WAR from the pick values, in place of the league's own slot WAR;
  - each pick gains its record after each season of the window, its career record and, when traded, its trade.
  - **BREAKING for the current site's Draft tab:** it reads the same file, so its rookie Hit, Bust and Slot WAR figures change with this build, and its method note is reworded to match.
- **Draft classes** (`draft.json`, dynasty): each class's career WAR against expected, per class and per Manager per class.
- **Managers summary:** counts of Steals, Reaches, Hits and Busts and total WAR above expected, per draft.
- **Drafts tab.** `history.html?tab=drafts` shows one draft, the latest at first:
  - a draft picker and a Board and Table switch;
  - the board, by state as above; the Table lists every pick with sortable columns;
  - Selected Picks Against Expected (earlier rookie drafts);
  - Draft Day Against the Result (any draft with games played);
  - Managers in the draft; a row sets the Manager filter, which outlines that Manager's picks;
  - dynasty: Draft Classes, Ranked and Each Manager's Classes; redraft: Managers across all drafts, and Keeper Eligible under the latest draft.
- **How Drafts Are Graded.** A new `/next/` page; short explanations open from the section headers.
- **Phone:** the draft map, the Manager picker and one list of picks, rows of at least 48 px.
- **Sub-tabs and Season:** Drafts becomes a tab of the page. The Season page's Draft card opens it on that season.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `league-draft`: 4.11.2, 4.11.2.1, 4.11.2.2, 4.11.2.2.1 and 4.11.4 change (rookie picks graded over three seasons against expected WAR; summary counts). New: 4.11.2.4 (rookie expected WAR), 4.11.2.5 (record by season), 4.11.7 (career record), 4.11.7.1 (draft classes) and 4.11.8 (a traded pick's trade).
- `history-page`: 4.14.1 changes (Drafts is a tab of the page). New 4.14.10 and its children cover the Drafts tab.
- `season-page`: 1.6.7 changes (the Draft card opens the Drafts tab).

### Requirements This Redesign Replaces (recorded, not changed here)
The old site keeps its Draft tab while it is live. On `/next/`, this change departs from it (league-draft-page 4.9.7 to 4.9.7.9.1):
- the Draft Day and Results switch becomes one cell showing both grades;
- the method note becomes header text and a page;
- the phone board becomes a map and a list;
- class rankings, the charts and the traded-pick link are new.

## Impact

- **Backend:** `src/ffapp/draft.py` (grading, record by season, career, classes, summary counts, traded pick's trade); `src/ffapp/export.py` (the trades export runs before the draft export so the draft file can name trades).
- **Data:** `site/data/<league>/draft.json` grows by the new fields (derived data, not in git).
- **Calculations:** `Calculations.txt` section 25, Draft Grades.
- **New site files:**
  - `site/next/history-drafts.js`: the tab's sections, the board and table;
  - `site/next/history-draft-charts.js`: the cell graph, the selected picks chart and the scatter;
  - `site/next/history-drafts-text.js`: copy, from NX-602;
  - `site/next/history-drafts.css`;
  - `site/next/drafts-graded.html` and `drafts-graded.js`: How Drafts Are Graded.
- **Changed site files:** `site/next/history.js` and `history.html` (the tab, its address keys, loading `draft.json` when the tab opens); `site/next/season.js` (the Draft card's link); `site/draft.js` only if a renamed field requires it.
- **Old site copy:** the Draft tab's method note (one entry in `site-copy.txt`) is reworded; the owner approves before it is applied.
- **Tests:** `tests/test_draft.py`; new `tests/layout/test_next_history_drafts.py`; draft states in `tests/layout/history_states.py`; views and controls in `tests/layout/controls.py`; `test_sub_tabs` and `test_detail_cards`.
- **Docs:** `docs/draft.md` and `docs/next-site.md`, with their diagrams redrawn; the dated reviews in `openspec/inspection-checklist.md`.
- **Roadmap:** 11 of 14 once shipped; next-players follows.
- **Unchanged:** Steal and Reach, redraft grading, keepers and Keeper Eligible, the pick values, the trades export's values, the refresh schedule and the stored data.
- **Context budget:**
  - files read: about 60k tokens (`draft.py`, `site/draft.js` for the old board and keeper matrix, `history.js`, `history-trades.js` as the tab pattern, `history_states.py`, `controls.py` around the History views, `test_draft.py`, boards R10-Drafts-3 and PH-Drafts-2);
  - files written: about 60k.
