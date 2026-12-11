# Notes

## 1.1 Requirements the Change Touches

`tools/requirements_impact.py`, run 2026-12-11:

| Requirement | Traces to it | Touched by this change |
|---|---|---|
| 4.16.1 Club page state in the address | 4.16.1.1 Unknown Manager | the address also holds `trades` and `drafts`; 4.16.1.1 is unchanged (an unknown tab still opens Overview) |
| 4.16.3.2 Six open tabs (was Tabs to come) | none | no tab is greyed out |
| 4.16.6 Club page on a phone | 4.16.8.3.4 Grid on a phone; new: 4.16.5.4.1, 4.16.10.6, 4.16.11.5 | the phone layout covers Trades, Drafts and the Scored Most Against card |

The tool names no other requirement below any of the three.

## 1.2 The Figures on the Built Data

`python -X utf8 tools/manager_tabs_analysis.py`, on the build of 2026-12-11 (`--csv PREFIX` writes four files for a spreadsheet: trades, partners, drafts, against). The tool recounts every figure from the rows of the trades file, the draft file and the Player files, and compares them with what the build wrote.

```
== dynasty: 16 Managers ==

Trades (recounted from trades and nodes)
  name           trades  rank_trades  won  lost  even  net_initial  rank_initial  net_chain  rank_chain  partners
  Sean           27      3            13   6     8     24.32        1             61.81      1           10      
  Willy          35      1            12   7     16    8.43         2             23.37      2           11      
  zagaplooza     8       10           6    2     0     5.84         3             2.18       6           7       
  Richie         4       13           2    0     2     3.35         4             2.52       5           3       
  Z28kid86       9       9            5    2     2     3.21         5             -1.07      8           6       
  Kyle           4       13           2    1     1     1.7          6             5.83       4           5       
  Derrick        17      5            2    6     9     -0.99        7             -5.24      11          10      
  Hildebrand009  2       15           0    1     1     -1.15        8             -2.38      9           2       
  CheefWiggum    13      6            5    4     4     -2.08        9             -6.94      12          9       
  Nick T         8       10           1    5     2     -3.39        10            -0.34      7           6       
  Tim            13      6            4    5     4     -3.64        11            -2.82      10          5       
  gonzas         7       12           1    4     2     -5.44        12            -12.24     13          6       
  Jake           11      8            3    5     3     -5.93        13            7.11       3           7       
  Matt           32      2            8    12    12    -9.91        14            -50.83     15          12      
  Cory           19      4            4    9     6     -14.31       15            -20.96     14          11      
  Managers with no trade: KoPe17

Drafts (recounted from every draft's picks)
  name           picks  drafts  hits  busts  steals  reaches  war_gap_total  rank
  Nick T         8      2       2     1      1       1        5.39           1   
  gonzas         7      3       1     0      1       2        2.57           2   
  zagaplooza     14     4       4     3      0       1        2.23           3   
  Jake           14     5       2     1      1       1        0.56           4   
  Cory           10     5       3     2      0       2        -0.05          5   
  Sean           10     5       1     3      1       0        -0.87          6   
  Tim            17     5       1     4      4       0        -0.88          7   
  Hildebrand009  3      1       0     1      0       0        -0.89          8   
  Willy          7      3       1     1      1       2        -1.03          9   
  Richie         6      2       2     2      1       0        -1.43          10  
  CheefWiggum    14     4       1     1      3       1        -1.74          11  
  Kyle           14     5       1     2      1       0        -2.82          12  
  Matt           24     5       4     3      2       7        -2.82          12  
  Z28kid86       12     3       1     4      4       0        -3.59          14  
  Derrick        17     5       0     2      1       0        -4.55          15  
  KoPe17         3      1       0     2      0       1        -6.17          16  

Scored Most Against: the first Player of each Manager's ten (recounted from the Player files)
  manager        name               position  starts  points  usual  won  lost  top   top_week  top_season
  Cory           Josh Allen         QB        12      371.2   7.0    5    7     53.9  14        2024      
  Derrick        Jalen Hurts        QB        6       126.5   -0.3   1    5     27.7  5         2022      
  Hildebrand009  Joe Mixon          RB        2       71.7    20.0   0    2     55.1  9         2022      
  Jake           Ja'Marr Chase      WR        13      230.4   0.0    7    6     40.1  14        2024      
  KoPe17         Lamar Jackson      QB        2       48.0    3.8    0    2     46.6  2         2022      
  Kyle           Lamar Jackson      QB        8       190.1   3.6    0    8     33.6  14        2023      
  Matt           Jalen Hurts        QB        9       195.7   -0.9   3    6     31.8  12        2022      
  Nick T         Tyreek Hill        WR        4       129.5   11.5   0    4     41.0  1         2023      
  Richie         Josh Allen         QB        3       99.9    8.5    0    3     38.5  4         2023      
  Sean           Josh Allen         QB        9       192.8   -2.7   7    2     41.7  12        2023      
  Tim            Amon-Ra St. Brown  WR        8       128.7   0.6    3    5     32.3  15        2024      
  Willy          Josh Allen         QB        7       163.2   -0.3   3    4     44.7  11        2025      
  CheefWiggum    Derrick Henry      RB        7       178.3   10.0   1    6     36.8  1         2026      
  zagaplooza     Jahmyr Gibbs       RB        6       105.3   -2.6   2    4     33.5  14        2025      
  gonzas         David Montgomery   RB        4       83.3    7.9    3    1     30.9  3         2025      
  Z28kid86       Josh Allen         QB        5       113.6   -0.9   3    2     40.8  1         2025      

Sums
  partner trade counts sum to 212: twice the 103 two-sided trades (206) plus 6 from the 1 larger ones: agrees
  largest gap between a Manager's partner margins and their own margins (each counted once for every other side): 0.000 WAR (inside 0.05)
  picks over each draft's summary sum to 180; over the all-drafts rows to 180: agrees

Differences from the build: 0

== redraft: 12 Managers ==

Trades (recounted from trades and nodes)
  name     trades  rank_trades  won  lost  even  net_initial  rank_initial  net_chain  rank_chain  partners
  Nick T   8       1            3    0     5     2.43         1                                    7       
  Kristen  1       8            1    0     0     1.7          2                                    1       
  Nick L   2       5            0    0     2     0.26         3                                    2       
  Kyle     1       8            0    0     1     -0.08        4                                    1       
  Tim      3       3            0    0     3     -0.48        5                                    2       
  Jake     4       2            0    1     3     -0.7         6                                    2       
  Richie   2       5            0    1     1     -0.89        7                                    2       
  Cory     3       3            0    1     2     -0.96        8                                    3       
  Dan      2       5            0    1     1     -1.28        9                                    2       
  Managers with no trade: Micaela, Scott, Shannon

Drafts (recounted from every draft's picks)
  name     picks  drafts  hits  busts  steals  reaches  war_gap_total  rank
  Tim      84     6       17    9      9       19       10.37          1   
  Nick L   84     6       12    5      13      16       9.85           2   
  Cory     84     6       13    8      10      18       9.46           3   
  Dan      84     6       12    4      14      15       8.78           4   
  Kyle     84     6       9     7      10      13       3.34           5   
  Nick T   83     6       8     4      12      10       1.8            6   
  Shannon  84     6       9     10     9       16       1.75           7   
  Scott    84     6       11    11     9       31       0.85           8   
  Jake     85     6       11    9      14      13       0.82           9   
  Micaela  84     6       9     10     6       18       -7.14          10  
  Kristen  84     6       6     10     7       10       -8.06          11  
  Richie   84     6       6     8      7       29       -9.98          12  

Scored Most Against: the first Player of each Manager's ten (recounted from the Player files)
  manager  name                 position  starts  points  usual  won  lost  top   top_week  top_season
  Cory     Saquon Barkley       RB        11      158.4   0.2    9    2     23.3  16        2022      
  Dan      Lamar Jackson        QB        6       144.5   2.7    3    3     39.4  3         2022      
  Jake     Josh Allen           QB        6       158.4   2.8    4    2     41.3  15        2024      
  Kristen  Josh Allen           QB        9       254.8   5.0    5    4     51.9  14        2024      
  Kyle     Patrick Mahomes      QB        7       171.3   4.5    3    4     34.1  9         2022      
  Micaela  Jalen Hurts          QB        8       192.0   1.9    3    5     34.4  13        2022      
  Nick L   Josh Allen           QB        9       245.4   3.8    3    6     37.2  3         2021      
  Nick T   Ja'Marr Chase        WR        9       240.2   9.9    3    6     49.9  10        2024      
  Richie   CeeDee Lamb          WR        10      159.3   1.1    3    7     35.0  8         2023      
  Scott    Christian McCaffrey  RB        7       172.1   5.7    1    6     45.2  4         2023      
  Shannon  Josh Allen           QB        12      291.5   1.0    5    7     42.7  11        2025      
  Tim      Patrick Mahomes      QB        8       167.9   1.2    3    5     27.5  11        2022      

Sums
  partner trade counts sum to 26: twice the 13 two-sided trades (26) plus 0 from the 0 larger ones: agrees
  largest gap between a Manager's partner margins and their own margins (each counted once for every other side): 0.000 WAR (inside 0.05)
  picks over each draft's summary sum to 1008; over the all-drafts rows to 1008: agrees

Differences from the build: 0
```

For the owner to note:

- **Dynasty: 15 Managers have traded**, so the trade tiles read "of 15"; the one Manager without a trade is a former Manager. **Redraft: 9 of 12** have traded, so the tiles read "of 9".
- **Two dynasty Managers are level over all drafts** (both at a total of -2.82 WAR against slot) and share 12th of 16.
- A net Full Chain figure recounted from the rounded trade values can differ from the build's by 0.01 (the build adds before it rounds). The tool allows that one step; nothing else differs.

## 1.3 The Sums

- Partner trade counts: dynasty 212 = twice the 103 two-sided trades (206) plus 6 from the one three-sided trade; redraft 26 = twice 13. Both agree.
- Each Manager's partner margins equal their own trade margins, each counted once for every other side of the trade: largest gap 0.000 WAR in both leagues. (The task's wording, "sum to their net margin", holds exactly only for two-sided trades; the three-sided dynasty trade counts under both other Managers, as requirement 4.13.10 says.)
- Picks: each draft's summary and the all-drafts rows both sum to 180 (dynasty) and 1,008 (redraft).

## 4.3 Scored Most Against, After the Rebuild

The Manager file's `against` list equals the recount from the Player files for all 16 dynasty and 12 redraft Managers ("Differences from the build: 0" above). The Manager file is now written after the Player profiles in `src/ffapp/export.py`.

Task 4.1 asked for a test of "a game outside the Meaningful Games left out". The list is turned around from the Player files' rows, which `player_journey.league_against` already limits to Meaningful Games (tested by the player-profile tests), so the new tests start from those rows and do not repeat that case.

## 9.2 What the Text Fit Found

The text fit test, extended to both tabs with the longest names, the widest numbers and the most assets, found three faults, each fixed in `site/next/managers.css`:

- The Trade Partners net figure ran 2.5 px past its card at 360 px with the widest value. The figure's column now grows with its widest value.
- In Every Pick at 768 and 1000 px a Player's name ran into the WAR column. Every Pick now keeps the page's full width below 1280 px, with Best Picks and Worst Picks side by side under it; the two-column layout of the board starts at 1280 px.
- Long Player names in Every Pick and Scored Most Against were not shortened to the initial and last name. Each name now has a box as wide as its cell, so the shared name fitting applies.

One change to the shared measure, `tests/layout/textfit.py`: a row scrolled out of a scroll box is not drawn, so it is left out of the overlap measure. Before, the hidden rows of the 12-row picks box counted as lying over the cards under it. The measure of text inside its card and of text cut off is unchanged. Every page's text fit test uses this helper.

## 9.6 Departures From Board R16-ManagerTabs

Pictures were taken at 390, 768 and 1280 px for a dynasty Manager, a redraft Manager, a redraft Manager with no trades and a former Manager, and compared with the board section by section. The parts and their order match. The departures:

1. **Trade Partners net margin** is shown to 0.01 WAR (the board drew 0.1), as requirement 4.13.10 stores it.
2. **Bust and hit shares** round half up: 3 busts of 24 picks reads 13%, where the board's sample read 12%.
3. **"Injured"** is the mark for a pick the build calls unlucky; History's Drafts tab says "Unlucky". Requirement 4.16.11.4 names the mark "injured".
4. **Every Trade** lists every row at 700 px and wider (no "Show all"), and uses the stacked row below 1000 px, not only below 700 px: the eight columns do not fit a tablet.
5. **Trade rows and Best and Worst Trades** are plain text inside one link to the trade on History, so the Player and Manager names in them are not links of their own. A pick reads "2023 pick 1.01 (Player)" once used and "2027 pick Round 1" before.
6. **Trade Partners names** link to that Manager's club page (Overview) through the shared name link at 700 px and wider.
7. **Scored Most Against:** the record column's heading reads "<name>'s Record"; the Highest Game column is hidden between 700 and 999 px, where it does not fit, and shown from 1000 px. Requirement 4.16.5.4 lists the highest game without a width; its scenario is at 1280 px.
8. **Every Pick** has a Sort picker on a phone, where there are no headings to press.
9. **Every Pick below 1280 px** is the full width with Best and Worst Picks under it (see 9.2).
10. **A shared rank** over all drafts reads "12th of 16" with no "tied" word: the draft file carries the rank and not a tied flag.

## 10.3 and 10.4 The Whole Check and the Shards

- Unit suite: passes.
- Whole layout check, one test after another (2026-12-11): 1,948 tests in 1 hour 58 minutes; 1,946 passed and 2 failed. Both failures were a 15-second wait for the Players hub to load (`test_player_names_link`, and `test_text_inside_its_card` at 440 px with the longest names in Chromium); both pass when run again on their own, and neither page was touched by this change. Other work was running on the machine at the time.
- `tests/layout/weights.json` rewritten from that run: 1,171 test entries, 118 minutes in all. Dealt into the workflow's 8 shards they come to 14.7 minutes each on this machine (the stale `test_tabs_to_come` entry is gone). `tests/test_layout_shards.py` passes.
- Whole layout check again, as 6 shards at the same time (`tools/layout_run.py`, 2026-12-11 14:40): all 1,948 tests passed in Chromium, WebKit and Firefox in 22.0 minutes, none needing a second try. This is the run that verifies task 10.3; no site file changed between the two runs.

## The Local Runner (Asked For by the Owner During the Apply)

`tools/layout_run.py` runs the layout check as shards side by side on this machine and logs each run to `.layout-runs/times.csv` (not in git). `--changed` runs only the tests of the pages whose files changed; `--group <page>` one page; `--quick` Chromium only. Its file-to-tests map is tested by `tests/test_layout_run.py`.

| Run | Shards | Minutes | Result |
|---|---|---|---|
| One test after another | 1 | 117.9 | 2 load timeouts, both pass alone |
| First tries | 8, then 4 | 38.8, 43.2 | 189 and 130 failures: pytest deleted a shard's copy of the site (it keeps three session folders); fixed with a temporary folder a shard |
| Own temporary folders | 4 | 33.0 | 10 timeouts in the first tests of each shard |
| Starts 15 seconds apart, failures tried once more | 6 | 22.0 | all passed, none retried |

The workflow's bound is 20 minutes on 8 machines; 22 minutes on one machine is 2 over it. This tool is outside the change's 30 requirements and 37 tasks.
