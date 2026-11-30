# Tasks

## 1. Roster WAR (Backend)

- [x] 1.1 Add `started_weeks()` beside `roster_weeks()` in `src/ffapp/managers.py` (user → (season, week) → the matchup `starters`; design.md, decision 2), leaving `roster_weeks()` and its callers unchanged. Verify `python -X utf8 -m pytest tests/test_managers.py tests/test_trades.py` passes.
- [x] 1.2 Write `src/ffapp/roster_war.py` with `roster_war_export(store, league_key)`:
  - per-week credits on the roster and in started weeks (3.3.9, 3.3.9.1);
  - the free-agent share (3.3.9.2);
  - Manager season, all-season and position totals (3.3.9.3);
  - season-end places from `bracket_places()` and the last stored matchup week (3.3.9.4);
  - Player titles (3.3.9.5);
  - club score with the prorated season share over meaningful games and the scaled place bonus (3.3.9.6, 3.3.9.6.3, 3.3.9.6.4; decision 4);
  - tiers from each league's `TIER_CUTOFFS` (owner: dynasty 6/3/1.5, redraft 4/2.5/1.5), with DEF and K left untiered (3.3.9.6.1, 3.3.9.6.1.1);
  - the file shape in decision 3.
- [x] 1.3 Write `tests/test_roster_war.py` on a synthetic league:
  - a week 6 trade;
  - a benched big week;
  - two free-agent weeks and a week with no matchup roster (both in the free-agent share);
  - a title traded away before the season's end;
  - a three-season pair with a title (club score 7.2);
  - a place bonus scaled by share and starts, and a final-week pickup with none;
  - a mid-season pickup with playoff games (share 10 / 17) and a consolation team (14 games);
  - tier boundaries;
  - a DEF with no tier;
  - every WAR season covered;
  - deterministic output.

  The test names match the spec's Verified by lines. Verify `python -X utf8 -m pytest tests/test_roster_war.py` passes.
- [x] 1.4 Wire the export into `src/ffapp/export.py`: write `site/data/<league>/roster-war.json` when the league has WAR files, and add the `roster_war` entry to the league index (3.3.9.7, decision 8). Run `python -X utf8 -m ffapp build`. Check, for both leagues, that roster credits plus the free-agent share equal season WAR within 0.01 for every Player-season. Revert any week 12 log entries the build appended to `data/games`.

## 2. Club Tier Cutoffs

- [x] 2.1 Write `tools/club_tiers_analysis.py` (decision 7). It reports:
  - club score quantiles for skill Players in each league;
  - for the candidate cutoff sets, the pairs per tier per league and per Manager, and the named Legends;

  Run it on the built files.
- [x] 2.2 Show the owner the report and record their chosen cutoffs with reasons in `openspec/changes/war-by-roster/notes.md` (3.3.9.6.2). Set `TIER_CUTOFFS` and update the 3.3.9.6.1 scenario. Rebuild and re-run `tests/test_roster_war.py`.

## 3. Docs

- [x] 3.1 Add section "31. WAR by Roster and Club Score" to `Calculations.txt`: the credit rule, started WAR, the free-agent share, season-end place, titles, the club score formula, and the approved cutoffs with the date chosen.
- [x] 3.2 Write `docs/roster-war.md` (Code, Runs, Tests; Diagram; sources, storage, calculations, where it shows; Keeping This Document Current) and `tools/roster_war_diagram.py`, then draw the diagram. Register `roster_war.py`, the analysis tool and the test in `tests/test_feature_docs.py`. Verify `python -X utf8 -m pytest tests/test_feature_docs.py tests/test_calculation_docs.py` passes (the second only if it exists).

## 4. Requirements and Checks

- [x] 4.1 Add the dated `roster-war` review to `openspec/inspection-checklist.md` and redraw `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 4.2 Run the full unit suite, `python -X utf8 -m pytest tests --ignore=tests/layout`. Run the layout check only if a site file changed (none is planned).

## Workflow follow-up

- Commit and push when the owner asks. Fetch and rebase first, and gate the push on the test exit codes.
- Watch the deploy, then archive with spec sync. The new main spec `roster-war` is created.
- Update the roadmap artifact: 8 of 13 shipped, next-history-a next, and the "Club legend tier cutoffs" carried item closed.
