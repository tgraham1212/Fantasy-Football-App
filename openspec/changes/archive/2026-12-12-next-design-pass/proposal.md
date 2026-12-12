# Proposal

## Why

Four parts of the redesigned site read as plain text or leave the page half empty: an All Trades row is words
with a blank middle, the trade page's header is small and set to one side, a game card's starter dots look the
same for a Player who is playing and one who has finished, and an early week's recap table holds a few columns
beside a large blank. The owner chose a treatment for each from the Design Pass Mockup on 2026-12-12; this
change builds those choices before the cutover.

## What Changes

- **All Trades rows:** a two-sided trade places one Manager at each end with what he got, each Player with a
  position pill, and between them the result in words ("Willy won by 1.81") over a bar that leans to the winner
  in his colour. A trade of three or more sides keeps today's stacked sides and chips.
- **Trade page header:** each Manager's name is large at his end, his Initial WAR is the largest number with
  Full Chain WAR beneath it, and the result in words and the same balance bar sit between the sides.
- **Trade tree cards:** each card is edged in the colour of the Manager the trade was made with and headed by
  that trade's Initial WAR, and each column is headed by a running total. The lines keep today's style and
  rules. The phone tree is unchanged.
- **Starter marks on game cards:** a ring before a Player's game, a pulsing dot while he plays (still under
  reduced motion), and a tick once he has finished.
- **Recap season table:** the Season page's Week by Week layout: the weeks played through the recap's week,
  then each later regular-season week as a dashed cell naming the opponent.

Nothing in the data pipeline changes: every value shown is already in the trades file, the week files and the
schedule file. The leaders strip and the recap's top Players are a separate change (`next-leaders`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `history-page`: the All Trades row (4.14.9.3) and the trade page header (4.14.9.5.4) change; new requirements
  cover the balance bar, rows and headers of three or more sides, the tree card's head and the column running
  total.
- `week-page`: the game card's starter marks (2.12.1.1) and the recap's season table (2.12.7.5) change; new
  requirements cover the three states of a starter mark and its stillness under reduced motion.

## Impact

- **Pages:** `site/next/history-trades.js`, `site/next/history-trade.js`, `site/next/history-trades-text.js`,
  `site/next/history-trades.css`; `site/next/week.js`, `site/next/week-recap.js`, `site/next/week.css`. The
  recap view reads `schedule.json`, which the Season page already loads.
- **Tests:** `tests/layout/test_next_history_trades.py`, `tests/layout/test_next_week.py`,
  `tests/layout/test_next_week_final.py`; colour pairs in `tests/test_colour_contrast.py` if a new pairing
  appears.
- **Docs and standards:** `docs/next-site.md` and its diagram; site copy IDs for the new text; reviews of
  `history-page` and `week-page` in `openspec/inspection-checklist.md`; the requirements diagrams.
- **Not affected:** the classic site, the data files, `Calculations.txt` (no calculation changes; the running
  total is a sum of values already published).
