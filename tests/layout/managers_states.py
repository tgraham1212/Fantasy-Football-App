"""Data states for the Managers tab's layout tests (manager-club-page 4.16; next-managers-a design.md, decision 10).

``install_managers(page, state, wide)`` serves one state and reloads:
- ``now``: the stored files;
- ``longest``: a 20-character Manager name (the longest the directory allows), a 22-character Team Name, the
  longest stored Player name and the widest numbers in every slot, with five titles and three toilet bowls;
- ``first``: every Manager in a first season: one season, no finished one, no rival, no medal, no Club Legend,
  no trade and no graded pick;
- ``norival``: the stored files with no rival for any Manager.
A former Manager and a redraft Manager are the stored files of those Managers (``former_ids``, ``league="redraft"``).
Every state keeps the page off Sleeper's image server: the request is refused, so the initials show.
``wide`` also draws the page with the wider font of the Linux test runner.
"""

from __future__ import annotations

import copy
import functools
import json
import re

from tests.layout.conftest import WIDE_FONT
from tests.layout.controls import LEAGUE
from tests.layout.players_states import LONG_DEFENCE, LONG_PLAYER, WIDE_BY, read

STATES = ("now", "longest", "first", "norival")
LONG_NAME = "Maximilian Alexander"            # 20 characters, the longest name the Manager directory allows
LONG_TEAM_NAME = "Chris Carter's Taco 22"     # 22 characters, the length of the longest stored Team Name
IMAGES = re.compile(r"https://sleepercdn\.com/")
# the widest value each report card measure can show
WIDEST = {"win_rate": {"value": 1.0}, "best_player": {"value": 99.94}, "faab_overpaid": {"value": 1000}, "all_play": {"value": 1.0}, "wins_above_pace": {"value": -19.94},
          "playoffs": {"value": 1.0, "made": 12, "seasons": 12}, "trade_net": {"value": -199.94}, "elo": {"value": 2999}, "playoff_wins": {"value": 0.5, "wins": 19, "losses": 19}}
MIN_GAMES = 5


@functools.lru_cache(maxsize=None)
def managers(league: str = LEAGUE) -> tuple[dict, ...]:
    return tuple(read(f"{league}/managers.json")["managers"])


def manager(uid: str, league: str = LEAGUE) -> dict:
    return next(m for m in managers(league) if m["user_id"] == uid)


def current_ids(league: str = LEAGUE) -> list[str]:
    """Current Managers in standings order."""
    return [m["user_id"] for m in sorted((m for m in managers(league) if m["current"]), key=lambda m: m["tiles"]["position"])]


def former_ids(league: str = LEAGUE) -> list[str]:
    return [m["user_id"] for m in managers(league) if not m["current"]]


def name_of(league: str = LEAGUE) -> dict[str, str]:
    return {m["user_id"]: m["name"] for m in managers(league)}


def teams(league: str = LEAGUE) -> dict[str, dict]:
    return {str(t["user_id"]): t for t in read(f"{league}.json")["teams"]}


def roster_war(league: str = LEAGUE) -> dict:
    return read(f"{league}/roster-war.json")


def with_medals(league: str = "redraft") -> str:
    """A Manager with a title and a toilet bowl."""
    return next(m["user_id"] for m in managers(league) if m["banners"]["champion"] and m["banners"]["toilet_bowl"])


def without_medals(league: str = LEAGUE) -> str:
    return next(m["user_id"] for m in managers(league) if m["current"] and not m["banners"]["champion"] and not m["banners"]["toilet_bowl"])


def with_rival(league: str = LEAGUE) -> str:
    return next(m["user_id"] for m in managers(league) if m["current"] and m["rival"])


def with_small_sample(league: str = LEAGUE) -> str:
    """A current Manager with a pairing below five games and one at five or more."""
    return next(m["user_id"] for m in managers(league) if m["current"] and any(h["games"] < MIN_GAMES for h in m["head_to_head"]) and any(h["games"] >= MIN_GAMES for h in m["head_to_head"]))


def with_tiers(league: str = LEAGUE) -> str:
    """The current Manager with the most Legends."""
    rw = roster_war(league)["managers"]
    return max(current_ids(league), key=lambda u: sum(1 for p in rw[u]["players"] if p["tier"] == "legend"))


def _stretch(rel: str, body):
    """One served file with the longest names and the widest numbers."""
    body = copy.deepcopy(body)
    if rel.endswith("managers.json"):
        for m in body["managers"]:
            m["name"] = LONG_NAME
            m["team_name"] = LONG_TEAM_NAME
            m["all_time"].update(wins=199, losses=199, ties=1)
            m["banners"] = {"champion": ["2018", "2019", "2020", "2021", "2022"], "toilet_bowl": ["2015", "2016", "2017"]}
            if m.get("rating"):
                m["rating"]["mu"] = 2999.4
            if m.get("rival"):
                m["rival"]["name"] = LONG_NAME
            for h in m["head_to_head"]:
                h.update(name=LONG_NAME, wins=h["wins"] + 90, losses=h["losses"] + 90, pf=round(h["pf"] + 10000.9, 2), pa=round(h["pa"] + (19999.9 if h["wins"] < h["losses"] else 0), 2), playoff_wins=19, playoff_losses=19)
                if h.get("last"):
                    h["last"].update(points=199.9, opp_points=199.8, week=17)
            for p in m["roster"]:
                p.update(name=LONG_DEFENCE if p["position"] == "DEF" else LONG_PLAYER, status="Questionable", ppg=99.9, nfl_team="JAX")
            tiles = m["tiles"]
            if tiles.get("record"):
                tiles["record"].update(wins=14, losses=14, ties=1)
            if tiles.get("points_for") is not None:
                tiles["points_for"] = 19999.9
            for f in m["history"]["finishes"]:
                f["place"] = 12
            best = (m.get("players") or {}).get("best")
            if best:
                best.update(name=LONG_PLAYER, war=round(best["war"] + WIDE_BY, 2))
            for row in (m.get("lineup") or {}).get("positions", []):        # the lineup comparison: longest names, widest numbers, the longest rank
                for p in row["players"]:
                    p["name"] = LONG_DEFENCE if p["position"] == "DEF" else LONG_PLAYER
                row.update(value=-99.94, average=-99.94, rank=12, of=12, tied=True)
            for r in m.get("report") or []:                                 # the report card: widest values, every rank tied 12th
                r.update(WIDEST.get(r["key"], {}), rank=12, of=12, tied=True)
                if r["key"] == "best_player":
                    r["name"] = LONG_PLAYER
            for r in (m.get("records") or {}).values():
                r.update(value=19999.9 if "week" not in r and "from" not in r else 999.9 if "week" in r else 17, rank=999, **({"week": 17} if "week" in r else {"from": 10, "to": 17} if "from" in r else {}))
            for a in m.get("against") or []:                                # Scored Most Against: longest names, widest numbers
                a.update(name=LONG_DEFENCE if a["position"] == "DEF" else LONG_PLAYER, starts=199, points=19999.9, usual=-99.9, won=99, lost=99, tied=9)
                a["top"].update(points=199.9, week=17)
            luck = (m.get("history") or {}).get("luck")
            if luck:
                luck.update(all_play={"wins": 1999, "losses": 1999, "ties": 19}, wins_above_pace=-19.94, pa_vs_league=-19.94, bench_points=19999.94)
    elif re.fullmatch(r"[a-z]+\.json", rel):                                   # the league file
        for t in body.get("teams", []):
            t.update(display_name=LONG_NAME, wins=14, losses=14, ties=1, playoffs=0.995)
    elif rel.endswith("roster-war.json"):
        for m in body["managers"].values():
            for p in m["players"]:
                p.update(name=LONG_DEFENCE if p["position"] == "DEF" else LONG_PLAYER, war=round(p["war"] + WIDE_BY, 2))
    elif "/players/" in rel:
        for p in body["players"]:
            p["name"] = LONG_DEFENCE if p["position"] == "DEF" else LONG_PLAYER
            p["war"] = round(p["war"] - WIDE_BY, 2)
    elif rel.endswith("trades.json"):                                       # the Trades tab: longest names, widest numbers, the most assets on every side
        most = max((len(n["assets"]) for n in body["nodes"].values()), default=0)
        for n in body["nodes"].values():
            for a in n["assets"]:
                if a.get("name"):
                    a["name"] = LONG_DEFENCE if a.get("pos") == "DEF" else LONG_PLAYER
            n["assets"] = (n["assets"] * most)[:most] if n["assets"] else n["assets"]
            sign = -1 if (n.get("margin") or 0) < 0 else 1
            n.update(initial=round(sign * 99.94, 2), margin=round(sign * 99.94, 2), tree_size=max(n.get("tree_size") or 1, 12))
            if n.get("chain") is not None:
                n["chain"] = round(sign * 99.94, 2)
        for r in body["rankings"]:
            r.update(trades=199, won=99, lost=99, even=99, net_initial=-199.94, rank_initial=r["of"], rank_trades=r["of"])
            if "rank_chain" in r:
                r.update(net_chain=-199.94, rank_chain=r["of"])
        for rows in body["partners"].values():
            for row in rows:
                row.update(trades=99, won=99, lost=99, even=99, net=round((-1 if row["net"] < 0 else 1) * 199.94, 2))
    elif rel.endswith("draft.json"):                                        # the Drafts tab: longest names, widest numbers, every mark
        first, last = LONG_PLAYER.split(" ", 1)
        for r in body["all_drafts"]:
            r.update(picks=199, hits=99, busts=99, steals=99, reaches=99, war_gap_total=-199.94, rank=r["of"])
        for season in body["seasons"].values():
            for row in season["summary"]:
                if row.get("war_gap_total") is not None:
                    row["war_gap_total"] = round((-1 if row["war_gap_total"] < 0 else 1) * 99.94, 2)
            for i, k in enumerate(season["picks"]):
                k["player"].update(first=first, last=last)
                if k.get("war") is not None:
                    k.update(war=-19.94, slot_war=19.94, war_gap=-39.88)
                    k["hit_bust"] = ("hit", "bust", "unlucky")[i % 3]
                    if "steal_reach" in k:
                        k["steal_reach"] = ("steal", "reach")[i % 2]
    elif rel.endswith("records.json"):
        for s in body["standings"]:
            s["diff"] = -19999.9
        holder = next(m["user_id"] for m in read(rel.replace("records.json", "managers.json"))["managers"] if m["current"])
        for rows in body["weekly"].values():                                  # one Manager holds every list: the longest "records held"
            if rows:
                rows[0].update(user=holder, rank=1, value=999.94)
    return body


def _first_season(body):
    """Every Manager new this season: one unfinished season, no rival, no medals, this season's games only."""
    body = copy.deepcopy(body)
    season = body["season"]
    for m in body["managers"]:
        if not m["current"]:
            continue
        m.update(first=str(season), last=str(season), rival=None, banners={"champion": [], "toilet_bowl": []})
        m["history"]["finishes"] = [f for f in m["history"]["finishes"] if not f["final"]]
        m["history"]["honours"] = {}
        m["all_time"] = dict(m["tiles"]["record"])
        for r in m.get("report") or []:                                     # no finished season, no playoff game, no trade yet
            if r["key"] in ("playoffs", "playoff_wins", "trade_net"):
                r.update(value=None, rank=None, tied=False, made=0, seasons=0, wins=0, losses=0)
        m["against"] = []
        m["head_to_head"] = [{**h, "games": 1, "wins": int(h["last"]["result"] == "W"), "losses": int(h["last"]["result"] == "L"), "ties": 0, "playoff_wins": 0, "playoff_losses": 0,
                              "pf": h["last"]["points"], "pa": h["last"]["opp_points"], "rival": False} for h in m["head_to_head"] if h["last"] and h["last"]["season"] == str(season)]
    return body


def _no_trades(body):
    """No trade yet: no trade, no side, no partner and no rank."""
    return {**body, "trades": [], "nodes": {}, "partners": {}, "rankings": [], "superlatives": {}, "seasons": []}


def _no_graded_pick(body):
    """A first season: only the latest draft, and no pick of it with a full season to grade."""
    body = copy.deepcopy(body)
    latest = body["seasons"][body["latest"]]
    for k in latest["picks"]:
        k.update(war=None, slot_war=None, war_gap=None, hit_bust=None, steal_reach=None, track=[], career=None)
    for row in latest["summary"]:
        row.update(hits=0, busts=0, steals=0, reaches=0, unlucky=0, war=None, war_gap=None, war_gap_total=None, best=None)
    latest["window_complete"] = False
    body["seasons"] = {body["latest"]: latest}
    body["all_drafts"] = [{**copy.deepcopy(row), "rank": None, "of": 0} for row in latest["summary"]]
    return body


def _no_rival(body):
    body = copy.deepcopy(body)
    for m in body["managers"]:
        m["rival"] = None
        for h in m["head_to_head"]:
            h["rival"] = False
    return body


def install_managers(page, state: str = "now", wide: bool = False, ready: str | None = None) -> None:
    """Serve one state's files (and, with ``wide``, the wide font from the first paint) and reload."""
    if state not in STATES:
        raise ValueError(state)
    page.set_default_timeout(15000)
    page.route(IMAGES, lambda route: route.abort())

    def serve(change):
        def handler(route):
            rel = route.request.url.split("/data/", 1)[1].split("?", 1)[0]
            try:
                body = read(rel)
            except OSError:
                return route.fulfill(status=404, body="")
            route.fulfill(status=200, json=change(rel, body))
        return handler

    if state == "longest":
        for pattern in (r"/data/[^/]+/managers\.json", r"/data/(dynasty|redraft)\.json", r"/data/[^/]+/roster-war\.json", r"/data/[^/]+/players/2\d+\.json", r"/data/[^/]+/records\.json",
                        r"/data/[^/]+/trades\.json", r"/data/[^/]+/draft\.json"):
            page.route(re.compile(pattern), serve(_stretch))
    if state == "first":
        page.route(re.compile(r"/data/[^/]+/managers\.json"), serve(lambda rel, body: _first_season(body)))
        page.route(re.compile(r"/data/[^/]+/roster-war\.json"), serve(lambda rel, body: {**body, "managers": {u: {**m, "players": []} for u, m in body["managers"].items()}}))
        page.route(re.compile(r"/data/[^/]+/trades\.json"), serve(lambda rel, body: _no_trades(body)))
        page.route(re.compile(r"/data/[^/]+/draft\.json"), serve(lambda rel, body: _no_graded_pick(body)))
    if state == "norival":
        page.route(re.compile(r"/data/[^/]+/managers\.json"), serve(lambda rel, body: _no_rival(body)))
    if wide:
        page.add_init_script("document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = %s; document.head.appendChild(s); });"
                             % json.dumps(WIDE_FONT))
    page.reload()
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception as exc:  # the settling aid, as in conftest.open_page
        if "Timeout" not in type(exc).__name__:
            raise
    page.wait_for_selector(ready or "body[data-managers-ready]", state="attached", timeout=15000)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(250)


__all__ = ["LONG_NAME", "LONG_TEAM_NAME", "MIN_GAMES", "STATES", "current_ids", "former_ids", "install_managers", "manager", "managers", "name_of", "roster_war", "teams",
           "with_medals", "with_rival", "with_small_sample", "with_tiers", "without_medals"]
