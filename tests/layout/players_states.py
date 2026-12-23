"""The Players page's states for the layout check (players-page 3.8; next-players-a design.md, decision 6).

Each state is the league's real files, edited as they are served:

- ``now``: the built files unchanged;
- ``longest``: the longest stored Player name, defence name and Manager name and the widest numbers in
  every slot, for the text fit tests (3.8.13). Values keep their order, so charts and sorts still work;
- ``nodata``: a league whose index entry has no hub files (3.8.12).

``install_players(page, state, wide)`` serves the state's files and reloads the page; ``wide`` also draws
the page from the start with the wider font of the Linux test runner.
"""

from __future__ import annotations

import copy
import json
import re

from tests.layout.conftest import WIDE_FONT
from tests.layout.controls import LEAGUE
from tests.layout.snapshot import site_data

STATES = ("now", "longest", "nodata")
LONG_PLAYER = "Marquez Valdes-Scantling"   # 24 characters, the longest stored Player name
LONG_DEFENCE = "Washington Commanders"     # 21, the longest stored defence
LONG_MANAGER = "micaelaconnors"            # 14, the longest stored Manager name
WIDE_BY = 10.0                             # added to every WAR and score: "13.37" is the widest stored form ("10.65")


def read(rel: str) -> dict:
    return json.loads((site_data() / rel).read_text(encoding="utf-8"))


def hub_index(league: str = LEAGUE) -> dict:
    return read(f"{league}/players/index.json")


def hub(season: str | None = None, league: str = LEAGUE) -> dict:
    return read(f"{league}/players/{season or hub_index(league)['current']}.json")


def awards(league: str = LEAGUE) -> dict:
    return read(f"{league}/awards.json")


def name_of(league: str = LEAGUE) -> dict[str, str]:
    """Manager id -> the name the page shows: the league file's, else the hub index's."""
    names = {u: m["name"] for u, m in hub_index(league)["managers"].items()}
    names.update({str(t["user_id"]): t["display_name"] for t in read(f"{league}.json")["teams"]})
    return names


def _long_name(position: str | None) -> str:
    return LONG_DEFENCE if position == "DEF" else LONG_PLAYER


def _stretch(rel: str, body):
    """One served file with the longest names and the widest numbers."""
    body = copy.deepcopy(body)
    if re.fullmatch(r"[a-z]+\.json", rel):                                   # the league file: Manager names
        for t in body.get("teams", []):
            t["display_name"] = LONG_MANAGER
    elif rel.endswith("players/index.json"):
        for m in body["managers"].values():
            m["name"] = LONG_MANAGER
        for row in body["pickups"]["all_time"] + [r for rows in body["pickups"]["by_season"].values() for r in rows]:
            row.update(name=_long_name(row.get("position")), war=round(row["war"] + WIDE_BY, 2), bid=100, week=17)
    elif "/players/" in rel:
        for p in body["players"]:
            p["name"] = _long_name(p["position"])
            p["war"] = round(p["war"] + WIDE_BY, 2)
            if p["mvp_score"] is not None:
                p["mvp_score"] = round(p["mvp_score"] + WIDE_BY, 2)
            if p["wpa"] is not None:
                p["wpa"] = round(p["wpa"] - WIDE_BY, 3)
    elif rel.endswith("awards.json"):
        for season in body["seasons"].values():
            for key in ("mvp", "rookie", "comeback", "improved", "twelfth_man"):
                race = season["player"].get(key)
                if not race:
                    continue
                race["gap"] = WIDE_BY + 0.65
                for e in race["leaders"]:
                    e.update(name=_long_name(e.get("position")), score=round(e["score"] + WIDE_BY, 2), war=round(e["war"] + WIDE_BY, 2))
                    if "previous_war" in e:
                        e["previous_war"] = -WIDE_BY - 0.65
                    if "bench_weeks" in e:
                        e["bench_weeks"] = 17
            for team in list(season["player"]["all_fantasy"].values()) + [season["player"]["all_rookie"]]:
                for e in team or []:
                    e.update(name=_long_name(e.get("position")), war=round(e["war"] + WIDE_BY, 2), points=1000.5)
            for g in [season["playoff"].get("championship")] + list(season["playoff"].get("semi_finals") or []):
                if g and g.get("id"):
                    g.update(name=_long_name(g.get("position")), points=100.5)
            for m in season["manager_of_the_year"]:
                m.update(total=round(m["total"] + WIDE_BY, 2), wins=14, losses=14, lineup=-WIDE_BY - 0.65, trades=-WIDE_BY - 0.65,
                         draft=-WIDE_BY - 0.65, pickups=-WIDE_BY - 0.65)
    elif "/positions/" in rel and not rel.endswith("index.json"):
        for t in body["teams"]:
            t["display_name"] = LONG_MANAGER
            for p in t["players"]:
                p["name"] = _long_name(p["position"])
    return body


def install_players(page, state: str = "now", wide: bool = False, ready: str | None = None) -> None:
    """Serve one state's files (and, with ``wide``, the wide font from the first paint) and reload."""
    if state not in STATES:
        raise ValueError(state)
    page.set_default_timeout(15000)
    if state == "longest":
        def stretch(route):
            rel = route.request.url.split("/data/", 1)[1].split("?", 1)[0]
            try:
                route.fulfill(status=200, json=_stretch(rel, read(rel)))
            except OSError:
                route.fulfill(status=404, body="")

        for pattern in (r"/data/[^/]+/players/[^/]+\.json", r"/data/[^/]+/awards\.json", r"/data/[^/]+/positions/2\d+\.json", r"/data/(dynasty|redraft)\.json"):
            page.route(re.compile(pattern), stretch)
    if state == "nodata":
        index = read("index.json")
        for entry in index["leagues"]:
            entry["players"] = None
        page.route("**/data/index.json", lambda route: route.fulfill(status=200, json=index))
    if wide:
        page.add_init_script("document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = %s; document.head.appendChild(s); });"
                             % json.dumps(WIDE_FONT))
    if state != "now" or wide:
        page.reload()
        try:
            page.wait_for_load_state("networkidle", timeout=15000)
        except Exception as exc:  # the settling aid, as in conftest.open_page
            if "Timeout" not in type(exc).__name__:
                raise
    page.wait_for_selector(ready or "body[data-players-ready]", state="attached", timeout=15000)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(250)
