# Design

## Context

See proposal.md (Why) for the motivation. The state this design works from:

- **Method page pattern.** `/next/trades-scored.html` and `drafts-graded.html` are the model for a page outside the
  tabs. Each has `body data-tab`, `#site-header`, `#leaders`, `main#main`, an `sc-back` link and `nav#tab-bar`, and
  loads `shell.js` plus its own script, which starts in `onShell(() => {...})`. Their links to "How Pick Values
  Work" still point at the classic `../pick-values.html`.
- **Season page links.** `season.js` `cardsHtml` builds its classic links as `../#${key}/league/${path}/${year}`
  (the Preseason card), and the Strength of Schedule section links to `../#…/league/schedule/…`.
- **Data.** Everything the four pages need is built already, and listed in `site/data/index.json`:
  - per league: `preseason` and `schedule` (each a `file`);
  - top level: `calibration` (`calibration.json`) and `pick_values` (`pick-values.json`).

  The classic pages (`site/preseason.js`, `schedule.js`, `calibration.js`, `pick-values.js`) read the same files.
  The two classic method pages draw with Chart.js; `/next/` draws with Plot through `charts.js` (the method
  pages ended up as hand-drawn SVG; see decision 10).
- **Shared pieces on `/next/`:**
  - `help.js` gives the "?" tooltips (`helpHtml`, `wireHelpHover`);
  - `season-tables.js` `gradePill` draws the A–F pills;
  - `players-standings.js` has the sortable heading pattern (`ps-sort` buttons with `aria-sort`);
  - `charts.js` has `token`, `plotDefaults`, `gridMark`, `divergingScale` and `managerColour`.
- **Manager colours.** `tokens.css` holds `--mgr-h1..h6-light` (L .695) and `-deep` (L .535). The deep tones
  are made for fills and lines (3:1) and are too dark for text on `--card` (L .21).
- **Trade trees.** `treeLayout` (`history-trade.js` line 124) is pure arithmetic over `TREE` and `treeOf`. Its
  file imports DOM-facing modules, though, so Node cannot load it without them. Today the layout check runs
  the tree-line rule on two trees in a browser.

## Goals / Non-Goals

**Goals:**

- The four pages reach the classic pages' content, using the redesign's shell, tokens and chart helpers.
- Strength of Schedule and Preseason Grades are built as boards R17 and R18 show them, with the owner's verdicts.
- `/next/` keeps no link into the classic site for these four features, so `next-cutover` can delete it.
- Every trade tree in both leagues is checked by one fast test that needs no browser.

**Non-Goals:**

- No new data, calculations or build steps. If a figure is missing from a file, the page leaves it out; the
  builder is not changed.
- No forwarding of classic addresses. That belongs to `next-cutover`.
- The classic pages stay as they are until the cutover. Their tests and controls stay too.
- No redraft grade revision (backlog) and no change to how the Season page draws its own Strength of
  Schedule bars.

## Decisions

1. **Four standalone pages in the method page pattern, not new tabs or Season sections.**
   - Each page has its own HTML file, `data-tab="season"` (or `"history"` for pick values, beside its two
     method pages), and a back link to the page it came from.
   - Alternative: sections inside `season.js`. Rejected because that file is already the largest page script,
     and the detail tables are wide enough to need their own scroll and layout rules.
   - Alternative: a `?view=` on the Season page. Rejected because it makes the Season address carry two kinds
     of page.

2. **One script per page, a shared stylesheet per pair.**
   - `preseason.js` and `schedule.js` share `season-detail.css` (season chips, table frame, pinned column,
     phone list).
   - `calibration.js` and `pick-values.js` share `method.css`, the prose column and figure frame. These styles
     move out of `trades-scored`'s inline rules only if they match exactly; otherwise they are copied, and the
     cutover's clean-up can merge them.
   - Text lives in the page scripts with `/*copy:ID*/` markers, as `season-text.js` does.
   - All imports carry `?v=__BUILD__`.

3. **Addresses: `?league=&season=`; `?view=ranks|swap` on Schedule.**
   - These follow `withLeague` and the Season page.
   - A missing or unknown season falls back to the latest season in the file.
   - The Schedule view toggle writes `view` with `history.replaceState`, as other `/next/` toggles do.

4. **Weekly Ranks colours come from the Season page's week table.**
   - Each week's opponent rank (1 = highest scorer that week) is placed in one of four equal groups. The groups
     map to `--heat-b3`, `--heat-b1`, `--heat-w1` and `--heat-w3`, the same scale the Season week table uses.
   - Forecast weeks (`upcoming`) get a dashed border and no fill.
   - Cell text is the rank only. The opponent's name and points go in the cell's `title` and `aria-label`, so
     hover and screen readers both get them.
   - Alternative: the classic quarter colours. Rejected by the owner's verdict ("match the season table").

5. **Schedule Swap colours use `divergingScale` with fixed breakpoints.** The breakpoints are 0.25, 1 and 2 wins,
   above or below the Manager's own result. The cell on the Manager's own schedule gets an inset gold ring
   (`--gold`). The Range column is dropped (owner).

6. **Names in their colours through a text tone, not dots.**
   - `tokens.css` gains `--mgr-h1..h6-text`: the `-deep` colour with L raised to the lowest value, in steps of .01,
     that reaches 4.5:1 on `--card` and `--raised` (0.62 to 0.66 as built; .60 was the first guess), hue and chroma kept.
     `-light` colours already pass and are used as they are.
   - As built, `week-util.js` `textTone(slot)` gives it (the plan named `names.js` or `charts.js`); it is a `text` flavour that maps a Manager's configured colour
     to its text token.
   - `tests/test_colour_contrast.py::test_manager_text_tones` checks each text token at 4.5:1 or more on
     `--card` and `--raised`.
   - Alternative: lighten every colour to one L. Rejected because it would flatten the light/deep pairs that
     tell Managers apart.

7. **Grades explain themselves through `help.js`.**
   - Each pill is wrapped as a help trigger whose text is that grade's meaning (A: well above the league's
     forecast, and so on, taken from the classic key's wording).
   - Hover, focus and tap all open it, so it works on phones. No key sits under the table (owner).

8. **Sorting reuses the `players-standings` heading pattern.**
   - Buttons in `th`, `aria-sort` on the sorted column, and an arrow.
   - Preseason sorts by title share by default. Schedule sorts by "1st Hardest" rank by default.
   - On phones, Preseason shows a list with a Sort `select`, styled at 48 px or taller.

9. **Phones: the Schedule table scrolls inside its frame with the Manager column pinned** (`position: sticky`).
   - Summary columns come before the week columns, so the first screen shows the answer.
   - Preseason switches to the list below 700 px, the same breakpoint the Season page uses.

10. **Method page charts are redrawn for `/next/`.**
    - As built (apply, 2026-12-12): hand-drawn SVG from `method.js`, not Plot. Plot's tips answer the pointer only,
      and 7.9.3.2 and 8.3.6.1 ask for each value on keyboard focus too; History's draft charts already draw SVG
      without a library. A chart is one tab stop and the arrow keys step through its marks. Charts are drawn
      at the width they are shown, so their text stays 12 px on phones.
    - Calibration: the reliability diagram (forecast against observed, with the diagonal) and the PIT
      histogram.
    - Pick values: value by pick, as the classic page draws it.
    - Each chart gets a legend, hover text and a table view (`<details>` with the figures), the pattern
      `drafts-graded` uses.
    - Explanations keep the classic text, edited for the nomenclature (Forecasts, not odds), each with a
      copy ID.
    - If the file is missing or empty, the page shows the not-run message (`calibration`) or the not-built
      message (`pick_values`).

11. **Links.**
    - `season.js`: the Preseason card goes to `preseason.html?league=&season=`. The Strength of Schedule link
      goes to `schedule.html?league=&season=`. A "How good are these Forecasts?" link goes below the standings.
    - `home.js`: the same link goes below the movement chart.
    - `trades-scored.html` and `drafts-graded.html`: `../pick-values.html` becomes `pick-values.html`.
    - The two method pages keep their classic file names, so `next-cutover` can move `/next/` to the root
      without forwarding them.

12. **The tree layout moves into `site/next/tree-layout.js`, with no imports.**
    - It exports `TREE`, `treeOf` and `treeLayout`. `history-trade.js` imports them from it and re-exports
      them, so existing imports keep working.
    - `tests/js/tree_layout.test.mjs` uses `node:test`. For each league it loads `site/data/<league>/trades.json`
      (path from `index.json`), lays out every root with a tree, and asserts the rules:
      - no two card boxes overlap;
      - no two edge segments share a stretch;
      - no edge segment crosses a card it does not end at.
    - The test reuses the geometry the layout check's browser test uses, ported to plain JavaScript.
    - `tests/test_tree_layout.py::test_every_tree_laid_out` runs `node --test` and skips with a reason if Node
      is missing, so the local pytest run includes it.
    - `.github/workflows/site.yml` runs it after the build, before the Pages upload.
    - Alternative: run every tree in the Playwright check. Rejected as too slow: there are hundreds of trees,
      and the layout check is at its time budget.

13. **Tests.**
    - `tests/layout/test_next_preseason.py`, `test_next_schedule.py` and `test_next_method_pages.py` verify the
      new requirements by name (the `Verified by` fields in the delta specs), at 1280 and the four phone
      widths. They follow the shape of the existing `/next/` page tests.
    - The new controls go into `tests/layout/controls.py`: season chips, sort headings, the phone Sort select,
      the Ranks/Swap toggle and the chart table views.
    - `tools/layout_run.py` maps the new pages to their tests, so `--changed` picks them up.

**Feature docs affected:**

- `docs/next-site.md`: the four new pages, the text tone and the tree module. New files registered.
- `docs/preseason.md`, `docs/strength-of-schedule.md` and `docs/pick-values.md`: where each feature now shows.
  New page scripts registered.
- `docs/simulation.md`: the calibration page's new address.
- `docs/trades.md`: the tree layout's new module and its Node check.

Each doc's diagram is redrawn.

## Risks / Trade-offs

- **[Layout check time grows by 60 to 80 tests while the classic tests remain]** → Phone checks are limited to
  360 and 440 except where a requirement names the full range. The run time is reported against the 20-minute
  target. The surplus goes when `next-cutover` retires about 300 classic tests.
- **[A text tone at L .60 may still miss 4.5:1 on `--raised` for the darkest hue]** (it did, for every hue) → The contrast test runs
  first. If a hue fails, its L is raised in steps of .01, hue and chroma kept, and the value is recorded in the
  token comment.
- **[The Node test and the browser test could disagree about geometry]** → Both read box sizes from `TREE`. The
  browser test stays for the two drawn trees, and a mismatch would show as one passing and the other failing.
- **[Node is missing on the owner's machine or in CI]** → Pages CI uses `actions/setup-node`. Locally the pytest
  wrapper skips with a visible reason instead of failing.
- **[Two copies of each feature (classic and `/next/`) until the cutover]** → This is accepted. The classic
  pages are frozen, and fixes go only to `/next/`.
- **[The calibration file may be missing early in a season]** → The not-run message is a tested state
  (7.9.3.3).

## Migration Plan

1. Build the pages, links, tokens, tree module and tests on `main` (no branch is needed; `/next/` is not the
   home page yet).
2. Run the whole layout check, the contrast, requirements and feature-doc tests, and the Node test. Then build
   and look at each page at 1280 and 390.
3. Commit and push when the owner asks. The site workflow deploys `/next/` with the new pages, and the classic
   site is untouched.
4. Rollback: revert the commit. No data or build output changes, so nothing else needs undoing.
