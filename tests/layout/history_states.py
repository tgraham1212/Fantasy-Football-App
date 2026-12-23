"""History's states for the layout check (history-page 4.14; next-history-a design.md).

Each state is the league's real files, edited: records.json and record-book.json (a champion for the current
season, one finished season, tied ranks), schedule.json (the latest finished week), trades.json (no trades), or for Drafts the league file (no week
played yet) and draft.json (no stored ADP, no drafts). ``install_history(page, state)`` serves the
edited files and reloads History. "now" serves the files unchanged.
"""

from __future__ import annotations

import copy
import json

from tests.layout.controls import LEAGUE
from tests.layout.snapshot import site_data

STATES = ("now", "complete", "first", "fresh", "tied", "notrades", "predraft", "noadp", "nodrafts")


def read(rel: str) -> dict:
    return json.loads((site_data() / rel).read_text(encoding="utf-8"))


def season() -> str:
    return str(read(f"{LEAGUE}.json")["season"])


def records_for(state: str) -> dict:
    r = copy.deepcopy(read(f"{LEAGUE}/records.json"))
    if state == "complete":  # the current season's final has been played
        top = sorted(read(f"{LEAGUE}.json")["teams"], key=lambda t: -t["title"])
        last = copy.deepcopy(r["champions"][0])
        last.update({"season": season(), "champion": str(top[0]["user_id"]), "runner_up": str(top[1]["user_id"]), "last": str(top[-1]["user_id"]),
                     "team_name": top[0].get("team_name") or "", "record": {"wins": top[0]["wins"], "losses": top[0]["losses"], "ties": 0}})
        r["champions"].insert(0, last)
    if state == "first":  # a league with one finished season: one champion, short lists
        r["champions"] = r["champions"][-1:]
        for k in r["weekly"]:
            r["weekly"][k] = r["weekly"][k][:3]
    if state == "tied":  # two equal highest scores at rank 4
        hi = r["weekly"]["high_team"]
        hi[4]["value"] = hi[3]["value"]
        hi[3]["rank"] = hi[4]["rank"] = 4
        hi[5]["rank"] = 6
    return r


def book_for(state: str) -> dict:
    b = copy.deepcopy(read(f"{LEAGUE}/record-book.json"))
    if state == "first":
        for k in b["teams"]:
            b["teams"][k] = [e for e in b["teams"][k] if e["rank"] <= 3][:3]
    if state == "tied":
        hi = b["teams"]["high_team"]
        hi[4]["value"] = hi[3]["value"]
        hi[3]["rank"] = hi[4]["rank"] = 4
        hi[5]["rank"] = 6
    return b


def schedule_for(state: str) -> dict:
    s = copy.deepcopy(read(f"{LEAGUE}/schedule.json"))
    if state == "fresh":  # the latest finished week is the week of the current season's best highest score
        entry = next(e for e in read(f"{LEAGUE}/records.json")["weekly"]["high_team"] if e["current"])
        s["seasons"][season()]["played_through"] = entry["week"]
    return s


def files_for(state: str) -> dict[str, dict]:
    if state not in STATES:
        raise ValueError(state)
    if state == "now":
        return {}
    if state == "notrades":  # a league before its first trade (4.14.9.6.1)
        t = read(f"{LEAGUE}/trades.json")
        return {f"{LEAGUE}/trades.json": {**t, "trades": [], "nodes": {}, "rankings": [], "superlatives": {}}}
    if state == "nodrafts":  # a league with no stored draft (4.14.10.15)
        return {f"{LEAGUE}/draft.json": {**read(f"{LEAGUE}/draft.json"), "seasons": {}, "classes": [], "all_drafts": [], "latest": None}}
    if state in ("predraft", "noadp"):  # the latest draft before week 1 (4.14.10.2); "noadp" also has no stored ADP (4.14.10.15)
        files = {f"{LEAGUE}.json": {**read(f"{LEAGUE}.json"), "as_of_week": 0}}
        if state == "noadp":
            d = copy.deepcopy(read(f"{LEAGUE}/draft.json"))
            entry = d["seasons"][d["latest"]]
            entry["has_adp"] = False
            for p in entry["picks"]:
                p.update({"adp": None, "adp_rank": None, "adp_pos_rank": None, "adp_diff": None, "steal_reach": None})
            files[f"{LEAGUE}/draft.json"] = d
        return files
    return {f"{LEAGUE}/records.json": records_for(state), f"{LEAGUE}/record-book.json": book_for(state), f"{LEAGUE}/schedule.json": schedule_for(state)}


def install_history(page, state: str) -> dict[str, dict]:
    """Serve one state's files and reload History; returns the files served."""
    files = files_for(state)
    page.set_default_timeout(15000)
    if not files:  # "now": the page already shows the built files, so a second load would only cost time
        page.wait_for_load_state("networkidle")
        page.wait_for_selector("body[data-history-ready]", state="attached", timeout=15000)
        page.wait_for_timeout(200)
        return files

    def handler(body):
        return lambda route: route.fulfill(status=200, json=body)

    for path, body in files.items():
        page.route(f"**/data/{path}", handler(body))
    page.set_default_timeout(15000)
    page.reload()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector("body[data-history-ready]", state="attached", timeout=15000)
    page.wait_for_timeout(200)
    return files
