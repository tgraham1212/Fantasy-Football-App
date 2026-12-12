"""Data states for the Player profile's layout tests (player-profile 3.9; next-players-b design.md,
decisions 10 and 11).

``install_player(page, state, wide)`` serves one state and reloads:
- ``now``: the stored files;
- ``longest``: the longest stored names and the widest numbers in every slot of the profile file;
- ``photo``: as ``now``, with a one-pixel picture served for the photo.
Every state keeps the page off Sleeper's image server: the request is refused (the placeholder shows),
or answered here. ``wide`` also draws the page with the wider font of the Linux test runner.
"""

from __future__ import annotations

import base64
import copy
import functools
import json
import re

from tests.layout.conftest import WIDE_FONT
from tests.layout.controls import LEAGUE
from tests.layout.players_states import LONG_DEFENCE, LONG_MANAGER, LONG_PLAYER, WIDE_BY, _stretch, hub, hub_index, read

STATES = ("now", "longest", "photo")
LONG_TEAM_NAME = "Chris Carter's Taco 22"      # 22 characters, the length of the longest stored Team Name
LONG_COLLEGE = "Southern Methodist University"
PIXEL = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
IMAGES = re.compile(r"https://sleepercdn\.com/")


def profile(pid: str, league: str = LEAGUE) -> dict:
    return read(f"{league}/players/p/{pid}.json")


def names(league: str = LEAGUE) -> list[dict]:
    return read(f"{league}/players/names.json")


def id_of(name: str, league: str = LEAGUE) -> str:
    return next(n["id"] for n in names(league) if n["name"] == name)


def running_back() -> str:
    """The Player with the most WAR this season among running backs."""
    return next(p["id"] for p in hub()["players"] if p["position"] == "RB")


def injured_quarterback() -> str:
    """The quarterback with the most Out and injured reserve weeks over his stored seasons."""
    best, most = None, -1
    for n in names():
        if n["position"] != "QB":
            continue
        missed = sum(1 for s in profile(n["id"])["seasons"].values() for line in s["log"] if line["state"] in ("out", "ir"))
        if missed > most:
            best, most = n["id"], missed
    return best


def defence() -> str:
    return next(p["id"] for p in hub()["players"] if p["position"] == "DEF")


def few_games() -> str:
    """A Player with one to five weeks played this season and no earlier season (no percentile: 3.9.4.2)."""
    season = hub_index()["current"]
    for p in hub()["players"]:
        played = sum(v is not None for v in p["weekly"])
        if 1 <= played <= 5 and p["position"] in ("RB", "WR") and list(profile(p["id"])["seasons"]) == [season]:
            return p["id"]
    raise LookupError("no Player with one to five weeks played")


def two_managers() -> tuple[str, str]:
    """(Player id, season) for a Player with two or more Seasons rows in one season, one of them a Manager's."""
    for n in names():
        for season, s in profile(n["id"])["seasons"].items():
            if len(s["rows"]) >= 2 and sum(r["manager"] is not None for r in s["rows"]) >= 1 and all(r["games"] for r in s["rows"]):
                return n["id"], season
    raise LookupError("no Player with two stretches in a season")


@functools.lru_cache(maxsize=None)
def _every(league: str) -> tuple[dict, ...]:
    return tuple(profile(n["id"], league) for n in names(league))


def with_journey(test, league: str = LEAGUE) -> str:
    """The first Player (by name) whose journey has an event passing ``test`` (next-players-c)."""
    for body in _every(league):
        if any(test(e) for e in body["journey"]):
            return body["id"]
    raise LookupError("no Player with such a journey event")


def never_rostered(league: str = LEAGUE) -> str:
    return next(b["id"] for b in _every(league) if not b["journey"])


def never_started(league: str = LEAGUE) -> str:
    """A Player some roster held and no Manager started in a Meaningful Game."""
    return next(b["id"] for b in _every(league) if b["journey"] and not b["against"])


def longest_journey(league: str = "redraft") -> str:
    """The Player with the most journey events: a defence in the redraft league."""
    return max(_every(league), key=lambda b: len(b["journey"]))["id"]


def most_of_one_honour(league: str = LEAGUE) -> str:
    """The Player who won one honour in the most seasons: the widest chip in the Summary card (3.9.5)."""
    def most(body: dict) -> int:
        kinds = [h["kind"] for h in body["honours"]]
        return max((kinds.count(k) for k in set(kinds)), default=0)
    return max(_every(league), key=most)["id"]


def retired(group: tuple[str, ...], league: str = LEAGUE) -> str:
    """A Player of the positions whose file ends before the league's current season."""
    current = hub_index(league)["current"]
    return next(b["id"] for b in _every(league) if b["position"] in group and max(b["seasons"]) < current)


def _stretch_profile(body: dict) -> dict:
    body = copy.deepcopy(body)
    body["name"] = LONG_DEFENCE if body["position"] == "DEF" else LONG_PLAYER
    body["team_name"] = LONG_TEAM_NAME if body.get("manager") else None
    body["now"]["status"] = "Questionable"
    if body["bio"]:
        body["bio"].update(college=LONG_COLLEGE, height="77", weight="300")
    body["career_war"] = round(body["career_war"] + WIDE_BY, 2)
    for event in body.get("journey", []):                  # the widest bid, pick and round a journey can hold
        if "bid" in event:
            event.update(bid=999, others=11)
        if event.get("label"):
            event.update(label="16.12", adp=999)
        if "round" in event:
            event["round"] = 12
    for record in body.get("against", []):
        record["usual"] = -99.9
        for game in record["games"]:
            game.update(pts=199.9, kind="Toilet Bowl Final")
    for s in body["seasons"].values():
        s.update(war=round(s["war"] + WIDE_BY, 2), rank=1000, of=1000, pos_rank=100, points=round(s["points"] + 1000, 1))
        if s["mvp"]:
            s["mvp"].update(score=round(s["mvp"]["score"] + WIDE_BY, 2), rank=100)
        for k, r in s["ratings"]["rows"].items():
            if r["v"] is not None and k != "weeks":
                r["v"] = round(r["v"] + (-WIDE_BY if k == "wpa" else 100.0), 3)
        for r in s["nfl"]["rows"]:
            if r["v"] is not None:
                r["v"] = round(r["v"] + 1000, 3)
        s["totals"] = [9999.0 for _ in s["totals"]]
        for row in s["rows"]:
            row.update(games=17, starts=17, points=1999.9, war=round(row["war"] - WIDE_BY, 2))
        for line in s["log"]:
            if "pts" in line:
                line.update(pts=199.9, st=[999.0 for _ in line["st"]], opp="JAX")
                if "wpa" in line:
                    line["wpa"] = -0.999
    return body


def install_player(page, state: str = "now", wide: bool = False, ready: str | None = None) -> None:
    """Serve one state's files (and, with ``wide``, the wide font from the first paint) and reload."""
    if state not in STATES:
        raise ValueError(state)
    page.set_default_timeout(15000)
    if state == "photo":
        page.route(IMAGES, lambda route: route.fulfill(status=200, content_type="image/png", body=PIXEL))
    else:
        page.route(IMAGES, lambda route: route.abort())
    if state == "longest":
        def stretch(route):
            rel = route.request.url.split("/data/", 1)[1].split("?", 1)[0]
            try:
                body = read(rel)
            except OSError:
                return route.fulfill(status=404, body="")
            route.fulfill(status=200, json=_stretch_profile(body) if "/players/p/" in rel else _stretch(rel, body))

        for pattern in (r"/data/[^/]+/players/p/[^/]+\.json", r"/data/[^/]+/players/index\.json", r"/data/(dynasty|redraft)\.json"):
            page.route(re.compile(pattern), stretch)
    if wide:
        page.add_init_script("document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = %s; document.head.appendChild(s); });"
                             % json.dumps(WIDE_FONT))
    page.reload()
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception as exc:  # the settling aid, as in conftest.open_page
        if "Timeout" not in type(exc).__name__:
            raise
    page.wait_for_selector(ready or "body[data-player-ready]", state="attached", timeout=15000)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(250)


__all__ = ["LONG_MANAGER", "LONG_PLAYER", "LONG_TEAM_NAME", "STATES", "defence", "few_games", "id_of", "injured_quarterback", "install_player", "longest_journey", "names",
           "never_rostered", "never_started", "profile", "retired", "running_back", "two_managers", "with_journey"]
