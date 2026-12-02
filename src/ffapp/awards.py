"""Season awards and award races (player-awards 3.7, 4.15; Calculations.txt section 32).

Player awards, each a ranked list whose first entry is the winner (a finished season) or the leader
(the season in progress):

- Most Valuable Player: the MVP score, a Player's season WAR in standard deviations above the starters
  at his position, himself left out of the pool. The pool is the position's starting slots times the
  number of teams.
- First and Second Team All-Fantasy: the league's starting slots filled by WAR, flex slots last.
- Rookie of the Year (WAR) and the All-Rookie Team (points).
- Comeback Player: best WAR after 8 or fewer games the season before, with an earlier season at 1.0 WAR.
- Most Improved: largest WAR gain, third season or later, 10 or more games in both seasons.
- 12th Man: points above the position's replacement level over bench weeks, poor weeks counting zero.
- Championship MVP and a Semi-Finals MVP per semi-final: the winning side's starter with the most
  points above replacement, unless a losing-side starter beats him by ``LOSING_SIDE_MARGIN``.

Manager of the Year: four parts in WAR (lineup choices, trades, draft picks, pickups) added up.

``season_awards`` works on plain data so the rules are tested without a store; ``awards_export``
gathers that data from the stored records and the build's other exports.

Output: ``site/data/<league>/awards.json`` (derived, written by the build).
"""

from __future__ import annotations

import math
import statistics
from dataclasses import dataclass, field
from datetime import datetime, timezone

from ffapp.league import FLEX_ELIGIBLE as FLEX_SLOTS

MVP_POSITIONS = ("QB", "RB", "WR", "TE")
ROOKIE_TEAM_SLOTS = ("QB", "RB", "RB", "WR", "WR", "TE")
RACE_SIZE = 5
COMEBACK_MAX_GAMES = 8          # games in the previous season
COMEBACK_EARLIER_WAR = 1.0      # WAR in some earlier season
IMPROVED_MIN_GAMES = 10         # games in both seasons
IMPROVED_MIN_SEASON = 3         # third season or later
LOSING_SIDE_MARGIN = 15.0       # points above replacement a losing-side starter must lead by (3.7.7.1)
PARTS = ("lineup", "trades", "draft", "pickups")


@dataclass
class PlayoffGame:
    kind: str                                    # "championship" or "semi_final"
    week: int
    final: bool = False
    winner: str | None = None                    # user id
    loser: str | None = None
    starters: dict[str, dict[str, float]] = field(default_factory=dict)   # user id -> Player id -> points


@dataclass
class SeasonInput:
    """What one season's awards are worked out from."""
    season: str
    final: bool
    through_week: int
    players: dict[str, dict]                     # Player id -> name, position, war, games, points
    replacement: dict[str, float]                # position -> season replacement level, points a game
    slots: list[str]                             # the league's starting slots, flex names included
    teams: int = 12
    rookie_season: dict[str, int] = field(default_factory=dict)          # Player id -> rookie season
    bench: list[tuple[str, float]] = field(default_factory=list)         # (Player id, points) per bench week
    held_end: dict[str, str] = field(default_factory=dict)               # Player id -> user id in the last stored week
    games: list[PlayoffGame] = field(default_factory=list)
    managers: dict[str, dict] = field(default_factory=dict)              # user id -> lineup, trades, draft, pickups, wins, losses


# -- Player awards ---------------------------------------------------------------------------------


def pool_sizes(slots: list[str], teams: int) -> dict[str, int]:
    """Starter pool size per MVP position: its named starting slots times the teams (3.7.1.1)."""
    return {pos: slots.count(pos) * teams for pos in MVP_POSITIONS if slots.count(pos)}


def mvp_scores(players: dict[str, dict], sizes: dict[str, int]) -> dict[str, float]:
    """Player id -> MVP score (3.7.1): WAR minus the pool's mean, over the pool's standard deviation,
    the pool being the best WARs at the position other than his own. A position whose pool has fewer
    than three Players or no spread gets no score."""
    out: dict[str, float] = {}
    for pos, size in sizes.items():
        ranked = sorted((p for p in players.items() if p[1].get("position") == pos), key=lambda kv: (-kv[1]["war"], kv[0]))
        for pid, player in ranked:
            pool = [q["war"] for qid, q in ranked if qid != pid][:size]
            if len(pool) < 3:
                continue
            sd = statistics.pstdev(pool)
            if sd > 0:
                out[pid] = (player["war"] - statistics.mean(pool)) / sd
    return out


def _entry(pid: str, players: dict[str, dict], score: float, inp: SeasonInput, **detail) -> dict:
    p = players[pid]
    return {"id": pid, "name": p.get("name"), "position": p.get("position"), "score": round(score, 2), "war": round(p["war"], 2),
            "manager": inp.held_end.get(pid), **detail}


def _ranked(scores: dict[str, float], inp: SeasonInput, details: dict[str, dict] | None = None) -> list[dict]:
    """The five leaders: highest score first, the higher WAR then the lower id breaking ties (3.7.1.2)."""
    order = sorted(scores, key=lambda pid: (-scores[pid], -inp.players[pid]["war"], pid))[:RACE_SIZE]
    return [_entry(pid, inp.players, scores[pid], inp, **((details or {}).get(pid) or {})) for pid in order]


def all_fantasy(inp: SeasonInput) -> dict[str, list[dict]]:
    """First and second teams (3.7.2): position slots by WAR, then flex slots from the Players left; the
    first team fills every slot before the second."""
    by_pos: dict[str, list[str]] = {}
    for pid, p in sorted(inp.players.items(), key=lambda kv: (-kv[1]["war"], kv[0])):
        by_pos.setdefault(p.get("position"), []).append(pid)
    used: set[str] = set()
    teams: dict[str, list[dict]] = {}
    ordered = [s for s in inp.slots if s not in FLEX_SLOTS] + [s for s in inp.slots if s in FLEX_SLOTS]
    for team in ("first", "second"):
        rows = []
        for slot in ordered:
            pool = [pid for pos in FLEX_SLOTS.get(slot, (slot,)) for pid in by_pos.get(pos, []) if pid not in used]
            if not pool:
                continue
            pid = min(pool, key=lambda q: (-inp.players[q]["war"], q))
            used.add(pid)
            p = inp.players[pid]
            rows.append({"slot": slot, "id": pid, "name": p.get("name"), "position": p.get("position"), "war": round(p["war"], 2), "manager": inp.held_end.get(pid)})
        order = {s: i for i, s in enumerate(dict.fromkeys(inp.slots))}
        teams[team] = sorted(rows, key=lambda r: order[r["slot"]])
    return teams


def rookies(inp: SeasonInput) -> set[str]:
    """Players in their rookie season, team defences excluded (3.7.3)."""
    return {pid for pid, p in inp.players.items() if p.get("position") != "DEF" and inp.rookie_season.get(pid) == int(inp.season)}


def all_rookie_team(inp: SeasonInput) -> list[dict]:
    """One quarterback, two running backs, two wide receivers and a tight end by fantasy points (3.7.3.1)."""
    rooks, used, rows = rookies(inp), set(), []
    for slot in ROOKIE_TEAM_SLOTS:
        pool = [pid for pid in rooks if inp.players[pid].get("position") == slot and pid not in used]
        if not pool:
            continue
        pid = min(pool, key=lambda q: (-(inp.players[q].get("points") or 0.0), q))
        used.add(pid)
        p = inp.players[pid]
        rows.append({"slot": slot, "id": pid, "name": p.get("name"), "position": slot, "points": round(p.get("points") or 0.0, 1), "war": round(p["war"], 2),
                     "manager": inp.held_end.get(pid)})
    return rows


def comeback_scores(inp: SeasonInput, history: dict[str, dict[str, dict]]) -> tuple[dict[str, float], dict[str, dict]]:
    """Eligible Players' WAR (3.7.4): 8 or fewer games in the previous season and 1.0 WAR or more in an
    earlier season. ``history`` is ``{season: players}`` for the seasons before this one."""
    prev = history.get(str(int(inp.season) - 1)) or {}
    scores, details = {}, {}
    for pid, p in inp.players.items():
        before = prev.get(pid)
        best = max((s[pid]["war"] for s in history.values() if pid in s), default=None)
        if before is not None and before.get("games", 0) <= COMEBACK_MAX_GAMES and best is not None and best >= COMEBACK_EARLIER_WAR:
            scores[pid] = p["war"]
            details[pid] = {"previous_games": before.get("games", 0)}
    return scores, details


def improved_scores(inp: SeasonInput, history: dict[str, dict[str, dict]], exclude: set[str]) -> tuple[dict[str, float], dict[str, dict]]:
    """Eligible Players' WAR gain on the previous season (3.7.5): third season or later, 10 or more games
    in both seasons, the Comeback Player left out. A Player with no rookie season on record is a veteran."""
    prev = history.get(str(int(inp.season) - 1)) or {}
    scores, details = {}, {}
    for pid, p in inp.players.items():
        before = prev.get(pid)
        if before is None or pid in exclude or p.get("position") == "DEF":
            continue
        first = inp.rookie_season.get(pid)
        if first is not None and int(inp.season) - first + 1 < IMPROVED_MIN_SEASON:
            continue
        if p.get("games", 0) >= IMPROVED_MIN_GAMES and before.get("games", 0) >= IMPROVED_MIN_GAMES:
            scores[pid] = p["war"] - before["war"]
            details[pid] = {"previous_war": round(before["war"], 2)}
    return scores, details


def twelfth_man_scores(inp: SeasonInput) -> tuple[dict[str, float], dict[str, dict]]:
    """Points above the position's replacement level over bench weeks, a week below it counting zero (3.7.6)."""
    scores: dict[str, float] = {}
    weeks: dict[str, int] = {}
    for pid, points in inp.bench:
        level = inp.replacement.get((inp.players.get(pid) or {}).get("position"))
        if level is None or pid not in inp.players:
            continue
        scores[pid] = scores.get(pid, 0.0) + max(0.0, points - level)
        weeks[pid] = weeks.get(pid, 0) + 1
    scores = {pid: round(v, 1) for pid, v in scores.items() if v > 0}
    return scores, {pid: {"bench_weeks": weeks[pid]} for pid in scores}


def playoff_mvp(game: PlayoffGame, inp: SeasonInput, margin: float = LOSING_SIDE_MARGIN) -> dict:
    """The game's MVP (3.7.7): the winning side's starter with the most points above replacement, or a
    losing-side starter who beats him by ``margin`` or more (3.7.7.1). Pending until the game is final."""
    if not game.final or not game.winner:
        return {"kind": game.kind, "status": "pending", "week": game.week}

    def best(uid: str | None) -> tuple[float, str] | None:
        rows = []
        for pid, points in (game.starters.get(uid) or {}).items():
            level = inp.replacement.get((inp.players.get(pid) or {}).get("position"))
            if level is not None:
                rows.append((points - level, pid))
        return max(rows, key=lambda r: (r[0], r[1])) if rows else None

    won, lost = best(game.winner), best(game.loser)
    if won is None:
        return {"kind": game.kind, "status": "pending", "week": game.week}
    (score, pid), uid, side = won, game.winner, "winner"
    if lost is not None and lost[0] - won[0] >= margin:
        (score, pid), uid, side = lost, game.loser, "loser"
    p = inp.players[pid]
    return {"kind": game.kind, "status": "final", "week": game.week, "id": pid, "name": p.get("name"), "position": p.get("position"),
            "score": round(score, 1), "points": round(game.starters[uid][pid], 1), "manager": uid, "side": side}


# -- Manager of the Year ---------------------------------------------------------------------------


def manager_of_the_year(managers: dict[str, dict]) -> list[dict]:
    """Every Manager's four parts, their total and the season's record, highest total first (4.15)."""
    rows = []
    for uid, m in managers.items():
        parts = {k: round(float(m.get(k) or 0.0), 2) for k in PARTS}
        rows.append({"user": uid, "total": round(sum(float(m.get(k) or 0.0) for k in PARTS), 2), **parts, "wins": int(m.get("wins") or 0), "losses": int(m.get("losses") or 0)})
    return sorted(rows, key=lambda r: (-r["total"], -r["wins"], r["user"]))


def wins_per_point(opponent_sd: float) -> float:
    """What one point is worth in wins at an even game (4.15.1): the slope of the WAR win probability at
    the mean, ``1 / (sd * sqrt(2 * pi))``, with the season's opponent spread."""
    return 1.0 / (opponent_sd * math.sqrt(2 * math.pi)) if opponent_sd and opponent_sd > 0 else 0.0


# -- one season ------------------------------------------------------------------------------------


def _race(entries: list[dict]) -> dict:
    gap = round(entries[0]["score"] - entries[1]["score"], 2) if len(entries) > 1 else None
    return {"leaders": entries, "gap": gap}


def season_awards(inp: SeasonInput, history: dict[str, dict[str, dict]] | None = None) -> dict:
    """Every award for one season (3.7): ranked lists for the season-long awards (the first entry is the
    winner once the season is final), the All-Fantasy and All-Rookie teams, the playoff game MVPs and the
    Manager of the Year entries."""
    history = history or {}
    scores = mvp_scores(inp.players, pool_sizes(inp.slots, inp.teams))
    rooks = rookies(inp)
    come, come_detail = comeback_scores(inp, history)
    come_rank = _ranked(come, inp, come_detail)
    impr, impr_detail = improved_scores(inp, history, {come_rank[0]["id"]} if come_rank else set())
    twelve, twelve_detail = twelfth_man_scores(inp)
    player = {
        "mvp": _race(_ranked(scores, inp)) if scores else None,
        "rookie": _race(_ranked({pid: inp.players[pid]["war"] for pid in rooks}, inp)) if rooks else None,
        "comeback": _race(come_rank) if come_rank else None,
        "improved": _race(_ranked(impr, inp, impr_detail)) if impr else None,
        "twelfth_man": _race(_ranked(twelve, inp, twelve_detail)) if twelve else None,
        "all_fantasy": all_fantasy(inp),
        "all_rookie": all_rookie_team(inp),
    }
    games = [playoff_mvp(g, inp) for g in inp.games]
    return {
        "status": "final" if inp.final else "in_progress",
        "through_week": inp.through_week,
        "player": player,
        "playoff": {"championship": next((g for g in games if g["kind"] == "championship"), None),
                    "semi_finals": [g for g in games if g["kind"] == "semi_final"]},
        "manager_of_the_year": manager_of_the_year(inp.managers),
    }


def honours(seasons: dict[str, dict]) -> dict[str, list[dict]]:
    """Player id -> the awards he has won in finished seasons, oldest first: the index a Player profile reads."""
    out: dict[str, list[dict]] = {}
    for season in sorted(seasons):
        body = seasons[season]
        if body["status"] != "final":
            continue
        for award in ("mvp", "rookie", "comeback", "improved", "twelfth_man"):
            race = body["player"].get(award)
            if race:
                out.setdefault(race["leaders"][0]["id"], []).append({"season": season, "award": award})
        for team, rows in body["player"]["all_fantasy"].items():
            for row in rows:
                out.setdefault(row["id"], []).append({"season": season, "award": f"all_fantasy_{team}", "slot": row["slot"]})
        for row in body["player"]["all_rookie"]:
            out.setdefault(row["id"], []).append({"season": season, "award": "all_rookie", "slot": row["slot"]})
        games = [body["playoff"]["championship"]] + body["playoff"]["semi_finals"]
        for game in games:
            if game and game.get("status") == "final":
                out.setdefault(game["id"], []).append({"season": season, "award": f'{game["kind"]}_mvp'})
    return dict(sorted(out.items()))


# -- gathering the inputs from the store and the build's exports -----------------------------------


def _playoff_games(data, owners: dict[int, str]) -> list[PlayoffGame]:
    """The championship game and the semi-finals of the winners bracket, with each side's starters."""
    from ffapp.bracket import BracketRules

    rules = BracketRules.from_league(data.league)
    bracket = data.winners_bracket or []
    final_round = max((g.get("r") or 0 for g in bracket), default=0)
    out = []
    for game in sorted(bracket, key=lambda g: (g.get("r") or 0, g.get("m") or 0)):
        kind = "championship" if game.get("p") == 1 else "semi_final" if game.get("r") == final_round - 1 and not game.get("p") else None
        if kind is None:
            continue
        week = rules.week_for_round(int(game["r"]))
        rows = {int(r["roster_id"]): r for r in data.matchups.get(week, [])}
        starters = {}
        for rid in (game.get("t1"), game.get("t2")):
            row = rows.get(rid) if isinstance(rid, int) else None
            if row and owners.get(rid):
                points = row.get("players_points") or {}
                starters[owners[rid]] = {str(p): float(points.get(str(p), 0.0) or 0.0) for p in row.get("starters") or [] if p and str(p) != "0"}
        won, lost = game.get("w"), game.get("l")
        final = isinstance(won, int) and any(sum(s.values()) > 0 for s in starters.values())
        out.append(PlayoffGame(kind=kind, week=week, final=final, winner=owners.get(won) if final else None, loser=owners.get(lost) if final else None, starters=starters))
    return out


def _week_groups(store, league_key: str, season: str, week: int, latest: bool, data) -> tuple[dict[int, set[str]], bool]:
    """roster id -> the Players in its IR slot or on its taxi squad that week (3.7.6.1), and whether the
    week's groups are on record. A week of the latest season with no record keeps today's taxi squads,
    as the week files do; an earlier season's week has no groups, so every non-starter is a bench week."""
    record = (store.read_games(league_key, season, week) or {}).get("groups")
    if record:
        return {int(rid): {str(p) for p in (g.get("ir") or [])} | {str(p) for p in (g.get("taxi") or [])} for rid, g in record.items()}, True
    if latest:
        return {int(r["roster_id"]): {str(p) for p in (r.get("taxi") or [])} for r in data.rosters}, False
    return {}, False


def _record(data, owners: dict[int, str], weeks: list[int]) -> dict[str, list[int]]:
    """user id -> [wins, losses] over the given regular-season weeks."""
    out: dict[str, list[int]] = {}
    for week in weeks:
        games: dict[int, list] = {}
        for row in data.matchups.get(week, []):
            if row.get("matchup_id") is not None:
                games.setdefault(int(row["matchup_id"]), []).append(row)
        for pair in games.values():
            if len(pair) != 2 or pair[0].get("points") == pair[1].get("points"):
                continue
            a, b = sorted(pair, key=lambda r: -(r.get("points") or 0.0))
            for row, i in ((a, 0), (b, 1)):
                uid = owners.get(int(row["roster_id"]))
                if uid:
                    out.setdefault(uid, [0, 0])[i] += 1
    return out


def _trade_parts(trades: dict | None, weekly: dict, season: str) -> dict[str, float]:
    """user id -> WAR of the assets received in the season's trades minus that of the assets given,
    each counted in that season from the trade's week (4.15.2)."""
    out: dict[str, float] = {}
    nodes = (trades or {}).get("nodes") or {}

    def value(asset: dict, week: int) -> float:
        pid = asset.get("pid")
        return sum(v for (s, w, p), v in weekly.items() if s == season and p == str(pid) and w >= week) if pid else 0.0

    by_season: dict[str, float] = {}
    for trade in (trades or {}).get("trades") or []:
        if str(trade.get("season")) != season:
            continue
        week = int(trade.get("week") or 1)
        sides = [nodes[s] for s in trade.get("sides") or [] if s in nodes]
        got = {n["uid"]: sum(value(a, week) for a in n.get("assets") or []) for n in sides}
        for node in sides:
            uid = node["uid"]
            if len(sides) == 2:
                gave = sum(v for other, v in got.items() if other != uid)
            else:   # three or more sides: an asset names who sent it where the record has it
                gave = sum(value(a, week) for n in sides if n["uid"] != uid for a in n.get("assets") or [] if a.get("from") == uid)
            by_season[uid] = by_season.get(uid, 0.0) + got[uid] - gave
    out.update(by_season)
    return out


def _draft_parts(draft: dict | None, roster_war: dict | None, season: str) -> dict[str, float]:
    """user id -> over the Manager's picks in the season's draft, the drafted Player's season WAR on that
    Manager's roster minus the expected WAR of his slot (4.15.3). Keepers are not graded and add nothing."""
    out: dict[str, float] = {}
    own: dict[tuple[str, str], float] = {}
    for uid, m in ((roster_war or {}).get("managers") or {}).items():
        for p in m.get("players") or []:
            s = (p.get("seasons") or {}).get(season)
            if s:
                own[(uid, str(p.get("player_id")))] = float(s.get("war") or 0.0)
    for pick in (((draft or {}).get("seasons") or {}).get(season) or {}).get("picks") or []:
        if pick.get("keeper") or not pick.get("user") or not pick.get("player"):
            continue
        track = next((t for t in pick.get("track") or [] if str(t.get("season")) == season), None)
        war, gap = (track["war"], track["gap"]) if track else (pick.get("war"), pick.get("war_gap"))
        if war is None or gap is None:
            continue
        expected = war - gap
        uid = str(pick["user"])
        out[uid] = out.get(uid, 0.0) + own.get((uid, str(pick["player"]["id"])), 0.0) - expected
    return out


def _pickup_parts(managers: dict | None, weekly: dict, held: dict, season: str, weeks: list[int], started: dict | None = None) -> dict[str, float]:
    """user id -> WAR earned in the season by the Players the Manager added from waivers and free agency
    that season, from each add's week until he left the roster (4.15.4). With ``started`` only the weeks
    he was in the lineup count, which is the rule: a backup held on the bench costs nothing."""
    out: dict[str, float] = {}
    for m in (managers or {}).get("managers") or []:
        uid = str(m.get("user_id"))
        counted: set[tuple[str, int]] = set()
        for add in ((m.get("moves") or {}).get(season) or {}).get("added") or []:
            pid, first, on = str(add.get("pid")), int(add.get("week") or 1), False
            for week in [w for w in weeks if w >= first]:
                if pid in (held.get(uid) or {}).get((season, week), set()):
                    counted.add((pid, week))
                    on = True
                elif on:
                    break       # he has left the roster: a later return is its own add
        if started is not None:     # the rule; None gives the analysis's every-roster-week variant
            counted = {(pid, week) for pid, week in counted if pid in (started.get(uid) or {}).get((season, week), set())}
        if counted:
            out[uid] = sum(weekly.get((season, week, pid), 0.0) for pid, week in counted)
    return out


def season_inputs(store, config, league_key: str, roster_war: dict | None = None, trades: dict | None = None,
                  draft: dict | None = None, managers: dict | None = None) -> list[tuple[SeasonInput, dict]]:
    """One ``(SeasonInput, facts)`` per season with a WAR file, oldest first. ``facts`` holds what the
    export adds beside the awards (the bench weeks on record, the wins-per-point rate) and what the
    analysis tool recomputes variants from."""
    from ffapp.bios import rookie_seasons
    from ffapp.league import starter_slots
    from ffapp.managers import roster_owners, roster_weeks, started_weeks, weekly_war
    from ffapp.odds import completed_weeks, regular_season_range
    from ffapp.views import season_lineup_choices
    from ffapp.war import read_war, team_count, war_seasons

    seasons_list = [str(s) for s in war_seasons(store, league_key)]
    if not seasons_list:
        return []
    weekly = weekly_war(store, league_key)
    _, held = roster_weeks(store, league_key)
    started = started_weeks(store, league_key)
    drafts = {s: body.get("picks") or [] for s, body in ((draft or {}).get("seasons") or {}).items()}
    rookie = rookie_seasons(store.read_bios(), drafts)
    out = []
    for season in seasons_list:
        payload = read_war(store, league_key, season)
        if not payload:
            continue
        data = store.read_season(league_key, season)
        owners = roster_owners(store, league_key, season)
        players = {str(pid): {"name": p.get("name"), "position": p.get("position"), "war": float(p.get("war") or 0.0), "games": int(p.get("games") or 0),
                              "points": float(p.get("points") or 0.0)} for pid, p in (payload.get("players") or {}).items()}
        done = completed_weeks(data.league)
        stored = [w for w in sorted(data.matchups) if w <= done and any(r.get("players") for r in data.matchups[w])]
        regular = [w for w in regular_season_range(data.league) if w <= done]
        war_weeks = [int(w) for w in payload.get("weeks") or []]
        bench, recorded = [], 0
        for week in stored:
            groups, on_record = _week_groups(store, league_key, season, week, season == seasons_list[-1], data)
            recorded += on_record
            for row in data.matchups[week]:
                points = row.get("players_points") or {}
                starters = {str(q) for q in row.get("starters") or []}
                for pid in map(str, row.get("players") or []):
                    if pid not in starters and pid not in groups.get(int(row["roster_id"]), set()) and points.get(pid):
                        bench.append((pid, float(points[pid])))
        held_end = {pid: uid for uid, weeks in held.items() for pid in weeks.get((season, stored[-1]), set())} if stored else {}
        sd = float((payload.get("constants") or {}).get("opponent_sd") or 0.0)
        rate = wins_per_point(sd)
        lineup_points: dict[str, float] = {}
        for (week, rid), value in season_lineup_choices(store, config, league_key, data).items():
            if owners.get(rid):
                lineup_points[owners[rid]] = lineup_points.get(owners[rid], 0.0) + value
        record = _record(data, owners, regular)
        parts = {"trades": _trade_parts(trades, weekly, season), "draft": _draft_parts(draft, roster_war, season),
                 "pickups": _pickup_parts(managers, weekly, held, season, war_weeks, started)}
        mgr = {uid: {"lineup": lineup_points.get(uid, 0.0) * rate, **{k: v.get(uid, 0.0) for k, v in parts.items()},
                     "wins": record.get(uid, [0, 0])[0], "losses": record.get(uid, [0, 0])[1]} for uid in sorted(set(owners.values()))}
        inp = SeasonInput(season=season, final=data.status == "complete", through_week=int(payload.get("through_week") or 0), players=players,
                          replacement={pos: float(info["level"]) for pos, info in (payload.get("replacement") or {}).items()},
                          slots=list(starter_slots(data.league)), teams=team_count(data.league), rookie_season=rookie, bench=bench,
                          held_end=held_end, games=_playoff_games(data, owners), managers=mgr)
        facts = {"bench_groups": {"weeks": len(stored), "recorded": recorded}, "wins_per_point": round(rate, 4), "opponent_sd": sd,
                 "lineup_points": lineup_points,
                 "pickups_roster": _pickup_parts(managers, weekly, held, season, war_weeks)}
        out.append((inp, facts))
    return out


def awards_export(store, config, league_key: str, roster_war: dict | None = None, trades: dict | None = None,
                  draft: dict | None = None, managers: dict | None = None) -> dict | None:
    """The awards file for one league (3.7.10); None when the league has no WAR files. ``roster_war``,
    ``trades``, ``draft`` and ``managers`` are the build's own exports for the league."""
    history: dict[str, dict[str, dict]] = {}
    seasons: dict[str, dict] = {}
    for inp, facts in season_inputs(store, config, league_key, roster_war, trades, draft, managers):
        body = season_awards(inp, history)
        body["bench_groups"] = facts["bench_groups"]
        body["wins_per_point"] = facts["wins_per_point"]
        seasons[inp.season] = body
        history[inp.season] = inp.players
    if not seasons:
        return None
    return {"league_key": league_key, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "seasons": seasons, "players": honours(seasons)}
