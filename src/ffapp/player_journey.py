"""A Player's journey through one league and his record against each Manager (player-profile 3.9.11.9,
3.9.11.10; docs/player-profile.md; Calculations.txt section 35).

**Journey.** One event for each stored move: the trade of the pick that later drafted him, his draft
pick, each season a Manager kept him, each waiver claim (with the winning bid and the number of other
Managers whose claim failed in the same run), each free agent pickup, each drop and each trade; then the
season's awards, All-League places and title. Events come from the raw transactions, not from the
Managers export, because the journey needs the timestamp and the transaction id.

The weekly rosters are the independent record. A *stint* is a run of consecutive stored weeks on one
Manager's roster. Every stint must begin with an event that puts the Player on that roster; where no
stored event does, an unrecorded-change event is written (``opening`` in the league's first stored week,
``takeover`` where a new Manager took the roster over between seasons, ``joined`` otherwise), and a stint
that ends with no drop or trade gets a ``left`` event. In a redraft league a stint that ends with a
season's last week is not a change: the rosters are emptied for the draft.

**Record against Managers.** For each Meaningful Game (league-records 4.8.1) he started: the opposing
Manager, his points from the matchup, the Manager he played for and his team's result. The difference
from his usual game is his points less his points per game that season, averaged over a Manager's games.
"""

from __future__ import annotations

from ffapp.store import Store

ACQUIRED = ("draft", "keeper", "claim", "pickup", "trade")       # event kinds that put him on a roster
RELEASED = ("drop", "trade")                                      # event kinds that take him off one
UNRECORDED = ("opening", "takeover", "joined", "left")
BEFORE_DRAFT, AT_DRAFT, UNRECORDED_START, IN_SEASON, HONOURS = 0, 1, 1.5, 2, 3
DYNASTY_LEAGUE_TYPE = 2
SMALL_SAMPLE = 3          # fewer starts than this against a Manager: a small sample (3.9.15.3)


def order_key(e: dict) -> tuple:
    """Season, then phase (before the draft, the draft, in season, honours), then week and time."""
    return (e["s"], e.get("ph", IN_SEASON), e.get("w") or 0, e.get("ts") or 0)


# -- stored events ------------------------------------------------------------------------------------

def _stamp(t: dict) -> int:
    return int(t.get("status_updated") or t.get("created") or 0)


def transaction_events(rows: list[dict], owners: dict[int, str], season: str, draft_ts: int | None) -> dict[str, list[dict]]:
    """Player id -> the events of one season's transactions. ``rows`` holds every stored transaction of the
    season, failed claims included: they are counted as the other bidders of a won claim (3.9.11.9.2)."""
    failed: dict[tuple[str, int], set[int]] = {}
    for t in rows:
        if t.get("type") == "waiver" and t.get("status") == "failed":
            for pid, rid in (t.get("adds") or {}).items():
                failed.setdefault((str(pid), _stamp(t)), set()).add(int(rid))
    out: dict[str, list[dict]] = {}
    for t in rows:
        if t.get("status") != "complete":
            continue
        ts, week, kind = _stamp(t), int(t.get("leg") or 1), t.get("type")
        base = {"s": season, "w": week, "ts": ts, "ph": BEFORE_DRAFT if draft_ts and ts < draft_ts else IN_SEASON}
        adds, drops = t.get("adds") or {}, t.get("drops") or {}
        for pid, rid in adds.items():
            pid, uid = str(pid), owners.get(int(rid))
            if kind == "trade":
                giver = owners.get(int(drops[pid])) if pid in drops else None
                out.setdefault(pid, []).append({**base, "k": "trade", "m": uid, "from": giver, "tx": str(t.get("transaction_id"))})
            elif kind == "waiver":
                others = failed.get((pid, ts), set()) - {int(rid)}
                out.setdefault(pid, []).append({**base, "k": "claim", "m": uid, "bid": int((t.get("settings") or {}).get("waiver_bid") or 0), "others": len(others)})
            else:
                out.setdefault(pid, []).append({**base, "k": "pickup", "m": uid})
        if kind != "trade":
            for pid, rid in drops.items():
                out.setdefault(str(pid), []).append({**base, "k": "drop", "m": owners.get(int(rid)), "ts": ts - 1})   # a drop in a claim comes before the claim
    return out


def draft_events(draft: dict | None, draft_times: dict[str, int]) -> dict[str, list[dict]]:
    """Player id -> his draft and keeper events, from the Draft export (which applies the configured keepers)."""
    out: dict[str, list[dict]] = {}
    for season, d in ((draft or {}).get("seasons") or {}).items():
        for pick in d.get("picks") or []:
            pid = str((pick.get("player") or {}).get("id") or "")
            if not pid or not pick.get("user"):
                continue
            base = {"s": str(season), "ph": AT_DRAFT, "ts": draft_times.get(str(season)) or 0, "m": str(pick["user"])}
            if pick.get("keeper"):
                out.setdefault(pid, []).append({**base, "k": "keeper"})
            else:
                event = {**base, "k": "draft", "label": pick.get("label"), "grade": pick.get("hit_bust")}
                if pick.get("adp_rank") is not None:
                    event["adp"] = pick["adp_rank"]
                out.setdefault(pid, []).append(event)
    return out


def pick_events(trades: dict | None, draft_times: dict[str, int]) -> dict[str, list[dict]]:
    """Player id -> an event for each trade of the pick that later drafted him (3.9.11.9.3), from the Trades
    export, which follows every pick to the Player it became."""
    dates = {str(t.get("tx")): t for t in (trades or {}).get("trades") or []}
    out: dict[str, list[dict]] = {}
    for node in ((trades or {}).get("nodes") or {}).values():
        when = dates.get(str(node.get("tx")))
        if not when:
            continue
        for asset in node.get("assets") or []:
            if asset.get("kind") != "pick":
                continue
            pid = str(asset.get("pid") or "") if asset.get("drafted") else str((asset.get("became") or {}).get("pid") or "")
            if not pid:
                continue
            season, ts = str(when.get("season")), int(when.get("ts") or 0)
            draft_ts = draft_times.get(season)
            out.setdefault(pid, []).append({
                "k": "pick", "s": season, "w": int(when.get("week") or 0), "ts": ts, "ph": BEFORE_DRAFT if draft_ts and ts < draft_ts else IN_SEASON,
                "m": str(node.get("uid")), "of": str(asset["from"]) if asset.get("from") else None, "round": asset.get("round"),
                "pick_season": str(asset.get("season")), "tx": str(node.get("tx")),
            })
    return out


def honour_events(honours: list[dict], title_managers: dict[str, str | None]) -> list[dict]:
    """His awards, All-League places and titles as events, after each season's last week."""
    out = []
    for h in honours:
        season = str(h["season"])
        if h["kind"] == "champion":
            out.append({"k": "title", "s": season, "ph": HONOURS, "ts": 1, "m": title_managers.get(season)})
        else:
            out.append({"k": "award", "s": season, "ph": HONOURS, "ts": 0, "h": h["kind"]})
    return out


# -- stints and the unrecorded changes ------------------------------------------------------------------

def stints_of(timeline: list[tuple[str, int]], held: dict[str, dict[tuple[str, int], set[str]]]) -> dict[str, list[dict]]:
    """Player id -> his stints, oldest first: {"m": Manager, "a": first timeline position, "b": last}."""
    at: dict[str, dict[int, str]] = {}
    for uid, weeks in held.items():
        for i, sw in enumerate(timeline):
            for pid in weeks.get(sw, ()):
                at.setdefault(pid, {})[i] = uid
    out: dict[str, list[dict]] = {}
    for pid, by_week in at.items():
        runs: list[dict] = []
        for i in sorted(by_week):
            uid = by_week[i]
            if runs and runs[-1]["m"] == uid and runs[-1]["b"] == i - 1:
                runs[-1]["b"] = i
            else:
                runs.append({"m": uid, "a": i, "b": i})
        out[pid] = runs
    return out


def _span(e: dict) -> tuple[str, int]:
    return (e["s"], e.get("w") or 0)


def unrecorded_events(stints: list[dict], events: list[dict], timeline: list[tuple[str, int]], redraft: bool,
                      takeovers: dict[tuple[str, str], str] | None = None) -> list[dict]:
    """The events the weekly rosters need and the stored records lack (3.9.11.9.1; module docstring).

    A stint that starts at timeline position ``a`` is explained by an acquiring event of its Manager dated
    from the stored week before it up to one week after its first week (a draft pick or keeper choice of
    the stint's first season counts when the stint starts in that season's first stored week or after the
    draft). ``takeovers`` maps (season, new Manager) to the Manager whose roster he took over."""
    out: list[dict] = []
    last = len(timeline) - 1
    first_week = {}
    for i, (season, _) in enumerate(timeline):
        first_week.setdefault(season, i)
    for n, st in enumerate(stints):
        season, week = timeline[st["a"]]
        prev = timeline[st["a"] - 1] if st["a"] else ("", 0)
        explained = False
        for e in events:
            if e.get("m") != st["m"] or e["k"] not in ACQUIRED:
                continue
            if e["k"] in ("draft", "keeper"):
                explained = explained or (e["s"] == season and st["a"] == first_week[season])
            else:
                explained = explained or prev <= _span(e) <= (season, week + 1)
        if not explained:
            starts_season = st["a"] == first_week[season]
            former = (takeovers or {}).get((season, st["m"])) if starts_season else None
            before = stints[n - 1] if n else None
            if st["a"] == 0:
                kind = "opening"
            elif former and before and before["m"] == former and before["b"] == st["a"] - 1:
                kind = "takeover"
            else:
                kind = "joined"
            event = {"k": kind, "s": season, "w": week, "ts": 0, "ph": UNRECORDED_START if starts_season else IN_SEASON, "m": st["m"]}
            if kind == "takeover":                           # the roster changed hands before the season's moves
                event.update({"from": former, "ph": BEFORE_DRAFT, "w": 0})
            out.append(event)
        # the end of the stint
        if st["b"] >= last:
            continue
        end_season, end_week = timeline[st["b"]]
        nxt_season, nxt_week = timeline[st["b"] + 1]
        after = stints[n + 1] if n + 1 < len(stints) else None
        if after and after["a"] == st["b"] + 1 and (takeovers or {}).get((nxt_season, after["m"])) == st["m"] and nxt_season != end_season:
            continue                                         # the roster changed Manager: the takeover event tells it
        if redraft and nxt_season != end_season:
            continue                                         # rosters are emptied for the draft
        window = lambda e: (end_season, end_week) <= _span(e) <= (nxt_season, nxt_week + 1)
        gone = lambda who: any(window(e) and ((e["k"] == "drop" and e.get("m") == who) or (e["k"] == "trade" and e.get("from") == who)) for e in events)
        if gone(st["m"]):
            continue
        between = nxt_season != end_season
        heir = next((new for (s, new), old in (takeovers or {}).items() if between and s == nxt_season and old == st["m"] and gone(new)), None)
        if heir:                                             # the new Manager of the roster let him go before a week was played
            out.append({"k": "takeover", "s": nxt_season, "w": 0, "ts": 0, "ph": BEFORE_DRAFT, "m": heir, "from": st["m"]})
        else:
            out.append({"k": "left", "s": nxt_season, "w": 0 if between else nxt_week, "ts": 0 if between else 2 ** 62,
                        "ph": BEFORE_DRAFT if between else IN_SEASON, "m": st["m"], "between": between})
    return out


def roster_takeovers(store: Store, league_key: str) -> dict[tuple[str, str], str]:
    """(season, new Manager) -> the Manager who held the same roster the season before."""
    out: dict[tuple[str, str], str] = {}
    from ffapp.managers import roster_owners

    owners = {str(s): roster_owners(store, league_key, s) for s in store.seasons(league_key)}
    seasons = sorted(owners)
    for a, b in zip(seasons, seasons[1:]):
        for rid, uid in owners[b].items():
            before = owners[a].get(rid)
            if before and before != uid:
                out[(b, uid)] = before
    return out


def is_redraft(store: Store, league_key: str) -> bool:
    seasons = store.seasons(league_key)
    league = store.read_league(league_key, seasons[-1]) if seasons else None
    return int(((league or {}).get("settings") or {}).get("type") or 0) != DYNASTY_LEAGUE_TYPE


def league_journeys(store: Store, league_key: str, draft: dict | None = None, trades: dict | None = None) -> dict:
    """``{"events": Player id -> stored and unrecorded events (no honours), "stints": ..., "timeline": ...}``
    for one league. Honours are added for each Player by ``journey_of``."""
    from ffapp.managers import roster_owners, roster_weeks

    seasons = store.seasons(league_key)
    draft_times = {}
    for season in seasons:
        raw = store.read_draft(league_key, season) or {}
        start = (raw.get("draft") or {}).get("start_time")
        if start:
            draft_times[str(season)] = int(start)
    events: dict[str, list[dict]] = {}
    for season in seasons:
        rows = [t for week_rows in store.read_transactions(league_key, season).values() for t in week_rows]
        for pid, found in transaction_events(rows, roster_owners(store, league_key, season), str(season), draft_times.get(str(season))).items():
            events.setdefault(pid, []).extend(found)
    for source in (draft_events(draft, draft_times), pick_events(trades, draft_times)):
        for pid, found in source.items():
            events.setdefault(pid, []).extend(found)
    timeline, held = roster_weeks(store, league_key)
    stints = stints_of(timeline, held)
    redraft, takeovers = is_redraft(store, league_key), roster_takeovers(store, league_key)
    for pid, runs in stints.items():
        extra = unrecorded_events(runs, events.get(pid, []), timeline, redraft, takeovers)
        if extra:
            events.setdefault(pid, []).extend(extra)
    return {"events": events, "stints": stints, "timeline": timeline}


def journey_of(pid: str, league: dict, honours: list[dict], title_managers: dict[str, str | None]) -> list[dict]:
    """One Player's journey, oldest first, with the sort helpers left out of each event."""
    rows = sorted(list(league["events"].get(pid, [])) + honour_events(honours, title_managers), key=order_key)
    out = []
    for e in rows:
        drop = {"ph"}
        if e.get("ph") == BEFORE_DRAFT and e["k"] not in UNRECORDED:
            drop.add("w")                                    # an off-season move is filed under Week 1; it has a date, not a week
        if e["k"] in UNRECORDED or e["k"] in ("award", "title", "draft", "keeper"):
            drop.add("ts")                                   # ordering helpers, not dates
        out.append({k: v for k, v in e.items() if k not in drop and v is not None})
    return out


# -- the record against each Manager ----------------------------------------------------------------------

def league_against(store: Store, league_key: str) -> dict[str, dict[str, list[dict]]]:
    """Player id -> opposing Manager -> his started Meaningful Games against that Manager (3.9.11.10)."""
    from ffapp.league_records import REGULAR, season_games

    out: dict[str, dict[str, list[dict]]] = {}
    for season in store.seasons(league_key):
        data = store.read_season(league_key, season)
        for game in season_games(store, league_key, season):
            rows = {int(r["roster_id"]): r for r in data.matchups.get(game.week, [])}
            for user, opp, roster, points, opp_points in game.sides():
                row = rows.get(roster) or {}
                scores = row.get("players_points") or {}
                for pid in row.get("starters") or []:
                    pid = str(pid)
                    if not pid or pid == "0":
                        continue
                    line = {"s": str(season), "w": game.week, "pts": round(float(scores.get(pid) or 0.0), 2), "for": user,
                            "res": "W" if points > opp_points else "L" if points < opp_points else "T"}
                    if game.kind != REGULAR:
                        line["kind"] = game.kind
                    out.setdefault(pid, {}).setdefault(opp, []).append(line)
    return out


def against_of(record: dict[str, list[dict]] | None, ppg: dict[str, float | None]) -> list[dict]:
    """His record against each Manager, most points first: the games, newest first, each with ``d`` (points
    less his points per game that season), and ``usual``, the mean of those differences (3.9.11.10.1)."""
    out = []
    for opp, games in (record or {}).items():
        lines = []
        for g in sorted(games, key=lambda g: (g["s"], g["w"]), reverse=True):
            usual = ppg.get(g["s"])
            lines.append({**g, "d": None if usual is None else round(g["pts"] - usual, 2)})
        diffs = [g["d"] for g in lines if g["d"] is not None]
        out.append({"m": opp, "usual": round(sum(diffs) / len(diffs), 1) + 0.0 if diffs else None, "games": lines})
    return sorted(out, key=lambda r: (-sum(g["pts"] for g in r["games"]), -len(r["games"]), r["m"]))
