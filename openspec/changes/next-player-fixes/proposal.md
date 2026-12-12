# Proposal

## Why

Two items from the owner's clean-up list for the redesigned Player page (2026-12-11). The Summary card repeats an honour once for each season it was won, so a Player with three titles shows three chips that differ only by year. The label for a week without a game reads "Bye or no game", which the owner finds unclear.

## What Changes

- The Summary card's Honours list shows one chip for each honour, with the seasons it was won together in two-digit form: "'21, '24 Championship MVP". A single win reads the same way: "'21 Championship MVP".
- Chips are ordered by the first season each honour was won.
- The medals above the Player's name stay as they are: one medal for each honour and season (3.9.2.2).
- The label for a week without a game reads "Bye or didn't play" in both places it appears: the key under the health squares (copy NX-1044, today "Bye or no game") and the Game Log row (copy NX-1104, today "Bye or no game on record").

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `player-profile`: 3.9.5 (Summary card) lists honours by honour with their seasons together, in place of by season; 3.9.9.1 (Week not played) names the reason as bye or did not play, in place of no game on record.

## Impact

- Site: `site/next/player-cards.js` (Summary chips), `site/next/player-text.js` (two labels changed, one new line of text with a copy ID), `site-copy.txt` regenerated.
- Tests: `tests/layout/test_next_player.py` (`test_summary_card`, `test_game_log_week_not_played`); the Player page text fit test with the Player who holds the most seasons of one honour (three, in the stored data).
- Docs: `docs/player-profile.md` (the health states and the Summary card) and its diagram.
- Specs: `player-profile` (two requirements changed), its dated review in `openspec/inspection-checklist.md`, the requirements diagrams.
- No change to stored data, the build or any calculation.
