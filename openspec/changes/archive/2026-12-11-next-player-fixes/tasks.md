# Tasks

## 1. Stacked Honours in the Summary Card

- [x] 1.1 In `site/next/player-text.js` add the grouped chip text (two-digit seasons, comma and space, then the honour's name) with a new copy ID; verify `python -m ffapp site-copy` lists the new ID
- [x] 1.2 In `site/next/player-cards.js` group the Summary card's honours by kind, seasons ascending, groups ordered by first season won, and draw one chip for each group; leave the medals above the name unchanged; verify on a Player with one honour won in two seasons that one chip reads like "'21, '24 Championship MVP"
- [x] 1.3 Update `tests/layout/test_next_player.py::test_summary_card`: the chip count equals the number of distinct honours, each chip's text is rebuilt from the Player's file, and the order is by first season won, using the Player with the most seasons of one honour; verify the test passes and `test_medals` still passes
- [x] 1.4 Run the Player page text fit tests at every standard width with that Player; verify every chip stays inside the card and is shown whole

## 2. "Bye or Didn't Play"

- [x] 2.1 In `site/next/player-text.js` change NX-1044 and NX-1104 to "Bye or didn't play"; run `python -m ffapp site-copy`; verify `site-copy.txt` holds the new text for both IDs and the copy tests report no pending edit
- [x] 2.2 Update the expected words in `tests/layout/test_next_player.py::test_game_log_week_not_played` and any test reading the health key; verify they pass

## 3. Specs and Docs

- [x] 3.1 Update `docs/player-profile.md` (the health states read "bye or did not play"; the Summary card lists one entry for each honour) and redraw its diagram with `python -X utf8 tools/player_profile_diagram.py`; verify `tests/test_feature_docs.py` passes
- [x] 3.2 Redo the dated standard review of `player-profile` in `openspec/inspection-checklist.md` for 3.9.5 and 3.9.9.1 (3.9.5.1 traces to 3.9.5 and is unaffected) and redraw the requirements diagrams with `python -X utf8 tools/requirements_diagram.py`; verify `tests/test_requirements.py` passes

## 4. Whole Check

- [x] 4.1 Run the unit suite; verify it passes
- [x] 4.2 Run `python -X utf8 tools/layout_run.py --changed` while building, then the whole check with `python -X utf8 tools/layout_run.py` before the push; report each run's minutes to the owner; verify every test passes, including the two whole-site accessibility tests

## Workflow Follow-Up

- Commit and push when the owner asks (fetch and rebase first; rerun `tests/test_requirements.py` after the commit).
- Archive with spec sync after the owner confirms the deploy.
