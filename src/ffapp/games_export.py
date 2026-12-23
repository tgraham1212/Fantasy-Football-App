"""Site data for the Games page: one small file per week plus an index.

``site/data/<league>/games/index.json``: the season, the current week and every week with
its label and kind (``final``, ``current``, ``upcoming``). ``week_NN.json``: the week's games
ready to draw. Finished weeks show the prediction of record with actual scores; other weeks
show the latest forecast. Each team carries its owner, mean, win probability, the four key
players, the full lineup with names, and who is expected not to play. Each card carries its
``state`` (docs/games-page-states.md), which decides how the page draws it.
"""

from __future__ import annotations

import logging

from ffapp.bracket import BracketRules, bracket_game, played_bracket
from ffapp.card_states import GAMES_OVER, POSITION_ORDER, card_state, impact_ranked
from ffapp.config import Config
from ffapp.games import game_key, roster_groups, season_weeks
from ffapp.injuries import not_playing
from ffapp.league import resolve_settings
from ffapp.live import clock_label, player_team
from ffapp.odds import completed_weeks, current_season, final_seed_order
from ffapp.schedule import Schedule
from ffapp.scoring import record_points
from ffapp.stat_lines import stat_line
from ffapp.store import Store

FLEX_KEY = ("RB", "WR", "TE")
IMPACT_STATES = (*GAMES_OVER, "final")   # key players ranked by win probability added; full lineup in the Model view
EMPTY_SLOTS = {"0", "", "None"}
GROUP_ORDER = {"bench": 0, "ir": 1, "taxi": 2}

log = logging.getLogger(__name__)


def week_groups(recorded: dict | None, current: dict, final: bool, settings: dict) -> tuple[dict, bool]:
    """``({roster_id: {"ir": set, "taxi": set}}, ir_known)`` for one week (week-files 2.11.2).

    A recorded week uses its record. A later or current week not yet recorded uses today's rosters.
    A finished week with no record keeps today's taxi squads (a Player stays on the taxi squad from
    the day he joins the roster; the caller keeps only those on that week's roster) and an unknown IR.
    Groups the league's roster settings do not allow are dropped (2.11.3)."""
    if recorded:
        source, ir_known, use_ir = recorded, True, True
    elif not final:
        source, ir_known, use_ir = current, True, True
    else:
        source, ir_known, use_ir = current, False, False
    allow_ir = int(settings.get("reserve_slots") or 0) > 0
    allow_taxi = int(settings.get("taxi_slots") or 0) > 0
    out = {rid: {"ir": set(g.get("ir") or []) if use_ir and allow_ir else set(),
                 "taxi": set(g.get("taxi") or []) if allow_taxi else set()} for rid, g in source.items()}
    return out, ir_known


def player_names(store: Store, season: str, week: int) -> dict[str, str]:
    """Display names from the crosswalk, overridden by the week's projection records."""
    names = {pid: rec.get("name") for pid, rec in (store.read_crosswalk() or {}).items() if rec.get("name")}
    for pid, rec in store.read_projections(season, week).items():
        name = " ".join(x for x in (rec.get("first_name"), rec.get("last_name")) if x)
        if name:
            names[pid] = name
    return names


def key_players(lineup: list[list]) -> list[list]:
    """QB, the top RB, the top WR, then the top remaining RB/WR/TE, from the lineup used.

    A slot the model fills at replacement level stays in (shown as a free agent), so the card
    says what the model is counting on rather than naming a rostered player it benched."""
    rows = list(lineup)
    picked: list[list] = []

    def best(positions) -> list | None:
        pool = [r for r in rows if r[2] in positions and not any(r is p for p in picked)]
        return max(pool, key=lambda r: r[3]) if pool else None

    for positions in (("QB",), ("RB",), ("WR",), FLEX_KEY):
        choice = best(positions)
        if choice is not None:
            picked.append(choice)
    return picked


def named(
    rows: list[list],
    names: dict[str, str],
    *,
    final: bool = False,
    points: dict[str, float] | None = None,
    wpa: dict[str, float] | None = None,
    kickoffs: dict[str, str] | None = None,
    out_ids: frozenset[str] | set[str] = frozenset(),
    line_of=None,
) -> list[dict]:
    """Display rows. Status: a live-locked row carries its own (final / in_progress with clock); every
    player of a finished week is final with his Sleeper points; others are scheduled with a kickoff.
    A Player in ``out_ids`` (his Projection is marked withdrawn: he was ruled out) carries ``out`` (week-files 2.11.4).
    A starter in progress carries ``live_projected``: his points so far plus the share of his game left times his
    pregame Projection, a defence's less its points-allowed credit (2.11.7). With ``line_of`` (Player ID to stat
    line), a Player in progress or final carries his line as ``stats`` (2.11.6)."""
    out = []
    for r in rows:
        pid = r[1]
        # no player: a replacement fill (Model view) carries its level; an empty slot carries 0.0
        filler = "Free agent (replacement level)" if r[3] else "Empty slot"
        row = {"slot": r[0], "player_id": pid, "name": names.get(pid, pid) if pid else filler,
               "position": r[2], "projected": r[3], "replacement": pid is None,
               "status": None, "points": None, "clock": None, "kickoff": None, "wpa": None}
        if len(r) >= 8:
            row.update(status=r[4], points=r[5], clock=r[6])
            if pid and r[4] == "in_progress":
                credit = float(r[8]) if len(r) >= 9 else 0.0
                row["live_projected"] = round(float(r[5]) + float(r[7]) * (float(r[3]) - credit), 2)
        elif final and pid:
            row.update(status="final", points=round(float((points or {}).get(pid, 0.0)), 2))
        elif pid and kickoffs:
            row["kickoff"] = kickoffs.get(pid)
        if pid and wpa and pid in wpa:
            row["wpa"] = wpa[pid]
        if pid and pid in out_ids:
            row["out"] = True
        if pid and line_of and row["status"] in ("in_progress", "final"):
            line = line_of(pid)
            if line:
                row["stats"] = line
        out.append(row)
    return out


def week_label(week: int, rules: BracketRules) -> str:
    if week < rules.playoff_week_start:
        return f"Week {week}"
    round_no = week - rules.playoff_week_start + 1
    title = {1: "Playoffs round 1", 2: "Semifinals", 3: "Final"}.get(round_no, f"Playoffs round {round_no}")
    return f"{title} (week {week})"


def scoreboard(store: Store, season: str, week: int) -> dict | None:
    """The NFL scoreboard the current week was built with (next-site 9.9.9.2): each game's teams,
    kickoff and state, and when it was read (None for a record copy without the fetch time).
    The site's Live rule reads it (``liveState`` in site/timeline.js)."""
    nfl = store.read_nfl_week(season, week)
    if not nfl:
        return None
    games = [{"away": g.get("away"), "home": g.get("home"), "kickoff_utc": g.get("kickoff_utc"), "state": g.get("state") or "scheduled"}
             for g in nfl.get("games") or []]
    return {"fetched_at": nfl.get("fetched_at"), "games": games}


def bracket_fields(g: dict, played: dict, round_no: int) -> dict:
    """A finished playoff game's bracket key, round, match, place and seeds from the played bracket
    (week-files 2.2.4), seeds in the game's own team order. The stored record keeps only a pair key, and
    the key the game had while its week was live is the one links use. An unmatched game keeps its fields."""
    ids = [int(t["roster_id"]) for t in g["teams"]]
    found = bracket_game(played, round_no, *ids)
    if found is None:
        log.warning("playoff game %s in round %s is not in Sleeper's bracket; written without its seeds", g.get("key"), round_no)
        return {}
    seed_of = dict(zip(found["teams"], found["seeds"]))
    return {"key": found["key"], "bracket": found["bracket"], "round": found["round"], "match": found["match"],
            "place": found["place"], "seeds": [seed_of[rid] for rid in ids]}


def games_export(store: Store, config: Config, league_key: str, owners: dict[int, dict]) -> dict | None:
    """``{"index": ..., "weeks": {week: payload}}`` for the current season, or None without game files."""
    season = current_season(store, league_key)
    if season is None:
        return None
    data = store.read_season(league_key, season)
    rules = BracketRules.from_league(data.league)
    as_of = completed_weeks(data.league)
    crosswalk = store.read_crosswalk() or {}
    teams_of = {pid: rec.get("team") for pid, rec in crosswalk.items() if rec.get("team")}
    schedule = Schedule(store, season)
    current_roster = {int(r["roster_id"]): [str(p) for p in (r.get("players") or [])] for r in data.rosters}
    current_groups = roster_groups(data.rosters)
    weeks_out: dict[int, dict] = {}
    index_weeks = []
    played = None  # the played bracket, worked out once the first finished playoff week needs it
    for week in season_weeks(data.league):
        stored = store.read_games(league_key, season, week)
        if not stored:
            continue
        final = week <= as_of
        block = stored.get("record") if final else stored.get("forecast")
        if not block:
            continue
        kind = "final" if final else "current" if week == as_of + 1 else "upcoming"
        finished_playoffs = final and week >= rules.playoff_week_start
        if finished_playoffs and played is None:
            played = played_bracket(rules, data.winners_bracket, data.losers_bracket, final_seed_order(data))
        names = player_names(store, season, week)
        projections = store.read_projections(season, week)
        out_ids = frozenset(pid for pid, rec in projections.items() if rec.get("withdrawn_at"))  # ruled out (6.3.6)
        scoring = resolve_settings(config, league_key, data.league, week)
        week_stats = store.read_stats(season, week) if kind != "upcoming" else {}

        def line_of(pid: str, week_stats=week_stats, scoring=scoring) -> list[list]:
            """The Player's stat line under this league's scoring (week-files 2.11.6)."""
            return stat_line((week_stats.get(pid) or {}).get("stats"), scoring)

        week_rows = {int(r["roster_id"]): [str(p) for p in (r.get("players") or [])] for r in data.matchups.get(week, [])}
        week_points = {int(r["roster_id"]): {str(k): float(v or 0.0) for k, v in (r.get("players_points") or {}).items()} for r in data.matchups.get(week, [])}
        kickoff_of = {}
        if not final:
            for pid, rec in projections.items():
                team = rec.get("team") or teams_of.get(pid)
                game = schedule.game_for(week, team) if team else None
                if game:
                    kickoff_of[pid] = game["kickoff_utc"]
        stored_views = stored.get("views") or {}
        live_week = bool(block.get("live"))
        starters_of = {int(r["roster_id"]): {str(p) for p in (r.get("starters") or []) if str(p) not in ("0", "")} for r in data.matchups.get(week, [])}

        matchup_rows = {int(r["roster_id"]): r for r in data.matchups.get(week, [])}
        groups_of, ir_known = week_groups(stored.get("groups"), current_groups, final, data.league.get("settings") or {})

        def game_state_of(pid: str, live_status: dict[str, str]) -> str:
            """none / scheduled / in_progress / final for one rostered player (a starter's live row wins)."""
            if pid in EMPTY_SLOTS:
                return "none"
            if pid in live_status:
                return live_status[pid]
            team = player_team(pid, projections.get(pid), crosswalk)
            game = schedule.game_for(week, team) if team else None
            return game["state"] if game else "none"

        def card_state_of(g: dict, pair_views: dict | None) -> str:
            if kind != "current":
                return card_state(kind, bool(g.get("projected")), [])
            live_status = {}
            for t in ((pair_views or {}).get("actual") or {}).get("teams", []):
                for r in t.get("lineup", []):
                    if len(r) >= 8 and r[1] and r[4]:
                        live_status[str(r[1])] = r[4]
            teams = []
            for t in g["teams"]:
                row = matchup_rows.get(int(t["roster_id"])) or {}
                starters = [str(p) for p in row.get("starters") or []]
                bench = [str(p) for p in row.get("players") or [] if str(p) not in starters]
                teams.append({"starters": [game_state_of(p, live_status) for p in starters] or ["scheduled"],
                              "bench": [game_state_of(p, live_status) for p in bench]})
            return card_state(kind, bool(g.get("projected")), teams)

        def bench_of(rid: int, starter_ids: set[str]) -> list[dict]:
            """Every rostered non-starter with his group, points and game status (week-files 2.11)."""
            roster = week_rows.get(rid) if final and week_rows.get(rid) else current_roster.get(rid, [])
            groups = groups_of.get(str(rid), {"ir": set(), "taxi": set()})
            points = week_points.get(rid, {})

            def kickoff(pid: str) -> str | None:
                team = player_team(pid, projections.get(pid), crosswalk)  # a defence has no team field
                game = schedule.game_for(week, team) if team else None
                return game["kickoff_utc"] if game else None

            out = []
            for pid in roster:
                if pid in starter_ids or pid in EMPTY_SLOTS:
                    continue
                rec = projections.get(pid)
                group = "ir" if pid in groups["ir"] else "taxi" if pid in groups["taxi"] else "bench"
                row = {"player_id": pid, "name": names.get(pid, pid), "group": group,
                       "position": (rec or {}).get("position") or (crosswalk.get(pid) or {}).get("position"),
                       "projected": round(record_points(rec, scoring), 2) if rec else None,
                       "points": None, "status": None, "kickoff": None}
                if pid in out_ids:
                    row["out"] = True
                if final:
                    row.update(status="final", points=round(float(points.get(pid, 0.0)), 2))
                elif kind == "current":
                    status = game_state_of(pid, {})
                    row["status"] = None if status == "none" else status
                    if status in ("in_progress", "final") and pid in points:
                        row["points"] = round(float(points[pid]), 2)
                    if status == "scheduled":
                        row["kickoff"] = kickoff(pid)
                    if status == "in_progress":  # the quarter and clock, as the starter rows carry (week-files 2.11.5)
                        team = player_team(pid, projections.get(pid), crosswalk)
                        row["clock"] = clock_label(schedule.game_for(week, team) if team else None)
                else:
                    row["kickoff"] = kickoff(pid)
                if row["status"] in ("in_progress", "final") and line_of(pid):
                    row["stats"] = line_of(pid)
                out.append(row)
            out.sort(key=lambda r: (GROUP_ORDER[r["group"]], -(r["points"] if r["points"] is not None else r["projected"] or 0.0),
                                    POSITION_ORDER.get(r["position"] or "", 9), r["name"]))
            return out

        def team_out(t: dict, i: int, actual_scores: list | None, view: str, played: bool, state: str) -> dict:
            rid = int(t["roster_id"])
            roster = week_rows.get(rid) if final and week_rows.get(rid) else current_roster.get(rid, [])
            out = not_playing(store, season, week, roster, projections, scoring, teams_of)
            owner = owners.get(rid, {})
            wpa = t.get("wpa") if view == "actual" else None
            rows = named(t["lineup"], names, final=final, points=week_points.get(rid), wpa=wpa, kickoffs=kickoff_of, out_ids=out_ids, line_of=line_of)
            if state in IMPACT_STATES:
                # finished games: the starters who swung the result most; the Model view shows the full lineup
                keys = impact_ranked([r for r in rows if r["player_id"]]) if view == "actual" else []
            else:
                keys = named(key_players(t["lineup"]), names, final=final, points=week_points.get(rid), wpa=wpa, kickoffs=kickoff_of, out_ids=out_ids)
            if view == "model" and played:
                started = starters_of.get(rid, set())
                for row in rows + keys:
                    row["benched"] = bool(row["player_id"]) and row["player_id"] not in started
            return {
                "roster_id": rid,
                "display_name": owner.get("display_name"),
                "team_name": owner.get("team_name"),
                "mean": t["mean"],
                "win_prob": t["win_prob"],
                "key_players": keys,
                "lineup": rows,
                "points_so_far": t.get("points_so_far"),
                "to_play": t.get("to_play"),
                "lineup_choices": t.get("lineup_choices"),
                "not_playing": [{"player_id": o["player_id"], "name": names.get(o["player_id"], o["player_id"]), "reason": o["reason"]} for o in out],
                "actual": (actual_scores or [None, None])[i],
                "bench": bench_of(rid, starters_of.get(rid) or {r["player_id"] for r in rows if r["player_id"]}),
                "ir_known": ir_known,
            }

        games = []
        for g in block["games"]:
            pair = game_key(*(t["roster_id"] for t in g["teams"]))  # lineup views stay looked up by pair
            if finished_playoffs:
                g = {**g, **bracket_fields(g, played, week - rules.playoff_week_start + 1)}
            pair_views = stored_views.get(pair) if (final or live_week) else None
            actual_scores = g.get("actual")
            state = card_state_of(g, pair_views)
            views = {}
            if pair_views:
                for name in ("model", "actual"):
                    v = pair_views[name]
                    order = [t["roster_id"] for t in g["teams"]]
                    vteams = sorted(v["teams"], key=lambda t: order.index(t["roster_id"]))
                    hist = v["hist"] if vteams[0]["roster_id"] == v["teams"][0]["roster_id"] else {**v["hist"], "shares": list(reversed(v["hist"]["shares"]))}
                    views[name] = {"source": v.get("source"), "hist": hist, "teams": [team_out(t, i, actual_scores, name, True, state) for i, t in enumerate(vteams)]}
                default = "actual"
            else:
                name = "actual" if final else "model"  # records without views fall back to the record as the actual view
                views[name] = {"source": g.get("source") or block.get("source", "forecast"), "hist": g["hist"], "teams": [team_out(t, i, actual_scores, name, False, state) for i, t in enumerate(g["teams"])]}
                default = name
            leader = None
            if state in GAMES_OVER:
                # the winner check before Sleeper scores the week: whoever is ahead (none on a tie)
                pts = [(t.get("points_so_far") if t.get("points_so_far") is not None else t.get("actual"), t["roster_id"]) for t in views[default]["teams"]]
                if all(p is not None for p, _ in pts) and pts[0][0] != pts[1][0]:
                    leader = max(pts)[1]
            kickoff_hist = None
            base = (stored.get("baseline") or {}).get(g["key"]) if kind == "current" else None
            if base and base.get("hist"):  # the kickoff score ranges, in this game's team order (games-page 2.2.3)
                same = [int(r) for r in base.get("teams") or []] == [int(t["roster_id"]) for t in views[default]["teams"]]
                kickoff_hist = base["hist"] if same else {**base["hist"], "shares": list(reversed(base["hist"]["shares"]))}
            games.append(
                {
                    "key": g["key"],
                    "bracket": g.get("bracket", "regular"),
                    "round": g.get("round"),
                    "match": g.get("match"),
                    "place": g.get("place"),
                    "projected": bool(g.get("projected")),
                    "frequency": g.get("frequency"),
                    "seeds": g.get("seeds"),
                    "winner": g.get("winner"),
                    "leader": leader,
                    "state": state,
                    "default_view": default,
                    "views": views,
                    "hist": views[default]["hist"],
                    **({"kickoff_hist": kickoff_hist} if kickoff_hist else {}),
                    "teams": views[default]["teams"],
                }
            )
        week_byes = block.get("byes") or []
        if finished_playoffs and week == rules.playoff_week_start and not week_byes:
            # the record keeps no byes: the brackets this league's weeks carry (week-files 2.2.4.1)
            carried = {"winners", "losers"} if rules.toilet_bowl else {"winners"}
            week_byes = [{"roster_id": b["roster_id"], "bracket": b["bracket"], "seed": b["seed"]} for b in played["byes"] if b["bracket"] in carried]
        byes = [
            {**b, "display_name": owners.get(b["roster_id"], {}).get("display_name"), "team_name": owners.get(b["roster_id"], {}).get("team_name")}
            for b in week_byes
        ]
        weeks_out[week] = {
            "league_key": league_key,
            "season": season,
            "week": week,
            "label": week_label(week, rules),
            "kind": kind,
            "live": bool(block.get("live")),
            "playoffs": week >= rules.playoff_week_start,
            "source": block.get("source", "forecast"),
            "forecast_as_of": block.get("as_of_week"),
            "generated_at": block.get("generated_at"),
            "toilet_bowl": rules.toilet_bowl,
            "games": games,
            "byes": byes,
        }
        if kind == "current":
            weeks_out[week]["nfl"] = scoreboard(store, season, week)
        index_weeks.append({"week": week, "label": week_label(week, rules), "kind": kind, "file": f"week_{week:02d}.json"})
    if not weeks_out:
        return None
    available = [w["week"] for w in index_weeks]
    current = min((w for w in available if w > as_of), default=available[-1])
    return {"index": {"season": season, "current": current, "weeks": index_weeks}, "weeks": weeks_out}
