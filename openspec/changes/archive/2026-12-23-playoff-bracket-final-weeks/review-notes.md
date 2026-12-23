# Review Notes

## Real-Data Check (Task 2.4), 2026-12-22

`python -X utf8 -m ffapp build` on the stored data (week 15 final in both leagues, current week 16), then the
fields of `site/data/<league>/games/week_15.json`:

```
== dynasty week 15 (final, toilet_bowl=False)
  winners-r1-m1   round=1 match=1 place=None seeds=[4, 5] teams=[(5, 'Cory', 94.86), (6, 'gonzas', 83.94)]
  winners-r1-m2   round=1 match=2 place=None seeds=[3, 6] teams=[(9, 'Kyle', 136.88), (11, 'Z28kid86', 132.78)]
  bye winners  seed 1 roster 1 Sean
  bye winners  seed 2 roster 3 zagaplooza
== redraft week 15 (final, toilet_bowl=True)
  winners-r1-m1   round=1 match=1 place=None seeds=[4, 5] teams=[(1, 'Tim', 121.48), (6, 'Shannon', 140.3)]
  losers-r1-m1    round=1 match=1 place=None seeds=[4, 5] teams=[(2, 'Scott', 86.38), (7, 'Micaela', 84.68)]
  winners-r1-m2   round=1 match=2 place=None seeds=[3, 6] teams=[(3, 'Nick L', 92.58), (9, 'Kristen', 81.96)]
  losers-r1-m2    round=1 match=2 place=None seeds=[6, 3] teams=[(8, 'Jake', 82.84), (12, 'Kyle', 152.0)]
  bye winners  seed 1 roster 4 Cory
  bye winners  seed 2 roster 10 Nick T
  bye losers   seed 1 roster 5 Richie
  bye losers   seed 2 roster 11 Dan
```

Before the change the same files held pair keys (`5-6`, `9-11`), null round, match, place and seeds, and no byes.

Each seed sits beside its own team: the record lists dynasty match 2 as rosters 9 then 11, so its seeds read
`[3, 6]`, while Sleeper lists it 11 then 9 ("6 v 3").

**Cross-check against the Forecast.** The week 16 Forecast seeds its games by a separate route
(`expected_seed_order` in `forecast.py`). Every team's seed in week 16 matches its seed in finished week 15 in
both leagues (no disagreements). Dynasty week 16: `winners-r2-m3` [1, 4], `winners-r2-m4` [2, 3],
`winners-r2-m5` [5, 6].

**Season page.** `schedule_export()` output for every stored season (dynasty 2022 to 2025, redraft 2021 to
2025, `generated_at` aside) is byte-identical before and after `season_bracket()` moved onto
`played_bracket()` (task 1.3).

`data/games` and `data/odds` were reverted after the build.

## Layout and Accessibility Checks (Task 4.2), 2026-12-22

- Passed on today's data: `test_next_week_final.py` (`test_championship_bracket`, `test_bracket_game_opens_the_game`,
  `test_second_bracket`, `test_title_line_and_champion`), `test_next_season.py::test_past_bracket`, the 4
  `test_layout.py` rows for `next-week-playoffs`, and `test_touch_targets_on_phones`.
  `test_championship_bracket` failed in the full layout run that morning, before the change.
- `test_accessibility_wcag_22_aa` still reports `next-week-playoffs | 1280 | dark | target-size | a`. It is not in
  the bracket. axe flags the "DJ Moore" Player link in the week's Top Players list (`site/week-recap.js`,
  `.tp-nm`). The link is 160 x 21 px, and the Manager link of the row above sits close enough that its safe
  clickable space is 23 px across, against the 24 px minimum. Each Top Players row is 48 px tall with the Player
  link and the Manager link stacked inside it, so the spacing is marginal on every row and fails on this one by
  a fraction of a pixel. The list appears on the Week page once a week is final, so the finding arrived when week 15
  went final and has nothing to do with the bracket. Bringing the byes back does not clear it.

### Fix and Rerun, 2026-12-23

- On the owner's choice, this change fixes the finding: `site/week.css` gives `.tp-nm` a 24 px line height, the same
  24 px target the Manager link (`.tp-by .mgn`) already has. The row is about 3 px taller; the element's display is
  unchanged, so `fitNames` measures it as before.
- `tests/layout/test_accessibility.py`: both tests pass (`test_accessibility_wcag_22_aa`, `test_touch_targets_on_phones`),
  about 8 minutes.
- Week page layout tests (`tools/layout_run.py --group week`, 7 shards): 73 of 74 pass in 2.2 minutes. The one failure,
  `test_next_week.py::test_games_sorted_closest_first`, is calendar-bound and outside this change: the current week 16
  is a playoff week, the page lists its games by group (Semifinals, then the 5th-place game) and sorts within each,
  while the test expects one sort across all games. It failed the same way in the 2026-12-22 17:05 run, before this
  change, and passed on 2026-12-13 in the regular season. It goes to the separate test-data change.

## Live Check (Task 4.3), 2026-12-23

The push (32c3f884) went live through the cold refresh at 14:02 UTC; the live `week.css` carries the Top Players
fix. The separate site deploy stopped at its layout check on the same 10 calendar-bound failures as the run of
2026-12-22 17:05, before this change (Season page tests, `test_position_dot_note` and
`test_games_sorted_closest_first`), for the test-data change. Checked with Chrome at 1280 px on fantasyfoosball.net:

- Dynasty week 15: `winners-r1-m1` seeds 4 v 5 (Cory 94.9, gonzas 83.9) and `winners-r1-m2` seeds 3 v 6 (Kyle 136.9,
  Z28kid86 132.8); byes for seed 1 (Sean) and seed 2 (zagaplooza) in the bracket and the game list.
- Redraft week 15: winners 4 v 5 (Tim, Shannon) and 3 v 6 (Nick L, Kristen), byes Cory and Nick T; toilet bowl
  4 v 5 (Scott, Micaela) and 6 v 3 (Jake, Kyle), byes Richie and Dan.
- The dynasty Season page has 2 week 15 bracket links; `winners-r1-m1` opens
  `week.html?week=15&game=winners-r1-m1&league=dynasty` with that game's card open.
- Screenshots were sent to the owner with the report (not kept in git).
