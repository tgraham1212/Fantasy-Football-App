# Classic Site Specs

The 11 specs of the classic site's pages, as they stood when the redesign replaced the site on 2026-12-13 (OpenSpec change `next-cutover`). They are no longer part of the requirement tree: the requirements check, the impact tool and the diagrams read `openspec/specs/` only.

| Spec | Pages | Replaced by |
|---|---|---|
| `games-page` | Games tab | `week-page`, `game-card-states` |
| `league-draft-page` | League, Draft | `history-page` (Drafts) |
| `league-odds-site` | Forecasts table and chart, the site frame | `season-page`, `home-page`, `next-site` |
| `league-records-page` | League, Records | `history-page` (Record Book) |
| `league-trades-page` | League, Trades | `history-page` (Trades) |
| `manager-pages` | Managers tab | `manager-club-page` |
| `positional-rankings-page` | Positions tab | `players-page` (Positions) |
| `preseason-page` | League, Preseason | `season-page` (Preseason Grades page) |
| `strength-of-schedule-page` | League, Schedule | `season-page` (Strength of Schedule page) |
| `war-leaderboard-page` | Player WAR tab | `players-page`, `player-profile` |
| `team-news` | Team News stories | dropped |

Of their 324 requirements, 307 were retired and 25 moved to kept specs. Their IDs are listed in `openspec/retired-requirements.md` when retired or renumbered. The table of every requirement and what happened to it is `disposition.csv` in the archived change (`openspec/changes/archive/<date>-next-cutover/`). The code is in `archive/classic-site/` and runs from the git tag `classic-site-final`.
