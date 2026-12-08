# Notes

Working record for manager-directory. Measurements are from the build of 2026-12-08.

## 1.1 Requirements Touched by the Changed Ones

- **4.5 Manager identity** has every manager-history requirement below it (4.5.1 to 4.5.12). None of their rules change: they identify a Manager by user id. 4.5.1's scenario names Hildebrand009, who keeps his account name.
- **9.9.5 Fixed Manager colours** has 9.9.5.1 (contrast) below it, unchanged, and is linked from the Home game cards (2.14.2 and below) and History's former Managers (4.14.3.1), which draw the colour the data gives them.

## 2.2 Names Copied Out of Stored Records

Two places, both in `src/ffapp/export.py`, now go through `Store.shown_name(user id, stored name)`:
- `league_export`: each team's `display_name` from the latest stored odds record.
- `ratings_summary`: each Manager's `display_name` from the stored ratings record.

Every other reader gets the name from `Store.read_users`, where the directory is applied: `league.py`, `managers.py`, `ratings.py`, `odds.py`, `positions.py`, `schedule_strength.py`, `games_export.py` and the WAR and recap exports.

## 4.1 Scan of the Built Files

2,385 built files under `site/data` scanned for the account names of the 16 renamed people (22 renames counting both leagues): none found outside a `sleeper_name` field.

## 4.2 Names and Colours Before and After

- **Dynasty:** 16 Managers, 10 renamed (Cory, Derrick, Jake, Kyle, Matt, Nick T, Richie, Sean, Tim, Willy); 6 keep their account names. No colour changed.
- **Redraft:** 12 Managers, all 12 renamed (Cory, Dan, Jake, Kristen, Kyle, Micaela, Nick L, Nick T, Richie, Scott, Shannon, Tim). No colour changed.
- Every Manager's `sleeper_name` equals the name the site showed before.

## Departures From the Proposal

- **One line of site code changed.** The current site's Managers page is opened by the Manager's name in the address (`#dynasty/managers/TateFM`). `site/managers.js` now also accepts the Sleeper account name, so an address saved before the directory still opens the Manager. `test_link_names_the_manager_and_arrows_update_the_url` opens the old address and expects the new name.
- **Four layout test files changed, not three:** `test_managers_page.py` also named a Manager. They find a Manager by account name through the kept `sleeper_name` (`shown_name` and `account_id` in `tests/layout/controls.py`) and compare with the shown name.
- **`test_bad_colour_config_is_refused` was replaced** by `test_invalid_entries_rejected` and `test_colours_distinct_within_a_league`, since the per-league colours block is gone.

## 4.4 Pictures

Home, Season, Players Standings and History Overview at 390 and 1280 px, and the current site's Managers page, are in the session scratchpad under `names-shots`.

## 4.5 Full Runs

The whole layout check in Chromium, WebKit and Firefox, run locally on 2026-12-08 on the committed build: 1,826 passed, 0 failed, in 1 h 26 min. The unit suite passed before the commit.
