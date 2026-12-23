"""Fetch weekly player projections and keep the latest version of each one.

Storage: ``data/projections/<season>/week_NN.json`` holds ``{player_id: record}``
where a record keeps the raw projected stat line plus the player's position,
name, NFL team, opponent, source company and the source's last-modified time.
Only players with real projections (a ``pts_*`` total in their stats) are kept;
Sleeper returns a row for every player on a roster, most carrying only ADP.

Sleeper removes the total from a Player's row when he is ruled out. A stored Projection whose row
comes back without a total is kept and marked ``withdrawn_at`` (player-projections 6.3.6); a marked
Projection counts as 0 points (``scoring.record_points``). The mark is cleared when a total comes
back, or when the Player's stats show a game played that week.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

from ffapp.scoring import PRECOMPUTED_KEYS
from ffapp.sleeper import SleeperClient, SleeperError
from ffapp.store import Store
from ffapp import clock

log = logging.getLogger(__name__)

REGULAR_SEASON_WEEKS = range(1, 18)
REQUIRED_ROW_KEYS = ("player_id", "season", "week", "stats")


class ProjectionsError(RuntimeError):
    """The projections source returned something other than the expected shape."""


def validate_rows(payload: object, season: str, week: int) -> list[dict]:
    """Check a raw response before anything is written. Returns the rows."""
    if not isinstance(payload, list):
        raise ProjectionsError(f"{season} week {week}: expected a list, got {type(payload).__name__}")
    for index, row in enumerate(payload):
        if not isinstance(row, dict):
            raise ProjectionsError(f"{season} week {week}: row {index} is not an object")
        missing = [k for k in REQUIRED_ROW_KEYS if k not in row]
        if missing:
            raise ProjectionsError(f"{season} week {week}: row {index} is missing {', '.join(missing)}")
        if not isinstance(row["stats"], dict):
            raise ProjectionsError(f"{season} week {week}: row {index} stats is not an object")
        if str(row["season"]) != str(season) or int(row["week"]) != int(week):
            raise ProjectionsError(
                f"{season} week {week}: row {index} is for {row['season']} week {row['week']}"
            )
    return payload


def is_projection(row: dict) -> bool:
    """A row is a projection when the source computed a points total for it."""
    return any(key in PRECOMPUTED_KEYS for key in row.get("stats") or {})


def to_record(row: dict) -> dict:
    player = row.get("player") or {}
    return {
        "player_id": str(row["player_id"]),
        "position": player.get("position"),
        "fantasy_positions": player.get("fantasy_positions") or [],
        "first_name": player.get("first_name"),
        "last_name": player.get("last_name"),
        "team": row.get("team"),
        "opponent": row.get("opponent"),
        "date": row.get("date"),
        "company": row.get("company"),
        "last_modified": int(row.get("last_modified") or 0),
        "stats": row["stats"],
    }


WITHDRAWN = "withdrawn_at"


def changed_beyond_time(old: dict, new: dict) -> bool:
    """True when ``new`` differs from ``old`` in more than Sleeper's ``last_modified`` time, which
    Sleeper bumps without changing values (a touched record is not a new record). The withdrawn
    mark is ours, not Sleeper's, and is left out of the comparison."""
    strip = lambda r: {k: v for k, v in r.items() if k not in ("last_modified", WITHDRAWN)}
    return strip(old) != strip(new)


def is_withdrawn(record: dict | None) -> bool:
    """True for a stored Projection whose points total the source has withdrawn (6.3.6)."""
    return bool(record and record.get(WITHDRAWN))


def played_ids(stats: dict[str, dict]) -> set[str]:
    """The Players of a stored stats week who recorded a game."""
    return {str(pid) for pid, rec in stats.items() if ((rec or {}).get("stats") or {}).get("gp")}


def clear_played_marks(store: Store, season: str, week: int) -> int:
    """Clear the withdrawn mark of every Player who recorded a game that week (6.3.6.3); returns how many."""
    stored = store.read_projections(season, week)
    played = played_ids(store.read_stats(season, week))
    wrong = [pid for pid, rec in stored.items() if is_withdrawn(rec) and pid in played]
    if not wrong:
        return 0
    merged = dict(stored)
    for pid in wrong:
        merged[pid] = {k: v for k, v in stored[pid].items() if k != WITHDRAWN}
    store.write_projections(season, week, merged)
    return len(wrong)


@dataclass
class UpsertResult:
    season: str
    week: int
    added: int = 0
    updated: int = 0
    unchanged: int = 0
    dropped: int = 0
    withdrawn: int = 0
    restored: int = 0
    written: bool = False

    @property
    def kept(self) -> int:
        return self.added + self.updated + self.unchanged


def upsert_week(store: Store, season: str, week: int, rows: list[dict], *, future: bool = False, now: datetime | None = None) -> UpsertResult:
    """Merge one week's rows into the store, keeping only the newest version per player.

    - rows without a points projection are dropped; when a Projection is stored for such a row's
      Player it is kept and marked withdrawn with the refresh time ``now``, unless his stats show
      a game played that week (6.3.6, 6.3.6.3)
    - a row with a points total clears the mark, whether or not its values changed (6.3.6.2)
    - a stored record is replaced only when the incoming ``last_modified`` is newer and a value
      other than ``last_modified`` changed
    - players already stored but absent from ``rows`` are kept
    - a response with no projections at all leaves the stored file untouched
    - ``future`` (a week after the current one) writes to the rebuilt, uncommitted folder; a week
      that has become current is written to the committed folder even when nothing changed
    """
    result = UpsertResult(season=str(season), week=int(week))
    incoming: dict[str, dict] = {}
    without_total: set[str] = set()
    for row in rows:
        if not is_projection(row):
            result.dropped += 1
            without_total.add(str(row["player_id"]))
            continue
        incoming[str(row["player_id"])] = to_record(row)
    if not incoming:
        return result

    stored = store.read_projections(season, week)
    merged = dict(stored)
    for player_id, record in incoming.items():
        existing = stored.get(player_id)
        if existing is None:
            merged[player_id] = record
            result.added += 1
        elif record["last_modified"] > int(existing.get("last_modified") or 0) and changed_beyond_time(existing, record):
            merged[player_id] = record
            result.updated += 1
            result.restored += is_withdrawn(existing)
        elif is_withdrawn(existing):
            merged[player_id] = {k: v for k, v in existing.items() if k != WITHDRAWN}
            result.restored += 1
        else:
            result.unchanged += 1
    to_mark = [pid for pid in sorted(without_total - set(incoming)) if pid in stored and not is_withdrawn(stored[pid])]
    if to_mark:
        played = played_ids(store.read_stats(season, week))
        stamp = (now or clock.now()).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        for pid in to_mark:
            if pid not in played:
                merged[pid] = {**stored[pid], WITHDRAWN: stamp}
                result.withdrawn += 1
    promote = not future and bool(merged) and not store.projections_path(season, week).exists()
    if result.added or result.updated or result.withdrawn or result.restored or promote:
        store.write_projections(season, week, merged, future=future)
        result.written = True
    return result


def fetch_week(client: SleeperClient, season: str, week: int) -> list[dict]:
    """Fetch and validate one season-week. Raises SleeperError or ProjectionsError."""
    payload = client.projections(season, week)
    return validate_rows(payload, season, week)


@dataclass
class RefreshReport:
    results: list[UpsertResult] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def current_week(client: SleeperClient, season: str) -> int | None:
    """The NFL's current week when ``season`` is under way (Sleeper's NFL state), else None."""
    try:
        state = client.state()
    except SleeperError:
        return None
    if str(state.get("season") or "") != str(season) or state.get("season_type") not in ("regular", "post"):
        return None
    return int(state.get("week") or 0) or None


def refresh_season(client: SleeperClient, store: Store, season: str, weeks=REGULAR_SEASON_WEEKS, *, current: int | None = None) -> RefreshReport:
    """Fetch every week of a season, then write. A failure anywhere writes nothing for that season.

    Weeks after ``current`` are future weeks: rebuilt each run and never committed."""
    report = RefreshReport()
    fetched: dict[int, list[dict]] = {}
    for week in weeks:
        try:
            fetched[week] = fetch_week(client, season, week)
        except (SleeperError, ProjectionsError) as exc:
            report.errors.append(f"{season} week {week}: {exc}")
            log.error("projections %s week %s failed: %s", season, week, exc)
            return report
    for week, rows in fetched.items():
        result = upsert_week(store, season, week, rows, future=current is not None and week > current)
        report.results.append(result)
        log.info(
            "projections %s week %02d: +%d ~%d =%d (dropped %d, withdrawn %d, restored %d)%s",
            season, week, result.added, result.updated, result.unchanged, result.dropped, result.withdrawn, result.restored,
            "" if result.written else " unchanged",
        )
    return report


def seasons_in_scope(store: Store, league_keys) -> list[str]:
    """Every season any configured league has stored, oldest first."""
    seasons: set[str] = set()
    for key in league_keys:
        seasons.update(store.seasons(key))
    return sorted(seasons)


def refresh_projections(client: SleeperClient, store: Store, league_keys, *, backfill: bool = False) -> RefreshReport:
    seasons = seasons_in_scope(store, league_keys)
    if not seasons:
        report = RefreshReport()
        report.errors.append("no stored league seasons: run `ffapp sync` first")
        return report
    targets = seasons if backfill else seasons[-1:]
    total = RefreshReport()
    for season in targets:
        part = refresh_season(client, store, season, current=current_week(client, season))
        total.results += part.results
        total.errors += part.errors
    return total
