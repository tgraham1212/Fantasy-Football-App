# Proposal

## Why

Home at `/next/` is still a placeholder. The agreed boards make it the page for "what is happening now":
- **R3-Home:** live games, the live movement chart, a record watch, storylines and a link to the last recap;
- **F-StatesHomeManager (Home column):** how Home changes through the week and the season;
- **PH-Home, option H1:** the same board in one column on a phone.

The Week page and the recap engine are built, so Home can reuse their data and pieces.

The owner decided (2026-11-29):
- **game cards:** as drawn on R3-Home, not the Week tab's cards;
- **what each game is worth:** built in this change, as a new calculation;
- **phone:** option H1;
- **record watch:** the same records as the recap awards;
- **Live:** driven by ESPN's NFL game states everywhere on `/next/`, off after 10 minutes without fresh data. The old site stays as it is;
- **between game days:** storylines look ahead to the games with the most at stake and the bubble teams' next games;
- **playoffs:** the movement chart switches to the Title Forecast.

## What Changes

- **Two layouts through the week.** Home follows the current week:
  - **Before kickoff** (from the moment the last week closes, usually late Monday, until the first game of the new week): last week's recap card leads, then next week's matchups, how the Playoff Forecast moved last week, and two look-ahead storylines.
  - **Week under way** (from the first kickoff until the week closes, including Friday, Saturday and the gaps between slates): the game board from R3-Home.
- **The game board** (R3-Home):
  - **Left:** the week's games as cards in two columns, closest first. Each card shows both Managers with a colour tick and score, the win bar, "57% tg1212" and the biggest swing. It links to that game on the Week tab.
  - **Right:** "Playoff Forecast, live": the movement chart from the start of the week to now. Before kickoff, it shows last week's move instead.
  - **The record watch:** one band per record being chased live, most notable first, up to 3. It watches the same records as the recap awards: the best Player game, the highest team score, and each position's best game (lineup slots, not flex). Gold marks a league record and silver a season best (from week 4). Each band says where the game ranks in league history, with a bar toward the league record.
  - **This week's storylines:** "the bubble teams are playing for their season" (Managers whose Playoff Forecast started the week between 15% and 85%, with their live game), and the Players who have moved their games the most (win probability added).
  - **Last week's recap:** the lead headline, a "Plus…" line from the rest of the recap, and a link to that week on the Week tab.
- **Matchup cards before kickoff:** each side's Forecast win chance and what the game is worth: "Playoffs 86% with a win, 58% with a loss". The line is left out when both figures round the same, for example once a Manager has clinched or is out.
- **What each game is worth (new calculation).** For each team's next regular-season game, the Playoff Forecast in the simulation runs where it wins against the runs where it loses. These come from the existing 10,000 runs, so nothing is re-run. Stored with each Forecast and exported per team. Documented in `Calculations.txt` (new section 30).
- **Live from the NFL scoreboard, on all of `/next/`.**
  - Live shows while the last refresh saw an ESPN NFL game in progress.
  - When that refresh is more than 10 minutes old, the badge shows "Updated 3:42 PM" instead.
  - This applies to the Home title, the timeline chip and the Week page title.
  - Each current week file carries the scoreboard it was built with (game, kickoff, state, time read).
- **The other Home states** (F-StatesHomeManager):
  - **Preseason:** before week 1 kicks off, each Manager's preseason grade and Playoff Forecast take the games' place, with a link to this season's draft on the Season tab. The movement chart shows only the preseason dots.
  - **Playoffs:** games are grouped by bracket round, as on the Week tab. The movement chart shows the remaining Managers' Title Forecast, with Final and Semis beside it; eliminated Managers drop out.
  - **Off-season:** after the final, the champion card leads, then the final week's recap card and the season's league records.
  - **Out of date:** the Live rule above, with the time of the last update.
- **Phone (PH-Home H1):** one column in board order: games, movement chart, record watch, storylines, last recap. Before kickoff: recap, matchups, movement chart, storylines.

## Capabilities

### New Capabilities
- `home-page`: the Home tab at `/next/`: its layouts through the week and the season, game and matchup cards, the movement chart, the record watch, storylines, the last-recap card and the phone layout (new requirement 2.14 and its children).

### Modified Capabilities
- `playoff-odds-simulation`: new requirement 1.1.9.4 (what each game is worth) and 1.1.9.4.1 (too few runs on one side).
- `next-site`:
  - new requirements 9.9.9 (Live from the NFL scoreboard), 9.9.9.1 (stale data) and 9.9.9.2 (scoreboard in the current week file);
  - 9.9.7 (season timeline) changes its Live mark to follow 9.9.9.
- `week-page`: 2.12.4.1 (Live badge) changes from "a Player is playing" to the 9.9.9 rule.

### Requirements This Redesign Replaces (recorded, not changed here)
The old site keeps its pages while it is live. This change departs from:
- the old **Forecasts landing page as the site's front page** (the league-odds-site requirements): replaced by Home on `/next/`;
- the old site's **"Live updates on" note**: it stays on the old site, but `/next/` uses the 9.9.9 rule.

## Impact

- **Backend:**
  - `src/ffapp/simulate.py`: new `game_stakes()`;
  - `src/ffapp/odds.py`: stores the stakes with each team;
  - `src/ffapp/export.py`: passes them through, unchanged in shape otherwise;
  - `src/ffapp/games_export.py`: adds the `nfl` block to the current week file.
- **New site files:**
  - `site/next/home.js`: loads and draws Home;
  - `site/next/home-text.js`: storyline, watch and card text;
  - `site/next/home-watch.js`: the live record watch rules;
  - `site/next/home.css`;
  - `site/next/movement.js`: the movement chart, moved out of `week-recap.js` so Home, Week and later Season share it.
- **Changed site files:**
  - `site/next/index.html`: Home's slots replace the placeholder;
  - `site/next/timeline.js`: the shared `liveState()` and the timeline Live chip;
  - `site/next/week.js`: the Live badge;
  - `site/next/week-recap.js`: imports the shared movement chart.
- **Tests:**
  - `tests/test_simulate.py::test_game_stakes`;
  - `tests/test_games_export.py` (the `nfl` block);
  - new `tests/layout/test_next_home.py`;
  - changes to `tests/layout/test_next_shell.py` and `tests/layout/test_next_week.py` for the Live rule;
  - Home views and controls in `tests/layout/controls.py`;
  - copy IDs NX-212 and on.
- **Docs:**
  - `docs/next-site.md`: a Home section, the Live rule, with a diagram redraw;
  - `docs/simulation.md`: game stakes, with a diagram redraw;
  - `Calculations.txt` section 30.
- **Unchanged:** the old site and the hot run's schedule. The data folder gains only the stakes inside the stored Forecasts.
- **Context budget:**
  - files read: about 55k tokens (`simulate.py` and `odds.py` around the summary, `games_export.py` around the week payload, `week.js`, `week-recap.js`, `timeline.js`, `recap-text.js`, `records.json` keys, the R3-Home and PH-Home boards, `controls.py` around the next views);
  - files written: about 45k.
