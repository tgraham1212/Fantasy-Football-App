# Tasks

## 1. Review and Tag

- [x] 1.1 Owner review of `disposition.csv`: any row changed is fixed in the generator and the deltas regenerated; `openspec validate next-cutover --strict` passes.
- [x] 1.2 Set the git tag `classic-site-final` on the current `main` commit, before any file moves. Verify: `git tag --list classic-site-final` shows it. Push it only with the owner's push step.
- [x] 1.3 Check that the tag runs: in a temporary worktree, `git checkout classic-site-final`, `python -X utf8 -m ffapp build` and a local server show the classic Forecasts page. Record the result in the 9.9.16 inspection row, then remove the worktree.

## 2. Archive the Classic Files

- [x] 2.1 Move the classic site files to `archive/classic-site/` with `git mv`: `index.html`, `app.js`, `calibration.*`, `pick-values.*`, `draft.js`, `games.js`, `league.js`, `managers.js`, `people.js`, `positions.js`, `preseason.js`, `refresh.js`, `schedule.js`, `sorting.js`, `trades.js`, `war.js`, `styles.css` and `vendor/chart.umd.js`. Keep `data.js`, `updates.js`, `version.js` and the other vendor files in `site/`. Verify: `git status` shows renames only.
- [x] 2.2 Write `archive/classic-site/README.md`: what the files are, that they are not deployed, scanned or tested, and how to run the tag. Verify: the README exists and `grep -r "archive/" site/` finds nothing.
- [x] 2.3 Copy the 11 retired specs to `openspec/specs-archive/classic-site/` with a README naming next-cutover and `disposition.csv`. Add the missing README to `openspec/specs-archive/pre-requirements-standard/`. Verify: 11 spec folders plus 2 READMEs.

## 3. Move the Redesign to the Root

- [x] 3.1 `git mv site/next/*` (pages, scripts, styles, `fonts/` and the `_` dev pages) to `site/`, then remove the empty `site/next/`. Verify: `ls site/next` fails and `site/index.html` is the Home page.
- [x] 3.2 Rewrite the `../data.js`, `../vendor/…` and `../updates.js` references to `./`, keeping `?v=__BUILD__`. Remove `setDataBase` and the base prefix from `data.js` and its callers. Verify: `grep -rn '\.\./' site/*.js site/*.html` finds nothing.
- [x] 3.3 Remove every `data-old` attribute, the shell's old-site link and its copy entry, and the `players.js` no-data link to `../#…/war`. The no-data text states only that Player data is not built yet (3.8.12). Verify: `grep -rn "data-old\|#\${" site/` finds no classic link, and `test_next_players.py::test_no_hub_data` passes after updating its expected text.
- [x] 3.4 Remove the `noindex` meta tag from every page (9.9.17). Verify: `grep -rln noindex site/` finds nothing.

## 4. Forwarding

- [x] 4.1 Write `site/forward.js` from the forwarding table in design.md, loaded first by `site/index.html` with `?v=__BUILD__`. It resolves Manager names from the league's managers file (9.9.13, 9.9.13.1). Verify: task 4.3's tests.
- [x] 4.2 Write `site/404.html`: forwards `/next/<path>?<query>#<hash>` to `/<path>?<query>#<hash>` and otherwise shows a not-found note with a Home link. The note carries a new `NX-` copy ID (9.9.14). Verify: task 4.3's tests.
- [x] 4.3 Write `tests/layout/test_cutover.py`: `test_classic_addresses_forward` (one parametrized case per table row, both leagues), `test_classic_manager_address` (known and unknown name) and `test_next_addresses_forward` (page, query and hash kept; the test server serves `404.html` for missing paths the way GitHub Pages does). Verify: all pass.
- [x] 4.4 Add the forwarding table and an "Old Addresses" section to `docs/next-site.md`. Verify: the doc's table matches the test cases row for row.

## 5. Team News and Trending Removed

- [x] 5.1 Move `stat_names` from `news.py` into `managers.py`. Remove `league_context`, `manager_stories` and the `news` field from the Managers file, then delete `src/ffapp/news.py` and `tests/test_news.py`. Verify: `python -X utf8 -m pytest tests -q -x --ignore=tests/layout` passes, and `grep -rn "ffapp.news" src tests` finds nothing.
- [x] 5.2 Remove the trending step: `cmd_trending`, its entry in the refresh steps and `OPTIONAL_STEPS`, `injuries.save_trending`, its store path, and its entry in `tallies.py`. Leave `data/trending/` in git. Verify: `python -m ffapp refresh --help` no longer lists trending, and the unit tests pass.
- [x] 5.3 Remove the news and trending sections from `Calculations.txt` and their entries from `tests/test_calculations_doc.py`. Verify: `tests/test_calculations_doc.py` passes.

## 6. Python Tools: Copy and Stamping

- [x] 6.1 `site_copy.py`: scan `site/*.html` and `site/*.js` only (skip `_` pages); drop `NEXT_DIR`, the classic prefixes and the classic `EXEMPT` rows. `stamp.py`: drop the subfolder wording. Update the `next/` paths in the `games_export.py` and `recap.py` docstrings. Verify: `python -X utf8 -m ffapp stamp-site` on a scratch copy stamps every page, and `tests/test_site_copy.py` passes.
- [x] 6.2 Run `python -X utf8 -m ffapp site-copy`. The classic entries leave `site-copy.txt` and the `NX-` entries stay. If the tests report pending edits, ask the owner before running `--apply`. Verify: `tests/test_site_copy.py` passes.

## 7. Tests and the Layout Registry

- [x] 7.1 Delete the 14 classic layout test files: `test_calibration_page`, `test_draft_page`, `test_forecasts_page`, `test_games_page`, `test_league_records_page`, `test_managers_behaviour`, `test_managers_page`, `test_pick_values_page`, `test_positions_page`, `test_preseason_page`, `test_schedule_page`, `test_trades_page`, `test_war_page` and `test_game_states` (also check which helper modules, such as `game_states.py`, only it used). Then remove the classic views and controls from `controls.py`. Verify: `test_every_control_is_listed` passes for every remaining view.
- [x] 7.2 In `test_layout.py`, remove the classic-only tests listed in design.md decision 6. Port `test_data_swap_keeps_the_visitors_place`, `test_live_bundle_swap_keeps_the_visitors_place` and `test_older_bundle_and_relay_down_are_ignored` to the Week page, keeping their names. Verify: they pass.
- [x] 7.3 Port `test_update_check.py`'s 3 tests to `week.html`, keeping their names. Verify: they pass.
- [x] 7.4 Remove the light-mode pass from `test_accessibility.py` (9.4.4) and the classic-token test from `test_colour_contrast.py` (9.7.1). Verify: both files pass.
- [x] 7.5 Point every test that opens `/next/…` or reads `site/next/…` at the root, including `conftest.py`, `test_recap_text.py` (`TEXT_JS`) and `tests/test_next_site.py`. Replace `test_next_pages_deploy_beside_current` and `test_next_pages_noindex_and_unlinked` with `test_pages_deploy_at_the_root`, `test_pages_open_to_search` and `test_classic_archive_outside_the_deploy`. Verify: `grep -rn "next/" tests` finds only intended text, and the tests pass.
- [x] 7.6 Write `tests/test_site_links.py::test_every_reference_resolves`: a static crawl of `site/` checking every `href`, `src`, `import` and `fetch` path that is a local file (data paths excepted) (9.9.15). Verify: it passes, and it fails when a reference is broken by hand.
- [x] 7.7 Shrink `tests/baselines/` (axe, touch, nomenclature, feature docs) by the classic entries. Regroup the shards in `tools/layout_run.py`. Verify: the baselines tests pass with no stale entries.

## 8. Requirements and Docs

- [x] 8.1 Add the 318 retired IDs to `openspec/retired-requirements.md`: 307 retired and 11 renumbered, each from `disposition.csv`, with the date and reason. Verify: `python -X utf8 -m pytest tests/test_requirements.py -q` reports no reused ID.
- [x] 8.2 Inspection checklist: add the 9.9.16 row, and re-date the rows of every modified requirement verified by Inspection (2.2.1, 4.5.3, 4.5.6, 4.5.9, 4.5.9.2, 5.3.3.2, 5.3.4.2, 9.3, 9.9.4, 9.9.8 and 11.1). Redraw with `python -X utf8 tools/requirements_diagram.py`. Verify: `tests/test_requirements.py` passes.
- [x] 8.3 Update `CLAUDE.md` and `openspec/config.yaml`: the accessibility check runs in the one dark mode. Verify: by reading both.
- [x] 8.4 Feature docs: drop the classic rows from every "Where It Shows" table, change `/next/` paths to root paths, and reword `docs/next-site.md`'s Cutover section to "done". Redraw every diagram tool named in design.md decision 8. Verify: `tests/test_feature_docs.py` passes.

## 9. Verify and Deploy

- [x] 9.1 Run the unit tests (`python -X utf8 -m pytest tests -q --ignore=tests/layout`) and the requirements check. Verify: both pass.
- [x] 9.2 Run the full layout check with `python -X utf8 tools/layout_run.py`, including the two whole-site accessibility tests. Report the minutes against the 20-minute target. Verify: no failures.
- [ ] 9.3 After the owner's push: watch the site deploy, then check the live site. `/` shows Home; `/#dynasty/games/7` opens Week 7; `/#redraft/league/trades` opens History, Trades; `/next/season.html?league=dynasty` opens `/season.html?league=dynasty`; `/calibration.html` and `/pick-values.html` show the redesigned pages. Verify: each address checked by hand or by a script against the live site.

## Workflow follow-up

- Commit the cutover as one commit after task 9.2, then fetch and rebase. Rerun `tests/test_requirements.py` and wait for it. Push `main` and the tag `classic-site-final` when the owner asks.
- Archive with spec sync. The 11 retired capabilities are removed from `openspec/specs/` (`retire_capabilities: true` in `.openspec.yaml`).
- Update the roadmap artifact (cutover done) and the next-cutover memory note.
