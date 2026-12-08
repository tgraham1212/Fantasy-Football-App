# Design

## Context

A Manager's shown name comes from Sleeper's `display_name`. It is read from each season's `users.json` by `Store.read_users`, and from there it reaches every export. Twelve places in `src/ffapp` read or copy `display_name` (traced 2026-12-08): `league.py`, `managers.py`, `ratings.py`, `odds.py`, `positions.py`, `schedule_strength.py`, `games_export.py` and five lines of `export.py`.

Two kinds of stored record hold a copy of the name: the weekly odds files (`data/odds/<league>/<season>/`, 17 a season) and the ratings file (`data/ratings`). The export reads names back out of both for past weeks.

Colours are set today in two per-league `colours:` blocks of `config/leagues.yaml`, each slot once per league (9.9.5). A store is opened in two places: `cli.py` (`Context`) and `hot.py` (the live refresh's scratch copy).

**The directory as supplied by the owner (2026-12-08):**

| Sleeper user id | Account name | Name | Leagues | Colour |
|---|---|---|---|---|
| `785995674914312192` | alwaysflexin | Willy | dynasty | h2-deep |
| `877747207384969216` | CheefWiggum | (account name kept) | dynasty | h6-deep |
| `739284972489293824` | corygraham12 | Cory | dynasty, redraft | h2-light |
| `739294851916541952` | DeekBurg | Richie | dynasty (former), redraft | h2-deep |
| `740067972349095936` | djernberg | Dan | redraft | h6-deep |
| `780972667925991424` | Gixxersean1 | Sean | dynasty | h1-light |
| `1074157507347689472` | gonzas | (account name kept) | dynasty | h5-deep |
| `795789754338783232` | Hildebrand009 | (account name kept) | dynasty (former) | none |
| `739353143170727936` | Jdeguire | Jake | dynasty, redraft | h3-deep |
| `739272868935974912` | jrizzo15 | Scott | redraft | h1-light |
| `740075424440332288` | khar432 | Kyle | dynasty, redraft | h5-light |
| `786091801542352896` | KingDso | Derrick | dynasty | h1-deep |
| `739705195117895680` | kjern17 | Kristen | redraft | h4-deep |
| `698579722984046592` | KoPe17 | (account name kept) | dynasty (former) | none |
| `475701695121190912` | MattCyg | Matt | dynasty | h4-deep |
| `739328545955999744` | micaelaconnors | Micaela | redraft | h4-light |
| `727642823544893440` | NickLove17 | Nick L | redraft | h1-deep |
| `739298321264496640` | shanhynes | Shannon | redraft | h3-light |
| `740044489435017216` | TateFM | Nick T | dynasty (former), redraft | h5-deep |
| `75490097898078208` | tg1212 | Tim | dynasty, redraft | h6-light |
| `1066868199569928192` | Z28kid86 | (account name kept) | dynasty | h4-light |
| `996990298775420928` | zagaplooza | (account name kept) | dynasty | h3-light |

The colours are today's, unchanged. Three slots are shared by two people (h2-deep, h5-deep, h6-deep), each pair in different leagues or with one of them a former Manager where they overlap.

## Goals / Non-Goals

**Goals**
- One place to name and colour a person.
- The name changes everywhere it is read, on both sites, for every stored week, with no page code changed.
- A wrong entry fails loudly when the configuration is read or the site is built.

**Non-Goals**
- The Manager club pages.
- Renaming Team Names, Players or leagues.
- Rewriting stored records.
- Hiding the account names: they stay in Sleeper's own stored files and in the Manager file's Sleeper name field.

## Decisions

### 1. The Block

```yaml
managers:
  "75490097898078208": {name_overwrite: Tim, colour: h6-light}      # tg1212
  "996990298775420928": {colour: h3-light}                          # zagaplooza
```

A top-level `managers:` mapping, beside `leagues:`. Both fields are optional. `name_overwrite` is the owner's field name. The account name sits in a comment on each line, as the colour blocks have today. `Config` gains `managers: dict[str, ManagerEntry]`, and `LeagueConfig.colours` is removed.

A `colours:` block under a league is rejected with "colours moved to the managers block", so an old configuration cannot silently lose its colours.

*Alternative:* keep per-league colours and add only names. Rejected: the owner wants the colour to follow the person, and one block is the request.

### 2. Names Are Applied Where Users Are Read

`Store` takes an optional map of user id to name. `Store.read_users` returns each user with `display_name` set to the directory name, and the account's own name kept as `sleeper_name`. The two places that open a store (`cli.py`, `hot.py`) pass the map from the configuration.

Every reader of `display_name` then gets the directory name with no change of its own. This is the reason for the choice: one edit, against patching twelve readers and every reader added later.

**Consequence the owner should know:** odds and ratings records written from now on hold the directory names, in a public repository. The owner approved first names on the public site; this puts the same names in the stored records.

*Alternative:* leave the store alone and swap names in the export only. Rejected: the swap would have to be remembered in every export, and the next new export would show account names until someone noticed.

### 3. Older Stored Records

The odds and ratings records already stored hold account names. They are not rewritten (records are kept as written). Where the export copies a name out of a stored record, it replaces it by user id through one helper, `shown_name(user_id, stored_name)`. The call sites are `export.py` lines that read `display_name` from an odds entry, and `ratings.py` where it reads names back from the ratings file. Task 2.2 lists each one.

### 4. Colours

`export.py` reads a Manager's colour from the directory in place of the league's block. A person who is a former Manager of the league being drawn is grey there, as today, whatever colour the directory gives them for another league.

The once-per-league rule moves from the configuration reader to the build (9.9.5.2), because it now depends on who is current in each league. `test_manager_colours_fixed_and_clear_of_blue_and_red` keeps checking the real configuration against the built data.

### 5. What Proves the Names Changed Everywhere

`test_exports_carry_directory_names` builds the site data for the fixture league with a directory that renames two accounts, then scans every written file for the two account names. They may appear only as the value of a `sleeper_name` field. A scan finds a missed reader without anyone having to list the readers.

The same scan is run once by hand over the real built data (both leagues, 16 renamed accounts) and its result recorded in `notes.md`.

### 6. Tests That Name Managers

Five test files find a Manager by account name (`tests/layout/controls.py`, `test_next_history_trades.py`, `test_trades_page.py`, `tests/test_league_records.py`, `tests/test_managers.py`). The two unit tests run on the fixture league with no directory, so their names do not change; they are left as they are. The three layout files read the built data and switch to user ids.

### 7. Text Fit

The longest shown name becomes "Hildebrand009" (13 characters) in dynasty and "Micaela" (7) in redraft, against "micaelaconnors" (14) today. The fit tests stretch names to the longest stored one, so they keep passing; they are run again after the build to confirm it.

### 8. Documents

Feature docs affected: `docs/next-site.md` (the Manager colours section: where colours are set) and the Managers feature document (how a Manager is named). `Calculations.txt` section 19 (Manager identity) gains the name rule. The glossary gains "Manager directory". No diagram's wording changes unless a registered file's flow does; `tests/test_feature_docs.py` decides.

## Risks / Trade-offs

- **A reader of names that bypasses `read_users`** → the built-file scan (decision 5) catches it.
- **First names in stored records** → stated in decision 2 for the owner's approval.
- **Two people with one first name later** → the configuration is rejected (4.5.13.3); add an initial, as with Nick L and Nick T.
- **A new Manager joins** → shown under the account name and, with no colour, stops the build (9.9.5.2) until the directory gets an entry. This is the same prompt the per-league colour test gives today.
- **Recap text and news already built** hold names inside sentences. They are rebuilt from stored data at every build, so they follow the directory; the scan covers them.

## Open Questions

None that block the build. Four assumptions for the owner to confirm:
- **A.** The six people with no first name keep their account names.
- **B.** The field is called `name_overwrite`, as you wrote it on 2026-11-30.
- **C.** Stored odds and ratings records written from now on hold the first names (decision 2).
- **D.** Team Names stay as they are.
