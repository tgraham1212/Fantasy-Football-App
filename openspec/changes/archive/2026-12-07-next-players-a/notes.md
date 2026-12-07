# Notes

## Owner Answers (2026-12-02)

1. Positions stays in this change.
2. Top Pickups keeps WAR for every roster week; Manager of the Year keeps started weeks. The two measures stay apart.
3. Card explanations stay behind "?".

## 1.6 Build Numbers

The board (R11-PlayersHub) was drawn from the build of 2026-12-01; the stored records have been refreshed since (Jahmyr Gibbs 3.56 WAR then, 3.37 now), so the board's figures are no longer the reference. The hub files were checked against the files the board's script read, by a separate script:

- every Player's WAR and games equal the season's WAR file, both leagues, all 11 league seasons;
- the five MVP leaders' scores equal the awards file, every season;
- season WPA equals a fresh sum over the 2026 week files, both leagues.

Result: 0 mismatches. Age curves saved as CSV in the session scratchpad (`age-curves-dynasty.csv`, `age-curves-redraft.csv`).

Finding for the owner: the age curves are shallow. Mean WAR by age stays within about -0.5 to +0.4 at every position because most 8-game seasons sit near zero WAR. Shown at task 6.3.

## 2.2 Shared Pieces

`help.js` and `list.js` hold the "?" explanation and the list controls; their styles moved to `shell.css`. The 77 History layout tests and the 60 History control and wide-font checks in `test_layout.py` pass unchanged.

## 7.2 Positions Against the Current Site

Read from both pages by `compare_positions.py` (session scratchpad), dynasty and redraft 2026: the same positions (5 and 6), 12 Manager rows each, and the same dot count at every position on the old page, the new page and in the file (dynasty QB 35, RB 72, WR 87, TE 29, DEF 18; redraft QB 16, RB 54, WR 58, TE 20, K 13, DEF 14). The replacement level on the new page equals the file's value to two decimals. The old page's replacement label was not matched as text by the script (it is written in another form); both pages draw the line from the same `replacement` field.

## 8.1 Text Fit Findings and Fixes

Found by the fit tests and fixed in the stylesheet or the drawing code, none by exemption (`data-fit="over"` marks: 0):

1. At 1000 px the nine-column standings table left the Player column no width, so names ran over the next columns (55 overlaps). Fixed: narrower number columns, and the compact table (Manager under the name, no weekly strip) now applies below 1160 px.
2. With the wider font the age chart's "-0.25" tick was clipped by 3.1 px at every width. Fixed: each chart's left margin is sized from its widest tick label.
3. In Firefox two Steady or Streaky names shared 1.2 px in height. Fixed: names are placed from their drawn boxes, as the test reads them, with 4 px between them.
4. A defence name shortened in the All-Fantasy cards because the name and Manager shared a line. Fixed: the Manager sits under the name.

## 8.5 Departures From the Boards

Planned (design decisions 2, 3, 4): four sub-tabs at every width; one season picker; explanations behind "?".

Made while building, each for fit:

- All-Fantasy cards show the Manager under the Player's name, not to its right.
- Standings: below 1160 px the Manager moves under the name and the weekly strip is left out; the board shows one layout for a desktop.
- Charts carry no words on the lines; leading values are in the key. Steady or Streaky writes at most five names. A dot's Player shows in a line under the chart (tap, hover or arrow keys), not in a floating note.
- Positions: the Manager's best Player is written under the Manager's name, not inside the plot.
- Player names are not links yet (next-players-b).
- Top Pickups heads its season list with the season, not "Pickup of the Year" (that award goes to next-managers).

Pictures: session scratchpad `players-pictures/` (each sub-tab at 390 and 1280 px, stored data and the "longest" state).

## 8.4 Accessibility Finding

The touch target check failed the first Positions build: each chart was one focusable control, up to 809 px tall at 360 px, so part of its tap area sat under the fixed tab bar. Fixed: the chart is no longer a control; Previous and Next buttons (48 by 48 px) beside the line under the chart step through its dots, and a dot is still picked by tap or hover. Requirement 3.8.10.1 was reworded to say so.

## Owner Review, 2026-12-07

Six points from the owner's first look, all built:

1. **Positions step buttons removed.** Hover and tap were enough. The keyboard path is now each Manager's row: it takes focus (48 px tall), names his best Player, and the left and right arrow keys step through his Players (3.8.10.1).
2. **Injured Players are the red cross** from the Drafts tab, not a ringed dot (3.8.10.2). The icon moved to `week-util.js` so both pages draw the same one.
3. **Overview and Positions when wide.** Awards, Standings and Charts were three sub-tabs onto one page; they are one sub-tab now. A phone keeps four, since each is its own view there (3.8.1.1; design decision 2 revised).
4. **Pickup rows aligned.** Side by side, the two lists share one set of rows (CSS subgrid), so a wrapped line makes the row beside it as tall (3.8.8.1).
5. **Steady or Streaky explains itself.** Spread grows with scoring (the cloud runs up to the right), so "high is streaky" misread every high scorer. Added: the usual spread line (least squares across the dots), the labels "Streakier than usual" and "Steadier than usual", and an axis label for each direction (3.8.7.2). Names now try eight spots around their dot and take the one covering the fewest dots; a name that would still cover more than one is left out (3.8.7.3). Measured before and after, dots covered by all names: dynasty 7, 8, 5, 3 at 390, 768, 1000, 1280 px became 0, 1, 1, 0; redraft 15, 12, 7, 6 became 1, 2, 1, 0.
6. **By Week is points by week**, never negative; the header now reads "Points by Week".

### Age Curves Rebuilt

The owner found the first curves too volatile. Measured: the standard error of mean WAR at an age was 0.1 to 0.5, as large as the curve's whole range (-0.5 to +0.7), and old ages read high from survivor bias (tight ends at 32: +0.69 from five seasons).

The owner proposed points per game so that more seasons count. Checked first on the same seasons: points per game is no cleaner than WAR (mean change over its standard error, dynasty: QB 0.65 against 0.70, RB 1.04 against 0.96, WR 1.23 against 1.26, TE 0.59 against 0.70). The gain is the seasons it unlocks: WAR exists only for league seasons, points per game for any. The stat history stored for pick values (2013 to 2021) needed no new download, and every Player season of 8 or more games had a birth date (3,524 of 3,524).

Built: the delta method on points per game over 2013 to 2026 (3.8.11.3, 3.8.11.3.1). With 14 seasons the same ratio is QB 1.08, RB 1.37, WR 1.99, TE 0.93, and 8 of 12 wide receiver steps are more than two standard errors from zero (2 of 11 before). Dynasty peaks: QB 24, RB 24, WR 25, TE 25; running backs are below their starting level by 29 and wide receivers by 30, in line with published aging studies. The two leagues' curves agree within 0.3 points.

### Plain Points per Game, and 2009 to 2012 Added

Owner decisions 2026-12-07: draw plain points per game (change from the youngest age was confusing), keep the quarterback line as it is, and download 2009 to 2012.

- **Plain points per game.** A plain mean at each age hides the fall (dynasty running backs: 8.7 at 21, 9.6 at 24, 9.0 at 30, 8.1 at 31), so the mean is used at one age only, the anchor (the age with the most Player seasons), and the same Players' changes carry the line to the other ages. The axis starts at 0.
- **2009 to 2012.** Fetched with `python -m ffapp age-history-fetch` (56 weekly files, 2.7 MB) into `data/history/stats/`; pick values still read 2013 to 2021 only. Every Player season had a birth date.
- **Finding for the owner:** Sleeper's early seasons are thinner (111, 138, 170, 210 Player seasons in 2009 to 2012 against about 255 from 2014), and the Players kept are those who went on playing. That softens the fall at older ages: running backs at 30 read 4.8 a game with the early seasons and 3.1 without; wide receivers at 33, 1.4 and 0.1. The early seasons add the ages 35 and 36 for quarterbacks and 33 and 34 for tight ends.
- **Owner decision, 2026-12-07:** 2009 to 2011 are left out of the curve and 2012 on is kept; the method (the same Players' changes, pinned at the anchor age) stays. Checked in the files first: of the running backs aged 28 or older, 1 of 1, 3 of 3 and 7 of 7 had 8 or more games the next year in 2009 to 2011, against 7 of 15, 7 of 15 and 5 of 10 in 2016 to 2018. The four downloaded seasons stay in `data/history/stats/`.

## Deploy Run After the Push (Task 10.3)

Site deploy run 47867616933 for commit d97ed98d, 2026-12-07: every job passed and the site deployed.

| Job | Minutes |
|---|---|
| unit | 7.8 |
| layout (1) | 22.1 |
| layout (2) | 15.7 |
| layout (3) | 9.0 |
| layout (4) | 16.9 |
| layout (5) | 8.9 |
| layout (6) | 16.4 |
| layout (7) | 9.2 |
| layout (8) | 15.0 |
| deploy | 1.1 |

Finding: layout (1) took 22.1 minutes as a whole job (set-up included), over the 20 minute limit of 9.4.3.2. The other seven are inside it. Open for the owner: rebalance the shards or add a ninth.
