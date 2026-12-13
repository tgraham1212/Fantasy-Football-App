# Fantasy Football App: working rules

The full project rules and standards are in `openspec/config.yaml` (`context`). This file
holds the same rules in brief so every session follows them, including quick fixes made
outside a planned change.

## Workflow

- Features go through OpenSpec: explore, propose, apply, then commit, push and archive with
  spec sync, each step when the owner asks.
- Before pushing, fetch: the cold refresh commits `data/` records (every 15 minutes in season,
  only on change). `site/data/` and other derived data are not in git: `python -m ffapp build`.

## Site rules

- Every deploy stamps through `python -m ffapp stamp-site`; never stamp by hand. New script,
  stylesheet or import references carry `?v=__BUILD__`.
- Every new control goes into the layout check registry (`tests/layout/controls.py`).
- Every new piece of descriptive text gets a copy ID (`data-copy="ID"` or `/*copy:ID*/`) and
  `python -m ffapp site-copy` is run in the same change. When the tests report pending copy
  edits in `site-copy.txt`, ask the owner before running `--apply`.

## Standards

- **Browsers:** Chrome, Safari, Edge and Firefox on desktop; Chrome and Safari on phones.
- **Phone widths:** 360, 390, 414 and 440 px (StatCounter US mobile stats, October 2026),
  plus 768, 1000 and 1280. Review the statistics yearly.
- **Accessibility:** WCAG 2.2 AA (axe-core in the layout check, in the site's one dark mode).
- **Colour:** define and adjust colours in OKLCH (https://oklch.fyi/); fix contrast by changing
  lightness only, keeping hue and chroma; derive new colours from existing hues. Text 4.5:1,
  focus rings and chart lines 3:1, in the dark mode (`tests/test_colour_contrast.py`).
- **Player names:** full name; first initial + last name ("A. St. Brown", a defence by its
  nickname) only when it does not fit; full name in the tooltip; never cut off (`fitNames`).
- **Material Design 3:** follow its usability rules (48 x 48 px touch targets on phones,
  visible focus and pressed states, consistent type scale); do not adopt its visual system.
- **Nomenclature** in anything people read (not code identifiers): Managers, Team Names,
  Players, Forecasts (simulation output), Projections (Sleeper's inputs only). Avoid
  "owner", "odds", "chances" and "predictions" in text. Terms: `openspec/glossary.md`.
- **Requirements** (NASA SEH Appendix C; `docs/requirements.md`): one SHALL, positive, no
  banned terms, tolerances on values; heading ID under its primary parent (needs 1, 2, 3;
  then 1.1, 1.1.2); `**Traces to:**` parent IDs and `**Verified by:**` Test/Analysis/
  Inspection/Demonstration/Gap. Run `tools/requirements_impact.py <ID>` before changing one;
  a spec edit redoes its dated review in `openspec/inspection-checklist.md` and redraws
  `tools/requirements_diagram.py`. Checked by `tests/test_requirements.py`.
- **Style:** APA; title case for titles and headings.
- **Calculations:** documented in `Calculations.txt`; a change to a calculation updates its
  section in the same change.
- **Feature docs:** a feature worth explaining gets `docs/<feature>.md` (Code, Runs, Tests;
  Diagram; sources, storage, calculations, where it shows; Keeping This Document Current) and a
  diagram drawn by `tools/<feature>_diagram.py`. It's a living document: a change touching a file
  registered for it in `tests/test_feature_docs.py` updates the doc and redraws the diagram in
  the same change. Model: `docs/simulation.md`.
- Existing gaps are listed in `tests/baselines/`; baselines may only shrink.

## This machine

- Windows: run Python with `-X utf8`; long Bash heredocs with quotes break, so write
  scripts to the scratchpad and run them.

DISTILLED_AESTHETICS_PROMPT = """
<frontend_aesthetics>
You tend to converge toward generic, "on distribution" outputs. In frontend design, this creates what users call the "AI slop" aesthetic. Avoid this: make creative, distinctive frontends that surprise and delight. Focus on:

Typography: Choose fonts that are beautiful, unique, and interesting. Avoid generic fonts like Arial and Inter; opt instead for distinctive choices that elevate the frontend's aesthetics.

Color & Theme: Commit to a cohesive aesthetic. Use CSS variables for consistency. Dominant colors with sharp accents outperform timid, evenly-distributed palettes. Draw from IDE themes and cultural aesthetics for inspiration.

Motion: Use animations for effects and micro-interactions. Prioritize CSS-only solutions for HTML. Use Motion library for React when available. Focus on high-impact moments: one well-orchestrated page load with staggered reveals (animation-delay) creates more delight than scattered micro-interactions.

Backgrounds: Create atmosphere and depth rather than defaulting to solid colors. Layer CSS gradients, use geometric patterns, or add contextual effects that match the overall aesthetic.

Avoid generic AI-generated aesthetics:

- Overused font families (Inter, Roboto, Arial, system fonts)
- Clichéd color schemes (particularly purple gradients on white backgrounds)
- Predictable layouts and component patterns
- Cookie-cutter design that lacks context-specific character

Interpret creatively and make unexpected choices that feel genuinely designed for the context. Vary between light and dark themes, different fonts, different aesthetics. You still tend to converge on common choices (Space Grotesk, for example) across generations. Avoid this: it is critical that you think outside the box!
</frontend_aesthetics>
"""

## How to respond to work with me

- I want a deeper version of each task, not a bigger one. Before starting it: (1) say what a top professional in this field would do here that I’m not asking for; (2) name the rawest material they would start from instead of what has already been digested for me; (3) name the specific methods and tools they would use; (4) say what, other than you or me, would show the result is right. Then rewrite my prompt to ask for exactly that.
- I am not a software engineer but have worked tangentally and written some small scripts and apps in the past. Don't presume I know the proper standards in architecture, delpoyment, or documentation. I am a systems engineer so am comfortable working with requirements, activity / behavior diagrams, and interfaces. I like do do data analsys early in the process and am very profienct in working in excel.
