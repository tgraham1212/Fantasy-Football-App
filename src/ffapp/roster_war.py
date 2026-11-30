"""WAR by roster and club score (roster-war 3.3.9; Calculations.txt section 31).

Each active week of a Player's season WAR (from the WAR files) goes to the Manager whose matchup
roster held him that week, in any slot; WAR from the weeks he started is kept beside it. Weeks on no
roster make his free-agent share, so roster credits plus that share equal his season WAR.

Club score per Manager-Player pair: roster WAR over all seasons, plus 0.5 per season times his share
of the team's meaningful games that season, plus 1.5 / 1 / 0.5 per season he ended on the roster of a
1st / 2nd / 3rd place team, times that games share and the share of his roster weeks he started. Meaningful games are the regular-season games and the bracket games the
shared bracket shows (winners bracket without the 5th place game; toilet bowl without its 3rd and
5th place games; consolation games never count). Tiers come from each league's ``TIER_CUTOFFS``;
DEF and K get a score but no tier.

Output: ``site/data/<league>/roster-war.json`` (derived, written by the build).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from ffapp.bracket import BracketRules
from ffapp.odds import completed_weeks, regular_season_range
from ffapp.store import SeasonData, Store

# Per league, chosen by the owner on 2026-11-29 from tools/club_tiers_analysis.py (Calculations.txt
# section 31): the two leagues spread differently (dynasty keeps Players for years), so each league's
# cutoffs give it about two Legends per Manager.
TIER_CUTOFFS = {
    "dynasty": {"legend": 6.0, "icon": 3.0, "favorite": 1.5},
    "redraft": {"legend": 4.0, "icon": 2.5, "favorite": 1.5},
}
DEFAULT_CUTOFFS = TIER_CUTOFFS["dynasty"]
UNTIERED = {"DEF", "K"}
SEASON_POINT = 0.5
PLACE_BONUS = {1: 1.5, 2: 1.0, 3: 0.5}
SKIPPED_PLACES = {"winners": {5}, "losers": {3, 5}}

Weeks = dict[str, dict[tuple[str, int], set[str]]]  # user -> (season, week) -> Player ids


@dataclass
class SeasonInfo:
    """What the credits need from one season besides the weekly WAR."""
    war_weeks: list[int]                                         # regular-season weeks in the WAR file
    team_games: dict[str, list[int]]                             # user -> meaningful weeks played
    end_week: int | None = None                                  # last stored matchup week
    places: dict[str, int] = field(default_factory=dict)         # user -> final place (finished seasons)
    through_week: int = 0
    players: dict[str, dict] = field(default_factory=dict)       # Player id -> name, position, war


def _roster(value) -> int | None:
    return int(value) if isinstance(value, (int, float)) or (isinstance(value, str) and value.isdigit()) else None


def meaningful_games(data: SeasonData, owners: dict[int, str]) -> dict[str, list[int]]:
    """user -> the weeks of the team's meaningful games played (3.3.9.6.3): regular-season weeks
    scored with an opponent, plus bracket games with a winner other than the skipped place games."""
    rules = BracketRules.from_league(data.league)
    done = completed_weeks(data.league)
    out: dict[str, set[int]] = {}
    for week in regular_season_range(data.league):
        if week > done:
            continue
        for r in data.matchups.get(week) or []:
            uid = owners.get(int(r["roster_id"]))
            if uid and r.get("matchup_id") is not None:
                out.setdefault(uid, set()).add(week)
    brackets = [("winners", data.winners_bracket)] + ([("losers", data.losers_bracket)] if rules.toilet_bowl else [])
    for name, entries in brackets:
        for g in entries or []:
            if g.get("p") in SKIPPED_PLACES[name] or _roster(g.get("w")) is None:
                continue
            week = rules.week_for_round(int(g.get("r") or 1))
            for side in ("t1", "t2"):
                uid = owners.get(_roster(g.get(side)))
                if uid:
                    out.setdefault(uid, set()).add(week)
    return {u: sorted(w) for u, w in out.items()}


def tier_of(score: float, position: str | None, cutoffs: dict[str, float] = DEFAULT_CUTOFFS) -> str | None:
    """Highest tier whose cutoff the score reaches (3.3.9.6.1); none for DEF and K (3.3.9.6.1.1)."""
    if position in UNTIERED:
        return None
    for tier in ("legend", "icon", "favorite"):
        if score >= cutoffs[tier] - 1e-9:
            return tier
    return None


def roster_war(seasons: dict[str, SeasonInfo], war: dict[tuple[str, int, str], float], held: Weeks, started: Weeks,
               names: dict[str, str], cutoffs: dict[str, float] = DEFAULT_CUTOFFS) -> dict:
    """The roster WAR payload (without league key and timestamp) from plain inputs."""
    holder: dict[tuple[str, int], dict[str, str]] = {}
    for uid, weeks in held.items():
        for wk, pids in weeks.items():
            for pid in pids:
                holder.setdefault(wk, {})[pid] = uid

    pairs: dict[tuple[str, str], dict[str, dict]] = {}   # (user, pid) -> season -> credit
    free: dict[tuple[str, str], float] = {}               # (season, pid) -> free-agent share

    def credit(uid: str, season: str, pid: str) -> dict:
        info = seasons[season]
        return pairs.setdefault((uid, pid), {}).setdefault(season, {
            "war": 0.0, "started": 0.0, "weeks": 0, "starts": 0, "games": 0,
            "team_games": len(info.team_games.get(uid, [])), "place": None})

    for (season, week, pid), value in war.items():
        if season not in seasons or pid not in seasons[season].players:
            continue
        uid = holder.get((season, week), {}).get(pid)
        if uid is None:
            free[(season, pid)] = free.get((season, pid), 0.0) + value
            continue
        c = credit(uid, season, pid)
        c["war"] += value
        if pid in started.get(uid, {}).get((season, week), set()):
            c["started"] += value

    for season, info in seasons.items():
        for pid in info.players:
            for uid, weeks in held.items():
                on = [w for w in info.war_weeks if pid in weeks.get((season, w), set())]
                games = [w for w in info.team_games.get(uid, []) if pid in weeks.get((season, w), set())]
                end = info.end_week is not None and pid in weeks.get((season, info.end_week), set())
                if not on and not games and not end:
                    continue
                c = credit(uid, season, pid)
                c["weeks"] = len(on)
                c["starts"] = sum(1 for w in on if pid in started.get(uid, {}).get((season, w), set()))
                c["games"] = len(games)
                if end and uid in info.places:
                    c["place"] = info.places[uid]

    def meta(pid: str) -> dict:
        for season in sorted(seasons, reverse=True):
            if pid in seasons[season].players:
                return seasons[season].players[pid]
        return {}

    managers: dict[str, dict] = {}
    titles: dict[str, list[dict]] = {}
    for (uid, pid), by_season in sorted(pairs.items()):
        m = meta(pid)
        position = m.get("position")
        score = 0.0
        placings = {"1": 0, "2": 0, "3": 0}
        for season, c in sorted(by_season.items()):
            share = c["games"] / c["team_games"] if c["team_games"] else 0.0
            score += c["war"] + SEASON_POINT * share
            if c["place"] in PLACE_BONUS:
                starts = c["starts"] / c["weeks"] if c["weeks"] else 0.0
                score += PLACE_BONUS[c["place"]] * share * starts
                placings[str(c["place"])] += 1
            if c["place"] == 1:
                titles.setdefault(pid, []).append({"season": season, "user": uid})
        row = {
            "player_id": pid, "name": m.get("name", pid), "position": position,
            "seasons": {s: {**c, "war": round(c["war"], 4), "started": round(c["started"], 4)} for s, c in sorted(by_season.items())},
            "war": round(sum(c["war"] for c in by_season.values()), 4),
            "started": round(sum(c["started"] for c in by_season.values()), 4),
            "season_count": len(by_season),
            "placings": placings,
            "club_score": round(score, 4),
            "tier": tier_of(score, position, cutoffs),
        }
        mgr = managers.setdefault(uid, {"name": names.get(uid, uid), "totals": {}, "players": []})
        mgr["players"].append(row)
        for season, c in by_season.items():
            pos = seasons[season].players[pid].get("position") or position
            for key in (season, "all"):
                t = mgr["totals"].setdefault(key, {"war": 0.0, "started": 0.0, "by_position": {}})
                t["war"] += c["war"]
                t["started"] += c["started"]
                t["by_position"][pos] = t["by_position"].get(pos, 0.0) + c["war"]
    for mgr in managers.values():
        mgr["players"].sort(key=lambda r: (-r["club_score"], r["player_id"]))
        mgr["totals"] = {k: {"war": round(t["war"], 4), "started": round(t["started"], 4),
                             "by_position": {p: round(v, 4) for p, v in sorted(t["by_position"].items())}}
                         for k, t in sorted(mgr["totals"].items())}

    by_pid: dict[str, list[tuple[str, dict]]] = {}
    for (uid, pid), by in sorted(pairs.items()):
        by_pid.setdefault(pid, []).append((uid, by))
    players: dict[str, dict] = {}
    for season, info in sorted(seasons.items()):
        for pid, p in sorted(info.players.items()):
            rosters = {uid: round(by[season]["war"], 4) for uid, by in by_pid.get(pid, []) if season in by}
            entry = players.setdefault(pid, {"name": p.get("name", pid), "position": p.get("position"), "seasons": {}, "titles": titles.get(pid, [])})
            entry["name"], entry["position"] = p.get("name", pid), p.get("position")
            entry["seasons"][season] = {"war": round(float(p.get("war") or 0.0), 4),
                                        "free_agent": round(free.get((season, pid), 0.0), 4), "rosters": rosters}
    return {
        "seasons": sorted(seasons),
        "through_week": {s: info.through_week for s, info in sorted(seasons.items())},
        "tiers": dict(cutoffs),
        "managers": dict(sorted(managers.items())),
        "players": players,
    }


def roster_war_export(store: Store, league_key: str) -> dict | None:
    """The roster WAR file for one league (3.3.9.7); None when the league has no WAR files."""
    from ffapp.managers import bracket_places, managers_for_league, roster_owners, roster_weeks, started_weeks, weekly_war
    from ffapp.war import read_war, war_seasons

    seasons: dict[str, SeasonInfo] = {}
    for season in war_seasons(store, league_key):
        payload = read_war(store, league_key, season)
        if not payload:
            continue
        data = store.read_season(league_key, season)
        owners = roster_owners(store, league_key, season)
        stored = [w for w in sorted(data.matchups) if any(r.get("players") for r in data.matchups[w])]
        places = bracket_places(data) if data.status == "complete" else {}
        seasons[str(season)] = SeasonInfo(
            war_weeks=[int(w) for w in payload.get("weeks") or []],
            team_games=meaningful_games(data, owners),
            end_week=stored[-1] if stored and places else None,
            places={owners[rid]: p for rid, p in places.items() if rid in owners},
            through_week=int(payload.get("through_week") or 0),
            players={str(pid): {"name": p.get("name"), "position": p.get("position"), "war": p.get("war")}
                     for pid, p in (payload.get("players") or {}).items()},
        )
    if not seasons:
        return None
    _, held = roster_weeks(store, league_key)
    names = {u: m.name for u, m in managers_for_league(store, league_key).items()}
    body = roster_war(seasons, weekly_war(store, league_key), held, started_weeks(store, league_key), names,
                      TIER_CUTOFFS.get(league_key, DEFAULT_CUTOFFS))
    return {"league_key": league_key, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **body}
