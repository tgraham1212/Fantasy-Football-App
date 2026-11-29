# Proposal

## Why

The redesigned Week page puts a written recap above the games once a week is final, and Home links to the latest one. These are the agreed boards:
- R3-Recap and R4-WeekFinal: a lead story, two stories, awards, the record band and Forecast movement;
- R2-Recap: how the recap is written;
- F-Decisions: "Python finding detectors and templates first; a model rewrite with a name-and-number checker later".

Nothing writes a recap yet. `next-week-final` and `next-home` both need one, so the engine comes first, as its own change.

## What Changes

- **Findings.** Small detectors read a finished week and each reports one kind of finding with a score from 0 to 1 for how unusual it is:
  - Upset;
  - Forecast move (with the season low or high it came from);
  - Clinched or out;
  - Streak;
  - Lineup choices;
  - Close game;
  - Champion.
- **Stories.** Findings are grouped by Manager, so one story can say "beat khar432 at 40% and jumped to 84%". The best group is the lead, the next two are stories, and no Manager appears twice.
- **Awards.** Six awards per week:
  - Top score, Lowest score, Best Player, Best lineup choices, Costliest Player and Closest game;
  - a gold **League record** tag when the value tops the league's all-time list;
  - a silver **Season best** tag when it is the best so far this season.
- **Record band.**
  - The league's weekly records this season now holds, marking any set this week.
  - The season's best Player games, overall and at QB, RB, WR and TE.
- **Forecast movement.** Each Manager's Playoff Forecast before and after the week, for the movement chart.
- **Recap files.** One file per finished week of the current season, `site/data/<league>/recaps/week_NN.json`, with `recaps/index.json` naming the latest. They are rebuilt by every cold run and by `python -m ffapp build`, like the week files.
- **Recap text.** `site/next/recap-text.js` holds one template per kind (copy IDs NX-85 and on, so you can reword them in `site-copy.txt`). Each template writes a headline and one sentence from the finding's values only.
- **Recap check page.** `site/next/_recap-check.html` is a developer page that shows every recap of the season as plain text. You can read the stories before `next-week-final` lays them out.

**Departures from the boards** (please confirm):
- **Rebuilt, not committed.** R2-Recap said one recap file per week "committed like other records". Templates give the same text from the same records every time, so the recap is derived data, like the week files, and nothing new enters git. A later model rewrite would add committed text.
- **Lead plus two stories.** R2-Recap said four to six stories. R3-Recap and R4-WeekFinal settled on one lead and two stories, and this change follows those boards.
- **Three finding kinds wait.** ELO swing, Title concentration and Trade milestone were on R2-Recap's list of kinds. They need inputs the page does not show yet (ratings, trade chains). Detectors are independent, so each can be added later without changing the rest.

## Capabilities

### New Capabilities
- `weekly-recap`: the findings, story choice, awards, record band, Forecast movement, recap files and recap text for each finished week. New requirements under 2.13.

### Modified Capabilities
None. The recap files are new derived files under `site/data/`, which `data-storage-tiers` already keeps out of git and rebuilds. The week files are read, not changed.

## Impact

- **New code:**
  - `src/ffapp/recap.py`: detectors, story choice, awards, record band and movement;
  - called from `export_site` in `src/ffapp/export.py` after the week files and the records export, which already exist in memory there.
- **Inputs:**
  - the season's week files (scores, kickoff win probability, lineups with points and win probability added, lineup choices);
  - the as-of Forecasts in `data/odds` (Playoff Forecast before and after each week);
  - the league records export;
  - the season's game results (streaks).
- **Site:** `site/next/recap-text.js` and `site/next/_recap-check.html`. No tab changes; the Week and Home pages use the recap in later changes.
- **Docs:**
  - `docs/recap.md` and `tools/recap_diagram.py` (feature doc rule);
  - a new section in `Calculations.txt` for the finding scores and story choice;
  - `docs/refresh-modes.md` gains the recap paths.
- **Tests:**
  - `tests/test_recap.py` (detectors, scores, story choice, awards, tags, band, movement, same output on rebuild);
  - `tests/layout/test_recap_text.py` (every kind has a template, no empty values in the text);
  - copy IDs in `site-copy.txt`.
- **Old site:** unchanged. **Hot run:** unchanged (recaps exist only for finished weeks).
- **Context budget:**
  - files read: about 50k tokens (`news.py`, `league_records.py` around the weekly and Player lists, `games_export.py`, `export.py` around `export_site`, one week file, one as-of Forecast, the R2-Recap and R3-Recap boards, `test_news.py` as the test model);
  - files written: about 35k.
