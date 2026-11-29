# Proposal

## Why

The site redesign (explore canvas, page "Final") replaces the site's look, colours, charts and page split. The owner wants the new site built and checked in full, desktop and phone, before it replaces the current one. This change lays the foundation the rest of the redesign builds on, at `site/next/` beside the live site, so later changes add one tab at a time without touching the current site.

## What Changes

- **New site at `/next/`:** a folder `site/next/`, deployed with the rest of `site/` and served at `fantasyfoosball.net/next/`. It is public, not linked from the current site, and marked `noindex`. It reads the same `site/data/` files and the same live bundle as the current site. The current site at `/` is unchanged.
- **Design tokens, dark only:** one stylesheet of colour, type and spacing tokens for every `next/` page.
  - Warm dark surfaces.
  - Blue for better and red for worse, on one diverging scale with grey in the middle.
  - A warm brightness ramp for probabilities.
  - Gold, silver and bronze.
  - Position pill colours.
  - A green Live colour.
  - Newsreader and Atkinson Hyperlegible type.
  - No light mode.
- **Manager colours:** six hues in a light and a deep version (12 colours, no blues or reds), fixed per Manager in `config/leagues.yaml` and exported with each team. Former Managers are grey. The current site keeps its `--team-N` colours.
- **Six-tab navigation:** Home, Week, Season, Managers, Players and History, one page per tab, with a Dynasty/Redraft league switch. Each page is a placeholder until its own change fills it.
  - Desktop: tabs in the header.
  - Phone (P3): a bottom tab bar.
- **Season timeline:** Draft, Preseason, weeks 1 to 14 and the playoff weeks, showing past, current (Live) and future weeks, on Home and Week.
  - Desktop: a full row of week chips.
  - Phone: a week stepper whose sheet shows the whole season. The same sheet serves later as the season picker on Season and History.
- **Chart helpers:** Observable Plot and D3 bundled under `site/vendor/`, with small helpers that apply the tokens (axes, gridlines, the diverging scale, Manager colours). Chart.js stays for the current site only.
- **Shared plumbing reused, not copied:** data loading with the live overlay, the update check and the new-version note come from the current site's `data.js`, `updates.js` and `refresh.js`. They gain only an additive option for the data path, so `/next/` reads `../data/`.
- **Checks cover `/next/`:**
  - `stamp-site` stamps files in subfolders.
  - `site-copy` scans `next/`.
  - The layout check and axe-core load the `/next/` pages: dark mode only, at every tested width and engine.
  - The colour contrast test checks the `next/` tokens in dark mode only.
- **Standards (requirements change):** the colour contrast check (9.7.1) and the accessibility check (9.4.4) apply both modes to the current site and dark mode only to `/next/`. The current site's requirements stay in force until the cutover change retires them.

## Capabilities

### New Capabilities
- `next-site`: the redesigned site served at `/next/`.
  - The shell: tokens, Manager colours, the six-tab navigation, the league switch, the season timeline and the phone tab bar, stepper and sheet.
  - Shared data and update handling.
  - Chart helpers.
  - Kept apart from the current site.
  - Later tab changes add their pages' requirements to this capability.

### Modified Capabilities
- `project-standards`: 9.7.1 Colour contrast check. Light and dark mode for the current site; dark mode only for the `/next/` tokens.
- `layout-checks`:
  - 9.4 Layout check: the `/next/` pages join the pages loaded.
  - 9.4.4 Accessibility check: the `/next/` pages are checked in dark mode only.

### Requirements This Redesign Replaces (recorded, not changed here)
The new design departs from these current requirements. They stay in force while the current site is live, and `next-cutover` retires them (`openspec/retired-requirements.md`):
- **Light and dark mode:** `project-standards` 9.7.1 and `layout-checks` 9.4.4 (narrowed here, retired to dark only at cutover); the "both themes" rules in `league-odds-site` (for example the probability ramp text contrast and 1.4.3 Team colours).
- **Team line colours** from `--team-N` by roster order (`league-odds-site` 1.4.3 Team colours): replaced by fixed Manager colours.
- **Today's page split and tab names:** `league-odds-site`, `games-page`, `game-card-states`, `manager-pages`, `league-records-page`, `league-draft-page`, `preseason-page`, `strength-of-schedule-page`, `war-leaderboard-page`, `positional-rankings-page` and `pick-values-page`. Each tab change lists the requirements it replaces in its own proposal.
- **Chart.js** as the chart library, where a spec names it.
- The standards text in `openspec/config.yaml` and `CLAUDE.md` ("light and dark mode") changes at cutover, not here.

## Impact

- **New files:**
  - Pages and scripts: `site/next/` (six tab pages, `tokens.css`, `shell.css`, `shell.js`, `timeline.js`, `charts.js`).
  - Vendored libraries: `site/vendor/d3.min.js` and `site/vendor/plot.umd.min.js`.
- **Changed backend:**
  - `src/ffapp/stamp.py`: stamp pages and scripts in subfolders.
  - `src/ffapp/site_copy.py`: scan `next/`.
  - `src/ffapp/export.py`: an additive `colour` field per team.
  - `config/leagues.yaml`: a `colours` block per league.
- **Changed site code** (additive only): `site/data.js` gains a data base path option. `site/updates.js` and `site/refresh.js` are reused unchanged if possible.
- **Tests:**
  - `tests/test_colour_contrast.py`: checks `next/tokens.css` in dark mode only.
  - `tests/layout/controls.py`: views and controls for `/next/`.
  - `tests/layout/test_accessibility.py`: `/next/` views in dark mode only.
  - `tests/test_site_files.py`: subfolder stamping.
  - New `tests/test_next_site.py`.
- **Feature docs:** `refresh-modes.md` and `simulation.md` register `site/updates.js` and `site/refresh.js`. They are updated only if those files change. A new `docs/next-site.md` covers the build-beside approach and the shell.
- **Context budget:** files read about 25k tokens (the tests, scripts and spec sections named above); files written about 30k. The current site's large files (`styles.css`, `app.js`, `managers.js`) are not read.
- **Current site:** no visible change. The tests that cover it keep running in both modes.
