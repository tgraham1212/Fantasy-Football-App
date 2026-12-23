# Glossary

The project's terms, its nomenclature rules and the terms requirements may not use. Specs use these words with the meanings below. The requirements standard is in `openspec/config.yaml` and the `project-standards` spec; the requirements check (`tests/test_requirements.py`) reads the Terms and Banned Terms lists from this file.

A term goes here when specs use it with a meaning a new reader could not guess. A term no spec uses any more is removed (the check names it).

## Nomenclature

In everything people read (site text, docs, specs; not code or data identifiers such as `owner_id`):
- **Managers** for league members, never "owners".
- **Team Names** for the names Managers give their teams each season.
- **Players** for NFL players.
- **Forecasts** for anything the simulation produces, never "odds", "chances" or "predictions".
- **Projections** only for Sleeper's Player projections, which are inputs.

Style is APA, with title case for titles and headings.

## Terms

- **Manager:** a member of a league, who sets a team's lineup and makes its moves.
- **Team Name:** the name a Manager gives their team for one season.
- **Manager directory:** the one block in the league configuration that gives a person, by Sleeper user id, the first name the site shows and a fixed colour, for every league.
- **Player:** an NFL player, or a team defence, on a fantasy roster or available as a free agent.
- **Forecast:** a probability or expected value produced by the simulation, such as a team's probability of making the playoffs or of winning a game.
- **Forecast of record:** the game Forecast frozen at kickoff, which the finished game is judged against.
- **Slate Forecast:** the season Forecast saved when a slate of games ends, so each slate's effect can be shown.
- **Projection:** Sleeper's expected stat line for a Player in a week (Rotowire, via Sleeper); an input, never an output.
- **As-of week:** the week after which a season Forecast was made; the as-of-week-11 Forecast uses results through week 11.
- **Slate:** a group of NFL games with the same kickoff time, such as Sunday 1 pm, the two late-afternoon groups, and each night game.
- **FLEX:** a lineup slot that takes a running back, wide receiver or tight end.
- **Replacement level:** the points per week a Player freely available on waivers would score at a position (`Calculations.txt`, section 14).
- **WAR:** wins above replacement, how many wins a Player added over a replacement-level Player.
- **Win probability added (WPA):** how far a Player's scoring moved their team's win probability in a game.
- **Starter pool:** the highest season WARs at a Player's position other than his own, numbering the position's starting slots times the league's teams; the group his MVP score is measured against.
- **MVP score:** a Player's season WAR in standard deviations above the mean of his starter pool (`Calculations.txt`, section 32).
- **Spread:** the population standard deviation of a Player's points in the weeks he played in a season; low is steady, high is streaky (`Calculations.txt`, section 33).
- **Age curve:** points per game by age for a typical Player at one position: the mean change of the same Players from one age to the next, added up, and set to the mean points per game at the age with the most Player seasons (the anchor). Age is taken on 1 September of the season.
- **Floor:** the score a Player beats in four weeks out of five: the 20th percentile of his points in the weeks he played in a season.
- **Ceiling:** the score a Player reaches in one week out of five: the 80th percentile of his points in the weeks he played in a season.
- **Consistency:** a Player's spread divided by his points per game in a season. Smaller is steadier; it compares Players who score at different levels.
- **Club score:** how much a Player meant to one Manager, as one number: roster WAR, plus half a point a full season, plus a bonus for a 1st, 2nd or 3rd place season (`Calculations.txt`, section 31).
- **Counted season:** a season in which a Player was on a Manager's roster for at least half of the team's meaningful games.
- **Solid season:** a counted season with positive roster WAR and a rank at the position inside the league's starting spots.
- **Elite season:** a counted season with positive roster WAR and a rank in the top third of the starting spots at the position (top 4 quarterbacks and tight ends, top 8 running backs and wide receivers), or with an All-Fantasy place or MVP.
- **Great season:** an elite season, or one with MVP, a First Team place or Championship MVP, or a title won as a starter.
- **Legend:** the highest club tier: at least three seasons with a Manager, three of them elite (two in redraft).
- **Icon:** the second club tier: two great seasons with a Manager, or a long stay as a solid Player.
- **Favorite:** the third club tier: a long stay with roster WAR above zero, two seasons with one of them elite, or one season with a major honour.
- **Club page:** a Manager's own page on the Managers tab of `/next/`: a top bar in the Manager's colour and the tabs Overview, Head to Head, Players, Records, Trades and Drafts.
- **Wall:** the Managers tab's landing view: a card for each current Manager in standings order, and former Managers below in grey.
- **Best Lineup on Paper:** the lineup a Manager can start today, as points per game above replacement at each position: the league's lineup slots filled with the roster's highest points-per-game Players, leaving out injured reserve, the taxi squad and Players with fewer than 3 games this season.
- **Report card:** nine measures of a Manager, each ranked among the current Managers, on the club page's Records tab under the heading Against the League.
- **Scored Most Against:** the ten Players with the most points in starts against a Manager in Meaningful Games, on the club page's Head to Head tab.
- **Usual game:** a Player's points per game that season. The Against Usual column of Scored Most Against is his points in a game less his usual game, averaged over his starts against one Manager; above zero means he beat it.
- **Trade partner:** a Manager on another side of one of a Manager's trades.
- **Still moving:** the mark on a draft class whose grading window is open, so its figures will change.
- **All-play win rate:** a Manager's share of wins if every team had played every other team each week.
- **Small sample:** a head-to-head pairing with fewer than 5 games; it is shown muted and cannot make a rival, a favourite opponent or a toughest opponent.
- **Rival:** the Manager set as a rival in the league configuration, or else the nemesis: the opponent with the worst head-to-head record over at least 5 games.
- **Tier:** a rating's percentile in words: Elite (90th and above), Strong (70th), Average (40th), Weak (15th), Poor (below the 15th).
- **Journey:** every recorded event of one Player in one league, oldest first: the trade of the pick that drafted him, his draft pick, keeper seasons, claims, pickups, drops, trades, honours and titles.
- **Stint:** a run of consecutive stored weeks on one Manager's roster. Every stint in a journey begins with an event.
- **Bench week:** a week a Player was on a Manager's matchup roster outside the starting lineup, the injured reserve slot and the taxi squad.
- **Wins per point:** the wins one fantasy point is worth at an even game, which turns lineup-choice points into WAR for Manager of the Year.
- **Rookie season:** a Player's first NFL season, set once from Sleeper's years of experience and kept in his bio.
- **Default lineup:** the best legal lineup of a team's rostered Players at their pre-kickoff Sleeper Projections; lineup choices are measured against it (`Calculations.txt`, section 11).
- **Residual:** a Player's actual points minus their projected points in one week.
- **Error pool:** the residuals of Players at the same position and projection level, from which the simulation draws each simulated miss; `Calculations.txt`, section 4, calls it a noise pool.
- **Roster drift:** the shrinking of a team's projected edge, and the added spread, the further ahead a week is, modelled as a random walk (`Calculations.txt`, section 6).
- **Calibration:** the comparison of Forecast probabilities with what happened, across every completed season.
- **Record:** data committed to git under `data/`, kept for good; the durable copy of league history and Player data.
- **Derived data:** files rebuilt from records by `python -m ffapp build` and not kept in git.
- **Tally:** a count captured from Sleeper or ESPN that changes through the day, such as trending adds and start percentages, committed once a day.
- **League record:** a best or worst figure in a league's history, such as the highest team score or the longest losing streak, shown on the League sub-tab's Records page; not a stored **Record**.
- **Meaningful Games:** the games most Managers care about, which league records count: regular-season games, winners-bracket games on the path to the championship, the championship, the 3rd place game (often still played for money) and, in a toilet-bowl league, the toilet bowl games on the path to its final and that final. Every other placement game (5th place and so on) and every consolation game is ignored; in a league without a toilet bowl, the teams outside the playoffs finish in standings order.
- **Bracket key:** the name of a playoff game in a week file and its link, `<bracket>-r<round>-m<match>` (for example `winners-r1-m1`, round 1 match 1 of the championship bracket), the same while the week is live and after it is final; a regular-season game is named by its two roster IDs (`5-6`).
- **Strength of Schedule:** how hard a Manager's regular-season schedule is, shown two ways on the League sub-tab: Weekly Ranks and Schedule Swap.
- **Weekly rank:** a team's place among all teams by points scored in one week, 1 for the most; equal scores share the better rank.
- **Weekly Ranks:** the Strength of Schedule view that averages the weekly ranks of each Manager's opponents; the lowest average is the hardest schedule.
- **Schedule Swap:** the Strength of Schedule view giving each Manager's wins had they played every other Manager's schedule with their own weekly scores.
- **Schedule Difficulty Index:** a Manager's average wins across every Manager's schedule, their own included, minus their wins on their own schedule; the highest is the hardest schedule.
- **ADP:** average draft position; Sleeper's preseason figure for where Players are taken across its drafts (half-PPR for redraft, dynasty half-PPR for the dynasty league), stored once a season's drafts end.
- **Rookie draft:** the dynasty league's 3-round draft each season, which may include free agents as well as rookies.
- **Steal/Reach:** a pick taken at least a full round (redraft) or half a round (rookie draft) later / earlier than the Player's ADP; an RB or WR who was one of the two best left at his position is never a reach (`Calculations.txt`, section 25).
- **Slot WAR:** the WAR the picks around a draft position have averaged in this league, the bar a pick is judged against.
- **Hit/Bust:** a pick whose WAR beat / fell short of its slot WAR by at least 0.75 WAR (redraft) or 1.0 WAR over two seasons (rookie draft).
- **Unlucky pick:** a pick whose Player missed more than half of his NFL team's games in the grading window while listed Out, on injured reserve or on PUP; graded Unlucky in place of Bust (a hit stays a hit).
- **Keeper eligible:** a redraft Player his Manager drafted and kept on the roster through the championship week, who can be kept the next season for a pick one round higher (a first if he was kept this season; never a third season running).
- **KE:** the gold badge on a redraft Roster card (the Managers page and the club page) that marks a keeper-eligible Player.
- **Preseason Forecast:** the season Forecast made once when the draft is complete, from the drafted rosters and preseason projections, with injury absences filled from the bench.
- **Preseason grade:** a team's A+ to F grade from its preseason Forecast title, playoff and last-place shares (`Calculations.txt`, section 26).
- **Wins Saved:** the Forecast wins a team's bench saves over the season, against replacement-level fill-ins for its injured starters.
- **Draft strength:** a redraft team's rank by preseason points per week, its draft on paper.
- **Pick value:** the WAR a dynasty rookie pick in its pick group has been worth over its Players' first 8 seasons, from the 2013 classes on; a pick not yet used counts its pick value (`Calculations.txt`, section 27).
- **Pick group:** the round and third of the round a rookie pick falls in: Early (picks 1 to 4), Middle (5 to 8) or Late (9 to 12).
- **Initial WAR:** what one side got in a trade, valued as the WAR those assets gave the Manager while on the team, plus the pick value of picks not used yet (`Calculations.txt`, section 28).
- **Full Chain WAR:** a trade side's Initial WAR plus the Initial WAR of every later trade the Manager made with those assets, and with what those brought back, all the way down; each later trade gets full credit from every chain that leads to it.
- **Trade tree:** one Manager's side of a trade and every later trade side its assets led to, drawn in generations; dynasty only.
- **Card state:** which of eleven states a Games page card is in (F1, F2, C, P2, L1, L2, P1, O1, O2, O3, PW), set by whose games have started or finished; defined in the `game-card-states` spec and `docs/games-page-states.md`.
- **Refresh mode:** how often data is refreshed: offseason, quiet (in season, no games in progress) or live (games in progress).
- **Hot run:** the quick refresh of the current week (`hot.yml`), which writes the live bundle.
- **Cold run:** the full refresh (`refresh.yml`), which commits changed records and deploys the site when it changes.
- **Live bundle:** the current week's Forecasts and game cards, written by a hot run to Cloudflare Workers KV and read by the site.
- **Relay:** the Cloudflare Worker that starts refreshes, sets the refresh mode and serves the live bundle to the site.
- **Supported browsers:** Chrome, Safari, Edge and Firefox on desktop; Chrome and Safari on phones.
- **Phone widths:** the widths the layout check tests: 360, 390, 414 and 440 px, plus 768, 1000 and 1280 px.
- **Season phase:** the part of the season the stored records show (preseason, regular season, playoffs or post-season), decided by each league's `league.json` and matchups, never by the date.
- **Layout snapshot:** the built site data of one season phase, made from records pinned at one commit with the clock fixed to one moment, checked in as `tests/layout/snapshots/<phase>.tar.gz` and served to the layout check.
- **Maintainer:** the person who runs the project and approves its changes; not a league member (those are Managers).
- **Need:** a top-level requirement (level 0) in the `needs` spec, stating what the app is for.
- **Primary parent:** the first parent in a requirement's Traces to line, which its ID is numbered under.
- **TBR:** To Be Resolved; a value or behavior not yet settled, with its rationale, what closes it and a target date.
- **Verification gap:** a requirement with no test or other evidence yet, written `Gap:` on its Verified by line.
- **Standard review:** the dated inspection of a spec's tolerances, rationale and glossary terms, recorded in `openspec/inspection-checklist.md`.

## Banned Terms

Requirement statements may not use these. They are unverifiable or ambiguous (NASA Systems Engineering Handbook, Appendix C) or retired by the nomenclature rules. Text in backticks (code, file and data names) is not checked.

- adequate
- appropriate
- as appropriate
- as needed
- as required
- adaptable
- and/or
- approximately
- but not limited to
- easy
- etc.
- fast
- fault tolerant
- flexible
- high fidelity
- if possible
- maximize
- minimize
- normally
- optimize
- quickly
- rapid
- robust
- roughly
- sufficient
- support
- TBD
- typically
- user friendly
- when necessary
- owner
- owners
- odds
- chance
- chances
- prediction
- predictions
- predicted
