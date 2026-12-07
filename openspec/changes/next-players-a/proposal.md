# Proposal

## Why

The Players tab at `/next/` is a placeholder that sends visitors back to the current site. The awards built in player-awards (`awards.json`, both leagues, every season) and the Player bios are exported but shown nowhere.

The owner decided (2026-12-01 and 2026-12-02, boards R11-PlayersHub and PH-Players on canvas pages Round 11 and Phone):
- **The Players tab opens on a hub**, the central place for Player data: award races, the All-Fantasy teams, WAR and WPA standings, the value of a roster spot by position rank, points per game against week-to-week spread, top pickups, age curves and the Positions charts.
- **The hub layout on the board is approved "for now"**, with sub-tabs on a phone (Awards, Standings, Charts, Positions).
- **The Trades tab's filter-and-sort list and its "?" header explanations become shared pieces** that the hub's standings reuse (decided 2026-11-30).
- **For this change (2026-12-02): the boards are the end point, and text must not overlap other text and must stay inside its box or card.**

The boards were drawn with sample names of at most 18 characters. The stored data holds Player names of 24 characters ("Marquez Valdes-Scantling"), Team Names of 22 and MVP scores as wide as "10.65". A layout that fits the board can still break on the real data, so fit is written as a requirement and measured in a browser with the longest stored values.

## What Changes

- **Players page** at `/next/players.html` replaces the placeholder: sub-tabs Awards, Standings, Charts and Positions, a season picker, and the league switch the other pages already have.
- **Awards:** a card for each race (Most Valuable Player, Rookie of the Year, Comeback Player, Most Improved, 12th Man), the Playoff Awards, Manager of the Year, and the First Team, Second Team and All-Rookie Team. The season in progress shows the leaders and the lead; a finished season shows the winners.
- **Standings:** every Player of the season in one list with games, points per game, WAR, MVP score, WPA and a week-by-week strip; filters for position, Manager, roster state and name; any column sorts; a WAR or WPA switch.
- **Charts:** What a Roster Spot Is Worth (WAR by rank at each position), Steady or Streaky (points per game against spread), Top Pickups (this season and all time) and Age Curves (from the stored birth dates).
- **Positions:** the current site's Positions charts redrawn in the `/next/` style.
- **New build export** `site/data/<league>/players/<season>.json` and `players/index.json`: per Player weekly points, spread, season WPA and MVP score, plus the pickup lists and the age curves. The page reads one file per season in place of 17 week files.
- **Shared pieces:** the filter-and-sort list and the "?" explanation move out of the Trades tab's files into shared files; the Trades tab keeps its behaviour.
- **Text fit, measured:** a new layout test reads the drawn box of every piece of text on the page and fails when text leaves its card, overlaps other text or is cut off, at 360, 390, 414, 440, 768, 1000 and 1280 px, with the longest stored names and widest numbers put in every slot, and with the wider font the Linux test runner draws.

Not in this change: the Player profile and the links from Player names to it (next-players-b); Pickup, Steal, Bust and Trade of the Year and "Manager killers" (next-managers); the Pick Values page (stays on the current site until cutover).

## Capabilities

### New Capabilities
- `players-page`: the Players hub at `/next/players.html`: its sub-tabs, awards, standings, charts, Positions charts, the build export it reads, and the rule that its text stays inside its card and clear of other text.

### Modified Capabilities

None. The Trades tab's shared pieces move between files with no change to `history-page` requirements; the current site's Positions sub-tab (`positional-rankings-page`) stays as it is until cutover.

## Impact

- **Site:** `site/next/players.html` (rewritten), new `players.js`, `players-awards.js`, `players-standings.js`, `players-charts.js`, `players-positions.js`, `players-text.js`, `players.css`; new shared `list.js` and `help.js`, with `history-trades.js`, `history-trade.js`, `history-drafts.js` and their stylesheets importing from them.
- **Build:** new `src/ffapp/players_hub.py`; `src/ffapp/export.py` writes the hub files and adds a `players` entry to each league in `site/data/index.json`. No new downloads and no new stored records.
- **Tests:** new `tests/test_players_hub.py`, `tests/layout/test_next_players.py`, `tests/layout/players_states.py` and the text fit helper `tests/layout/textfit.py`; new views and controls in `tests/layout/controls.py`; `tests/test_export.py` gains the new files.
- **Documents:** new `docs/players-hub.md` with `tools/players_hub_diagram.py`; a Players section in `docs/next-site.md`; `docs/player-awards.md` (where the awards show); a new section in `Calculations.txt`; `openspec/glossary.md` (Spread, Age curve); `site-copy.txt` regenerated.
- **Layout check run time:** the text fit test adds about 90 page loads; the 20-minute limit on a code-push run (9.4.3.2) still holds across the eight shards and is checked in the tasks.
