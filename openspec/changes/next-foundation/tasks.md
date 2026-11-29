# Tasks

## 1. Stamping and Site Copy Reach `next/`

- [x] 1.1 Make `stamp_site()` in `src/ffapp/stamp.py` replace `__BUILD__` in `*.html` and `*.js` in every subfolder except `data/` and `vendor/`. Add a test in `tests/test_site_files.py` that stamps a temporary site with a `next/` page and script and checks both carry the fingerprint. Verify with `python -X utf8 -m pytest tests/test_site_files.py`.
- [x] 1.2 Make `src/ffapp/site_copy.py` scan HTML and JS in `site/next/`, skipping `_charts-check.html`, and group `NX-` IDs under "Redesign". Add a test in `tests/test_site_copy.py` with a `next/` page holding an unmarked heading and check it is reported. Verify with `python -X utf8 -m pytest tests/test_site_copy.py`.

## 2. Data for the Shell (Additive Export)

- [x] 2.1 Add `playoff_weeks` (the weeks from `playoff_week_start` for `rules.rounds` rounds) to each league payload in `src/ffapp/export.py`. Add `tests/test_next_site.py::test_playoff_chips_follow_league_settings`, covering a league starting playoffs in week 15 (gives `[15, 16, 17]`) and in week 14. Verify the test passes and `python -m ffapp build` writes the field.
- [x] 2.2 Add a `colours:` map per league to `config/leagues.yaml`. Key it by Sleeper user id with the Manager's name in a comment, give values `h1-light` to `h6-deep`, and fill both leagues from the canvas palette. Export `colour` per team in `<league>.json` and per Manager in `managers.json`, with `null` for former Managers and for any unlisted Manager. Verify with `python -m ffapp build` and a look at both files.
- [x] 2.3 Add `tests/test_next_site.py::test_manager_colours_fixed_and_clear_of_blue_and_red`. It checks that every current Manager has one slot, that no slot repeats in a league, that every listed id is in the league, and that every slot hue in `next/tokens.css` is at least 20 degrees from 250 and from 25. Verify it passes, and that it fails when a slot is duplicated.
- [x] 2.4 Update the `Calculations.txt` export notes only if the export section lists payload fields. Otherwise record "no calculation change" in the change notes. Verify with `python -X utf8 -m pytest tests/test_calculations_doc.py`.

## 3. Shared Plumbing Gets a Data Base Path

- [x] 3.1 Add `setDataBase(prefix)` and `dataBase()` to `site/data.js`, with default `""`, and use the prefix for fetches and overlay keys. Make `site/updates.js` read `dataBase()` for `data/index.json` and `version.json`. Verify the current site is unchanged: `python -X utf8 -m pytest tests/layout/test_layout.py -k "data_swap or live_bundle or older_bundle or refresh_note"` passes.
- [x] 3.2 Add a one-line note on the data base path to `docs/refresh-modes.md` and `docs/simulation.md`, and redraw with `python -X utf8 tools/refresh_modes_diagram.py` and `python -X utf8 tools/simulation_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.

## 4. Tokens, Fonts and Charts

- [x] 4.1 Add the self-hosted woff2 fonts (Newsreader 400/600/700, Atkinson Hyperlegible 400/700, Latin subset) under `site/next/fonts/`, with their OFL licence files. Verify the files load from `/next/` with no request to another host (browser network panel on a local server).
- [x] 4.2 Write `site/next/tokens.css`, dark only on `:root` in `oklch()`, with the groups in design.md decision 3: surfaces, text, diverging, probability, medals, position pills, live, the 12 Manager slots plus `--mgr-former`, type scale and spacing. Verify with 4.3.
- [x] 4.3 Add `tests/test_colour_contrast.py::test_next_tokens_meet_contrast`. It parses `next/tokens.css` in dark mode only and classifies every token as text, line or background, or exempts it with a reason. It checks text at 4.5:1 against page, card and raised, and lines and Manager colours at 3:1 against page and card, naming the `/next/` site on failure. Add an OKLCH parser to `tools/team_palette.py` if it lacks one. Verify it passes, and that it fails naming `/next/` when a muted token is lowered to 4.1:1.
- [x] 4.4 Run the 12 Manager colours through a colour-blind separation check (the dataviz validator, adjacent pairs, dark surface). Fix any failing pair by lightness only. Verify the validator reports no FAIL, and record the result in `docs/next-site.md`.
- [x] 4.5 Vendor `site/vendor/d3.min.js` (d3 7.9.0) and `site/vendor/plot.umd.min.js` (@observablehq/plot 0.6.16), noting versions and licences in `site/vendor/README` (create it if missing). Write `site/next/charts.js` with `token()`, `plotDefaults()`, `divergingScale()` and `managerColour()`, and an unlinked `site/next/_charts-check.html` that draws one diverging bar chart and one Manager-coloured line. Verify the check page renders in a browser with no console errors.

## 5. Shell: Pages, Navigation, League Switch

- [x] 5.1 Create the six pages: `site/next/index.html`, `week.html`, `season.html`, `managers.html`, `players.html` and `history.html`. Each has `<meta name="robots" content="noindex">` and loads `tokens.css`, `shell.css` and `shell.js` with `?v=__BUILD__`. Each has a placeholder main with a copy ID (`NX-`) that says the page is being rebuilt and links to the current site's matching page. Verify `tests/test_next_site.py::test_next_pages_deploy_beside_current` and `::test_next_pages_noindex_and_unlinked`, written here, pass.
- [x] 5.2 Write `site/next/shell.js` and `shell.css`.
  - `setDataBase("../")`, load `index.json`, and read `?league` (default: the first league) and `?week`.
  - Render the desktop header: league name, six tabs with `aria-current="page"` on the open one, and the Dynasty/Redraft switch.
  - At widths below 700 px, render the P3 bottom tab bar: icons with labels, targets of at least 48 x 48 px, and body padding plus `env(safe-area-inset-bottom)`.
  - Call `initUpdates` so the new-version note and the live overlay work, and style `.version-note`.
  - Verify by hand at 390 and 1280 px on a local server.
- [x] 5.3 Register the views (`next-home`, `next-week`, `next-season`, `next-managers`, `next-players`, `next-history`) and the controls (tab links, league switch) in `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout/test_layout.py -k next` passes, covering every-control-listed, controls-keep-the-layout and no-sideways-scroll.
- [x] 5.4 Add `tests/layout/test_next_shell.py` with `test_six_tabs_in_order`, `test_phone_tab_bar`, `test_league_switch_keeps_the_tab`, `test_dark_whatever_the_preference`, `test_live_bundle_reaches_next` and `test_new_version_note_on_next`. Verify they pass.

## 6. Season Timeline, Stepper and Sheet

- [x] 6.1 Write `site/next/timeline.js`. It builds chips from `regular_season_weeks`, `playoff_weeks` (named Quarters, Semis and Final by rounds left), `games.current` and the live flag. It marks past, current and future weeks. At 700 px and wider it draws the chip row on Home and Week; Draft and Preseason link to `season.html` and weeks to `week.html?week=N`. Verify `test_timeline_chips` (19 chips for the dynasty league in week 12, with week 12 Live) passes.
- [x] 6.2 Below 700 px, draw the stepper: previous and next buttons at 48 x 48 px, and the shown week with its Live mark. Tapping the label opens the season sheet, a bottom `<dialog>` with every chip in 6 columns; choosing a chip navigates, and Escape or a tap outside closes it. Register the `next-week-sheet` view and the stepper and sheet controls in `tests/layout/controls.py`. Verify `test_week_stepper_and_sheet` and `pytest tests/layout/test_layout.py -k next` pass.

## 7. Accessibility and Copy

- [x] 7.1 Add the `next-*` views to `tests/layout/test_accessibility.py` with a per-view mode list (dark only for `next-*`, both for the rest), and include them in the touch-target check. Verify `python -X utf8 -m pytest tests/layout/test_accessibility.py` passes with no new baseline entries.
- [x] 7.2 Run `python -m ffapp site-copy` to add the `NX-` entries. Verify `python -X utf8 -m pytest tests/test_site_copy.py` passes. If it reports pending edits, ask the owner before running `--apply`.

## 8. Requirements and Feature Doc

- [x] 8.1 Run `python -X utf8 tools/requirements_impact.py 9.7.1`, `... 9.4` and `... 9.4.4`, and review the requirements listed (9.7.1.1, 9.4.4.1, and those under 9.4) for effects. Record the outcome in the change notes. Verify that none needs a change beyond the deltas in this change, or add its delta.
- [x] 8.2 Add inspection rows to `openspec/inspection-checklist.md`:
  - for 9.9.4 (`site/next/tokens.css` diverging tokens and their use in `site/next/charts.js`);
  - for 9.9.8 (`site/next/charts.js` reads every colour from the tokens);
  - a re-inspection note on 9.7 for linked 9.9.x.

  Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 8.3 Redo the dated standard reviews of `project-standards` and `layout-checks` (changed) and add one for `next-site` (new) in `openspec/inspection-checklist.md`. Redraw the requirements diagrams with `python -X utf8 tools/requirements_diagram.py`. Verify `tests/test_requirements.py` passes.
- [x] 8.4 Write `docs/next-site.md`:
  - what it does;
  - Code, Runs and Tests;
  - Diagram;
  - the build-beside approach;
  - the shell API for tab changes (`shell.js` exports, `charts.js` helpers, tokens);
  - Manager colours and the CVD result;
  - data sources;
  - checks;
  - the cutover plan;
  - Keeping This Document Current.

  Write `tools/next_site_diagram.py` and register the doc in `tests/test_feature_docs.py` with `site/next/shell.js`, `site/next/timeline.js`, `site/next/charts.js`, `site/next/tokens.css` and `site/data.js`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.

## 9. Integration

- [ ] 9.1 Run the full suite with the layout check (`LAYOUT_REQUIRED=1 python -X utf8 -m pytest`). Verify it passes and the run time stays within the 20-minute code-push budget.
- [x] 9.2 Stamp a copy of the site (`python -m ffapp stamp-site --site <temp copy>`, never the checkout) and serve it. Verify that `/` matches the current site, and that `/next/` shows all six pages, the timeline on Home and Week, the phone bar, stepper and sheet at 390 px, and the league switch, with every script URL stamped.

## Workflow follow-up

- Commit and push when the owner asks (fetch and rebase first). Then confirm `/next/` on fantasyfoosball.net after the deploy.
- Archive with spec sync after the owner confirms the deploy.
- Next change: `week-data`, then the phone wireframe for Week, before `next-week-live`.
