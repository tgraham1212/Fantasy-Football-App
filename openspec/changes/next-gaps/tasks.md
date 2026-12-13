# Tasks

## 1. Manager Text Tones (9.9.5.3)

- [x] 1.1 Add `--mgr-h1..h6-text` to `site/next/tokens.css` (the `-deep` colours with L raised to .60, hue and chroma kept); add `tests/test_colour_contrast.py::test_manager_text_tones` (4.5:1 or more on `--card` and `--raised`) and verify it passes, raising L in .01 steps for any hue that fails
- [x] 1.2 Add a text flavour of the Manager colour lookup (`week-util.js` `textTone`) that returns the text token for a deep colour and the light token as is; verify by rendering a Manager with each colour on a scratch page

## 2. Tree Layout Module and Node Check (4.14.9.5.3.5.1)

- [x] 2.1 Move `TREE`, `treeOf` and `treeLayout` from `site/next/history-trade.js` into `site/next/tree-layout.js` (no imports), import and re-export them in `history-trade.js`; verify `tests/layout/test_next_history*` trade tree tests still pass
- [x] 2.2 Write `tests/js/tree_layout.test.mjs` (`node:test`): every tree of both leagues from `site/data/<league>/trades.json`, checking no card overlap, no shared line stretch, no line behind a card; verify `node --test tests/js/tree_layout.test.mjs` passes and fails when a `TREE` gap is set to 0
- [x] 2.3 Add `tests/test_tree_layout.py::test_every_tree_laid_out` (runs `node --test`, skips with a reason when Node is missing) and a Node step after the build in `.github/workflows/site.yml`; verify pytest runs it locally
- [x] 2.4 Update `docs/trades.md` (the module and its check) and redraw with `tools/trades_diagram.py`; verify `tests/test_feature_docs.py` passes

## 3. Strength of Schedule Page (1.6.4, 1.6.4.1–1.6.4.1.8)

- [x] 3.1 Create `site/next/schedule.html` (method page shell, `data-tab="season"`, back link to Season, `?v=__BUILD__` references) and `site/next/season-detail.css`; verify the page loads with the shell at 1280 and 390 px
- [x] 3.2 Write `site/next/schedule.js`: read `index.leagues[].schedule.file`, season chips, `?league=&season=&view=` address with fallback to the latest season; verify by opening `schedule.html?league=dynasty&season=2026`
- [x] 3.3 Build the Weekly Ranks table: record, 1st Hardest, Season, Played, week cells with rank only, opponent and points in `title`/`aria-label`, four equal colour groups from the Season week table's heat tokens, Forecast weeks dashed with no fill; verify against board R18 and the 1.6.4.1.3 scenario (CheefWiggum 1–12, 5.07, 4.92, 14 cells)
- [x] 3.4 Build the Schedule Swap table: wins under every schedule, own schedule ringed in `--gold`, Own/Average/Index, no Range, colours at 0.25, 1 and 2 wins; verify the 1.6.4.1.4 scenario (CheefWiggum 1.4/3.8/+2.4)
- [x] 3.5 Add sortable headings (`ps-sort` pattern with `aria-sort`), the measure explanations (`help.js`), names in their text tones, and below 700 px the pinned Manager column with summary columns first; verify by sorting and by viewing at 360 and 440 px
- [x] 3.6 Point the Season page's Strength of Schedule link (`season.js`) at `schedule.html?league=&season=`; verify the 1.6.4 scenario link
- [x] 3.7 Give every new text a copy ID, run `python -X utf8 -m ffapp site-copy`, and add the view toggle, season chips and sort headings to `tests/layout/controls.py`; verify `tests/test_site_copy*` and the controls registry test pass
- [x] 3.8 Write `tests/layout/test_next_schedule.py` with the tests named in the 1.6.4.1.x `Verified by` fields, and map the page in `tools/layout_run.py`; verify `python -X utf8 tools/layout_run.py --changed` passes them
- [x] 3.9 Update `docs/strength-of-schedule.md` and `docs/next-site.md` (new page, registered files) and redraw their diagrams; verify `tests/test_feature_docs.py` passes

## 4. Preseason Grades Page (1.6.7, 1.6.7.1–1.6.7.1.7)

- [x] 4.1 Create `site/next/preseason.html` and `site/next/preseason.js`: read `index.leagues[].preseason.file`, season chips, `?league=&season=` address; verify by opening `preseason.html?league=dynasty&season=2026`
- [x] 4.2 Build the table sorted by title share: grade pill, Manager in text tone, title/playoffs/last shares with bars, Forecast record, points a week, Wins Saved, Finish with medal colours (blank while in progress); Draft Strength column in redraft seasons with no note; verify the 1.6.7.1.3 scenario (Sean 35% first, Cory 24%) and redraft 2025
- [x] 4.3 Add sortable headings, the grade meaning on hover, focus or tap through `help.js` (no key), the season-in-progress text with its Season link, and the phone list below 700 px with a Sort select at least 48 px tall; verify the Finish sort scenario (Cory 1st, Z28kid86 2nd) and the phone list at 360 and 440 px
- [x] 4.4 Point the Season page's Preseason card (`season.js` `cardsHtml`) at `preseason.html?league=&season=`; verify the 1.6.7 scenario link
- [x] 4.5 Give every new text a copy ID, run `python -X utf8 -m ffapp site-copy`, and add the chips, sort headings, Sort select and grade triggers to `tests/layout/controls.py`; verify the copy and controls tests pass
- [x] 4.6 Write `tests/layout/test_next_preseason.py` with the tests named in the 1.6.7.1.x `Verified by` fields and map the page in `tools/layout_run.py`; verify they pass under `tools/layout_run.py --changed`
- [x] 4.7 Update `docs/preseason.md` and `docs/next-site.md` and redraw their diagrams; verify `tests/test_feature_docs.py` passes

## 5. Calibration Page (7.9.3–7.9.3.5)

- [x] 5.1 Create `site/next/calibration.html`, `calibration.js` and `method.css`: the model explanation (8.1, 8.1.1, 8.1.2 wording, in Forecast terms), the reliability and PIT charts (hand-drawn SVG, design decision 10) with legend, hover and a table view, and the not-run message when `index.calibration` is missing; verify at 1280 and 390 px and with the entry removed from a scratch copy of `index.json`
- [x] 5.2 Add the "How good are these Forecasts?" link below the Season standings (`season.js`) and below Home's movement chart (`home.js`); verify both links open the page
- [x] 5.3 Give every new text a copy ID, run `site-copy`, and add the table-view toggles to `tests/layout/controls.py`; verify the copy and controls tests pass
- [x] 5.4 Update `docs/simulation.md` and `docs/next-site.md` (where calibration shows) and redraw their diagrams; verify `tests/test_feature_docs.py` passes

## 6. Pick Values Page (8.3.6–8.3.6.4)

- [x] 6.1 Create `site/next/pick-values.html` and `pick-values.js` (`method.css`): the explanation, the value-by-pick charts (hand-drawn SVG, design decision 10) with legend, hover and table view, and the not-built message when `index.pick_values` is missing; verify at 1280 and 390 px
- [x] 6.2 Change the links in `site/next/trades-scored.html` and `drafts-graded.html` from `../pick-values.html` to `pick-values.html`; verify both open the new page
- [x] 6.3 Give every new text a copy ID, run `site-copy`, and register the controls; verify the copy and controls tests pass
- [x] 6.4 Write `tests/layout/test_next_method_pages.py` covering 7.9.3.x and 8.3.6.x by their `Verified by` names, mapped in `tools/layout_run.py`; verify they pass
- [x] 6.5 Update `docs/pick-values.md` and `docs/next-site.md` and redraw their diagrams; verify `tests/test_feature_docs.py` passes

## 7. Requirements Records

- [x] 7.1 Redo the dated standard review in `openspec/inspection-checklist.md` for `season-page`, `odds-calibration`, `pick-values-page`, `next-site` and `history-page`, and redraw with `python -X utf8 tools/requirements_diagram.py`; verify `tests/test_requirements.py` passes and `openspec validate next-gaps --strict` is valid

## 8. Integration Check

- [x] 8.1 Run `python -X utf8 -m ffapp build` (then `git checkout -- data/games`) and look at all four pages in Chrome at 1280 and 390 px against boards R17 and R18; verify no `/next/` page links to `../#`, `../preseason.html`, `../schedule.html`, `../calibration.html` or `../pick-values.html` (grep)
- [x] 8.2 Run the whole layout check with `python -X utf8 tools/layout_run.py`, including the two whole-site accessibility tests, plus `pytest tests/test_colour_contrast.py tests/test_requirements.py tests/test_feature_docs.py tests/test_tree_layout.py`; verify all pass and report the run's minutes against the 20-minute target

## Workflow follow-up

- Commit and push when the owner asks (fetch and rebase first; wait for `tests/test_requirements.py` before pushing).
- Update the roadmap artifact after deploy.
- Archive with spec sync when the owner asks, then propose `next-cutover`.
