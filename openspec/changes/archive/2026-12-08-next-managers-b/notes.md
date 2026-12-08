# Notes

## 1.1 Requirements the Change Touches

`tools/requirements_impact.py`, run 2026-12-08:

| Requirement | Traces to it | Touched by this change |
|---|---|---|
| 4.16.1 Club page state in the address | 4.16.1.1 Unknown Manager | the address also holds `players` and `records`; 4.16.1.1 is unchanged (an unknown tab still opens Overview) |
| 4.16.3.2 Tabs to come | none | the tabs to come are Trades and Drafts |
| 4.16.6 Club page on a phone | 4.16.8.3.4 Grid on a phone (new) | the phone layout covers the two new tabs |

## 1.2 The Report Card and the Lineup Comparison on the Built Data

`python -X utf8 tools/report_card_analysis.py`, on the build of 2026-12-08. The tool works every value and rank out again from the Manager file's own blocks and the trade rankings, and compares them with the `report` the build wrote.

| Measure | Dynasty: ranked, tied, no value | Redraft: ranked, tied, no value |
|---|---|---|
| All-time win rate | 12, 2, 0 | 12, 4, 0 |
| Best Player found | 12, 0, 0 | 12, 0, 0 |
| FAAB overpaid, 2026 | 12, 0, 0 | 12, 3, 0 |
| All-play win rate | 12, 0, 0 | 12, 0, 0 |
| Wins above pace | 12, 2, 0 | 12, 0, 0 |
| Playoff appearances | 12, 10, 0 | 12, 11, 0 |
| Trade net | 12, 0, 0 | 9, 0, 3 |
| Current ELO | 12, 0, 0 | 12, 0, 0 |
| Playoff games won | 10, 6, 2 | 12, 6, 0 |

- The built report equals the tool on all 216 Manager measures (108 a league).
- **Playoff appearances is nearly always tied** (10 and 11 of 12 Managers share a rank with someone), because a share of 4 or 5 seasons has few possible values. It still ranks; the card reads "Tied 1st" or "Tied 4th" for most Managers. **For the owner to note.**
- Lineup comparison: every current Manager has a value and a rank at every position in both leagues (72 and 84 position rows, none empty). The redraft league has seven positions, with the kicker. With `--csv` the tool writes both tables for a spreadsheet (session scratchpad: `report-card-measures.csv`, `report-card-lineup.csv`).

## 1.3 The Luck Figures Checked Against Each Other

Over every Manager who has held a roster:

| League | All-play wins | All-play losses | Wins above pace, summed |
|---|---|---|---|
| Dynasty | 4,553 | 4,553 | +0.01 |
| Redraft | 5,476 | 5,476 | +0.01 |

Wins equal losses, and wins above pace sum to zero within rounding (each figure is rounded to 2 decimals).

## 3 and 4 Where the Calculations Live

- The lineup comparison and the report card are in a new module, `src/ffapp/manager_report.py`, not in `managers.py` as the design said: `managers.py` is already 850 lines, and the two are self-contained. The unit tests stay in `tests/test_managers.py` under the names the requirements give.
- `export.py` now writes `managers.json` after the trades file, with `set_report(managers, trades)` between them (design decision 2).
- **Before Week 3 the lineup card is empty.** Nobody has 3 games, so no position has a value; the card then shows one line, "No Player has 3 games yet this season." This follows from option Z. **For the owner to note.**

## 6 and 7 Departures From the Boards

Boards "Manager: Players tab" and "Manager: Records tab (with the report card)" on the canvas's Final page.

| Board | Built | Why |
|---|---|---|
| Account names and a tinted page | First names; a band and accents | Owner, 2026-12-08 |
| The grid lists 8 Players | Every Player who has been on the roster (57 to 190), in a scrolling box of 12 rows, with a position picker, a search and sorting headings | Owner, 2026-12-08 |
| No Weeks column | A Weeks column, the default order | Owner: default order by time on the roster |
| "Roster 7th" under each season | "7th" under each season, with "Roster WAR 7th of 12" as its hover and spoken text, and the rule in the heading's help tip | A 52 px column does not fit the two words |
| The running total line at every width | From 1000 px | Below that the season cells need the room |
| The radar's spokes carry position pills | Position letters as text on the radar | Simpler to keep clear of the chart at 160 px |
| Report card cards are links | Not links | Most measures have no page of their own yet (design decision 7) |
| "FAAB overpaid, 2026" and the rest as drawn | The same nine, and "Best Player Found" also names the Player | The card begged the question "who?" |
| "Tied 3rd", "5th of 12" | The same | |
| Personal records: "7th lowest in league history" | "52nd in league history" on every card | One wording; the rank is already counted from the record's own end |
| Luck: a line under each figure | One help tip on the heading | Owner, 2026-12-08 (captions rule) |
| Best At, Weakest At: three each | Three each, plus every measure tied on the third | Owner, 2026-12-08 |
| No phone board | The lineup rows are two lines on a phone; the grid is a list that opens; Records is one column | Owner, answer 2 |

- **League records held** lists the eight team-game lists of `records.json` (`weekly`: highest score, biggest blowout and so on), as the old History card did. The season-long lists (best record, most points) are not in it. **For the owner to note.**
- **Best At and Weakest At compare ranks as a share of the Managers ranked**, so "1st of 10" and "1st of 12" both count as the top, and "9th of 9" as the bottom.

## 8.2 Faults the Checks Found

- **A sideways scroll at 360 px:** the lineup table's five columns did not fit a phone. Each row is now two lines there (the Players, then the value, the league average and the rank).
- **Text fit, longest values:** on a phone the lineup row's second line overlapped when it carried the Manager's 20-character name as a label (the label is gone; the value is first and bold); the Luck figures overlapped at 768 px with a four-digit all-play record (the figures now wrap to as many columns as fit); the lineup table ran past its card at 1000 px (the table's columns are fixed and the radar is 160 px from 700 to 1159 px). All fixed in `managers.css`; no text is exempt.
- **Test slips, not faults:** the page rounds a half away from zero where Python rounds to even (+9.25 reads "+9.3"); the page orders names without regard to letter case.

## 10 The Owner's Review of the Built Tabs (2026-12-08)

| Note | Built |
|---|---|
| The WAR table's Total column is cramped against the scroll bar | The Total column is 20 px wider and its numbers stand that far clear of the bar; `test_grid_scrolls_in_its_box` checks 16 px or more |
| Hovering a dot on a report card strip should name its Manager at the bottom of the card | The name shows under the strip, between "Worst" and "Best", while the pointer is on a dot and after a tap; the dot is marked. The dots are not keyboard stops (108 a page); the card's value and rank remain the text form |
| Sean is 2nd in Playoff Games Won and 3rd in Wins Above Pace, yet both were under Weakest At | A fault in the rule: it took a Manager's three worst ranks whatever they were, and Sean's worst three were 10th, 3rd and 2nd. Weakest At now takes only measures in the lower half of the Managers ranked, and Best At only the upper half; a half with nothing in it says so. Requirement 4.16.9.2 reworded, with two scenarios added |

The whole layout check was stopped for these changes and started again.

## 9.3 and 9.4 The Whole Check and the Shard Weights (2026-12-08)

- The whole layout check, in Chromium, WebKit and Firefox, with the three review changes in place: 1,907 passed, none failed, in 1 hour 41 minutes on this computer.
- `tools/layout_weights.py` rewrote `tests/layout/weights.json` from that run (1,128 timed tests, 101 minutes in all). The eight shards are now dealt 12.2 minutes each (shard 7 ran 18.8 of the 20 minutes allowed after next-managers-a).

## After the Push: the Site Deploy Run (2026-12-08)

Commits `ed6aef70` (the change) and `f27d0baa` (four inspections re-dated). Site deploy run 48123099444 passed on its third attempt.

| Job | Result | Test step, minutes |
|---|---|---|
| unit | Passed | 5.6 |
| layout 1 | Passed on attempt 3 | 16.0 |
| layout 2 | Passed on attempt 2 | 12.6 |
| layout 3 | Passed | 13.7 |
| layout 4 | Passed | 13.0 |
| layout 5 | Passed | 13.9 |
| layout 6 | Passed | 14.2 |
| layout 7 | Passed | 13.1 |
| layout 8 | Passed | 14.3 |
| deploy | Passed | |

- Every shard's tests finished inside 20 minutes; the longest is shard 1 at 16.0 (dealt 12.2 on this computer's timings).
- **No test failed on any attempt.** Shards 1 and 2 on attempt 1, and shard 1 on attempt 2, stopped in "Install WebKit and Firefox": Ubuntu's package server fed that runner about 80 packages in 25 minutes and the step timed out. Shard 6 took 7 minutes over the same step and passed.
- **For the owner to note:** the tabs were live before this run passed, because the data refresh workflow (`refresh.yml`) also publishes the site from `main` and does not wait for the layout check.
