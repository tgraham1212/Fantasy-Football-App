"""Club tier cutoff analysis (roster-war 3.3.9.6.2): how candidate Legend / Icon / Favorite cutoffs
would split every Manager-Player pair's club score in both leagues.

Reads the built site/data/<league>/roster-war.json files (run `python -m ffapp build` first) and
prints, for skill Players only (DEF and K never take a tier):
  - club score quantiles per league, over all pairs and over pairs with at least one full season;
  - for the cutoffs in use and each candidate set, the pairs per tier per league and per Manager, and the Legends.

    python -X utf8 tools/club_tiers_analysis.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEAGUES = ("dynasty", "redraft")
UNTIERED = {"DEF", "K"}
FIXED = {"board 8/4/2": (8.0, 4.0, 2.0), "10/5/2.5": (10.0, 5.0, 2.5), "6/3/1.5": (6.0, 3.0, 1.5)}
QUANTILE_SET = (0.02, 0.06, 0.15)   # top 2% Legends, top 6% Icons, top 15% Favorites (of full-season pairs)


def load(league: str) -> dict:
    return json.loads((ROOT / "site" / "data" / league / "roster-war.json").read_text(encoding="utf-8"))


def pairs(league: str) -> list[dict]:
    data = load(league)
    out = []
    for uid, m in data["managers"].items():
        for r in m["players"]:
            if r["position"] in UNTIERED:
                continue
            share = sum(c["games"] / c["team_games"] for c in r["seasons"].values() if c["team_games"])
            out.append({"manager": m["name"], "name": r["name"], "position": r["position"], "score": r["club_score"],
                        "war": r["war"], "seasons": share, "placings": r["placings"]})
    return out


def quantile(values: list[float], q: float) -> float:
    s = sorted(values)
    if not s:
        return 0.0
    i = min(len(s) - 1, max(0, round(q * (len(s) - 1))))
    return s[i]


def tier(score: float, cut: tuple[float, float, float]) -> str | None:
    for name, c in zip(("Legend", "Icon", "Favorite"), cut):
        if score >= c:
            return name
    return None


def main() -> None:
    data = {lg: pairs(lg) for lg in LEAGUES}
    print("CLUB SCORE SPREAD (skill Players)")
    for lg, rows in data.items():
        full = [r["score"] for r in rows if r["seasons"] >= 1]
        allv = [r["score"] for r in rows]
        qs = (0.5, 0.75, 0.85, 0.9, 0.94, 0.98, 1.0)
        print(f"  {lg}: {len(allv)} pairs, {len(full)} with a full season or more")
        print("    all pairs   " + "  ".join(f"p{int(q * 100)}={quantile(allv, q):.2f}" for q in qs))
        print("    full season " + "  ".join(f"p{int(q * 100)}={quantile(full, q):.2f}" for q in qs))

    both_full = [r["score"] for rows in data.values() for r in rows if r["seasons"] >= 1]
    qcut = tuple(round(quantile(both_full, 1 - q), 1) for q in QUANTILE_SET)
    chosen = {lg: tuple(load(lg)["tiers"][k] for k in ("legend", "icon", "favorite")) for lg in LEAGUES}
    sets = {"in use (per league)": chosen, **FIXED, f"quantile top {'/'.join(f'{int(q * 100)}%' for q in QUANTILE_SET)} = {'/'.join(str(c) for c in qcut)}": qcut}

    for label, cut in sets.items():
        print(f"\nCUTOFFS {label}")
        for lg, rows in data.items():
            cut_lg = cut[lg] if isinstance(cut, dict) else cut
            counts = {t: sum(1 for r in rows if tier(r["score"], cut_lg) == t) for t in ("Legend", "Icon", "Favorite")}
            print(f"  {lg} {cut_lg}: " + ", ".join(f"{t} {n}" for t, n in counts.items()))
            per = {}
            for r in rows:
                t = tier(r["score"], cut_lg)
                if t:
                    per.setdefault(r["manager"], {"Legend": 0, "Icon": 0, "Favorite": 0})[t] += 1
            for mgr in sorted(per, key=lambda m: (-per[m]["Legend"], -per[m]["Icon"], -per[m]["Favorite"], m.lower())):
                c = per[mgr]
                print(f"    {mgr:<18} L {c['Legend']:>2}  I {c['Icon']:>2}  F {c['Favorite']:>2}")
            legends = sorted((r for r in rows if tier(r["score"], cut_lg) == "Legend"), key=lambda r: -r["score"])
            for r in legends:
                p = r["placings"]
                print(f"      Legend {r['score']:6.2f}  {r['name']} ({r['position']}) with {r['manager']}: "
                      f"WAR {r['war']:.2f}, {r['seasons']:.1f} seasons, places 1st {p['1']} 2nd {p['2']} 3rd {p['3']}")


if __name__ == "__main__":
    main()
