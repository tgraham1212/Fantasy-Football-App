# Notes

## Task 1.4: The Live Bundle

`hot.run_hot` calls `games.update_games` (which builds the baseline) and then bundles the files that
`export_site` wrote (`hot.bundle_files`). The live bundle therefore carries `kickoff_hist` and the bench
`clock` through the same export as the deployed files; nothing else had to change. Confirmed by reading
`src/ffapp/hot.py` (lines 80 to 170), 2026-12-11.

## Task 8.1: Whole Check (2026-12-11)

- Unit suite: 984 tests passed in 8.2 minutes.
- Layout check: 1,958 tests passed in three browsers in 22.1 minutes (6 shards; target 20, so 2.1 over; under the
  24-minute mark at which a seventh shard is proposed).

## Task 8.2: Local Build Against the Mockup (2026-12-11)

The site was rebuilt and the game view opened at 390 and 1280 px for a finished week (week 13) and the fixture's
live states. The live week 14 file carries `kickoff_hist`. `data/games/*/2026/week_14.json`, which the build
touched, were reverted. Differences from the mockup:

- The playing or Final tag sits on the line under the name, where the kickoff time stands before the game,
  not beside the name: beside the name it squeezed names at phone widths.
- Bench and taxi rows show no kickoff time (as before this change).
- All four lines of the kickoff chart carry a name and value; the mockup named the two score lines only.
- The scoreboard has no Live pill of its own; the week's title carries the Live badge (2.12.4.1). The mockup
  showed one. Not in this change's requirements: raised with the owner.
- A Player with no win probability added shows no bar in his name cell below 1200 px.
