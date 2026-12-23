"""Build simulation inputs from stored data, run the sim, and keep the odds history."""

from __future__ import annotations

import logging
import zlib
from datetime import datetime, timezone

from ffapp.bracket import BracketRules
from ffapp.config import Config
from ffapp.drift import DriftModel, estimate_for_league, model_path
from ffapp.forecast import game_forecasts
from ffapp.live import LiveContext, games_progress, live_lineup, live_week
from ffapp.schedule import Schedule
from ffapp.league import FLEX_ELIGIBLE, owners, resolve_settings, starter_slots
from ffapp.lineup import Candidate, Starter, best_lineup, lineup_points
from ffapp.noise import NoiseModel, build_pools
from ffapp.replacement import rostered_for_week, rostered_now, weekly_level
from ffapp.scoring import record_points
from ffapp.simulate import SimInputs, SimResult, game_stakes, simulate, summarize, upcoming_pairings
from ffapp.standings import pairings, regular_season_records, seed_order
from ffapp.store import SeasonData, Store, write_json

log = logging.getLogger(__name__)


# -- 5.1 as-of ------------------------------------------------------------------


def completed_weeks(league: dict) -> int:
    """Weeks Sleeper has fully scored for this league-season (0 before week 1 ends)."""
    settings = league.get("settings", {})
    rules = BracketRules.from_league(league)
    last_week = rules.week_for_round(rules.rounds)
    return max(0, min(int(settings.get("last_scored_leg") or 0), last_week))


def regular_season_range(league: dict) -> range:
    settings = league.get("settings", {})
    start = int(settings.get("start_week") or 1)
    return range(start, BracketRules.from_league(league).playoff_week_start)


def final_seed_order(data: SeasonData) -> list[int]:
    """Roster IDs from the 1 seed down over the regular season's stored weeks: the playoff seeding
    (Calculations sections 7 and 8)."""
    weeks = [w for w in regular_season_range(data.league) if data.matchups.get(w)]
    return seed_order(regular_season_records(data.matchups, weeks))


def fixed_records(data: SeasonData, as_of: int):
    """Regular-season records after ``as_of`` completed weeks."""
    weeks = [w for w in regular_season_range(data.league) if w <= as_of]
    roster_ids = [int(r["roster_id"]) for r in data.rosters]
    return regular_season_records(data.matchups, weeks, roster_ids=roster_ids)


# -- 5.2 rosters ----------------------------------------------------------------


def rosters_as_of(data: SeasonData, as_of: int, *, current: bool) -> dict[int, list[str]]:
    """Players available to each team.

    Current run: today's roster minus injured reserve and taxi squad.
    Backfilled run as of week N: the roster each team carried into week N+1,
    taken from that week's matchup rows (falls back to the current roster when
    that week is not stored).
    """
    current_rosters = {
        int(r["roster_id"]): [
            str(p)
            for p in (r.get("players") or [])
            if p not in set(r.get("reserve") or []) and p not in set(r.get("taxi") or [])
        ]
        for r in data.rosters
    }
    if current:
        return current_rosters
    rows = data.matchups.get(as_of + 1, [])
    by_roster = {int(t["roster_id"]): [str(p) for p in (t.get("players") or [])] for t in rows}
    return {rid: by_roster.get(rid) or current_rosters[rid] for rid in current_rosters}


# -- inputs -----------------------------------------------------------------------


def floor_for_slot(slot: str, floor: dict[str, float]) -> tuple[str, float]:
    """(position, level) of the replacement player a slot can hold: flex slots take the best eligible position."""
    best_pos, best = None, 0.0
    for pos in FLEX_ELIGIBLE.get(slot, (slot,)):
        level = float(floor.get(pos) or 0.0)
        if best_pos is None or level > best:
            best_pos, best = pos, level
    return best_pos or slot, best


def apply_floor(lineup: list[Starter], slots: list[str], floor: dict[str, float]) -> list[Starter]:
    """Every slot is worth at least the replacement level: a weak or empty slot becomes a free-agent fill."""
    queues: dict[str, list[Starter]] = {}
    for starter in lineup:
        queues.setdefault(starter.slot, []).append(starter)
    floored = []
    for slot in slots:
        starter = queues[slot].pop(0) if queues.get(slot) else None
        pos, level = floor_for_slot(slot, floor)
        if starter is None or starter.projected < level:
            floored.append(Starter(slot, f"FA:{pos}", pos, level))
        else:
            floored.append(starter)
    return floored


def lineup_from_projections(
    projections: dict[str, dict],
    scoring: dict[str, float],
    slots: list[str],
    players: list[str],
    floor: dict[str, float] | None = None,
) -> list[Starter]:
    """Best projected lineup for ``players`` given one week's projections and scoring.

    With ``floor`` ({position: replacement level}), every slot is worth at least the
    replacement level for its position, standing in for the free agent a manager
    would pick up.
    """
    candidates = []
    for player_id in players:
        record = projections.get(player_id)
        if record is None or not record.get("position"):
            continue  # no projection this week: bye, out, or unprojected -> 0 points, never starts over a projected player
        positions = tuple(record.get("fantasy_positions") or [record["position"]])
        candidates.append(Candidate(player_id, record["position"], positions, record_points(record, scoring)))
    lineup = best_lineup(slots, candidates)
    return apply_floor(lineup, slots, floor) if floor is not None else lineup


def forecast_projections(store: Store, season: str, week: int) -> dict[str, dict]:
    """A future week's projections; when they are missing (the rebuilt future weeks were not in the
    build cache), the latest earlier stored week stands in, and the fallback is logged."""
    projections = store.read_projections(season, week)
    if projections:
        return projections
    earlier = [w for w in store.projection_weeks(season) if w < week]
    if not earlier:
        return projections
    log.warning("projections %s week %d missing: using week %d instead", season, week, earlier[-1])
    return store.read_projections(season, earlier[-1])


def replacement_floor_for_week(
    store: Store, config: Config, league_key: str, data: SeasonData, week: int, rostered: set[str]
) -> dict[str, float]:
    """{position: projected replacement level} for one week, from the free agents outside ``rostered``."""
    projections = store.read_projections(data.season, week)
    scoring = resolve_settings(config, league_key, data.league, week)
    levels = weekly_level(projections, scoring, rostered, None, config.simulation.replacement_top_n)
    return {pos: level["projected"] for pos, level in levels.items()}


def projected_lineup(
    store: Store, config: Config, league_key: str, data: SeasonData, week: int, players: list[str]
) -> list[Starter]:
    projections = store.read_projections(data.season, week)
    scoring = resolve_settings(config, league_key, data.league, week)
    return lineup_from_projections(projections, scoring, starter_slots(data.league), players)


def build_inputs(
    store: Store,
    config: Config,
    league_key: str,
    data: SeasonData,
    as_of: int,
    *,
    current: bool,
    replacement_floor: bool = True,
    drift: DriftModel | None = None,
    live: LiveContext | None = None,
) -> SimInputs:
    """Inputs for one run. With ``live``, that week's lineups lock starters who have kicked off
    and score them from their points so far (see ffapp.live)."""
    rules = BracketRules.from_league(data.league)
    if not rules.supported():
        raise ValueError(f"{league_key} {data.season}: unsupported bracket ({rules.playoff_teams} teams)")
    team_ids = sorted(int(r["roster_id"]) for r in data.rosters)
    fixed = fixed_records(data, as_of)
    schedule = {}
    for week in regular_season_range(data.league):
        if week <= as_of:
            continue
        pairs = [(int(a["roster_id"]), int(b["roster_id"])) for a, b in pairings(data.matchups.get(week, []))]
        if not pairs:
            raise ValueError(f"{league_key} {data.season}: no schedule stored for week {week}")
        schedule[week] = pairs
    rosters = rosters_as_of(data, as_of, current=current)
    future_weeks = [w for w in list(schedule) + [rules.week_for_round(r) for r in range(1, rules.rounds + 1)] if w > as_of]
    rostered = rostered_now(data) if current else rostered_for_week(data, as_of + 1)
    slots = starter_slots(data.league)
    starters: dict[int, dict[int, list[Starter]]] = {rid: {} for rid in rosters}
    strength: dict[int, dict[int, float]] = {}
    floors: dict[int, dict[str, float]] = {}
    for week in future_weeks:
        projections = forecast_projections(store, data.season, week)
        scoring = resolve_settings(config, league_key, data.league, week)
        floor = None
        if replacement_floor:
            levels = weekly_level(projections, scoring, rostered, None, config.simulation.replacement_top_n)
            floor = {pos: level["projected"] for pos, level in levels.items()}
            floors[week] = floor
        strength[week] = {}
        live_rows = {}
        if live is not None and week == live.week:
            live_rows = {int(r["roster_id"]): r for r in data.matchups.get(week, [])}
            sched = Schedule(store, data.season)
            crosswalk = store.read_crosswalk() or {}
        for rid, players in rosters.items():
            if rid in live_rows:
                lineup = live_lineup(
                    live_rows[rid], slots, players, projections, scoring, sched, week, live.at, crosswalk,
                    lambda open_slots, available: lineup_from_projections(projections, scoring, open_slots, available, floor),
                )
            else:
                lineup = lineup_from_projections(projections, scoring, slots, players, floor)
            starters[rid][week] = lineup
            strength[week][rid] = lineup_points(lineup)
    real_points = {}
    for round in range(1, rules.rounds + 1):
        week = rules.week_for_round(round)
        if week <= as_of:
            real_points[week] = {int(t["roster_id"]): float(t.get("points") or 0.0) for t in data.matchups.get(week, [])}
    return SimInputs(
        league_key=league_key,
        season=data.season,
        completed_weeks=as_of,
        rules=rules,
        team_ids=team_ids,
        fixed=fixed,
        schedule=schedule,
        starters=starters,
        real_points=real_points,
        strength=strength,
        floors=floors,
        drift=drift,
    )


# -- 5.6 odds history --------------------------------------------------------------


def default_seed(league_key: str, season: str, as_of: int) -> int:
    return zlib.crc32(f"{league_key}:{season}:{as_of}".encode())


def simulate_as_of(
    store: Store,
    config: Config,
    league_key: str,
    data: SeasonData,
    as_of: int,
    *,
    current: bool,
    noise: NoiseModel,
    runs: int = 10_000,
    seed: int | None = None,
    replacement_floor: bool = True,
    drift: DriftModel | None = None,
    live: LiveContext | None = None,
) -> tuple[SimInputs, SimResult, dict]:
    """Simulate one league-season as of ``as_of`` completed weeks; nothing is stored.

    Returns the inputs, the raw result (with per-week simulated scores) and the
    odds payload that ``run_as_of`` would store. ``drift`` None turns roster drift off.
    """
    inputs = build_inputs(store, config, league_key, data, as_of, current=current, replacement_floor=replacement_floor, drift=drift, live=live)
    seed = default_seed(league_key, data.season, as_of) if seed is None else seed
    result = simulate(inputs, noise, runs=runs, seed=seed)
    owner_of = owners(data.users, data.rosters)
    stakes = game_stakes(result, inputs.schedule, inputs.rules.playoff_teams)  # what each game is worth (1.1.9.4)
    teams = []
    for row in summarize(result):
        rid = row["roster_id"]
        rec = inputs.fixed[rid]
        owner = owner_of.get(rid)
        teams.append(
            {
                **row,
                "stakes": stakes.get(rid),
                "user_id": owner.user_id if owner else None,
                "display_name": owner.display_name if owner else None,
                "team_name": owner.team_name if owner else f"Roster {rid}",
                "wins": rec.wins,
                "losses": rec.losses,
                "ties": rec.ties,
                "points_for": round(rec.points_for, 2),
                "points_against": round(rec.points_against, 2),
            }
        )
    teams.sort(key=lambda t: (-t["playoffs"], -t["title"], -t["proj_wins"]))
    payload = {
        "league_key": league_key,
        "season": data.season,
        "as_of_week": as_of,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "runs": runs,
        "seed": seed,
        "residual_scale": float(getattr(noise, "scale", 1.0)),
        "model": {
            "replacement_top_n": config.simulation.replacement_top_n,
            "replacement_floor": replacement_floor,
            "roster_drift": drift is not None and not drift.identity,
            "drift": None if drift is None else drift.to_dict(),
        },
        "simulated_weeks": sorted(inputs.schedule) + [w for w in inputs.playoff_weeks if w not in inputs.real_points],
        "teams": teams,
        "games": game_forecasts(inputs, result, data),
        "upcoming": upcoming_pairings(result, sorted(inputs.schedule)),
    }
    if live is not None:
        final, total = games_progress(store, data.season, live.week)
        payload["live"] = {"week": live.week, "games_final": final, "games_total": total, "at": live.at.isoformat(timespec="seconds")}
    return inputs, result, payload


def run_as_of(
    store: Store,
    config: Config,
    league_key: str,
    data: SeasonData,
    as_of: int,
    *,
    current: bool,
    noise: NoiseModel,
    runs: int = 10_000,
    seed: int | None = None,
    replacement_floor: bool = True,
    drift: DriftModel | None = None,
    live: LiveContext | None = None,
) -> dict:
    """Simulate one league-season as of ``as_of`` completed weeks and store the results.

    A live run (the next week has kicked off) writes the league's live result and leaves the
    as-of result frozen; any other run writes the as-of result and removes a stale live result.
    """
    _, _, payload = simulate_as_of(
        store, config, league_key, data, as_of, current=current, noise=noise, runs=runs, seed=seed,
        replacement_floor=replacement_floor, drift=drift, live=live,
    )
    if live is not None:
        store.write_live(league_key, data.season, payload)
        log.info("odds %s %s live week %d (as of week %d): %d runs", league_key, data.season, live.week, as_of, runs)
    else:
        store.write_odds(league_key, data.season, as_of, payload)
        if current and store.delete_live(league_key, data.season):
            log.info("odds %s %s: live result removed", league_key, data.season)
        log.info("odds %s %s as of week %d: %d runs, seed %d", league_key, data.season, as_of, runs, payload["seed"])
    return payload


def current_season(store: Store, league_key: str) -> str | None:
    seasons = store.seasons(league_key)
    return seasons[-1] if seasons else None


def simulate_league(
    store: Store,
    config: Config,
    league_key: str,
    *,
    backfill_season: bool = False,
    runs: int = 10_000,
    seed: int | None = None,
    now: datetime | None = None,
) -> list[dict]:
    """Run the current as-of point for a league (and, optionally, every earlier one this season).

    When the next week has kicked off by ``now``, the current run is a live run (see run_as_of)."""
    season = current_season(store, league_key)
    if season is None:
        raise ValueError(f"{league_key}: nothing synced yet")
    data = store.read_season(league_key, season)
    as_of = completed_weeks(data.league)
    drift = estimate_for_league(store, config, league_key)
    write_json(model_path(store, league_key), {**drift.to_dict(), "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    payloads = []
    if backfill_season:
        for earlier in range(0, as_of):
            noise = build_pools(store, config, exclude_after=(season, earlier))
            payloads.append(run_as_of(store, config, league_key, data, earlier, current=False, noise=noise, runs=runs, seed=seed, drift=drift))
    noise = build_pools(store, config)
    now = now or datetime.now(timezone.utc)
    week = live_week(store, data, as_of, now)
    live = LiveContext(week=week, at=now) if week is not None else None
    payloads.append(run_as_of(store, config, league_key, data, as_of, current=True, noise=noise, runs=runs, seed=seed, drift=drift, live=live))
    return payloads
