# Proposal

## Why

The site shows every Manager under a Sleeper account name ("Gixxersean1", "tg1212"). The owner wants first names instead, and one fixed colour for each person, before the Manager club pages are built (next-managers), where the name is the page's headline. The owner decided this on 2026-11-30 and again on 2026-12-08, and supplied the names on 2026-12-08.

Owner decisions:
- **Its own change, before next-managers-a,** so the club pages are built and fitted with the real names from the start.
- **One block in the configuration,** keyed by Sleeper user id, with a `name_overwrite` (the owner's field name) and a colour for each person, used by both leagues.
- **First names only:** the site is public.
- **Both sites:** the current site and `/next/` show the same names.
- **One colour for each person,** the same in every league.

What the records show (checked 2026-12-08):
- 22 people hold or have held a roster: 16 in dynasty (12 current, 4 former) and 12 in redraft (all current). Six are in both.
- The owner gave 16 first names. Six were left blank (CheefWiggum, gonzas, Hildebrand009, KoPe17, Z28kid86, zagaplooza); they keep their Sleeper names.
- No two people in one league end up with the same shown name ("Nick L" and "Nick T" differ).
- Colours are already one for each person: the six people in both leagues hold the same slot in both, and no slot is used twice among a league's current Managers. The directory therefore moves the colours; it does not change any.

## What Changes

- **A Manager directory in `config/leagues.yaml`:** one `managers:` block keyed by Sleeper user id. Each entry may set `name_overwrite` and `colour`.
- **Names:** wherever either site shows a Manager's name, it shows the directory name. A person with no `name_overwrite` keeps the Sleeper display name. Team Names are not touched.
- **Colours move to the directory.** The two per-league `colours:` blocks are removed. **BREAKING** for the configuration file: a `colours:` block under a league is rejected with a message that points to the directory.
- **Stored records made before this change** hold Sleeper names (the weekly odds files, the ratings file). The export replaces them by user id, so past weeks and seasons show the directory names too.
- **Each Manager's Sleeper name is kept** in the Manager file beside the shown name, so a name can always be traced back to its account.
- **Checks:** the configuration is rejected for a duplicate name, a bad id, an unknown field, a name over 20 characters or an unknown colour slot. The build stops when two current Managers of one league share a colour or one has none.
- **Tests find Managers by id.** Five test files that look a Manager up by Sleeper name change to the id.
- **Text fit:** the Players and Player pages' text fit tests run again with the new names; first names are shorter than the account names, so no layout change is expected.

Not in this change: the Manager club pages (next-managers-a, -b, -c); renaming Team Names; any change to Player names; the rival pairs, which stay by roster id.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `manager-history`: 4.5 changes (a Manager is shown under the directory name); new 4.5.13 and four below it (the directory, names shown everywhere, the Sleeper name kept, duplicate names rejected, invalid entries rejected).
- `next-site`: 9.9.5 changes (a Manager's colour is set once for the person in the directory); new 9.9.5.2 (colours distinct among a league's current Managers).

## Impact

- **Configuration:** `config/leagues.yaml` gains `managers:` and loses both `colours:` blocks. It will hold 16 first names and 18 colours.
- **Build:** `src/ffapp/config.py` (the directory and its checks), `src/ffapp/store.py` (users are read under the directory name), `src/ffapp/cli.py` and `src/ffapp/hot.py` (the two places a store is opened), `src/ffapp/export.py` (names from older stored records replaced by user id; colours read from the directory; the distinct-colour check), `src/ffapp/managers.py` (the Sleeper name kept).
- **Stored records:** odds and ratings records written from now on hold the directory names. Records already stored are not rewritten.
- **Site code:** none expected; both sites draw the names the data gives them. A scan of the built files in the tasks confirms it.
- **Tests:** new `tests/test_manager_directory.py`; `tests/test_next_site.py` (the colour test reads the directory); `tests/test_config.py`; five files that find a Manager by Sleeper name.
- **Documents:** `docs/next-site.md` (Manager colours), the Managers feature document, `Calculations.txt` section 19 (Manager identity), `openspec/glossary.md` (Manager directory), the dated reviews of both specs.
- **Outside requests:** none.
