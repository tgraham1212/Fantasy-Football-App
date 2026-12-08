"""The club page's report card and lineup comparison, checked against the built files (manager-history 4.5.14, 4.5.15).

For each league this prints, from site/data (run `python -m ffapp build` first):
- the nine report card measures of every current Manager with the rank, worked out here from the Manager
  file's own blocks and the trade rankings, and how many differ from the `report` the build wrote;
- the count of ties and of Managers without a value on each measure;
- the lineup comparison: each Manager's points per game above replacement at each position, with the rank;
- the luck checks: all-play wins equal all-play losses, and wins above pace sum to zero.

    python -X utf8 tools/report_card_analysis.py            # the report
    python -X utf8 tools/report_card_analysis.py --csv out  # also out-measures.csv and out-lineup.csv, for a spreadsheet
"""
import argparse
import csv
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "site" / "data"
HIGHER = {"win_rate": True, "best_player": True, "faab_overpaid": False, "all_play": True, "wins_above_pace": True, "playoffs": True, "trade_net": True,
          "elo": True, "playoff_wins": True}


def read(rel: str) -> dict:
    return json.loads((DATA / rel).read_text(encoding="utf-8"))


def values_of(m: dict, season: str, net: dict[str, float]) -> dict[str, float | None]:
    """The nine values, from the same blocks the build reads but written out here on their own."""
    h = m["history"]
    ap = h["luck"]["all_play"]
    games = ap["wins"] + ap["losses"] + ap["ties"]
    finished = {f["season"] for f in h["finishes"] if f["final"]}
    made = [s for s in h["honours"].get("playoffs", []) if s in finished]
    po = m["playoff_record"]
    best = m["players"].get("best")
    faab = m["faab"].get(season)
    return {
        "win_rate": m["all_time"]["win_rate"],
        "best_player": best["war"] if best else None,
        "faab_overpaid": faab["overpaid"] if faab else None,
        "all_play": round((ap["wins"] + 0.5 * ap["ties"]) / games, 4) if games else None,
        "wins_above_pace": h["luck"]["wins_above_pace"],
        "playoffs": round(len(made) / len(finished), 4) if finished else None,
        "trade_net": net.get(str(m["user_id"])),
        "elo": round(m["rating"]["mu"]) if m.get("rating") else None,
        "playoff_wins": po["win_rate"] if po["wins"] + po["losses"] + po["ties"] else None,
    }


def rank(values: dict[str, float | None], higher: bool) -> dict[str, tuple[int, bool]]:
    have = {k: v for k, v in values.items() if v is not None}
    return {k: (1 + sum(1 for o in have.values() if (o > v if higher else o < v)), sum(1 for o in have.values() if o == v) > 1) for k, v in have.items()}


def league(key: str) -> tuple[list[dict], list[dict], list[str]]:
    body = read(f"{key}/managers.json")
    season = str(body["season"])
    current = [m for m in body["managers"] if m["current"]]
    trades = read(f"{key}/trades.json") if (DATA / key / "trades.json").exists() else {"rankings": []}
    net = {str(r["uid"]): r["net_initial"] for r in trades["rankings"] if r.get("trades")}
    values = {str(m["user_id"]): values_of(m, season, net) for m in current}
    lines, rows, differ = [], [], 0
    lines.append(f"{key}: {len(current)} current Managers, season {season}")
    for measure, higher in HIGHER.items():
        ranks = rank({u: v[measure] for u, v in values.items()}, higher)
        tied = sum(1 for r in ranks.values() if r[1])
        lines.append(f"  {measure:16} ranked {len(ranks):2}  tied {tied:2}  without a value {len(values) - len(ranks)}")
        for m in current:
            u = str(m["user_id"])
            built = next((r for r in m.get("report") or [] if r["key"] == measure), {})
            mine = ranks.get(u, (None, False))
            if (built.get("value"), built.get("rank"), bool(built.get("tied"))) != (values[u][measure], mine[0], mine[1]):
                differ += 1
            rows.append({"league": key, "manager": m["name"], "measure": measure, "value": values[u][measure], "rank": mine[0], "of": len(ranks), "tied": mine[1]})
    lines.append(f"  built report differs from this tool on {differ} of {len(current) * len(HIGHER)} Manager measures")
    lineup = []
    positions = [r["pos"] for r in (current[0].get("lineup") or {}).get("positions", [])] if current else []
    lines.append("  lineup comparison, points per game above replacement (rank):")
    lines.append("    " + f"{'Manager':20}" + "".join(f"{p:>14}" for p in positions))
    for m in current:
        by = {r["pos"]: r for r in (m.get("lineup") or {}).get("positions", [])}
        cell = lambda r: "none" if r["value"] is None else f"{r['value']:+.2f} ({r['rank']})"   # noqa: E731
        lines.append("    " + f"{m['name']:20}" + "".join(f"{cell(by[p]):>14}" for p in positions))
        for p in positions:
            lineup.append({"league": key, "manager": m["name"], "position": p, "players": ", ".join(x["name"] for x in by[p]["players"]), "value": by[p]["value"],
                           "average": by[p]["average"], "rank": by[p]["rank"], "of": by[p]["of"]})
    empty = sum(1 for r in lineup if r["value"] is None)
    lines.append(f"  positions without a value: {empty} of {len(lineup)}")
    everyone = body["managers"]
    wins = sum(m["history"]["luck"]["all_play"]["wins"] for m in everyone if m["history"].get("luck"))
    losses = sum(m["history"]["luck"]["all_play"]["losses"] for m in everyone if m["history"].get("luck"))
    pace = sum(m["history"]["luck"]["wins_above_pace"] for m in everyone if m["history"].get("luck"))
    lines.append(f"  luck, every Manager: all-play wins {wins}, losses {losses}; wins above pace sum {pace:+.2f}")
    return rows, lineup, lines


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--csv", metavar="PREFIX", help="also write PREFIX-measures.csv and PREFIX-lineup.csv")
    args = parser.parse_args()
    measures, lineups = [], []
    for key in read("index.json") and [entry["key"] for entry in read("index.json")["leagues"]]:
        if not (DATA / key / "managers.json").exists():
            continue
        rows, lineup, lines = league(key)
        measures += rows
        lineups += lineup
        print("\n".join(lines))
    if args.csv:
        for name, rows in (("measures", measures), ("lineup", lineups)):
            path = Path(f"{args.csv}-{name}.csv")
            with path.open("w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
            print(f"wrote {path}")


if __name__ == "__main__":
    main()
