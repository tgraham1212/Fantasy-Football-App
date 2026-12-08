"""Club tier analysis (roster-war 3.3.9.6.2): what candidate season-count rules give every
Manager-Player pair in both leagues.

Reads the built site/data/<league>/roster-war.json and awards.json (run `python -m ffapp build`
first) and uses the build's own functions (ffapp.roster_war: season_marks, tier_by_seasons), so a
candidate differs from the rules in use only by its numbers. Prints, for skill Players (DEF and K
never take a tier):
  - how many pairs have 0, 1, 2 ... counted, solid, elite and great seasons;
  - for the rules in use and each candidate set: the pairs per tier in each league, the median and
    range over current Managers, the count for each Manager, and the Legends;
  - the pairs one elite season from a higher tier under the rules in use.
With --csv <path> it also writes one row a pair, for a spreadsheet.

    python -X utf8 tools/club_tiers_analysis.py [--csv club-tiers.csv]
"""
from __future__ import annotations

import collections
import csv
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from ffapp.roster_war import TIER_RULES, TIERS, UNTIERED, honours_of, one_step, season_marks, tier_by_seasons  # noqa: E402

LEAGUES = ("dynasty", "redraft")
# The sets shown to the owner on 2026-12-08. B is the one chosen (TIER_RULES).
CANDIDATES = {
    "dynasty": {"A (2 elite for Legend)": {"legend_elite": 2}, "B (chosen)": {}, "C (4 seasons for Legend, 3 for a Favorite's elite route)": {"legend_seasons": 4, "favorite_seasons": 3}},
    "redraft": {"A (2 seasons for Legend)": {"legend_seasons": 2}, "B (chosen)": {}, "C (3 elite for Legend)": {"legend_elite": 3}},
}


def load(league: str, name: str) -> dict:
    return json.loads((ROOT / "site" / "data" / league / name).read_text(encoding="utf-8"))


def pairs(league: str) -> tuple[list[dict], dict]:
    """Every skill pair with its season counts, and the file's rules entry."""
    data = load(league, "roster-war.json")
    honours = honours_of(load(league, "awards.json"))
    current = {m["user_id"]: m["current"] for m in load(league, "managers.json")["managers"]}
    spots = data["tiers"]["spots"]
    out = []
    for uid, m in data["managers"].items():
        for r in m["players"]:
            if r["position"] in UNTIERED:
                continue
            counts = collections.Counter()
            seasons = []
            for season, c in r["seasons"].items():
                own = honours.get((uid, r["player_id"], season), set())
                marks = season_marks(c, spots.get(r["position"], 0), own)
                counts.update(k for k, v in marks.items() if v)
                share = c["games"] / c["team_games"] if c["team_games"] else 0.0
                seasons.append(f'{season}: {r["position"]}{c["rank"] or "-"} {c["war"]:+.2f} ({share:.0%})' + (f' {" ".join(sorted(own))}' if own else ""))
            out.append({"uid": uid, "manager": m["name"], "current": current.get(uid, False), "name": r["name"], "position": r["position"], "war": r["war"],
                        "club_score": r["club_score"], "built": r.get("tier"), "counts": {k: counts[k] for k in ("counted", "solid", "elite", "great", "major")},
                        "by_season": "; ".join(seasons)})
    return out, data["tiers"]


def main() -> None:
    args = sys.argv[1:]
    out_csv = Path(args[args.index("--csv") + 1]) if "--csv" in args else None
    rows_csv = []
    for league in LEAGUES:
        ps, entry = pairs(league)
        base = TIER_RULES[league]
        print(f"== {league}: {len(ps)} Manager and Player pairs (quarterbacks to tight ends); starting spots {entry['spots']}")
        assert entry["rules"] == base, "the built file was made with other rules: run `python -m ffapp build`"
        for kind in ("counted", "solid", "elite", "great"):
            print(f"   {kind} seasons: {dict(sorted(collections.Counter(p['counts'][kind] for p in ps).items()))}")
        managers = sorted({p["manager"] for p in ps if p["current"]}, key=str.lower)
        for label, change in CANDIDATES[league].items():
            rules = {**base, **change}
            got = [tier_by_seasons(p["counts"], p["war"], rules) for p in ps]
            parts = []
            for t in TIERS:
                per = [sum(1 for p, g in zip(ps, got) if g == t and p["manager"] == m) for m in managers]
                parts.append(f"{t} {got.count(t)} (median {statistics.median(per):g}, {min(per)} to {max(per)})")
            print(f"\n   RULE SET {label}: " + " | ".join(parts))
            for m in managers:
                c = collections.Counter(g for p, g in zip(ps, got) if p["manager"] == m)
                print(f"      {m:<20} L {c['legend']:>2}  I {c['icon']:>2}  F {c['favorite']:>2}")
            legends = sorted((p for p, g in zip(ps, got) if g == "legend"), key=lambda p: -p["war"])
            for p in legends:
                c = p["counts"]
                print(f"      Legend  {p['name']} ({p['position']}) with {p['manager']}: WAR {p['war']:.2f}, {c['counted']} counted, {c['elite']} elite, {c['great']} great")
            for p, g in zip(ps, got):
                p.setdefault("got", {})[label[0]] = g or ""
            if not change:
                wrong = [(p["name"], p["manager"], p["built"], g) for p, g in zip(ps, got) if p["built"] != g]
                print(f"      the built file agrees on {len(ps) - len(wrong)} of {len(ps)} pairs" + (f"; differs: {wrong[:5]}" if wrong else ""))
                steps = [(p, one_step(p["counts"], p["war"], g, rules)) for p, g in zip(ps, got)]
                c = collections.Counter(t for _, t in steps if t)
                print(f"      one elite season from a higher tier: Legend {c['legend']}, Icon {c['icon']}, Favorite {c['favorite']}")
        for p in ps:
            c = p["counts"]
            rows_csv.append([league, p["manager"], p["name"], p["position"], round(p["war"], 2), round(p["club_score"], 2), c["counted"], c["solid"], c["elite"], c["great"],
                             p["got"]["A"], p["got"]["B"], p["got"]["C"], p["by_season"]])
        print()
    if out_csv:
        with open(out_csv, "w", newline="", encoding="utf-8-sig") as fh:
            w = csv.writer(fh)
            w.writerow(["league", "manager", "player", "position", "roster_war", "club_score", "counted_seasons", "solid_seasons", "elite_seasons", "great_seasons",
                        "tier_A", "tier_B", "tier_C", "by_season (position rank, roster WAR, share of the team's games, honours)"])
            w.writerows(rows_csv)
        print("wrote", out_csv, len(rows_csv), "rows")


if __name__ == "__main__":
    main()
