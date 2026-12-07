"""The Players hub's data (players-page 3.8.11): one file per season with every Player's weekly points,
spread, season WPA and MVP score, plus the top pickup lists and the age curves (points per game by
age, from the stored stat history and the league's own seasons).

The rules are pure functions on plain data; ``hub_export`` gathers the stored WAR records, the build's
week files (for WPA), the Managers export (for pickups) and the stored bios (for ages). Nothing here
changes how WAR, WPA or the awards are worked out. Formulas: Calculations.txt section 33.
"""

from __future__ import annotations

import statistics
from datetime import datetime, timezone

from ffapp.awards import mvp_scores, pool_sizes

CURVE_POSITIONS = ("QB", "RB", "WR", "TE")
CURVE_MIN_GAMES = 8        # games in a season for it to count towards an age curve (3.8.11.3)
CURVE_MIN_PAIRS = 10       # Players with two seasons running behind an age's step, for the age to be drawn
EARLY_FETCH_SEASONS = tuple(str(y) for y in range(2009, 2013))   # stat history fetched for the age curves (3.8.11.3.1.1)
CURVE_EARLY_SEASONS = ("2012",)   # of those, the seasons the curves count: Sleeper kept too few Players of 2009 to 2011 (3.8.11.3.1)
AGE_DAY = (9, 1)           # a Player's age for a season is his age on 1 September of it
PICKUP_LIST = 5            # pickups in each list (3.8.11.4)


def spread(scores: list[float]) -> float | None:
    """Population standard deviation of a Player's points in the weeks he played (3.8.11.1); None
    under two weeks, where there is no spread to speak of."""
    return round(statistics.pstdev(scores), 2) if len(scores) >= 2 else None


def season_wpa(weeks: dict[int, dict]) -> dict[str, float] | None:
    """Player id -> the sum of his stored WPA over the season's finished games (3.8.11.2), from the
    build's week files; None when no week holds any WPA."""
    out: dict[str, float] = {}
    for payload in weeks.values():
        for game in payload.get("games") or []:
            if game.get("state") != "final":
                continue
            for team in game.get("teams") or []:
                for row in team.get("lineup") or []:
                    if row.get("player_id") and row.get("wpa") is not None:
                        pid = str(row["player_id"])
                        out[pid] = out.get(pid, 0.0) + float(row["wpa"])
    return {pid: round(v, 3) for pid, v in out.items()} if out else None


def player_rows(stored: dict, sizes: dict[str, int], wpa: dict[str, float] | None) -> list[dict]:
    """The hub file's Player records from one season's stored WAR record, highest WAR first."""
    players = stored.get("players") or {}
    weeks = [int(w) for w in stored.get("weeks") or []]
    scores = mvp_scores({pid: {"position": p.get("position"), "war": float(p.get("war") or 0.0)} for pid, p in players.items()}, sizes)
    rows = []
    for pid, p in players.items():
        played = {int(w["week"]): float(w["score"]) for w in p.get("weekly") or [] if w.get("played")}
        games = int(p.get("games") or 0)
        points = float(p.get("points") or 0.0)
        rows.append({
            "id": str(pid), "name": p.get("name"), "position": p.get("position"), "team": p.get("team"), "manager": p.get("owner"),
            "games": games, "points": round(points, 1), "ppg": round(points / games, 1) if games else None,
            "war": round(float(p.get("war") or 0.0), 2),
            "mvp_score": round(scores[pid], 2) if pid in scores else None,
            "spread": spread(list(played.values())),
            "wpa": (wpa.get(str(pid), 0.0) if wpa is not None else None),
            "weekly": [round(played[w], 1) if w in played else None for w in weeks],
        })
    rows.sort(key=lambda r: (-r["war"], r["id"]))
    return rows


def age_in(birth_date: str | None, season: str) -> int | None:
    """Whole years of age on 1 September of the season; None without a usable birth date."""
    try:
        year, month, day = (int(x) for x in str(birth_date).split("-"))
    except (TypeError, ValueError):
        return None
    return int(season) - year - ((month, day) > AGE_DAY)


def age_curves(seasons: dict[str, dict], bios: dict[str, dict], min_games: int = CURVE_MIN_GAMES, min_pairs: int = CURVE_MIN_PAIRS) -> dict[str, list[dict]]:
    """Position -> [{age, ppg, n}]: points per game by age (3.8.11.3).

    The shape comes from the same Players (the delta method): a pair is one Player at one position in
    two seasons running, both of ``min_games`` or more games; its step is his points per game in the
    second less the first, filed under his age in the second. The mean steps are added up age by age
    while each age in turn has ``min_pairs`` pairs; ``n`` is the pairs behind an age's step (0 at the
    first age). The height comes from one age, the anchor: the age on the curve with the most Player
    seasons, where the curve is set to the mean points per game of those seasons.
    ``seasons`` is season -> Player id -> {position, games, points}."""
    rows: dict[tuple[str, int], tuple[str, int, float]] = {}
    for season, players in seasons.items():
        for pid, p in players.items():
            games = int(p.get("games") or 0)
            age = age_in((bios.get(str(pid)) or {}).get("birth_date"), season)
            if age is not None and p.get("position") in CURVE_POSITIONS and games >= min_games:
                rows[(str(pid), int(season))] = (p["position"], age, float(p.get("points") or 0.0) / games)
    steps: dict[tuple[str, int], list[float]] = {}
    levels: dict[tuple[str, int], list[float]] = {}
    for (pid, season), (pos, age, ppg) in rows.items():
        levels.setdefault((pos, age), []).append(ppg)
        nxt = rows.get((pid, season + 1))
        if nxt and nxt[0] == pos:
            steps.setdefault((pos, nxt[1]), []).append(nxt[2] - ppg)
    out: dict[str, list[dict]] = {}
    for pos in CURVE_POSITIONS:
        ages = sorted(a for (q, a), v in steps.items() if q == pos and len(v) >= min_pairs)
        chain: list[tuple[int, float, int]] = []          # age, summed steps, pairs
        total = 0.0
        for age in ages:
            if chain and age != chain[-1][0] + 1:
                break                                   # a thin age ends the curve: the sum cannot skip a year
            if not chain:
                chain.append((age - 1, 0.0, 0))
            total += statistics.mean(steps[(pos, age)])
            chain.append((age, total, len(steps[(pos, age)])))
        if not chain:
            out[pos] = []
            continue
        anchor = max(chain, key=lambda c: (len(levels.get((pos, c[0]), [])), -c[0]))
        lift = statistics.mean(levels[(pos, anchor[0])]) - anchor[1]
        out[pos] = [{"age": age, "ppg": round(lift + change, 2), "n": n} for age, change, n in chain]
    return out


def history_totals(store, league_key: str, scoring: dict[str, float], skip: set[str]) -> dict[str, dict]:
    """Season -> Player id -> {position, games, points} for the stored stat history (data/history,
    weeks 1 to 14: 2013 to 2021 kept for pick values, 4.12.2.1, and 2012 of the seasons fetched for these
    curves, 3.8.11.3.1.1), scored with the league's rules, for seasons the league has no WAR record of."""
    from ffapp.pick_values import HISTORY_SEASONS, HistoryStore
    from ffapp.stats import actual_points, played

    hs = HistoryStore(store, league_key)
    out: dict[str, dict] = {}
    for season in CURVE_EARLY_SEASONS + HISTORY_SEASONS:
        if season in skip:
            continue
        totals: dict[str, dict] = {}
        for week in hs.stats_weeks(season):
            for pid, rec in hs.read_stats(season, week).items():
                if rec.get("position") in CURVE_POSITIONS and played(rec):
                    t = totals.setdefault(str(pid), {"position": rec["position"], "games": 0, "points": 0.0})
                    t["games"] += 1
                    t["points"] += actual_points(rec, scoring)
        if totals:
            out[season] = totals
    return out


def early_history_fetch(client, base, seasons=EARLY_FETCH_SEASONS, progress=None) -> tuple[int, int]:
    """Sleeper weekly stats (slimmed as the pick values history is) for the seasons before 2013 into
    ``data/history/stats``, skipping weeks already stored (3.8.11.3.1.1). Run by hand, once; never part
    of a cold run. Pick values read 2013 to 2021 only and are unchanged. Returns (fetched, skipped)."""
    from ffapp.pick_values import HISTORY_WEEKS, HistoryStore, keep_stat_keys, slim_record
    from ffapp.projections import to_record
    from ffapp.stats import fetch_week, played

    hs = HistoryStore(base)
    keep = keep_stat_keys(hs.latest_league())
    fetched = skipped = 0
    for season in seasons:
        have = set(hs.stats_weeks(season))
        for week in HISTORY_WEEKS:
            if week in have:
                skipped += 1
                continue
            rows = fetch_week(client, season, week)
            hs.write_stats(season, week, {str(r["player_id"]): slim_record(to_record(r), keep) for r in rows if played(r)})
            fetched += 1
        if progress:
            progress(season, hs.stats_weeks(season))
    return fetched, skipped


def pickup_lists(managers: dict | None, size: int = PICKUP_LIST) -> dict:
    """The pickups with the most WAR, in each season and over all seasons (3.8.11.4), from the
    Managers export's moves: WAR on the adding Manager's roster until he let the Player go."""
    rows = []
    for m in (managers or {}).get("managers") or []:
        for season, moves in (m.get("moves") or {}).items():
            for a in moves.get("added") or []:
                if a.get("war") is not None:
                    rows.append({"id": str(a.get("pid")), "name": a.get("name"), "position": a.get("pos"), "manager": str(m.get("user_id")),
                                 "season": str(season), "week": a.get("week"), "bid": a.get("bid"), "via": a.get("via"), "war": round(float(a["war"]), 2)})
    rows.sort(key=lambda r: (-r["war"], r["season"], r["week"] or 0, r["id"]))
    by_season: dict[str, list[dict]] = {}
    for r in rows:
        if len(by_season.setdefault(r["season"], [])) < size:
            by_season[r["season"]].append(r)
    return {"all_time": rows[:size], "by_season": dict(sorted(by_season.items()))}


def hub_export(store, config, league_key: str, games: dict | None = None, managers: dict | None = None) -> dict | None:
    """``{"index": ..., "files": {season: payload}}`` for one league, or None when it has no WAR
    records. ``games`` and ``managers`` are the build's own exports for the league."""
    from ffapp.league import starter_slots
    from ffapp.war import read_war, team_count, war_seasons

    seasons = [str(s) for s in war_seasons(store, league_key)]
    files: dict[str, dict] = {}
    stored_players: dict[str, dict] = {}
    scoring: dict[str, float] = {}
    current = str((games or {}).get("index", {}).get("season") or (seasons[-1] if seasons else ""))
    for season in seasons:
        stored = read_war(store, league_key, season)
        if not stored:
            continue
        data = store.read_season(league_key, season)
        sizes = pool_sizes(list(starter_slots(data.league)), team_count(data.league))
        wpa = season_wpa((games or {}).get("weeks") or {}) if games and season == current else None
        files[season] = {
            "league_key": league_key, "season": season, "status": "final" if data.status == "complete" else "in_progress",
            "through_week": stored.get("through_week"), "weeks": [int(w) for w in stored.get("weeks") or []],
            "has_wpa": wpa is not None, "players": player_rows(stored, sizes, wpa),
        }
        stored_players[season] = stored.get("players") or {}
        scoring = data.league.get("scoring_settings") or scoring
    if not files:
        return None
    bios = (store.read_bios() or {}).get("players") or {}
    totals = {**history_totals(store, league_key, scoring, set(stored_players)), **stored_players}
    index = {"league_key": league_key, "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
             "seasons": sorted(files), "current": sorted(files)[-1],
             "managers": {str(m.get("user_id")): {"name": m.get("name"), "colour": m.get("colour"), "current": bool(m.get("current"))}
                          for m in (managers or {}).get("managers") or []},
             "pickups": pickup_lists(managers), "age_curves": age_curves(totals, bios),
             "curve_rules": {"min_games": CURVE_MIN_GAMES, "min_pairs": CURVE_MIN_PAIRS, "from": min(totals), "to": max(totals)}}
    return {"index": index, "files": files}
