## Why

With next-gaps shipped, every classic page now has a home at `/next/`. Calibration, pick values, Strength of Schedule and Preseason Grades were the last classic-only pages. Two sites now run side by side: two sets of pages, two stylesheets and two layout registries, and 115 classic controls in every layout run. The owner wants the classic site retired, but kept in the archive rather than deleted. The redesign then moves to the root of fantasyfoosball.net.

## What Changes

- **BREAKING (addresses).** The redesigned pages move from `site/next/` to `site/`. `/` becomes Home, and each tab page is served at `/<page>.html`.
- **Old links keep working (owner: "Forward both").**
  - Classic hash addresses (`/#<league>/<page>/<extra>`) open the matching page and state. The classic default, the Forecasts table, opens Home (owner choice).
  - Any `/next/...` address forwards to the same page and query at the root, through a `404.html`.
- **Classic site archived, not deleted.**
  - The git tag `classic-site-final` is set before the move and stays runnable.
  - The classic files move to `archive/classic-site/` with a README. That folder sits outside the deploy, and the site scanners and tests skip it.
  - The 11 classic page specs go to `openspec/specs-archive/classic-site/`.
- **Requirements (see `disposition.csv` in this change; 432 rows, one per affected requirement).**
  - **Retire 307:**
    - the classic page requirements;
    - the classic colour-token contrast checks;
    - Team News (4.7);
    - the Refresh Data button (5.4.4 to 5.4.4.3; owner: "Drop it");
    - 9.9.1 (noindex) and 9.9.2/9.9.2.1 (sharing data with a site that no longer exists).
  - **Move 25** requirements that describe data the redesign still reads:
    - Week files 2.2.x go to week-files.
    - The projected bracket goes to playoff-odds-simulation as 1.1.8.4.x.
    - The bottom measure goes to 1.1.9.6.x.
    - ELO and rating history 4.1.x and 4.3.x go to manager-ratings.
    - WAR data 3.2.x goes to player-war as 3.3.8.3 to 3.3.8.5.
    - Site-wide 9.2, 9.3, 11.1 and 11.1.1 go to next-site.

    A moved requirement keeps its ID while its primary parent survives. Otherwise it takes a new ID, and the old ID is listed as retired.
  - **Modify 93 kept requirements (owner: "Reword, keep IDs"):**
    - Addresses lose `/next/`.
    - Parents that retire are dropped from Traces to.
    - Verification moves from the classic layout tests to the /next/ tests.
    - The accessibility (9.4.4) and contrast (9.7.1) checks narrow to the one dark mode.
    - 9.9 is renamed "Redesigned site at the root".
  - **Add 7 to next-site:**
    - classic address forwarding (9.9.13, 9.9.13.1);
    - `/next/` forwarding (9.9.14);
    - every link resolves (9.9.15);
    - the archive tag and folder (9.9.16, 9.9.16.1);
    - open to search (9.9.17).
- **Code removed:**
  - the classic page scripts and stylesheet;
  - Chart.js;
  - `site/refresh.js`;
  - the base path in `data.js` (`setDataBase`);
  - the `data-old` links and the shell's old-site link;
  - Team News (`src/ffapp/news.py`, except the helpers `managers.py` imports) and the optional trending step in refresh.
- **Tests:**
  - The classic layout test files and their 115 registry controls are removed.
  - The shared tests (update check, data swap, live bundle, relay down) are ported to the redesigned pages and keep their names.
  - Baselines shrink.
- **Standards:** `CLAUDE.md` and `openspec/config.yaml` drop "light and dark mode" for the accessibility check.

## Capabilities

### New Capabilities

None. The new requirements fit in next-site.

### Modified Capabilities

- `next-site`:
  - 9.9 is renamed and reworded for the root;
  - 9.9.1, 9.9.2 and 9.9.2.1 retire;
  - 9.2, 9.3, 11.1 and 11.1.1 move in;
  - 9.9.13 to 9.9.17 are added;
  - `/next/` is dropped from the addresses.
- `week-files`: 2.2 to 2.2.3 move in from games-page.
- `playoff-odds-simulation`: adds 1.1.8.4 to 1.1.8.4.2 (projected bracket) and 1.1.9.6 and 1.1.9.6.1 (bottom measure).
- `manager-ratings`:
  - 4.1, 4.1.1, 4.1.2, 4.1.4, 4.3 and 4.3.1 move in, reworded to data;
  - 4.3.2 and 4.3.3 replace 4.2.5 and 4.2.6;
  - 4.6.6.1 drops a retired parent.
- `player-war`: adds 3.3.8.3 to 3.3.8.5 (were 3.2.9, 3.2.9.1, 3.2.4 and 3.2.6.1); 3.3 drops 3.2.
- `odds-calibration`:
  - 7.9 is reworded to the Season page and Home links;
  - 7.9.2, 8.1.1 and 8.1.2 are verified by the /next/ tests;
  - 7.9.3 and 7.9.3.5 lose `/next/`.
- `pick-values-page`: 8.3 to 8.3.5 are reworded and verified by the /next/ tests; 8.3.6 and 8.3.6.4 lose `/next/`.
- `site-updates`:
  - 5.3.3 is reworded to address state;
  - 5.3.3.1 retires;
  - 5.3.3.2 and 5.3.6 are reworded to the Week page;
  - 5.3.4.2 drops a retired parent.
- `manual-refresh`: 5.4.4 to 5.4.4.3 retire. The relay, 5.4 to 5.4.3.2, stays.
- `layout-checks`: 9.4 and 9.4.4 are reworded for one site in one dark mode.
- `project-standards`: 9.7.1 narrows to dark mode; 9.8 is verified by the /next/ name tests.
- Each of these drops a retired parent or loses `/next/` from its addresses:
  - `game-card-states`
  - `game-predictions`
  - `history-page`
  - `home-page`
  - `injury-history`
  - `manager-club-page`
  - `manager-history`
  - `player-profile`
  - `players-page`
  - `positional-rankings`
  - `season-page`
  - `week-page`
  - `weekly-recap`
  - `win-probability-added`
- Retired capabilities: every requirement is removed, and each spec moves to `openspec/specs-archive/classic-site/`.
  - `games-page`
  - `league-draft-page`
  - `league-odds-site`
  - `league-records-page`
  - `league-trades-page`
  - `manager-pages`
  - `positional-rankings-page`
  - `preseason-page`
  - `strength-of-schedule-page`
  - `war-leaderboard-page`
  - `team-news`

## Impact

- **Site:**
  - `site/next/*` moves to `site/`; the `../` imports become `./`.
  - The classic `site/*.js`, `styles.css`, `index.html`, `calibration.*` and `pick-values.*` files and `vendor/chart*` move to `archive/classic-site/`.
  - A new `site/404.html` and a forwarding module in `site/index.html` are added.
- **Python:**
  - `src/ffapp/stamp.py` and `site_copy.py` drop the `next/` subfolder and the NX/classic split. Copy IDs keep their values.
  - `news.py` is removed, and the helpers `managers.py` uses move into `managers.py`.
  - `cli.py` drops the trending step.
  - The `next/` paths in the docstrings of `games_export.py` and `recap.py` are updated.
- **Tests:**
  - `tests/layout/` loses 14 classic files and `controls.py` loses 115 controls.
  - `tests/layout/test_cutover.py` and `tests/test_site_links.py` are new.
  - `test_next_site.py` and `test_colour_contrast.py` are updated, `test_news.py` is removed, and `tests/baselines/` shrinks.
  - `tools/layout_run.py` regroups its shards.
- **Docs and tools:**
  - `docs/next-site.md` gains the forwarding table and the archive.
  - The "Where It Shows" tables across the feature docs are updated, and the diagrams are redrawn.
  - `openspec/retired-requirements.md` gains 318 IDs: 307 retired and 11 renumbered.
  - `openspec/inspection-checklist.md` gets new and re-dated rows, and the requirements diagrams are redrawn.
- **Deploy and data:** the workflow still uploads `site/`. The data files and the relay are unchanged; the relay only loses its button.
- **Rollback:** revert the cutover commit. The tag keeps the classic site runnable either way.
