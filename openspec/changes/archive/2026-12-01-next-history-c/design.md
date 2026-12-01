# Design

## Context

See proposal.md for why. What shapes the approach:

- **`draft.json`** (`src/ffapp/draft.py`, league-draft 4.11) holds every stored draft with its graded picks: dynasty 5 rookie drafts of 36 picks, redraft 6 drafts of 168. Both sites read it.
- **Rookie grading today** uses a two-season window and the league's own slot WAR (the mean of picks within 3 slots). `grade_draft()` builds each pick from a `Window` made by `window_for()`.
- **`pick-values.json`** (rookie-pick-values 4.12) holds, for each round and third of the round (nine groups), the mean WAR of each of a pick's first eight seasons. It holds a mean only, no spread.
- **`roster-war.json`** (roster-war 3.3.9) holds each Player's WAR by season, split by the roster that held him.
- **`trades.json`** (league-trades 4.13) names a traded pick as an asset with its season, round, slot and the Player drafted. Today the build writes the draft file before the trades file (`src/ffapp/export.py`).
- **History's page pattern** is set by next-history-a and -b: `history.js` owns the address, sub-tabs, loading and redraws; each tab's HTML comes from its own module; copy sits in a text module; a tab's file loads when the tab opens.
- **Feature docs affected:** `docs/draft.md` and `docs/next-site.md`.

## Goals / Non-Goals

**Goals:**
- One Drafts tab for every draft of both leagues, whose board needs no switch to show both grades.
- Rookie picks graded on a moving record: three seasons against expected WAR, then careers for the class rankings.
- Every choice in the address, so the Season page and the Manager pages (next-managers) can link to a draft and a Manager's picks.

**Non-Goals:**
- No change to Steal and Reach, redraft grading, keepers or the pick values.
- No week-by-week path for redraft picks.
- No Manager real names (before the cutover).
- No `/next/` home for Preseason grades.
- No redesign of the old site's Draft tab; it only follows the changed figures.

## Decisions

### 1. Change the Rookie Grade in Place
The existing fields keep their names and change meaning for rookie picks: `war` is the three-season window WAR, `slot_war` is the expected WAR, `war_gap` and `hit_bust` follow. `rules.window` becomes 3 and a new `rules.expected` reads `"pick-values"` for rookie drafts and `"slot"` for redraft.
- **Decided:** the owner confirmed changing in place (2026-11-30).
- **Why:** one grade for one pick on both sites. Parallel fields would let the old and new sites disagree until the cutover.
- **Cost:** the old Draft tab's rookie figures change, and its method note needs rewording (task 1.6).
- **Alternative:** new fields beside the old ones. Rejected for the disagreement above.

### 2. Expected WAR From the Pick Value Groups
A rookie pick's group is its round and the third of the round its slot falls in (`pick_values.group_of` or the same rule). Expected WAR is the sum of the group's season means over the window's seasons so far, with a season in progress multiplied by the share of its regular-season weeks played. A pick outside rounds 1 to 3 has no expected WAR and no Hit or Bust.
- **Why:** the owner's "lines follow the WAR curves". The margin is fixed at 1.0 WAR; the expectation is what moves.
- **Unlucky** keeps its rule over the longer window: `window_for()` already sums games and injured games over `rules.window` seasons.

### 3. New Fields per Rookie Pick
- `track`: one entry per season of the window so far, `{season, war, expected, gap}`, cumulative, to 0.01.
- `career`: `{war, own, expected, gap, through}`: every roster, the drafting Manager's roster, expected over the seasons since the draft (up to the eight the curves hold), and the latest stored season.
- `trade`: the transaction ID, on any pick whose `user` differs from its `slot_user` and whose trade is found.
- The file gains `classes`: per class `{season, picks, war, expected, gap, best}` and `managers` per class, for leagues with rookie drafts.
- Summary rows gain `steals`, `reaches`, `hits`, `busts` and `war_gap_total`.
- **Own-roster WAR** comes from the roster-WAR records already built in the same run, not from a second calculation.

### 4. A Traded Pick's Trade Comes From the Trades Export
`export.py` runs the trades export before the draft export and hands its result to `draft_export()`. A pick's trade is the side whose assets hold a drafted pick with the same season and Player and whose Manager made the pick.
- **Why:** the trades export already resolves which pick became which Player. Doing it in the page would load `trades.json` (324 kB) on the Drafts tab.
- **Table columns** (4.14.10.5): Pick, Manager, Player, Position, ADP Rank, Steal or Reach, WAR, Slot WAR or Expected WAR, the difference, Hit or Bust, Games Played; an earlier rookie draft adds one column per window season and Career WAR.

### 5. The State Comes From the Data, Not a Switch
`history-drafts.js` works out one of three states for the shown draft:
- **before:** no played week in the draft's season (from the league file's weeks, as Season does);
- **games:** a played week, and the draft is a redraft draft or this season's rookie draft;
- **earlier:** a rookie draft of a season before the current one.
The state picks the cell's foot, the shading and the sections shown. Layout tests set each state through `tests/layout/history_states.py` by editing the files the page loads.

### 6. Address Keys
`draft` (season), `dview` (`table`; absent means the board), `dmgr` (Manager ID) and `picks` (comma-separated pick labels). They are cleared when the visitor leaves the tab, like the Trades keys. `season` and `mgr` stay the Record Book's.

### 7. Charts Drawn as SVG by One Module
`history-draft-charts.js` exports three pure functions returning SVG text: the cell graph, the selected picks chart and the scatter. No chart library is loaded for them.
- **Why:** the shapes are a few lines and dots; the cell graph is drawn up to 36 times per board. The Trades tree set the same precedent.
- **Colour:** shades and lines use the existing blue and red tokens and the Manager colours; any new pairing is added to `tests/test_colour_contrast.py`. Lines meet 3:1, text 4.5:1. The Manager band's text takes whichever of the two ink tokens gives 4.5:1 on that Manager's colour.

### 8. Selecting Picks
A cell is a button (`aria-pressed`); pressing it adds or removes the pick from `picks=`. The chart lists the selection as removable chips with a Clear button. A seventh selection is refused with a line of text. The chart is not drawn below 700 px, where each list row already carries its own graph.

### 9. Phone Layout
Below 700 px the board and table give way to the map (a single image-role element with a text alternative naming the draft, not a control), the Manager picker and one list. The list's rows hold the same pills, figures and, for an earlier rookie draft, the graph.

### 10. Measures Explained
The Trades tab's header explanation pattern is reused as it is; it is lifted into a shared module in next-players, not here. `drafts-graded.html` follows `trades-scored.html`.

### 11. Loading
`draft.json` loads when the Drafts tab opens (`loadDrafts()`, as `loadTrades()`); Overview never fetches it. The league file and Manager colours are already loaded by the shell.

## Risks / Trade-offs

- **The old site's rookie grades change** → the proposal marks it; the note's rewording goes to the owner before `site-copy --apply`.
- **Round-and-third groups are coarse** (1.01 and 1.04 share an expectation) → accepted; the pick values are built that way, and the explanation page says so.
- **Most groups past round 1 expect less than zero WAR**, so a late pick who holds a roster spot grades about level → explained on the page.
- **Redraft traded picks mostly lack a trade** (4 of 20) → the tag shows as text; why the 2021 and 2022 trades are missing is noted for a later look.
- **Three seasons of history are needed for a settled grade**; the 2024 to 2026 classes show a moving grade → by design.
- **A larger `draft.json`** → about 4 short entries per rookie pick; redraft is unchanged apart from summary counts.

## Migration Plan

Build and deploy as usual; `draft.json` is derived on every build. Rollback is a revert of the commit. The old Draft tab keeps working because field names are unchanged.

## Open Questions

None blocking. Recorded for later: why 16 traded redraft picks from 2021 and 2022 have no stored trade.
