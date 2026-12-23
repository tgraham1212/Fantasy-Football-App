"""Season's states for the layout check (season-page 1.6; next-season design.md, decision 1).

Each state is the league's real files, edited: schedule.json (weeks played), the league export (records),
the games index and playoff week files, records.json (a champion) or preseason.json. ``install_season(page,
state)`` serves the edited files and reloads Season. "regular" and "past" serve the files unchanged (the
past season is chosen by the address).
"""

from __future__ import annotations

import copy
import json

from tests.layout.controls import LEAGUE
from tests.layout.snapshot import site_data

STATES = ("regular", "preseason", "locked", "playoffs", "complete", "past", "predraft")


def read(rel: str) -> dict:
    return json.loads((site_data() / rel).read_text(encoding="utf-8"))


def season() -> str:
    return str(read(f"{LEAGUE}.json")["season"])


def _schedule(played: int | None) -> dict:
    """schedule.json with the current season played through ``played`` weeks (None: unchanged)."""
    s = copy.deepcopy(read(f"{LEAGUE}/schedule.json"))
    if played is None:
        return s
    entry = s["seasons"][season()]
    entry["played_through"] = played
    for row in entry["ranks"]:
        for cell in row["cells"]:
            cell["upcoming"] = cell["week"] > played
        if played == 0:
            row["played"] = None
    return s


def _index(current: int, all_final: bool = False) -> dict:
    gi = copy.deepcopy(read(f"{LEAGUE}/games/index.json"))
    gi["current"] = current
    for w in gi["weeks"]:
        w["kind"] = "final" if all_final or w["week"] < current else "current" if w["week"] == current else "upcoming"
    return gi


def _week(n: int, kind: str, nfl_state: str | None = None) -> dict:
    week = copy.deepcopy(read(f"{LEAGUE}/games/week_{n:02d}.json"))
    week["kind"] = kind
    if nfl_state:
        from tests.layout.home_states import scoreboard
        week["nfl"] = scoreboard(nfl_state)
    else:
        week.pop("nfl", None)
        for g in week.get("games", []):
            for t in g.get("teams", []):
                for p in t.get("lineup", []):
                    p["status"] = None
    return week


def _seeded(week: dict) -> dict:
    """The first playoff week as Sleeper settles it after the regular season: seeds 1 and 2 on byes, 3 v 6 and
    4 v 5 from the standings (the stored week file still holds the Forecast's projected pairings)."""
    league = read(f"{LEAGUE}.json")
    order = sorted(league["teams"], key=lambda t: (-(t["wins"] + 0.5 * t["ties"]), -round(t["points_for"] * 100)))
    byes = [b for b in week["byes"] if b["bracket"] == "winners"]
    for n, b in enumerate(byes[:2]):
        b.update(roster_id=order[n]["roster_id"], display_name=order[n]["display_name"], seed=n + 1)
    games = [g for g in week["games"] if g.get("bracket") == "winners"][:2]
    for g, (a, b) in zip(games, ((3, 6), (4, 5))):
        for t, s in zip(g["teams"], (a, b)):
            t.update(roster_id=order[s - 1]["roster_id"], display_name=order[s - 1]["display_name"])
        g["seeds"] = [a, b]
    return week


def _league_zeroed() -> dict:
    league = copy.deepcopy(read(f"{LEAGUE}.json"))
    for t in league["teams"]:
        t.update(wins=0, losses=0, ties=0, points_for=0.0, points_against=0.0)
    league["as_of_week"] = 0
    return league


def champion_records() -> dict:
    records = copy.deepcopy(read(f"{LEAGUE}/records.json"))
    league = read(f"{LEAGUE}.json")
    order = sorted(league["teams"], key=lambda t: -t["title"])
    champ, runner = order[0], order[1]
    records["champions"] = [c for c in records["champions"] if str(c["season"]) != season()] + [{
        "season": season(), "champion": champ["user_id"], "runner_up": runner["user_id"], "team_name": champ["team_name"],
        "record": {"wins": champ["wins"], "losses": champ["losses"], "ties": 0}, "points": champ["points_for"]}]
    return records


def files_for(state: str) -> dict[str, dict]:
    """Data path (under data/) -> edited JSON for one Season state."""
    L = read(f"{LEAGUE}.json")
    regular, po = L["regular_season_weeks"], L["playoff_weeks"]
    if state in ("regular", "past"):
        return {}
    if state == "preseason":
        return {f"{LEAGUE}/schedule.json": _schedule(0), f"{LEAGUE}.json": _league_zeroed(), f"{LEAGUE}/games/index.json": _index(1)}
    if state == "predraft":
        pre = copy.deepcopy(read(f"{LEAGUE}/preseason.json"))
        pre["seasons"].pop(season(), None)
        return {f"{LEAGUE}/schedule.json": _schedule(0), f"{LEAGUE}/preseason.json": pre, f"{LEAGUE}.json": _league_zeroed(),
                f"{LEAGUE}/games/index.json": _index(1)}
    if state == "locked":
        return {f"{LEAGUE}/schedule.json": _schedule(regular), f"{LEAGUE}/games/index.json": _index(po[0]),
                f"{LEAGUE}/games/week_{po[0]:02d}.json": _seeded(_week(po[0], "current"))}
    if state == "playoffs":
        return {f"{LEAGUE}/schedule.json": _schedule(regular), f"{LEAGUE}/games/index.json": _index(po[1]),
                f"{LEAGUE}/games/week_{po[0]:02d}.json": _week(po[0], "final"),
                f"{LEAGUE}/games/week_{po[1]:02d}.json": _week(po[1], "current", "in_progress")}
    if state == "complete":
        files = {f"{LEAGUE}/schedule.json": _schedule(regular), f"{LEAGUE}/games/index.json": _index(po[-1] + 1, all_final=True),
                 f"{LEAGUE}/records.json": champion_records()}
        for w in po:
            files[f"{LEAGUE}/games/week_{w:02d}.json"] = _week(w, "final")
        return files
    raise ValueError(state)


def install_season(page, state: str, extra: dict[str, dict] | None = None) -> dict[str, dict]:
    """Serve one state's files and reload Season; returns the files served."""
    files = {**files_for(state), **(extra or {})}

    def handler(body):
        return lambda route: route.fulfill(status=200, json=body)

    for path, body in files.items():
        page.route(f"**/data/{path}", handler(body))
    page.set_default_timeout(15000)
    page.reload()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector("body[data-season-ready]", state="attached", timeout=15000)
    page.wait_for_timeout(300)
    return files
