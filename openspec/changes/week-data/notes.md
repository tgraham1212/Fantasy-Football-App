# Notes

## 1.4 Win Probability Added Coverage After the Fix (2026-11-29)

Local `python -X utf8 -m ffapp build`, then starters with a `wpa` in `site/data/<league>/games/week_NN.json` (final weeks):

| League | Week 11 before | Week 11 after | Weeks 1 to 10 |
|---|---|---|---|
| Dynasty | 9 of 92 | 96 of 96 | all starters |
| Redraft | 8 of 101 | 108 of 108 | all starters |

The before counts came from the build cache's live views. The row totals differ because the live views held fewer filled slots than the record. The local build also appended a week 12 log entry to the committed game files; that entry was reverted so that only the cold refresh writes the log.

## 2.3 Roster Groups Backfill (2026-11-29)

`python -X utf8 tools/backfill_roster_groups.py`, cut-off at each week's last kickoff plus 12 hours:

| League | Week 10 | Week 11 | Weeks 1 to 9 |
|---|---|---|---|
| Dynasty | filled from 2ad37c1 | filled from d39a395 | no history |
| Redraft | filled from 5376370 | filled from f4bd65f | no history |

Git history of `rosters.json` starts at 2026-11-13 20:44 UTC, after week 10's Thursday game but before its Monday game, so week 10's end-of-week roster is known. The four committed game files gained only the `groups` key.
