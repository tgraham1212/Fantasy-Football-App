# Implementation Notes

- **4.1 Timing on the runner** (owner's report, 2026-11-29; first push after the split, `110f216`):
  - The whole code-push run took **13:37**. The longest layout shard was **#1, at 12:10**, setup included.
  - Before the split, the single test job ran about two hours.
  - With 8 shards the run is within the 20-minute budget with about 6 minutes to spare, so N stays at 8.
  - Per-test durations (`--durations`) were not collected. The longest shard is well under budget, so the file-weighted fallback isn't needed. Add shards if a later run passes about 18 minutes.
- **Local check before the push:** the non-browser tests took 7.6 minutes, and shard 8 of 8 took 6.6 minutes (the whole browser suite takes 54 minutes in one process on the owner's Windows machine).
