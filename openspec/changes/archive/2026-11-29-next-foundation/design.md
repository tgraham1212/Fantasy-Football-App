# Design

## Context

See proposal.md for the motivation. Current state that shapes the approach:

- **Deploy:** both workflows upload the whole `site/` folder to GitHub Pages after `python -m ffapp stamp-site` (`.github/workflows/refresh.yml`, `site.yml`). A new subfolder is deployed with no workflow change.
- **Stamping:** `stamp.code_files()` already walks subfolders for the fingerprint. `stamp_site()` only replaces `__BUILD__` in top-level `*.html` and `*.js`, so files in `site/next/` would stay unstamped.
- **Site copy:** `site_copy.py` scans `HTML_FILES` (three top-level pages) and `site.glob("*.js")` only.
- **Shared scripts build their paths from the page's address:**
  - `updates.js` fetches `data/index.json` and `version.json` relative to the page.
  - `data.js` keys the live overlay as `data/<path>`.
  - From `/next/week.html`, those would resolve under `/next/`.
- **Colours:** `tests/test_colour_contrast.py` reads `site/styles.css` only. The current site gives teams `--team-1..12` by roster order (`app.js` line 165).
- **Accessibility test:** `tests/layout/test_accessibility.py` sets `data-theme` to each mode for every view in `VIEWS_CHECKED`.
- **Playoff weeks:** the export has `regular_season_weeks` (`rules.playoff_week_start - 1`). Bracket rules always have 3 rounds (`bracket.py`).
- **Design reference:** the canvas page "Final" (desktop) and page "Phone", board PH-Nav, direction P3.

## Goals / Non-Goals

**Goals:**
- A shell every later tab change fills in without touching the shell or the current site.
- Small files, so each later change reads only the shell's public pieces: `tokens.css`, `shell.js` exports and `charts.js` helpers.
- The checks run against `/next/` from day one, so every tab lands already covered.

**Non-Goals:**
- Any tab's content. Each page shows a placeholder with a link to the current site's matching page.
- Changing anything a visitor sees at `/`.
- New data beyond each team's colour and the playoff week list.
- Light mode, theme toggle, or print styles.

## Decisions

### 1. One HTML page per tab, sharing one shell module
The six tab pages are `next/index.html` (Home), `week.html`, `season.html`, `managers.html`, `players.html` and `history.html`. Each loads the same `tokens.css`, `shell.css` and `shell.js`. Its own tab script is added later by that tab's change.
- **Why:** each tab change owns one page and one script, which keeps its context small. Deep links and reloads work without a router.
- **Rejected:** a single-page app with hash routes, like today's `index.html`. It makes one file every change has to read.

### 2. The address carries state
- `?league=dynasty|redraft` sets the league; the default is the first league in `index.json`.
- `week.html?week=N` sets the week. The timeline and stepper link to it. Draft and Preseason chips open `season.html`, where this season's Draft and Preseason live.
- The league switch keeps the page and any `week`.

### 3. Tokens in one dark-only stylesheet
`next/tokens.css` defines every colour on `:root`, with no `prefers-color-scheme` block and no `data-theme`. Values come from the canvas boards:

| Token group | Values |
|---|---|
| Surfaces | page L .17, card L .21, raised L .26, all hue 50, chroma .012 |
| Text | ink, ink-2, muted, at L .95, .86 and .78 |
| Diverging | blue hue 250 and red hue 25 at three steps each, grey midpoint |
| Probability | warm ramp, hue 70 to 85, rising in lightness, no blue or red |
| Medals | gold, silver, bronze |
| Position pills | QB 300, RB 165, WR 85, TE 50, DEF 120, K 200 |
| Live | green, hue 145 |
| Type | Newsreader for headings and big numbers, Atkinson Hyperlegible for text; one modular scale |

- Colours are written in `oklch()`. The contrast test converts them with `tools/team_palette.py`'s helpers, which gain an OKLCH parser if they lack one.
- **Fonts are self-hosted** as woff2 files in `next/fonts/`, Latin subset (both fonts are OFL).
  - **Why:** no third-party request, and the files are fingerprinted like other code.
  - **Rejected:** Google Fonts links. They're an outside dependency, and visitors' addresses go to Google.

### 4. Manager colours fixed in the configuration
- `config/leagues.yaml` gains a `colours:` map per league. Its keys are Sleeper user ids (with the Manager's name in a comment) and its values are slot names `h1-light` to `h6-deep`.
- `next/tokens.css` defines the 12 slots: hues 60, 100, 145, 185, 300 and 330, at a light (L .80) and a deep (L .64) step. A Manager colour token is therefore at least 20 degrees from 250 and from 25.
- The export adds `colour` (a slot name, or `null` for a former Manager) to each team in `<league>.json`, and to each Manager in `managers.json`.
- The shell maps the slot to `var(--mgr-<slot>)`. `null` maps to `--mgr-former` (grey).
- **Why key on user id:** a Manager keeps their colour when a Team Name changes, and a roster that changes hands gets the new Manager's colour.
- **Rejected:**
  - Hashing the user id to a slot: two Managers could collide.
  - Roster order, as today: colours move when the league changes.
- A test checks that each current Manager has exactly one slot, that no slot is used twice in a league, and that every listed id exists in the league.

### 5. Playoff weeks exported, not inferred
The export adds `playoff_weeks` to `<league>.json`: the list of weeks from `playoff_week_start` for `rules.rounds` rounds, such as `[15, 16, 17]`. The timeline draws regular weeks from `regular_season_weeks` and playoff chips from `playoff_weeks`.
- **Why:** 9.9.7.1 asks for the league's own settings, and the front end shouldn't hard-code 3.
- **Chip names:** by rounds left. The last is Final, the one before it Semis, and earlier ones Quarters.

### 6. Shared plumbing reused through a data base path
- **`data.js`** gains `setDataBase(prefix)` and `dataBase()`. The default prefix is `""`, so the current site is unchanged. Overlay keys and fetches use `${prefix}data/...`.
- **`updates.js`** reads `dataBase()` for `data/index.json` and `version.json`.
- **`/next/`** calls `setDataBase("../")` before anything loads.
- The current site's calls and behaviour are identical. Its update and data-swap layout tests guard that.
- **The new-version note** is created by `updates.js` with class `version-note`. `next/shell.css` styles that class in the new look.
- **`refresh.js`** (the Refresh Data button) isn't used on `/next/` in this change. Where the button goes is decided with Home.
- **Rejected:** copying the three modules into `next/`. Two copies of the live-update logic would drift.

### 7. Phone navigation is P3, at widths below 700 px
- **Bottom bar:** the six tabs, fixed to the bottom, each at least 56 px tall and about 65 px wide at 390 px. It uses icons with labels and `aria-current="page"` on the open tab.
  - The body gets bottom padding equal to the bar's height plus `env(safe-area-inset-bottom)`, so the end of the page scrolls clear of it.
- **Header:** the league name and the league switch on one line.
- **Stepper:** previous and next buttons (48 x 48 px) and the shown week with its Live mark.
  - Tapping the label opens the season sheet: a `<dialog>` at the bottom of the screen with every chip in a 6-column grid. Choosing a chip navigates; Escape or a tap outside closes it.
  - At 700 px and wider, the full chip row replaces the stepper. The desktop header carries the tabs.
- **Why 700 px:** the 19-chip row needs about 680 px at its smallest readable size (44 px chips).

### 8. Charts: Observable Plot on D3, vendored
- `site/vendor/d3.min.js` (d3 7.9.0) and `site/vendor/plot.umd.min.js` (@observablehq/plot 0.6.16) load as classic scripts with `?v=__BUILD__`, only on `/next/` pages that draw charts.
- `next/charts.js` exports:
  - `plotDefaults()`: fonts, the muted axis colour, and grid lines at the grid token.
  - `divergingScale(domain)`: blue, grey and red from the tokens.
  - `managerColour(team)`.
  - `token(name)`: reads a CSS variable, so charts never carry hex values.
- The foundation draws no chart. A small test page `next/_charts-check.html`, not linked, exercises the helpers for the layout test and is excluded from site copy.
- **Rejected:** keeping Chart.js. The owner accepted the move, and Plot draws the small multiples, strips and dumbbells the boards use with far less code.

### 9. Checks
- **Stamping:** `stamp_site()` stamps `*.html` and `*.js` in every subfolder except `data/` and `vendor/`, using `code_files()`.
- **Site copy:** `site_copy.py` reads HTML and JS from `next/` too. Copy IDs on `/next/` start `NX-`, and the file groups them under "Redesign".
- **Contrast:** `test_colour_contrast.py` gains `test_next_tokens_meet_contrast`. It parses `next/tokens.css` in dark mode only and classifies every `next/` token. Text gets 4.5:1 against page, card and raised; lines and Manager colours get 3:1 against page and card. Failures name the `/next/` site.
- **Layout registry:** `tests/layout/controls.py` gains:
  - Views: `next-home`, `next-week`, `next-season`, `next-managers`, `next-players`, `next-history` and `next-week-sheet`.
  - Controls: league switch, stepper previous and next, sheet open and close, timeline chip, tab links.
- **Accessibility:** `test_accessibility.py` checks the `next-*` views in dark mode only, through a per-view mode list.
- **New browser tests:** `tests/layout/test_next_shell.py` holds the browser tests named in the spec.
- **New unit tests:** `tests/test_next_site.py` holds the non-browser tests: deploy files, `noindex`, no link from the current site, Manager colour rules and playoff weeks.

### 10. Feature doc
`docs/next-site.md` covers:
- the build-beside approach;
- the shell's pieces and their public API for tab changes;
- tokens and Manager colours;
- where data comes from (shared data path and live overlay);
- the checks;
- the cutover plan.

Its diagram is drawn by `tools/next_site_diagram.py`. It is registered in `tests/test_feature_docs.py` with `site/next/shell.js`, `site/next/charts.js`, `site/next/tokens.css` and `site/data.js`.

`refresh-modes.md` and `simulation.md` register `site/updates.js`. The `dataBase()` change touches it, so both get a one-line note and their diagrams are redrawn.

Feature docs affected: `docs/next-site.md` (new), `docs/refresh-modes.md`, `docs/simulation.md`.

## Context Budget

| Step | Files read | About |
|---|---|---|
| Shell, tokens, pages | the canvas boards' token values (in this design), `site/version.js`, `site/data.js`, `site/updates.js` | 4k |
| Stamp and copy | `src/ffapp/stamp.py`, the scan part of `src/ffapp/site_copy.py`, `tests/test_site_files.py`, `tests/test_site_copy.py` (relevant tests) | 10k |
| Export | `src/ffapp/export.py` around the league payload and the managers payload, `config/leagues.yaml` | 5k |
| Tests | `tests/test_colour_contrast.py`, `tests/layout/controls.py` (View, Control and two examples), `tests/layout/test_accessibility.py`, `tests/layout/conftest.py` | 12k |
| Docs | `docs/simulation.md` (model), the `updates.js` paragraphs of `docs/refresh-modes.md` and `docs/simulation.md` | 6k |

About 37k tokens read and about 30k written. The current site's `styles.css`, `app.js`, `games.js` and `managers.js` are not opened.

## Risks / Trade-offs

- **[A `data.js` or `updates.js` edit breaks the live site]** → Defaults keep today's paths. The existing layout tests for data swaps, the live bundle, an older bundle and the relay being down run unchanged.
- **[`/next/` appears in search or gets shared early]** → A `noindex` tag, no links, and the placeholder says the page is being rebuilt, with a link to the current site.
- **[The layout run grows past its 20-minute budget]** → The six `/next/` pages are light placeholders now. When tab changes add weight, the `/next/` WebKit and Firefox views can run only at 440 and 1280 px, as today's do.
- **[Manager colour config drifts from the league]** (a new Manager joins) → The colour test fails, naming the user id with no slot. Until fixed, the export gives that Manager the former-Manager grey rather than failing the build.
- **[Six hues in two lightnesses look alike for colour-blind visitors]** → Manager colours always come with a name or label (no colour-only legend). The 12 values are run through a CVD separation check while building, and adjacent-pair failures are fixed by lightness.
- **[Two stylesheets with overlapping token names]** → `/next/` tokens live only in `next/tokens.css`, which the current site never loads, and vice versa.

## Migration Plan

1. Merge and deploy as a normal change. `/` is unchanged and `/next/` appears with placeholders.
2. Later tab changes fill the pages.
3. **Rollback:** delete `site/next/` and revert the additive `data.js`, `updates.js`, `stamp.py`, `site_copy.py` and export changes. Nothing at `/` depends on them.
4. **Cutover (the separate `next-cutover` change):**
   - `next/` moves to `/` and the current site to `/classic/` for a few weeks.
   - The current-site page specs are retired.
   - 9.7.1 and 9.4.4 are narrowed to dark only.
   - The standards text in `openspec/config.yaml` and `CLAUDE.md` is updated.

## Open Questions

- **Exact Manager slot per Manager:** proposed in the config during implementation from the canvas palette, then shown to the owner on `/next/` to adjust. Changing a slot is a one-line config edit.
- **Placement of the Refresh Data button on `/next/`:** decided with Home.
