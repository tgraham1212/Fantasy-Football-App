# Design

## Context

See proposal.md (Why). Current state the design builds on:

- **Moves (`src/ffapp/moves.py`, Calc 21):**
  - **Trade sides:** `league_moves` already turns each completed trade into one side per roster, with got and gave Players, picks `(season, round)` and FAAB. Each got Player carries `_move_war(... "added" ...)`: the WAR of his added window with that Manager, starting at the first matchup week at or after the trade and ending before his next move with that Manager.
  - **Missing pieces:** sides carry no transaction id, picks carry no WAR, and exits aren't recorded.
- **Windows (`managers.windows`):** added windows are consecutive weeks on the team, built from weekly matchup rosters. Dynasty windows carry over seasons; redraft windows end with their season.
- **Drafts (`data/leagues/<l>/<s>/draft.json`):**
  - **Pick identity:** a traded pick is identified by `(season, round, original roster_id)`.
  - **Who took whom:** `slot_to_roster_id` gives the original roster's slot, and the draft's picks give who was taken at that slot and by which roster.
  - **Draft order known:** `slot_to_roster_id` is set once the draft order is set.
- **Explore spike (scratchpad `trades_build.py`, real data):**
  - **Counts:** 104 dynasty trades, 133 picks moved, 105 of them used.
  - **Trees:** a league-wide trade graph is one 91-trade knot, so trees must be per side. Branch sizes: 107 sides alone, 42 with 2 trades, and so on up to 15.
  - **Top results:** Gixxersean1 leads net Initial (+23.78 over 27 trades). The most lopsided trade is Sep 21, 2022 (8.25 WAR).
  - **As built (2026-11-28):** the reused move windows match the spike's Initial values (+8.28, Jacobs +6.68). Full Chain is +14.16, not +14.01, because the final pick values (`rookie-pick-values`) replaced the spike's; the 4.13.3 scenario uses +14.16. No 2027 1st now forecasts into the Late third, so the 4.9.9.4.2 scenario uses an Early-third 1st (+3.38).
- **Site colours:** `--team-1` to `--team-12` by ascending roster_id (`app.js assignColors`, `ownerColor(userId)`), with `--former-3` grey for former Managers. Position pills use the `--pos-*` tokens (`.mgr-pill`).
- **Pick values:** `rookie-pick-values` provides `pick_value(season, round, original_roster, as_of)` and the "How Pick Values Work" page.

## Goals / Non-Goals

**Goals:**
- One source of truth for trade asset WAR, shared with the Moves card.
- Live values: everything rebuilt from records each run, with no new record.
- The canvas mockups' layout, with group boxes on desktop and a collapsible tree on phones.

**Non-Goals:**
- No change to what the Moves card shows. Showing pick values there is a later option.
- No FAAB valuation. FAAB in trades is shown as an amount, not WAR (2 dynasty trades and 2 redraft trades include it).
- No trees in redraft.
- No split credit for packages: full credit, chosen by the owner and confirmed after the build (2026-11-28) on the review figures: net Full Chain −49.51 to +56.11 against net Initial −13.01 to +23.23; 12 package entries; most of the spread comes from nested chains, not packages.

## Decisions

1. **Extend `league_moves`, don't duplicate it.**
   - **Each side gains:**
     - `tx` (the transaction id);
     - `roster_id`;
     - for each got Player, `exit` and a `line` (seasons, games, points per game over his added window);
     - for each got pick, `{season, round, from_roster}`.
   - **What `trades.py` does:** groups sides by `tx` and adds pick handling, chains, results, rankings and trees.
   - **Moves card:** the existing output fields keep their names and values, so it's unchanged. A test asserts that the Moves export is identical before and after.
   - **Alternative:** recompute holding windows from the matchup rosters, as the spike did. That risks small disagreements with the Moves card on the same trade.
2. **Points per game in the line:** the mean of `players_points` in the matchups over the window's played weeks (the same weeks WAR counts). Seasons appear as "2022–26", or "2022".
3. **Exits:**
   - **Search:** in time order (`status_updated`), the first completed transaction after the trade that drops the Player from that Manager's roster.
   - **Kinds:** trade means `traded` (to the adding roster's Manager, with `leg`); waiver, free-agent or commissioner means `dropped`. If nothing removed him and he's on the Manager's current roster, the exit is `roster`; otherwise `gone`.
   - **Picks:** a pick traded on before its draft exits `traded`. Once that draft has happened, it also carries `became {player, slot, by}`.
4. **Picks:**
   - **Used pick:** a pick still held by the receiving Manager at its draft resolves to the drafted Player. His added window from week 1 of the draft season is the asset's window, and the asset keeps `pick {season, round, group}`.
   - **Unused dynasty pick:** `pick_value(...)`, carrying `value` and `basis`.
   - **Unused redraft pick:** the mean of `draft.slot_war` over that round's slots, for the league's redraft history.
   - **No model yet:** without the pick value model, unused dynasty picks carry `value: null`, count 0 and are flagged. The page says "no pick value yet".
5. **Chains and trees.**
   - **Nodes:** a side is the node `(tx, uid)`. An edge runs from node A to node B when the Manager traded on an asset from A in trade B. An asset from A includes a used pick's Player and a Player got via an earlier asset of the same chain.
   - **Full Chain:** a depth-first walk with a visited set per root: Initial plus each distinct reachable node's Initial.
   - **Tree export:** the reachable nodes by reference (node ids), each with `gen`, the longest path from the root so lines always run left to right, and `parents [(node, asset index)]`.
   - **Layout on the page:** done in `site/trades.js` from `gen`. Columns are generations; a box's top aligns with its deepest parent asset, packed down each column.
   - **Size:** shared nodes are exported once per league. The file stays small (about 400 nodes).
6. **Results and rankings:**
   - **Result:** `won` when one side's Initial (with unused-pick values) beats every other side's by ≥ 0.5, else `even`. The one 3-team trade compares each side with the best other.
   - **Net per Manager:** own Initial minus the mean of the other sides' Initial, summed over trades. The same for Full Chain.
   - **Superlatives:**
     - most lopsided: the largest gap between best and worst side;
     - largest blockbuster: the largest Σ|Initial|;
     - longest tree: the most nodes;
     - biggest Full Chain;
     - most one-sided partners: the largest |net| for a pair with ≥ 3 trades;
     - most frequent partners: the most trades.
7. **Export:** `site/data/<league>/trades.json` holds `trades[]` (newest first), `nodes{}`, `rankings[]`, `superlatives{}`, `managers{}` (name, team colour index or former), and `pick_values_built` (true/false).
8. **Page (`site/trades.js`):**
   - **Tab:** the fifth `#lg-tabs` button.
   - **Routes:** `#<league>/league/trades`, `#<league>/league/trades/rankings` and `#<league>/league/trades/<tx>` (or `…/<tx>/tree/<uid>`).
   - **History rows:** a list with two side blocks each.
   - **Panel:** below the views, as in the mockup. The side header has INITIAL | FULL CHAIN.
   - **Asset cards:** headshot, name with position pill, seasons, then GP · PPG, WAR, exit chip, and a season-by-season expander (`<button aria-expanded>`).
   - **Pick cards:** an R1/R2/R3 badge.
   - **Wording:** unused picks read "pick value". The word "projected" is reserved for Sleeper's Projections.
   - **Colours:** from the shared `ownerColor`, exposed to the League tabs through app state, as `managers.js` uses it.
   - **Desktop tree:** absolutely placed cards and boxes in a scrollable container, with lines as bordered segments.
   - **Phone tree:** nested lists, each "Traded for N" a real button toggling the child list.
   - **Names:** the site's `fitNames` rule, so names are never cut off.
9. **Contrast:** the chip outlines and box outlines use team colours. They're non-text, so they need 3:1 against the card in both modes. The existing `--team-*` line checks cover the pairs; any that fail get a lightness-only fix.
10. **Feature docs:**
    - **New:** `docs/trades.md` and `tools/trades_diagram.py`, registered for `src/ffapp/trades.py` and `site/trades.js`.
    - **Updated:** `docs/league-records.md` (the `site/league.js` routing) and `docs/requirements.md` (diagrams redrawn).
    - **Unchanged:** `docs/draft.md` and `docs/preseason.md`.

## Risks / Trade-offs

- **[Full credit inflates chains]** → Net Full Chain runs from −49.5 to +57.0 in the spike. The Rankings note says each later trade gets full credit, and the owner reviews after the build.
- **[Move windows start at the first matchup week after a trade]** → Offseason trades start at week 1, and Players flipped before playing show "0 GP" (Diontae Johnson, 2023). The card says "Never played for this team".
- **[Large trees on narrow desktops]** → The tree box scrolls sideways at 768–1240 px. The page body never does.
- **[Pick values change between runs]** → They're live by design. The panel shows the basis ("Late third (forecast)") so a shifted value explains itself.

## Migration Plan

1. Apply after `rookie-pick-values`.
2. Deploy with the export and tab together. Rollback is removing the tab button and the export call; no records change.

## Open Questions

- Whether the Moves card should show pick values for picks in trades. It's a later change; the data will already be in the trades file.
