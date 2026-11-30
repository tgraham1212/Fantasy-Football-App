# Proposal

## Why

Season at `/next/` is still a placeholder. The agreed boards make it the page for "how is this season going, and how will it end":
- **R5-Season:** the season switch, standings, Preseason to now, Strength of Schedule, where each Manager finishes, week by week, and the Draft and Preseason cards;
- **R5-SeasonStates:** how the page changes through the year, for past seasons, between the two leagues and for former Managers;
- **PH-Season, option S2:** the same board in one column on a phone, each table reshaped to fit the width.

Home and Week are built, so Season can reuse the movement chart, the bracket and the week-by-week heat table.

The owner decided (2026-11-29):
- **detail links:** the Draft card, the Preseason card and the Strength of Schedule link open the current site's Draft, Preseason and Strength of Schedule tabs for now. A carried roadmap item says they need `/next/` homes before the cutover;
- **phone:** option S2;
- **past brackets:** every season shows its final bracket, from the brackets already stored for each season.

## What Changes

Owner notes after the first build (2026-11-29), folded in below:
- the seed table drops the #1 Pick and Avoid Loser's Bye columns, and redraft gets a TB Title column on the far left;
- Preseason to now follows the standings order;
- brackets show seed 1's bye on top and seed 2's at the bottom, meaningful games only, and mark the 3rd place winner and the toilet bowl winner, in the bracket and in the table;
- Final Standings keep the regular season's order;
- the summary lists the season's team and Player records under any league records.


- **Season header.** The title reads "2026 Season". The status line reads "After week 11 of 14. Six make the playoffs, weeks 15 to 17." Beside them sits a season switch from the league's first season to now (2022 to 2026 in dynasty, 2021 to 2026 in redraft). The shown season is kept in the address (`season.html?season=2024`).
- **Standings** (R5-Season). One row per Manager in standings order, with:
  - rank, Manager tick and name, record, points for, points against;
  - ELO with its change since last week;
  - Form: the last five results as W and L squares;
  - Preseason Grade;
  - Next 3: the next three opponents, shaded by how strong each is projected to be that week;
  - Playoffs, Bye and Title Forecasts.

  A dashed line marks the playoff cut.
- **Preseason to now.** The movement chart, from each Manager's Playoff Forecast in the preseason Forecast (the one behind the grade) to now, with the Preseason Grade beside each name. A one-line story under it names the biggest climb since August, for example "zagaplooza was graded D in August, with a 15% Playoff Forecast. They are at 100% now."
- **Strength of Schedule.** For each Manager, bars for the opponents already played and those still to play, plus the season figure: the average weekly rank of their opponents, where lower means tougher. The section links to the current site's weekly ranks and schedule swap.
- **Where each Manager finishes.** The seed table, read from seed 12 up to seed 1, then Playoffs, Bye, Semis, Final, Title and the league's bottom column (#1 Pick in dynasty, Avoid Loser's Bye in redraft). Probabilities are on the warm brightness scale.
- **Week by week.** Each Manager's points in every regular-season week, shaded from most points (blue) to fewest (red), with a win or loss dot. The weeks still to play show that week's opponent in a dashed cell.
- **Draft and Preseason cards.** "2026 Draft" and "2026 Preseason Grades" link to the current site's tabs for that season.
- **States** (R5-SeasonStates):
  - **Before the draft:** last season's final table until the new season exists, with the Draft card leading;
  - **After the draft, before week 1:** empty records ordered by Preseason Grade, with no Form and no "Played" bars; Preseason to now shows only the preseason dots;
  - **Early season:** Form shows the weeks that exist;
  - **Seeds locked:** after the last regular week, each row shows a lock mark beside its seed, and Next 3 becomes the first playoff opponent;
  - **Playoffs:** a bracket band under the standings (the Week page's bracket), and the Forecast columns become Semis, Final and Title;
  - **Season complete:** standings show final places, with the champion's row in gold and the runner-up's in silver. The Forecast sections give way to a season summary: the champion card, the final bracket and the season's records;
  - **Past seasons:** the same layout from stored records. Seasons with no weekly Forecasts (2022 to 2025) hide Preseason to now, the seed table and the Forecast columns rather than showing them empty;
  - **Former Managers:** grey colour, and no link until History exists.
- **Final brackets for every season (new export).** `schedule.json` gains each finished season's playoff bracket: rounds, seeds, scores, winners and places, read from the stored brackets and matchups. The page draws it with the Week page's bracket code.
- **Phone (PH-Season S2):** one column in board order, with nothing scrolling sideways:
  - standings show rank, record, Form and Playoffs, and a tap opens the rest of the row;
  - the seed table becomes a 12-cell heat strip beside Playoffs and Title;
  - week by week becomes a 14-cell heat row;
  - a tap on a cell shows its number.

## Capabilities

### New Capabilities
- `season-page`: the Season tab at `/next/`: the season switch, standings, Preseason to now, Strength of Schedule, the seed table, week by week, the Draft and Preseason cards, its states through the year and for past seasons, and the phone layout (new requirement 1.6 and its children).

### Modified Capabilities
- `strength-of-schedule`: new requirement 4.10.5, each finished season's playoff bracket in `schedule.json`.
- `playoff-odds-simulation`: new requirement 1.1.9.5, each team's share of runs winning the losers bracket (the toilet bowl champion in a toilet-bowl league).
- `league-records`: new requirement 4.8.7, each season's best entry in every weekly record and Player best game.
- `week-page`: new requirements 2.12.6.1.4 to 2.12.6.1.6. The shared bracket shows meaningful games only, puts seed 1's bye on top and seed 2's at the bottom, and marks the 3rd place and toilet bowl winners. The Week page gets the same.

### Requirements This Redesign Replaces (recorded, not changed here)
The old site keeps its pages while it is live. On `/next/` this change departs from:
- the old **Forecast table and chart** (league-odds-site 1.3 and 1.4): replaced by the Season standings and the seed table. The Forecast line chart has no place on the new boards;
- the old **Strength of Schedule tab** (strength-of-schedule-page 4.9.6): summarised on Season, with the full tab still reached on the old site.

## Impact

- **Backend:** `src/ffapp/schedule_strength.py` gains `season_bracket()`, a per-season `playoffs` block built from the stored `brackets.json` and the playoff matchups. It reuses `league_records.bracket_kinds` where that helps.
- **New site files:**
  - `site/next/season.js`: loads and draws Season;
  - `site/next/season-tables.js`: standings, seed table and week by week, desktop and phone;
  - `site/next/season-text.js`: copy;
  - `site/next/season.css`.
- **Changed site files:**
  - `site/next/season.html`: the placeholder is replaced;
  - `site/next/movement.js`: reused as is, with an extra column for the grade;
  - `site/next/week-bracket.js`: drawn from the export for past seasons; any changes stay compatible with the Week page.
- **Tests:**
  - `tests/test_schedule_strength.py` (bracket block);
  - new `tests/layout/season_states.py` and `tests/layout/test_next_season.py`;
  - Season views and controls in `tests/layout/controls.py`;
  - copy IDs NX-296 and on.
- **Docs:**
  - `docs/next-site.md`: a Season section and a diagram redraw;
  - `docs/strength-of-schedule.md`: the bracket block and a diagram redraw.

  No calculation changes, so `Calculations.txt` is unchanged.
- **Unchanged:** the old site, the refresh schedule and the stored data.
- **Context budget:**
  - files read: about 50k tokens (`schedule_strength.py`, `league_records.py` around brackets, `home.js` and `movement.js`, `week-bracket.js`, `week-recap.js` around the season table, the R5 boards, `controls.py` around the next views);
  - files written: about 45k.
