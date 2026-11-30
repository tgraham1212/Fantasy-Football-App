# next-history-a: Apply Notes

## Choices Made During Apply

- **Layout views** (task 5.2): the views are `next-history-dynasty`, `next-history-records`, `next-history-players` (with a Manager filter set) and `next-history-card`.
  - No separate phone view was added, because every view is already checked at every width, phones included.
  - The existing `next-history` view stays on redraft.
- **Season on a phone** (1.6.14): a Manager's name on a phone is the 48 px button that opens the Standings row, and a link can't sit inside a button. So the opened row of a former Manager carries a "History card" link. On wider screens, the name itself links.
- **Record Book row marks:** gold marks a rank-1 entry rather than whatever row comes first, so a filtered list never shows a non-record in gold. The season and "New this week" tags sit on the line under the name, because the four-column board is too narrow for a separate tag column.
- **Manager bests for game records:** biggest blowout counts only the winner. Highest and lowest combined and closest game count both Managers in the game (Calculations.txt section 23).
- **Phone standings:** fixed column widths and names that wrap. A wide font (Verdana) at 360 px had pushed the table 30 px past the screen.

## Checks

- **Build:**
  - Dynasty best season WAR starts with Christian McCaffrey, 3.21 in 2025 for khar432.
  - His career WAR is 10.37 (2022 to 2026).
  - Josh Jacobs's 2022 season names alwaysflexin and 1 other.
- **Independent cross-checks before the proposal:**
  - The raw game CSV matches the top team records.
  - `records.json` championships and `roster-war.json` titles agree on every top-25 title holder.

## Owner Notes on the First Build (2026-11-29)

**Changes made:**
- **Champions** run oldest first from left to right on desktop, with the season in progress last. On a phone they stay newest first.
- **Record Book rows:**
  - tags stay inside each row, and the gold row has room above and below;
  - Top 25 opens at its first row.
- **Players view:** Career WAR swaps places with Best game on a bench, so the three career lists share the second row.
- **Filters fill the lists.** A season, Manager or position filter fills each list and its Top 25 with the matching entries, still showing league ranks (position ranks for a position). This replaces the greyed "own best" row.
  - The build writes these lists to `record-book.json`, about 1.4 MB per league (about 150 kB compressed), which only the Record Book loads.
- **Career lists under a Manager:** career points, career WAR and titles count for the Manager who gained the most of them with the Player. Ties go to the Manager with more weeks of him on the roster.

**Owner decision:** career lists ignore the season filter and say "All seasons".

## After Review (2026-11-30)

- **Rank column:** each list's rank column widens to its longest rank, so three- and four-digit ranks under a filter no longer run into names. The History tests check this in the Top 25 dialog.
- **Phone touch targets:** the season and kind buttons, the Manager filter and former Managers' names in the standings are now 48 px.
- **Former names in Record Book rows** are plain grey text. Their card opens from the Overview standings, because a 48 px link would not fit the 52 px two-line rows.

