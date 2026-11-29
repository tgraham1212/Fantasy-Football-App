# Implementation Notes

- **2.4 Calculations:** `Calculations.txt` does not list export payload fields. `playoff_weeks` and `colour` are data, not calculations, so there is no calculation change.
- **4.4 Manager colours, colour-blind check** (dataviz `validate_palette.js`, dark mode, card surface `#1d1713`, slot order h1-light, h1-deep ... h6-deep):
  - The canvas values (light L .78 to .86, deep .64 to .66) failed. The light steps sat above the dark chart lightness band (.48 to .70), and h1-light vs h1-deep came out at ΔE 14.1, under the normal-vision floor of 15.
  - Fixed by lightness: light .695, deep .535. Teal moved from hue 185 to 172 so its deep step keeps chroma .11, above the .10 floor.
  - Result on adjacent pairs: every check passes. Worst CVD ΔE is 15.0 (protan, h6-light vs h5-deep), worst normal-vision ΔE is 16.0, and all 12 colours reach at least 3:1 on the card.
  - With all pairs compared, some pairs still read alike (for example h2-deep vs h1-deep for deutan vision). That is expected for 12 colours with no blue or red, so Manager colours always come with the Manager's name (design.md, Risks).
  - These colours are darker than the canvas boards showed. The owner reviews them on `/next/`.
- **8.1 Impact reports** (`tools/requirements_impact.py 9.7.1`, `9.4`, `9.4.4`):
  - **9.7.1.1 Every colour token classified:** unchanged. The new `/next/` check classifies every `next/tokens.css` token (`NEXT_EXEMPT` or a pair).
  - **9.4.1 and 9.4.2:** unchanged. The `/next/` controls are registered and covered (`NEXT_VIEWS` in `COVERAGE_VIEWS`).
  - **9.4.1.1, 9.4.3 and 9.4.3.1:** unchanged. The same stamped local copy and the same code-push run serve `/next/`.
  - **9.4.4.1 Baselines only shrink:** unchanged. No baseline entries were added.
  - **9.4.5 Touch targets:** unchanged. The `/next/` views joined `VIEWS_CHECKED`; the league switch, brand and sheet close button were fixed to reach 48 x 48 px, and the skip link was dropped.
  - None needs a delta beyond 9.7.1, 9.4 and 9.4.4.
- **9.1 Run time:** the full suite passed locally and on the runner. The `next-foundation` deploy itself ran about two hours in one test job. `layout-check-speed` split the layout check into 8 shards, and the next code push (`110f216`, 2026-11-29) took 13:37, within the 20-minute budget.
