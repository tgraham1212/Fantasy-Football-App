# Proposal

## Why

The Player profile (next-players-b, archived 2026-12-07) shows five tabs and opens two. League Journey, Against Managers and Compare are drawn greyed out (3.9.13). Board R11-PlayerProfile sketches all three. This change builds them, which finishes the profile.

Owner decisions for this change (2026-12-07):
- **Scope:** all three tabs in one change.
- **League Journey** shows drafts, trades, claims, drops and titles, as on the board, and also keeper choices, waiver bid amounts, and awards and honours.
- **Against Managers** ranks Managers by total points scored against them as a starter, as on the board, with context beside the total: starts, points per game, the difference from his usual game, and his team's record in those games. Any column sorts.
- **Compare** sets up to three Players side by side. A quarterback is compared with quarterbacks, a kicker with kickers and a defence with defences; running backs, wide receivers and tight ends are compared with each other.
- **Review of the proposal (2026-12-07):** Compare's bars measure the picked Players against each other, not against the position; each Player has a season picker that opens on the current season; the profile's Player sits in the middle with a search in the slot on each side; Against Managers counts Meaningful Games (4.8.1), as the league records do; no week-by-week chart.
- **Review of the wireframes (2026-12-07, board R13-ProfileTabs):** League Journey and Against Managers approved as drawn. Compare is laid out after the Baseball Savant comparison tool: a column a Player under his picture, the measures in groups, and in each cell a bar with the value in a bubble at its end. The bubble's place and colour are the Player's percentile that season against the qualified Players at his position, which replaces the earlier decision to measure the bars against the picked Players. A Player can be set beside himself in another season. Three columns stay.

The raw records were probed before this proposal (numbers in `design.md`). Nothing needs a new download. Three facts from the probe shape the design:
- A Player starts against any one Manager 1 to 7 times, so a per-game figure against one Manager rests on a small sample and is labelled as one.
- Stored transactions and draft picks explain 92% (dynasty) and 94% (redraft) of the roster changes seen in the weekly rosters. The rest are known kinds: the dynasty league's 2022 opening rosters (its startup draft is not stored), redraft rosters emptied before each new draft, and a few off-season changes. The journey says so in words instead of leaving a gap.
- The busiest journeys belong to defences (42 events for one in redraft), so the list is grouped by season.

## What Changes

- **The three greyed-out tabs open.** The tab row reads Profile, Game Log, League Journey, Against Managers, Compare, all links. Requirement 3.9.13 (Tabs to come) is removed.
- **League Journey tab:** every event of the Player in the shown league, oldest first, under a heading for each season:
  - the trade of the pick that later drafted him, his draft pick with its grade, and each season a Manager kept him (redraft);
  - each waiver claim with the winning bid and how many other Managers bid, each free agent pickup, each drop, each trade with both Managers;
  - each award and All-League place with its medal, and each title;
  - a plain line where the weekly rosters show a change that no stored record explains ("On the opening roster", "Left before the 2024 season: no record of the move is stored");
  - a trade opens that trade on the History page, a draft pick opens that draft, a title opens that season.
- **Against Managers tab:** one row for each Manager he started against in a Meaningful Game, over every season: starts, points, a bar for the points, points per game, the difference from his usual game, and his team's wins and losses in those games. Rows sort by any column. A row opens to list the games behind it. Rows with fewer than 3 starts mark their per-game figures as a small sample.
- **Compare tab:** three slots. The Player is in the middle; the slot on each side holds a search limited to the Players he can be compared with. Each Player has a season picker that opens on the current season. Rows: the Fantasy Ratings measures, season points and position rank, and the stat columns the compared positions share. Each cell is a bar with the value in a bubble at its end; the bar's length and colour are his percentile at his position that season, and the best value in a row is bold. The search also offers the Player himself, for another season. The picked Players and seasons are kept in the address.
- **Build:** each Player's profile file gains his journey events, his record against each Manager, and percentiles for season points, position rank and the stat totals (the rating measures have them already). Compare reads the profile files of the picked Players; it needs no new file.
- **Reconciliation, checked by tests over every Player:** each stretch on a roster in the weekly rosters begins with a journey event; the points against all Managers add up to his points in the same started games in the Game Log; a Compare value equals the same value on that Player's own Profile tab.
- **Text fit:** the three tabs join the measured text fit test (3.9.12) with the longest stored values.
- **Layout check run time:** about 35 new layout tests; the shard weights are measured again afterwards (9.4.3.2).

Not in this change: a week-by-week chart on Compare; comparing careers instead of seasons; Manager club pages (next-managers); the old site's pages.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `player-profile`: 3.9 and 3.9.1 change (five open tabs, the new address keys); 3.9.13 is removed; new requirements for the League Journey tab (3.9.14 and below), the Against Managers tab (3.9.15 and below), the Compare tab (3.9.16 and below), the three tabs on a phone (3.9.10.1 to 3.9.10.3) and the build's new records (3.9.11.9, 3.9.11.10 and below).

## Impact

- **Build:** new `src/ffapp/player_journey.py` (events and the record against Managers, from the stored transactions, draft picks, brackets and weekly lineups); `src/ffapp/player_profile.py` adds both to each file; `src/ffapp/export.py` passes the trades export. Profile files grow by an estimated 1 to 3 kB each; the total is measured in the tasks against the 25 MB line set in next-players-b.
- **Site:** new `site/next/player-journey.js`, `player-against.js`, `player-compare.js`; changes to `player.js` (tabs, address), `player-text.js` (copy IDs from NX-1112), `player.css`.
- **Tests:** new `tests/test_player_journey.py` and `tests/layout/test_next_player_tabs.py`; `tests/layout/player_states.py`, `tests/layout/controls.py`, `tests/test_export.py` and `tests/layout/weights.json` updated; `test_tabs_to_come` is removed with its requirement.
- **Documents:** `docs/player-profile.md` and its diagram; a new section 35 in `Calculations.txt` (the difference from his usual game; the journey's event rules); `openspec/glossary.md` (Journey, Stint); `site-copy.txt` regenerated; the dated review of `player-profile` redone; the roadmap page.
- **Outside requests:** none new.
