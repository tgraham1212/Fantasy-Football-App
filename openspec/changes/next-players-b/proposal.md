# Proposal

## Why

The Players hub (next-players-a, archived 2026-12-07) lists every Player, and a Player's name leads nowhere. The owner decided (2026-12-01 and 2026-12-02, boards R11-PlayerProfile on canvas page Round 11 and PH-Players on page Phone) that every Player gets a profile: one framework page drawn from a small data file, laid out after the Out of the Park Baseball profile the owner supplied.

Owner decisions for this change (2026-12-07):
- **Scope:** the Profile tab and the Game Log tab. League Journey, Against Managers and Compare wait for a later change (next-players-c).
- **"In a Sentence"** on the Summary card is built now: a line written from the numbers, as the weekly recap is.
- **Player names become links** to the profile on every `/next/` page: Home, Week, Season, Players and History.
- **Carried from next-players-a:** the boards are the end point, and text must stay inside its card and clear of other text, measured in a browser.

Every element on the board was traced to stored data before this proposal (table in `design.md`). Nothing needs a new download. Two limits come from the data itself: win probability added and lineup slots are stored from 2026, and the Questionable status is stored from Week 11 of 2026.

## What Changes

- **New page** `/next/player.html?id=<Player>`: a top bar and two tabs, Profile and Game Log, for each of the 1,028 dynasty and 1,231 redraft Players with a WAR record.
- **Top bar:** photo (a defence shows its team logo), name, position, NFL team, age, height, weight, season of experience, Manager and Team Name, this week's health status and lineup slot, a medal for each honour, and a Find a Player search.
- **Profile tab, six cards:**
  - *Personal Details:* birth date, college, how and when he was acquired, time on the roster, club standing.
  - *Fantasy Ratings:* points per game, floor, ceiling, consistency, WAR, win probability added and weeks played for a picked season, each with its value, a percentile bar against his position and a tier in words (Elite, Strong, Average, Weak, Poor).
  - *Summary:* season WAR, rank among all Players and at his position, place in the MVP race, career WAR, draft grade, honours, and In a Sentence.
  - *Percentile Rankings:* his NFL numbers a game against his position (carries, yards, targets, snap share and so on, a list for each position).
  - *Status and Health:* current status, games missed, weeks on injured reserve, and one square a week for every season.
  - *Stats:* a row for each season and Manager, a row for games played as a free agent, and his last three games.
- **Game Log tab:** every week of a picked season with opponent, lineup slot, points, the stat line and win probability added; a week he missed says why; a filter shows all weeks, the regular season or the league's playoffs.
- **Tabs to come:** League Journey, Against Managers and Compare are shown greyed out until they are built.
- **New build export:** one file a Player, `site/data/<league>/players/p/<id>.json`, and one name list a league for the search. Ratings, percentiles, health and the sentence are worked out at build time, so the page loads one small file.
- **Player names link to the profile** on every `/next/` page, through the one function that already draws names. A name inside a card that is itself a link opens the profile; the rest of the card opens what it opened before.
- **Text fit, measured:** the profile is added to the text fit test of next-players-a, with the longest stored values and the wider font.
- **Layout check run time:** shard 1 of the deploy check took 22.1 minutes after next-players-a, over the 20 minute limit (9.4.3.2). This change adds tests, so it rebalances the shards and records the new times.

Not in this change: League Journey, Against Managers and Compare (next-players-c); the kind of injury (knee, ankle), which Sleeper gives for current injuries only and is not stored; Manager club pages (next-managers).

## Capabilities

### New Capabilities
- `player-profile`: the Player profile at `/next/player.html`: its top bar, the Profile tab's six cards, the Game Log tab, the build export it reads, the rules for ratings, percentiles, health and In a Sentence, and its text fit.

### Modified Capabilities
- `next-site`: adds the requirement that a Player's name on any `/next/` page links to his profile (9.9.10 and below).

## Impact

- **Site:** new `site/next/player.html`, `player.js`, `player-cards.js`, `player-log.js`, `player-text.js`, `player.css`; `site/next/names.js` gains the link form; every file that draws a Player's name passes his id (`home.js`, `week-game.js`, `week-util.js`, `season-tables.js`, `history-*.js`, `players-*.js`).
- **Build:** new `src/ffapp/player_profile.py`; `src/ffapp/export.py` writes the profile files and adds a `profiles` entry to each league in `site/data/index.json`. About 2,260 new files; their total size is measured in the tasks. No new downloads and no new stored records.
- **Outside requests:** photos and team logos load from Sleeper's image server in the visitor's browser (approved by the owner 2026-12-02). A missing image falls back to a drawn placeholder.
- **Tests:** new `tests/test_player_profile.py`, `tests/layout/test_next_player.py`, `tests/layout/test_next_player_links.py`, `tests/layout/player_states.py`; new views and controls in `tests/layout/controls.py`; `tests/test_export.py` gains the new files; the shard split in the deploy workflow.
- **Documents:** new `docs/player-profile.md` with `tools/player_profile_diagram.py`; `docs/next-site.md` (Player page, name links); `docs/players-hub.md` (names link out); a new section 34 in `Calculations.txt`; `openspec/glossary.md` (Floor, Ceiling, Consistency, Tier); `site-copy.txt` regenerated.
