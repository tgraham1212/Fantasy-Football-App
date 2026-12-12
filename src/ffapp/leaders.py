"""Each league's points leaders by position, for every week of the current season and the season so far.

league-leaders 6.4.3.1 to 6.4.3.1.4; docs/leaders.md; Calculations.txt section 36.

Every stored stat line counts, free agents included, scored under the league's scoring in force that week
(``resolve_settings``, player-stats 6.4.3). A list holds the 5 highest at each position the league can start,
ties by name. Each leader says where the Player was: started by a Manager, on a Manager's roster but not started
(bench, taxi and injured reserve alike), or on no roster. The site export writes the file, so the cold build and
the hot run (live-refresh 5.2.3.2) make it by the same code.
"""

from __future__ import annotations

from ffapp.config import Config
from ffapp.league import resolve_settings, starter_slots
from ffapp.odds import current_season
from ffapp.stats import actual_points
from ffapp.store import Store

DEPTH = 5
ORDER = ("QB", "RB", "WR", "TE", "K", "DEF")
FLEX_HOLDS = {"FLEX": ("RB", "WR", "TE"), "REC_FLEX": ("WR", "TE"), "WRRB_FLEX": ("RB", "WR"), "SUPER_FLEX": ("QB", "RB", "WR", "TE")}


def startable_positions(league: dict) -> list[str]:
    """The positions the league's starting slots can hold, in the strip's order (6.4.3.1.1)."""
    held = set()
    for slot in starter_slots(league):
        held.update(FLEX_HOLDS.get(slot, (slot,)))
    return [p for p in ORDER if p in held]


def name_of(record: dict) -> str:
    return " ".join(x for x in (record.get("first_name"), record.get("last_name")) if x) or str(record.get("player_id"))


def where_map(matchups: list, owner_of: dict[int, str | None]) -> dict[str, list]:
    """Player ID -> ["start", uid] or ["bench", uid] for one week's matchups (6.4.3.1.3)."""
    out: dict[str, list] = {}
    for row in matchups or []:
        uid = owner_of.get(int(row.get("roster_id") or 0))
        starters = {str(p) for p in (row.get("starters") or []) if str(p) not in ("0", "")}
        for pid in row.get("players") or []:
            pid = str(pid)
            out[pid] = ["start" if pid in starters else "bench", uid]
    return out


def ranked(points: dict[str, float], info: dict[str, dict], positions: list[str]) -> dict[str, list[tuple[str, float]]]:
    """The DEPTH highest per position, ties by name (6.4.3.1.4)."""
    out = {}
    for pos in positions:
        rows = [(pid, pts) for pid, pts in points.items() if info[pid].get("position") == pos]
        rows.sort(key=lambda r: (-round(r[1], 2), name_of(info[r[0]]), r[0]))
        out[pos] = rows[:DEPTH]
    return out


def entry(pid: str, pts: float, record: dict, where: dict[str, list]) -> dict:
    return {"pid": pid, "name": name_of(record), "team": record.get("team"), "pts": round(pts, 2), "where": where.get(pid, ["fa", None])}


def leaders_export(store: Store, config: Config, league_key: str, current_week: int | None = None) -> dict | None:
    """The league's leaders file, or None without a season or stats."""
    season = current_season(store, league_key)
    if season is None:
        return None
    league = store.read_league(league_key, season) or {}
    stat_weeks = store.stats_weeks(season)
    if not stat_weeks:
        return None
    positions = startable_positions(league)
    owner_of = {int(r["roster_id"]): (str(r["owner_id"]) if r.get("owner_id") else None) for r in store.read_rosters(league_key, season)}
    if current_week is not None:
        stat_weeks = [w for w in stat_weeks if w <= current_week]
    weeks_out: dict[str, dict] = {}
    season_pts: dict[str, float] = {}
    info: dict[str, dict] = {}
    latest_where: dict[str, list] = {}
    for week in stat_weeks:
        scoring = resolve_settings(config, league_key, league, week)
        stats = store.read_stats(season, week)
        where = where_map(store.read_matchups(league_key, season, week), owner_of)
        if where:
            latest_where = where
        points = {}
        for pid, record in stats.items():
            if record.get("position") not in positions:
                continue
            info[pid] = record
            points[pid] = actual_points(record, scoring)
            season_pts[pid] = season_pts.get(pid, 0.0) + points[pid]
        top = ranked(points, info, positions)
        weeks_out[str(week)] = {pos: [entry(pid, pts, info[pid], where) for pid, pts in rows] for pos, rows in top.items()}
    if not latest_where:   # no matchups stored yet: the rosters as they stand
        latest_where = where_map([{"roster_id": r["roster_id"], "players": r.get("players"), "starters": r.get("starters")}
                                  for r in store.read_rosters(league_key, season)], owner_of)
    season_top = {pos: [entry(pid, pts, info[pid], latest_where) for pid, pts in rows] for pos, rows in ranked(season_pts, info, positions).items()}
    week_now = current_week if current_week is not None else max(stat_weeks)
    nfl = store.read_nfl_week(season, week_now) or {}
    started = any((g.get("state") or "scheduled") != "scheduled" for g in nfl.get("games") or [])
    return {"league_key": league_key, "season": str(season), "positions": positions, "current_week": week_now,
            "started": started, "weeks": weeks_out, "season_top": season_top}
