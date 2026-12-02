"""Awards analysis (player-awards 3.7, 4.15): every award's leaders for every season of both leagues, with
the variants the open rules choose between, as one CSV for a spreadsheet.

Reads the stored records and the built site/data/<league>/ exports (run `python -m ffapp build` first).
One row per leader. Variants:
  - mvp: by MVP score (the rule) and by WAR;
  - improved: by WAR gain (the rule) and by MVP score gain;
  - playoff MVPs: at losing-side margins of 10, 15 (the rule) and 20 points above replacement;
  - manager_of_the_year: with the lineup part at the WAR slope (the rule) and at the slope of a whole
    game's score difference, and with pickups counted in every roster week (the rule counts started weeks).

    python -X utf8 tools/awards_analysis.py --out awards-analysis.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from ffapp.awards import (PARTS, improved_scores, manager_of_the_year, mvp_scores, playoff_mvp, pool_sizes, season_awards,  # noqa: E402
                          season_inputs)
from ffapp.config import load_config  # noqa: E402
from ffapp.store import Store  # noqa: E402

LEAGUES = ("dynasty", "redraft")
MARGINS = (10.0, 15.0, 20.0)
COLUMNS = ["league", "season", "status", "award", "variant", "rank", "name", "position", "score", "war", "manager", "detail",
           "lineup", "trades", "draft", "pickups", "wins", "losses"]


def load(league: str, name: str) -> dict:
    return json.loads((ROOT / "site" / "data" / league / f"{name}.json").read_text(encoding="utf-8"))


def rows_for(league: str, store: Store, config) -> list[dict]:
    managers = load(league, "managers")
    names = {m["user_id"]: m["name"] for m in managers["managers"]}
    out: list[dict] = []
    history: dict[str, dict] = {}
    scores_before: dict[str, float] = {}
    for inp, facts in season_inputs(store, config, league, load(league, "roster-war"), load(league, "trades"), load(league, "draft"), managers):
        body = season_awards(inp, history)
        base = {"league": league, "season": inp.season, "status": body["status"]}

        def add(award, variant, rank, entry, **more):
            out.append({**base, "award": award, "variant": variant, "rank": rank, "name": entry.get("name"), "position": entry.get("position"),
                        "score": entry.get("score"), "war": entry.get("war"), "manager": names.get(entry.get("manager"), entry.get("manager") or ""), **more})

        for award in ("mvp", "rookie", "comeback", "improved", "twelfth_man"):
            race = body["player"][award]
            for i, e in enumerate((race or {}).get("leaders") or [], start=1):
                detail = "; ".join(f"{k}={v}" for k, v in e.items() if k in ("previous_games", "previous_war", "bench_weeks"))
                add(award, "rule", i, e, detail=detail)
        skill = sorted((p for p in inp.players.items() if p[1]["position"] in ("QB", "RB", "WR", "TE")), key=lambda kv: -kv[1]["war"])[:5]
        for i, (pid, p) in enumerate(skill, start=1):
            add("mvp", "by_war", i, {"name": p["name"], "position": p["position"], "score": round(p["war"], 2), "war": round(p["war"], 2), "manager": inp.held_end.get(pid)})
        scores = mvp_scores(inp.players, pool_sizes(inp.slots, inp.teams))
        eligible, _ = improved_scores(inp, history, {body["player"]["comeback"]["leaders"][0]["id"]} if body["player"]["comeback"] else set())
        gains = {pid: scores[pid] - scores_before[pid] for pid in eligible if pid in scores and pid in scores_before}
        for i, pid in enumerate(sorted(gains, key=lambda q: -gains[q])[:5], start=1):
            p = inp.players[pid]
            add("improved", "by_score_gain", i, {"name": p["name"], "position": p["position"], "score": round(gains[pid], 2), "war": round(p["war"], 2), "manager": inp.held_end.get(pid)},
                detail=f"score {scores_before[pid]:.2f} to {scores[pid]:.2f}")
        for team, rows in body["player"]["all_fantasy"].items():
            for i, r in enumerate(rows, start=1):
                add("all_fantasy", team, i, {**r, "score": r["war"]}, detail=r["slot"])
        for i, r in enumerate(body["player"]["all_rookie"], start=1):
            add("all_rookie", "rule", i, {**r, "score": r["points"]}, detail=r["slot"])
        for n, game in enumerate(inp.games, start=1):
            for margin in MARGINS:
                g = playoff_mvp(game, inp, margin)
                if g["status"] == "final":
                    add(f'{g["kind"]}_mvp', f"margin_{margin:.0f}", n, g, detail=f'week {g["week"]}; {g["side"]} side; {g["points"]} points')
        game_rate = facts["wins_per_point"] / math.sqrt(2)
        variants = {
            "rule": inp.managers,
            "lineup_at_game_slope": {u: {**m, "lineup": facts["lineup_points"].get(u, 0.0) * game_rate} for u, m in inp.managers.items()},
            "pickups_every_roster_week": {u: {**m, "pickups": facts["pickups_roster"].get(u, 0.0)} for u, m in inp.managers.items()},
        }
        for variant, mgrs in variants.items():
            for i, m in enumerate(manager_of_the_year(mgrs), start=1):
                out.append({**base, "award": "manager_of_the_year", "variant": variant, "rank": i, "name": names.get(m["user"], m["user"]), "position": "",
                            "score": m["total"], "war": "", "manager": names.get(m["user"], m["user"]),
                            "detail": f'lineup choices {facts["lineup_points"].get(m["user"], 0.0):+.1f} points', **{k: m[k] for k in PARTS}, "wins": m["wins"], "losses": m["losses"]})
        history[inp.season] = inp.players
        scores_before = scores
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=None, help="CSV file to write (default: print to the screen)")
    parser.add_argument("--config", type=Path, default=ROOT / "config" / "leagues.yaml")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    args = parser.parse_args(argv)
    store, config = Store(args.data), load_config(args.config)
    rows = [r for league in LEAGUES for r in rows_for(league, store, config)]
    handle = open(args.out, "w", newline="", encoding="utf-8-sig") if args.out else sys.stdout
    writer = csv.DictWriter(handle, fieldnames=COLUMNS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(rows)
    if args.out:
        handle.close()
        print(f"wrote {args.out} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
