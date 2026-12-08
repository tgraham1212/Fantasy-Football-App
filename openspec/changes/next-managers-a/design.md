# Design

## Context

`/next/managers.html` is a placeholder. The current site has a Managers page (manager-pages 4.4) fed by `site/data/<league>/managers.json`, which the build already writes with everything the first two club page tabs need.

**Where every board element comes from** (traced 2026-12-08; nothing needs a new download or a new export file):

| Element | Stored source |
|---|---|
| Wall card: place, record, Playoff Forecast, colour, Team Name | the league file (`<league>.json`, `teams`) |
| Wall card: ELO, last five results, all-time record; former Managers' seasons | `managers.json` (`rating`, `form`, `all_time`, `first`, `last`, `current`) |
| Top bar: playoff appearances, titles, rival | `managers.json` (`history.honours`, `banners`, `rival`) |
| Roster: slot, Player, NFL team, status, points per game | `managers.json` (`roster`) |
| Roster: season WAR and position rank | the Players hub file of the current season (`players/<season>.json`, 140 kB) |
| This Season: record, place, points, last result, next game | `managers.json` (`tiles`) |
| This Season: Playoff Forecast by week | the league file (`history.teams[roster].playoffs`) |
| Every Season: final places, playoff seasons | `managers.json` (`history.finishes`, `history.honours.playoffs`) |
| Club Legends: tier, club WAR, seasons, club score, cutoffs | `roster-war.json` (`managers[id].players`, `tiers`) |
| Head to Head: record, playoff record, points for and against, last meeting | `managers.json` (`head_to_head`) |
| Next meeting with the rival | the league file's remaining schedule, as the Season page reads it |
| Former Manager summary | `records.json` (the fields the History card reads today) |

**Sample sizes** (2026-12-08): dynasty pairs have met 1 to 12 times (median 4; 35 of 108 pairs fewer than 3 times, 60 fewer than 5); redraft pairs 6 to 12 times. Head-to-head records mirror in all 174 pairs; league wins equal losses (408 and 492).

**What the 5-game rule changes today:** four of the twelve dynasty Managers get a different rival (Matt, CheefWiggum, zagaplooza and Z28kid86, each of whose rival today rests on 4 games). Redraft rivals are set in the configuration and do not change.

## Goals / Non-Goals

**Goals**
- One page for 28 Managers, drawn from files that exist.
- A way in from every page: the wall, and Manager names as links.
- Small samples labelled, and titles that need 5 games.
- The same fit, accessibility and three-browser checks as the Player profile.

**Non-Goals**
- The Players, Records, Trades and Drafts tabs, the Manager awards and the Players who scored most against a Manager (next-managers-b and -c).
- Any new export file or calculation, apart from the rival's game count.
- The tinted page of boards R7 (owner chose the band, 2026-12-08).
- Changes to the current site's Managers page.

## Decisions

### 1. One Page, Two Views

`managers.html?league=&manager=&tab=`. Without `manager=` the wall is drawn; with it, the club page. `tab` is `overview` (left out of the address) or `h2h`. The Managers tab stays lit in the shell for both.

The page loads `managers.json` and the league file for the wall. A club page adds `roster-war.json` and, for a current Manager, the Players hub file of the current season. A former Manager's page adds `records.json`.

*Alternative:* a second page file for the club page. Rejected: the picker moves between the wall and a club page without a reload, and one page keeps one set of loading code.

### 2. The Wall

Cards in a grid of four from 1160 px, three from 900 px, two from 700 px; a list below 700 px (4.16.2.2). Order is the league file's standings order. A card is one link (an `<a>` around the content), so the Manager's name inside it is plain text there. Former Managers are smaller grey cards under the heading Former Managers; the heading and group are left out where a league has none (redraft).

### 3. Top Bar and Colour

As the Player profile's top bar: a card with an 8 px band in the Manager's colour (`--mgr-<slot>`, or `--mgr-former`). The Manager's colour is also used for the open tab's underline, the Playoff Forecast line and the Every Season outline. Titles and toilet bowls are medals between the name and the figures (owner, wireframe review): `medalSvg("champion")` from `medals.js` for a title, and a new `toilet_bowl` coin for a toilet bowl, in a porcelain metal so it is never taken for a title. The owner picked drawing A, the bowl, from three on board R15-ClubPage (2026-12-08). Each medal's accessible name is its season and honour. Text stays in the page's ink colours, so the contrast checks already made for the Manager colours as lines and bands (9.9.5.1) cover it; no new token is needed.

The Manager's logo or avatar loads from Sleeper's image server with the initials as the fallback, as the Player photo does (3.9.2.1).

### 4. Picker in Place of the Chips

The board's row of twelve Manager chips becomes one picker (`selectHtml`, the shared list control), listing current Managers in standings order and then former Managers. It keeps the open tab. A link "All Managers" beside it returns to the wall.

### 5. Overview Cards

- **Roster.** One long list (owner, wireframe review). Each lineup slot is a pill in its position's colour from the `--pos-*` tokens with `--ink-on-light` text; FLEX is split in three (running back, wide receiver, tight end); an injured reserve slot is tinted in the worse hue and a taxi slot in gold (a dark fill with coloured text, so neither reads as a starter), as the current site colours them; bench slots are plain. The two tints are new tokens derived from the worse and gold hues and are added to the contrast test. Rows in the Manager file's order, grouped with a heavier rule between starters, bench, injured reserve and taxi squad. Season WAR is a bar from the centre on a fixed scale of ±1.5 WAR (the board's), blue to the right and red to the left, with the number beside it. Position rank is the Player's rank at his position by WAR in the hub file. A Player with no hub record (no game yet) shows dashes. Player names carry the Player's id, so they link to the profile (9.9.10).
- **This Season.** Four figures, the last five results, the Forecast line (one point a forecast week, the latest labelled), and two link cards: the last result (to that week) and the next game (to the Week page), with the win probability from the league file.
- **Every Season.** A line of final places, 1st at the top (owner review 2026-12-08, in place of bars): a point a season, blue where the season is in the Manager's playoff honours, grey otherwise, a dashed ring in the Manager's colour while in progress, and the Champion or Toilet Bowl medal for a season that won one.
- **Club Legends.** Tiers and club WAR from `roster-war.json`. Defences and kickers are left out, as on the board's decisions list. The line for each Player one elite season from a higher tier (decision 12) was removed at the owner's review, 2026-12-08; the file still holds `next_tier`.

### 6. Head to Head

- **Rows:** from `head_to_head`, ordered by points difference (points for less points against). The bar's full width is the largest absolute difference among the rows.
- **Small sample:** fewer than 5 games (owner). The row stays; its record is muted and marked.
- **Titles:** favourite and toughest by win rate (wins plus half the ties, over games) among opponents with 5 or more games; ties by points difference. Most played is by games, with every tied opponent named. A title with no qualifying opponent shows a dash.
- **Rival:** the Manager file's rival. `managers.py` changes the nemesis's least games from 4 to 5 (4.5.7.1), so both sites agree. A configured rival (redraft) is unchanged.
- **Next meeting:** the first unplayed regular-season week in which the two rosters meet; left out when there is none.

At 700 px and wider the rows are a table. Below 700 px each row shows opponent, record and difference, and opens to the playoff record and the last meeting (4.16.6).

### 7. Former Managers

A former Manager's page has the grey band, the picker and the tabs. Overview shows the summary (4.16.4.4), Every Season and Club Legends. Head to Head works as for anyone.

`history.html?manager=<id>` replaces its own address with `managers.html?manager=<id>` (same league) before drawing. The card's code and styles are removed from `history-overview.js`. Season and History link a former Manager's name to the club page through the shared name link (decision 8), so `formerHref` and `managerHref` go.

### 8. Manager Names as Links

`names.js` already turns a Player's name into a link at 700 px and wider when the element carries `data-player`. It gains the same for `data-manager`:
- a name outside any link becomes `<a class="... mg-link" href="managers.html?league=…&manager=…">`;
- a name inside a card that is a link stays a span that opens the club page on a click or tap (9.9.11.1);
- a name inside a button stays plain.

About 20 files draw a Manager's name, with no shared function today. Task 6.1 lists every place by script before any is changed; each then passes the Manager's id. Names inside sentences (recap lines, news) are not links, as for Players.

### 9. Checks Against Other Records

Added to `tests/test_managers.py` on the stored fixture league:
- every head-to-head record equals its opposite with wins and losses swapped and points for and against swapped;
- league wins equal league losses, and total points for equal total points against.

The same checks are run once on the built data of both leagues and recorded in `notes.md`.

### 10. States, Text Fit and Run Time

`tests/layout/managers_states.py` serves: the stored data; the longest values (a 20-character Manager name, the longest allowed, a 22-character Team Name, the widest numbers); a former Manager; a Manager in a first season; a Manager with no rival; a redraft Manager. `test_managers_text_fit` runs over the wall and both tabs in these states at every standard width, in three browsers.

About 30 new layout tests. The whole layout check is run once with durations and the shard weights rewritten, as after next-players-c.

### 11. Documents

Feature docs affected: new `docs/manager-club-page.md` with `tools/manager_club_page_diagram.py`; `docs/next-site.md` (the Managers tab, Manager name links). `Calculations.txt` section 19 gains the 5-game rule and the head-to-head titles. The glossary gains Club page and Wall.

### 12. Club Tiers Counted by Seasons

Owner decisions 2026-12-08, after three rounds on the real data (script and spreadsheet in the session scratchpad: `club_tiers_explore.py`, `club-tiers-explore-2.csv`; the script becomes the new `tools/club_tiers_analysis.py`).

The philosophy, in the owner's words: a **Legend** is jersey retirement level, top tier at his position for several years with a lot of time on the team, and rare. An **Icon** either spent a long time as a good Player or a short time with great accomplishments. A **Favorite** is the long-time utility Player, average or a little better, maybe with one really good season. Players pass through Favorite and Icon on the way up; one MVP season alone makes a Favorite.

A single club score cannot say this: it cannot tell five average seasons from two great ones. The tiers therefore count seasons (roster-war 3.3.9.6.1.2 to 3.3.9.6.1.7):

| Term | Meaning |
|---|---|
| Counted season | On the roster for at least half of the team's meaningful games |
| Starting spots | The league's lineup slots at the position times its teams, flex left out: 12 quarterbacks, 24 running backs, 24 wide receivers, 12 tight ends in both leagues |
| Solid season | Positive roster WAR and a rank at the position inside the starting spots |
| Elite season | Positive roster WAR and a rank in the top third of the starting spots (top 4 or top 8), or an All-Fantasy place or MVP |
| Great season | Elite, or MVP, First Team or Championship MVP, or a title as a starter |
| Long stay | 4 counted seasons in dynasty, 3 in redraft |

| Tier | Dynasty | Redraft |
|---|---|---|
| Legend | 3 counted and 3 elite seasons | 3 counted and 2 elite seasons |
| Icon | 2 great seasons; or a long stay, 2 solid seasons and 1.5 roster WAR | 2 great seasons; or a long stay, 2 solid seasons and 1.0 roster WAR |
| Favorite | A long stay with WAR above zero; or 2 counted seasons and an elite one; or a season with MVP, First Team or Championship MVP | The same |

| | Dynasty today | Dynasty after | Redraft today | Redraft after |
|---|---|---|---|---|
| Legends | 29 | 14 | 26 | 9 |
| Icons | 49 | 30 | 57 | 12 |
| Favorites | 73 | 34 | 112 | 38 |
| Typical Manager | 2.5, 3, 5.5 | 1, 2, 3 | 2, 4, 9 | 0, 1, 3 |

Points the owner settled: the top third of starting spots, not a flat rank; no flat WAR minimum for a Legend, since that is unfair to tight ends; a long stay above zero WAR is a Favorite and never an Icon by itself; the one-elite-season route to Favorite needs two counted seasons.

**Build order.** The tiers read the awards (All-Fantasy places, MVP, Championship MVP) and each Player's position rank, and the awards export reads the roster WAR. So `roster_war.py` keeps writing WAR, shares, places and the club score, and a second function sets the tiers once the awards and the hub files exist; `export.py` writes `roster-war.json` after that step. The awards export does not read tiers (checked: it reads roster WAR for draft credit only). The file's `tiers` entry, today the three cutoffs, becomes the rule parameters.

**One step away.** A pair that would reach a higher tier with one more elite season is marked with that tier (3.3.9.6.1.8). The club page shows a line for each (4.16.4.3), in place of the board's club score bar.

Defences and kickers keep no tier. The Player profile's Club standing row reads the same tier and follows.

## Risks / Trade-offs

- **Four dynasty rivals change** with the 5-game rule → listed above for the owner; it also changes the current site's Rival tile.
- **Twenty files touched for name links** → the inventory script first, then one page at a time with that page's layout tests rerun unchanged.
- **The hub file is 140 kB for two columns of the roster** → it is cached after the Players tab; a smaller export can follow if the page loads slowly.
- **Greyed tabs for two more changes** → the same pattern as the Player profile; 4.16.3.2 is removed by the changes that build them.
- **Layout shard time** → weights re-measured (decision 10).

## Open Questions

None that block the build. Assumptions for the owner to confirm:
- **A.** The rival rule moves to 5 games on the current site as well, so both sites show the same rival. Four dynasty rivals change.
- **B.** The row of Manager chips becomes one picker.
- **C.** A former Manager's club page replaces the History card; the old address forwards to it.
- **D.** Defences and kickers stay out of Club Legends, as agreed in Round 7.
