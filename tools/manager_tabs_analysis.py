"""The club page's Trades and Drafts tabs and its Scored Most Against card, checked against the built files
(league-trades 4.13.7.1 and 4.13.10, league-draft 4.11.4.2, manager-history 4.5.16).

For each league this works out again, from the rows of site/data (run `python -m ffapp build` first):
- every Manager's trades, record, net Initial and Full Chain WAR with their ranks, and their trade partners,
  from the trades file's `trades` and `nodes`;
- every Manager's picks, hits, busts, steals, reaches and total WAR against slot with its rank, from each
  draft's `picks`;
- the ten Players who scored most against every Manager, from the Player files' `against` rows;
and counts how many differ from what the build wrote (`rankings`, `partners`, `all_drafts`, the Manager
file's `against`). It also runs the sums of the change's task 1.3.

    python -X utf8 tools/manager_tabs_analysis.py            # the report
    python -X utf8 tools/manager_tabs_analysis.py --csv out  # also out-trades.csv, out-partners.csv, out-drafts.csv and out-against.csv
"""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "site" / "data"


def read(rel: str):
    path = DATA / rel
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def rank(values: dict[str, float | None]) -> dict[str, int]:
    have = {k: v for k, v in values.items() if v is not None}
    return {k: 1 + sum(1 for o in have.values() if o > v) for k, v in have.items()}


def same(a, b, within: float = 0.011) -> bool:
    """Equal, or two sums of the same rounded figures a rounding step apart (the build adds before it rounds)."""
    if isinstance(a, float) and isinstance(b, (int, float)):
        return abs(a - b) <= within
    return a == b


def trades_of(key: str, names: dict[str, str]):
    """(Manager rows, partner rows, differences from the build, the sums of task 1.3)."""
    T = read(f"{key}/trades.json") or {"trades": [], "nodes": {}, "rankings": [], "partners": {}}
    nodes, mine, pairs = T["nodes"], defaultdict(list), defaultdict(lambda: defaultdict(lambda: {"trades": 0, "won": 0, "lost": 0, "even": 0, "net": 0.0}))
    for t in T["trades"]:
        sides = [nodes[n] for n in t["sides"]]
        for sd in sides:
            others = [o for o in sides if o is not sd]
            mine[sd["uid"]].append((sd, others))
            for o in others:
                p = pairs[sd["uid"]][o["uid"]]
                p["trades"] += 1
                p[sd["result"]] += 1
                p["net"] += sd["margin"]
    rows = {}
    for uid, sides in mine.items():
        chain = all(sd["chain"] is not None for sd, _ in sides)
        rows[uid] = {"uid": uid, "name": names.get(uid, uid), "trades": len(sides), "won": sum(sd["result"] == "won" for sd, _ in sides),
                     "lost": sum(sd["result"] == "lost" for sd, _ in sides), "even": sum(sd["result"] == "even" for sd, _ in sides),
                     "net_initial": round(sum(sd["initial"] - sum(o["initial"] for o in os) / len(os) for sd, os in sides), 2),
                     "net_chain": round(sum(sd["chain"] - sum(o["chain"] for o in os) / len(os) for sd, os in sides), 2) if chain else None,
                     "partners": len(pairs[uid])}
    for field, name in (("net_initial", "rank_initial"), ("net_chain", "rank_chain"), ("trades", "rank_trades")):
        for uid, r in rank({u: r[field] for u, r in rows.items()}).items():
            rows[uid][name] = r
    built = {r["uid"]: r for r in T["rankings"]}
    diffs = []
    for uid, r in rows.items():
        b = built.get(uid) or {}
        for k in ("trades", "won", "lost", "even", "net_initial", "net_chain", "rank_initial", "rank_chain", "rank_trades"):
            if not same(r.get(k), b.get(k)):
                diffs.append(f"rankings {r['name']} {k}: recount {r.get(k)}, build {b.get(k)}")
        if b.get("of") != len(rows):
            diffs.append(f"rankings {r['name']} of: recount {len(rows)}, build {b.get('of')}")
    partner_rows = []
    for uid, others in pairs.items():
        ordered = sorted(({"uid": o, **p, "net": round(p["net"], 2) + 0.0} for o, p in others.items()), key=lambda p: (-p["trades"], -p["net"], p["uid"]))
        if ordered != (T.get("partners") or {}).get(uid):
            diffs.append(f"partners of {names.get(uid, uid)} differ from the build")
        partner_rows += [{"manager": names.get(uid, uid), "partner": names.get(p["uid"], p["uid"]), **{k: p[k] for k in ("trades", "won", "lost", "even", "net")}} for p in ordered]
    # task 1.3: the sums
    sides_of = {t["tx"]: len(t["sides"]) for t in T["trades"]}
    two = sum(1 for n in sides_of.values() if n == 2)
    extra = sum(n * (n - 1) for n in sides_of.values() if n > 2)
    counted = sum(p["trades"] for others in pairs.values() for p in others.values())
    worst = max((abs(sum(p["net"] for p in pairs[uid].values()) - sum(sd["margin"] * len(os) for sd, os in sides)) for uid, sides in mine.items()), default=0.0)
    sums = [f"partner trade counts sum to {counted}: twice the {two} two-sided trades ({2 * two}) plus {extra} from the {len(sides_of) - two} larger ones: {'agrees' if counted == 2 * two + extra else 'DIFFERS'}",
            f"largest gap between a Manager's partner margins and their own margins (each counted once for every other side): {worst:.3f} WAR ({'inside' if worst <= 0.05 else 'OUTSIDE'} 0.05)"]
    return sorted(rows.values(), key=lambda r: r["rank_initial"]), partner_rows, diffs, sums


def drafts_of(key: str, names: dict[str, str]):
    D = read(f"{key}/draft.json") or {"seasons": {}, "all_drafts": []}
    mine = defaultdict(list)
    for season, body in D["seasons"].items():
        for p in body["picks"]:
            if p.get("user"):
                mine[str(p["user"])].append(p)
    rows = {}
    for uid, picks in mine.items():
        gaps = [p["war_gap"] for p in picks if p.get("war_gap") is not None]
        rows[uid] = {"uid": uid, "name": names.get(uid, uid), "picks": len(picks), "drafts": len({p["season"] for p in picks}),
                     "hits": sum(p.get("hit_bust") == "hit" for p in picks), "busts": sum(p.get("hit_bust") == "bust" for p in picks),
                     "steals": sum(p.get("steal_reach") == "steal" for p in picks), "reaches": sum(p.get("steal_reach") == "reach" for p in picks),
                     "war_gap_total": round(sum(gaps), 2) if gaps else None}
    ranks = rank({u: r["war_gap_total"] for u, r in rows.items()})
    built = {str(r["user"]): r for r in D["all_drafts"]}
    diffs = []
    for uid, r in rows.items():
        r["rank"] = ranks.get(uid)
        b = built.get(uid) or {}
        for k in ("picks", "hits", "busts", "steals", "reaches", "war_gap_total", "rank"):
            if r.get(k) != b.get(k):
                diffs.append(f"all drafts {r['name']} {k}: recount {r.get(k)}, build {b.get(k)}")
        if b.get("of") != len(ranks):
            diffs.append(f"all drafts {r['name']} of: recount {len(ranks)}, build {b.get('of')}")
    by_season = sum(s["picks"] for body in D["seasons"].values() for s in body.get("summary") or [])
    sums = [f"picks over each draft's summary sum to {by_season}; over the all-drafts rows to {sum(r['picks'] for r in D['all_drafts'])}: {'agrees' if by_season == sum(r['picks'] for r in D['all_drafts']) else 'DIFFERS'}"]
    return sorted(rows.values(), key=lambda r: (r["rank"] or 999)), diffs, sums


def against_of(key: str, managers: list[dict], names: dict[str, str]):
    lists = defaultdict(list)
    folder = DATA / key / "players" / "p"
    for path in sorted(folder.glob("*.json")) if folder.exists() else []:
        body = json.loads(path.read_text(encoding="utf-8"))
        for rec in body.get("against") or []:
            games = rec["games"]
            if not games:
                continue
            top = max(games, key=lambda g: (g["pts"], g["s"], g["w"]))
            lists[str(rec["m"])].append({"player_id": body["id"], "name": body["name"], "position": body["position"], "starts": len(games),
                                         "points": round(sum(g["pts"] for g in games), 1), "usual": rec.get("usual"),
                                         "won": sum(g["res"] == "L" for g in games), "lost": sum(g["res"] == "W" for g in games), "tied": sum(g["res"] == "T" for g in games),
                                         "top": {"points": round(top["pts"], 1), "week": top["w"], "season": top["s"]}})
    rows, diffs = [], []
    for m in managers:
        uid = str(m["user_id"])
        mine = sorted(lists.get(uid, []), key=lambda r: (-r["points"], r["starts"], str(r["name"]), r["player_id"]))[:10]
        if mine != m.get("against"):
            diffs.append(f"against {names.get(uid, uid)}: the recount differs from the build")
        rows += [{"manager": names.get(uid, uid), "place": i + 1, **{k: v for k, v in r.items() if k != "top"}, "top": r["top"]["points"], "top_week": r["top"]["week"], "top_season": r["top"]["season"]}
                 for i, r in enumerate(mine)]
    return rows, diffs


def table(rows: list[dict], cols: list[str]) -> str:
    if not rows:
        return "  (none)"
    text = [[("" if r.get(c) is None else str(r[c])) for c in cols] for r in rows]
    widths = [max(len(c), *(len(t[i]) for t in text)) for i, c in enumerate(cols)]
    line = lambda cells: "  " + "  ".join(c.ljust(w) for c, w in zip(cells, widths))   # noqa: E731
    return "\n".join([line(cols)] + [line(t) for t in text])


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--csv", metavar="PREFIX", help="also write PREFIX-trades.csv, -partners.csv, -drafts.csv and -against.csv")
    args = ap.parse_args()
    out = {"trades": [], "partners": [], "drafts": [], "against": []}
    bad = 0
    for entry in (read("index.json") or {}).get("leagues") or []:
        key = entry["key"]
        body = read(f"{key}/managers.json") or {"managers": []}
        names = {str(m["user_id"]): m["name"] for m in body["managers"]}
        t_rows, p_rows, t_diffs, t_sums = trades_of(key, names)
        d_rows, d_diffs, d_sums = drafts_of(key, names)
        a_rows, a_diffs = against_of(key, body["managers"], names)
        print(f"\n== {key}: {len(body['managers'])} Managers ==")
        print("\nTrades (recounted from trades and nodes)")
        print(table(t_rows, ["name", "trades", "rank_trades", "won", "lost", "even", "net_initial", "rank_initial", "net_chain", "rank_chain", "partners"]))
        print(f"  Managers with no trade: {', '.join(sorted(n for u, n in names.items() if u not in {r['uid'] for r in t_rows})) or 'none'}")
        print("\nDrafts (recounted from every draft's picks)")
        print(table(d_rows, ["name", "picks", "drafts", "hits", "busts", "steals", "reaches", "war_gap_total", "rank"]))
        print("\nScored Most Against: the first Player of each Manager's ten (recounted from the Player files)")
        print(table([r for r in a_rows if r["place"] == 1], ["manager", "name", "position", "starts", "points", "usual", "won", "lost", "top", "top_week", "top_season"]))
        print("\nSums")
        for s in t_sums + d_sums:
            print("  " + s)
        diffs = t_diffs + d_diffs + a_diffs
        bad += len(diffs)
        print(f"\nDifferences from the build: {len(diffs)}")
        for d in diffs[:20]:
            print("  " + d)
        for name, rows in (("trades", t_rows), ("partners", p_rows), ("drafts", d_rows), ("against", a_rows)):
            out[name] += [{"league": key, **r} for r in rows]
    if args.csv:
        for name, rows in out.items():
            if not rows:
                continue
            cols = list(dict.fromkeys(k for r in rows for k in r))
            with open(f"{args.csv}-{name}.csv", "w", newline="", encoding="utf-8-sig") as fh:
                w = csv.DictWriter(fh, fieldnames=cols)
                w.writeheader()
                w.writerows(rows)
            print(f"wrote {args.csv}-{name}.csv ({len(rows)} rows)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
