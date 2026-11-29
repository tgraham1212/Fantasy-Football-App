# Tasks

## 1. Page Frame and Routing

- [x] 1.1 Replace the placeholder in `site/next/week.html` with the header (title, Live badge slot, time of the data), `#game-list` and `#game-view`. Link `week.css` and load `week.js`, each with `?v=__BUILD__`. Give the new text copy IDs (NX-45 and on). Verify `python -X utf8 -m pytest tests/test_site_files.py tests/test_next_site.py` passes.
- [x] 1.2 Write `site/next/week.js`:
  - load the shown week's file through `onShell` and `fetchData`;
  - order games closest first (finished weeks by kickoff win probability);
  - route with `?game=` (pushState on card clicks, popstate redraw; at 1000 px and wider the first game shows when none is named);
  - set `body[data-view]` below 1000 px.

  Verify by opening `/next/week.html?league=dynasty` from a local server at 390 and 1280 px.
- [x] 1.3 Write `site/next/week.css`: the two-pane grid at 1000 px and wider, one view at a time below it, cards and chips, with colours only from `tokens.css`. Verify `python -X utf8 -m pytest tests/test_colour_contrast.py` passes. Any new token is checked or exempted with a reason.

## 2. Game List

- [x] 2.1 Draw the cards (design.md, decision 4):
  - Manager ticks, names, scores (projected before kickoff);
  - dots per starter in position colours, only in states with games under way or over;
  - projected finals;
  - the win bar and percentage;
  - the biggest-swing line.
- [x] 2.2 Add the state chips from one table keyed by card state (decision 5): Bench playing, Bench to play, Unofficial, next kickoff in P1 and P2, Upset on finished games. Import the Live states from `timeline.js` for the title badge, and show the time of the data from `generated_at`.
- [x] 2.3 Group playoff weeks by bracket (Playoffs, Toilet bowl or the league's name for it, Consolation), with bye cards and pairing frequency on projected games (decision 8).

## 3. Game View

- [x] 3.1 Write `site/next/week-game.js` with `renderGame()`:
  - the scoreboard: names in Manager colours, Team Names, record and Playoff Forecast from the league export, score, projected final, Players to play, win probability and bar;
  - the "All games" link and previous and next game buttons with "Game N of M", shown below 1000 px.
- [x] 3.2 Draw the starters side by side (decision 3): five-column rows with the slot in the middle; name cells with the playing dot, "Proj" and kickoff line, and win probability added bar on the 40-point scale; a Total row; the bar key.
- [x] 3.3 Draw the benches side by side: one `<details>` per group (Bench open, IR and Taxi folded), the "IR not recorded" line for `ir_known: false`, and group open states kept across redraws. Add each team's lineup choices.
- [x] 3.4 Draw the score ranges with Plot from `hist` (decision 6), with rules at the projections or final scores. Leave the section out when `hist` is missing.
- [x] 3.5 Add `site/next/names.js` (port of `shortPlayerName`, `nameAttrs` and `fitNames`) and apply it to lineup and bench names after each draw and on resize.

## 4. Live Updates

- [x] 4.1 On each `onShell` call, re-fetch and redraw, keeping the open game, the scroll position, open bench groups and focus (decision 7). Verify by hand with the relay stub: a changed bundle redraws within 2 seconds without moving the page.

## 5. Tests and Registry

- [x] 5.1 Add views `next-week-game` (a game open below 1000 px) and controls (game cards, All games, previous and next game, bench groups) to `tests/layout/controls.py`. Verify `python -X utf8 -m pytest tests/layout/test_layout.py -k next` passes at every width.
- [x] 5.2 Add `install_next(page)` to `tests/layout/game_states.py`, serving the states fixture at the `/next/` data path.
- [x] 5.3 Write `tests/layout/test_next_week.py`, with the tests named in the `week-page` spec:
  - list, sort, cards, view sections, side-by-side rows, bar scale, benches, IR line, names at 360 px, layout by width, address, step buttons;
  - the live bundle redraw, Live badge, time of the data and state chips;
  - a week not yet started, a finished week and a playoff week.

  Verify `python -X utf8 -m pytest tests/layout/test_next_week.py` passes in Chromium, WebKit and Firefox.
- [x] 5.4 Run `python -X utf8 -m pytest tests/layout/test_accessibility.py -k next` (axe, dark mode) and fix any finding.

## 6. Copy, Docs and Requirements

- [x] 6.1 Run `python -X utf8 -m ffapp site-copy` and check `site-copy.txt` lists every new NX ID. If the tests report pending copy edits, ask the owner before running `--apply`.
- [x] 6.2 Add a Week section to `docs/next-site.md` (files, data read, layout by width, states, live redraw). Add the new files to its entry in `tests/test_feature_docs.py`, and redraw `tools/next_site_diagram.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.
- [x] 6.3 Add the first standard review of `week-page` to `openspec/inspection-checklist.md`, run `python -X utf8 tools/requirements_impact.py 2.12`, and redraw `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes and `openspec validate next-week-live` succeeds.
- [x] 6.4 Run the non-browser suite (`python -X utf8 -m pytest --ignore=tests/layout`) and the next layout tests. Verify exit code 0.

## Workflow Follow-up

- Commit and push when the owner asks (fetch and rebase first). Note the layout-check shard times from that deploy.
- The owner checks `/next/week.html` on a phone during a live slate; adjustments go in before archiving.
- Then: `recap-engine`, then `next-week-final`.
