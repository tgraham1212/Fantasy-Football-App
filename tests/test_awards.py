"""Season awards and award races (player-awards 3.7, 4.15)."""

import math

import pytest

from ffapp.awards import (LOSING_SIDE_MARGIN, PlayoffGame, SeasonInput, _draft_parts, _pickup_parts, _trade_parts, _week_groups, all_fantasy,
                          all_rookie_team, awards_export, comeback_scores, honours, improved_scores, manager_of_the_year, mvp_scores,
                          playoff_mvp, pool_sizes, season_awards, twelfth_man_scores, wins_per_point)
from ffapp.store import write_json
from ffapp.war import war_path

SLOTS = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "K", "DEF"]


def _p(position, war, games=12, points=100.0, name=None):
    return {"name": name or f"{position} {war}", "position": position, "war": war, "games": games, "points": points}


def _league(teams=2):
    """A small league: every position has enough Players for its pool (slots times teams, the Player left out)."""
    players = {}
    for pos, wars in (("QB", (1.4, 0.9, 0.5, 0.2, 0.1)), ("RB", (3.5, 2.2, 2.0, 1.2, 0.5, 0.3, 0.1)), ("WR", (2.4, 1.2, 1.0, 0.6, 0.2, 0.1, 0.0)),
                      ("TE", (1.6, 1.3, 0.8, 0.4, 0.1)), ("K", (0.6, 0.4, 0.2)), ("DEF", (0.9, 0.6, 0.3))):
        for i, war in enumerate(wars, start=1):
            players[f"{pos}{i}"] = _p(pos, war, name=f"{pos}{i}")
    return players


def _input(**over):
    base = dict(season="2026", final=False, through_week=12, players=_league(), replacement={"QB": 17.0, "RB": 8.0, "WR": 10.0, "TE": 5.0, "K": 9.0, "DEF": 6.0},
                slots=SLOTS, teams=2)
    return SeasonInput(**{**base, **over})


# -- MVP -------------------------------------------------------------------------------------------


def test_pool_leaves_the_player_out():
    assert pool_sizes(SLOTS, 12) == {"QB": 12, "RB": 24, "WR": 24, "TE": 12}        # the flex slot belongs to no position
    backs = {f"RB{i}": _p("RB", 30.0 - i) for i in range(1, 31)}
    scores = mvp_scores(backs, {"RB": 24})
    pool = [30.0 - i for i in range(2, 26)]                                          # ranked 2nd to 25th
    mean, sd = sum(pool) / 24, math.sqrt(sum((v - sum(pool) / 24) ** 2 for v in pool) / 24)
    assert scores["RB1"] == pytest.approx((29.0 - mean) / sd)


def test_mvp_score_is_war_in_pool_standard_deviations():
    players = {"A": _p("WR", 2.45), "B": _p("WR", 1.09), "C": _p("WR", 0.69), "D": _p("WR", 0.29)}
    # A's pool is B, C, D: mean 0.69, population standard deviation 0.3266
    assert mvp_scores(players, {"WR": 3})["A"] == pytest.approx((2.45 - 0.69) / 0.32660, abs=0.01)
    assert mvp_scores({"A": _p("WR", 2.0), "B": _p("WR", 1.0)}, {"WR": 3}) == {}      # a pool under three Players gives no score


def test_mvp_is_the_highest_score_with_war_breaking_ties():
    body = season_awards(_input())
    leaders = body["player"]["mvp"]["leaders"]
    assert [e["score"] for e in leaders] == sorted((e["score"] for e in leaders), reverse=True) and len(leaders) == 5
    assert leaders[0]["position"] in ("QB", "RB", "WR", "TE")
    # two positions with the same shape of pool tie on score: the higher WAR is ahead
    tie = {**{f"R{i}": _p("RB", w) for i, w in enumerate((4.0, 2.0, 1.0, 0.0))}, **{f"W{i}": _p("WR", w) for i, w in enumerate((2.0, 1.0, 0.5, 0.0))}}
    ranked = season_awards(_input(players=tie, slots=["RB", "WR"], teams=3))["player"]["mvp"]["leaders"]
    assert ranked[0]["id"] == "R0" and ranked[0]["score"] == ranked[1]["score"] and ranked[1]["id"] == "W0"


# -- teams -----------------------------------------------------------------------------------------


def test_all_fantasy_teams_follow_the_lineup_slots():
    teams = all_fantasy(_input())
    assert [(r["slot"], r["id"]) for r in teams["first"]] == [("QB", "QB1"), ("RB", "RB1"), ("RB", "RB2"), ("WR", "WR1"), ("WR", "WR2"), ("TE", "TE1"),
                                                             ("FLEX", "RB3"), ("K", "K1"), ("DEF", "DEF1")]
    assert teams["second"][1]["id"] == "RB4"                                          # the third back took the first team's flex slot
    no_kicker = all_fantasy(_input(slots=[s for s in SLOTS if s != "K"]))
    assert [r["slot"] for r in no_kicker["first"]] == ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "DEF"]


def test_rookie_of_the_year_is_the_best_first_season_war():
    rookie = {"RB4": 2026, "WR6": 2026, "RB1": 2023, "DEF1": 2026}
    race = season_awards(_input(rookie_season=rookie))["player"]["rookie"]
    assert [e["id"] for e in race["leaders"]] == ["RB4", "WR6"] and race["gap"] == pytest.approx(1.1)
    assert season_awards(_input())["player"]["rookie"] is None                        # no rookie on record, no award


def test_all_rookie_team_ranks_by_points():
    players = _league()
    players["QB5"]["points"], players["QB5"]["war"] = 180.0, -0.3
    players["QB4"]["points"] = 120.0
    inp = _input(players=players, rookie_season={"QB5": 2026, "QB4": 2026, "RB6": 2026, "WR7": 2026})
    team = all_rookie_team(inp)
    assert [(r["slot"], r["id"]) for r in team] == [("QB", "QB5"), ("RB", "RB6"), ("WR", "WR7")]
    assert team[0]["war"] == -0.3                                                     # below replacement, most points


# -- season on season ------------------------------------------------------------------------------


def test_comeback_needs_a_short_season_and_an_earlier_good_one():
    history = {"2024": {"A": _p("RB", 1.8, games=14), "B": _p("RB", 0.4, games=14), "C": _p("WR", 2.0, games=14)},
               "2025": {"A": _p("RB", 0.1, games=4), "B": _p("RB", 0.2, games=6), "C": _p("WR", 1.5, games=13)}}
    inp = _input(players={"A": _p("RB", 1.2), "B": _p("RB", 2.0), "C": _p("WR", 2.5)})
    scores, detail = comeback_scores(inp, history)
    assert scores == {"A": 1.2} and detail["A"] == {"previous_games": 4}             # B has no 1.0 WAR season; C played 13 games


def test_most_improved_rules():
    history = {"2025": {"A": _p("RB", 0.20, games=11), "B": _p("WR", -0.5, games=13), "C": _p("TE", 0.1, games=6), "D": _p("RB", 0.0, games=12)}}
    players = {"A": _p("RB", 2.49, games=11), "B": _p("WR", 2.0, games=12), "C": _p("TE", 3.0, games=12), "D": _p("RB", 3.0, games=12)}
    inp = _input(players=players, rookie_season={"A": 2023, "B": 2025, "C": 2020, "D": 2021})
    scores, detail = improved_scores(inp, history, exclude={"D"})
    assert scores == {"A": pytest.approx(2.29)} and detail["A"] == {"previous_war": 0.2}   # B is in his second season, C had 6 games, D is the Comeback Player


def test_twelfth_man_counts_good_bench_weeks_only():
    inp = _input(players={"A": _p("RB", 1.0), "B": _p("QB", 1.0)}, bench=[("A", 20.0), ("A", 3.0), ("A", 14.0), ("B", 16.0), ("X", 40.0)])
    scores, detail = twelfth_man_scores(inp)
    assert scores == {"A": 18.0} and detail["A"] == {"bench_weeks": 3}                # 12 + 0 + 6; the quarterback never cleared his level


def test_ir_and_taxi_weeks_are_not_bench_weeks(seeded_store):
    data = seeded_store.read_season("dynasty", "2026")
    week = min(data.matchups)
    write_json(seeded_store.games_path("dynasty", "2026", week), {"groups": {"1": {"ir": ["11"], "taxi": ["12"]}, "2": {"ir": [], "taxi": []}}})
    groups, on_record = _week_groups(seeded_store, "dynasty", "2026", week, True, data)
    assert on_record and groups[1] == {"11", "12"} and groups[2] == set()
    none, on_record = _week_groups(seeded_store, "dynasty", "2026", week + 1, False, data)
    assert none == {} and not on_record                                               # an earlier season's week has no groups


# -- playoff games ---------------------------------------------------------------------------------


def _game(final=True, **over):
    base = dict(kind="championship", week=17, final=final, winner="A", loser="B",
                starters={"A": {"RB1": 30.0, "WR1": 28.0}, "B": {"RB2": 38.0, "QB1": 30.0}})
    return PlayoffGame(**{**base, **over})


def test_playoff_mvps_come_from_the_winning_side():
    games = [_game(), _game(kind="semi_final", week=16), _game(kind="semi_final", week=16, winner="B", loser="A")]
    playoff = season_awards(_input(final=True, games=games))["playoff"]
    assert playoff["championship"]["id"] == "RB1" and playoff["championship"]["score"] == 22.0 and playoff["championship"]["side"] == "winner"
    assert [g["id"] for g in playoff["semi_finals"]] == ["RB1", "RB2"] and len(playoff["semi_finals"]) == 2


def test_losing_side_mvp_needs_the_margin():
    inp = _input()
    assert LOSING_SIDE_MARGIN == 15.0
    assert playoff_mvp(_game(), inp)["id"] == "RB1"                                   # the losing back is 30.0 above, 8.0 ahead: not enough
    wide = _game(starters={"A": {"RB1": 30.0}, "B": {"RB2": 45.0}})
    assert playoff_mvp(wide, inp)["id"] == "RB2" and playoff_mvp(wide, inp)["side"] == "loser"   # 37.0 above, exactly 15.0 ahead
    assert playoff_mvp(wide, inp, margin=20.0)["id"] == "RB1"


def test_playoff_mvp_is_credited_to_the_starting_manager():
    inp = _input(held_end={"RB1": "C"})
    assert playoff_mvp(_game(), inp)["manager"] == "A"                                # the Manager who started him, whoever holds him later


def test_playoff_awards_are_pending_until_final():
    games = [_game(final=False, winner=None, loser=None, starters={}), _game(kind="semi_final", week=16, final=False, winner=None, loser=None, starters={})]
    playoff = season_awards(_input(games=games))["playoff"]
    assert playoff["championship"] == {"kind": "championship", "status": "pending", "week": 17}
    assert playoff["semi_finals"] == [{"kind": "semi_final", "status": "pending", "week": 16}]


# -- credit, races, shape --------------------------------------------------------------------------


def test_award_is_credited_to_the_season_end_manager():
    body = season_awards(_input(held_end={"RB1": "B", "WR1": "A"}))                   # RB1 was traded to B and stayed
    first = {r["id"]: r["manager"] for r in body["player"]["all_fantasy"]["first"]}
    assert first["RB1"] == "B" and first["WR1"] == "A" and first["QB1"] is None       # on no roster: no Manager
    assert next(e for e in body["player"]["mvp"]["leaders"] if e["id"] == "RB1")["manager"] == "B"


def test_races_list_five_leaders_and_the_gap():
    body = season_awards(_input())
    race = body["player"]["mvp"]
    assert body["status"] == "in_progress" and body["through_week"] == 12 and len(race["leaders"]) == 5
    assert race["gap"] == pytest.approx(race["leaders"][0]["score"] - race["leaders"][1]["score"], abs=0.011)


def test_every_finished_season_has_every_award():
    history = {"2024": {"RB5": _p("RB", 1.5, games=14)}, "2025": {**{k: {**v, "war": v["war"] - 0.5} for k, v in _league().items()}, "RB5": _p("RB", 0.0, games=3)}}
    games = [_game(), _game(kind="semi_final", week=16), _game(kind="semi_final", week=16, winner="B", loser="A")]
    mgr = {"A": {"lineup": 0.4, "trades": 1.2, "draft": 0.9, "pickups": 0.65, "wins": 9, "losses": 5}, "B": {"wins": 5, "losses": 9}}
    inp = _input(final=True, through_week=14, rookie_season={"WR6": 2026, "QB5": 2026, "RB1": 2023}, bench=[("RB6", 20.0)], games=games, managers=mgr)
    body = season_awards(inp, history)
    assert body["status"] == "final"
    assert all(body["player"][k] for k in ("mvp", "rookie", "comeback", "improved", "twelfth_man", "all_rookie"))
    assert len(body["player"]["all_fantasy"]["first"]) == len(body["player"]["all_fantasy"]["second"]) == 9
    assert body["playoff"]["championship"]["status"] == "final" and len(body["playoff"]["semi_finals"]) == 2
    assert body["manager_of_the_year"][0]["user"] == "A"
    won = honours({"2026": body})
    assert {"season": "2026", "award": "championship_mvp"} in won["RB1"] and any(h["award"] == "all_fantasy_first" for h in won["RB1"])
    assert honours({"2026": season_awards(_input())}) == {}                           # a season in progress has no winners yet


def _seed(store):
    for season in store.seasons("dynasty"):
        data = store.read_season("dynasty", season)
        week = min(data.matchups)
        pids = [str(p) for r in data.matchups[week] for p in (r.get("players") or [])][:12]
        write_json(war_path(store, "dynasty", season), {
            "season": season, "weeks": [week], "through_week": week,
            "constants": {"slot_mean": {"RB": 10.0}, "opponent_sd": 20.0}, "replacement": {"RB": {"level": 8.0}},
            "players": {pid: {"name": f"Back {i}", "position": "RB", "war": 1.0 - i * 0.1, "games": 1, "points": 20.0 - i,
                              "weekly": [{"week": week, "played": True, "p": 0.6}]} for i, pid in enumerate(pids)},
        })


def test_awards_file_shape(seeded_store, dynasty_config):
    _seed(seeded_store)
    body = awards_export(seeded_store, dynasty_config, "dynasty")
    assert body["league_key"] == "dynasty" and set(body) == {"league_key", "generated_at", "seasons", "players"}
    assert set(body["seasons"]) == {str(s) for s in seeded_store.seasons("dynasty")}
    for season in body["seasons"].values():
        assert set(season) == {"status", "through_week", "player", "playoff", "manager_of_the_year", "bench_groups", "wins_per_point"}
        assert set(season["player"]) == {"mvp", "rookie", "comeback", "improved", "twelfth_man", "all_fantasy", "all_rookie"}
        assert set(season["playoff"]) == {"championship", "semi_finals"}
        assert season["manager_of_the_year"] and set(season["manager_of_the_year"][0]) == {"user", "total", "lineup", "trades", "draft", "pickups", "wins", "losses"}


def test_awards_file_is_repeatable(seeded_store, dynasty_config):
    _seed(seeded_store)
    a, b = awards_export(seeded_store, dynasty_config, "dynasty"), awards_export(seeded_store, dynasty_config, "dynasty")
    a.pop("generated_at"), b.pop("generated_at")
    assert a == b


# -- Manager of the Year ---------------------------------------------------------------------------


def test_manager_of_the_year_is_the_sum_of_four_parts():
    rows = manager_of_the_year({"A": {"lineup": 0.40, "trades": 1.20, "draft": 0.90, "pickups": 0.65, "wins": 9, "losses": 5},
                                "B": {"lineup": 2.0, "trades": -1.0, "draft": 0.0, "pickups": 0.5, "wins": 11, "losses": 3}})
    assert rows[0]["user"] == "A" and rows[0]["total"] == 3.15 and rows[1]["total"] == 1.5


def test_manager_entry_carries_the_record():
    row = manager_of_the_year({"A": {"lineup": 0.1, "wins": 9, "losses": 5}})[0]
    assert row == {"user": "A", "total": 0.1, "lineup": 0.1, "trades": 0.0, "draft": 0.0, "pickups": 0.0, "wins": 9, "losses": 5}


def test_lineup_part_converts_points_to_wins():
    rate = wins_per_point(23.05)
    assert rate == pytest.approx(0.0173, abs=0.0001) and 24.0 * rate == pytest.approx(0.41, abs=0.01)
    assert wins_per_point(0.0) == 0.0


def test_trades_part_is_war_received_minus_given():
    weekly = {("2026", 5, "got"): 0.5, ("2026", 9, "got"): 1.5, ("2026", 10, "sent"): 0.3, ("2026", 3, "sent"): 9.0, ("2025", 12, "got"): 4.0}
    trades = {"trades": [{"tx": "t", "season": "2026", "week": 9, "sides": ["t:A", "t:B"]}, {"tx": "old", "season": "2025", "week": 2, "sides": ["old:A", "old:B"]}],
              "nodes": {"t:A": {"uid": "A", "assets": [{"pid": "got"}]}, "t:B": {"uid": "B", "assets": [{"pid": "sent"}, {"kind": "pick"}]},
                        "old:A": {"uid": "A", "assets": [{"pid": "got"}]}, "old:B": {"uid": "B", "assets": []}}}
    parts = _trade_parts(trades, weekly, "2026")                                      # only weeks from the trade's week count
    assert parts == {"A": pytest.approx(1.2), "B": pytest.approx(-1.2)}


def test_draft_part_is_war_over_expected():
    draft = {"seasons": {"2026": {"picks": [
        {"user": "A", "player": {"id": "1"}, "track": [{"season": "2026", "war": 1.4, "gap": 0.9}]},
        {"user": "A", "player": {"id": "2"}, "war": 0.1, "war_gap": -0.3},
        {"user": "A", "player": {"id": "3"}, "war": 3.0, "war_gap": 2.0, "keeper": True}]}}}
    roster_war = {"managers": {"A": {"players": [{"player_id": "1", "seasons": {"2026": {"war": 1.4}}}, {"player_id": "2", "seasons": {"2026": {"war": 0.1}}},
                                                 {"player_id": "3", "seasons": {"2026": {"war": 3.0}}}]}}}
    assert _draft_parts(draft, roster_war, "2026") == {"A": pytest.approx(0.6)}       # (1.4 - 0.5) + (0.1 - 0.4); the keeper is not graded


def test_pickups_part_is_same_season_war():
    managers = {"managers": [{"user_id": "A", "moves": {"2025": {"added": [{"pid": "7", "week": 3}]}, "2026": {"added": []}}}]}
    held = {"A": {("2025", w): {"7"} for w in range(3, 15)} | {("2026", w): {"7"} for w in range(1, 15)}}
    weekly = {("2025", 2, "7"): 5.0, ("2025", 3, "7"): 0.3, ("2025", 10, "7"): 0.5, ("2026", 4, "7"): 2.0}
    started = {"A": {("2025", w): {"7"} for w in (3, 10)}}
    assert _pickup_parts(managers, weekly, held, "2025", list(range(1, 15)), started) == {"A": pytest.approx(0.8)}
    assert _pickup_parts(managers, weekly, held, "2026", list(range(1, 15)), started) == {}    # carried into 2026: nothing for that season
    bench = {("2025", w, "7"): -0.06 for w in range(3, 13)}                           # a backup who is never started
    assert _pickup_parts(managers, bench, held, "2025", list(range(1, 15)), {"A": {}}) == {}
    assert _pickup_parts(managers, bench, held, "2025", list(range(1, 15))) == {"A": pytest.approx(-0.6)}   # the every-roster-week variant
