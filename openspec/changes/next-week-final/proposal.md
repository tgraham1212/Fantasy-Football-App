# Proposal

## Why

The Week tab at `/next/` shows a finished week the same way as a live one: the game list and one game. The agreed boards put the week's story first:
- **R4-WeekFinal:** the recap on top, then the results and the games;
- **R4-Playoffs:** playoff weeks drawn as brackets;
- **PH-Week W1, final phones:** the recap above the results on a phone.

`recap-engine` now writes a recap file for every finished week, so the page can show it.

The owner chose (2026-11-29):
- this season only; earlier seasons come in their own data change;
- the win probability added baseline fix stays separate.

## What Changes

- **Recap on finished weeks** (board R4-WeekFinal). Above the games:
  - **The top, in two columns:**
    - **left:** the lead story with six award cards. Each card shows its name, value (with the Player's name for Best Player and Costliest Player) and Manager. **League record** tags are gold and **Season best** silver;
    - **right:** how the Playoff Forecast moved: a grey dot before and a white dot after, joined by a blue line for a rise or a red line for a fall, with a dashed playoff cut. Regular-season weeks only.
  - **The two stories,** side by side.
  - **One record line, only in a week that set a league record:** a gold League record tag, the record, and how many of the league's weekly records the season now holds.
  - **The season through this week:** every Manager's points by week on a blue to red heat by weekly rank, with won and lost marks, record and points.
  - **A finished week with no recap file yet** says the recap is being written.
  - **The result cards** read "By 5.9, 48% at kickoff", with the Upset chip, under "The games".
- **Results row on desktop.** At 1000 px and wider, a finished week shows the result cards in one row above the open game. The game then gets the full width, as on R4-WeekFinal. The row stays in view while the game scrolls. Live and upcoming weeks keep the two panes.
- **Phone.** The recap sits above the result cards on the list page. A game is its own page, as now.
- **Playoff brackets.** In weeks 15 to 17, a bracket sits above the game list:
  - the championship bracket by round (quarterfinals, semifinals, final), with each team's seed;
  - final scores once a game is played;
  - before that, each team's Forecast to reach that round, and how often each projected pairing happens in the Forecasts;
  - the title line beneath (the three most likely champions);
  - after the final, the champion's card in gold and the recap leading with the title game;
  - each bracket game links to its game, like a card does;
  - the consolation bracket (dynasty) or toilet bowl (redraft) once its games are in the week files.
- **Recap file addition.** Each recap file gains a season table (points, weekly rank and result per Manager per week, plus record and points for). The page then needs one small file instead of every week file (about 300 KB each).

## Capabilities

### New Capabilities
None.

### Modified Capabilities
- `week-page`:
  - new requirements under 2.12.7 (finished-week recap) and 2.12.6.1 (playoff brackets);
  - 2.12.3 (layout by width) changes for finished weeks at 1000 px and wider.
- `weekly-recap`: new requirements 2.13.8 (the season table in each recap file) and 2.13.3.4 (Player record awards: an extra award card when a starter sets his position's best game in league history or of the season; positions follow the league's lineup slots, owner 2026-11-29).

### Requirements This Redesign Replaces (recorded, not changed here)
The old site keeps its pages while it is live. This change departs from:
- **the old Games page's playoff cards** (2.1.8 and its children): replaced by brackets on `/next/`;
- **the old League Records page as the place where records are announced:** the recap's record line shows them weekly. The record book itself moves in `next-history-a`.

## Impact

- **New files:**
  - `site/next/week-recap.js`: the recap, the movement chart, the record line and the season table;
  - `site/next/week-bracket.js`: the brackets.
- **Changed files:**
  - `site/next/week.js`: loads the recap and the playoff weeks, and sets the finished-week layout;
  - `site/next/week.css`;
  - `site/next/week.html`: the recap and bracket slots;
  - `src/ffapp/recap.py`: the season table.
- **Tests:**
  - `tests/layout/test_next_week_final.py`;
  - `tests/test_recap.py` (season table);
  - new views and controls in `tests/layout/controls.py` (finished week, playoff week, bracket game links);
  - copy IDs NX-161 and on.
- **Docs:**
  - `docs/next-site.md`: the Week section, with a diagram redraw;
  - `docs/recap.md`: the season table, with a diagram redraw;
  - `Calculations.txt` section 29: the season table ranks.
- **Unchanged:** the old site, the hot run and the data folder.
- **Context budget:**
  - files read: about 50k tokens (`week.js`, `week-game.js` around the score ranges, `week.css`, `recap-text.js`, one recap file, one playoff week file, the R4-WeekFinal and R4-Playoffs boards, `controls.py` around the next views);
  - files written: about 40k.
