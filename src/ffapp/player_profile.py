"""The Player profile's data (player-profile 3.9.11): one file a Player with everything his page shows,
worked out at build time, and one name list a league for Find a Player.

The rules are pure functions on plain data; ``profile_export`` gathers the stored WAR records, stat
lines, injury reports, matchups and bios with the build's own exports (the hub files, WAR by roster,
the Managers, draft and awards exports, the week files). Nothing here changes how WAR, WPA, the
awards or the draft grades are worked out. Formulas: Calculations.txt section 34.
"""

from __future__ import annotations

import statistics

POOL_MIN_WEEKS = 6         # weeks played in a season for a rating percentile, and to be in the pool (3.9.11.1)
POOL_MIN_GAMES = 6         # NFL games in a season for a stat percentile, and to be in the pool (3.9.11.3)
STARTER_RANK = 12          # "a starter in a twelve-team league" (sentence rule 4)
WAR_CHANGE = 1.0           # WAR up or down on last season for sentence rule 8
MAX_FACTS = 2
TIERS = (("elite", 90.0), ("strong", 70.0), ("average", 40.0), ("weak", 15.0), ("poor", 0.0))   # 3.9.4.1
IR_REPORTS = ("IR", "PUP", "NFI", "COV")
LISTED = ("Questionable", "Doubtful")

# The stat columns of the Stats card and the Game Log, by position (design decision 6).
STAT_COLUMNS = {
    "QB": ("pass_cmp", "pass_att", "pass_yd", "pass_td", "pass_int", "rush_att", "rush_yd", "rush_td"),
    "RB": ("rush_att", "rush_yd", "rush_td", "rec_tgt", "rec", "rec_yd", "rec_td"),
    "WR": ("rec_tgt", "rec", "rec_yd", "rec_td", "rush_att", "rush_yd"),
    "TE": ("rec_tgt", "rec", "rec_yd", "rec_td", "rush_att", "rush_yd"),
    "K": ("fgm", "fga", "fgm_lng", "xpm"),
    "DEF": ("sack", "int", "fum_rec", "td", "pts_allow"),
}
LONGEST = ("fgm_lng",)     # a season's value is the largest week, not the sum
FEWER_IS_BETTER = ("pass_int", "pts_allow")   # stat columns where the lowest value leads (3.9.11.8)

# The NFL numbers of the Percentile Rankings card (design decision 4):
# (name, kind, stat keys, fewer is better, (base key, least base) for a rate).
#   "pg" = total / games; "sum" = total; "ratio" = first total / second total.
_RECEIVER = (
    ("targets_pg", "pg", ("rec_tgt",), False, None), ("receptions_pg", "pg", ("rec",), False, None),
    ("rec_yards_pg", "pg", ("rec_yd",), False, None), ("yards_per_reception", "ratio", ("rec_yd", "rec"), False, ("rec_tgt", 15)),
    ("yards_per_target", "ratio", ("rec_yd", "rec_tgt"), False, ("rec_tgt", 15)), ("air_yards_pg", "pg", ("rec_air_yd",), False, None),
    ("rz_targets_pg", "pg", ("rec_rz_tgt",), False, None), ("touchdowns", "sum", ("rec_td", "rush_td"), False, None),
    ("snap_share", "ratio", ("off_snp", "tm_off_snp"), False, ("tm_off_snp", 1)),
)
NFL_STATS = {
    "QB": (("pass_att_pg", "pg", ("pass_att",), False, None), ("completion_pct", "ratio", ("pass_cmp", "pass_att"), False, ("pass_att", 50)),
           ("pass_yards_pg", "pg", ("pass_yd",), False, None), ("yards_per_attempt", "ratio", ("pass_yd", "pass_att"), False, ("pass_att", 50)),
           ("pass_touchdowns", "sum", ("pass_td",), False, None), ("interceptions", "sum", ("pass_int",), True, None),
           ("rush_yards_pg", "pg", ("rush_yd",), False, None), ("sacks_taken", "sum", ("pass_sack",), True, None)),
    "RB": (("carries_pg", "pg", ("rush_att",), False, None), ("rush_yards_pg", "pg", ("rush_yd",), False, None),
           ("yards_per_carry", "ratio", ("rush_yd", "rush_att"), False, ("rush_att", 20)), ("targets_pg", "pg", ("rec_tgt",), False, None),
           ("rec_yards_pg", "pg", ("rec_yd",), False, None), ("rz_carries_pg", "pg", ("rush_rz_att",), False, None),
           ("touchdowns", "sum", ("rush_td", "rec_td"), False, None), ("fumbles", "sum", ("fum",), True, None),
           ("snap_share", "ratio", ("off_snp", "tm_off_snp"), False, ("tm_off_snp", 1))),
    "WR": _RECEIVER,
    "TE": _RECEIVER,
    "K": (("fg_made_pg", "pg", ("fgm",), False, None), ("fg_pct", "ratio", ("fgm", "fga"), False, ("fga", 5)),
          ("fg_40_plus", "sum", ("fgm_40_49", "fgm_50p"), False, None), ("fg_50_plus", "sum", ("fgm_50p",), False, None),
          ("xp_made_pg", "pg", ("xpm",), False, None)),
    "DEF": (("sacks_pg", "pg", ("sack",), False, None), ("def_interceptions", "sum", ("int",), False, None),
            ("fumbles_recovered", "sum", ("fum_rec",), False, None), ("def_touchdowns", "sum", ("td",), False, None),
            ("yards_allowed_pg", "pg", ("yds_allow",), True, None), ("three_and_outs_pg", "pg", ("def_3_and_out",), False, None)),
}


# -- measures ---------------------------------------------------------------------------------------

def quantile(scores: list[float], q: float) -> float | None:
    """The q-th quantile by linear interpolation between the sorted scores (position q x (n - 1));
    None without scores."""
    v = sorted(scores)
    if not v:
        return None
    at = q * (len(v) - 1)
    lo = int(at)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (at - lo)


def floor_ceiling_consistency(scores: list[float]) -> dict:
    """Floor (20th percentile of his weekly points), ceiling (80th) and consistency (spread over
    points per game; none when he averages zero or less, or has under two weeks) (3.9.11.2)."""
    if not scores:
        return {"floor": None, "ceiling": None, "consistency": None}
    mean = statistics.mean(scores)
    spread = statistics.pstdev(scores) if len(scores) >= 2 else None
    return {"floor": round(quantile(scores, 0.2), 1), "ceiling": round(quantile(scores, 0.8), 1),
            "consistency": round(spread / mean, 2) if spread is not None and mean > 0 else None}


def percentile(value: float | None, pool: list[float], reverse: bool = False) -> float | None:
    """The share of the pool, 0 to 100, at or below the value (at or above it when fewer is better)
    (3.9.11.1); None without a value or a pool."""
    if value is None or not pool:
        return None
    hits = sum(1 for v in pool if (v >= value if reverse else v <= value))
    return round(100.0 * hits / len(pool), 1)


def tier_of(pct: float | None) -> str | None:
    """Elite from the 90th percentile, Strong from the 70th, Average from the 40th, Weak from the
    15th, Poor below (3.9.4.1)."""
    if pct is None:
        return None
    return next(name for name, least in TIERS if pct >= least)


def rating_values(row: dict, has_wpa: bool) -> dict:
    """One Player's rating values for a season from his hub record."""
    scores = [float(v) for v in row.get("weekly") or [] if v is not None]
    out = {"ppg": row.get("ppg"), **floor_ceiling_consistency(scores), "war": row.get("war"), "weeks": len(scores)}
    if has_wpa:
        out["wpa"] = row.get("wpa")
    return out


RATING_REVERSED = ("consistency",)


def season_ratings(players: list[dict], has_wpa: bool) -> dict[str, dict]:
    """Player id -> {"pool": n, "rows": {measure: {"v", "p", "tier"}}} for one season's hub records.
    The pool is the Players at his position with POOL_MIN_WEEKS or more weeks played; a Player
    outside it keeps his values and has no percentile (3.9.4.2)."""
    values = {p["id"]: rating_values(p, has_wpa) for p in players}
    pools: dict[str, list[str]] = {}
    for p in players:
        if values[p["id"]]["weeks"] >= POOL_MIN_WEEKS:
            pools.setdefault(p["position"], []).append(p["id"])
    out = {}
    for p in players:
        mine, pool = values[p["id"]], pools.get(p["position"], [])
        rated = mine["weeks"] >= POOL_MIN_WEEKS
        rows = {}
        for k, v in mine.items():
            pct = percentile(v, [values[q][k] for q in pool if values[q][k] is not None], k in RATING_REVERSED) if rated else None
            rows[k] = {"v": v, "p": pct, "tier": tier_of(pct)}
        out[p["id"]] = {"pool": len(pool), "rows": rows}
    return out


def stat_value(spec: tuple, totals: dict[str, float], games: int) -> float | None:
    """One NFL number from a season's stat totals; None for a rate whose base is under its floor."""
    _, kind, keys, _, base = spec
    if not games:
        return None
    if base and totals.get(base[0], 0.0) < base[1]:
        return None
    if kind == "pg":
        return totals.get(keys[0], 0.0) / games
    if kind == "sum":
        return sum(totals.get(k, 0.0) for k in keys)
    bottom = totals.get(keys[1], 0.0)
    return totals.get(keys[0], 0.0) / bottom if bottom else None


def season_stat_ranks(positions: dict[str, str], totals: dict[str, dict], games: dict[str, int]) -> dict[str, dict]:
    """Player id -> {"pool": n, "rows": [{"k", "v", "p"}]}: each NFL number of his position with its
    percentile among the Players at the position with POOL_MIN_GAMES or more games (3.9.11.3)."""
    pools: dict[str, list[str]] = {}
    for pid, pos in positions.items():
        if games.get(pid, 0) >= POOL_MIN_GAMES:
            pools.setdefault(pos, []).append(pid)
    out = {}
    for pid, pos in positions.items():
        pool = pools.get(pos, [])
        rated = games.get(pid, 0) >= POOL_MIN_GAMES
        rows = []
        for spec in NFL_STATS.get(pos, ()):
            v = stat_value(spec, totals.get(pid, {}), games.get(pid, 0))
            pct = None
            if rated and v is not None:
                others = [x for x in (stat_value(spec, totals.get(q, {}), games.get(q, 0)) for q in pool) if x is not None]
                pct = percentile(v, others, spec[3])
            rows.append({"k": spec[0], "v": None if v is None else round(v, 3), "p": pct})
        out[pid] = {"pool": len(pool), "rows": rows}
    return out


def health_state(played: bool, report: str | None, listed: str | None) -> str:
    """One week's state (3.9.11.4): "play", "q" (played while listed), "out", "ir" or "" (a bye, or
    nothing on record). ``report`` is the stored NFL injury report (IR, PUP, Out); ``listed`` is the
    stored current-status file for that week (kept from Week 11 of 2026)."""
    if played:
        return "q" if report or listed in LISTED else "play"
    if report in IR_REPORTS or listed in IR_REPORTS:
        return "ir"
    if report or listed == "Out":
        return "out"
    return ""


def compare_percentiles(position: str, points: float | None, totals: list[float], pool: dict | None, war_pct: float | None) -> dict | None:
    """His percentiles for the measures Compare draws that the ratings do not cover (3.9.11.11): season
    points and each stat total against the Players at his position with POOL_MIN_WEEKS or more weeks
    played (the lowest value highest where fewer is better), and position rank, which is his WAR
    percentile, since the rank is by WAR. None for a Player outside the pool."""
    if war_pct is None or not pool:
        return None
    cols = STAT_COLUMNS.get(position, ())
    return {"points": percentile(points, pool["points"]), "pos_rank": war_pct,
            "cols": [percentile(v, pool["cols"].get(k, []), k in FEWER_IS_BETTER) for k, v in zip(cols, totals)]}


def season_leads(position: str, mine: dict, best: dict, weeks_played: int) -> list[str]:
    """The measures in which he led every Player at his position that season (3.9.11.8): points, points
    per game, WAR and each stat column. Only Players with POOL_MIN_WEEKS or more weeks played can lead,
    and ``best`` holds the best value among them: the highest, or the lowest for a column where fewer is
    better (interceptions thrown, points allowed). A lead in a highest-wins measure needs a value above
    zero; a tie marks each of the tied."""
    if weeks_played < POOL_MIN_WEEKS:
        return []
    out = []
    for key in ("points", "ppg", "war") + tuple(STAT_COLUMNS.get(position, ())):
        value, top = mine.get(key), best.get(key)
        if value is None or top is None:
            continue
        if (value <= top) if key in FEWER_IS_BETTER else (value > 0 and value >= top):
            out.append(key)
    return out


def sentence_facts(s: dict) -> list[dict]:
    """Up to MAX_FACTS facts for In a Sentence, the first that apply in the fixed rule order
    (3.9.11.6). ``s`` holds the season's numbers: rank, pos_rank, war, weeks_played, games, ppg,
    awards (kinds won), rookie, missed, scored, starts, roster_games, war_change."""
    facts: list[dict] = []
    if s.get("rank") == 1 and (s.get("war") or 0) > 0:
        facts.append({"rule": "lead_all", "war": s["war"]})
    elif s.get("pos_rank") == 1 and (s.get("war") or 0) > 0:
        facts.append({"rule": "lead_pos", "war": s["war"]})
    for kind in s.get("awards") or []:
        facts.append({"rule": "award", "kind": kind})
        break
    if not any(f["rule"].startswith("lead") for f in facts) and s.get("pos_rank") and s["pos_rank"] <= STARTER_RANK and s.get("weeks_played", 0) >= POOL_MIN_WEEKS:
        facts.append({"rule": "starter", "pos_rank": s["pos_rank"]})
    if s.get("rookie"):
        facts.append({"rule": "rookie"})
    if s.get("scored") and (s.get("missed") or 0) * 2 >= s["scored"]:
        facts.append({"rule": "missed", "missed": s["missed"], "of": s["scored"]})
    if (s.get("roster_games") or 0) >= 4 and s.get("starts") == s.get("roster_games"):
        facts.append({"rule": "every_start", "games": s["roster_games"]})
    if s.get("war_change") is not None and abs(s["war_change"]) >= WAR_CHANGE:
        facts.append({"rule": "war_up" if s["war_change"] > 0 else "war_down", "change": round(abs(s["war_change"]), 2)})
    if s.get("weeks_played", 0) < POOL_MIN_WEEKS:
        facts.append({"rule": "few", "weeks": s.get("weeks_played", 0)})
    if (s.get("war") or 0) < 0 and s.get("weeks_played", 0) >= POOL_MIN_WEEKS:
        facts.append({"rule": "below", "war": s["war"]})
    if not facts:
        facts.append({"rule": "line", "games": s.get("games", 0), "ppg": s.get("ppg"), "pos_rank": s.get("pos_rank")})
    return facts[:MAX_FACTS]


def honours_of(pid: str, awards: dict | None, titles: list[dict]) -> list[dict]:
    """His honours (3.9.11.7): each finished season's awards he won, his places on the First, Second
    and All-Rookie Teams, his playoff awards, and each title won on the champion's roster."""
    out = []
    for season, a in sorted(((awards or {}).get("seasons") or {}).items()):
        if a.get("status") != "final":
            continue
        player = a.get("player") or {}
        for kind in ("mvp", "rookie", "comeback", "improved", "twelfth_man"):
            leaders = (player.get(kind) or {}).get("leaders") or []
            if leaders and str(leaders[0].get("id")) == pid:
                out.append({"season": season, "kind": kind})
        teams = player.get("all_fantasy") or {}
        for kind, key in (("first_team", "first"), ("second_team", "second")):
            if any(str(r.get("id")) == pid for r in teams.get(key) or []):
                out.append({"season": season, "kind": kind})
        if any(str(r.get("id")) == pid for r in player.get("all_rookie") or []):
            out.append({"season": season, "kind": "all_rookie"})
        playoff = a.get("playoff") or {}
        final = playoff.get("championship") or {}
        if str(final.get("id")) == pid and final.get("status") == "final":
            out.append({"season": season, "kind": "championship_mvp"})
        if any(str(r.get("id")) == pid and r.get("status") == "final" for r in playoff.get("semi_finals") or []):
            out.append({"season": season, "kind": "semi_final_mvp"})
    for t in titles or []:
        out.append({"season": str(t.get("season")), "kind": "champion"})
    return sorted(out, key=lambda h: (h["season"], h["kind"]))


def season_rows(log: list[dict], roster_war: dict | None) -> list[dict]:
    """The Seasons rows of one season (3.9.8.1): one for each Manager whose roster held him and one
    for his games on no roster (manager None), each with games, starts and WAR of that stretch."""
    shares = dict((roster_war or {}).get("rosters") or {})
    free = float((roster_war or {}).get("free_agent") or 0.0)
    rows: dict[str | None, dict] = {}
    for line in log:
        if line.get("state") not in ("play", "q"):
            continue
        row = rows.setdefault(line.get("mgr"), {"manager": line.get("mgr"), "games": 0, "starts": 0, "points": 0.0})
        row["games"] += 1
        row["starts"] += 1 if line.get("started") else 0
        row["points"] += float(line.get("pts") or 0.0)
    for uid in shares:
        rows.setdefault(uid, {"manager": uid, "games": 0, "starts": 0, "points": 0.0})
    if abs(free) >= 0.005:
        rows.setdefault(None, {"manager": None, "games": 0, "starts": 0, "points": 0.0})
    out = []
    for uid, row in rows.items():
        row["war"] = round(float(shares.get(uid, 0.0)) if uid is not None else free, 2)
        row["points"] = round(row["points"], 1)
        out.append(row)
    return sorted(out, key=lambda r: (r["manager"] is None, -r["games"], str(r["manager"])))


# -- gathering ----------------------------------------------------------------------------------------

def _rank(value: float, others: list[float]) -> int:
    return 1 + sum(1 for v in others if v > value)


def _acquired(pid: str, holder: str | None, draft: dict | None, managers: dict | None) -> dict | None:
    """How his Manager got him: the latest of a draft pick, a trade and a pickup by that Manager."""
    if not holder:
        return None
    events = []
    for season, d in ((draft or {}).get("seasons") or {}).items():
        for pick in d.get("picks") or []:
            if str((pick.get("player") or {}).get("id")) == pid and str(pick.get("user")) == holder:
                events.append(((str(season), 0), {"kind": "keeper" if pick.get("keeper") else "draft", "season": str(season), "label": pick.get("label")}))
    for m in (managers or {}).get("managers") or []:
        if str(m.get("user_id")) != holder:
            continue
        for season, moves in (m.get("moves") or {}).items():
            for a in moves.get("added") or []:
                if str(a.get("pid")) == pid:
                    events.append(((str(season), int(a.get("week") or 0) + 1), {"kind": "pickup", "season": str(season), "week": a.get("week"), "bid": a.get("bid"), "via": a.get("via")}))
            for t in moves.get("trades") or []:
                if any(str(p.get("pid")) == pid for p in (t.get("got") or {}).get("players") or []):
                    events.append(((str(season), int(t.get("week") or 0) + 1), {"kind": "trade", "season": str(season), "week": t.get("week")}))
    return max(events, key=lambda e: e[0])[1] if events else None


def _draft_grade(pid: str, draft: dict | None) -> dict | None:
    picks = [(str(season), pick) for season, d in ((draft or {}).get("seasons") or {}).items() for pick in d.get("picks") or []
             if str((pick.get("player") or {}).get("id")) == pid and not pick.get("keeper")]
    if not picks:
        return None
    season, pick = min(picks, key=lambda x: x[0])
    return {"season": season, "label": pick.get("label"), "grade": pick.get("hit_bust"), "user": str(pick.get("user")) if pick.get("user") else None}


def _season_frame(store, league_key: str, season: str, stored: dict, hub: dict, games: dict | None, current: bool) -> dict:
    """What every Player of one season shares: stat lines, reports, who held whom each week, the
    lineup slots and WPA of the week files, the rating and stat percentiles, and the WAR ranks."""
    from ffapp.injury_reports import read_reports

    from ffapp.stats import actual_points, played as stat_played

    weeks = [int(w) for w in stored.get("weeks") or []]
    data = store.read_season(league_key, season)
    scoring = data.league.get("scoring_settings") or {}
    # The WAR record covers the regular season. The league's later weeks (its playoffs) are added to the
    # game lines from the stored matchups and stat lines, for each week with a score on record.
    playoff_start = int((data.league.get("settings") or {}).get("playoff_week_start") or 0)
    later = sorted(int(w) for w, ms in (data.matchups or {}).items()
                   if weeks and playoff_start and int(w) >= playoff_start and int(w) > max(weeks) and any((m.get("points") or 0) > 0 for m in ms))
    regular = list(weeks)
    weeks = regular + later
    owner = {r.get("roster_id"): (str(r["owner_id"]) if r.get("owner_id") else None) for r in data.rosters}
    held: dict[int, dict[str, tuple]] = {}
    for week in weeks:
        for m in (data.matchups or {}).get(week) or []:
            starters = set(str(x) for x in m.get("starters") or [])
            for pid in m.get("players") or []:
                held.setdefault(week, {})[str(pid)] = (owner.get(m.get("roster_id")), str(pid) in starters)
    extra: dict[int, dict[str, float]] = {}          # week -> Player id -> points, for the weeks after the WAR record
    for week in later:
        league_points = {str(pid): float(v) for m in (data.matchups or {}).get(week) or [] for pid, v in (m.get("players_points") or {}).items() if v is not None}
        for pid, rec in (store.read_stats(season, week) or {}).items():
            if stat_played(rec):
                extra.setdefault(week, {})[str(pid)] = league_points.get(str(pid), actual_points(rec, scoring))
    stats = {week: store.read_stats(season, week) or {} for week in weeks}
    slots: dict[int, dict[str, tuple]] = {}
    if current:
        for week, payload in ((games or {}).get("weeks") or {}).items():
            for game in payload.get("games") or []:
                for team in game.get("teams") or []:
                    for row in team.get("lineup") or []:
                        if row.get("player_id"):
                            slots.setdefault(int(week), {})[str(row["player_id"])] = (row.get("slot"), row.get("wpa") if game.get("state") == "final" else None)
                    for row in team.get("bench") or []:
                        if row.get("player_id"):
                            slots.setdefault(int(week), {}).setdefault(str(row["player_id"]), (row.get("group") or "bench", None))
    players = hub.get("players") or []
    positions = {p["id"]: p["position"] for p in players}
    totals: dict[str, dict[str, float]] = {}
    nfl_games: dict[str, int] = {}
    for week in regular:
        for pid, rec in stats[week].items():
            st = rec.get("stats") or {}
            if pid not in positions or not (st.get("gp") or st.get("gms_active")):
                continue
            nfl_games[pid] = nfl_games.get(pid, 0) + 1
            t = totals.setdefault(pid, {})
            for k, v in st.items():
                if isinstance(v, (int, float)):
                    t[k] = max(t.get(k, 0.0), float(v)) if k in LONGEST else t.get(k, 0.0) + float(v)
    scored = [p for p in players if p.get("mvp_score") is not None]
    # the best season value at each position, for the season leads (3.9.11.8)
    best: dict[str, dict[str, float]] = {}
    for p in players:
        top = best.setdefault(p["position"], {})
        weeks_played = sum(1 for v in p.get("weekly") or [] if v is not None)
        if weeks_played < POOL_MIN_WEEKS:                # a backup with a few games leads nothing, and sets no mark to beat
            continue
        mine = {"points": p.get("points"), "war": p.get("war"), "ppg": p.get("ppg")}
        mine.update({k: round(float(totals.get(p["id"], {}).get(k) or 0.0), 1) for k in STAT_COLUMNS.get(p["position"], ())})
        for k, v in mine.items():
            if v is None:
                continue
            if k in FEWER_IS_BETTER:
                top[k] = min(v, top.get(k, float("inf")))
            else:
                top[k] = max(v, top.get(k, float("-inf")))
    # the pool Compare's percentiles are taken against (3.9.11.11)
    cmp_pool: dict[str, dict] = {}
    for p in players:
        if sum(1 for v in p.get("weekly") or [] if v is not None) < POOL_MIN_WEEKS:
            continue
        pool = cmp_pool.setdefault(p["position"], {"points": [], "cols": {}})
        if p.get("points") is not None:
            pool["points"].append(p["points"])
        for k in STAT_COLUMNS.get(p["position"], ()):
            pool["cols"].setdefault(k, []).append(round(float(totals.get(p["id"], {}).get(k) or 0.0), 1))
    # each week's points by position, for the week's rank at the position (3.9.11.5)
    week_points: dict[int, dict[str, list[float]]] = {}
    for pid, sp in (stored.get("players") or {}).items():
        for w in sp.get("weekly") or []:
            if w.get("played") and pid in positions:
                week_points.setdefault(int(w["week"]), {}).setdefault(positions[pid], []).append(float(w["score"]))
    for week, points in extra.items():
        for pid, value in points.items():
            if pid in positions:
                week_points.setdefault(week, {}).setdefault(positions[pid], []).append(value)
    return {
        "weeks": weeks, "regular": regular, "extra": extra, "week_points": week_points, "best": best, "cmp": cmp_pool, "held": held, "stats": stats, "slots": slots, "reports": read_reports(store, season),
        "listed": {week: store.read_injuries(season, week) or {} for week in weeks},
        "playoff_start": playoff_start,
        "ratings": season_ratings(players, bool(hub.get("has_wpa"))), "nfl": season_stat_ranks(positions, totals, nfl_games), "totals": totals,
        "wars": [p["war"] for p in players], "pos_wars": {pos: [p["war"] for p in players if p["position"] == pos] for pos in set(positions.values())},
        "mvp_scores": [p["mvp_score"] for p in scored], "by_id": {p["id"]: p for p in players}, "status": hub.get("status"),
        "has_wpa": bool(hub.get("has_wpa")),
    }


def _log(pid: str, position: str, stored_player: dict, frame: dict) -> list[dict]:
    """His game lines for one season (3.9.11.5), one for each scored week."""
    cols = STAT_COLUMNS.get(position, ())
    played = {int(w["week"]): float(w["score"]) for w in stored_player.get("weekly") or [] if w.get("played")}
    for week, points in frame["extra"].items():          # the league's weeks after the WAR record: its playoffs
        if pid in points:
            played[week] = points[pid]
    out = []
    for week in frame["weeks"]:
        rec = frame["stats"][week].get(pid) or {}
        state = health_state(week in played, (frame["reports"].get(str(week)) or {}).get(pid), frame["listed"][week].get(pid))
        mgr, started = frame["held"].get(week, {}).get(pid, (None, False))
        slot, wpa = frame["slots"].get(week, {}).get(pid, (None, None))
        line = {"w": week, "state": state, "mgr": mgr, "started": bool(started), "slot": slot,
                "po": bool(frame["playoff_start"] and week >= frame["playoff_start"])}
        if week in played:
            st = rec.get("stats") or {}
            line.update({"opp": rec.get("opponent"), "pts": round(played[week], 1), "st": [round(float(st.get(k) or 0.0), 1) for k in cols],
                         "rk": _rank(played[week], frame["week_points"].get(week, {}).get(position, []))})
            if wpa is not None:
                line["wpa"] = round(float(wpa), 3)
        out.append(line)
    return out


def profile_export(store, config, league_key: str, hub: dict | None, roster_war: dict | None = None, managers: dict | None = None,
                   draft: dict | None = None, awards: dict | None = None, games: dict | None = None, trades: dict | None = None) -> dict | None:
    """``{"names": [...], "files": {Player id: payload}}`` for one league, or None without hub files.
    Every argument after ``league_key`` is one of the build's own exports for the league."""
    from ffapp.player_journey import against_of, journey_of, league_against, league_journeys
    from ffapp.war import read_war

    if not hub or not hub.get("files"):
        return None
    journeys = league_journeys(store, league_key, draft, trades)     # every Player's events (3.9.11.9)
    records = league_against(store, league_key)                      # and started games by opposing Manager (3.9.11.10)
    seasons = sorted(hub["files"])
    current = hub["index"]["current"]
    bios = (store.read_bios() or {}).get("players") or {}
    frames = {}
    stored = {}
    for season in seasons:
        stored[season] = read_war(store, league_key, season) or {}
        frames[season] = _season_frame(store, league_key, season, stored[season], hub["files"][season], games, season == current)
    team_names = {str(m.get("user_id")): m.get("team_name") for m in (managers or {}).get("managers") or []}
    clubs = {(uid, str(rec.get("player_id"))): rec for uid, m in ((roster_war or {}).get("managers") or {}).items() for rec in m.get("players") or []}
    rw_players = (roster_war or {}).get("players") or {}
    latest_listed = next((found for found in (store.read_injuries(current, week) for week in range(18, 0, -1)) if found), {})   # the newest status file

    ids: dict[str, str] = {}
    for season in seasons:
        for p in hub["files"][season]["players"]:
            ids[p["id"]] = season                      # his latest season
    files, names = {}, []
    for pid, last in ids.items():
        me = frames[last]["by_id"][pid]
        position = me["position"]
        holder = me.get("manager") if last == current else None
        titles = (rw_players.get(pid) or {}).get("titles") or []
        honours = honours_of(pid, awards, titles)
        bio = {k: v for k, v in (bios.get(pid) or {}).items() if k in ("birth_date", "college", "height", "weight", "number", "rookie_season", "years_exp")}
        out_seasons = {}
        prev_war = None
        for season in seasons:
            frame = frames[season]
            row = frame["by_id"].get(pid)
            if not row:
                prev_war = None
                continue
            log = _log(pid, position, (stored[season].get("players") or {}).get(pid) or {}, frame)
            regular = [line for line in log if line["w"] in frame["regular"]]      # season totals and rows are the regular season's, as the WAR record is
            rows = season_rows(regular, ((rw_players.get(pid) or {}).get("seasons") or {}).get(season))
            health = [line["state"] for line in regular]
            ratings = frame["ratings"][pid]
            weeks_played = ratings["rows"]["weeks"]["v"]
            rank, pos_rank = _rank(row["war"], frame["wars"]), _rank(row["war"], frame["pos_wars"][position])
            on_roster = [r for r in rows if r["manager"] is not None]
            final = frame["status"] == "final"
            facts = sentence_facts({
                "rank": rank, "pos_rank": pos_rank, "war": row["war"], "weeks_played": weeks_played, "games": row["games"], "ppg": row["ppg"],
                "awards": [h["kind"] for h in honours if h["season"] == season and h["kind"] != "champion"] if final else [],
                "rookie": bio.get("rookie_season") is not None and str(bio["rookie_season"]) == season,
                "missed": sum(1 for h in health if h in ("out", "ir")), "scored": len(health),
                "starts": sum(r["starts"] for r in on_roster), "roster_games": sum(r["games"] for r in on_roster),
                "war_change": None if prev_war is None else row["war"] - prev_war,
            })
            totals = frame["totals"].get(pid, {})
            stat_totals = [round(float(totals.get(k) or 0.0), 1) for k in STAT_COLUMNS.get(position, ())]
            mine = {"points": row["points"], "war": row["war"], "ppg": row["ppg"]}
            mine.update({k: round(float(totals.get(k) or 0.0), 1) for k in STAT_COLUMNS.get(position, ())})
            out_seasons[season] = {
                "status": frame["status"], "scored": len(frame["regular"]), "games": row["games"], "points": row["points"], "ppg": row["ppg"], "war": row["war"],
                "rank": rank, "of": len(frame["wars"]), "pos_rank": pos_rank,
                "mvp": None if row.get("mvp_score") is None else {"score": row["mvp_score"], "rank": _rank(row["mvp_score"], frame["mvp_scores"])},
                "team": row.get("team"), "ratings": ratings, "nfl": frame["nfl"].get(pid, {"pool": 0, "rows": []}), "facts": facts, "rows": rows,
                "totals": stat_totals,
                "pct": compare_percentiles(position, row["points"], stat_totals, frame["cmp"].get(position), ratings["rows"]["war"]["p"]),
                "leads": season_leads(position, mine, frame["best"].get(position, {}), weeks_played), "log": log,
            }
            prev_war = row["war"]
        club = clubs.get((holder, pid)) if holder else None
        now_week = max(frames[current]["weeks"] or [0])
        now_slot = frames[current]["slots"].get(now_week, {}).get(pid, (None, None))[0] if last == current else None
        files[pid] = {
            "id": pid, "name": me["name"], "position": position, "team": me.get("team"), "league_key": league_key, "current": current,
            "bio": bio, "manager": holder, "team_name": team_names.get(holder) if holder else None,
            "now": {"week": now_week, "status": latest_listed.get(pid) if last == current else None, "slot": now_slot},
            "acquired": _acquired(pid, holder, draft, managers),
            "since": min(club["seasons"]) if club and club.get("seasons") else None,
            "club": {"tier": club.get("tier"), "score": club.get("club_score")} if club else None,
            "draft": _draft_grade(pid, draft), "honours": honours,
            "career_war": round(sum(s["war"] for s in out_seasons.values()), 2),
            "columns": list(STAT_COLUMNS.get(position, ())), "seasons": out_seasons,
            "journey": journey_of(pid, journeys, honours, {str(t.get("season")): (str(t["user"]) if t.get("user") else None) for t in titles}),
            "against": against_of(records.get(pid), {s: body["ppg"] for s, body in out_seasons.items()}),
        }
        names.append({"id": pid, "name": me["name"], "position": position, "team": me.get("team")})
    names.sort(key=lambda n: (str(n["name"]).lower(), n["id"]))
    return {"names": names, "files": files}
