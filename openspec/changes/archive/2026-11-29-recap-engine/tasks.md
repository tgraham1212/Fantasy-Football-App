# Tasks

## 1. Findings

- [x] 1.1 Write `src/ffapp/recap.py` with the finding record `{kind, users, players, values, score}` and the score constants in one block (design.md, decision 2). Add the detectors for upset, close game and lineup choices, which read one week file. Write `tests/test_recap.py` with `test_findings_carry_kind_names_values_and_score`, `test_upset_finding`, `test_close_game_finding` and `test_lineup_choices_finding` on small hand-built week dicts. Verify `python -X utf8 -m pytest tests/test_recap.py` passes.
- [x] 1.2 Add the Forecast move and clinched or out detectors, which read the as-of Forecasts for the season (before = as-of week N−1, after = as-of week N; season low or high from earlier weeks; first 100% or 0% only), regular season only. Add `test_forecast_move_finding` and `test_clinched_and_out_findings`.
- [x] 1.3 Add the streak detector, which reads results up to the week from the season's week files, and the champion detector (the final's winner, from `bracket` and `place`). Add `test_streak_finding` and `test_champion_finding`.

## 2. Stories, Awards and Band

- [x] 2.1 Group findings by lead Manager, score the groups (top + 0.5 × second), and pick the lead and two stories, with the tie rules and the 0.05 floor (decision 2). Add `test_stories_grouped_by_manager`, including a tie and a week with fewer than three groups.
- [x] 2.2 Add the six awards with their margins and the League record and Season best tags (decision 3). Leave out Costliest Player when no starter has `wpa`. Add `test_six_awards`, `test_costliest_player_needs_wpa`, `test_league_record_tag` and `test_season_best_tag`.
- [x] 2.3 Add the records held this season and the season-best Player games, overall and at QB, RB, WR and TE, with `new` marks (decision 4). Add `test_records_held_this_season` and `test_season_best_player_games`.
- [x] 2.4 Add Forecast movement for regular-season weeks (every Manager, as-of N−1 and as-of N). Add `test_forecast_movement`.

## 3. Recap Files

- [x] 3.1 Add `season_recaps()` and call it from `export_site` after the records export. Write `site/data/<league>/recaps/week_NN.json` for each final week, plus `recaps/index.json`, rewriting a file only when its content apart from `generated_at` changed (decision 5). Add `test_every_finished_week_has_a_recap` and `test_rebuild_gives_the_same_recap`.
- [x] 3.2 Run `python -X utf8 -m ffapp build`, then revert any week 12 log entries it appends to `data/games` files. Check that the dynasty and redraft recaps exist for weeks 1 to 11 and that the week 11 lead, stories and awards match the week's results by eye. Verify `python -X utf8 -m pytest tests/test_storage_tiers.py tests/test_export.py` passes.

## 4. Recap Text

- [x] 4.1 Write `site/next/recap-text.js` with `findingText()` and `awardText()`:
  - a headline and one line per kind and award, with copy IDs NX-85 and on;
  - two or three wordings per kind, picked by a hash of season, week and kind;
  - the clauses for the supporting pairs in decision 2.

  Use only the Nomenclature terms (no "odds", "chances" or "predictions"). Run `python -X utf8 -m ffapp site-copy`.
- [x] 4.2 Write `site/next/_recap-check.html`, which prints every recap of the season as text through `recap-text.js` (decision 6).
- [x] 4.3 Write `tests/layout/test_recap_text.py` with `test_every_kind_has_a_template`. It checks the page shows text for every finding and award of every week, with no "undefined", "NaN" or empty value, and that every finding kind in `recap.py` has a template. Verify `python -X utf8 -m pytest tests/layout/test_recap_text.py tests/test_site_copy.py tests/test_nomenclature.py` passes.
- [x] 4.4 Read the check page for weeks 1 to 11 of both leagues, and list for the owner any story or wording that reads wrong, with the constant that would fix it.

## 5. Docs and Requirements

- [x] 5.1 Add section 29, "Weekly recap", to `Calculations.txt` (finding scores, grouping, story choice, award tags, record band).
- [x] 5.2 Write `docs/recap.md` and `tools/recap_diagram.py` (model: `docs/simulation.md`), and register them in `tests/test_feature_docs.py` for `src/ffapp/recap.py` and `site/next/recap-text.js`. Add the recap paths to `docs/refresh-modes.md` and a line on `recap-text.js` and the check page to `docs/next-site.md`. Redraw the diagrams. Verify `python -X utf8 -m pytest tests/test_feature_docs.py tests/test_storage_tiers.py` passes.
- [x] 5.3 Add a dated standard review row for the new `weekly-recap` spec (2.13 to 2.13.7) to `openspec/inspection-checklist.md`, and re-inspect any row whose linked requirement this change adds a child to (2, 4, 2.8, 2.1.12, 4.8, 10.16). Redraw the requirements diagrams with `python -X utf8 tools/requirements_diagram.py`. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.

## 6. Full Check

- [x] 6.1 Run the unit suite and the layout shards that hold the new test (`LAYOUT_SHARD=k/8` for each shard, or the whole layout run). All must pass before the commit is offered.

## Workflow follow-up

- Commit and push when the owner asks, after a fetch and rebase.
- Watch the deploy, then archive with spec sync when the owner asks.
- Update the roadmap page after each step.
