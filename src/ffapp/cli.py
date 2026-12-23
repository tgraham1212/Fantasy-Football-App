"""Command-line entry point: ``python -m ffapp <command>``."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from collections.abc import Sequence
from pathlib import Path

from ffapp.config import DEFAULT_CONFIG_PATH, Config, ConfigError, load_config
from ffapp.sleeper import SleeperClient
from ffapp.store import DEFAULT_DATA_ROOT, Store
from ffapp import clock

COMMANDS = ("sync", "projections", "stats", "schedule", "snapshot", "ratings", "replacement", "war", "simulate", "games", "verify-brackets", "export", "refresh", "build", "hot", "site-hash", "hold-tallies", "calibrate", "stamp-site", "site-copy")
log = logging.getLogger("ffapp")
# The cold run's modes, passed by the relay's clock (docs/refresh-modes.md).
REFRESH_MODES = ("full", "quiet", "live", "slate", "offseason", "daily", "manual")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ffapp",
        description="Sleeper league history and Monte Carlo playoff odds.",
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH, help="leagues config (default config/leagues.yaml)")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_ROOT, help="data directory (default data/)")
    parser.add_argument("--site-data", type=Path, default=Path("site") / "data", help="website data directory (default site/data)")
    parser.add_argument("-v", "--verbose", action="store_true", help="debug logging")
    sub = parser.add_subparsers(dest="command", metavar="command", required=True)

    sync = sub.add_parser("sync", help="Pull league history from Sleeper into data/leagues")
    sync.add_argument("--full", action="store_true", help="Re-fetch completed seasons too")

    proj = sub.add_parser("projections", help="Refresh stored player projections")
    proj.add_argument("--backfill", action="store_true", help="Fetch every season in scope, not just the current one")

    stats = sub.add_parser("stats", help="Refresh stored weekly player stats (actual stat lines)")
    stats.add_argument("--backfill", action="store_true", help="Fetch every season in scope, not just the current one")

    sched = sub.add_parser("schedule", help="Store the NFL schedule (kickoffs, game states) for the current and next week into data/nfl")
    sched.add_argument("--all", action="store_true", help="Store every week of the current season")
    sub.add_parser("snapshot", help="Capture ESPN start-percentage snapshots and the player crosswalk into data/espn")
    sub.add_parser("injury-reports", help="Save nflverse's weekly IR, PUP and Out statuses into data/injury-reports")
    sub.add_parser("preseason", help="Make each season's preseason Forecast once its draft is complete (data/preseason)")
    sub.add_parser("history-fetch", help="By hand, once: 2013-2021 Sleeper stats (slimmed) and ESPN season snapshots into data/history for pick values")
    sub.add_parser("age-history-fetch", help="By hand, once: 2009-2012 Sleeper stats (slimmed) into data/history/stats for the Players hub's age curves")
    sub.add_parser("rookie-adp-fetch", help="By hand, once: cache the 2013-2021 DLF rookie ADP pages locally and write data/pick-values/rookie-order.json")
    sub.add_parser("pick-values", help="Build the rookie pick value model from committed records into data/pick-values/model.json")
    sub.add_parser("ratings", help="Rate every manager across all stored seasons and write data/ratings")
    sub.add_parser("replacement", help="Write replacement-level values for every stored season to data/replacement")
    sub.add_parser("war", help="Compute every player's Wins Above Replacement per league-season into data/war")

    sim = sub.add_parser("simulate", help="Run the playoff odds simulation")
    sim.add_argument("--backfill-season", action="store_true", help="Also produce odds for every earlier as-of week of the current season")
    sim.add_argument("--runs", type=int, default=10_000, help="Simulation runs (default 10000)")
    sim.add_argument("--seed", type=int, default=None, help="Random seed (default: derived from league, season and as-of week)")

    games = sub.add_parser("games", help="Update this season's game logs and predictions of record in data/games")
    games.add_argument("--force-records", action="store_true", help="Recompute the record of every final week")
    sub.add_parser("verify-brackets", help="Check bracket logic against every completed season")
    cal = sub.add_parser("calibrate", help="Replay completed seasons and score the odds against what happened")
    cal.add_argument("--runs", type=int, default=10_000, help="Simulation runs per replay (default 10000)")
    cal.add_argument("--seed", type=int, default=None, help="Random seed for every replay (default: derived per league, season and week)")
    cal.add_argument("--residual-scale", type=float, default=None, help="Evaluate this residual scale instead of the configured one; the config file is not changed")
    cal.add_argument("--no-replacement-floor", action="store_true", help="Replay without the replacement-level lineup floor (evaluation only)")
    cal.add_argument("--no-roster-drift", action="store_true", help="Replay without roster drift (evaluation only)")
    sub.add_parser("export", help="Write site/data/*.json for the website")
    refresh = sub.add_parser("refresh", help="The cold run: sync, projections, stats, schedule, snapshot, ratings, replacement, war, simulate, slates, games and export in order")
    refresh.add_argument("--mode", choices=REFRESH_MODES, default="full",
                         help="live skips the simulation (the hot runs own the live forecast); every other mode runs every step")
    refresh.set_defaults(full=False, backfill=False, backfill_season=False, runs=10_000, seed=None)
    build = sub.add_parser("build", help="Rebuild every derived file (ratings, replacement, WAR, odds, game views, site/data) offline from the committed records")
    build.set_defaults(backfill_season=False, runs=10_000, seed=None)
    hot = sub.add_parser("hot", help="The hot run: this week's live scores, forecast and game cards into one bundle file (never changes the data folder)")
    hot.add_argument("--out", type=Path, required=True, help="where to write the bundle JSON")
    hot.add_argument("--runs", type=int, default=10_000, help="Simulation runs (default 10000)")
    site_hash = sub.add_parser("site-hash", help="Print a hash of the site folder that ignores refresh times (deploy only when it changes)")
    site_hash.add_argument("--site", type=Path, default=Path("site"), help="site directory (default site/)")
    sub.add_parser("hold-tallies", help="After git add: unstage ESPN tallies already committed today (UTC), so git keeps one a day")
    stamp = sub.add_parser("stamp-site", help="Before a deploy: stamp script and stylesheet URLs with the site code fingerprint and write version.json")
    stamp.add_argument("--site", type=Path, default=Path("site"), help="site directory (default site/)")
    snap = sub.add_parser("layout-snapshot", help="Build a season phase's frozen site data for the layout check from its pinned records (docs/layout-check.md)")
    snap.add_argument("phase", help="the phase in tests/layout/snapshots/phases.json (regular-season, playoffs, ...)")
    snap.add_argument("--check", action="store_true", help="build afresh and compare key structure with the checked-in snapshot instead of writing it")
    snap.add_argument("--pin", metavar="COMMIT", help="pin the phase to this records commit (and its commit time) before building")
    snap.add_argument("--note", help="with --pin: a note saying what the phase holds")
    snap.add_argument("--root", type=Path, default=Path("."), help="project root (default .)")
    copy = sub.add_parser("site-copy", help="Regenerate site-copy.txt from the site code; --check reports drift and pending edits; --apply writes confirmed edits into the code")
    mode = copy.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="report what is out of sync and exit non-zero if anything is")
    mode.add_argument("--apply", action="store_true", help="write the pending edits in site-copy.txt into the site code (confirm with the owner first)")
    copy.add_argument("--root", type=Path, default=Path("."), help="project root holding site/ and site-copy.txt (default .)")
    return parser


class Context:
    """Shared objects for one CLI invocation."""

    def __init__(self, args: argparse.Namespace, client: SleeperClient | None = None):
        self.args = args
        self.config: Config = load_config(args.config)
        self.store = Store(args.data, names=self.config.manager_names)  # Managers read under their directory names (4.5.13)
        self.client = client or SleeperClient()


# -- commands -----------------------------------------------------------------


def cmd_sync(ctx: Context) -> int:
    from ffapp.sync import sync_all

    report = sync_all(ctx.client, ctx.store, ctx.config, full=ctx.args.full)
    for key, season in report.fetched:
        print(f"synced   {key} {season}")
    for key, season in report.skipped:
        print(f"skipped  {key} {season} (complete)")
    for key, season in report.transactions:
        print(f"saved    {key} {season} transactions")
    for key, message in report.warnings:   # a transactions failure never fails the sync
        print(warning_line("Sync kept stored transactions", f"{key}: {message}"))
    for key, message in report.errors:
        print(f"FAILED   {key}: {message}", file=sys.stderr)
    return 0 if report.ok else 1


def cmd_projections(ctx: Context) -> int:
    from ffapp.projections import refresh_projections

    report = refresh_projections(ctx.client, ctx.store, ctx.config.leagues, backfill=ctx.args.backfill)
    written = sum(1 for r in report.results if r.written)
    added = sum(r.added for r in report.results)
    updated = sum(r.updated for r in report.results)
    print(f"projections: {len(report.results)} weeks checked, {written} written, {added} added, {updated} updated")
    for message in report.errors:
        print(f"FAILED   {message}", file=sys.stderr)
    return 0 if report.ok else 1


def cmd_stats(ctx: Context) -> int:
    from ffapp.stats import refresh_stats

    report = refresh_stats(ctx.client, ctx.store, ctx.config.leagues, backfill=ctx.args.backfill)
    written = sum(1 for r in report.results if r.written)
    added = sum(r.added for r in report.results)
    updated = sum(r.updated for r in report.results)
    print(f"stats: {len(report.results)} weeks checked, {written} written, {added} added, {updated} updated")
    for message in report.errors:
        print(f"FAILED   {message}", file=sys.stderr)
    return 0 if report.ok else 1


def cmd_schedule(ctx: Context) -> int:
    from ffapp.schedule import refresh_schedule

    report = refresh_schedule(ctx.client, ctx.store, all_weeks=getattr(ctx.args, "all", False))
    for season, week in report.written:
        print(f"wrote    {ctx.store.nfl_week_path(season, week)}")
    for message in report.errors:
        print(f"FAILED   schedule {message}", file=sys.stderr)
    write_schedule_summary(ctx)
    return 0 if report.ok else 1


def write_schedule_summary(ctx: Context) -> None:
    """The relay's clock decides the refresh mode from this summary; the workflow uploads it when
    it changed (``summary_changed=true`` in the step outputs)."""
    from ffapp.schedule import schedule_summary, write_summary
    from ffapp.sleeper import SleeperError

    try:
        state = ctx.client.state()
    except SleeperError as exc:
        print(f"FAILED   schedule summary: {exc}", file=sys.stderr)
        return
    changed = write_summary(ctx.store, schedule_summary(ctx.store, ctx.config.leagues, state))
    print(f"summary  {'changed' if changed else 'unchanged'}")
    github_output("summary_changed", "true" if changed else "false")


def github_output(name: str, value: str) -> None:
    output = os.environ.get("GITHUB_OUTPUT")
    if output:
        with open(output, "a", encoding="utf-8") as fh:
            fh.write(f"{name}={value}\n")


def cmd_snapshot(ctx: Context) -> int:
    from ffapp.espn import EspnClient, capture_snapshots, match, refresh_crosswalk, teams_from_stats
    from ffapp.projections import seasons_in_scope
    from ffapp.sleeper import SleeperError

    report = capture_snapshots(EspnClient(ctx.client), ctx.client, ctx.store, ctx.config.leagues)
    for season in report.seasons_written:
        print(f"wrote    {ctx.store.espn_season_path(season)}")
    if report.week_written:
        print(f"wrote    {ctx.store.espn_week_path(*report.week_written)}")
    for message in report.errors:
        print(f"FAILED   snapshot {message}", file=sys.stderr)
    from ffapp.injuries import rostered_players, save_injuries, save_player_details

    try:
        players_payload = ctx.client.players()
        changed = refresh_crosswalk(ctx.client, ctx.store, players_payload)
        state = ctx.client.state()
        saved = save_injuries(ctx.store, state, players_payload)
        details = save_player_details(ctx.store, state, players_payload, rostered_players(ctx.store, ctx.config.leagues))
        from datetime import date

        from ffapp.bios import save_bios

        bios = save_bios(ctx.store, players_payload, state.get("league_season") or state.get("season"), date.today())
        if bios == "saved":
            print(f"wrote    {ctx.store.bios_path()}")
        elif bios == "failed":
            print("FAILED   bios: the Player list was empty or unreadable", file=sys.stderr)
    except SleeperError as exc:
        print(f"FAILED   crosswalk: {exc}", file=sys.stderr)
        return 1
    print(f"crosswalk {'updated' if changed else 'unchanged'}")
    if saved:
        print(f"wrote    {ctx.store.injuries_path(*saved)}")
    if details:
        print(f"wrote    {ctx.store.player_details_path(*details)}")
    crosswalk = ctx.store.read_crosswalk() or {}
    for season in seasons_in_scope(ctx.store, ctx.config.leagues):
        snapshots = [(season, ctx.store.read_espn_season(season))]
        snapshots += [(f"{season} week {w}", ctx.store.read_espn_week(season, w)) for w in ctx.store.espn_weeks(season)]
        teams = teams_from_stats(ctx.store, season)
        for label, snapshot in snapshots:
            if not snapshot:
                continue
            _, unmatched = match(snapshot.get("players") or {}, crosswalk, teams)
            for u in unmatched:
                print(f"unmatched {label}: {u.name} ({u.position}) started {u.started}%")
    return 0 if report.ok else 1


def cmd_injury_reports(ctx: Context) -> int:
    """Save nflverse's past injury reports for the draft grades (an optional refresh step): each
    completed season once, the current season at most once every 20 hours."""
    from ffapp.injury_reports import sync_reports

    seasons = sorted({s for key in ctx.config.leagues for s in ctx.store.seasons(key)})
    live = [s for key in ctx.config.leagues for s in ctx.store.seasons(key)
            if (ctx.store.read_league(key, s) or {}).get("status") != "complete"]
    run = sync_reports(ctx.client, ctx.store, seasons, max(live) if live else None)
    for season in run.saved:
        print(f"wrote    data/injury-reports/{season}.json")
    for warning in run.warnings:
        print(f"FAILED   {warning}", file=sys.stderr)
    return 1 if run.warnings else 0


def cmd_history_fetch(ctx: Context) -> int:
    """By hand, never in a cold run: the history records pick values need."""
    from ffapp.espn import EspnClient
    from ffapp.pick_values import history_fetch

    report = history_fetch(ctx.client, EspnClient(ctx.client), ctx.store,
                           progress=lambda season, weeks: print(f"history  {season}: {len(weeks)} weeks stored"))
    print(f"fetched  {report.weeks} stat weeks, {report.snapshots} ESPN snapshots ({report.skipped} weeks already stored)")
    return 0


def cmd_age_history_fetch(ctx: Context) -> int:
    """By hand, never in a cold run: the seasons before 2013 that only the age curves read."""
    from ffapp.players_hub import early_history_fetch

    fetched, skipped = early_history_fetch(ctx.client, ctx.store, progress=lambda season, weeks: print(f"history  {season}: {len(weeks)} weeks stored"))
    print(f"fetched  {fetched} stat weeks ({skipped} already stored)")
    return 0


def cmd_rookie_adp_fetch(ctx: Context) -> int:
    """By hand, never in a cold run: cache the DLF pages locally, then write the rookie order record."""
    from ffapp.mizelle import CACHE, fetch_pages, write_rookie_order
    from ffapp.pick_values import rookie_order_path

    fetched = fetch_pages(ctx.client)
    record = write_rookie_order(ctx.store)
    print(f"cached   {fetched} new files in {CACHE}")
    print(f"wrote    {rookie_order_path(ctx.store)} ({len(record['classes'])} classes, {len(record['flagged'])} rookies without a Sleeper id)")
    return 0


def cmd_pick_values(ctx: Context) -> int:
    """Build the pick value model from committed records alone (no network)."""
    from ffapp.pick_values import model_path, write_model

    try:
        model = write_model(ctx.store, ctx.config)
    except FileNotFoundError as exc:
        print(f"FAILED   pick-values: {exc}", file=sys.stderr)
        return 1
    for key, g in model["groups"].items():
        print(f"group    {key:10s} value {g['value']:+.2f}  measured {g['measured']:+.2f}  80% {g['range'][0]:+.2f} to {g['range'][1]:+.2f}  picks {g['picks']}")
    print(f"wrote    {model_path(ctx.store)} (through {model['through_season']}, {len(model['flagged'])} flagged rookies)")
    return 0


def cmd_preseason(ctx: Context) -> int:
    """Make every due preseason Forecast (an optional refresh step after replacement): one per
    league-season with a complete draft and no record yet, kept as a record."""
    from ffapp.noise import build_pools
    from ffapp.preseason import due_seasons, make_due

    due = {key: due_seasons(ctx.store, key) for key in ctx.config.leagues}
    if not any(due.values()):
        print("preseason: nothing due")
        return 0
    noise = build_pools(ctx.store, ctx.config)
    failed = False
    for key in ctx.config.leagues:
        made, warnings = make_due(ctx.store, ctx.client, ctx.config, key, noise)
        for season in made:
            print(f"wrote    data/preseason/{key}/{season}.json")
        for warning in warnings:
            print(f"FAILED   {warning}", file=sys.stderr)
            failed = True
    return 1 if failed else 0


def cmd_ratings(ctx: Context) -> int:
    from ffapp.ratings import write_ratings

    failed = 0
    for key in ctx.config.leagues:
        try:
            path = write_ratings(ctx.store, ctx.config, key)
        except (ValueError, FileNotFoundError) as exc:
            print(f"FAILED   {key}: {exc}", file=sys.stderr)
            failed += 1
            continue
        print(f"wrote    {path}")
    return 0 if failed == 0 else 1


def cmd_replacement(ctx: Context) -> int:
    from ffapp.replacement import write_replacement

    failed = 0
    for key in ctx.config.leagues:
        try:
            written = write_replacement(ctx.store, ctx.config, key)
        except (ValueError, FileNotFoundError) as exc:
            print(f"FAILED   {key}: {exc}", file=sys.stderr)
            failed += 1
            continue
        for path in written:
            print(f"wrote    {path}")
    return 0 if failed == 0 else 1


def cmd_war(ctx: Context) -> int:
    from ffapp.war import write_war

    failed = 0
    for key in ctx.config.leagues:
        try:
            report = write_war(ctx.store, ctx.config, key)
        except (ValueError, FileNotFoundError) as exc:
            print(f"FAILED   {key}: {exc}", file=sys.stderr)
            failed += 1
            continue
        for path in report.written:
            print(f"wrote    {path}")
        for message in report.skipped:
            print(f"skipped  {message}", file=sys.stderr)
    return 0 if failed == 0 else 1


def cmd_games(ctx: Context) -> int:
    from ffapp.games import update_games

    failed = 0
    for key in ctx.config.leagues:
        try:
            weeks = update_games(ctx.store, ctx.config, key, force_records=getattr(ctx.args, "force_records", False))
        except (ValueError, FileNotFoundError, KeyError) as exc:
            print(f"FAILED   {key}: {exc}", file=sys.stderr)
            failed += 1
            continue
        print(f"games    {key}: {len(weeks)} week files updated" + (f" ({', '.join(map(str, weeks))})" if weeks else ""))
    return 0 if failed == 0 else 1


def cmd_verify_brackets(ctx: Context) -> int:
    from ffapp.verify import verify_all

    checks = verify_all(ctx.store, ctx.config)
    if not checks:
        print("no completed seasons stored: run `ffapp sync` first", file=sys.stderr)
        return 1
    failed = 0
    for check in checks:
        status = "OK  " if check.ok else "FAIL"
        print(f"{status} {check.league_key} {check.season}  {'; '.join(check.notes)}")
        for mismatch in check.mismatches:
            print(f"       {mismatch}")
        failed += not check.ok
    print(f"{len(checks) - failed}/{len(checks)} completed seasons reproduced")
    return 0 if failed == 0 else 1


def cmd_simulate(ctx: Context) -> int:
    from ffapp.odds import simulate_league

    failed = 0
    for key in ctx.config.leagues:
        try:
            payloads = simulate_league(
                ctx.store, ctx.config, key,
                backfill_season=ctx.args.backfill_season, runs=ctx.args.runs, seed=ctx.args.seed,
            )
        except (ValueError, FileNotFoundError) as exc:
            print(f"FAILED   {key}: {exc}", file=sys.stderr)
            failed += 1
            continue
        for payload in payloads:
            live = payload.get("live")
            where = f"live week {live['week']:2d} ({live['games_final']} of {live['games_total']} games final)" if live else f"as of week {payload['as_of_week']:2d}"
            print(f"odds     {key} {payload['season']} {where}  ({payload['runs']} runs)")
    return 0 if failed == 0 else 1


def cmd_slates(ctx: Context) -> int:
    """Store the live forecast of every slate that has just gone final (data/odds/.../slates_NN.json)."""
    from ffapp.slates import capture_slates

    for key in ctx.config.leagues:
        for slate in capture_slates(ctx.store, key):
            print(f"slate    {key} {slate} stored")
    return 0


def cmd_calibrate(ctx: Context) -> int:
    from ffapp.calibrate import calibration_dir, run_calibration

    scale = ctx.args.residual_scale
    if scale is not None and not scale > 0:
        print("FAILED   calibrate: --residual-scale must be positive", file=sys.stderr)
        return 2

    def progress(league_key: str, season: str, rows: dict) -> None:
        print(f"replayed {league_key} {season}: {len(rows['score_rows'])} team-weeks, {len(rows['game_rows'])} games, {len(rows['season_rows'])} season rows")

    try:
        report = run_calibration(
            ctx.store, ctx.config, runs=ctx.args.runs, seed=ctx.args.seed, scale=scale,
            replacement_floor=not ctx.args.no_replacement_floor, roster_drift=not ctx.args.no_roster_drift, progress=progress,
        )
    except (ValueError, FileNotFoundError) as exc:
        print(f"FAILED   calibrate: {exc}", file=sys.stderr)
        return 1
    if not report["seasons"]:
        print("no completed seasons stored: run `ffapp sync` first", file=sys.stderr)
        return 1
    overall = report["overall"]
    cov = overall["score"]["coverage"]
    print(f"model    replacement floor {'on' if report['replacement_floor'] else 'off'}, roster drift {'on' if report['roster_drift'] else 'off'}")
    print(f"score    80% interval covered {cov['80'] * 100:.1f}% of {overall['score']['team_weeks']} team-weeks (95%: {cov['95'] * 100:.1f}%)")
    for outcome in ("playoffs", "title"):
        s = overall["season"][outcome]
        skill = "n/a" if s["skill"] is None else f"{s['skill']:+.3f}"
        print(f"season   {outcome}: Brier {s['brier']:.4f} vs baseline {s['baseline_brier']:.4f}, skill {skill} ({s['cases']} cases)")
    print(f"wrote    {calibration_dir(ctx.store) / 'report.json'}")
    print(f"wrote    {calibration_dir(ctx.store) / 'report.md'}")
    return 0


def cmd_export(ctx: Context) -> int:
    from ffapp.export import ExportError, export_site

    try:
        # inside `refresh` the site shows this run's start time; last_run.json is only written
        # after the export (the last step) succeeds, so it would still hold the previous run's
        written = export_site(ctx.store, ctx.config, ctx.args.site_data, last_refresh=getattr(ctx.args, "refresh_started", None))
    except ExportError as exc:
        print(f"FAILED   export: {exc}", file=sys.stderr)
        return 1
    for path in written:
        print(f"wrote    {path}")
    return 0


def cmd_refresh(ctx: Context) -> int:
    """The cold run: each step runs only if the one before succeeded.

    ``--mode live`` skips the simulation and the slate forecasts: during games the hot runs own the
    live forecast, and the slate-final run (``--mode slate``) simulates and stores the slate.

    Steps in ``OPTIONAL_STEPS`` may fail without stopping the run (the ESPN snapshot:
    WAR works from the snapshots already stored and the odds must not depend on ESPN);
    the run then ends with a warning naming them, as a workflow annotation under GitHub Actions.
    """
    from datetime import datetime, timezone

    from ffapp.schedule import write_last_run

    started = clock.now()  # stored only once the run succeeds, so a failed run changes nothing
    ctx.args.refresh_started = started  # the export step publishes it as the site's "Updated" time
    skipped: list[str] = []
    mode = getattr(ctx.args, "mode", "full")
    for name, handler in REFRESH_STEPS:
        if mode == "live" and name in LIVE_SKIPS:
            print(f"== {name} (skipped in live mode)")
            continue
        print(f"== {name}")
        code = handler(ctx)
        if code != 0 and name in OPTIONAL_STEPS:
            skipped.append(f"{name} failed (exit {code}); later steps used the data already stored")
            continue
        if code != 0:
            print(f"refresh stopped: {name} failed (exit {code})", file=sys.stderr)
            return code
    write_last_run(ctx.store, started)
    for reason in skipped:
        print(warning_line("Refresh skipped a step", reason))
    return 0


def cmd_build(ctx: Context) -> int:
    """Rebuild every derived file offline from the committed records (a fresh clone, a lost cache)."""
    if not (ctx.store.root / "refresh" / "last_run.json").exists() and getattr(ctx.args, "refresh_started", None) is None:
        # No run on record (the file is rebuilt, not committed): the data is as of its last commit,
        # so the page can still tell an older live bundle from a newer one. A layout snapshot fixes the
        # clock at its records commit's time, which is that same moment (docs/layout-check.md).
        ctx.args.refresh_started = clock.fixed_time() or last_commit_time(ctx.store.root)
    for name, handler in BUILD_STEPS:
        print(f"== {name}")
        code = handler(ctx)
        if code != 0:
            print(f"build stopped: {name} failed (exit {code})", file=sys.stderr)
            return code
    return 0


def last_commit_time(path: Path):
    """The UTC time of the last git commit that touched ``path``, or None outside a git checkout."""
    import subprocess
    from datetime import datetime, timezone

    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cI", "--", "."], cwd=path,
                             capture_output=True, text=True, timeout=30, check=True).stdout.strip()
        return datetime.fromisoformat(out).astimezone(timezone.utc) if out else None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def cmd_hot(ctx: Context) -> int:
    from ffapp.hot import HotError, run_hot
    from ffapp.store import write_json

    try:
        result = run_hot(ctx.client, ctx.config, ctx.store.root, runs=ctx.args.runs)
    except (HotError, ValueError, FileNotFoundError) as exc:
        print(f"FAILED   hot: {exc}", file=sys.stderr)
        return 1
    for note in result.notes:
        print(note)
    from ffapp.hot import bundle_meta

    write_json(ctx.args.out, result.bundle)
    meta = Path(f"{ctx.args.out}.meta")
    meta.write_text(bundle_meta(result.bundle), encoding="ascii")
    print(f"wrote    {ctx.args.out} (hash {result.bundle['hash']}) and {meta}")
    github_output("hash", result.bundle["hash"])
    return 0


def cmd_site_hash(args) -> int:
    from ffapp.stamp import site_hash

    print(site_hash(args.site))
    return 0


def cmd_hold_tallies(args) -> int:
    from ffapp.tallies import hold_tallies

    held = hold_tallies(Path.cwd())
    for path in held:
        print(f"held     {path} (already committed today)")
    return 0


def warning_line(title: str, message: str) -> str:
    """A GitHub Actions warning annotation when running there, a plain warning line otherwise."""
    if os.environ.get("GITHUB_ACTIONS"):
        return f"::warning title={title}::{message}"
    return f"WARNING  {title}: {message}"


REFRESH_STEPS = (
    ("sync", cmd_sync),
    ("projections", cmd_projections),
    ("stats", cmd_stats),
    ("schedule", cmd_schedule),
    ("snapshot", cmd_snapshot),
    ("injury-reports", cmd_injury_reports),
    ("ratings", cmd_ratings),
    ("replacement", cmd_replacement),
    ("preseason", cmd_preseason),
    ("war", cmd_war),
    ("simulate", cmd_simulate),
    ("slates", cmd_slates),
    ("games", cmd_games),
    ("export", cmd_export),
)
OPTIONAL_STEPS = frozenset({"schedule", "snapshot", "injury-reports", "preseason"})
LIVE_SKIPS = frozenset({"simulate", "slates"})
# Offline: no step here may call Sleeper or ESPN.
BUILD_STEPS = (
    ("ratings", cmd_ratings),
    ("replacement", cmd_replacement),
    ("war", cmd_war),
    ("simulate", cmd_simulate),
    ("games", cmd_games),
    ("export", cmd_export),
)

HANDLERS = {
    "sync": cmd_sync,
    "projections": cmd_projections,
    "stats": cmd_stats,
    "schedule": cmd_schedule,
    "snapshot": cmd_snapshot,
    "injury-reports": cmd_injury_reports,
    "preseason": cmd_preseason,
    "ratings": cmd_ratings,
    "replacement": cmd_replacement,
    "war": cmd_war,
    "simulate": cmd_simulate,
    "games": cmd_games,
    "verify-brackets": cmd_verify_brackets,
    "export": cmd_export,
    "refresh": cmd_refresh,
    "build": cmd_build,
    "hot": cmd_hot,
    "calibrate": cmd_calibrate,
    "history-fetch": cmd_history_fetch,
    "age-history-fetch": cmd_age_history_fetch,
    "rookie-adp-fetch": cmd_rookie_adp_fetch,
    "pick-values": cmd_pick_values,
}


def main(argv: Sequence[str] | None = None, client: SleeperClient | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )
    if args.command == "stamp-site":  # needs no league config
        from ffapp.stamp import stamp_site
        print(f"stamped {args.site} with {stamp_site(args.site)}")
        return 0
    if args.command == "site-hash":  # needs no league config
        return cmd_site_hash(args)
    if args.command == "hold-tallies":  # needs no league config
        return cmd_hold_tallies(args)
    if args.command == "site-copy":  # needs no league config
        return cmd_site_copy(args)
    if args.command == "layout-snapshot":  # builds in its own process from pinned records
        from ffapp.layout_snapshot import run
        return run(args)
    try:
        ctx = Context(args, client)
    except ConfigError as exc:
        print(f"config error: {exc}", file=sys.stderr)
        return 2
    return HANDLERS[args.command](ctx)


def _copy_report(report) -> list[str]:
    lines = []
    for kind, what in (("stale", "code changed, file behind (regenerate)"), ("new", "new in the code (regenerate)"),
                       ("removed", "gone from the code (regenerate)"), ("pending", "edited in site-copy.txt, not yet applied"),
                       ("conflict", "changed in both the code and the file")):
        ids = report.ids(kind)
        if ids:
            lines.append(f"{kind}: {', '.join(ids)}  ({what})")
    return lines


def cmd_site_copy(args) -> int:
    from ffapp import site_copy

    root = args.root
    if args.check:
        report = site_copy.check(root)
        problems = site_copy.coverage_problems(root / "site")
        for line in _copy_report(report) + [f"uncovered: {p}" for p in problems]:
            print(line)
        if report.clean and not problems:
            print(f"{site_copy.COPY_FILE} is in sync ({len(report.statuses)} entries)")
            return 0
        if report.ids("pending", "conflict"):
            print("pending copy edits: confirm with the owner, then run python -m ffapp site-copy --apply")
        return 1
    if args.apply:
        result = site_copy.apply_edits(root)
        print(f"applied: {', '.join(result.applied) or 'none'}")
        for cid, why in result.refused:
            print(f"refused {cid}: {why}")
        for cid in result.deletions:
            print(f"deletion requested for {cid}: not applied; remove it from the code by hand")
        return 1 if result.refused else 0
    report = site_copy.regenerate(root)
    for line in _copy_report(report):
        print(line)
    print(f"wrote {site_copy.COPY_FILE} and {site_copy.LOCK_FILE} ({len(report.statuses)} entries)")
    return 0
