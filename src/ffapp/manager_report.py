"""The club page's league comparisons (manager-history 4.5.14 to 4.5.16; Calculations.txt, section 19).

- ``lineup_comparison``: the best lineup each roster can start, as points per game above replacement at
  each position, with the league average and a rank.
- ``set_report``: the report card, nine measures of a Manager ranked among the current Managers.
- ``set_against``: the ten Players who scored most against each Manager (4.5.16), turned around from the
  Player files.

All read figures the build has already worked out (the positions file, the Manager file's blocks, the
trade rankings, the Player files); none changes how any of them is calculated.
"""

from __future__ import annotations

from ffapp.league import FLEX_ELIGIBLE

LINEUP_MIN_GAMES = 3          # owner decision 2026-12-08 (option Z): no one-game fluke fills a slot
FLEX = "FLEX"                 # every flex slot is shown as one FLEX row
AGAINST_LIMIT = 10            # 4.5.16: the ten Players who scored most against a Manager

# key -> True when a higher value is better (manager-history 4.5.15.1)
REPORT_MEASURES = (
    ("win_rate", True), ("best_player", True), ("faab_overpaid", False), ("all_play", True), ("wins_above_pace", True),
    ("playoffs", True), ("trade_net", True), ("elo", True), ("playoff_wins", True),
)


def eligible(player: dict, min_games: int = LINEUP_MIN_GAMES) -> bool:
    """4.5.14.1: on the roster, on neither injured reserve nor the taxi squad, with ``min_games`` played."""
    return not player.get("reserve") and not player.get("taxi") and int(player.get("games") or 0) >= min_games


def best_lineup(slots: list[str], players: list[dict], replacement: dict[str, float | None], min_games: int = LINEUP_MIN_GAMES) -> list[dict]:
    """One roster's rows, a position each with every flex slot as one FLEX row: the Players chosen and the sum of
    their points per game above replacement (4.5.14), in lineup order. A position nobody can fill has no Player
    and no value."""
    pool = [p for p in players if eligible(p, min_games) and replacement.get(p.get("position")) is not None and p.get("ppg") is not None]
    above = lambda p: float(p["ppg"]) - float(replacement[p["position"]])   # noqa: E731
    used: set[str] = set()
    rows: dict[str, dict] = {}
    fixed = [s for s in slots if s not in FLEX_ELIGIBLE]
    flex = sorted((s for s in slots if s in FLEX_ELIGIBLE), key=lambda s: len(FLEX_ELIGIBLE[s]))
    for slot in slots:                      # rows in lineup order; the flex slots are filled after the fixed ones
        key = FLEX if slot in FLEX_ELIGIBLE else slot
        rows.setdefault(key, {"pos": key, "players": [], "value": None})
    for slot in fixed + flex:
        is_flex = slot in FLEX_ELIGIBLE
        row = rows[FLEX if is_flex else slot]
        allowed = FLEX_ELIGIBLE[slot] if is_flex else (slot,)
        free = [p for p in pool if p["position"] in allowed and str(p["id"]) not in used]
        if not free:
            continue
        pick = max(free, key=(lambda p: (above(p), str(p["id"]))) if is_flex else (lambda p: (float(p["ppg"]), str(p["id"]))))
        used.add(str(pick["id"]))
        row["players"].append({"player_id": str(pick["id"]), "name": pick.get("name"), "position": pick["position"], "ppg": round(float(pick["ppg"]), 2)})
        row["value"] = round((row["value"] or 0.0) + above(pick), 2)
    return list(rows.values())


def rank_among(values: dict[str, float | None], higher_is_better: bool = True) -> dict[str, dict]:
    """key -> {rank, of, tied} among the keys with a value: 1 for the best, equal values sharing the rank."""
    have = {k: float(v) for k, v in values.items() if v is not None}
    out = {}
    for k, v in have.items():
        better = sum(1 for o in have.values() if (o > v if higher_is_better else o < v))
        out[k] = {"rank": better + 1, "of": len(have), "tied": sum(1 for o in have.values() if o == v) > 1}
    return out


def lineup_comparison(slots: list[str], teams: list[dict], replacement: dict[str, float | None], min_games: int = LINEUP_MIN_GAMES) -> dict[int, list[dict]]:
    """roster id -> rows of ``best_lineup`` with the league average and the rank at each position (4.5.14.2)."""
    lineups = {int(t["roster_id"]): best_lineup(slots, t.get("players") or [], replacement, min_games) for t in teams}
    positions = [r["pos"] for r in next(iter(lineups.values()), [])]
    for pos in positions:
        values = {str(rid): next(r["value"] for r in rows if r["pos"] == pos) for rid, rows in lineups.items()}
        have = [v for v in values.values() if v is not None]
        average = round(sum(have) / len(have), 2) if have else None
        ranks = rank_among(values)
        for rid, rows in lineups.items():
            row = next(r for r in rows if r["pos"] == pos)
            row["average"] = average
            row.update(ranks.get(str(rid), {"rank": None, "of": len(have), "tied": False}))
    return lineups


def measures_of(m: dict, season: str, trade_net: float | None) -> dict[str, dict]:
    """One Manager's nine measures (4.5.15): key -> {value, ...the parts the page shows}; value None when the
    Manager has none (4.5.15.2)."""
    history = m.get("history") or {}
    luck = history.get("luck") or {}
    ap = luck.get("all_play") or {}
    ap_games = sum(int(ap.get(k) or 0) for k in ("wins", "losses", "ties"))
    finished = [f for f in history.get("finishes") or [] if f.get("final")]
    made = [s for s in (history.get("honours") or {}).get("playoffs") or [] if s in {f["season"] for f in finished}]
    best = (m.get("players") or {}).get("best")
    faab = (m.get("faab") or {}).get(str(season))
    po = m.get("playoff_record") or {}
    po_games = sum(int(po.get(k) or 0) for k in ("wins", "losses", "ties"))
    rating = m.get("rating")
    at = m.get("all_time") or {}
    return {
        "win_rate": {"value": at.get("win_rate")},
        "best_player": {"value": best.get("war") if best else None, "name": best.get("name") if best else None, "player_id": best.get("player_id") if best else None},
        "faab_overpaid": {"value": faab.get("overpaid") if faab else None},
        "all_play": {"value": round((int(ap.get("wins") or 0) + 0.5 * int(ap.get("ties") or 0)) / ap_games, 4) if ap_games else None},
        "wins_above_pace": {"value": luck.get("wins_above_pace")},
        "playoffs": {"value": round(len(made) / len(finished), 4) if finished else None, "made": len(made), "seasons": len(finished)},
        "trade_net": {"value": trade_net},
        "elo": {"value": round(float(rating["mu"])) if rating else None},
        "playoff_wins": {"value": po.get("win_rate") if po_games else None, "wins": int(po.get("wins") or 0), "losses": int(po.get("losses") or 0)},
    }


def set_report(body: dict, trades: dict | None) -> None:
    """Add ``report`` to every current Manager of a Manager file's body: the nine measures with their rank
    among the current Managers who have a value, and the league's values for the strip (4.5.15 to 4.5.15.2).
    Runs after the trades export, whose rankings give the trade net."""
    net = {str(r["uid"]): r.get("net_initial") for r in (trades or {}).get("rankings") or [] if r.get("trades")}
    current = [m for m in body.get("managers") or [] if m.get("current")]
    season = str(body.get("season"))
    by_user = {str(m["user_id"]): measures_of(m, season, net.get(str(m["user_id"]))) for m in current}
    for key, higher in REPORT_MEASURES:
        values = {u: ms[key]["value"] for u, ms in by_user.items()}
        ranks = rank_among(values, higher)
        strip = [{"user_id": u, "value": v} for u, v in sorted(values.items(), key=lambda kv: kv[0]) if v is not None]
        for u, ms in by_user.items():
            ms[key].update(ranks.get(u, {"rank": None, "of": len(strip), "tied": False}))
            ms[key].update(key=key, higher_is_better=higher, values=strip)
    for m in current:
        ms = by_user[str(m["user_id"])]
        m["report"] = [ms[key] for key, _ in REPORT_MEASURES]


def scored_most_against(profiles: dict[str, dict], limit: int = AGAINST_LIMIT) -> dict[str, list[dict]]:
    """Manager -> the ``limit`` Players with the most points in starts against them (4.5.16), turned around from
    the Player files' own ``against`` rows so the two sides agree: starts, points (0.1), the mean difference
    from his usual game, the Manager's record in those games and his highest game. Ordered by points, then
    fewer starts, then name (4.5.16.1)."""
    out: dict[str, list[dict]] = {}
    for pid, body in profiles.items():
        for rec in body.get("against") or []:
            games = rec.get("games") or []
            if not games:
                continue
            top = max(games, key=lambda g: (g["pts"], g["s"], g["w"]))
            out.setdefault(str(rec["m"]), []).append({
                "player_id": str(pid), "name": body.get("name"), "position": body.get("position"),
                "starts": len(games), "points": round(sum(g["pts"] for g in games), 1), "usual": rec.get("usual"),
                "won": sum(1 for g in games if g["res"] == "L"), "lost": sum(1 for g in games if g["res"] == "W"),
                "tied": sum(1 for g in games if g["res"] == "T"),
                "top": {"points": round(top["pts"], 1), "week": top["w"], "season": top["s"]},
            })
    return {uid: sorted(rows, key=lambda r: (-r["points"], r["starts"], str(r["name"]), r["player_id"]))[:limit] for uid, rows in out.items()}


def set_against(body: dict, profiles: dict | None) -> None:
    """Add ``against`` to every Manager of a Manager file's body (4.5.16). Runs after the Player profiles."""
    lists = scored_most_against((profiles or {}).get("files") or {})
    for m in body.get("managers") or []:
        m["against"] = lists.get(str(m["user_id"]), [])


__all__ = ["FLEX", "LINEUP_MIN_GAMES", "REPORT_MEASURES", "best_lineup", "eligible", "lineup_comparison", "measures_of", "rank_among", "scored_most_against", "set_against", "set_report"]
