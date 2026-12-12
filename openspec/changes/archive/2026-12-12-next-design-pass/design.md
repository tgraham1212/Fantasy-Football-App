# Design

## Context

See proposal.md for the motivation. The Design Pass Mockup (artifact "Design Pass Mockup", version of
2026-12-12) is the visual reference for every part; the owner's choices were Exchange rows, the scoreboard
header, today's tree lines, starter marks variant C and the Season page's table for the recap.

Current state that shapes the approach:

- `history-trades.js` draws an All Trades row as a link holding the date and one `tl-side` grid per side.
  `history-trade.js` draws the header, the Trade view and the tree; the desktop tree's card sizes are fixed
  constants so that every line's ends are computed from the data alone, without measuring the page.
- `week.js` draws a starter dot as `<i class="dot pos-…">`, filled by class `is-played` when the starter's
  status is not "ahead". The lineup row's status already tells `in_progress` from `final`.
- `week-recap.js` draws the season table from the recap file's `season_table`, which holds played weeks only.
  The Season page draws Week by Week from `schedule.json` through `weekTable()` in `season-tables.js`.
- The dynasty league has 103 two-sided trades and 1 of three sides; margins have a median of 0.88 and a
  largest value of 8.31.

## Goals / Non-Goals

**Goals:**

- Build the five chosen treatments with values the site already publishes.
- Keep every existing behaviour not named in the specs: filters, sorts, links, the phone tree, tree line
  rules, the recap's shading and marks.

**Non-Goals:**

- The leaders strip and the recap's top Players (`next-leaders`).
- Any change to the classic site, the trades export or the recap export.
- A new look for the phone tree's branches or for Trade Results.

## Decisions

1. **One balance-bar helper for the list and the header.** A function in `history-trades.js` returns the
   words and the bar from a trade's two sides; the header imports it. The bar is a track with one fill whose
   width is `min(1, margin / 8)` of a half, anchored at the centre. *Alternative:* scale to the league's
   largest margin. Rejected: the same trade would draw differently per league and after each new trade.
2. **Three or more sides keep today's markup.** The row and the header branch on the number of sides. One
   trade of 104 has three sides; a second layout for it is not worth a design of its own.
3. **The winner's colour fills the bar.** Manager colours are the `--mgr-*` tokens already used for ticks and
   outlines; the bar is a graphic beside the result in words, so the words carry the meaning and the colour
   repeats it. The bar is hidden from assistive technology.
4. **Tree card head inside the fixed sizes.** The card's head row (partner, date, Initial WAR) replaces the
   current title row at the same height, and the running total sits in the existing step header above each
   column, so the line geometry and its tests are untouched. If the larger number needs more height, the head
   height constant changes in one place and the line tests are rerun.
5. **Running total is summed on the page** from each node's `initial` in the tree, by column. It is a display
   sum of published values, so `Calculations.txt` does not change.
6. **Starter marks by status.** `week.js` gives each mark one of three classes from the row's status. The tick
   is drawn in CSS (a mask or two borders) in the position colour, at the dot's 8 px box, so card heights do
   not change. The pulse reuses the playing tag's keyframes; the reduced-motion rule is the same explicit
   `!important` form the Week page already uses, because `shell.css` turns every animation off by default
   under that setting.
7. **The recap table reuses the Season page's cells.** `week-recap.js` keeps drawing played weeks from the
   recap file (its ranks and results are the recap's own) and takes the later weeks' opponents from
   `schedule.json` through `weekTable()`, drawing them with the Season page's dashed-cell markup and styles,
   moved to a shared rule. The Week page adds `schedule.json` to the files it loads for a finished week.
   *Alternative:* add the opponents to the recap file. Rejected: a pipeline change for data the site already
   ships. If `schedule.json` is missing or lacks the season, the table shows played weeks only, as today.
8. **Playoff weeks.** A recap of a playoff week shows the whole regular season and no dashed cells.

**Feature docs affected:** `docs/next-site.md` (Trades, Week cards and the recap sections) and its diagram
from `tools/next_site_diagram.py`. `docs/trades.md` is registered against `history-trades.js` and
`history-trade.js`, so it is reviewed in the same change and updated where it describes the row or header.

## Risks / Trade-offs

- [A long Manager or Player name crowds the exchange row at 360 px] → the sides stack under the bar below
  700 px, and names go through `fitNames`; the names-fit test runs at every phone width.
- [The larger card head moves tree lines] → the fixed-size constants stay the single source; the desktop tree
  and lines-kept-apart tests run after the change.
- [A tick at 8 px is hard to tell from a dot] → check at 390 px in the three browsers; if it fails the eye,
  the mark grows to 10 px with the row gap reduced, keeping the card height.
- [Loading `schedule.json` on the Week page adds a request] → finished weeks only, cached by the build stamp.
- [The layout check grows past its 20-minute target] → five new tests; report the run time and propose a
  seventh shard if it passes 24 minutes.
