# Design

## Context

See proposal.md for the motivation. The Player's file lists honours as one record for each season and kind. `site/next/player-cards.js` draws that list twice: as medals above the name and as chips in the Summary card, both through one line of text ("2021 Championship MVP", copy NX-910). The two labels for a week without a game are in `site/next/player-text.js` (NX-1044, NX-1104).

## Goals / Non-Goals

**Goals:**
- One chip for each honour in the Summary card, its seasons together.
- One wording for a week without a game.

**Non-Goals:**
- The medals above the name, the League Journey and the stored honours are unchanged.
- No change to the honour names.

## Decisions

1. **Group on the page, not in the build.** The chips are grouped from the honours list when the card is drawn. The file keeps one record for each season, which the medals and the journey still need. Alternative: write a grouped list in the build; rejected, because it stores the same facts twice.
2. **Two-digit seasons, always.** "'21, '24 Championship MVP", and "'21 Championship MVP" for one win (owner, 2026-12-11), so every chip reads alike. Seasons are in ascending order, joined by a comma and a space. The league's records start in 2014, so two digits name one season each.
3. **Straight apostrophe.** The redesigned site's text files hold no curly apostrophes; "'21" and "didn't" use the plain character to match.
4. **Order by first season won,** ties kept in the file's order. This matches today's reading order as closely as a grouped list can.
5. **New line of text, new copy ID.** The grouped chip is a new template with its own copy ID; NX-910 stays for the medals, whose accessible names keep the full season (3.9.2.2).
6. **Sentence case for the label:** "Bye or didn't play" (owner, 2026-12-11), like "Played while listed" beside it. The Game Log drops "on record" and uses the same words.
7. **Feature docs affected:** `docs/player-profile.md` (health states wording, the Summary card's honours). `player-cards.js` is registered for it, so the diagram is redrawn in the same change.

## Risks / Trade-offs

- [A chip grows wider with each season] → the most seasons of one honour in the stored data is three; chips wrap inside the card today (`overflow-wrap: anywhere`), and the text fit test runs with that Player at every standard width.
- [Changing copy text leaves pending edits in `site-copy.txt`] → the two labels are changed in the code and `python -m ffapp site-copy` is run in the same change; nothing is applied from the text file.
