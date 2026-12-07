# Design

## Context

The Players hub lists every Player; this change gives each one a page. Boards R11-PlayerProfile (1440 px) and PH-Players (390 px) are the end point, as they were for the hub. The owner set the scope on 2026-12-07: the Profile and Game Log tabs, In a Sentence, and Player names linked on every `/next/` page.

The boards were drawn by `gen_r11b_profile.py` from real files for one Player, a running back. This design turns that one drawing into rules that hold for 2,259 Players: quarterbacks, kickers, defences, rookies with two games, free agents, and Players who left the NFL.

**Where every board element comes from** (traced 2026-12-07; nothing needs a new download):

| Board element | Stored source | Limit |
|---|---|---|
| Name, position, NFL team, games, points, WAR, weekly points | `data/war/<league>/<season>.json` | League seasons (dynasty 2022 on, redraft 2021 on) |
| Birth date, college, height, weight, experience | `data/players/bios.json` | Defences have none |
| Manager, WAR on each roster, titles, club standing | `roster-war.json` (build) | None |
| How acquired, draft grade | `draft.json` (build), the Managers export's moves | Undrafted pickups have no grade |
| Awards and All-Fantasy places | `awards.json` (build) | 2021 on |
| MVP score, spread, season WPA | the hub files (next-players-a) | WPA from 2026 |
| NFL stat lines, opponent, snaps | `data/stats/<season>/week_NN.json` | 2021 on; same keys in every season |
| Out, IR, PUP by week | `data/injury-reports/<season>.json` | 2021 on |
| Questionable, current status | `data/injuries/2026/week_NN.json` | From Week 11 of 2026 |
| Lineup slot, bench, IR or taxi slot by week | the week files (build) | 2026 on |
| Started or bench by week | stored matchups (`data/leagues/.../matchups`) | Every league season |
| Depth chart role | `data/players/2026/week_NN.json` | Current week only |
| Photo, team logo | Sleeper's image server, by Player id or team | Loaded by the visitor's browser |

## Goals / Non-Goals

**Goals**
- One page, one file a Player, no per-Player code.
- Every number on a profile agrees with the same number on the hub.
- The page states what it does not know (a dash, a line of text) and never shows an empty card.
- Text fit measured as on the hub.
- Names link everywhere through one function.

**Non-Goals**
- League Journey, Against Managers, Compare (next-players-c). Their tabs are drawn greyed out (3.9.13; owner decision 2026-12-07).
- The "Relative to" picker on the Fantasy Ratings card (decision 3; the owner agreed 2026-12-07).
- Injury kind (knee, ankle): not stored.
- Changes to how WAR, WPA, awards or draft grades are worked out.

## Decisions

### 1. One Page, the Player in the Address

`/next/player.html?league=&id=&tab=&season=&weeks=`. The Players tab stays lit in the shell. `weeks` is the Game Log's filter (`all`, `regular` or `playoffs`).

The tab row holds five tabs. Profile and Game Log are links. League Journey, Against Managers and Compare are plain text with `aria-disabled="true"`, drawn in the muted text colour, which still meets 4.5:1 on the card; they take no focus and are not in the tab order. `season` defaults to the latest season in his file, and it drives Fantasy Ratings, Summary, Percentile Rankings and the Game Log together; Status and Health and the Stats card's Seasons view always show every season.

*Alternative:* a panel that opens over the hub. Rejected: a profile needs its own address to be linked from five pages.

### 2. One File a Player, Worked Out at Build Time

`src/ffapp/player_profile.py` writes `site/data/<league>/players/p/<id>.json` and `players/names.json`. The file holds finished numbers: each rating with its value, percentile and pool size; each NFL number likewise; the health states; the season and game lines; honours; the sentence facts.

The page then needs no pool data and no arithmetic beyond formatting. A rough size from the stored fields is 6 to 10 kB a file before compression (about 15 to 20 MB over both leagues; `site/data` is 23 MB today). Task 1.9 measures it; if the total passes 25 MB, the game lines move to a second file loaded when the Game Log opens.

*Alternative:* the page reads the hub file, WAR files and week files and works the numbers out. Rejected: about 30 requests and the pool logic written twice.

### 3. Ratings: One Pool, No "Relative to" Picker

The pool for a rating is every Player at his position with 6 or more weeks played in that season. The board shows a "Relative to: Rostered" picker; it is left out. One pool keeps a percentile meaning one thing across the site, and a second pool doubles the stored numbers. The owner agreed to this departure from the board (2026-12-07).

Measures (formulas go to `Calculations.txt` section 34):
- **Points per game:** as on the hub.
- **Floor / Ceiling:** the 20th and 80th percentiles of his weekly points in weeks played ("he beats his floor four weeks in five").
- **Consistency:** spread divided by points per game; smaller is better, so it is ranked in reverse. Raw spread would mark every high scorer as inconsistent (the hub's finding, 3.8.7.2).
- **WAR, WPA:** from the hub file. WPA row absent before 2026.
- **Weeks played:** count, shown as "11 of 12".

Tiers by percentile: Elite 90, Strong 70, Average 40, Weak 15, Poor below. The tier is written as a word and coloured from the better/worse tokens (9.9.4).

### 4. Percentile Rankings: A List for Each Position

Only stat keys present in every stored season (checked against 2021 and 2026 files):

| Position | Numbers |
|---|---|
| QB | Pass attempts a game, completion %, passing yards a game, yards per attempt, passing touchdowns, interceptions (fewer is better), rushing yards a game, sacks taken (fewer is better) |
| RB | Carries a game, rushing yards a game, yards per carry, targets a game, receiving yards a game, red zone carries a game, touchdowns, fumbles (fewer is better), snap share |
| WR, TE | Targets a game, receptions a game, receiving yards a game, yards per reception, yards per target, air yards a game, red zone targets a game, touchdowns, snap share |
| K | Field goals made a game, field goal %, made from 40 or more, made from 50 or more, extra points a game |
| DEF | Sacks a game, interceptions, fumbles recovered, touchdowns, yards allowed a game (fewer is better), three-and-outs a game |

Pool: Players at the position with 6 or more games that season. A rate with a small base (yards per carry on 3 carries) is left as a dash below a floor set in the calculation section (20 carries, 15 targets, 50 pass attempts, 5 field goal tries).

### 5. Health: Five States a Week

For each week up to the last scored week: `play` (a stat line with a game played), `q` (played while listed Questionable), `out` (reported Out and no game), `ir` (IR, PUP, NFI and no game), none (bye or nothing on record). Games missed = `out` + `ir`. The grid is HTML squares in a 17-column grid, each with its state as text for screen readers; a readout line under the grid names the hovered or tapped square, as the hub's charts do. Rows take keyboard focus one season at a time (the Positions pattern), so no square is a sub-48 px control.

"Weeks listed Questionable" carries its start in the label ("since Week 11, 2026").

### 6. Stats Card and Game Log

Stat columns by position: RB (Car, Rush Yd, Rush TD, Tgt, Rec, Rec Yd, Rec TD), WR and TE (Tgt, Rec, Rec Yd, Rec TD, Car, Rush Yd), QB (Cmp, Att, Pass Yd, Pass TD, Int, Car, Rush Yd, Rush TD), K (FGM, FGA, Long, XPM), DEF (Sack, Int, Fum Rec, TD, Pts Allowed).

- **Seasons view:** one row a season and Manager from `roster-war.json` (WAR on that roster) and the Managers export (games, starts), plus a "Free agent" row for the games he played on no roster (owner decision 2026-12-07: every week he played is shown). `roster-war.json` already splits each season's WAR into each roster's share and `free_agent`; the row's games are the season's games less the games on rosters. The rows of a season add up to his season totals, which is checked in task 1.9.
- **Games view:** the last three games.
- **Game Log tab:** every scored week of the picked season. Slot shows the lineup slot from 2026; "Started" or "Bench" from the stored matchups before that; "Free agent" when on no roster. A filter switches between All Weeks, Regular Season and Playoffs (3.9.9.2; owner decision 2026-12-07). Playoff weeks are the league's own: from `playoff_week_start` in the stored league settings to the last scored week, so each game line carries a playoff mark from the build. The board's "Playoffs" segment on the Stats card is left out, as the owner agreed.

Tables are real `<table>` elements at 700 px and wider; rows are two-line lists on a phone with the stat line opened by a tap (3.9.8.2), the hub's standings pattern.

### 7. In a Sentence: Facts From the Build, Words on the Page

The build writes up to two facts a season, the first two that apply in this order:

1. Leads all Players in WAR.
2. Leads his position in WAR.
3. Won an award this season (the award named).
4. In the first twelve at his position by WAR ("a starter in a twelve-team league").
5. Rookie season.
6. Missed half or more of his team's games (with the count).
7. Started every game he played for his Manager (with the count).
8. WAR up or down by 1.0 or more on last season.
9. Fewer than 6 weeks played ("too few games to rate").
10. Below replacement level over the season.
11. Fallback: games, points per game and rank at the position.

Each rule has one sentence in `player-text.js` with a copy ID. The fallback means no Player has an empty line. The owner reviews the eleven sentences in `site-copy.txt` before the push.

### 8. Photos and Logos

`https://sleepercdn.com/content/nfl/players/thumb/<id>.jpg` and the team logo path, loaded with `loading="lazy"`, fixed width and height, and an `onerror` swap to an inline SVG silhouette. The image has an empty `alt`: the name is beside it. No request is made by the build, and none carries anything but the Player id.

### 9. Name Links Through `nameHtml`

`nameHtml(name, position, cls, id)` in `site/next/names.js` returns `<a class="nm" href="player.html?league=…&id=…">` when an id is given and the `<span>` it returns today otherwise. `fitNames` already works on `.nm` whatever the element.

- **Inventory first (task 6.1):** a script lists every place a Player's name is written on `/next/`, with whether an id is at hand. Names written with plain `escapeHtml` (Home's swing rows, Season's tables, trade assets) move to `nameHtml`.
- **Cards that are links** (Home and Week game cards): the card's link becomes a stretched link over the card (a positioned `::after` on the card's own anchor) and the names sit above it, so no anchor is nested. Covered by 9.9.10.1.
- **Touch targets:** a name in a list row gets a 48 px tall hit area through padding and a negative margin, so rows keep their height. The whole-site touch target check decides; rows too dense for it on a phone keep the row as the target and link the name only at 700 px and wider. Any such row is listed in `notes.md` for the owner.
- **Chart text** (names written inside SVG) stays plain text; the readout line under a chart links the named Player.

### 10. Edge Cases Named Up Front

| Case | What the page shows |
|---|---|
| Defence | Team logo; dashes for personal details; DEF stat list |
| Kicker | K stat list; no MVP score (the hub's rule) |
| Fewer than 6 weeks played | Values, no bars or tiers, a line saying why (3.9.4.2) |
| Never on a roster | "Free agent"; no Manager rows; Acquired is a dash |
| Two Managers in a season | A Seasons row each (3.9.8.1) |
| No longer in the NFL | Latest NFL team from his last WAR record; health status blank; photo may fall back |
| Season before 2026 | No WPA row, slot reads Started or Bench |
| Id unknown in this league | Message and link (3.9.1.1) |

Each is a state in `tests/layout/player_states.py`.

### 11. Text Fit and Layout

The fit rules of the hub's stylesheet apply unchanged: rows are grids, text tracks can shrink, number tracks are sized from the widest stored value, names shorten then wrap, nothing is clipped. The board sets label columns to fixed pixel widths with `white-space: nowrap` (162 px for "Receiving yards a game"); those become `minmax(0, auto)` tracks that wrap.

Wide layout: the board's two rows of cards (four, then two) at 1280 px; two columns from 700 px. Phone: one column in the order of 3.9.10.

The fit test reuses `tests/layout/textfit.py`. Cases: the stored data for four Players (a running back, a quarterback with injuries, a defence, a Player with three games) and the "longest" state, at seven widths in Chromium and two each in WebKit and Firefox.

### 12. Layout Check Run Time

Shard 1 took 22.1 minutes after next-players-a (limit 20, requirement 9.4.3.2). This change adds about 100 page loads. Task 8.6 reads how the workflow splits tests into shards, rebalances by measured test time (or adds a ninth shard if balance alone is not enough), and records the times after the push.

## Feature Docs

- **New:** `docs/player-profile.md` with `tools/player_profile_diagram.py` (sources, storage, calculations, the profile files, the page), registered in `tests/test_feature_docs.py`.
- **Updated:** `docs/next-site.md` (the Player page; name links; `names.js`), `docs/players-hub.md` (names link to the profile).
- **Calculations:** new section 34, Player Profile Measures (floor, ceiling, consistency, percentiles and pools, tiers, NFL stat list and floors, health states, sentence rule order).

## Risks / Trade-offs

- **2,259 files in every deploy** → measured in task 1.9; fallback is a split file (decision 2). The deploy uploads the site as one bundle, so file count costs little.
- **Name links change five pages at once** → the inventory script and one test that walks every page (9.9.10); existing page tests run unchanged.
- **Stretched-link cards can change tap behaviour** → 9.9.10.1's test taps both the name and the card on Home and Week, on a phone width.
- **Sleeper's image server could change paths** → the placeholder keeps the layout; the page works without images.
- **Sentence wording** is the part most open to taste → words are copy, editable through `site-copy.txt` without a rebuild.
- **Percentiles for kickers and defences** rest on small pools (about 32) → pool size is stored and shown in the "?".

## Open Questions

None. Answered by the owner on 2026-12-07: no "Relative to" picker; the three later tabs are shown greyed out; the shard rebalance is part of this change; free agent weeks get their own Seasons row; the Game Log filters by regular season and playoffs.
