# Notes

Working record for next-players-c. Measurements are from the built files of 2026-12-07 unless dated otherwise.

## 1.2 Roster Changes With No Stored Event

The probe before the proposal found 229 unexplained changes in dynasty and 242 in redraft. After the build rules below, `tools/player_profile_check.py` reports:

| League | Kind | Count | Reason |
|---|---|---|---|
| Dynasty | opening | 160 | The league's startup draft is not stored. Every Player on a roster in Week 1 of 2022 with no pick or transaction. |
| Dynasty | takeover | 76 | A roster changed Manager between seasons (2022 to 2023: two rosters; 2023 to 2024: two rosters). 50 Players stayed on the roster; 26 were dropped or traded by the new Manager before a week was played, which the probe had counted as "left with no record". |
| Dynasty | joined | 1 | Hayden Hurst, Week 2 of 2023, on the roster of zagaplooza. |
| Dynasty | left | 1 | Noah Fant, Week 2 of 2023, off the roster of zagaplooza. With the line above this reads as one swap that Sleeper stored no transaction for. |
| Redraft | (none) | 0 | Every stint starts with a draft pick, keeper choice, claim, pickup or trade. Rosters emptied before each draft are not changes (design decision 3). |

Rules added to the build because of this list:
- **Takeover.** Where a stint starts a season on a roster another Manager held the season before, one `takeover` event names both Managers. This was not in the design; the 67 off-season cases the design flagged were all of this kind.
- **Released by the new Manager.** Where the roster's new Manager dropped or traded the Player before Week 1, the old Manager's stint ends with a `takeover` event, not `left`, so the drop that follows reads correctly.

## 1.3 Stints

1,687 stints in dynasty and 2,511 in redraft. Stints that begin with no event: 0 in both (`tools/player_profile_check.py`).

## 1.6 Points Against Managers and the Game Log

16,740 started games in Meaningful Games (6,909 dynasty, 9,831 redraft), compared game by game with that week's game line.

- **Agree to 0.05:** 16,708.
- **Differ (5):** all in 2026. Minnesota defence Week 11 (0.0 in the matchup, 1.0 in the Game Log; in both leagues), Tampa Bay defence Week 11 (0.0, 1.0) and Week 12 (1.0, 4.0), Chase McLaughlin Week 12 (2.0, 1.0). Cause: the stat line was corrected after the matchup was stored, or the reverse. These are in the stored records, not in this change's code.
- **Points with no game line (27):** kickers and defences only, 1.0 or 2.0 points (or -1.0) in the matchup, with no stat line stored for the week, so the WAR record counts the week as not played. 7 in dynasty, 20 in redraft, 2021 to 2026.

The requirement (3.9.11.10.2) was reworded to what can be held: game by game, to the game line's rounding, where the game line holds points. The first wording compared season sums to 0.05, which the 0.1 rounding of the Game Log cannot meet for quarterbacks (0.04 points a passing yard).

Follow-up for the owner, outside this change: the 27 games and the 5 corrections point at the Game Log and WAR side (a started kicker or defence with matchup points and no stat line).

**Owner decision 2026-12-07:** put it on the backlog as its own change, together with showing Game Log points to 0.01 instead of 0.1, since matchups have been decided at that decimal place.

## 2.5 Event Wording

The owner reviewed one stored example of each of the thirteen event kinds on 2026-12-07 and approved the wording as written.

## 1.8 Built Files

- **Size:** dynasty 1,028 files, 9.7 MB, largest 26 kB; redraft 1,231 files, 12.5 MB, largest 32 kB. Total 22.2 MB, under the 25 MB line (was about 19 MB).
- **Jahmyr Gibbs, dynasty journey:** pick trade April 2022, pick trade November 2022 (to Gixxersean1), drafted 1.01 in 2023 (Hit, ADP rank 1), All-Rookie Team 2023, title 2023, Championship MVP 2024, Second Team 2024, title 2024, First Team 2025. Against board R11-PlayerProfile: the board's five events are all present; the board's last row ("2026, on the roster, Club Legend") is a status, not an event, and is left to the Personal Details card; the April 2022 trade of the same pick is added, since the requirement asks for each trade of the pick.
- **Jahmyr Gibbs against Managers:** khar432 7 starts 156.8; alwaysflexin 5, 130.4; MattCyg 4, 119.4; KingDso 4, 114.0. Equal to the probe's table.
- **CSV for the owner:** every Player's record against each Manager, in the session scratchpad as `against-managers.csv`.

## 2.1 Requirements Touched by the Changed Ones

`tools/requirements_impact.py` for 3.9, 3.9.1 and 3.9.13:
- **3.9** has every profile requirement below it. Touched by this change: 3.9.1 (address), 3.9.10 (phone; three children added), 3.9.11 (export; journey, record and percentiles added), 3.9.12 (text fit; a second test named).
- **3.9.1** has 3.9.1.1 (unknown Player) below it: unchanged, its test still passes.
- **3.9.13** has nothing below it. It is removed; its ID goes to `openspec/retired-requirements.md` at the archive.

Removing a requirement inside an active change showed a gap in the requirements check: `tools/requirements_model.py` did not drop a requirement an active change removes, so the check asked for the removed requirement's test. The model now drops it (`test_requirement_removed_by_an_active_change_is_dropped`).

## 6.4 Departures From Board R13-ProfileTabs

Pictures of the three tabs at 390 and 1280 px (stored data, the longest values, a redraft defence) are in the session scratchpad under `tabs-shots`.

- **Takeover lines** on the journey ("Roster taken over by X from Y") are not on the board; they came from the data (section 1.2).
- **Off-season moves** show their month without a week (Sleeper files them under Week 1).
- **Against Managers** shows the Manager's name with his colour tick; the board also drew the Team Name above it. The page's data holds current Team Names only, and 4 of the 16 dynasty Managers are former.
- **Against Managers on a phone** has a "Sort by" list, since three headings are out of view.
- **Compare photos** load from Sleeper as on the top bar; the board drew initials.
- **Compare search** does not hide a Player who is already shown: the same Player in another season is a valid pick.
- **Compare on a phone** drops the "+" circle in an empty column so the search fits.

## 5.2 and 7.3 Text Fit

`test_profile_tabs_text_fit` runs eleven cases a width (stored data, the busiest redraft journey with 42 events, a Player who never started, a Compare of three, a Compare with a Player of too few weeks, and the longest values with the wider font). No finding needed an exemption; no text is marked `data-fit="over"`.

## 7.3 and 7.4 Full Runs and Shard Weights

- **Unit suite:** 930 passed (2026-12-07).
- **Whole layout check, Chromium, WebKit and Firefox:** 1,826 passed in 84 minutes on this computer, with every duration printed.
- **Weights:** `tests/layout/weights.json` rewritten from that run (1,047 timed tests). Dealt into 8 shards, each holds 10.5 minutes of measured time here; the deploy run's own times are recorded after the push.

## After the Push

Site deploy run 47966429763 (commit 4a594e1f, 2026-12-08 UTC): every job passed. Unit 4.0 minutes; the eight layout shards 14.0, 14.1, 13.7, 12.8, 13.6, 12.3, 12.2 and 13.3 minutes, all inside the 20 minute limit (9.4.3.2) and within 1.9 minutes of each other; deploy 0.8 minutes.

