# Design

## Context

- **The export already holds every input in memory.** `export_site` (`src/ffapp/export.py`) runs `games_export` and then `records_export` for each league:
  - `games_export` returns the season's week files: per game, the scores, `winner`, kickoff `win_prob`, `bracket` and `place`; per team, `actual`, `lineup_choices` and lineup rows with `points`, `projected` and `wpa`.
  - `records_export` returns the league's all-time weekly lists (`high_team`, `low_team`, `low_win`, `high_loss`, `closest`, `blowout`, ...) and the Player lists (`players.best_games` by position). Each entry has its season, week and user.
- **Forecasts by week.** `data/odds/<league>/<season>/asof_NN.json` is committed for every week. Each team has `playoffs` and `title`. As-of week 10 versus as-of week 11 gives the move for week 11.
- **Team News** (`src/ffapp/news.py`, Calculations section 20) set the pattern this change follows: Python exports a story as a type plus named fields; the page turns each type into text with a template that has a copy ID. `Story`, `week_date` and the streak logic there are per Manager. The recap works league-wide, so it reuses the idea, not the code.
- **Site copy** scans `site/*.js` and `site/next/*` and skips files starting with `_` (next-foundation).

## Goals / Non-Goals

**Goals:**
- One module, `src/ffapp/recap.py`, under about 400 lines. Detectors are plain functions over one week's inputs, so each is tested alone.
- No new committed data and no network: the recap is a pure function of the week files, the as-of Forecasts and the records export.

**Non-Goals:**
- Laying out the recap on the Week page or Home (`next-week-final`, `next-home`).
- Recaps for earlier seasons. Those need week files for earlier seasons, which were deferred to just before `next-week-final`. The recap reads only the shape the week files share, so earlier seasons can be added then without changing it.
- The model rewrite and its name-and-number checker.
- ELO swing, Title concentration and Trade milestone findings (proposal, departures).
- Live storylines on Home while games are played. `next-home` may reuse these detectors on a live week.

## Decisions

### 1. Findings as data, text in templates
`recap.py` writes findings and awards as `{kind, users, players, values, score}`. `site/next/recap-text.js` exports `findingText(f, names)` and `awardText(a, names)`. Each returns `{headline, line}` built from templates that carry copy IDs (NX-85 on). Display names come from the league export, by user id, as the Week page already does.

**Why not render the text in Python:** site copy reads only site code, so text written in Python could not be reworded in `site-copy.txt`. Team News already works this way.

**Why not leave the templates for next-week-final:** the recap must be readable as soon as the engine exists, and Home needs the same text, so the templates sit with the engine. `next-week-final` only lays them out.

### 2. Scores and story choice
The finding scores are the formulas in requirements 2.13.1.1 to 2.13.1.7. Each maps "how unusual" onto 0 to 1 with one constant that can be tuned:
- upset: 0.5;
- Forecast move: 50 points;
- clinched or out: 0.3;
- streak: 2 and 10;
- lineup choices: 60;
- close game: 5.0;
- champion: 1.

**Grouping.** Each finding has a lead Manager: the winner for an upset, a close game or the champion, and the Manager themself for the other kinds. Findings are grouped by lead Manager. A group scores `top + 0.5 × second`, its kind is the top finding's kind, and the others are carried as supporting facts.

**Choice.**
- The lead is the highest group, and the stories are the next two.
- Ties break by the higher top score, then the Manager's display name, so the choice is repeatable.
- A week with fewer groups has fewer stories.
- A group whose only finding scores under 0.05 is not a story.

**Templates.** A story's template takes its top kind and adds the second finding as a clause when there is one. For example, the upset template with a Forecast move clause gives "Z28kid86 beat khar432 at 40% and jumped to 84%". Clauses exist for the pairs that read well (upset + Forecast move, streak + Forecast move, lineup choices + upset). Any other pair uses the top kind's template alone.

The constants and formulas go in `Calculations.txt` section 29, "Weekly recap".

### 3. Awards and tags
- **Top score and Lowest score:** from team `actual`, each with the margin to the next score.
- **Best Player:** the starter with the most points, with his Projection and the margin to the next starter.
- **Best lineup choices:** the highest `lineup_choices`, with that Manager's result.
- **Costliest Player:** the starter with the lowest `wpa`, with his points and Projection. Left out when no starter has a `wpa` (2.13.3.1).
- **Closest game:** the smallest margin, with both scores.

**Tags.** An award matches a league record list:
- Top score: `high_team`;
- Lowest score: `low_team`;
- Closest game: `closest`;
- Best Player: `players.best_games` for all positions.

It gets **League record** when that list's first entry is this season and this week, with the same Manager and value. Otherwise, from week 4 on, it gets **Season best** when its value beats every earlier week of the season. The season's earlier weeks come from the week files, so the season best never depends on a top-25 list. Best lineup choices and Costliest Player have no league list, so they can only get **Season best**.

### 4. Record band
- **Records held:** for each weekly list in the records export, `{kind, value, user, week}` when its first entry's season is the current one, with `new: true` when its week is this one.
- **Season-best Player games:** from the starters in the season's week files up to this week: the best overall and at QB, RB, WR and TE, each with `new: true` when it was set this week. Starters only, because the record lists count lineup points.

### 5. Files and pipeline
- **Recap files.** `export_site` calls `recap.season_recaps(weeks, records, forecasts, managers)` after the records export. It writes `site/data/<league>/recaps/week_NN.json` for each week whose `kind` is `final`, plus `recaps/index.json` (`{season, weeks: [..], latest}`).
- **What a file holds:** `season`, `week`, `generated_at`, `lead`, `stories`, `findings` (all, for the check page and later reuse), `awards`, `records_held`, `season_best_players` and `movement`. `movement` is `[{user, before, after}]` in regular-season weeks only.
- **No-change runs.** The file is rewritten only when its content apart from `generated_at` changed, so the cold run's site hash stays quiet on runs where nothing changed (2.13.7).
- **Playoff weeks.** They get a recap without Forecast moves, clinched or out findings, or movement. Upsets and close games use the playoff games. Bye teams are skipped. A consolation or toilet bowl game counts like any other game.

### 6. Recap check page
`site/next/_recap-check.html` loads the league export and every recap in `recaps/index.json`, and prints each week's lead, stories, awards and band through `recap-text.js` as plain text. It isn't linked or styled beyond the tokens. Site copy and the layout check skip it (leading `_`), and `tests/layout/test_recap_text.py` drives it.

### 7. Feature docs
- **New:** `docs/recap.md` (Code, Runs, Tests; Diagram; sources, storage, calculations, where it shows; Keeping This Document Current) and `tools/recap_diagram.py`. Both are registered in `tests/test_feature_docs.py` for `src/ffapp/recap.py` and `site/next/recap-text.js`.
- **Affected:** `docs/next-site.md` gains a line about `recap-text.js` and the check page, and its diagram redraws if `site/next/` files are registered for it. `docs/refresh-modes.md` lists `site/data/<league>/recaps/` as rebuilt by export.

## Risks / Trade-offs

- **[Repetitive voice]** Templates read the same each week. → Two or three wordings per kind, picked by a hash of `(season, week, kind)`, so the choice is repeatable and the text still varies. The model rewrite stays the later fix.
- **[Thresholds feel wrong in practice]** → The check page shows the whole season at once. The constants are named in one place and in Calculations section 29, and the owner can tune them after reading weeks 1 to 11.
- **[Week files missing a value]** A week without kickoff win probability (none so far) would give no upset finding. → Each detector skips a game that is missing its input and never guesses.
- **[Stat corrections change an old recap]** The recap is rebuilt from the records, so a late stat correction can change it. → Accepted. The recap stays true to the stored stats.

## Migration Plan

Additive: new derived files and two new site files. Rollback is a revert. The data folder is unchanged.

## Open Questions

- Whether a League record should outrank the other findings for the lead. On the boards it lives in the band and on the award, not in the lead. That is kept here, and is easy to change after reading the season.
