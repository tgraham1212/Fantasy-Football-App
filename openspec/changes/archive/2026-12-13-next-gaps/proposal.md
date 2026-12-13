# Proposal

## Why

Four things the classic site shows have no home on the redesign yet: each season's preseason grades, the
Strength of Schedule detail (Weekly Ranks and Schedule Swap), the calibration page ("How Good Are These
Forecasts?") and the pick values page ("How Pick Values Work"). The Season page and two `/next/` method pages
still link to the classic site for them. The cutover retires the classic site (owner, 2026-12-12: no `/classic/`,
the old site archived in git, not served), so these need `/next/` homes first. This change closes those gaps;
`next-cutover` follows it.

## What Changes

- **Preseason Grades page** (`/next/preseason.html`), opened from the Season page's Preseason card in place of the
  classic tab. Built to board R17-PreseasonGrades (canvas page Round 13):
  - each season's table sorted by title share: grade, Manager, the title, playoffs and last-place shares with
    bars, Forecast record, points a week, Wins Saved and the finish, with medal colours for the top three;
  - redraft seasons add the Draft Strength column, without the classic note under it;
  - season chips switch the year; a grade explains itself on hover or tap, with no key under the table;
  - on phones, a list with a Sort button.
- **Strength of Schedule page** (`/next/schedule.html`), opened from the Season page's Strength of Schedule
  section in place of the classic tab. Built to board R18-ScheduleStrength:
  - **Weekly Ranks:** each week cell shows only the opponent's rank that week, coloured as on the Season page's
    week table (blue for the week's top scorers, red for the lowest). The opponent and their points show on
    hover. Forecast weeks have a dashed edge.
  - **Schedule Swap:** wins under every schedule, with your own ringed in gold, and Own, Average and Index
    columns. There is no Range column.
  - On phones the table scrolls inside its box, with the Manager column pinned.
- **Manager names in their colours** on both pages, with no colour dots. A new text tone raises the deep
  Manager colours to the lowest lightness that meets 4.5:1 contrast on the cards (0.62 to 0.66 by hue; hue and
  chroma kept).
- **Calibration page** (`/next/calibration.html`): the classic page's figures and explanation in the redesign's
  shell, with its charts redrawn in Plot. Linked from the Season page's standings and Home's Forecast movement
  chart.
- **Pick values page** (`/next/pick-values.html`): the classic page in the redesign's shell, its charts redrawn
  in Plot. The redesign's "How Trades Are Scored" and "How Drafts Are Graded" pages link here instead of to the
  classic page.
- The two method pages keep their classic file names, so at the cutover their old addresses keep working with
  no forwarding.
- **Trade tree check without a browser:** the tree layout moves into a module of its own, and a Node test checks
  every trade tree of both leagues: no two cards overlap, no two lines share a stretch, and no line runs behind
  a card. The site workflow runs it. Today only two trees are checked, in a browser.

Not changed: the classic site and its pages (still live until the cutover), the data files and their
calculations (every figure already exists in `preseason.json`, `schedule.json`, the calibration report and
`pick-values.json`), and the Season page's own Strength of Schedule bars and Preseason to Now section.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `season-page`: the Strength of Schedule section and the Preseason card link to the new pages (1.6.4, 1.6.7);
  the Strength of Schedule page (new, under 1.6.4) and the Preseason Grades page (new, under 1.6.7).
- `odds-calibration`: the calibration page on the redesign, and where it is linked from (new, under 7.9).
- `pick-values-page`: the pick values page on the redesign, and the method pages that link to it (new, under
  8.3).
- `next-site`: the Manager colours' text tone (new, under 9.9.5).
- `history-page`: every trade tree of both leagues is checked against the tree-line rule (new, under
  4.14.9.5.3.5).

## Impact

- **Code (site):**
  - new `site/next/preseason.html`, `preseason.js`, `schedule.html`, `schedule.js`, `season-detail.css`,
    `calibration.html`, `calibration.js`, `pick-values.html`, `pick-values.js` and `method.css`;
  - new `site/next/tree-layout.js`, holding `treeLayout` moved out of `history-trade.js`;
  - changed: `season.js` and `season-text.js` (links), `home.js` (calibration link), `tokens.css` (text tone),
    `drafts-graded.html` and `trades-scored.html` (pick values link).
- **Code (tests and tooling):**
  - new `tests/layout/test_next_preseason.py`, `test_next_schedule.py` and `test_next_method_pages.py`;
  - new `tests/js/tree_layout.test.mjs`, run with Node's built-in test runner in `.github/workflows/site.yml`,
    plus a pytest wrapper so the local check runs it too;
  - controls in `tests/layout/controls.py`;
  - `tests/test_colour_contrast.py` for the text tone;
  - `tools/layout_run.py`'s page map for the new pages.
- **Docs:**
  - `docs/next-site.md`, `docs/preseason.md`, `docs/strength-of-schedule.md`, `docs/pick-values.md` and
    `docs/trades.md` gain the new pages and the moved tree layout;
  - their diagrams are redrawn, and the new files are registered in `tests/test_feature_docs.py`.
- **Data:** none new. The pages read existing files.
- **Budgets:** about 60 to 80 new layout tests against the 20-minute target. Most come back off at the cutover,
  when about 300 classic tests retire. The Node test runs in seconds.
