# war-by-roster: Apply Notes

## Club Score Decisions (Owner, 2026-11-29)

The owner made these choices from `tools/club_tiers_analysis.py` and a sensitivity analysis.

1. **Season point:** 0.5 per season, prorated by the Player's share of the team's meaningful games (3.3.9.6.3).
   - Meaningful games are the regular season, plus the winners bracket without the 5th place game, plus the toilet bowl without its 3rd and 5th place games.
   - Changing this weight moves rankings the least: 0.25 or 1.0 keeps 23 to 25 of each league's top 25.
2. **Place bonus:** 1.5 / 1.0 / 0.5 for 1st / 2nd / 3rd, times the season share, times the share of the Player's regular-season roster weeks he started (3.3.9.6.4). It was a flat 3 / 2 / 1.
   - **Why scale it:** with a flat bonus, final-week pickups such as Elijah Mitchell (Gixxersean1) and Taysom Hill (micaelaconnors) scored about 3.0 from one week on the roster and made Favorite.
   - **Why halve it:** places made up about 37% of the top 25 scores (WAR 43 to 46%, seasons 18 to 19%). Halving lets WAR lead.
3. **Tier cutoffs, per league:**

   | League | Legend | Icon | Favorite |
   |---|---|---|---|
   | Dynasty | 6.0 | 3.0 | 1.5 |
   | Redraft | 4.0 | 2.5 | 1.5 |

   - **Why per league:** on the final scoring, dynasty's top score is 13.4 (Gibbs with Gixxersean1) and redraft's is 7.0 (Jefferson with corygraham12). A shared 8/4/2 left redraft with no Legends.
   - **Resulting counts** (skill Players; Legends / Icons / Favorites, each Player counted once in his highest tier):
     - Dynasty: 27 / 51 / 74, about 2 Legends per current Manager.
     - Redraft: 26 / 55 / 115. Two of 12 Managers have no Legend.

## Sensitivity Analysis (Before the Changes Above, Flat 3/2/1)

Each row shows the rank correlation with the baseline and how many of the baseline's top 25 stay in the top 25.

| Variant | Dynasty | Redraft |
|---|---|---|
| Season point 0.25 | 0.949, 25/25 | 0.978, 23/25 |
| Season point 1.0 | 0.929, 24/25 | 0.967, 24/25 |
| Places halved | 0.996, 23/25 | 0.998, 20/25 |
| Places doubled | 0.999, 21/25 | 0.999, 18/25 |
| Title only | 0.956, 22/25 | 0.976, 20/25 |
| No places | 0.914, 18/25 | 0.957, 15/25 |
| Started WAR instead | 0.742, 24/25 | 0.851, 23/25 |

## Export

- `site/data/<league>/roster-war.json` is 0.8 MB (dynasty) and 1.0 MB (redraft) as compact JSON, about 110 to 140 kB gzipped.
- For every Player-season in both leagues, the roster credits plus the free-agent share equal the season WAR within 0.01.
