# Proposal

## Why

Once a playoff week is final, its week file is rebuilt from the game record, and that record keeps only the
two teams, the scores and the bracket name. The bracket's round, match, place, seeds and first-round byes are
lost, and the game's key changes from the bracket key (`winners-r1-m1`) to the pair key (`5-6`). Since week 15
of 2026 went final, the Week page bracket shows no seeds and no byes in either league, which breaks
requirements 2.12.6.1 (each team with its seed) and 2.12.6.1.5 (the byes framing round 1). The layout check
caught it (`test_championship_bracket`). Three more problems follow from the same loss:

- The Season page's bracket links each game by its bracket key, so after a week is final those links open the
  week without the game (2.12.6.1.1).
- The weekly recap finds the league final by its place (1). When week 17 is final, the recap will miss the
  champion finding (2.13.1.7), the lead story of the season's last recap.
- A link to a playoff game copied while the week was live stops opening the game once the week is final,
  because the key changes.

Week 17, the final, kicks off on 2026-12-31 (US time) and ends on 2027-01-04, and its recap follows. The fix
needs to be live before then; week 16's semifinals go final on 2026-12-28 and lose their seeds the same way.

## What Changes

- **Finished playoff weeks keep their bracket.** When the export writes a final playoff week, each bracket
  game carries the same key, round, match, place and seeds it had while the week was live. These details come
  from Sleeper's stored bracket (round, match, place) and the final regular-season standings (seeds). The first
  playoff week's file lists each bracket's two byes with their seeds, as it did before the week was final.
- **One source for the real bracket.** The seeds and byes for played rounds come from one function in
  `bracket.py`. The Strength of Schedule bracket on the Season page already builds the same details. It moves
  to that function, so the Season page and the Week page always show the same seeds.
- **No change to stored records.** The committed game records (`data/games/`) and the lineup views built from
  them keep their pair keys. The bracket details are added when the week file is written, so no season's
  records are rebuilt.

Not changed: the projected bracket for weeks Sleeper has not paired yet (2.3.3), the bracket's drawing on the
Week and Season pages, regular-season weeks, and past seasons' brackets on the Season page, which already
read Sleeper's bracket.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `week-files`: two new requirements under 2.2 (Games data exported): a finished playoff week's games carry
  their bracket key, round, match, place and seeds (2.2.4), and the first playoff week's file lists the byes
  after it is final (2.2.4.1).

## Impact

- **Code:** `src/ffapp/bracket.py` (the real bracket for played rounds), `src/ffapp/games_export.py` (adds the
  details to finished playoff weeks), `src/ffapp/schedule_strength.py` (uses the shared function).
- **Data:** the exported week files under `site/data/<league>/games/` for finished playoff weeks; nothing in
  `data/` changes.
- **Pages:** the Week page bracket (seeds and byes return), the Season page bracket's game links, the weekly
  recap's champion finding and Home's links into finished playoff games, all with no page code changed.
- **Docs:** `docs/games-page-states.md` (week file fields), `docs/strength-of-schedule.md` and its diagram,
  and `Calculations.txt` section 8 (Playoff bracket).
- **Tests:** new export tests for both leagues' finished playoff weeks; `tests/layout/test_next_week_final.py`
  bracket tests pass again on real data.
