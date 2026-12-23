"""Home's states for the layout check (home-page 2.14; next-home design.md, decision 10).

Each state is the league's real files, edited: the games index's current week, that week's file with an
NFL scoreboard block (next-site 9.9.9.2) read a minute ago, and where needed the league export (stakes),
records.json (a champion) or the preseason file. ``install_home(page, state)`` serves the edited files
and reloads Home.
"""

from __future__ import annotations

import copy
import json
from datetime import timedelta

from tests.layout.controls import LEAGUE
from tests.layout.snapshot import site_data, snapshot_now

STATES = ("board", "ahead", "preseason", "playoffs", "offseason")


def _read(rel: str) -> dict:
    return json.loads((site_data() / rel).read_text(encoding="utf-8"))


def scoreboard(state: str, minutes_ago: float = 1.0) -> dict:
    at = snapshot_now() - timedelta(minutes=minutes_ago)
    games = [{"away": "NYJ", "home": "NE", "kickoff_utc": "2026-11-29T18:00:00+00:00", "state": state},
             {"away": "GB", "home": "DET", "kickoff_utc": "2026-11-29T21:25:00+00:00", "state": "scheduled"}]
    return {"fetched_at": at.isoformat(timespec="seconds"), "games": games}


def _index_at(current: int, all_final: bool = False) -> dict:
    gi = _read(f"{LEAGUE}/games/index.json")
    gi["current"] = current
    for w in gi["weeks"]:
        w["kind"] = "final" if all_final or w["week"] < current else "current" if w["week"] == current else "upcoming"
    return gi


def _week(n: int, nfl_state: str | None, kind: str = "current") -> dict:
    week = _read(f"{LEAGUE}/games/week_{n:02d}.json")
    week["kind"] = kind
    if nfl_state:
        week["nfl"] = scoreboard(nfl_state)
    return week


def stakes_for(playoffs: float) -> tuple[float, float]:
    """Synthetic but consistent stakes: a win adds and a loss takes away 12 points, within 0 and 1."""
    return round(min(1.0, playoffs + 0.12), 4), round(max(0.0, playoffs - 0.12), 4)


def board_week() -> int:
    """The week the "board" state shows: the current one, held at the last regular-season week, because in the
    playoffs Home draws the playoffs state instead (2.14.8) and the board's Playoff Forecast chart is gone."""
    return min(_read(f"{LEAGUE}/games/index.json")["current"], _read(f"{LEAGUE}.json")["regular_season_weeks"])


def ahead_week() -> int:
    """The week the "ahead" state looks at: the next one, held at the last regular-season week, because a playoff
    week has no stakes and no look-ahead stories (2.14.5.1)."""
    return min(_read(f"{LEAGUE}/games/index.json")["current"] + 1, _read(f"{LEAGUE}.json")["regular_season_weeks"])


def league_with_stakes(week: int) -> dict:
    league = _read(f"{LEAGUE}.json")
    for t in league["teams"]:
        win, loss = stakes_for(t["playoffs"])
        t["stakes"] = {"week": week, "opponent": 0, "win": win, "loss": loss}
    return league


def files_for(state: str) -> dict[str, dict]:
    """Data path (under data/) -> edited JSON for one Home state."""
    if state == "board":
        current = board_week()
        return {f"{LEAGUE}/games/index.json": _index_at(current), f"{LEAGUE}/games/week_{current:02d}.json": _week(current, "in_progress")}
    if state == "ahead":
        current = ahead_week()
        return {f"{LEAGUE}/games/index.json": _index_at(current), f"{LEAGUE}/games/week_{current:02d}.json": _week(current, "scheduled"),
                f"{LEAGUE}.json": league_with_stakes(current)}
    if state == "preseason":
        return {f"{LEAGUE}/games/index.json": _index_at(1), f"{LEAGUE}/games/week_01.json": _week(1, "scheduled")}
    if state == "playoffs":
        return {f"{LEAGUE}/games/index.json": _index_at(16), f"{LEAGUE}/games/week_16.json": _week(16, "in_progress")}
    if state == "offseason":
        records = copy.deepcopy(_read(f"{LEAGUE}/records.json"))
        league = _read(f"{LEAGUE}.json")
        champ = max(league["teams"], key=lambda t: t["title"])
        records["champions"] = [c for c in records["champions"] if str(c["season"]) != str(league["season"])] + [{
            "season": league["season"], "champion": champ["user_id"], "team_name": champ["team_name"],
            "record": {"wins": champ["wins"], "losses": champ["losses"], "ties": 0}, "points": champ["points_for"]}]
        return {f"{LEAGUE}/games/index.json": _index_at(17, all_final=True), f"{LEAGUE}/records.json": records}
    raise ValueError(state)


def route_home(page, state: str, extra: dict[str, dict] | None = None) -> dict[str, dict]:
    files = {**files_for(state), **(extra or {})}

    def handler(body):
        return lambda route: route.fulfill(status=200, json=body)

    for path, body in files.items():
        page.route(f"**/data/{path}", handler(body))
    return files


def install_home(page, state: str, extra: dict[str, dict] | None = None) -> dict[str, dict]:
    """Serve one state's files and reload Home; returns the files served."""
    files = route_home(page, state, extra)
    page.set_default_timeout(15000)
    page.reload()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector(f'body[data-home="{"board" if state == "playoffs" else state}"][data-home-ready]', state="attached", timeout=15000)
    page.wait_for_timeout(300)
    return files
