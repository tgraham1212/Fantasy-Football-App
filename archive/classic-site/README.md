# Classic Site Archive

These are the files of the first fantasyfoosball.net site. It was one page with hash addresses (`#dynasty/games/7`, `#redraft/league/trades`) plus the calibration and pick values pages. The redesign replaced it on 2026-12-13 (OpenSpec change `next-cutover`).

Nothing in this folder is deployed, stamped, scanned for site copy or tested. The site deploy uploads `site/` only.

## What Is Here

- `index.html`, `app.js` and `styles.css`: the page, its router and its one stylesheet (light and dark mode).
- `games.js`, `war.js`, `positions.js`, `managers.js`, `league.js`, `schedule.js`, `draft.js`, `preseason.js`, `trades.js`, `people.js` and `sorting.js`: the tabs and their helpers.
- `refresh.js`: the Refresh Data button, dropped at the cutover.
- `calibration.html`/`.js` and `pick-values.html`/`.js`: the two method pages, since rebuilt in the redesign under the same names.
- `data.js`, `updates.js` and `version.js`: copies of the shared modules as they were at the cutover. The live versions in `site/` have changed since.
- `vendor/chart.umd.js`: Chart.js 4.4.1 (MIT), used only by these pages.

## Running It

The files here are a record. To run the classic site as it last ran, use the git tag:

1. `git worktree add ../classic classic-site-final` (or `git checkout classic-site-final` in a clean copy).
2. In that copy, run `python -X utf8 -m ffapp build` to write `site/data/`.
3. Serve `site/` with any static server (for example `python -m http.server -d site`) and open `/#dynasty`.

## Related

- Retired requirements: `openspec/specs-archive/classic-site/` and `openspec/retired-requirements.md`.
- What happened to each requirement: `openspec/changes/archive/<date>-next-cutover/disposition.csv`.
- Where old addresses go now: `docs/next-site.md`, section "Old Addresses".
