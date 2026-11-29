"""The weekly recap: findings scored for how unusual they are, the lead story and two stories chosen
from them, six awards with League record and Season best tags, the record band and Forecast
movement, for every finished week of the current season. Findings are data; the site's
``next/recap-text.js`` turns each kind into text with templates that carry copy IDs. Derived from
the week files, the as-of Forecasts and the records export, so a rebuild gives the same recap.
See Calculations.txt section 29 and docs/recap.md.
"""

from __future__ import annotations

from datetime import datetime, timezone

# ---- score constants (Calculations.txt section 29) -----------------------------------------------
UPSET_SPAN = 0.5           # upset: (0.5 - p) / 0.5
FORECAST_MIN = 0.10        # a Forecast move needs at least 10 points ...
FORECAST_FULL = 0.50       # ... and scores 1 at 50 points
CLINCH_SCORE = 0.3         # first 100% or 0% Playoff Forecast: news, but rarely the lead
STREAK_MIN = 3             # streak: at least 3 in a row ...
STREAK_BASE, STREAK_SPAN = 2, 10  # ... scored (length - 2) / 10
LINEUP_MIN = 10.0          # lineup choices: at least 10 points ...
LINEUP_FULL = 60.0         # ... scored |points| / 60
CLOSE_MARGIN = 5.0         # close game: under 5 points, scored 1 - margin / 5
CHAMPION_SCORE = 1.0
SECOND_WEIGHT = 0.5        # a story scores its top finding plus half its second
STORY_FLOOR = 0.05         # a group whose only finding scores under this is not a story
STORIES = 2                # stories after the lead
SEASON_BEST_FROM = 4       # a Season best tag needs at least 3 earlier weeks to beat
BEST_POSITIONS = ("ALL", "QB", "RB", "WR", "TE")
FLEX_SLOTS = {"FLEX", "SUPER_FLEX", "REC_FLEX", "WRRB_FLEX", "IDP_FLEX"}   # no Player record awards for these
AWARD_RECORD_LIST = {"top_score": ("weekly", "high_team"), "low_score": ("weekly", "low_team"),
                     "closest_game": ("weekly", "closest"), "best_player": ("players", "best_games")}


def _r(x: float, nd: int = 2) -> float:
    return round(float(x), nd)


def finding(kind: str, users: list[str], values: dict, score: float, players: list[dict] | None = None) -> dict:
    """One finding: its kind, the Managers (lead first) and Players it names, its values and a 0-1 score."""
    return {"kind": kind, "users": users, "players": players or [], "values": values, "score": _r(max(0.0, min(1.0, score)), 4)}


def _player(row: dict) -> dict:
    return {"player_id": row.get("player_id"), "name": row.get("name"), "position": row.get("position")}


def _finished_games(week: dict) -> list[dict]:
    return [g for g in week.get("games", []) if g.get("state") == "final" and len(g.get("teams", [])) == 2
            and all(t.get("actual") is not None for t in g["teams"])]


def _sides(game: dict, users: dict[int, str]) -> tuple[dict, dict] | None:
    """(winner team, loser team), or None for a tie."""
    a, b = game["teams"]
    if a["actual"] == b["actual"]:
        return None
    return (a, b) if a["actual"] > b["actual"] else (b, a)


def _starters(team: dict) -> list[dict]:
    return [r for r in team.get("lineup") or [] if r.get("player_id") and r.get("points") is not None]


# ---- detectors: one week file ---------------------------------------------------------------------

def upset_findings(week: dict, users: dict[int, str]) -> list[dict]:
    out = []
    for g in _finished_games(week):
        sides = _sides(g, users)
        if not sides:
            continue
        w, l = sides
        p = w.get("win_prob")
        if p is None or p >= 0.5:
            continue
        out.append(finding("upset", [users[w["roster_id"]], users[l["roster_id"]]],
                           {"points": _r(w["actual"]), "opp_points": _r(l["actual"]), "win_prob": _r(p, 4)}, (UPSET_SPAN - p) / UPSET_SPAN))
    return out


def close_game_findings(week: dict, users: dict[int, str]) -> list[dict]:
    out = []
    for g in _finished_games(week):
        a, b = g["teams"]
        margin = abs(a["actual"] - b["actual"])
        if margin >= CLOSE_MARGIN:
            continue
        w, l = _sides(g, users) or (a, b)
        out.append(finding("close_game", [users[w["roster_id"]], users[l["roster_id"]]],
                           {"points": _r(w["actual"]), "opp_points": _r(l["actual"]), "margin": _r(margin), "tie": margin == 0},
                           1 - margin / CLOSE_MARGIN))
    return out


def lineup_findings(week: dict, users: dict[int, str]) -> list[dict]:
    out = []
    for g in _finished_games(week):
        sides = _sides(g, users)
        for t in g["teams"]:
            lc = t.get("lineup_choices")
            if lc is None or abs(lc) < LINEUP_MIN:
                continue
            result = "T" if not sides else ("W" if sides[0] is t else "L")
            out.append(finding("lineup_choices", [users[t["roster_id"]]],
                               {"points": _r(lc, 1), "result": result, "score": _r(t["actual"])}, abs(lc) / LINEUP_FULL))
    return out


# ---- detectors: the season so far -----------------------------------------------------------------

def forecast_findings(n: int, forecasts: dict[int, dict[str, float]]) -> list[dict]:
    """Forecast moves and first clinched or out, from the as-of Forecasts (week -> user -> Playoff Forecast)."""
    before, after = forecasts.get(n - 1), forecasts.get(n)
    if not before or not after:
        return []
    out = []
    earlier = [forecasts[w] for w in sorted(forecasts) if w < n]
    for user, now in sorted(after.items()):
        was = before.get(user)
        if was is None or now is None:
            continue
        change = now - was
        if abs(change) >= FORECAST_MIN - 1e-9:
            history = [(w, forecasts[w][user]) for w in sorted(forecasts) if w < n - 1 and forecasts[w].get(user) is not None]
            pick = min if change > 0 else max  # a climb recalls the season low, a fall the season high
            extreme = pick(history, key=lambda wv: wv[1]) if history else None
            values = {"before": _r(was, 4), "after": _r(now, 4), "change": _r(change, 4)}
            if extreme and ((change > 0 and extreme[1] < was) or (change < 0 and extreme[1] > was)):
                values.update({"extreme": _r(extreme[1], 4), "extreme_week": extreme[0]})
            out.append(finding("forecast_move", [user], values, abs(change) / FORECAST_FULL))
        for edge, kind in ((1.0, "clinched"), (0.0, "out")):
            if now == edge and all(f.get(user) != edge for f in earlier):
                out.append(finding(kind, [user], {"before": _r(was, 4)}, CLINCH_SCORE))
    return out


def streak_findings(n: int, weeks: dict[int, dict], users: dict[int, str]) -> list[dict]:
    """A run of at least 3 wins or 3 losses ending in week n, from every finished game so far."""
    results: dict[str, list[tuple[int, str]]] = {}
    for w in sorted(weeks):
        if w > n:
            break
        for g in _finished_games(weeks[w]):
            sides = _sides(g, users)
            for t in g["teams"]:
                r = "T" if not sides else ("W" if sides[0] is t else "L")
                results.setdefault(users[t["roster_id"]], []).append((w, r))
    out = []
    for user, rows in sorted(results.items()):
        if not rows or rows[-1][0] != n or rows[-1][1] not in ("W", "L"):
            continue
        last, length = rows[-1][1], 0
        for _, r in reversed(rows):
            if r != last:
                break
            length += 1
        if length >= STREAK_MIN:
            out.append(finding("streak", [user], {"result": last, "length": length}, (length - STREAK_BASE) / STREAK_SPAN))
    return out


def champion_findings(week: dict, users: dict[int, str]) -> list[dict]:
    for g in _finished_games(week):
        if g.get("bracket") == "winners" and g.get("place") == 1:
            sides = _sides(g, users)
            if sides:
                w, l = sides
                return [finding("champion", [users[w["roster_id"]], users[l["roster_id"]]],
                                {"points": _r(w["actual"]), "opp_points": _r(l["actual"])}, CHAMPION_SCORE)]
    return []


def week_findings(n: int, weeks: dict[int, dict], forecasts: dict[int, dict[str, float]], users: dict[int, str]) -> list[dict]:
    week = weeks[n]
    found = upset_findings(week, users) + close_game_findings(week, users) + lineup_findings(week, users)
    found += streak_findings(n, weeks, users) + champion_findings(week, users)
    if not week.get("playoffs"):
        found += forecast_findings(n, forecasts)
    return sorted(found, key=lambda f: (-f["score"], f["kind"], f["users"]))


# ---- stories ---------------------------------------------------------------------------------------

def pick_stories(findings: list[dict], names: dict[str, str]) -> tuple[dict | None, list[dict]]:
    """Group findings by lead Manager; a group scores top + 0.5 x second; the best is the lead and
    the next two are the stories. Ties: higher top score, then display name."""
    groups: dict[str, list[dict]] = {}
    for f in findings:
        groups.setdefault(f["users"][0], []).append(f)
    scored = []
    for user, fs in groups.items():
        fs = sorted(fs, key=lambda f: (-f["score"], f["kind"]))
        total = fs[0]["score"] + (SECOND_WEIGHT * fs[1]["score"] if len(fs) > 1 else 0.0)
        if len(fs) == 1 and fs[0]["score"] < STORY_FLOOR:
            continue
        scored.append({"user": user, "kind": fs[0]["kind"], "score": _r(total, 4), "findings": fs})
    scored.sort(key=lambda s: (-s["score"], -s["findings"][0]["score"], (names.get(s["user"]) or s["user"]).lower()))
    if not scored:
        return None, []
    return scored[0], scored[1:1 + STORIES]


# ---- awards ----------------------------------------------------------------------------------------

def _week_awards(week: dict, users: dict[int, str]) -> dict[str, dict]:
    """The week's raw award winners, before tags."""
    games = _finished_games(week)
    teams = [t for g in games for t in g["teams"]]
    if not teams:
        return {}
    awards: dict[str, dict] = {}
    by_score = sorted(teams, key=lambda t: (-t["actual"], t["roster_id"]))
    top, low = by_score[0], by_score[-1]
    awards["top_score"] = {"user": users[top["roster_id"]], "value": _r(top["actual"]),
                           "margin": _r(top["actual"] - by_score[1]["actual"]) if len(by_score) > 1 else None}
    awards["low_score"] = {"user": users[low["roster_id"]], "value": _r(low["actual"]),
                           "margin": _r(by_score[-2]["actual"] - low["actual"]) if len(by_score) > 1 else None}
    starters = sorted(((r, t) for t in teams for r in _starters(t)), key=lambda rt: (-rt[0]["points"], str(rt[0]["player_id"])))
    if starters:
        (row, team) = starters[0]
        awards["best_player"] = {"user": users[team["roster_id"]], "value": _r(row["points"]), "player": _player(row),
                                 "projected": _r(row["projected"]) if row.get("projected") is not None else None,
                                 "margin": _r(row["points"] - starters[1][0]["points"]) if len(starters) > 1 else None}
    choices = [t for t in teams if t.get("lineup_choices") is not None]
    if choices:
        best = max(choices, key=lambda t: (t["lineup_choices"], -t["roster_id"]))
        game = next(g for g in games if best in g["teams"])
        sides = _sides(game, users)
        awards["best_lineup"] = {"user": users[best["roster_id"]], "value": _r(best["lineup_choices"], 1),
                                 "result": "T" if not sides else ("W" if sides[0] is best else "L")}
    with_wpa = sorted(((r, t) for t in teams for r in _starters(t) if r.get("wpa") is not None),
                      key=lambda rt: (rt[0]["wpa"], str(rt[0]["player_id"])))
    if with_wpa:
        row, team = with_wpa[0]
        awards["costliest_player"] = {"user": users[team["roster_id"]], "value": _r(row["wpa"], 4), "player": _player(row),
                                      "points": _r(row["points"]), "projected": _r(row["projected"]) if row.get("projected") is not None else None}
    closest = min(games, key=lambda g: (abs(g["teams"][0]["actual"] - g["teams"][1]["actual"]), g["key"]))
    w, l = _sides(closest, users) or tuple(closest["teams"])
    awards["closest_game"] = {"user": users[w["roster_id"]], "opp": users[l["roster_id"]], "value": _r(abs(w["actual"] - l["actual"])),
                              "points": _r(w["actual"]), "opp_points": _r(l["actual"])}
    return awards


AWARD_ORDER = ("top_score", "low_score", "best_player", "best_lineup", "costliest_player", "closest_game")
HIGHER_IS_BEST = {"top_score": True, "low_score": False, "best_player": True, "best_lineup": True,
                  "costliest_player": False, "closest_game": False}


def _as_of(entries: list[dict], season: str, n: int) -> list[dict]:
    """A record list as it stood after week n of the current season."""
    return [e for e in entries if str(e.get("season")) < season or (str(e.get("season")) == season and int(e.get("week") or 0) <= n)]


def _record_list(records: dict, kind: str) -> list[dict]:
    group, name = AWARD_RECORD_LIST[kind]
    lists = (records or {}).get(group, {}).get(name, [])
    return lists.get("ALL", []) if isinstance(lists, dict) else lists


def awards(n: int, weeks: dict[int, dict], records: dict, season: str, users: dict[int, str]) -> list[dict]:
    current = _week_awards(weeks[n], users)
    earlier = [_week_awards(weeks[w], users) for w in sorted(weeks) if w < n]
    out = []
    for kind in AWARD_ORDER:
        a = current.get(kind)
        if not a:
            continue
        tag = None
        if kind in AWARD_RECORD_LIST:
            top = _as_of(_record_list(records, kind), season, n)[:1]
            if top:
                e = top[0]
                same = (str(e.get("season")) == season and int(e.get("week") or 0) == n and abs(float(e["value"]) - a["value"]) < 0.01
                        and (e.get("user") == a["user"] or (kind == "best_player" and str(e.get("player_id")) == str(a["player"]["player_id"]))))
                if same:
                    tag = "league_record"
        if tag is None:
            prev = [w[kind]["value"] for w in earlier if kind in w]
            if n >= SEASON_BEST_FROM and prev and (a["value"] > max(prev) if HIGHER_IS_BEST[kind] else a["value"] < min(prev)):
                tag = "season_best"
        out.append({"kind": kind, **a, "tag": tag})
    return out


def _lineup_positions(week: dict) -> list[str]:
    """The positions with their own lineup slot that week (flex slots left out), in a fixed order."""
    order = ["QB", "RB", "WR", "TE", "K", "DEF"]
    slots = {r.get("slot") for g in week.get("games", []) for t in g.get("teams", []) for r in t.get("lineup") or []}
    return [p for p in order if p in slots] + sorted(p for p in slots - FLEX_SLOTS - set(order) if p)


def player_record_awards(n: int, weeks: dict[int, dict], records: dict, season: str, users: dict[int, str],
                         best_player: dict | None = None) -> list[dict]:
    """An extra award for each lineup position whose best starter set a record that week: the position's
    best game in league history (League record) or, from week 4, this season (Season best)
    (weekly-recap 2.13.3.4). Left out when the Best Player award already holds the same record."""
    out = []
    lists = ((records or {}).get("players") or {}).get("best_games") or {}
    for pos in _lineup_positions(weeks[n]):
        rows = sorted(((r, t) for g in _finished_games(weeks[n]) for t in g["teams"] for r in _starters(t) if r.get("position") == pos),
                      key=lambda rt: (-rt[0]["points"], str(rt[0]["player_id"])))
        if not rows:
            continue
        row, team = rows[0]
        tag = None
        top = _as_of(lists.get(pos, []), season, n)[:1]
        if top and str(top[0].get("season")) == season and int(top[0].get("week") or 0) == n                 and str(top[0].get("player_id")) == str(row["player_id"]) and abs(float(top[0]["value"]) - row["points"]) < 0.01:
            tag = "league_record"
        elif n >= SEASON_BEST_FROM:
            earlier = [r["points"] for w in sorted(weeks) if w < n for g in _finished_games(weeks[w]) for t in g["teams"]
                       for r in _starters(t) if r.get("position") == pos]
            if earlier and row["points"] > max(earlier):
                tag = "season_best"
        if not tag:
            continue
        if best_player and best_player.get("tag") == tag and str(best_player["player"]["player_id"]) == str(row["player_id"]):
            continue
        out.append({"kind": "player_record", "position": pos, "user": users[team["roster_id"]], "value": _r(row["points"]),
                    "player": _player(row), "tag": tag})
    return out


# ---- record band -----------------------------------------------------------------------------------

def records_held(n: int, records: dict, season: str) -> list[dict]:
    out = []
    for kind, entries in sorted(((records or {}).get("weekly") or {}).items()):
        top = _as_of(entries, season, n)[:1]
        if top and str(top[0].get("season")) == season:
            e = top[0]
            out.append({"kind": kind, "value": e["value"], "user": e.get("user"), "opp": e.get("opp"), "week": int(e["week"]),
                        "new": int(e["week"]) == n})
    return out


def season_best_players(n: int, weeks: dict[int, dict], users: dict[int, str]) -> list[dict]:
    best: dict[str, dict] = {}
    for w in sorted(weeks):
        if w > n:
            break
        for g in _finished_games(weeks[w]):
            for t in g["teams"]:
                for row in _starters(t):
                    for pos in ("ALL", row.get("position")):
                        if pos not in BEST_POSITIONS:
                            continue
                        if pos not in best or row["points"] > best[pos]["value"]:
                            best[pos] = {"position": pos, "player": _player(row), "value": _r(row["points"]),
                                         "user": users[t["roster_id"]], "week": w}
    return [{**best[p], "new": best[p]["week"] == n} for p in BEST_POSITIONS if p in best]


def movement(n: int, week: dict, forecasts: dict[int, dict[str, float]]) -> list[dict] | None:
    if week.get("playoffs"):
        return None
    before, after = forecasts.get(n - 1), forecasts.get(n)
    if not before or not after:
        return None
    return [{"user": u, "before": _r(before[u], 4) if before.get(u) is not None else None, "after": _r(v, 4)}
            for u, v in sorted(after.items(), key=lambda kv: (-(kv[1] or 0), kv[0])) if v is not None]


def season_table(n: int, weeks: dict[int, dict], users: dict[int, str]) -> list[dict]:
    """Every Manager's points, rank by points among the teams that played, and result in each finished
    week up to n, with record and points for; sorted by wins, then points for (weekly-recap 2.13.8)."""
    rows: dict[str, dict] = {}
    for w in sorted(weeks):
        if w > n or weeks[w].get("kind") != "final":
            continue
        games = _finished_games(weeks[w])
        scores = [t["actual"] for g in games for t in g["teams"]]
        for g in games:
            sides = _sides(g, users)
            for t in g["teams"]:
                user = users[t["roster_id"]]
                result = "T" if not sides else ("W" if sides[0] is t else "L")
                row = rows.setdefault(user, {"user": user, "weeks": [], "record": {"w": 0, "l": 0, "t": 0}, "points_for": 0.0})
                row["weeks"].append({"week": w, "points": _r(t["actual"]), "rank": 1 + sum(1 for x in scores if x > t["actual"]), "result": result})
                row["record"][result.lower()] += 1
                row["points_for"] += t["actual"]
    for row in rows.values():
        row["points_for"] = _r(row["points_for"])
    return sorted(rows.values(), key=lambda r: (-r["record"]["w"], -r["points_for"], r["user"]))


# ---- the season ------------------------------------------------------------------------------------

def week_recap(n: int, weeks: dict[int, dict], records: dict, forecasts: dict[int, dict[str, float]],
               users: dict[int, str], names: dict[str, str], league_key: str, season: str) -> dict:
    found = week_findings(n, weeks, forecasts, users)
    lead, stories = pick_stories(found, names)
    return {
        "league_key": league_key, "season": season, "week": n, "label": weeks[n].get("label"), "playoffs": bool(weeks[n].get("playoffs")),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "lead": lead, "stories": stories, "findings": found,
        "awards": (lambda six: six + player_record_awards(n, weeks, records, season, users,
                                                           next((a for a in six if a["kind"] == "best_player"), None)))(awards(n, weeks, records, season, users)),
        "records_held": records_held(n, records, season),
        "season_best_players": season_best_players(n, weeks, users),
        "movement": movement(n, weeks[n], forecasts),
        "season_table": season_table(n, weeks, users),
    }


def season_recaps(weeks: dict[int, dict], records: dict, forecasts: dict[int, dict[str, float]],
                  users: dict[int, str], names: dict[str, str], league_key: str, season: str) -> dict:
    """{"index": {...}, "files": {week: recap}} for every finished week of the season."""
    finals = [w for w in sorted(weeks) if weeks[w].get("kind") == "final" and _finished_games(weeks[w])]
    files = {w: week_recap(w, weeks, records, forecasts, users, names, league_key, season) for w in finals}
    index = {"league_key": league_key, "season": season, "latest": finals[-1] if finals else None,
             "weeks": [{"week": w, "label": weeks[w].get("label"), "file": f"week_{w:02d}.json"} for w in finals]}
    return {"index": index, "files": files}
