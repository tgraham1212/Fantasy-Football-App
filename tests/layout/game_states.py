"""Fixture week with one Games page card in every state (docs/games-page-states.md).

Built from a real finished week of the exported site data (so cards keep real names, lineups and
win probability added), then edited per state and served with ``page.route`` in place of the real
week. The layout tests and the gallery script (tools/games_states_gallery.py) both use it.
"""

from __future__ import annotations

import copy
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

from ffapp.card_states import DOC_NAMES, GAMES_OVER, STATES, impact_ranked
from ffapp.games_export import key_players

ROOT = Path(__file__).resolve().parents[2]
LEAGUE = "dynasty"
TEMPLATE_WEEK = 10          # a finished week: both views, statuses and win probability added
FIXTURE_WEEK = 11
KICKOFF = "2026-11-22T18:00:00+00:00"
PLAYING_CLOCK = "Q2 7:41"   # the clock of every starter in progress
BENCH_CLOCK = "Q3 4:12"     # the clock of the bench Player in progress (week-files 2.11.5)
SHARE_LEFT = 0.6            # the share of his game left for every starter in progress (his live Projection, week-files 2.11.7)
# stat lines for played rows the template week carries none for, by position (week-files 2.11.6)
SAMPLE_LINES = {
    "QB": [["pass_yd", 212], ["pass_td", 2], ["pass_int", 1], ["rush_yd", -4]],
    "RB": [["rush_yd", 52], ["rush_td", 1], ["rec", 2], ["rec_yd", 21]],
    "WR": [["rec", 5], ["rec_yd", 72], ["rec_td", 1]],
    "TE": [["rec", 3], ["rec_yd", 41], ["fum_lost", 1]],
    "K": [["fgm_yds", 112], ["xpm", 3]],
    "DEF": [["sack", 2.5], ["int", 1], ["pts_allow", 0]],
}
# the first starter of the scoring card's first team: one sack, a fraction, a stat the page has no label for
EDGE_LINE = [["pass_yd", 212], ["sack", 1], ["fum_lost", 2], ["pts_allow", 1], ["kr_yd", 40.5]]
KICKOFF_STATES = ("scoring", "bench_only", "paused", *GAMES_OVER)   # cards whose live week file carries kickoff ranges (games-page 2.2.3)

# what each state must look like on the page (the CARD_LOOK table in site/games.js)
EXPECT = {
    "projected": dict(badge=False, chips=[], lineup="key", toggle=False, check=False),
    "scheduled": dict(badge=False, chips=[], lineup="key", toggle=False, check=False),
    "not_started": dict(badge=False, chips=[], lineup="key", toggle=False, check=False),
    "scoring": dict(badge=True, chips=[], lineup="full", toggle=True, check=False),
    "bench_only": dict(badge=False, chips=["Bench playing"], lineup="full", toggle=True, check=False),
    "paused": dict(badge=False, chips=[], lineup="full", toggle=True, check=False),
    "paused_no_points": dict(badge=False, chips=[], lineup="key", toggle=True, check=False),
    "starters_done": dict(badge=False, chips=["Unofficial", "Bench to play"], lineup="impact", toggle=True, check=True),
    "starters_done_bench_playing": dict(badge=False, chips=["Unofficial", "Bench playing"], lineup="impact", toggle=True, check=True),
    "all_done": dict(badge=False, chips=["Unofficial"], lineup="impact", toggle=True, check=True),
    "final": dict(badge=False, chips=[], lineup="impact", toggle=True, check=True),
}


def template() -> dict:
    return json.loads((ROOT / "site" / "data" / LEAGUE / "games" / f"week_{TEMPLATE_WEEK:02d}.json").read_text(encoding="utf-8"))


def _rows(team: dict) -> list[dict]:
    return team["lineup"] + team["key_players"]


def _line(r: dict) -> None:
    """A played row carries a stat line (the template's own, or a sample for its position); a starter in
    progress carries his live Projection; a row yet to play carries neither."""
    played = r.get("status") in ("in_progress", "final") and r.get("player_id")
    if played and not r.get("stats"):
        r["stats"] = copy.deepcopy(SAMPLE_LINES.get(r.get("position") or "", SAMPLE_LINES["WR"]))
    if not played:
        r.pop("stats", None)
    if r.get("status") == "in_progress" and "slot" in r and r.get("points") is not None:
        r["live_projected"] = round(float(r["points"]) + SHARE_LEFT * float(r.get("projected") or 0), 2)
    else:
        r.pop("live_projected", None)


def _upcoming(team: dict) -> None:
    for r in _rows(team):
        r.update(status=None, points=None, clock=None, wpa=None, kickoff=KICKOFF if r.get("player_id") else None)
        r.pop("benched", None)
    for r in team.get("bench") or []:
        r.update(status=None, points=None, kickoff=KICKOFF)
        r.pop("clock", None)
    team.update(points_so_far=None, to_play=None, actual=None, lineup_choices=None)


def _in_play(team: dict, played: int, playing: int) -> None:
    """The first ``played`` starters final, the next ``playing`` in progress, the rest still to play."""
    for i, r in enumerate(team["lineup"]):
        if i < played:
            r.update(status="final", clock=None, kickoff=None)
        elif i < played + playing:
            r.update(status="in_progress", clock=PLAYING_CLOCK, kickoff=None, points=round(float(r.get("points") or 0) / 2, 2))
        else:
            r.update(status=None, points=None, clock=None, wpa=None, kickoff=KICKOFF if r.get("player_id") else None)
    by_slot = {(r["slot"], r.get("player_id")): r for r in team["lineup"]}
    for k in team["key_players"]:   # key rows mirror their lineup rows
        twin = next((r for (slot, pid), r in by_slot.items() if pid and pid == k.get("player_id")), None)
        if twin:
            k.update({f: twin[f] for f in ("status", "points", "clock", "kickoff", "wpa")})
    for i, r in enumerate(r for r in (team.get("bench") or []) if r.get("group") == "bench"):
        if i == 0:      # the first bench Player has finished, the second is playing, the rest are still to play
            r.update(status="final", kickoff=None)
        elif i == 1:
            r.update(status="in_progress", clock=BENCH_CLOCK, kickoff=None, points=round(float(r.get("points") or 0) / 2, 2))
        else:
            r.update(status=None, points=None, kickoff=KICKOFF)
    team["points_so_far"] = round(sum(float(r["points"] or 0) for r in team["lineup"] if r["status"]), 2)
    team["to_play"] = sum(1 for r in team["lineup"] if not r["status"])
    team["actual"] = None


def _over(team: dict) -> None:
    team["points_so_far"] = team.get("actual")
    team["to_play"] = 0
    team["actual"] = None


def projection_keys(lineup: list[dict]) -> list[dict]:
    """The exporter's key-player rule (QB, top RB, top WR, top RB/WR/TE by projection) on display rows."""
    raw = [[r["slot"], r.get("player_id"), r["position"], float(r.get("projected") or 0)] for r in lineup]
    picked = key_players(raw)
    return [copy.deepcopy(lineup[next(i for i, x in enumerate(raw) if x is p)]) for p in picked]


def _spikes(hist: dict, scores: list[float]) -> dict:
    """Live ranges once both scores are settled: every simulated final lands in one bin."""
    n = len(hist["shares"][0])
    shares = []
    for score in scores:
        i = min(max(int((float(score) - hist["start"]) // hist["width"]), 0), n - 1)
        shares.append([1000 if j == i else 0 for j in range(n)])
    return {**hist, "shares": shares}


def _card(base: dict, state: str) -> dict:
    g = copy.deepcopy(base)
    g["state"] = state
    g["winner"] = g["winner"] if state == "final" else None
    g["leader"] = None
    views = g["views"]
    for name, v in views.items():
        for t in v["teams"]:
            if state in ("projected", "scheduled", "not_started", "paused_no_points"):
                _upcoming(t)
            elif state == "scoring":
                _in_play(t, played=2, playing=1)
            elif state in ("bench_only", "paused"):
                _in_play(t, played=3, playing=0)
            elif state in GAMES_OVER:
                _over(t)
            if state in (*GAMES_OVER, "final"):
                t["key_players"] = impact_ranked([r for r in t["lineup"] if r.get("player_id")]) if name == "actual" else []
            elif EXPECT[state]["lineup"] == "key":
                t["key_players"] = projection_keys(t["lineup"])
    for v in views.values():
        for t in v["teams"]:
            for r in _rows(t) + (t.get("bench") or []):
                _line(r)
    if state == "scoring":
        for v in views.values():
            first = v["teams"][0]["lineup"][0]
            for r in _rows(v["teams"][0]):
                if r.get("player_id") == first.get("player_id"):
                    r["stats"] = copy.deepcopy(EDGE_LINE)
    if state != "final":   # only past weeks before the projection log have a rebuilt Actual view
        for name, v in views.items():
            v["source"] = "log" if name == "actual" else "forecast"
    if state in ("projected", "scheduled", "not_started"):
        g["views"] = {"model": views["model"]}
        g["default_view"] = "model"
    if state == "projected":
        g.update(projected=True, frequency=0.42, bracket="winners", round=1, seeds=[1, 4])
    if state in GAMES_OVER:
        a, b = g["views"]["actual"]["teams"]
        if (a["points_so_far"] or 0) != (b["points_so_far"] or 0):
            g["leader"] = a["roster_id"] if (a["points_so_far"] or 0) > (b["points_so_far"] or 0) else b["roster_id"]
    g["teams"] = g["views"][g["default_view"]]["teams"]
    g["hist"] = g["views"][g["default_view"]]["hist"]
    if state in KICKOFF_STATES:
        g["kickoff_hist"] = copy.deepcopy(base["hist"])   # the template's ranges of record stand in for the baseline's
        if state in GAMES_OVER:   # both scores settled: the live ranges are two spikes
            g["hist"] = _spikes(base["hist"], [t.get("points_so_far") or 0 for t in g["teams"]])
    g["key"] = f"{g['key']}-{state}"
    return g


OUT_STATE = "scheduled"     # the card whose first team holds a starter and a bench Player who were ruled out


def _rule_out(card: dict) -> None:
    """Mark the first team's first starter and first bench Player as ruled out (week-files 2.11.4): the out
    mark, a Projection of 0 and no points, as the build writes them before kickoff."""
    for view in card["views"].values():
        team = view["teams"][0]
        pid = next(r["player_id"] for r in team["lineup"] if r.get("player_id"))
        for r in _rows(team):
            if r.get("player_id") == pid:
                r.update(out=True, projected=0.0)
        if team.get("bench"):
            team["bench"][0].update(out=True, projected=0.0, points=None, status=None, kickoff=KICKOFF)


def ruled_out(week: dict) -> tuple[dict, dict, dict]:
    """The fixture's card with the ruled-out Players, with its starter row and its bench row."""
    card = next(g for g in week["games"] if g["state"] == OUT_STATE)
    team = card["views"][card["default_view"]]["teams"][0]
    return card, next(r for r in team["lineup"] if r.get("out")), next(r for r in team["bench"] if r.get("out"))


def fixture_week() -> dict:
    """A current, live week whose cards are one per state, in ``STATES`` order."""
    W = template()
    games = W["games"]
    out = copy.deepcopy(W)
    out.update(week=FIXTURE_WEEK, label=f"Week {FIXTURE_WEEK}", kind="current", live=True, playoffs=False, byes=[], source="forecast",
               games=[_card(games[i % len(games)], s) for i, s in enumerate(STATES)])
    for g in out["games"]:                                  # the fixture decides who is ruled out, not the stored week
        for view in g["views"].values():
            for team in view["teams"]:
                for r in _rows(team) + (team.get("bench") or []):
                    r.pop("out", None)
    _rule_out(next(g for g in out["games"] if g["state"] == OUT_STATE))
    out["nfl"] = scoreboard("in_progress")
    return out


def scoreboard(state: str, minutes_ago: float = 1.0) -> dict:
    """An NFL scoreboard block (next-site 9.9.9.2) read ``minutes_ago`` before now, every game in ``state``."""
    at = datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)
    games = [{"away": "NYJ", "home": "NE", "kickoff_utc": "2026-11-29T18:00:00+00:00", "state": state},
             {"away": "GB", "home": "DET", "kickoff_utc": "2026-11-29T21:25:00+00:00", "state": "scheduled"}]
    return {"fetched_at": at.isoformat(timespec="seconds"), "games": games}


def changed_week(week: dict, state: str, changes: list[dict], win_prob: float | None = None) -> dict:
    """A later copy of the fixture, as a live update brings it: on the card in ``state``, each change names a
    team (0 or 1), a Player by ``player_id`` among its starters or bench, and what moved (``points`` by a
    delta, ``stats``, ``clock``, ``live_projected``). A starter's points move his team's score with them.
    ``win_prob`` sets the first team's win probability."""
    out = copy.deepcopy(week)
    out["generated_at"] = "2099-01-01T00:00:00+00:00"
    card = next(g for g in out["games"] if g["state"] == state)
    for change in changes:
        for view in card["views"].values():
            team = view["teams"][change["team"]]
            starter = False
            for r in _rows(team) + (team.get("bench") or []):
                if r.get("player_id") != change["player_id"]:
                    continue
                starter = starter or "slot" in r
                if "points" in change:
                    r["points"] = round(float(r["points"] or 0) + change["points"], 2)
                for field in ("stats", "clock", "live_projected"):
                    if field in change:
                        r[field] = copy.deepcopy(change[field])
            if starter and "points" in change and team.get("points_so_far") is not None:
                team["points_so_far"] = round(float(team["points_so_far"]) + change["points"], 2)
    if win_prob is not None:
        for view in card["views"].values():
            view["teams"][0]["win_prob"], view["teams"][1]["win_prob"] = win_prob, round(1 - win_prob, 4)
    return out


def fixture_index(season: str) -> dict:
    return {"season": season, "current": FIXTURE_WEEK, "weeks": [{"week": FIXTURE_WEEK, "label": f"Week {FIXTURE_WEEK}", "kind": "current", "file": f"week_{FIXTURE_WEEK:02d}.json"}]}


def install(page) -> dict:
    """Serve the fixture week in place of the league's games data; returns the fixture."""
    week = fixture_week()
    index = fixture_index(week["season"])
    page.route(f"**/data/{LEAGUE}/games/index.json", lambda route: route.fulfill(status=200, json=index))
    page.route(f"**/data/{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json", lambda route: route.fulfill(status=200, json=week))
    return week


def open_states(page) -> dict:
    """Install the fixture on an open page and reload so the Games page shows it."""
    week = install(page)
    page.reload()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector(f".game-card[data-state='{STATES[-1]}']", timeout=15000)
    page.wait_for_timeout(300)
    return week


def open_next_states(page, week: dict | None = None) -> dict:
    """The same fixture on the redesign's Week page at /next/ (week-page 2.12.5), whose data paths
    resolve to the same files; ``week`` replaces the fixture (a test's edited copy). Reloads the page."""
    week = week or fixture_week()
    index = fixture_index(week["season"])
    page.route(f"**/data/{LEAGUE}/games/index.json", lambda route: route.fulfill(status=200, json=index))
    page.route(f"**/data/{LEAGUE}/games/week_{FIXTURE_WEEK:02d}.json", lambda route: route.fulfill(status=200, json=week))
    page.reload()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector("body[data-week-ready]", timeout=15000)
    page.wait_for_timeout(300)
    return week


__all__ = ["BENCH_CLOCK", "DOC_NAMES", "EDGE_LINE", "EXPECT", "KICKOFF_STATES", "PLAYING_CLOCK", "SHARE_LEFT", "changed_week", "LEAGUE", "STATES", "fixture_week", "install", "open_states", "open_next_states", "ruled_out", "scoreboard"]
