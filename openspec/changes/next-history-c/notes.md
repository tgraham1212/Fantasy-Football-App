# Notes From the Build

## Requirements Impact (Task 1.1)

`tools/requirements_impact.py` was run for each changed requirement on 2026-11-30.

| Changed | Requirements that trace to it |
|---|---|
| 4.11.2 Hit and bust | 4.11.2.1 to 4.11.2.3.1 (same spec, reviewed with it) and the new 4.14.10.3, 4.14.10.3.1, 4.14.10.4, 4.14.10.6, 4.14.10.7 |
| 4.11.2.1 Grading window | 4.11.2.2, 4.11.2.3 Unlucky pick and 4.11.2.3.1 (text still holds over three seasons); injury-history 6.6.5 is a parent, not a child |
| 4.11.2.2 Slot WAR | 4.11.2.2.1 and the new History requirements below it |
| 4.11.2.2.1 Window in progress | the new 4.14.10.3 and its children |
| 4.11.4 Managers summary | 4.11.4.1 and the new 4.14.10.1, 4.14.10.8, 4.14.10.8.1, 4.14.10.10 |
| 4.14.1 History sub-tabs | none |
| 1.6.7 Draft and Preseason cards | none |

No spec outside `league-draft`, `history-page` and `season-page` needed a re-review. `league-draft-page` (the current site's tab) traces to 4.11 requirements whose field names are unchanged; its requirement text does not state the window or the slot rule.

## Checks Against the Explore

- **Hit and Bust counts (task 1.8).** The built rookie grades, counted from each pick's record by season with the 1.0 margin:

  | After season | Built: hit / level / bust | Explore: hit / level / bust |
  |---|---|---|
  | 1 | 7 / 164 / 9 | 7 / 164 / 9 |
  | 2 | 20 / 97 / 27 | 20 / 97 / 27 |
  | 3 | 19 / 61 / 28 | 18 / 62 / 28 |

  The one pick that differs is 2022 3.04 (Cade Otton): his difference is just under 1.0 and rounds to 1.00. The export grades on the figure it shows (to 0.01, as the requirement says), so he is a Hit; the explore graded on the unrounded figure.
- **Final grades in the file** (window so far, Unlucky applied): 24 hits, 35 busts, 9 unlucky, 112 with no label, over the 180 rookie picks.
- **Redraft is unchanged:** every redraft pick in the new file equals the file from before the change, apart from the new `trade` field.
- **Traded picks naming a trade (task 1.5):** 68 of 74 dynasty, 6 of 20 redraft. The explore's figures (73 and 4) came from a looser match in a scratch script and were not right. Two of the 68 use the fallback for a roster that changed Managers between the trade and the draft. The six dynasty picks with no trade (2022 1.10, 3.01 and 3.04; 2024 1.07 and 3.09; 2025 1.12) have no pick asset for that Player anywhere in `trades.json`. Not investigated here.

## Comparison With the Current Site (Task 6.2)

A script read both pages' tables in a browser (`compare_sites.py` in the session scratchpad) for dynasty 2023 and redraft 2025: 36 and 168 picks compared on Manager, Player, Steal or Reach, WAR, slot or expected WAR and Hit, Bust or Unlucky, with 0 differences. This also shows the current site's Draft tab draws correctly from the changed file.

## Things Done Differently From the Plan

- **The current site's method note** (`site/index.html`, copy ID LG-78) was reworded in the page itself, then `site-copy` was run, since the old text ("first two seasons ... averaged in this league") was no longer true. The wording is for the owner to approve before the commit.
- **Dots on the scatter are not keyboard stops.** A redraft draft has about 150 of them; each names its pick on hover and to screen readers, and the Table holds the same figures. The requirement's rationale says so.
- **The Table's sort is kept while the page is open, not in the address** (the requirement only asks for `dview`).
- **A local build appends a snapshot to the current week's stored game files** (`data/games/<league>/2026/week_12.json`). Those two files were restored to their committed state; they belong to the scheduled refresh.
- **A new token, `--ink-on-deep` (white),** for the Manager band's text on the six deep Manager colours: `--ink` reached only 4.2:1 to 4.9:1 on them. The pairings are in `tests/test_colour_contrast.py`.

## Optimizations a Professional Would See (Task 6.3)

| # | What | Cost | Benefit |
|---|---|---|---|
| 1 | **Done (owner 2026-11-30).** The draft export builds the WAR by roster records a second time to get each pick's WAR on the drafting Manager's roster. Pass the result the build already has into `draft_export()`. | About 20 minutes and one test. | A shorter build (not measured; the whole build takes 27 s). |
| 2 | **Done (owner 2026-11-30).** The board and the phone list are both in the page, one hidden by width (336 pick elements for a redraft draft). Draw only the one in use. | About an hour: a redraw when the width crosses 700 px, and the tests that read the hidden one. | A smaller page on phones. No visible change. |
| 3 | `helpHtml`, `signed` and the shade steps now live in the Trades and Drafts modules separately. Lift them into shared modules. | Already planned for next-players. | One place to change them. |
| 4 | The three charts are checked only in a browser. A test that runs the chart functions without one (as planned for the trade tree layout) could cover every draft. | About an hour, with the tree layout item. | Every draft's charts checked in seconds. |
| 5 | A traded pick's trade is found by scanning every trade side for each traded pick. An index by Player would be faster. | 15 minutes. | None at this size (94 picks, about 220 sides). Worth it only if the league's history grows tenfold. |
| 6 | **Dropped (owner 2026-11-30: those picks were moved by hand for keeper selection, not traded).** Sixteen traded redraft picks from 2021 and 2022 and six dynasty ones name no trade. Find out whether the trades are missing from the stored transactions or only from the export. | Unknown until looked at; an hour to find out. | The "from" tag becomes a link on those picks. |
