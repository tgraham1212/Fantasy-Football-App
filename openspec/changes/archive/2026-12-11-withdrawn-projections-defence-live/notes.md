# Notes

## 1.4 Readers of a Stored Projection's Stat Line

Searched `src/ffapp` for `["stats"]`, `.get("stats")`, `projected_points(` and `read_projections` (2026-12-11).

| Reader | Goes through `record_points` | Decision |
|---|---|---|
| `odds.py`, `views.py`, `games.py`, `games_export.py`, `live.py`, `replacement.py`, `drift.py`, `noise.py`, `calibrate.py`, `positions.py` | Yes | Follow the mark with no change |
| `preseason.py` (three reads of the week-1 file) | No, reads the stat line | Left as is on purpose: the preseason Forecast wants the Player's healthy per-game value, not his week-1 availability (recorded in Calculations section 2) |
| `pick_values.py::slim_record` | No points computed | Not a Projection reader: trims stat records for the pick values file |
| `player_profile.py`, `war.py`, `draft.py`, `sync.py`, `mizelle.py` | Not Projections | They read stats, ADP or ESPN records |

Consequences that follow from `record_points` returning 0, with no rule of their own:

- **Replacement picks** (`replacement.free_agents`): free agents are taken by highest Projection, so a withdrawn free agent drops out of the picks.
- **Noise pools** (`noise.collect_residuals`): a rostered withdrawn Player who did not play now adds a residual of 0 to the lowest band, where he added minus his old total to a higher band. Measured in task 5.4.

## 5. Correction of 2026 Weeks 10 to 13 (2026-12-11)

How it was done, locally, on data fetched the same day:

1. Baseline: replacement levels and WAR rebuilt on the unmarked store and copied with `data/projections/2026` and `data/games` to the scratchpad.
2. `python -m ffapp projections`, then `python -m ffapp stats`. Marks by week: 40 (week 10), 60 (11), 73 (12), 83 (13), 69 (14), the explore's counts of withdrawn Players who did not play. No marked Player has a game played. Weeks 1 to 9 carry no mark. Later weeks (15 to 17, rebuilt and not committed) carry 53 to 59 marks each, mostly Players on injured reserve.
3. Records: for weeks 10 to 13 the record and views were cleared and `python -m ffapp games` rebuilt them. A rebuilt record uses today's noise pools, so every game moved a little (up to 1.8 percentage points). To change only what the rule covers, the stored record was put back for every game in which no Manager started a marked Player: 7 games rebuilt, 41 kept as stored.
4. Week 14 (the live week) was left to the deployed refresh: its local files were put back.

Measured before and after:

| Measure | Result |
|---|---|
| Games whose win probability changed | 6 of 48; mean change 6.0 percentage points across the affected games, largest 17.2 (redraft week 12, Tee Higgins started while out: 58.3% to 75.6% for the other team) |
| Ruled-out starters' win probability added | 8 rows, from between -0.075 and -0.175 to within 0.007 of 0 |
| Other starters in those games | 22 moved by 0.02 or more, the largest 0.101 (their team's margin changed) |
| Replacement level, season value | dynasty QB +0.44, RB +0.06, WR +0.03; redraft RB +0.21, WR +0.16, TE +0.13; the rest 0 |
| Player WAR | No Player's WAR changed (WAR has its own replacement level, Calc 16) |
| Noise pools | 107 of 30,156 samples moved to the lowest band; the largest pools' mean miss moved by 0.02 to 0.09 points |

Spreadsheet-ready files are in the session scratchpad: `after_games.csv`, `after_wpa.csv`, `after_replacement.csv`, `after_war.csv`, `after_noise_pools.csv`.

## 6.1 Requirement Impact

`tools/requirements_impact.py` for 2.5, 2.9.3, 1.1.12.5, 6.3.4 and 2.11: every requirement below them is either new in this change or unaffected. 2.12.2.3 traces to 2.12.2 (its primary parent by ID) and 2.11.4.
