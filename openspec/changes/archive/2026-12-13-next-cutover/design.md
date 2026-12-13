# Design

## Context

See proposal.md (Why). The state of things today:

- **Two sites in one deploy.** `site/` holds the classic site: one `index.html` with hash routing (`app.js` `parseHash`, `#<league>/<page>/<extra>`), plus `calibration.html` and `pick-values.html`. `site/next/` holds the 16 redesigned pages, which reach the shared files through `../`: `../data.js` 13 times, `../vendor/plot.umd.min.js` and `../vendor/d3.min.js` twice each, and `../updates.js` once. `data.js` takes a base path (`setDataBase("../")`).
- **Deploy.** `.github/workflows/site.yml` stamps through `python -m ffapp stamp-site` and uploads `site/`. GitHub Pages has no server redirects, but it serves `404.html` for any missing path.
- **Requirements.** Eleven specs describe only classic pages (324 requirements). Kept requirements trace into them 65 times, and every one of those keeps at least one other parent. A further 93 kept requirements name `/next/`, a classic test or a retired parent.
- **Layout registry.** 91 views (62 of them /next/) and 290 controls (115 classic). The 14 classic layout test files are listed in tasks.md 7.1.
- **Owner decisions so far.**
  - next-cutover explore: no `/classic/` folder; archive three ways; drop Team News; dark mode only.
  - Proposal round: forward both classic and `/next/` addresses; the classic default opens Home; shared classic requirements are reworded and keep their IDs; the Refresh Data button is dropped.

## Goals / Non-Goals

**Goals:**
- One site at the root, with no path to a classic page.
- Every old address lands on the page that now shows the same thing.
- The classic site can be brought back to life from git.
- The requirement tree stays clean: no dangling parents, no reused IDs, and every kept requirement verified by a test that exists.
- A faster layout run, because the 115 classic controls are gone.

**Non-Goals:**
- No new features and no visual changes to the redesigned pages.
- No pruning of exported data. Data fields that only the classic pages used, such as the weekly change on hover, stay in the export; a later change can prune them.
- No renaming of the `test_next_*.py` files, the `NX-` copy IDs or the `tools/*_diagram.py` names. The names stay. Only paths and text change.
- The refresh relay stays deployed (see Assumption A).

## Decisions

### 1. One disposition table drives the spec deltas

`disposition.csv` (in this change) has one row per affected requirement: ID, spec, title, action (retire, move, modify or add), destination, new ID and why. The 36 delta specs were generated from the main specs by `generate_deltas.py` (in this change), then checked with `openspec validate --strict` and the requirements standard (`tools/requirements_model.py check`). The only findings are the tests and the one checklist row this change still has to write. The table opens in Excel. Change a row there first, then rerun the generator, rather than editing 36 files by hand.

**Rules used:**

- **Retire** a classic-page requirement unless it describes exported data the redesign still reads.
  - It goes into `openspec/retired-requirements.md` with the date and reason.
  - Its tests may stay as regression tests when they test code that stays (for example `test_export.py`).
- **Move** a requirement whose backend test covers data the redesign reads.
  - It keeps its ID when its primary parent survives: 2.2.x, 4.1.x, 4.3.x, 9.2, 9.3, 11.1 and 11.1.1.
  - Otherwise it takes the next free ID under its new parent, and the old ID retires: 2.1.8 becomes 1.1.8.4, 1.3.7 becomes 1.1.9.6, 4.2.5 becomes 4.3.2, 3.2.9 becomes 3.3.8.3, and so on.
  - A kept requirement that traced an old ID now traces the new one.
- **Modify** a kept requirement when any of these applies:
  - it traces a retired ID (drop the ID);
  - it names `/next/` in its statement or scenarios (the address moves to the root; Rationale lines keep their history);
  - it is verified by a classic test (point it at the /next/ test);
  - it is one of the owner's "reword, keep IDs" set (7.9, 8.3.x, 5.3.x, 9.4.x, 9.7.1, 9.8).

  OpenSpec will not drop a scenario from a modified requirement, so 9.9 keeps its scenario name "Deploy with both sites", with its steps rewritten for the root.
- **Alternative considered:** keep the classic specs and only mark them retired. Rejected, because the requirements check, the diagrams and the impact tool would go on counting 324 dead requirements.

### 2. Move the files, then fix the paths

**Order:**

1. `git mv site/next/* site/`. The classic files that share a name (`index.html`, `calibration.html`, `pick-values.html`) are moved to `archive/classic-site/` first.
2. Rewrite `../data.js`, `../vendor/` and `../updates.js` to `./`.
3. Remove `setDataBase` and the `../` base from `data.js`, so data is always read from `data/`.
4. Remove the `data-old` attributes, the shell's "old site" link and the `players.js` no-data link (`../#league/war`).

**Kept as is:**

- `?v=__BUILD__` on every reference (CLAUDE.md).
- The dev pages `_charts-check.html` and `_recap-check.html`.
- The `fonts/` folder, which moves to `site/fonts/`.

**Alternative considered:** leave the pages in `next/` and redirect `/` to `/next/`. Rejected, because the owner wants the redesign to be the site, not a subfolder.

### 3. Classic addresses forward from the root page

`site/forward.js` is a small module that `index.html` loads before the shell.

- **When it acts:** when `location.hash` matches the classic grammar `#<league>[/<page>[/<extra>]]`, where `<league>` is a configured league key.
- **What it does:** builds the new address and calls `location.replace`, so the old address does not stay in the history.
- **No-JavaScript fallback:** none. The classic site needed JavaScript too.

**Forwarding table** (`L` is the league key; it also goes in `docs/next-site.md`; 9.9.13):

| Classic address | Opens |
|---|---|
| `#L`, `#L/predictions`, any unknown page | `index.html?league=L` (Home) |
| `#L/games/N` | `week.html?league=L&week=N` |
| `#L/games` | `week.html?league=L` |
| `#L/war` | `players.html?league=L&tab=standings` |
| `#L/positions` | `players.html?league=L&tab=positions` |
| `#L/managers` | `managers.html?league=L` |
| `#L/managers/<name>` | `managers.html?league=L&manager=<id>` when the name matches (9.9.13.1), otherwise the wall |
| `#L/league`, `#L/league/records` | `history.html?league=L&tab=records` |
| `#L/league/records/players` | `history.html?league=L&tab=records&kind=players` |
| `#L/league/schedule[/swap][/Y]` | `schedule.html?league=L[&view=swap][&season=Y]` |
| `#L/league/draft[/table][/Y]` | `history.html?league=L&tab=drafts[&dview=table][&draft=Y]` |
| `#L/league/preseason[/Y]` | `preseason.html?league=L[&season=Y]` |
| `#L/league/trades[/history]` | `history.html?league=L&tab=trades` |
| `#L/league/trades/<tx>` | `history.html?league=L&tab=trades&trade=<tx>` |
| `#L/league/trades/<tx>/tree/<uid>` | `history.html?league=L&tab=trades&trade=<tx>&view=tree&side=<uid>` |

**Manager names:**

- To resolve a Manager's name, the module reads the league's managers file (already fetched by the Managers page). It matches the decoded name, ignoring case, against the directory name, then the Sleeper display name.
- The table is one function with a test row per line (`tests/layout/test_cutover.py`, parametrized).
- The draft `<Y>` value is the draft's season. If the History page keys drafts by another value, the module maps it, and the test pins it.

**Alternative considered:** one HTML file per classic page. Rejected, because the classic site had one page plus hashes, and a hash never reaches the server.

### 4. `/next/` addresses forward through `404.html`

`site/404.html` is a tiny page with a script.

- If `location.pathname` starts with `/next/`, it replaces the address with the same path minus `next/`, keeping the query and hash.
- Otherwise it shows a short "page not found" note with a link to Home, under copy ID `NX-` plus the next free number.

It has no shell and no data fetch. It carries `?v=__BUILD__` like every page (9.9.14).

### 5. Archive three ways

1. **Tag.** `classic-site-final` is set on the last commit before the cutover and pushed with `git push origin classic-site-final`. Pushing the tag is part of the owner's "push" step, not done on its own. The tag must check out, build and serve (9.9.16, Inspection).
2. **Folder.** `archive/classic-site/` holds the classic HTML, JS, CSS, `vendor/chart.umd.js` and a README.
   - The README says what the files are, how to run the tag, and that nothing here is deployed or tested.
   - `stamp.py`, `site_copy.py`, `tests/test_feature_docs.py` and every scanner already read only `site/`, so the folder is skipped by construction.
   - A test asserts that no `site/` file refers into `archive/` (9.9.16.1).
3. **Specs.** The 11 retired specs are copied to `openspec/specs-archive/classic-site/` before the archive step removes them from `openspec/specs/`, with a README pointing to this change and to `disposition.csv`. `specs-archive/pre-requirements-standard` gets the README it is missing at the same time.

### 6. Tests and the layout registry

**Removed:**

- the 14 classic layout test files;
- the classic views and controls in `controls.py` (115 controls; the views keyed to `index.html#…`, `calibration.html` and `pick-values.html` classic);
- the classic-only tests in `test_layout.py`: subtab strip, positions charts, position dots, paired charts, row labels, popup lines, forecast table pin, WAR pin, games cards, finished cards, chart edge, metric buttons, pinned columns, lineup columns, phone lineup names, refresh note and started refresh.

**Ported, keeping their names (so the requirements that cite them stay valid):**

- `test_update_check.py`: all 3 tests, now on `week.html`.
- `test_data_swap_keeps_the_visitors_place` and `test_live_bundle_swap_keeps_the_visitors_place` on the Week page, keeping week, game and scroll.
- `test_older_bundle_and_relay_down_are_ignored`.
- `test_control_keeps_the_layout`, `test_every_control_is_listed` and `test_wide_fonts_do_not_scroll_sideways`, which are registry-driven and need no change.
- `test_accessibility.py`: the light-mode pass is removed (9.4.4).
- `test_colour_contrast.py`: the classic-token test is removed (9.7.1).

**New:**

- `tests/layout/test_cutover.py`: forwarding of classic addresses, Manager names and `/next/` addresses (9.9.13, 9.9.13.1, 9.9.14).
- `tests/test_site_links.py`: a static crawl of `site/` checking every `href`, `src` and `import` (9.9.15).
- In `test_next_site.py`: the root deploy, open to search, and the archive outside the deploy (9.9, 9.9.16.1, 9.9.17). These replace `test_next_pages_deploy_beside_current` and `test_next_pages_noindex_and_unlinked`.

**Other updates:**

- **Baselines:** `axe.json`, `touch.json` and `nomenclature.json` lose their classic entries. Baselines only shrink.
- **`tools/layout_run.py`:** shards are regrouped by the new test files. Target about 20 minutes; report each run's minutes.

### 7. Team News and the trending step

- **Removed:**
  - `src/ffapp/news.py`;
  - `tests/test_news.py`;
  - the `news` field in the Managers file (`managers.py` line 817);
  - the Team News copy entries.
- **Moved:** `stat_names` (used by `managers.py` line 611) moves into `managers.py`. `league_context` and `manager_stories` go.
- **Trending:**
  - `cmd_trending`, `injuries.save_trending` and its store path, the `trending` refresh step and its tallies entry go.
  - `data/trending/` stays in git as history; nothing writes to it any more.
- **Updated:** `tests/test_calculations_doc.py` and `Calculations.txt` lose the news section.
- Requirement 6.6.4 drops its 4.7.6 parent (already in the delta).

### 8. Copy, stamping and standards

- **`site_copy.py`:**
  - scans `site/*.html` and `site/*.js` only;
  - drops `NEXT_DIR`, the classic prefixes (HDR, PRED, GAME, POS, WAR, LG, CAL, PV) and the classic `EXEMPT` rows.
  - `NX-` IDs keep their numbers, so `site-copy.txt` keeps its entries. Run `python -m ffapp site-copy`. If it reports pending edits, ask the owner before running `--apply` (CLAUDE.md).
- **`stamp.py`:** drops the subfolder note, because everything is now at the top level.
- **`CLAUDE.md` and `config.yaml`:** the accessibility check line drops "light and dark mode".
- **Docs:**
  - `docs/next-site.md` gets the forwarding table, the archive section and the reworded Cutover section.
  - Each feature doc's "Where It Shows" table drops the classic rows.
  - Every diagram tool that draws a `/next/` path or a classic page is redrawn: `next_site`, `draft`, `leaders`, `league_records`, `manager_club_page`, `pick_values`, `players_hub`, `player_profile`, `preseason`, `recap`, `roster_war`, `simulation`, `strength_of_schedule`, `trades`.

### 9. One cutover commit after the tag

The move, the deletions and the forwarding all land in one commit, so a single revert restores the two-site state.

- The spec archive and the retired-ID list follow in the archive commit, as with earlier changes.
- The site workflow deploys on the `site/**` change. GitHub Pages then serves the root pages, with `/next/*` going through `404.html`.

## Risks / Trade-offs

- **A classic address shape the table misses opens Home, not the intended page.** Mitigation: test every row, unknown pages fall back to the league's Home, and the forwarding table is published in the doc.
- **Browsers may cache the classic `index.html`, so a visitor sees the classic site once more.** Mitigation: the new version note (5.3.5) fires on the deployed code change, and Refresh loads the new root.
- **Search engines indexed the classic `/`; until they re-crawl, the snippets describe the old page.** Mitigation: noindex is removed (9.9.17), and the forwarding keeps their links working.
- **`404.html` forwarding runs after GitHub's 404 status, so crawlers see a 404 for `/next/` addresses.** Mitigation: accepted. The `/next/` addresses were noindex and unlinked, so only bookmarks use them.
- **A missed `../` reference breaks a page.** Mitigation: the static link crawl (9.9.15) runs in the unit tests before the layout run, and the full layout check runs before the push.
- **The disposition retires a requirement the owner wanted kept.** Mitigation: `disposition.csv` is the review artifact. Change a row and rerun the generator before apply.
- **Trade-off:** the exported data keeps a few fields only the classic pages read. They are left in place for now; removing them is a later change.

## Migration Plan

1. Tag `classic-site-final` on `main` before any file moves. The tag is pushed with the cutover push.
2. Apply the tasks. Run the unit tests, the requirements check and the full layout check (`tools/layout_run.py`), and report the minutes.
3. Commit (cutover), then fetch and rebase. Rerun `tests/test_requirements.py` and wait for it to finish. Then push main and the tag.
4. Watch the site deploy, then check the live site:
   - `/` shows Home;
   - `/#dynasty/games/7` opens Week 7;
   - `/next/week.html?league=redraft` opens `/week.html?league=redraft`;
   - `/calibration.html` shows the redesigned page.
5. Archive the change (spec sync, retired IDs, inspection rows, diagrams), commit and push.

**Rollback:** `git revert` the cutover commit and push. The two-site state returns on the next deploy. The tag stays either way.

## Open Questions

- **Assumption A (not confirmed by the owner):** the refresh relay (5.4 to 5.4.3.2) stays deployed and unchanged now that its button is gone. The live bundle and the update check still use it. If the owner later wants the manual refresh endpoint retired, that is a separate change with no effect on this one.
