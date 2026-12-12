# Notes

## Task 1.4: Stat Lines Against Sleeper's Points (2026 Weeks 1 to 13)

Every rostered Player with a stat record, his stat line scored by the league plus his bonuses, against the matchup points (0.05):

| League | Checked | Agree | Differ | No stat record, 0 points | No stat record, with points |
|---|---|---|---|---|---|
| Dynasty | 2,367 | 2,364 | 3 | 813 | 3 |
| Redraft | 1,892 | 1,890 | 2 | 392 | 4 |

The five that differ (the line's points come to the same total as the stored record's own dot product, so the rule is complete; the stored record and the matchup points disagree):

- Week 11, Minnesota Vikings (both leagues): line 1.0 (1 sack, 22 allowed), points 0.0.
- Week 11, Tampa Bay Buccaneers (dynasty): line 1.0 (1 sack, 24 allowed), points 0.0.
- Week 12, Tampa Bay Buccaneers (dynasty): line 4.0 (2 sacks, 1 forced fumble, 1 fumble recovery, 31 allowed), points 1.0.
- Week 12, Chase McLaughlin (redraft): line 1.0 (1 extra point), points 2.0.

The seven with points and no stat record are defences at 1.0 or -1.0 (weeks 5, 7 and 9) and one Player in week 8; their rows show no stat line. Both kinds come from the stored stats (`data/stats/`), not from the stat line rule, and are left for the owner to decide on.

## Tasks 3.1 and 3.4: Hot Run Time and Bundle Size

- Before (the last six completed runs of the hot workflow, 2026-12-07): 34, 42, 50, 53, 55 and 59 seconds for the whole job.
- The bundle built on this computer on 2026-12-11 with the stats read, from the real sources: 421,364 bytes, of which the new fields are 979 bytes (23 rows with a stat line after Thursday's game; no starter in progress). A week with every one of about 420 rows played adds about 20,000 bytes. Cloudflare KV's limit for one value is 25 MiB (26,214,400 bytes), so the bundle stays under 2% of it.
- The local hot run took 37 seconds end to end with the stats read; the data folder was unchanged afterwards.
- Found while reading the run list: the hot workflow has not run since 2026-12-07 19:21 UTC. Run 4183 has been "queued" since then and no later run has started. Reported to the owner; outside this change.

## Apply Step (2026-12-12)

- Unit suite: 998 tests passed in 8.8 minutes.
- Whole layout check before the last page fix: 1,965 tests passed in 22.3 minutes (6 shards); the Week page's
  69 tests passed again in 2.1 minutes after the fix; the whole check was run once more afterwards (see the report).
- Found by the browser tests and fixed: the shell stops every animation under reduced motion, which hid the
  highlight entirely, so the highlight is let through as one step; the win bar jumped because a freshly drawn
  bar was already moving back from the new place, so it is set at the old place with its move switched off first.
- Found by the screenshots and fixed: the stat item class `st` collided with the season table's `st`
  (width 100%), which stacked one stat per line; the class is `stat-item`.
- `test_no_highlight_without_an_update` moves to another game by its card at 1280 px (the step buttons show
  only below 1000 px; both go through the same handler in `week.js`).
- Against the mockup at 390 and 1280 px: same content and order. Differences: the change from the pregame
  Projection sits on its own line under "Proj" at every width (the mockup had it beside the Projection on
  desktop); long defence lines wrap to several lines on phones.
