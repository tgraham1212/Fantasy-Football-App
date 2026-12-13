"""Generate next-cutover's disposition table and delta specs from the main specs.

Run from the project root: python -X utf8 openspec/changes/next-cutover/generate_deltas.py (delete specs/ first). Writes openspec/changes/next-cutover/disposition.csv
and openspec/changes/next-cutover/specs/<cap>/spec.md.
"""
import csv, re, sys
from pathlib import Path
sys.path.insert(0, "tools")
import requirements_model as m

ROOT = Path(".")
CH = ROOT / "openspec/changes/next-cutover"
reqs = [r for r in m.load(ROOT) if r.source == "main"]
ids = m.index(reqs)
retired_before = m.retired_ids(ROOT)

CLASSIC = {
    "games-page": "week-page (2.12) and game-card-states (2.10)",
    "league-draft-page": "history-page, Drafts tab (4.14.10)",
    "league-odds-site": "season-page (1.6), home-page (2.14) and next-site (9.9)",
    "league-records-page": "history-page, Record Book tab (4.14)",
    "league-trades-page": "history-page, Trades tab (4.14.9)",
    "manager-pages": "manager-club-page (4.16)",
    "positional-rankings-page": "players-page, Positions charts (3.8.10)",
    "preseason-page": "season-page, Preseason Grades page (1.6.7.1)",
    "strength-of-schedule-page": "season-page, Strength of Schedule page (1.6.4.1)",
    "war-leaderboard-page": "players-page (3.8.5) and player-profile (3.9)",
    "team-news": None,
}

# ---------------- moves: old ID -> new block ----------------
def blk(heading, statement, traces, verified, scenarios, rationale=None):
    out = [f"### Requirement: {heading}", statement, ""]
    if rationale:
        out += [f"**Rationale:** {rationale}"]
    out += [f"**Traces to:** {traces}", f"**Verified by:** {verified}", ""]
    for name, lines in scenarios:
        out += [f"#### Scenario: {name}"] + [f"- **{k}** {v}" for k, v in lines] + [""]
    return "\n".join(out)

MV = "Moved from {old} by next-cutover: the classic page it belonged to is retired, and the data it covers still feeds the site."
MOVES = {
 # games-page -> week-files (keep IDs; primary parent 2 survives)
 "2.2": ("week-files", "2.2", blk("2.2 Games data exported",
   "Each league's site data SHALL include, for every week of the current season, each game's data: teams, Managers, mean points, win probabilities, histograms, lineups, key players, not-playing lists and the Forecast's run time, plus the record, actual scores and winner for finished weeks.",
   "2", "Test: `tests/test_games_export.py::test_export_writes_games_index_and_weeks`; Test: `tests/test_games_export.py::test_export_lineup_views`",
   [("Week files written", [("WHEN", "the export runs in a week of the season"), ("THEN", "the league's site data holds a games index and one file for every week of the current season")])],
   None)),
 "2.2.1": ("week-files", "2.2.1", blk("2.2.1 One week at a time",
   "The Week page SHALL load only the week file it shows.",
   "2.2; 9", "Inspection: the browser's network log on the live site, one week file per week shown on the Week page",
   [("Another week opened", [("WHEN", "a visitor steps to another week"), ("THEN", "the page fetches that week's file and no other week file")])],
   MV.format(old="games-page"))),
 "2.2.2": ("week-files", "2.2.2", blk("2.2.2 Export without games",
   "The export SHALL succeed without game data, leaving the Week page to say that games are not yet available.",
   "2.2", "Test: `tests/test_games_export.py::test_export_without_game_files_has_no_games_entry`",
   [("No game files", [("WHEN", "a league has no game files"), ("THEN", "the export succeeds and the league index has no games entry")])],
   MV.format(old="games-page"))),
 "2.2.3": ("week-files", "2.2.3", blk("2.2.3 Kickoff ranges in the live week file",
   "Each game of the live week's file SHALL carry its kickoff score ranges from the pre-kickoff baseline, in the order of the game's teams.",
   "2.2; 2.9.5.2", "Test: `tests/test_games_export.py::test_live_week_carries_the_kickoff_ranges`",
   [("Live week exported", [("WHEN", "the live week's file is written"), ("THEN", "each game carries both teams' kickoff ranges in the game's team order")])],
   MV.format(old="games-page"))),
 # games-page bracket -> playoff-odds-simulation under 1.1.8 (new IDs)
 "2.1.8": ("playoff-odds-simulation", "1.1.8.4", blk("1.1.8.4 Projected bracket",
   "Until Sleeper sets a playoff week's real pairings, that week's data SHALL carry the projected bracket, the 1 seed's side first and the 2 seed's side last.",
   "1.1.8; 2.12.6.1", "Test: `tests/test_forecast.py::test_projected_bracket_seeds_by_expectation_and_favourite_advances`; Test: `tests/test_forecast.py::test_real_pairings_only_after_the_previous_week_is_final`",
   [("Pairings not yet set", [("WHEN", "a playoff week's previous week is not final"), ("THEN", "the week's data carries the projected bracket, not real pairings")])],
   "Was games-page 2.1.8 (new ID: the Games sub-tab is retired).")),
 "2.1.8.1": ("playoff-odds-simulation", "1.1.8.4.1", blk("1.1.8.4.1 Pairing frequency",
   "Each projected playoff game SHALL carry how often that pairing happened in the simulations.",
   "1.1.8.4", "Test: `tests/test_forecast.py::test_pairing_frequency`",
   [("Projected game", [("WHEN", "a projected playoff game is written"), ("THEN", "it carries the share of simulations in which that pairing happened")])],
   "Was games-page 2.1.8.1; new ID under its moved parent.")),
 "2.1.8.3": ("playoff-odds-simulation", "1.1.8.4.2", blk("1.1.8.4.2 Projected toilet bowl",
   "In a league that plays a toilet bowl, the projected bracket SHALL include the projected toilet bowl games.",
   "1.1.8.4", "Test: `tests/test_forecast.py::test_toilet_bowl_is_projected_and_advances_the_likelier_lower_scorer`",
   [("Toilet bowl league", [("WHEN", "a toilet bowl league's playoff week is projected"), ("THEN", "the projected bracket includes its toilet bowl games")])],
   "Was games-page 2.1.8.3; new ID under its moved parent.")),
 # league-odds-site bottom column -> playoff-odds-simulation under 1.1.9
 "1.3.7": ("playoff-odds-simulation", "1.1.9.6", blk("1.1.9.6 Bottom measure",
   "Each league's site data SHALL carry one bottom measure per team: \"#1 Pick\" (finishing last) for a dynasty league with a consolation bracket, and \"Avoid Loser's Bye\" (finishing outside the bottom two) for every other league.",
   "1.1.9", "Test: `tests/test_export.py::test_bottom_column_follows_league_settings`; Test: `tests/test_export.py::test_avoid_losers_bye_is_one_minus_bottom_two`",
   [("Redraft league", [("WHEN", "a league without a consolation bracket is exported"), ("THEN", "its bottom measure is Avoid Loser's Bye, one minus the bottom-two probability")])],
   None)),
 "1.3.7.1": ("playoff-odds-simulation", "1.1.9.6.1", blk("1.1.9.6.1 Bottom measure named in the data",
   "The exported data SHALL name each league's bottom measure, so that the site applies no league-specific rules.",
   "1.1.9.6", "Test: `tests/test_export.py::test_bottom_column_follows_league_settings`",
   [("Measure named", [("WHEN", "a league is exported"), ("THEN", "its data names its bottom measure and label")])],
   "Was league-odds-site 1.3.7.1; new ID under its moved parent.")),
 # ratings -> manager-ratings (keep 4.1, 4.3 and children; new IDs for 4.2.5, 4.2.6)
 "4.1": ("manager-ratings", "4.1", blk("4.1 ELO in the league data",
   "Each league's site data SHALL carry each team's current rating mean, rounded to a whole number, and its signed change over the last rated week.",
   "4", "Test: `tests/test_export.py::test_export_carries_ratings_when_present`",
   [("Ratings present", [("WHEN", "a league with a rating file is exported"), ("THEN", "each team carries its whole-number ELO and its last-week change")])],
   "Was the classic Forecast table's ELO columns; moved by next-cutover and reworded to the data the Season page reads.")),
 "4.1.1": ("manager-ratings", "4.1.1", blk("4.1.1 ELO before week one",
   "After a season's draft and before its first scored week, the data SHALL carry the preseason (reverted) rating, the base the week-1 change is measured from.",
   "4.1", "Test: `tests/test_export.py::test_preseason_rating_shows_with_no_change_until_week_one`",
   [("Before week one", [("WHEN", "the export runs after the draft and before week 1 is scored"), ("THEN", "each team's ELO is its reverted preseason rating with no change")])],
   MV.format(old="league-odds-site"))),
 "4.1.2": ("manager-ratings", "4.1.2", blk("4.1.2 Empty change",
   "The exported change SHALL be empty when a Manager has only one rated week, before week 1, and when the change is zero.",
   "4.1", "Test: `tests/test_export.py::test_newcomer_with_one_rated_week_has_no_elo_change`",
   [("Newcomer", [("WHEN", "a Manager has one rated week"), ("THEN", "their exported change is empty")])],
   MV.format(old="league-odds-site"))),
 "4.1.4": ("manager-ratings", "4.1.4", blk("4.1.4 No ratings yet",
   "While no rating data exists, the export SHALL leave each team's ELO and change empty.",
   "4.1", "Test: `tests/test_export.py::test_exported_schema`",
   [("No rating file", [("WHEN", "a league has no rating file"), ("THEN", "each team's ELO and change are empty")])],
   MV.format(old="league-odds-site"))),
 "4.3": ("manager-ratings", "4.3", blk("4.3 Rating history exported",
   "Each league's site data SHALL include every Manager's rating history (rating mean and career mean z-score for each rated week, with season and week), display name, and current or former status.",
   "4; 4.1", "Test: `tests/test_export.py::test_export_carries_ratings_when_present`",
   [("History written", [("WHEN", "a league with a rating file is exported"), ("THEN", "each Manager's rating history, name and status are in the data")])],
   MV.format(old="league-odds-site"))),
 "4.3.1": ("manager-ratings", "4.3.1", blk("4.3.1 Export without ratings",
   "The export SHALL succeed without a rating file, leaving the rating history out of the data.",
   "4.3", "Test: `tests/test_export.py::test_exported_schema`",
   [("No rating file", [("WHEN", "a league has no rating file"), ("THEN", "the export succeeds with no rating history")])],
   MV.format(old="league-odds-site"))),
 "4.2.5": ("manager-ratings", "4.3.2", blk("4.3.2 Vacant rosters left out",
   "Only rosters held by a Manager in at least one stored season SHALL appear in the rating history.",
   "4.3", "Test: `tests/test_vacant_owner.py::test_never_owned_stays_vacant`",
   [("Never held", [("WHEN", "a roster had no Manager in any stored season"), ("THEN", "it has no rating history")])],
   "Was league-odds-site 4.2.5 (the classic rating chart); new ID because the chart is retired.")),
 "4.2.6": ("manager-ratings", "4.3.3", blk("4.3.3 Inherited rosters",
   "A roster without a Manager in a season SHALL be counted in the rating history of the Manager who held it before or after.",
   "4.3", "Test: `tests/test_vacant_owner.py::test_owner_quit_before_the_year_ended`; Test: `tests/test_vacant_owner.py::test_vacant_in_the_first_stored_season_takes_the_later_owner`",
   [("Manager quit mid-year", [("WHEN", "a roster's Manager left before the season ended"), ("THEN", "its weeks count in that Manager's rating history")])],
   "Was league-odds-site 4.2.6; new ID because the rating chart is retired.")),
 # war leaderboard export -> player-war under 3.3.8
 "3.2.9": ("player-war", "3.3.8.3", blk("3.3.8.3 WAR data exported",
   "Each league's site data SHALL include, in one file per season with a WAR file, every qualifying Player's name, position, NFL team, Manager, games, points, position stats and WAR, the season's cut and the week it runs through.",
   "3.3.8; 3", "Test: `tests/test_export.py::test_export_writes_war_leaderboards_index_and_walkthrough`",
   [("Season with WAR", [("WHEN", "a league with WAR files is exported"), ("THEN", "each season has a WAR data file with every qualifying Player")])],
   "Was war-leaderboard-page 3.2.9; new ID because the Player WAR sub-tab is retired. The Players and Player pages read the files.")),
 "3.2.9.1": ("player-war", "3.3.8.3.1", blk("3.3.8.3.1 Export without WAR",
   "The export SHALL succeed for a league with no WAR files, leaving the WAR entry out of the league index.",
   "3.3.8.3", "Test: `tests/test_export.py::test_export_without_war_files_has_no_war_entry`",
   [("No WAR files", [("WHEN", "a league has no WAR files"), ("THEN", "the export succeeds and the index has no WAR entry")])],
   "Was war-leaderboard-page 3.2.9.1; new ID under its moved parent.")),
 "3.2.4": ("player-war", "3.3.8.4", blk("3.3.8.4 Manager of a Player-season",
   "The Manager given for a Player-season SHALL be the one whose roster held the Player at the end of that season, or holds the Player now in the season in progress.",
   "3.3.8", "Test: `tests/test_war.py::test_owner_attribution`; Test: `tests/test_war.py::test_build_war_weekly_cut_and_in_progress_owner`",
   [("Traded mid-season", [("WHEN", "a Player changed rosters during a finished season"), ("THEN", "the Player-season is given to the Manager holding the Player at the season's end")])],
   "Was war-leaderboard-page 3.2.4; new ID because the leaderboard is retired.")),
 "3.2.6.1": ("player-war", "3.3.8.5", blk("3.3.8.5 Stat totals",
   "Every stat in the WAR data SHALL be a season total from the stored stat lines, except points allowed per game, the mean over games played.",
   "3.3.8", "Test: `tests/test_war.py::test_stat_totals_sum_and_points_allowed_per_game`",
   [("Defence", [("WHEN", "a defence's season is written"), ("THEN", "its points allowed is the mean per game played and its other stats are totals")])],
   "Was war-leaderboard-page 3.2.6.1; new ID because the leaderboard is retired.")),
 # site-wide -> next-site (keep IDs; parents are needs)
 "9.2": ("next-site", "9.2", blk("9.2 Fits a phone",
   "Every page SHALL fit each tested phone width, down to 360 px, without the page scrolling sideways.",
   "9", "Test: `tests/layout/test_layout.py::test_control_keeps_the_layout`; Test: `tests/layout/test_layout.py::test_wide_fonts_do_not_scroll_sideways`",
   [("Narrowest phone", [("WHEN", "any page opens at 360 px"), ("THEN", "the page does not scroll sideways")])],
   "Moved from league-odds-site by next-cutover; it now covers every page of the site.")),
 "9.3": ("next-site", "9.3", blk("9.3 Public pages",
   "Anyone with the link SHALL be able to view every page without signing in.",
   "9", "Inspection: the live site opened in a private browser window shows every page",
   [("Private window", [("WHEN", "a visitor opens any page in a private window"), ("THEN", "the page shows without a sign-in")])],
   "Moved from league-odds-site by next-cutover.")),
 "11.1": ("next-site", "11.1", blk("11.1 Static site",
   "The site SHALL be static files, with no server code, no sign-in and no calls to Sleeper from the visitor's browser.",
   "11; 12", "Inspection: `site/` holds only HTML, CSS, JavaScript and data files, and its scripts fetch only `site/data/` and the relay",
   [("Scripts fetch", [("WHEN", "the site's scripts are inspected"), ("THEN", "they fetch only the site's data files and the relay")])],
   "Moved from league-odds-site by next-cutover.")),
 "11.1.1": ("next-site", "11.1.1", blk("11.1.1 Works without the relay",
   "Every page SHALL show its published data when the refresh relay is not configured or does not answer.",
   "11.1", "Test: `tests/layout/test_layout.py::test_older_bundle_and_relay_down_are_ignored`",
   [("Relay down", [("WHEN", "the relay does not answer"), ("THEN", "the page shows its published data")])],
   "Moved from league-odds-site by next-cutover; its test now loads the site's pages.")),
}
ID_MAP = {old: new for old, (_, new, _) in MOVES.items() if old != new}

# ---------------- extra retirements in kept specs ----------------
EXTRA_RETIRE = {
 "9.9.1": ("next-site", "The site leaves noindex behind at the cutover: the pages are the site now.", "9.9.17 Open to search"),
 "9.9.2": ("next-site", "There is no other site to share data with; 5.3.4 covers the live bundle on every page.", "site-updates 5.3.4"),
 "9.9.2.1": ("next-site", "There is no other site; 5.3.5 covers the new version note on every page.", "site-updates 5.3.5"),
 "5.3.3.1": ("site-updates", "The refresh note belonged to the dropped Refresh Data button (owner decision for next-cutover).", "week-page 2.12.4.2 Time of the data"),
 "5.4.4": ("manual-refresh", "The Refresh Data button is dropped (owner decision for next-cutover).", "None; the relay stays for the live bundle"),
 "5.4.4.1": ("manual-refresh", "The Refresh Data button is dropped (owner decision for next-cutover).", "None"),
 "5.4.4.2": ("manual-refresh", "The Refresh Data button is dropped (owner decision for next-cutover).", "None"),
 "5.4.4.3": ("manual-refresh", "The Refresh Data button is dropped (owner decision for next-cutover).", "None"),
}

retire_ids = set(EXTRA_RETIRE)
for r in reqs:
    if r.spec in CLASSIC and r.rid not in MOVES:
        retire_ids.add(r.rid)
gone_ids = retire_ids | set(MOVES)   # IDs that leave their spec

# ---------------- hand rewrites of kept requirements ----------------
REWORD = {
 "2.12": dict(statement="The Week tab at `/week.html` SHALL show every game of the shown week with both Managers, their scores and the win probability."),
 "9.4": dict(statement="A browser test SHALL load each page in Chromium at 360, 390, 414, 440, 768, 1000 and 1280 px, and in WebKit and Firefox at 440 and 1280 px, failing when a page scrolls sideways and naming the page, engine and width."),
 "8.3.6.4": dict(scenarios="""#### Scenario: From How Trades Are Scored
- **WHEN** a visitor presses "How Pick Values Work" on `/trades-scored.html`
- **THEN** `/pick-values.html` opens"""),
 "9.9": dict(heading="9.9 Redesigned site at the root",
   statement="The redesigned site SHALL be served at the site root, each page at its own address, from one deploy of `site/`.",
   verified="Test: `tests/test_next_site.py::test_pages_deploy_at_the_root`",
   rationale="The redesign replaced the classic site at the cutover (owner, 2026-12-13), so it takes the addresses visitors already use.",
   scenarios="""#### Scenario: Deploy with both sites
- **WHEN** a deploy uploads `site/`
- **THEN** `/` serves Home and each of the other pages is served at `/<page>.html`, with no `/next/` folder"""),
 "9.4.4": dict(statement="A browser test SHALL run axe-core's WCAG 2.2 A and AA rules on every page and its main views, in Chromium at a phone and a desktop width, in the site's one dark mode, failing on any violation not in a committed baseline and naming the rule, page and element."),
 "9.7.1": dict(statement="For the site's one dark mode, a test SHALL check each text colour token against its backgrounds at 4.5:1, and focus rings and chart lines against the page and card backgrounds at 3:1, naming both tokens and the ratio on failure.",
   verified="Test: `tests/test_colour_contrast.py::test_next_tokens_meet_contrast`; Test: `tests/test_colour_contrast.py::test_next_check_names_site_tokens_and_ratio`"),
 "4.5.13.1": dict(statement="Every page SHALL show a Manager under the directory name wherever it shows that Manager's name, for every stored season and week."),
 "4.5.12": dict(statement="The export SHALL write one Managers file per league holding everything the Managers page draws for every current and retired Manager."),
 "3.8.12": dict(statement="For a league with no hub file, the Players page SHALL state that Player data is not built yet."),
 "7.9": dict(statement="The site SHALL have a calibration page titled \"How Good Are These Forecasts?\", linked from the Season page and Home.",
   verified="Test: `tests/layout/test_next_method_pages.py::test_calibration_linked`"),
 "7.9.2": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_calibration_not_run`"),
 "8.1.1": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_calibration_explains_the_model`"),
 "8.1.2": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_calibration_explains_the_model`"),
 "8.3": dict(statement="The site SHALL have a page titled \"How Pick Values Work\", linked from How Trades Are Scored and How Drafts Are Graded.",
   verified="Test: `tests/layout/test_next_method_pages.py::test_pick_values_linked`"),
 "8.3.1": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_pick_values_page`"),
 "8.3.2": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_pick_value_charts`"),
 "8.3.3": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_pick_values_page`"),
 "8.3.4": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_method_pages_on_phones`"),
 "8.3.5": dict(verified="Test: `tests/layout/test_next_method_pages.py::test_pick_values_not_built`"),
 "5.3.3": dict(statement="When newer deployed data arrives under unchanged site code, the page SHALL redraw the open view in place, keeping the league, the state its address carries and the scroll position.",
   verified="Test: `tests/layout/test_layout.py::test_data_swap_keeps_the_visitors_place`"),
 "5.3.3.2": dict(verified="Inspection: `site/week.js`, a missing week falls back to the index's current week"),
 "5.3.6": dict(statement="The Week page's address SHALL carry the week and the open game, so that a reload or a shared link opens the same place.",
   traces="5.3; 2.12.3.1"),
 "9.8": dict(verified="Test: `tests/layout/test_next_player_links.py::test_linked_names_fit`; Test: `tests/layout/test_next_history_trades.py::test_names_fit`"),
}

# ---------------- block text helpers ----------------
def spec_text(spec):
    return (ROOT / "openspec/specs" / spec / "spec.md").read_text(encoding="utf-8")

def block_of(r):
    lines = spec_text(r.spec).splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == f"### Requirement: {r.heading}")
    end = start + 1
    while end < len(lines) and not lines[end].startswith("### ") and not lines[end].startswith("## "):
        end += 1
    return "\n".join(lines[start:end]).rstrip() + "\n"

NEXT_SUBS = [
 (r"Every page at `/next/`", "Every page"), (r"every page at `/next/`", "every page"),
 (r"Every `/next/` page", "Every page"), (r"every `/next/` page", "every page"),
 (r"On `/next/` pages", "On every page"), (r"Charts on `/next/` pages", "Charts"),
 (r"The `/next/` pages", "The pages"), (r"a `/next/` page", "a page"),
 (r"each `/next/` page", "each page"),
 (r"the `/next/` tokens", "the site's tokens"), (r"the `/next/` page and card backgrounds", "the page and card backgrounds"),
 (r"the `/next/` card and raised", "the card and raised"),
 (r"at `/next/` SHALL", "at `/` SHALL"),
 (r"`/next/([\w.-]+\.html)`", r"`/\1`"),
 (r"`site/next/", "`site/"),
 (r"the `/next/` shell", "the site's shell"), (r"`/next/`", "`/`"), (r"`/next/", "`/"), (r"(?<![\w])/next/", "/"), (r"\b(the|a|any|each) `/` (?=\w)", r"\1 "),
]

def rewrite(r, text):
    out = []
    for line in text.splitlines():
        if line.startswith("**Rationale:**"):
            out.append(line); continue
        if line.startswith("**Traces to:**"):
            parents = [p.strip() for p in line.split(":", 1)[1].replace("**", "").split(";") if p.strip()]
            new = []
            for p in parents:
                p = ID_MAP.get(p, p)
                if p in retire_ids: continue
                if p not in new: new.append(p)
            line = "**Traces to:** " + "; ".join(new)
        elif not line.startswith("### "):
            for a, b in NEXT_SUBS:
                line = re.sub(a, b, line)
        out.append(line)
    return "\n".join(out) + "\n"

def apply_reword(r, text):
    rw = REWORD.get(r.rid)
    if not rw: return text, None
    lines = text.splitlines()
    renamed = None
    if "heading" in rw:
        renamed = (r.heading, rw["heading"]); lines[0] = f"### Requirement: {rw['heading']}"
    if "statement" in rw:
        # statement = lines after heading up to first blank/field
        i = 1
        while i < len(lines) and not lines[i].strip(): i += 1
        j = i
        while j < len(lines) and lines[j].strip() and not lines[j].startswith("**") and not lines[j].startswith("#"): j += 1
        lines[i:j] = [rw["statement"]]
    if "scenarios" in rw:
        k = next(i for i, l in enumerate(lines) if l.startswith("#### Scenario"))
        lines = lines[:k] + rw["scenarios"].strip().splitlines()
    for key, field in (("verified", "Verified by"), ("traces", "Traces to"), ("rationale", "Rationale")):
        if key in rw:
            lines = [f"**{field}:** {rw[key]}" if l.startswith(f"**{field}:**") else l for l in lines]
    return "\n".join(lines) + "\n", renamed

# ---------------- build deltas ----------------
deltas = {}   # spec -> dict(added=[], modified=[], removed=[], renamed=[])
def D(spec): return deltas.setdefault(spec, dict(added=[], modified=[], removed=[], renamed=[]))
rows = []
problems = []

for r in reqs:
    if r.rid in MOVES:
        dest, new_id, text = MOVES[r.rid]
        D(r.spec)["removed"].append((r.heading, f"Moved to {dest} as {new_id} (next-cutover).", f"See {dest} {new_id}."))
        D(dest)["added"].append(text + "\n")
        rows.append([r.rid, r.spec, r.title, "move", dest, new_id, text.splitlines()[0].split(": ",1)[1]])
        continue
    if r.rid in retire_ids:
        if r.rid in EXTRA_RETIRE:
            _, reason, succ = EXTRA_RETIRE[r.rid]
        elif r.spec == "team-news":
            reason, succ = "Team News is dropped (owner decision in the next-cutover explore); its code and the trending step are removed.", "None"
        elif "contrast" in r.verified and "colour_contrast" in r.verified:
            reason, succ = "A contrast check on a classic colour token; the classic stylesheet leaves the deploy at the cutover.", "project-standards 9.7.1 on the site's tokens"
        else:
            reason, succ = "The classic page is retired at the cutover; the redesigned site at the root replaces it.", CLASSIC[r.spec]
        D(r.spec)["removed"].append((r.heading, reason, f"Successor: {succ}." if succ and succ != "None" else "No successor."))
        rows.append([r.rid, r.spec, r.title, "retire", "", "", reason])
        continue
    if r.spec in CLASSIC:
        continue
    old = block_of(r)
    new = rewrite(r, old)
    new, renamed = apply_reword(r, new)
    if new != old:
        D(r.spec)["modified"].append(new + "\n")
        if renamed: D(r.spec)["renamed"].append(renamed)
        why = []
        if r.rid in REWORD: why.append("reworded for the cutover")
        if any(p in gone_ids for p in r.parents): why.append("drops or remaps retired parents " + ", ".join(p for p in r.parents if p in gone_ids))
        if "/next/" in old and "/next/" not in new.split("**Rationale:**")[0]: why.append("addresses lose /next/")
        rows.append([r.rid, r.spec, r.title, "modify", "", "", "; ".join(why) or "text"])
        # checks
        tl = [l for l in new.splitlines() if l.startswith("**Traces to:**")]
        ps = [p.strip() for p in tl[0].split(":",1)[1].replace("**","").split(";") if p.strip()] if tl else []
        if not ps: problems.append(f"{r.rid}: no parents left")
        elif not r.is_need and r.rid and not r.rid.startswith(ps[0] + ".") and r.rid != "9.9":
            problems.append(f"{r.rid}: primary parent now {ps[0]} (was {r.parents[0]})")
        body = "\n".join(l for l in new.splitlines() if not l.startswith("**Rationale:**"))
        if re.search(r"current site|classic|/next/", body, re.I):
            problems.append(f"{r.rid}: still mentions current site/classic")

# new requirements in next-site
NEW = [
 blk("9.9.13 Classic addresses forwarded",
   "The site's root page SHALL open each classic address `#<league>/<page>/<extra>` as the page and address state listed for it in the forwarding table of `docs/next-site.md`, and any other classic address as that league's Home.",
   "9.9; 9", "Test: `tests/layout/test_cutover.py::test_classic_addresses_forward`",
   [("Classic Games week", [("WHEN", "a visitor opens `/#dynasty/games/7`"), ("THEN", "the Week page opens with league dynasty and week 7")]),
    ("Classic default", [("WHEN", "a visitor opens `/#redraft`"), ("THEN", "Home opens for the redraft league")])],
   "Owner decision for next-cutover: forward old links, and the classic default (the Forecasts table) opens Home."),
 blk("9.9.13.1 Manager names in classic addresses",
   "A classic Managers address SHALL open that Manager's club page when its name matches a directory or Sleeper name in the league, and the Managers wall otherwise.",
   "9.9.13; 4.5.13", "Test: `tests/layout/test_cutover.py::test_classic_manager_address`",
   [("Known name", [("WHEN", "a visitor opens a classic Managers address with a current Manager's name"), ("THEN", "that Manager's club page opens")]),
    ("Unknown name", [("WHEN", "the name matches no Manager"), ("THEN", "the Managers wall opens")])]),
 blk("9.9.14 Redesign addresses forwarded",
   "A request for an address under `/next/` SHALL open the same page and query at the site root.",
   "9.9; 9", "Test: `tests/layout/test_cutover.py::test_next_addresses_forward`",
   [("Bookmarked redesign page", [("WHEN", "a visitor opens `/next/week.html?league=dynasty&week=7`"), ("THEN", "`/week.html?league=dynasty&week=7` opens")])],
   "Owner decision for next-cutover: forward both the classic and the `/next/` addresses."),
 blk("9.9.15 Every link resolves",
   "Every link, script, stylesheet and image reference in the deployed site SHALL resolve to a file in the deploy.",
   "9.9; 9", "Test: `tests/test_site_links.py::test_every_reference_resolves`",
   [("Moved files", [("WHEN", "the site is built after the move to the root"), ("THEN", "no page refers to a missing file")])]),
 blk("9.9.16 Classic site kept at a tag",
   "The last classic site SHALL stay runnable from the git tag `classic-site-final`.",
   "9.9; 10", "Inspection: `git checkout classic-site-final`, then `python -m ffapp build` and a local server show the classic Forecasts page",
   [("Tag checked out", [("WHEN", "the tag is checked out and built"), ("THEN", "the classic site runs locally")])],
   "Owner decision in the next-cutover explore: archive, not delete."),
 blk("9.9.16.1 Classic files in the archive folder",
   "The classic site's files SHALL be kept under `archive/classic-site/`, outside the deploy and skipped by the site's scanners and tests.",
   "9.9.16", "Test: `tests/test_next_site.py::test_classic_archive_outside_the_deploy`",
   [("Deploy built", [("WHEN", "the deploy uploads `site/`"), ("THEN", "no classic file is in it")])]),
 blk("9.9.17 Open to search",
   "No page SHALL carry a `noindex` robots tag.",
   "9.9; 9.3", "Test: `tests/test_next_site.py::test_pages_open_to_search`",
   [("Any page", [("WHEN", "any page's head is read"), ("THEN", "it has no noindex robots tag")])],
   "Replaces 9.9.1: the redesign was kept out of search only while it stood beside the classic site."),
]
for t in NEW:
    D("next-site")["added"].append(t + "\n")
    hid = t.splitlines()[0].split(": ",1)[1]
    rows.append([hid.split()[0], "next-site", hid.split(" ",1)[1], "add", "", "", "new for the cutover"])

# ID checks
all_new_ids = [t.splitlines()[0].split(": ",1)[1].split()[0] for _, _, t in MOVES.values()] + [t.splitlines()[0].split(": ",1)[1].split()[0] for t in NEW]
for i in all_new_ids:
    if i in retired_before: problems.append(f"{i}: retired ID reused")
    if i in ids and i not in MOVES: problems.append(f"{i}: ID already used by {ids[i].label}")

# ---------------- write ----------------
for spec, d in sorted(deltas.items()):
    parts = []
    if d["added"]: parts += ["## ADDED Requirements", ""] + d["added"]
    if d["modified"]: parts += ["## MODIFIED Requirements", ""] + d["modified"]
    if d["removed"]:
        parts += ["## REMOVED Requirements", ""]
        for h, reason, mig in d["removed"]:
            parts += [f"### Requirement: {h}", f"**Reason**: {reason}", f"**Migration**: {mig}", ""]
    if d["renamed"]:
        parts += ["## RENAMED Requirements", ""]
        for a, b in d["renamed"]:
            parts += [f"- FROM: `### Requirement: {a}`", f"- TO: `### Requirement: {b}`", ""]
    p = CH / "specs" / spec / "spec.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")

with open(CH / "disposition.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["ID", "Spec", "Requirement", "Action", "Moves to", "New ID", "Why"])
    w.writerows(sorted(rows, key=lambda x: (x[3], x[1], [int(n) if n.isdigit() else 0 for n in x[0].split(".")])))

from collections import Counter
print(Counter(r[3] for r in rows))
print("specs:", len(deltas))
print("\n".join(problems) or "no problems")
