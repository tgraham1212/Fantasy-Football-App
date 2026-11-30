# next-history-b: Apply Notes

## Choices Made During Apply

- **Tree card sizes:** 300 px cards 100 px apart, not the board's 330 and 110, so a three-step tree fits the page column at 1280 px without scrolling (design.md, decision 6).
- **Lines to a far column** (new requirement 4.14.9.5.3.5): a line to a trade more than one step on drops below the cards and comes back up in the last gap. The current site's routing, which this was ported from, let such a line run behind a card and merge with another line into the same trade. The first build showed this on the week 10, 2022 tree.
- **Short second lines in the tree:** a tree card shows "2024 3rd" and "No games here" where the Trade view shows "2024 3rd, traded before the draft" and "Never played for this team". The exit chip beside it already says Traded or Dropped, and the long text did not fit 300 px.
- **Measure explanations:** the Net Initial WAR and Net Full Chain WAR headers are themselves the buttons (4.14.9.7 reworded), which gives a 48 px target in a 62 px phone column.
- **Former Managers in Trade Results:** every Manager's name there filters All Trades, so a former Manager's History card still opens from Overview's standings only (design.md, decision 10).
- **Kept:** redraft assets held to the season's end read "Kept" (added to 4.14.9.5.1's list of exits).
- **The Longest Tree on a phone:** the trade cards wrap to two columns, each a 48 px link. The PH-Trades board drew a strip of squares; squares that open a trade would be under 48 px.
- **A trade reached from two assets:** the note under the second reads "Also went into the week 1, 2024 trade above".
- **`trades-scored.js`:** a five-line module that points the page's back link at the shown league.
- **No rebuild:** the trades export did not change, so `python -m ffapp build` was not run; the pages were checked against the files built on 2026-11-30.

## Checks

- **Before the proposal:** every completed trade in the stored Sleeper transactions (104 dynasty, 13 redraft), read without the app's code, matches `trades.json` on count, season and Managers, except two 2023 dynasty trades by a roster with no Manager in the stored roster file, which the site credits to DeekBurg.
- **Task 6.2, the same trades on both sites** (a script reading each page's own numbers; the two pages share the file but not the drawing code). All five match the file and each other on every side's Initial WAR, Full Chain WAR and result:

| Trade | Sides (Initial, Full Chain) | Result |
|---|---|---|
| Week 10, 2022 (Gixxersean1, corygraham12) | (8.60, 10.50), (1.11, 1.02) | Won, Lost |
| Week 2, 2022 (alwaysflexin, MattCyg) | (8.32, 14.39), (0.03, −0.78) | Won, Lost |
| October 27, 2022, three teams | (3.95, 2.93), (1.16, 4.02), (0.64, −0.19) | Won, Lost, Lost |
| A trade with a pick not yet used | (3.08, 3.08), (0.48, 0.48) | Won, Lost |
| The newest redraft trade | (0.35), (0.33) | Even, Even |

## Owner Notes on the First Build (2026-11-30)

- **Trade and Tree switch:** centred on its own row.
- **Trade view:** one table in place of the cards, every row one height, seasons in shared columns (design.md, decision 12).
- **Trees always show:** a side with nothing traded on gets a tree of one card. The first build drew nothing for it, because the file gives such a side an empty tree.
- **Wider tree:** the section spans the window less 32 px a side (1,856 px in a 1,920 px window).
- **Side switch** stands where "Where X's Side Went" was; the section keeps a spoken label for screen readers.
- **"Who Has Won the Trades"** is now **Trade Results**.
- **Optimizations chosen:** the History test helper no longer loads the page twice for the unchanged state (done here). The shared list and explanation pieces go into next-players. A browser-free test of the tree layout is on the before-cutover list. One Manager file, with name overrides, becomes its own change.

## Optimizations Noticed (Not Made)

Raised with the owner on 2026-11-30 with cost and benefit; none is needed for this change to work.

1. **Share the list and explanation pieces.** The filter-and-sort list and the "?" header explanation are written for Trades alone. Players (next-players) and the Manager pages will want the same. Lifting them into a shared module when the second page needs them is about an hour and keeps the three pages behaving alike.
2. **Test the tree layout without a browser.** `treeLayout()` is plain arithmetic, but its only tests start a browser (about 10 seconds each). A Node test would run in under a second and could try every tree in both leagues. The project has no script test runner yet, so the cost is setting one up (about an hour, plus a line in the workflow).
3. **One Manager index.** Manager names, colours and current flags are repeated in `trades.json`, `records.json`, `managers.json` and the league export, and the page merges them. One shared file would remove the merging, but it changes four exports and the old site reads them too. Best left to the cutover.
4. **Split `trades.json`.** The tab needs about a quarter of the file (11 of 32 kB compressed); asset detail is only needed once a trade opens. The saving is about 20 kB on one tab, against a backend and spec change. Not worth it at this size.
5. **Trade lookups.** The pages find a trade by scanning the list. With 104 trades the cost is too small to measure; a lookup table would be ten lines if the league ever had thousands.
6. **Double page loads in the History tests.** The shared test helper opens the page, then reloads it with the state's files, even for the unchanged state. Skipping the reload there would cut the History tests' run time by roughly a third (about a minute), for a five-line change to the helper.
