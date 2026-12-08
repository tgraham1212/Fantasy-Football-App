# Proposal

## Why

The Managers tab at `/next/` is a placeholder that points to the current site. It is the last of the six tabs to be built. The owner chose its design in Rounds 6 and 7 of the redesign (a "club page" for each Manager, with six tabs) and split the work in three on 2026-12-08. This change is the first: the way in, the page's shell and its first two tabs.

Owner decisions (2026-12-08, board R14-Managers on canvas page Round 12):
- **Three changes.** This one holds the landing view, the club page shell, Overview and Head to Head. Players and Records follow in next-managers-b; Trades, Drafts and the Manager awards in next-managers-c.
- **Landing view:** a wall of Manager cards in standings order, former Managers below in grey.
- **Colour:** a band and accents on the normal dark page, as on the Player profile. The tinted page of boards R7 is dropped.
- **Former Managers** get a full club page in grey, in place of the small card on History.
- **Manager names link to the club page** on every `/next/` page, by the rule Player names follow.
- **Head to Head needs 5 games** before a pairing can be the rival, the favourite opponent or the toughest opponent.
- **The four later tabs are greyed out** until they are built.
- **Club tiers counted by seasons (2026-12-08).** Legend: jersey retirement, three elite seasons over a real stay. Icon: a long stay as a good Player, or two great seasons. Favorite: a long stay around average, or a Player on the way up. An elite season is the top third of the starting spots at the position. Dynasty goes from 29, 49 and 73 Legends, Icons and Favorites to 14, 30 and 34; redraft from 26, 57 and 112 to 9, 12 and 38. The club score stays as a number.
- **Wireframe review (2026-12-08, board R15-ClubPage):** Club Legends keeps club WAR; the roster stays one long list, with each lineup slot in its position's colour and FLEX in three; titles and toilet bowls are medals between the name and the record in place of a Titles figure, the Champion medal being the Players' and a new one drawn for the toilet bowl (the owner picked drawing A, the bowl); injured reserve and taxi slots tinted red and amber; and the club tiers rebuilt to the owner's philosophy (below).

What the records show (2026-12-08):
- 28 club pages: 12 current and 4 former Managers in dynasty, 12 current in redraft.
- Every element of boards R7-Overview and R7-H2H is already in files the build writes (`managers.json`, the league file, `roster-war.json`, the Players hub file). No new download and no new export file.
- Pairs of Managers have met 1 to 12 times in dynasty (median 4; 35 of 108 pairs fewer than 3 times) and 6 to 12 times in redraft.
- Head-to-head records mirror in every pair, and league wins equal league losses (408 in dynasty, 492 in redraft).

## What Changes

- **`/next/managers.html` stops being a placeholder.**
- **The wall:** one card for each current Manager in standings order, with the Manager's colour, name, Team Name, place, record, Playoff Forecast, ELO, last five results and all-time record. Former Managers follow in grey with their seasons and record. On a phone the wall is a list.
- **The club page** (`managers.html?manager=<id>`): a top bar with a colour band, the name, Team Name and first season, a medal for each title and each toilet bowl, the all-time record, playoff appearances, ELO and rival; a picker to move to another Manager; six tabs, of which Overview and Head to Head open and four are greyed out.
- **Overview tab:** the whole roster (starters, bench, injured reserve, taxi) with slot, position rank, season WAR and points per game; This Season with the Playoff Forecast by week, the last result and the next game; Every Season as a bar a season; Club Legends by tier, with the Player nearest the next tier.
- **Head to Head tab:** a row for every Manager ever met, with record, playoff record, points difference on a bar and the last meeting; cards for the rival, the favourite opponent, the toughest opponent and the most played. Pairings with fewer than 5 games are marked a small sample and cannot take those titles.
- **Former Managers:** a grey club page with no roster and no This Season, and a summary of their time in the league. `history.html?manager=<id>` opens the club page, so links saved from the History card keep working. The History card is removed.
- **Manager names link** to the club page on Home, Week, Season, Players and History at 700 px and wider; on phones they stay plain text.
- **The rival rule moves from 4 games to 5** (manager-history 4.5.7.1), so the club page and the current site's Rival tile agree.
- **Checks:** head-to-head records mirror and league wins equal losses, tested in the build; the club page's text fit measured at every standard width with the longest stored names.

Not in this change: the Players, Records, Trades and Drafts tabs; the Manager awards; the Players who scored most against a Manager; any change to the current site's Managers page beyond the rival rule.

## Capabilities

### New Capabilities
- `manager-club-page`: the Managers tab at `/next/managers.html`: the wall, the club page's top bar and tabs, the Overview and Head to Head tabs, the former Manager page, the phone layout and the text fit (4.16 and below).

### Modified Capabilities
- `next-site`: new 9.9.11 and 9.9.11.1 (Manager names link to the club page).
- `history-page`: 4.14.5 changes and is renamed (the former Manager address opens the club page; the card goes).
- `season-page`: 1.6.14 changes (a former Manager's name links to the club page).
- `manager-history`: 4.5.7.1 changes (the nemesis needs 5 games, not 4).
- `roster-war`: 3.3.9.6.1 and 3.3.9.6.2 change and 3.3.9.6.1.2 to 3.3.9.6.1.8 are new: the tiers are counted by seasons (counted, solid, elite and great seasons; a rule for each tier; one step from a tier) in place of club score cutoffs.

## Impact

- **Site (new):** `site/next/managers.js`, `managers-wall.js`, `managers-overview.js`, `managers-h2h.js`, `managers-text.js`, `managers.css`; `medals.js` gains the Toilet Bowl medal.
- **Site (changed):** `site/next/managers.html`; `names.js` (the Manager link form); every `/next/` file that draws a Manager's name passes the Manager's id (about 20 files; listed by a script in the tasks); `history-overview.js` and `history.js` (the former Manager card removed, the address forwarded); `season.js`.
- **Build:** `src/ffapp/managers.py` (the nemesis needs 5 games); `src/ffapp/roster_war.py` (the tiers counted by seasons) and `src/ffapp/export.py` (the tiers are set after the awards are worked out, since they read them); this also changes the Club standing the Player profile shows. No new export file. The club page reads four files that exist: `managers.json`, the league file, `roster-war.json` and the Players hub file of the current season.
- **Tests:** new `tests/layout/test_next_managers.py`, `tests/layout/test_next_manager_links.py`, `tests/layout/managers_states.py`; `tests/layout/controls.py`; `tests/test_managers.py` (mirror and sum checks, the 5-game rule); `tests/layout/test_next_history.py` and `test_next_season.py` (the former Manager link); shard weights re-measured.
- **Documents:** new `docs/manager-club-page.md` with `tools/manager_club_page_diagram.py`; `docs/next-site.md`; `Calculations.txt` section 19 (the rival rule; the head-to-head titles); the glossary (Club page, Wall); `site-copy.txt` regenerated; the dated reviews of four specs.
- **Outside requests:** Manager logos and avatars load from Sleeper's image server in the visitor's browser, as they do on the current site. A missing image falls back to initials.
