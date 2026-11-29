"""One-time backfill: each finished week's IR and taxi groups from the git history of rosters.json.

The games step records a week's roster groups only while the week is current (game-predictions
2.6.3). For weeks that finished before that existed, the roster at the week's end is the last
committed rosters.json at or before the week's last kickoff plus 12 hours. That state is known only
when the file's git history had already begun by then; earlier weeks are left without groups (the
export then marks their IR as unknown, week-files 2.11.2.1).

    python -X utf8 tools/backfill_roster_groups.py            # writes, prints each week
    python -X utf8 tools/backfill_roster_groups.py --dry-run  # prints only
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ffapp.games import roster_groups  # noqa: E402
from ffapp.odds import completed_weeks  # noqa: E402
from ffapp.store import Store, read_json, write_json  # noqa: E402

AFTER_LAST_KICKOFF = timedelta(hours=12)


def pick_commit(commits: list[tuple[str, datetime]], at: datetime) -> str | None:
    """The last commit at or before ``at`` (``commits`` oldest first), or None when the history starts later."""
    chosen = None
    for sha, when in commits:
        if when > at:
            break
        chosen = sha
    return chosen


def history(path: str) -> list[tuple[str, datetime]]:
    out = subprocess.run(["git", "log", "--reverse", "--format=%H %cI", "--", path], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [(sha, datetime.fromisoformat(when)) for sha, when in (line.split(" ", 1) for line in out.splitlines() if line.strip())]


def at_commit(sha: str, path: str) -> list[dict]:
    return json.loads(subprocess.run(["git", "show", f"{sha}:{path}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout)


def week_end(store: Store, season: str, week: int) -> datetime | None:
    nfl = store.read_nfl_week(season, week) or {}
    kickoffs = [datetime.fromisoformat(g["kickoff_utc"]) for g in nfl.get("games", []) if g.get("kickoff_utc")]
    return max(kickoffs) + AFTER_LAST_KICKOFF if kickoffs else None


def backfill(store: Store, league_key: str, season: str, *, dry_run: bool = False) -> dict[int, str]:
    """``{week: "filled" | "kept" | "no history"}`` for the season's finished weeks."""
    data = store.read_season(league_key, season)
    rel = f"data/leagues/{league_key}/{season}/rosters.json"
    commits = history(rel)
    report = {}
    for week in range(1, completed_weeks(data.league) + 1):
        path = store.games_path(league_key, season, week)
        record = read_json(path) if path.exists() else None
        if record is None:
            continue
        if record.get("groups"):
            report[week] = "kept"
            continue
        end = week_end(store, season, week)
        sha = pick_commit(commits, end) if end else None
        if sha is None:
            report[week] = "no history"
            continue
        if not dry_run:
            record["groups"] = roster_groups(at_commit(sha, rel))
            write_json(path, record)
        report[week] = f"filled from {sha[:7]}"
    return report


def main(argv: list[str]) -> int:
    store = Store(ROOT / "data")
    for league_key in ("dynasty", "redraft"):
        for week, outcome in backfill(store, league_key, "2026", dry_run="--dry-run" in argv).items():
            print(f"{league_key} week {week:2d}: {outcome}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
