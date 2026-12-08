"""WAR by roster and club score (roster-war 3.3.9; Calculations.txt section 31).

Each active week of a Player's season WAR (from the WAR files) goes to the Manager whose matchup
roster held him that week, in any slot; WAR from the weeks he started is kept beside it. Weeks on no
roster make his free-agent share, so roster credits plus that share equal his season WAR.

Club score per Manager-Player pair: roster WAR over all seasons, plus 0.5 per season times his share
of the team's meaningful games that season, plus 1.5 / 1 / 0.5 per season he ended on the roster of a
1st / 2nd / 3rd place team, times that games share and the share of his roster weeks he started. Meaningful games are the regular-season games and the bracket games the
shared bracket shows (winners bracket without the 5th place game; toilet bowl without its 3rd and
5th place games; consolation games never count).

Tiers (3.3.9.6.1, since 2026-12-08) count seasons, not the club score: a counted season is one on the
roster for half the team's meaningful games; it is solid, elite or great by the Player's rank at his
position and his honours; Legend, Icon and Favorite each need so many of them (``TIER_RULES``).
``set_tiers`` runs after the awards export, because the tiers read the awards and the awards read the
roster WAR. DEF and K get a score but no tier.

Output: ``site/data/<league>/roster-war.json`` (derived, written by the build).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from ffapp.bracket import BracketRules
from ffapp.odds import completed_weeks, regular_season_range
from ffapp.store import SeasonData, Store

# Chosen by the owner on 2026-12-08 from tools/club_tiers_analysis.py (Calculations.txt section 31; rule
# set B). Dynasty keeps Players for years, so a long stay and a Legend ask for more there.
TIER_RULES = {
    "dynasty": {"legend_seasons": 3, "legend_elite": 3, "long_stay": 4, "icon_great": 2, "icon_solid": 2, "icon_war": 1.5,
                "favorite_seasons": 2, "favorite_elite": 1},
    "redraft": {"legend_seasons": 3, "legend_elite": 2, "long_stay": 3, "icon_great": 2, "icon_solid": 2, "icon_war": 1.0,
                "favorite_seasons": 2, "favorite_elite": 1},
}
DEFAULT_RULES = TIER_RULES["dynasty"]
DEFAULT_SPOTS = {"QB": 12, "RB": 24, "WR": 24, "TE": 12}
TIERS = ("legend", "icon", "favorite")
COUNTED_SHARE = 0.5        # of the team's meaningful games, for a season to count (3.3.9.6.1.2)
STARTER_SHARE = 0.5        # of his roster weeks started, for a title to be his (3.3.9.6.1.4)
ELITE_PART = 3             # elite: the top third of the starting spots (3.3.9.6.1.3)
ELITE_HONOURS = {"mvp", "first_team", "second_team"}
MAJOR_HONOURS = {"mvp", "first_team", "championship_mvp"}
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


def starting_spots(roster_positions: list[str], teams: int) -> dict[str, int]:
    """Position -> starting spots: the league's lineup slots at the position times its teams, flex
    slots left out (3.3.9.6.1.3)."""
    return {pos: roster_positions.count(pos) * int(teams) for pos in ("QB", "RB", "WR", "TE")}


def season_ranks(managers: dict[str, dict]) -> None:
    """Write each season's ``rank`` and ``of`` into every Manager's totals: the place by that season's total
    roster WAR among the Managers with a total that season, 1 the highest, ties by user id (3.3.9.3.1)."""
    for season in sorted({s for m in managers.values() for s in m["totals"] if s != "all"}):
        order = sorted((uid for uid, m in managers.items() if season in m["totals"]), key=lambda u: (-managers[u]["totals"][season]["war"], u))
        for i, uid in enumerate(order, 1):
            managers[uid]["totals"][season].update(rank=i, of=len(order))


def position_ranks(players: dict[str, dict]) -> dict[str, int]:
    """Player id -> rank at his position by season WAR, 1 the best (ties by Player id)."""
    out: dict[str, int] = {}
    groups: dict[str, list[tuple[float, str]]] = {}
    for pid, p in players.items():
        groups.setdefault(p.get("position") or "", []).append((-float(p.get("war") or 0.0), pid))
    for group in groups.values():
        for i, (_, pid) in enumerate(sorted(group), 1):
            out[pid] = i
    return out


def honours_of(awards: dict | None) -> dict[tuple[str, str, str], set[str]]:
    """(Manager, Player, season) -> the Player's honours for that Manager in finished seasons: mvp,
    first_team, second_team, championship_mvp (awards 3.7)."""
    out: dict[tuple[str, str, str], set[str]] = {}

    def add(rec, season: str, kind: str) -> None:
        if rec and rec.get("manager") and rec.get("id"):
            out.setdefault((str(rec["manager"]), str(rec["id"]), season), set()).add(kind)

    for season, a in ((awards or {}).get("seasons") or {}).items():
        if a.get("status") != "final":
            continue
        player = a.get("player") or {}
        add(((player.get("mvp") or {}).get("leaders") or [None])[0], str(season), "mvp")
        for team, kind in (("first", "first_team"), ("second", "second_team")):
            for rec in (player.get("all_fantasy") or {}).get(team) or []:
                add(rec, str(season), kind)
        final = (a.get("playoff") or {}).get("championship") or {}
        if final.get("status") == "final":
            add(final, str(season), "championship_mvp")
    return out


def season_marks(credit: dict, spots: int, honours: set[str]) -> dict[str, bool]:
    """Whether one season of a pair is counted, solid, elite and great (3.3.9.6.1.2 to 3.3.9.6.1.4),
    and whether it holds a major honour of the Player's own."""
    counted = bool(credit.get("team_games")) and credit.get("games", 0) / credit["team_games"] >= COUNTED_SHARE - 1e-9
    rank, positive = credit.get("rank"), float(credit.get("war") or 0.0) > 0
    solid = counted and positive and rank is not None and rank <= spots
    elite = counted and ((positive and rank is not None and rank <= spots // ELITE_PART) or bool(honours & ELITE_HONOURS))
    major = counted and bool(honours & MAJOR_HONOURS)
    title = counted and credit.get("place") == 1 and bool(credit.get("weeks")) and credit.get("starts", 0) / credit["weeks"] >= STARTER_SHARE - 1e-9
    return {"counted": counted, "solid": solid, "elite": elite, "great": elite or major or title, "major": major}


def tier_by_seasons(counts: dict[str, int], war: float, rules: dict = DEFAULT_RULES) -> str | None:
    """The highest tier whose rule the counts meet (3.3.9.6.1, 3.3.9.6.1.5 to 3.3.9.6.1.7)."""
    long_stay = counts["counted"] >= rules["long_stay"]
    if counts["counted"] >= rules["legend_seasons"] and counts["elite"] >= rules["legend_elite"]:
        return "legend"
    if counts["great"] >= rules["icon_great"] or (long_stay and counts["solid"] >= rules["icon_solid"] and war >= rules["icon_war"] - 1e-9):
        return "icon"
    if (long_stay and war > 0) or (counts["counted"] >= rules["favorite_seasons"] and counts["elite"] >= rules["favorite_elite"]) or counts["major"] >= 1:
        return "favorite"
    return None


def one_step(counts: dict[str, int], war: float, tier: str | None, rules: dict = DEFAULT_RULES) -> str | None:
    """The higher tier the pair would reach with one more elite season, or None (3.3.9.6.1.8). The
    added season is counted, solid, elite and great; roster WAR is left as it is."""
    more = {**counts, **{k: counts[k] + 1 for k in ("counted", "solid", "elite", "great")}}
    then = tier_by_seasons(more, war, rules)
    order = {None: 3, "favorite": 2, "icon": 1, "legend": 0}
    return then if order[then] < order[tier] else None


def set_tiers(body: dict, awards: dict | None = None) -> dict:
    """Write each pair's tier, its season counts and the tier one elite season away into the roster WAR
    payload, from its ``tiers`` entry (rules and starting spots) and the awards file. Returns it."""
    rules, spots = body["tiers"]["rules"], body["tiers"]["spots"]
    honours = honours_of(awards)
    for uid, m in body["managers"].items():
        for row in m["players"]:
            counts = {"counted": 0, "solid": 0, "elite": 0, "great": 0, "major": 0}
            for season, credit in row["seasons"].items():
                marks = season_marks(credit, spots.get(row.get("position"), 0), honours.get((uid, row["player_id"], season), set()))
                credit["marks"] = [k for k in ("counted", "solid", "elite", "great") if marks[k]]
                for k, v in marks.items():
                    counts[k] += int(v)
            row["tier_counts"] = {k: counts[k] for k in ("counted", "solid", "elite", "great")}
            if row.get("position") in UNTIERED:
                row["tier"], row["next_tier"] = None, None
                continue
            row["tier"] = tier_by_seasons(counts, row["war"], rules)
            row["next_tier"] = one_step(counts, row["war"], row["tier"], rules)
    return body


def roster_war(seasons: dict[str, SeasonInfo], war: dict[tuple[str, int, str], float], held: Weeks, started: Weeks,
               names: dict[str, str], rules: dict = DEFAULT_RULES, spots: dict[str, int] = DEFAULT_SPOTS) -> dict:
    """The roster WAR payload (without league key and timestamp) from plain inputs. Tiers are left
    empty; ``set_tiers`` fills them once the awards exist."""
    ranks = {season: position_ranks(info.players) for season, info in seasons.items()}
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
            "team_games": len(info.team_games.get(uid, [])), "place": None, "rank": ranks[season].get(pid)})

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
            "tier": None,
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
    season_ranks(managers)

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
        "tiers": {"rules": dict(rules), "spots": dict(spots)},
        "managers": dict(sorted(managers.items())),
        "players": players,
    }


def roster_war_export(store: Store, league_key: str) -> dict | None:
    """The roster WAR file for one league (3.3.9.7); None when the league has no WAR files."""
    from ffapp.managers import bracket_places, managers_for_league, roster_owners, roster_weeks, started_weeks, weekly_war
    from ffapp.war import read_war, war_seasons

    seasons: dict[str, SeasonInfo] = {}
    spots = DEFAULT_SPOTS
    for season in war_seasons(store, league_key):
        payload = read_war(store, league_key, season)
        if not payload:
            continue
        data = store.read_season(league_key, season)
        owners = roster_owners(store, league_key, season)
        if data.league.get("roster_positions") and data.league.get("total_rosters"):
            spots = starting_spots(list(data.league["roster_positions"]), int(data.league["total_rosters"]))   # the latest season's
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
                      TIER_RULES.get(league_key, DEFAULT_RULES), spots)
    return {"league_key": league_key, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **body}
