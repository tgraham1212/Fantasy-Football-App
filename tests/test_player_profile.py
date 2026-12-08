"""The Player profile's data (player-profile 3.9.11)."""

import pytest

from ffapp.player_profile import (NFL_STATS, STAT_COLUMNS, compare_percentiles, floor_ceiling_consistency, health_state, honours_of, percentile, profile_export,
                                  quantile, season_leads, season_ratings, season_rows, season_stat_ranks, sentence_facts, tier_of)
from ffapp.players_hub import hub_export
from tests.test_players_hub import _seed


def _hub_row(pid, position, weekly, war=0.0, wpa=None):
    played = [v for v in weekly if v is not None]
    return {"id": pid, "name": pid, "position": position, "team": "DET", "manager": None, "games": len(played), "points": sum(played),
            "ppg": round(sum(played) / len(played), 1) if played else None, "war": war, "mvp_score": None, "spread": None, "wpa": wpa, "weekly": weekly}


def test_floor_ceiling_consistency():
    """3.9.11.2: the 20th and 80th percentiles of his weekly points, and spread over points per game."""
    scores = [2.0, 4.0, 6.0, 8.0, 10.0, 12.0, 14.0, 16.0, 18.0, 20.0]
    assert quantile(scores, 0.2) == pytest.approx(5.6) and quantile(scores, 0.8) == pytest.approx(16.4)     # position q x (n - 1), between neighbours
    got = floor_ceiling_consistency(scores)
    assert got == {"floor": 5.6, "ceiling": 16.4, "consistency": 0.52}                                       # spread 5.745 over 11.0 a game
    assert floor_ceiling_consistency([7.0]) == {"floor": 7.0, "ceiling": 7.0, "consistency": None}           # one week: no spread
    assert floor_ceiling_consistency([]) == {"floor": None, "ceiling": None, "consistency": None}
    assert floor_ceiling_consistency([-2.0, 2.0])["consistency"] is None                                     # averages zero: no ratio


def test_rating_percentiles():
    """3.9.11.1: the share of the position's pool (6 or more weeks played) at or below his value; consistency reversed."""
    assert percentile(5.0, [1.0, 5.0, 5.0, 9.0]) == 75.0 and percentile(5.0, [1.0, 5.0, 5.0, 9.0], reverse=True) == 75.0
    assert percentile(None, [1.0]) is None and percentile(1.0, []) is None
    backs = [_hub_row(f"RB{i}", "RB", [10.0 + i] * 6, war=i * 0.1) for i in range(10)]
    backs[9]["weekly"] = [29.0, 9.0, 29.0, 9.0, 29.0, 9.0]                    # the highest scorer is also the streakiest
    backs[9]["ppg"] = 19.0
    short = _hub_row("RBx", "RB", [50.0] * 5, war=5.0)                          # five weeks: outside the pool
    kicker = _hub_row("K1", "K", [8.0] * 6)
    got = season_ratings(backs + [short, kicker], has_wpa=False)
    assert got["RB9"]["pool"] == 10 and got["RB9"]["rows"]["ppg"]["p"] == 100.0 and got["RB0"]["rows"]["ppg"]["p"] == 10.0
    assert got["RB9"]["rows"]["consistency"]["p"] == 10.0 and got["RB0"]["rows"]["consistency"]["p"] == 100.0     # smaller spread scores higher
    assert got["RB9"]["rows"]["ppg"]["tier"] == "elite" and got["RB0"]["rows"]["ppg"]["tier"] == "poor"
    assert got["RBx"]["rows"]["ppg"] == {"v": 50.0, "p": None, "tier": None} and got["RBx"]["pool"] == 10       # his values, no percentile (3.9.4.2)
    assert got["K1"]["pool"] == 1 and "wpa" not in got["K1"]["rows"]
    assert "wpa" in season_ratings([_hub_row("A", "RB", [1.0] * 6, wpa=0.2)], has_wpa=True)["A"]["rows"]
    assert [tier_of(p) for p in (90, 89.9, 70, 40, 15, 14.9, None)] == ["elite", "strong", "strong", "average", "weak", "poor", None]


def test_stat_percentiles():
    """3.9.11.3: each NFL number of the position against the pool of 6 or more games; fewer fumbles scores higher;
    a rate on too small a base is left out."""
    positions = {f"RB{i}": "RB" for i in range(5)} | {"RBx": "RB"}
    totals = {f"RB{i}": {"rush_att": 60.0 + i * 10, "rush_yd": 240.0 + i * 60, "fum": 0.0 if i == 0 else float(i), "off_snp": 300.0, "tm_off_snp": 600.0} for i in range(5)}
    totals["RBx"] = {"rush_att": 10.0, "rush_yd": 90.0}
    games = {f"RB{i}": 6 for i in range(5)} | {"RBx": 6}
    got = season_stat_ranks(positions, totals, games)
    rows = {r["k"]: r for r in got["RB4"]["rows"]}
    assert [r["k"] for r in got["RB4"]["rows"]] == [s[0] for s in NFL_STATS["RB"]] and got["RB4"]["pool"] == 6
    assert rows["carries_pg"]["v"] == pytest.approx(100 / 6, abs=0.001) and rows["carries_pg"]["p"] == 100.0
    assert rows["snap_share"]["v"] == 0.5
    low = {r["k"]: r for r in got["RB0"]["rows"]}
    assert low["fumbles"]["p"] == 100.0 and rows["fumbles"]["p"] == pytest.approx(100 / 6, abs=0.05)             # none against one or more
    thin = {r["k"]: r for r in got["RBx"]["rows"]}
    assert thin["yards_per_carry"] == {"k": "yards_per_carry", "v": None, "p": None}                               # 10 carries: under the 20-carry floor
    games["RBx"] = 5
    assert all(r["p"] is None for r in season_stat_ranks(positions, totals, games)["RBx"]["rows"])                # five games: no percentile
    assert set(NFL_STATS) == set(STAT_COLUMNS) == {"QB", "RB", "WR", "TE", "K", "DEF"}


def test_health_record():
    """3.9.11.4: one of five states a week from games played, the NFL injury report and the stored status."""
    assert health_state(True, None, None) == "play"
    assert health_state(True, "Out", None) == "q" and health_state(True, None, "Questionable") == "q"            # listed, and played
    assert health_state(False, "IR", None) == "ir" and health_state(False, "PUP", None) == "ir" and health_state(False, None, "IR") == "ir"
    assert health_state(False, "Out", None) == "out" and health_state(False, None, "Out") == "out"
    assert health_state(False, None, None) == "" and health_state(False, None, "Questionable") == ""              # a bye, or nothing on record


def test_honours():
    """3.9.11.7: awards won in finished seasons, team places, playoff awards and titles, each with its season."""
    lead = lambda pid: {"leaders": [{"id": pid}, {"id": "other"}]}
    awards = {"seasons": {
        "2025": {"status": "final", "player": {"mvp": lead("7"), "rookie": lead("8"), "all_fantasy": {"first": [{"id": "7"}], "second": [{"id": "9"}]}, "all_rookie": [{"id": "8"}]},
                 "playoff": {"championship": {"id": "7", "status": "final"}, "semi_finals": [{"id": "9", "status": "final"}, {"id": "7", "status": "pending"}]}},
        "2026": {"status": "in_progress", "player": {"mvp": lead("7")}, "playoff": {}}}}
    got = honours_of("7", awards, [{"season": "2025", "user": "U1"}])
    assert got == [{"season": "2025", "kind": "champion"}, {"season": "2025", "kind": "championship_mvp"}, {"season": "2025", "kind": "first_team"}, {"season": "2025", "kind": "mvp"}]
    assert honours_of("8", awards, []) == [{"season": "2025", "kind": "all_rookie"}, {"season": "2025", "kind": "rookie"}]
    assert honours_of("9", awards, []) == [{"season": "2025", "kind": "second_team"}, {"season": "2025", "kind": "semi_final_mvp"}]
    assert honours_of("7", None, []) == []                                                                         # a race in progress is no honour


def test_sentence_facts():
    """3.9.11.6: up to two facts, the first that apply in the fixed rule order; one case a rule."""
    base = {"rank": 40, "pos_rank": 20, "war": 0.3, "weeks_played": 10, "games": 10, "ppg": 9.1, "awards": [], "rookie": False, "missed": 0, "scored": 12,
            "starts": 3, "roster_games": 10, "war_change": None}
    rules = lambda **over: [f["rule"] for f in sentence_facts({**base, **over})]
    assert rules(rank=1, pos_rank=1, starts=10) == ["lead_all", "every_start"]            # the leader who started every game
    assert rules(pos_rank=1) == ["lead_pos"]
    assert sentence_facts({**base, "awards": ["mvp", "first_team"]}) == [{"rule": "award", "kind": "mvp"}]
    assert rules(pos_rank=12) == ["starter"] and rules(pos_rank=13) == ["line"]
    assert rules(rookie=True) == ["rookie"]
    assert sentence_facts({**base, "missed": 6}) == [{"rule": "missed", "missed": 6, "of": 12}] and rules(missed=5) == ["line"]
    assert sentence_facts({**base, "starts": 10}) == [{"rule": "every_start", "games": 10}] and rules(starts=3, roster_games=3) == ["line"]
    assert sentence_facts({**base, "war_change": 1.2}) == [{"rule": "war_up", "change": 1.2}] and rules(war_change=-1.0) == ["war_down"] and rules(war_change=0.9) == ["line"]
    assert rules(weeks_played=5) == ["few"]
    assert rules(war=-0.4) == ["below"] and rules(war=-0.4, weeks_played=3) == ["few"]
    assert sentence_facts(base) == [{"rule": "line", "games": 10, "ppg": 9.1, "pos_rank": 20}]                       # the fallback: never an empty line
    assert rules(rank=1, pos_rank=1, awards=["mvp"], rookie=True) == ["lead_all", "award"]                            # two at most, in order


def test_season_rows():
    """3.9.8.1: a row for each Manager and one for games on no roster; the rows add up to his season."""
    line = lambda w, mgr, started, pts, state="play": {"w": w, "state": state, "mgr": mgr, "started": started, "pts": pts}
    log = [line(1, None, False, 10.0), line(2, None, False, 8.0), line(3, "U1", True, 20.0), line(4, "U1", False, 5.0), line(5, "U2", True, 12.0), line(6, "U2", False, None, "out")]
    rows = season_rows(log, {"rosters": {"U1": 0.4, "U2": 0.1}, "free_agent": 0.25})
    assert rows == [{"manager": "U1", "games": 2, "starts": 1, "points": 25.0, "war": 0.4}, {"manager": "U2", "games": 1, "starts": 1, "points": 12.0, "war": 0.1},
                    {"manager": None, "games": 2, "starts": 0, "points": 18.0, "war": 0.25}]
    assert sum(r["games"] for r in rows) == 5
    assert season_rows([], {"rosters": {"U1": 0.2}, "free_agent": 0.0}) == [{"manager": "U1", "games": 0, "starts": 0, "points": 0.0, "war": 0.2}]   # held, never played
    assert season_rows([line(1, None, False, 3.0)], None) == [{"manager": None, "games": 1, "starts": 0, "points": 3.0, "war": 0.0}]


def test_season_leads():
    """3.9.11.8: the measures in which he led his position among Players with 6 or more weeks played; a tie marks
    both; zero leads nothing where more is better; where fewer is better the lowest leads."""
    best = {"points": 300.0, "ppg": 25.0, "war": 3.2, "rush_att": 250.0, "rush_yd": 1300.0, "rush_td": 16.0, "rec_tgt": 90.0, "rec": 70.0, "rec_yd": 600.0, "rec_td": 0.0}
    mine = {"points": 300.0, "ppg": 24.9, "war": 3.2, "rush_att": 200.0, "rush_yd": 1300.0, "rush_td": 16.0, "rec_tgt": 50.0, "rec": 40.0, "rec_yd": 300.0, "rec_td": 0.0}
    assert season_leads("RB", mine, best, 12) == ["points", "war", "rush_yd", "rush_td"]          # rec_td is a tie at zero: no lead
    assert season_leads("RB", mine, best, 5) == []                                                 # five weeks played: leads nothing
    qb_best = {"points": 10.0, "ppg": 9.0, "war": 2.0, "pass_int": 1.0, "pass_yd": 4000.0}
    assert season_leads("QB", {"points": 10.0, "ppg": 5.0, "war": 1.0, "pass_int": 1.0, "pass_yd": 4000.0}, qb_best, 10) == ["points", "pass_yd", "pass_int"]   # fewest interceptions
    assert season_leads("QB", {"points": 9.0, "ppg": 5.0, "war": 1.0, "pass_int": 5.0, "pass_yd": 3000.0}, qb_best, 10) == []
    assert season_leads("QB", {"pass_int": 0.0}, {"pass_int": 0.0}, 6) == ["pass_int"]                # none thrown leads
    assert season_leads("RB", {"points": 0.0, "war": -0.2}, {"points": 0.0, "war": -0.2}, 8) == []


def test_compare_percentiles():
    """3.9.11.11: season points and each stat total against the position's pool of 6 or more weeks played, the lowest
    highest where fewer is better; position rank takes the WAR percentile; none outside the pool."""
    cols = STAT_COLUMNS["QB"]
    pool = {"points": [100.0, 200.0, 300.0, 400.0], "cols": {k: [1.0, 2.0, 3.0, 4.0] for k in cols}}
    got = compare_percentiles("QB", 300.0, [4.0 if k != "pass_int" else 1.0 for k in cols], pool, 75.0)
    assert got["points"] == 75.0 and got["pos_rank"] == 75.0 and len(got["cols"]) == len(cols)
    assert got["cols"][cols.index("pass_yd")] == 100.0 and got["cols"][cols.index("pass_int")] == 100.0      # the fewest interceptions rank highest
    worst = compare_percentiles("QB", 100.0, [1.0 if k != "pass_int" else 4.0 for k in cols], pool, 25.0)
    assert worst["points"] == 25.0 and worst["cols"][cols.index("pass_int")] == 25.0
    assert compare_percentiles("QB", 500.0, [9.0] * len(cols), pool, None) is None                           # under 6 weeks played: no percentile
    assert compare_percentiles("QB", 500.0, [9.0] * len(cols), None, 50.0) is None


def _profiles(store, config):
    _seed(store)
    hub = hub_export(store, config, "dynasty")
    return hub, profile_export(store, config, "dynasty", hub)


def test_profile_files(seeded_store, dynasty_config):
    """3.9.11: a file for every Player with a WAR record and a name list of the same length."""
    assert profile_export(seeded_store, dynasty_config, "dynasty", None) is None
    hub, got = _profiles(seeded_store, dynasty_config)
    ids = {p["id"] for body in hub["files"].values() for p in body["players"]}
    assert set(got["files"]) == ids and [n["id"] for n in got["names"]] and {n["id"] for n in got["names"]} == ids
    assert got["names"] == sorted(got["names"], key=lambda n: (n["name"].lower(), n["id"])) and set(got["names"][0]) == {"id", "name", "position", "team"}
    one = next(iter(got["files"].values()))
    assert {"id", "name", "position", "team", "bio", "manager", "team_name", "now", "acquired", "since", "club", "draft", "honours", "career_war", "columns", "seasons", "current", "league_key", "journey", "against"} == set(one)
    assert one["columns"] == list(STAT_COLUMNS["RB"])
    for season, s in one["seasons"].items():
        row = next(p for p in hub["files"][season]["players"] if p["id"] == one["id"])
        assert (s["war"], s["ppg"], s["games"]) == (row["war"], row["ppg"], row["games"])            # the profile agrees with the hub
        assert s["facts"] and set(s["ratings"]["rows"]) >= {"ppg", "floor", "ceiling", "consistency", "war", "weeks"}
        assert isinstance(s["leads"], list) and "ppg" not in s["leads"]                             # one week played: no points-per-game lead
        assert s["ratings"]["rows"]["ppg"]["p"] is None                                             # one week played: no percentile
        assert s["pct"] is None                                                                   # and none for Compare (3.9.11.11)
    assert one["career_war"] == pytest.approx(sum(s["war"] for s in one["seasons"].values()), abs=0.01)


def test_game_lines(seeded_store, dynasty_config):
    """3.9.11.5: one line for each scored week; a played week's points equal the WAR record's score; the Manager and
    started or bench come from the stored matchups; the league's playoff weeks are marked."""
    hub, got = _profiles(seeded_store, dynasty_config)
    season = hub["index"]["current"]
    data = seeded_store.read_season("dynasty", season)
    week = min(data.matchups)
    owner = {r["roster_id"]: str(r["owner_id"]) for r in data.rosters}
    checked = 0
    for m in data.matchups[week]:
        for pid in m.get("players") or []:
            body = got["files"].get(str(pid))
            if not body or season not in body["seasons"]:
                continue
            s = body["seasons"][season]
            assert [line["w"] for line in s["log"]][:len(hub["files"][season]["weeks"])] == hub["files"][season]["weeks"]     # then the league's later weeks
            line = s["log"][0]
            row = next(p for p in hub["files"][season]["players"] if p["id"] == str(pid))
            assert line["pts"] == row["weekly"][0] and line["state"] == "play" and len(line["st"]) == len(body["columns"])
            assert line["mgr"] == owner[m["roster_id"]] and line["started"] == (pid in (m.get("starters") or []))
            assert line["po"] == (week >= int(data.league["settings"]["playoff_week_start"]))
            others = [p["weekly"][0] for p in hub["files"][season]["players"] if p["position"] == row["position"] and p["weekly"][0] is not None]
            assert line["rk"] == 1 + sum(1 for v in others if v > row["weekly"][0])               # his rank at the position that week
            assert sum(r["games"] for r in s["rows"]) == 1 and s["rows"][0]["manager"] == line["mgr"]
            checked += 1
    assert checked >= 5
