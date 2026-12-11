"""Trade values for the League tab's Trades tab (``league-trades`` 4.13, ``Calculations.txt`` section 28).

Every completed trade of a league, one *side* per Manager:

- **Asset WAR:** a traded Player counts the WAR of his move window with the Manager who got him, the
  window the Moves card values (``moves.league_moves``), so both always agree.
- **Picks:** a pick its Manager still held at its draft counts as the Player drafted with it, from
  week 1 of the draft season; a pick traded on before its draft names the Player it became; an unused
  dynasty pick counts its pick value (``pick_values.pick_value``), an unused redraft pick its round's
  mean slot WAR (``draft.round_slot_war``).
- **Initial WAR:** the sum of a side's asset WAR and unused-pick values.
- **Full Chain WAR:** Initial plus the Initial of every distinct later side the Manager reached by
  trading on an asset from it, recursively (a package counts once per chain, in full in every chain).
- **Result:** a side wins when its Initial beats every other side's by 0.5 or more; else even.
- **Rankings:** per Manager, trades, W-L-Even, net Initial (own minus the mean of the other sides')
  and net Full Chain, each with its rank among the Managers with a trade; and six superlatives.
- **Partners:** per Manager, each Manager on another side of their trades: trades, W-L-Even and the
  sum of the Manager's margins in them.
- **Trees:** each side's later sides by node id, with ``gen`` (the longest path from the root) and
  the assets that led to each.
"""

from __future__ import annotations

from datetime import datetime, timezone
from statistics import mean

from ffapp.store import Store

EVEN_MARGIN = 0.5          # 4.13.6: a smaller Initial gap is an even trade
PARTNER_MIN_TRADES = 3     # 4.13.8: most one-sided partners need at least this many trades


def _seasons_label(seasons: list[str]) -> str:
    """"2022", or "2022–26" for a span."""
    if not seasons:
        return ""
    return seasons[0] if len(seasons) == 1 else f"{seasons[0]}–{seasons[-1][2:]}"


def asset_line(window, pid: str, war: dict, points: dict) -> dict:
    """Seasons, games, points per game and WAR by season over a move window (4.13.5): games are the
    window's weeks with a WAR entry (the weeks WAR counts), points per game their mean points."""
    weeks = list(window.weeks) if window is not None else []
    played = [(s, wk) for s, wk in weeks if (s, wk, pid) in war]
    pts = [float(points.get((s, wk, pid)) or 0.0) for s, wk in played]
    by_season = {}
    for s in sorted({s for s, _ in weeks}):
        sp = [(ss, wk) for ss, wk in played if ss == s]
        spts = [float(points.get((ss, wk, pid)) or 0.0) for ss, wk in sp]
        by_season[s] = {"war": round(sum(war[(ss, wk, pid)] for ss, wk in sp), 2), "games": len(sp),
                        "ppg": round(mean(spts), 1) if spts else None}
    return {"seasons": _seasons_label(sorted({s for s, _ in weeks})), "games": len(played),
            "ppg": round(mean(pts), 1) if pts else None, "by_season": by_season}


def side_result(values: list[float]) -> list[dict]:
    """Per side: ``won`` when its value beats every other side's by EVEN_MARGIN or more, ``lost`` when
    another side won, else ``even``; ``margin`` is its value minus the best other side's (4.13.6)."""
    out = []
    for i, v in enumerate(values):
        best = max(x for j, x in enumerate(values) if j != i)
        out.append({"margin": round(v - best, 2)})
    winner = next((i for i, r in enumerate(out) if r["margin"] >= EVEN_MARGIN - 1e-9), None)
    for i, r in enumerate(out):
        r["result"] = "even" if winner is None else ("won" if i == winner else "lost")
    return out


def full_chain(nodes: dict[str, dict], root: str) -> tuple[float, list[str]]:
    """(Full Chain WAR, reachable node ids in walk order): a depth-first walk with one visited set per
    root, so a later side fed by several assets of the chain counts once (4.13.3, 4.13.3.1)."""
    seen = {root}
    order = [root]
    stack = [root]
    while stack:
        nid = stack.pop()
        for child in nodes[nid]["children"]:
            if child in nodes and child not in seen:
                seen.add(child)
                order.append(child)
                stack.append(child)
    return round(sum(nodes[n]["initial"] for n in order), 2), order


def tree_of(nodes: dict[str, dict], root: str, reach: list[str]) -> list[dict]:
    """The root's tree (4.13.9): each reachable node with ``gen``, the longest path from the root, and
    its ``parents`` within the tree as ``[node id, asset index]``."""
    inside = set(reach)
    ordered = sorted(reach, key=lambda n: nodes[n]["order"])
    gen = {root: 0}
    parents: dict[str, list] = {n: [] for n in reach}
    for nid in ordered:
        for ai, asset in enumerate(nodes[nid]["assets"]):
            child = asset.get("next")
            if child in inside and child != root:
                parents[child].append([nid, ai])
    for nid in ordered:
        if nid != root:
            gen[nid] = max((gen.get(p, 0) + 1 for p, _ in parents[nid] if p in gen), default=1)
    return [{"id": n, "gen": gen[n], "parents": parents[n]} for n in ordered]


def rankings(trades: list[dict], nodes: dict[str, dict]) -> list[dict]:
    """Per Manager: trades, W-L-Even, net Initial and net Full Chain, ranked by net Initial (4.13.7)."""
    out: dict[str, dict] = {}
    for tr in trades:
        sides = [nodes[n] for n in tr["sides"]]
        for sd in sides:
            others = [o for o in sides if o is not sd]
            r = out.setdefault(sd["uid"], {"uid": sd["uid"], "trades": 0, "won": 0, "lost": 0, "even": 0, "net_initial": 0.0, "net_chain": 0.0})
            r["trades"] += 1
            r[sd["result"]] += 1
            r["net_initial"] += sd["initial"] - mean(o["initial"] for o in others)
            if r["net_chain"] is not None and sd.get("chain") is not None:
                r["net_chain"] += sd["chain"] - mean(o["chain"] for o in others)
            else:
                r["net_chain"] = None
    rows = sorted(out.values(), key=lambda r: (-r["net_initial"], -(r["net_chain"] or 0.0)))
    for r in rows:
        r["net_initial"] = round(r["net_initial"], 2)
        r["net_chain"] = None if r["net_chain"] is None else round(r["net_chain"], 2)
    return rows


def rank_rankings(rows: list[dict]) -> list[dict]:
    """Add each row's ranks among the Managers with a trade (4.13.7.1): ``rank_initial``, ``rank_trades``,
    ``rank_chain`` where the league has Full Chain WAR, and ``of``. 1 is the highest; equal values share."""
    from ffapp.manager_report import rank_among

    for key, name in (("net_initial", "rank_initial"), ("trades", "rank_trades"), ("net_chain", "rank_chain")):
        ranks = rank_among({r["uid"]: r.get(key) for r in rows})
        for r in rows:
            if r["uid"] in ranks:
                r[name] = ranks[r["uid"]]["rank"]
    for r in rows:
        r["of"] = len(rows)
    return rows


def partners(trades: list[dict], nodes: dict[str, dict]) -> dict[str, list[dict]]:
    """Manager -> a row for each Manager on another side of their trades (4.13.10): the trades between them,
    the Manager's record in them and the sum of the Manager's margins, most trades first, then net, then id.
    A trade of three sides counts once under each of the two others."""
    out: dict[str, dict[str, dict]] = {}
    for tr in trades:
        sides = [nodes[n] for n in tr["sides"]]
        for sd in sides:
            mine = out.setdefault(sd["uid"], {})
            for other in sides:
                if other is sd:
                    continue
                r = mine.setdefault(other["uid"], {"uid": other["uid"], "trades": 0, "won": 0, "lost": 0, "even": 0, "net": 0.0})
                r["trades"] += 1
                r[sd["result"]] += 1
                r["net"] += sd["margin"]
    for mine in out.values():
        for r in mine.values():
            r["net"] = round(r["net"], 2) + 0.0
    return {uid: sorted(mine.values(), key=lambda r: (-r["trades"], -r["net"], r["uid"])) for uid, mine in out.items()}


def superlatives(trades: list[dict], nodes: dict[str, dict]) -> dict:
    """The most lopsided trade (largest Initial gap), largest blockbuster (largest sum of absolute
    Initial), longest tree, biggest Full Chain, most one-sided partners over 3 or more trades and the
    most frequent partners (4.13.8)."""
    if not trades:
        return {}

    def vals(tr):
        return [nodes[n] for n in tr["sides"]]

    lop = max(trades, key=lambda tr: (max(s["initial"] for s in vals(tr)) - min(s["initial"] for s in vals(tr)), tr["ts"]))
    top, bottom = max(vals(lop), key=lambda s: s["initial"]), min(vals(lop), key=lambda s: s["initial"])
    big = max(trades, key=lambda tr: (sum(abs(s["initial"]) for s in vals(tr)), tr["ts"]))
    chained = [n for n in nodes.values() if n.get("chain") is not None]
    longest = max(chained, key=lambda n: (n["tree_size"], n["chain"]), default=None)
    chain = max(chained, key=lambda n: (n["chain"], n["tree_size"]), default=None)

    pairs: dict[tuple[str, str], dict] = {}
    for tr in trades:
        sides = vals(tr)
        for a in sides:
            for b in sides:
                if a["uid"] < b["uid"]:
                    p = pairs.setdefault((a["uid"], b["uid"]), {"trades": [], "net": 0.0})
                    p["trades"].append(tr)
                    p["net"] += a["initial"] - b["initial"]
    out = {
        "lopsided": {"tx": lop["tx"], "winner": top["uid"], "loser": bottom["uid"], "gap": round(top["initial"] - bottom["initial"], 2)},
        "blockbuster": {"tx": big["tx"], "total": round(sum(abs(s["initial"]) for s in vals(big)), 2), "uids": [s["uid"] for s in vals(big)]},
        "longest_tree": {"tx": longest["tx"], "uid": longest["uid"], "node": longest["id"], "size": longest["tree_size"], "chain": longest["chain"]} if longest else None,
        "biggest_chain": {"tx": chain["tx"], "uid": chain["uid"], "node": chain["id"], "chain": chain["chain"], "size": chain["tree_size"]} if chain else None,
        "one_sided": None,
        "frequent": None,
    }
    eligible = [(k, p) for k, p in pairs.items() if len(p["trades"]) >= PARTNER_MIN_TRADES]
    if eligible:
        (a, b), p = max(eligible, key=lambda kp: (abs(kp[1]["net"]), len(kp[1]["trades"])))
        ahead, behind = (a, b) if p["net"] >= 0 else (b, a)
        recent = max(p["trades"], key=lambda tr: tr["ts"])
        out["one_sided"] = {"tx": recent["tx"], "ahead": ahead, "behind": behind, "trades": len(p["trades"]), "net": round(abs(p["net"]), 2)}
    if pairs:
        (a, b), p = max(pairs.items(), key=lambda kp: (len(kp[1]["trades"]), -abs(kp[1]["net"])))
        recent = max(p["trades"], key=lambda tr: tr["ts"])
        out["frequent"] = {"tx": recent["tx"], "uids": [a, b], "trades": len(p["trades"])}
    return out


def _drafts(store: Store, league_key: str, owners_by_season: dict[str, dict[int, str]]) -> dict[tuple[str, int, int], dict]:
    """(season, round, original roster) -> the pick made with it: player, name, position, the
    drafting Manager, the draft's start time, slot within the round and overall slot."""
    from ffapp.draft import pick_label, position

    out: dict[tuple[str, int, int], dict] = {}
    for season in store.seasons(league_key):
        d = store.read_draft(league_key, season)
        if not d:
            continue
        draft = d.get("draft") or {}
        teams = int((draft.get("settings") or {}).get("teams") or 12)
        slot_roster = {int(k): int(v) for k, v in (draft.get("slot_to_roster_id") or {}).items() if v is not None}
        owners = owners_by_season.get(season, {})
        for p in d.get("picks") or []:
            if p.get("is_keeper"):
                continue
            orig = slot_roster.get(int(p["draft_slot"]))
            if orig is None:
                continue
            meta = p.get("metadata") or {}
            out[(season, int(p["round"]), orig)] = {
                "pid": str(p["player_id"]), "name": f"{meta.get('first_name', '')} {meta.get('last_name', '')}".strip(),
                "pos": position(p), "by": owners.get(int(p["roster_id"])) if p.get("roster_id") is not None else None,
                "start": int(draft.get("start_time") or 0), "slot": pick_label(int(p["round"]), int(p["pick_no"]), teams),
                "draft_slot": int(p["draft_slot"]),
            }
    return out


def _pick_exit(ordered: list[tuple[str, dict]], after: int, key: tuple[str, int, int], uid: str,
               owners_by_season: dict[str, dict[int, str]]) -> dict | None:
    """The first later trade that moved the pick away from ``uid``."""
    for i in range(after + 1, len(ordered)):
        s, t = ordered[i]
        if t.get("type") != "trade":
            continue
        owners = owners_by_season.get(s, {})
        for k in t.get("draft_picks") or []:
            if (str(k["season"]), int(k["round"]), int(k["roster_id"])) == key and owners.get(int(k.get("previous_owner_id") or 0)) == uid:
                return {"type": "traded", "to": owners.get(int(k.get("owner_id") or 0)), "season": s, "week": int(t.get("leg") or 1),
                        "tx": str(t["transaction_id"]), "ts": int(t.get("status_updated") or t.get("created") or 0)}
    return None


def _before(ordered: list[tuple[str, dict]], ts: int) -> int:
    """The index of the last completed transaction at or before ``ts`` (-1 for none)."""
    last = -1
    for i, (_, t) in enumerate(ordered):
        if int(t.get("status_updated") or t.get("created") or 0) <= ts:
            last = i
    return last


def trades_export(store: Store, config, league_key: str) -> dict:
    """The trades file for one league (4.13)."""
    from ffapp.draft import round_slot_war
    from ffapp.bracket import BracketRules
    from ffapp.managers import managers_for_league, move_player_info, roster_owners, roster_weeks, weekly_war, windows
    from ffapp.moves import _exit, league_moves
    from ffapp.pick_values import THIRDS, forecast_thirds, pick_value, read_model

    seasons = store.seasons(league_key)
    managers = managers_for_league(store, league_key)
    timeline, held = roster_weeks(store, league_key)
    war = weekly_war(store, league_key)
    carry = not BracketRules.from_league(store.read_season(league_key, seasons[-1]).league).toilet_bowl
    owners_by_season = {s: roster_owners(store, league_key, s) for s in seasons}
    wins_by_user = {uid: windows(timeline, held.get(uid, {}), war, carry) for uid in managers}
    names, positions = move_player_info(store, league_key)
    lm = league_moves(store, league_key, owners_by_season, timeline, wins_by_user, war, names, positions,
                      trade_detail=True, carry_over=carry)
    points: dict[tuple[str, int, str], float] = {}
    latest_owners = owners_by_season.get(seasons[-1], {})
    current_roster: dict[str, str] = {}
    for s in seasons:
        data = store.read_season(league_key, s)
        for week, rows in data.matchups.items():
            for r in rows:
                for pid, pts in (r.get("players_points") or {}).items():
                    points[(s, int(week), str(pid))] = float(pts or 0.0)
        if s == seasons[-1]:
            for r in data.rosters:
                for k in ("players", "reserve", "taxi"):
                    for pid in r.get(k) or []:
                        if latest_owners.get(int(r["roster_id"])):
                            current_roster[str(pid)] = latest_owners[int(r["roster_id"])]
    drafts = _drafts(store, league_key, owners_by_season)
    model = read_model(store) if carry else None
    thirds = forecast_thirds(store, league_key) if carry else {}
    redraft_round: dict[int, float | None] = {}
    ordered = lm.transactions
    scored = {(s, wk) for s, wk, _ in war}

    def player_asset(pid: str, uid: str, window, war_value, pending: bool, exit_: dict) -> dict:
        line = asset_line(window, pid, war, points)
        return {"kind": "player", "pid": pid, "name": names.get(pid, pid), "pos": positions.get(pid),
                "war": war_value, "pending": pending, **line, "exit": exit_}

    nodes: dict[str, dict] = {}
    trades: dict[str, dict] = {}
    for side in lm.trade_sides:
        uid, tx, season = side["uid"], side["tx"], side["season"]
        assets = []
        for row in side["players"]:
            assets.append(player_asset(row["pid"], uid, row["window"], row.get("war"), bool(row.get("pending")), row["exit"]))
        owners = owners_by_season.get(season, {})
        for pk in side["picks"]:
            key = (pk["season"], pk["round"], pk["from_roster"])
            made = drafts.get(key)
            base = {"kind": "pick", "season": pk["season"], "round": pk["round"], "from": owners.get(pk["from_roster"])}
            ex = _pick_exit(ordered, side["order"], key, uid, owners_by_season)
            if ex and (made is None or ex["ts"] < made["start"]):
                a = {**base, "war": None, "exit": {k: v for k, v in ex.items() if k != "ts"}}
                if made:
                    a["became"] = {"pid": made["pid"], "name": made["name"], "pos": made["pos"], "slot": made["slot"], "by": made["by"]}
            elif made and made["by"] == uid:
                start = lm.position(pk["season"], 1)
                window = lm.window_from(uid, made["pid"], start)
                has_game = window is not None and any((s, wk, made["pid"]) in war for s, wk in window.weeks)
                value = round(window.war, 2) if has_game else None
                pending = not has_game and not any(lm.position(s, wk) >= start for s, wk in scored)
                exit_ = _exit(ordered, _before(ordered, made["start"]), owners_by_season, uid, made["pid"], pk["season"], carry,
                              current_roster, seasons[-1])
                a = {**base, **player_asset(made["pid"], uid, window, value, pending, exit_), "kind": "pick",
                     "season": pk["season"], "round": pk["round"], "slot": made["slot"], "drafted": True}
                if carry:
                    a["group"] = THIRDS[(made["draft_slot"] - 1) // 4]
            elif made:
                a = {**base, "war": None, "exit": {"type": "gone"}}
            else:
                if carry:
                    pv = pick_value(store, model, pk["season"], pk["round"], pk["from_roster"], league_key, thirds)
                    a = {**base, "war": None, "unresolved": True, "value": None if pv["value"] is None else round(pv["value"], 2), "group": pv["group"], "basis": pv["basis"],
                         "no_model": pv["value"] is None}
                else:
                    if pk["round"] not in redraft_round:
                        redraft_round[pk["round"]] = round_slot_war(store, config, league_key, pk["round"])
                    v = redraft_round[pk["round"]]
                    a = {**base, "war": None, "unresolved": True, "value": v, "basis": "round_slot_war", "no_model": v is None}
                a["exit"] = {k: v for k, v in ex.items() if k != "ts"} if ex else {"type": "roster"}
            assets.append(a)
        initial = round(sum(a.get("war") or 0.0 for a in assets) + sum(a.get("value") or 0.0 for a in assets if a.get("unresolved")), 2)
        nid = f"{tx}:{uid}"
        for a in assets:
            ex = a.get("exit") or {}
            if ex.get("type") == "traded":
                a["next"] = f"{ex['tx']}:{uid}"
        nodes[nid] = {"id": nid, "tx": tx, "uid": uid, "order": side["order"], "assets": assets, "faab": side["faab"],
                      "initial": initial, "children": [a["next"] for a in assets if a.get("next")]}
        tr = trades.setdefault(tx, {"tx": tx, "season": season, "week": side["week"], "ts": side["ts"],
                                    "date": datetime.fromtimestamp(side["ts"] / 1000, timezone.utc).date().isoformat(), "sides": []})
        tr["sides"].append(nid)

    trade_list = sorted(trades.values(), key=lambda t: (t["ts"], t["tx"]), reverse=True)
    for tr in trade_list:
        sides = [nodes[n] for n in tr["sides"]]
        for sd, res in zip(sides, side_result([s["initial"] for s in sides])):
            sd.update(res)
    for nid, node in nodes.items():
        if not carry:   # redraft: rosters reset each season, so no chains or trees (4.9.9.8)
            node["chain"], node["tree_size"], node["tree"] = None, None, []
            continue
        chain, reach = full_chain(nodes, nid)
        node["chain"], node["tree_size"] = chain, len(reach)
        node["tree"] = tree_of(nodes, nid, reach) if len(reach) > 1 else []
    for node in nodes.values():
        node.pop("children", None)

    return {
        "league_key": league_key,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "trees": carry,
        "pick_values_built": model is not None if carry else None,
        "even_margin": EVEN_MARGIN,
        "seasons": sorted({t["season"] for t in trade_list}, reverse=True),
        "trades": trade_list,
        "nodes": {n: {k: v for k, v in node.items() if k != "order"} for n, node in nodes.items()},
        "rankings": rank_rankings(rankings(trade_list, nodes)),
        "partners": partners(trade_list, nodes),
        "superlatives": superlatives(trade_list, nodes),
        "managers": {u: {"name": m.name, "team_name": m.team_names.get(m.last), "avatar": m.avatar, "logo": m.logo, "current": m.current,
                         "roster_id": m.roster_by_season.get(m.last) if m.current else None} for u, m in managers.items()},
    }
