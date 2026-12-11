"""Managers page figures (src/ffapp/managers.py), on the recorded dynasty league and small hand-built seasons."""

import pytest

from ffapp.managers import bracket_places, final_places, managers_for_league, roster_owners
from ffapp.store import SeasonData


def _names_by_place(store, season):
    data = store.read_season("dynasty", season)
    places, from_brackets = final_places(data)
    owners = roster_owners(store, "dynasty", season)
    managers = managers_for_league(store, "dynasty")
    by_place = {place: managers[owners[rid]].name for rid, place in places.items()}
    return by_place, from_brackets


def test_dynasty_champions_and_runners_up_match_league_history(seeded_store):
    expected = {"2022": ("alwaysflexin", "corygraham12"), "2023": ("Gixxersean1", "corygraham12"),
                "2024": ("Gixxersean1", "Jdeguire"), "2025": ("corygraham12", "Z28kid86")}
    for season, (champ, second) in expected.items():
        by_place, from_brackets = _names_by_place(seeded_store, season)
        assert from_brackets and by_place[1] == champ and by_place[2] == second, season


def test_dynasty_retired_managers(seeded_store):
    managers = managers_for_league(seeded_store, "dynasty")
    retired = {m.name: (m.first, m.last) for m in managers.values() if not m.current}
    assert retired == {"KoPe17": ("2022", "2022"), "Hildebrand009": ("2022", "2022"), "DeekBurg": ("2022", "2023"), "TateFM": ("2022", "2023")}


def test_unfinished_season_falls_back_to_standings(seeded_store):
    places, from_brackets = final_places(seeded_store.read_season("dynasty", "2026"))
    assert not from_brackets and sorted(places.values()) == list(range(1, 13))


def _season(playoff_type, winners, losers):
    league = {"season": "2025", "league_id": "1", "status": "complete", "settings": {"playoff_type": playoff_type, "playoff_teams": 6}}
    rosters = [{"roster_id": r, "settings": {}} for r in range(1, 13)]
    return SeasonData(league=league, users=[], rosters=rosters, winners_bracket=winners, losers_bracket=losers)


WINNERS = [{"p": 1, "w": 7, "l": 9}, {"p": 3, "w": 10, "l": 4}, {"p": 5, "w": 11, "l": 6}]


def test_toilet_bowl_winner_is_last_place():
    # Sleeper's toilet bowl "winner" is the lower scorer, who advanced: the p-1 winner finishes 12th
    data = _season(0, WINNERS, [{"p": 1, "w": 8, "l": 5}, {"p": 3, "w": 12, "l": 3}, {"p": 5, "w": 1, "l": 2}])
    places = bracket_places(data)
    assert places[8] == 12 and places[5] == 11 and places[12] == 10 and places[3] == 9 and places[1] == 8 and places[2] == 7
    assert places[7] == 1 and places[9] == 2


def test_consolation_bracket_is_ignored():
    """4.5.2.2: in a consolation league the teams outside the playoffs finish in standings order (wins, then
    points for), whatever their consolation games; places 1 to 6 still come from the winners bracket."""
    data = _season(1, WINNERS, [{"p": 1, "w": 3, "l": 12}, {"p": 3, "w": 2, "l": 1}, {"p": 5, "w": 8, "l": 5}])
    record = {1: (8, 1500), 2: (7, 1450), 3: (2, 1200), 4: (9, 1600), 5: (5, 1380), 6: (9, 1550),
              7: (10, 1700), 8: (5, 1410), 9: (11, 1650), 10: (10, 1620), 11: (9, 1500), 12: (6, 1300)}
    for r in data.rosters:
        w, pts = record[r["roster_id"]]
        r["settings"] = {"wins": w, "losses": 14 - w, "fpts": pts}
    places = bracket_places(data)
    assert places[7] == 1 and places[9] == 2 and places[10] == 3 and places[4] == 4 and places[11] == 5 and places[6] == 6
    # outside the playoffs: 1 (8-6), 2 (7-7), 12 (6-8), 8 (5-9, 1,410), 5 (5-9, 1,380), 3 (2-12, won the consolation final)
    assert [rid for rid, _ in sorted(((r, p) for r, p in places.items() if p > 6), key=lambda x: x[1])] == [1, 2, 12, 8, 5, 3]


def test_incomplete_brackets_give_no_places():
    assert bracket_places(_season(0, WINNERS[:1], [])) == {}


# ---- history figures on hand-built games ------------------------------------------------------

from ffapp.config import Rivals  # noqa: E402
from ffapp.managers import (  # noqa: E402
    Game, all_play, form, head_to_head, league_games, luck, nemesis, records, rivalry_record, roster_bench_points, season_points,
)


def _games(rows):
    """rows: (season, week, a, b, pa, pb[, playoff]) -> both sides; roster ids equal the user number."""
    out = []
    for row in rows:
        season, week, a, b, pa, pb = row[:6]
        playoff = len(row) > 6 and row[6]
        out.append(Game(season, week, playoff, f"u{a}", f"u{b}", a, b, pa, pb))
        out.append(Game(season, week, playoff, f"u{b}", f"u{a}", b, a, pb, pa))
    return out


GAMES = _games([
    ("2024", 1, 1, 2, 120.0, 100.0), ("2024", 1, 3, 4, 90.0, 95.0),
    ("2024", 2, 1, 3, 80.0, 81.0), ("2024", 2, 2, 4, 110.0, 70.0),
    ("2024", 3, 1, 4, 150.0, 60.0), ("2024", 3, 2, 3, 99.0, 99.0),
    ("2024", 15, 1, 2, 130.0, 125.0, True),
])


def test_head_to_head_counts_regular_and_playoff_games():
    h = head_to_head(GAMES, "u1")
    assert h["u2"]["wins"] == 2 and h["u2"]["playoff_wins"] == 1 and h["u2"]["pf"] == 250.0 and h["u2"]["pa"] == 225.0
    assert h["u2"]["last"] == {"season": "2024", "week": 15, "result": "W", "points": 130.0, "opp_points": 125.0}
    assert h["u3"]["losses"] == 1


def test_form_is_the_last_five_of_the_season_oldest_first():
    assert form(GAMES, "u1", "2024") == ["W", "L", "W", "W"]
    assert form(GAMES, "u1", "2025") == []


def test_records_rank_against_every_game_in_league_history():
    rec = records(GAMES, season_points(GAMES))
    assert rec["u1"]["high_score"]["value"] == 150.0 and rec["u1"]["high_score"]["rank"] == 1
    assert rec["u1"]["biggest_win"]["value"] == 90.0 and rec["u1"]["biggest_win"]["rank"] == 1
    assert rec["u1"]["closest_loss"]["value"] == 1.0 and rec["u1"]["closest_loss"]["rank"] == 1   # smallest margin ranks first
    assert rec["u4"]["low_score"]["value"] == 60.0 and rec["u4"]["low_score"]["rank"] == 1         # lowest ranks first
    assert rec["u1"]["win_streak"]["value"] == 2 and rec["u1"]["win_streak"]["from"] == 3   # W, L, then W in weeks 3 and 15


def test_ties_share_the_better_rank():
    three_way = _games([("2024", 1, 1, 2, 140.0, 10.0), ("2024", 1, 3, 4, 140.0, 20.0), ("2024", 1, 5, 6, 140.0, 30.0)])
    rec = records(three_way, season_points(three_way))
    assert [rec[u]["high_score"]["rank"] for u in ("u1", "u3", "u5")] == [1, 1, 1]
    assert rec["u6"]["high_score"]["rank"] == 4


def test_all_play_and_luck():
    ap = all_play(GAMES)
    assert ap["u1"] == {"wins": 7, "losses": 2, "ties": 0}   # weeks 1-3: 3-0, 1-2, 3-0; the playoff week is left out
    lk = luck(GAMES, {"u1": 113.46})
    assert lk["u1"]["bench_points"] == 113.46
    # u1 won 2 of 3 regular games against an all-play pace of 7/9 * 3 = 2.33
    assert lk["u1"]["wins_above_pace"] == -0.33


def test_bench_points_example():
    assert roster_bench_points({"ppts": 1610, "ppts_decimal": 46, "fpts": 1497, "fpts_decimal": 0}) == 113.46


def test_nemesis_needs_five_games_and_breaks_ties_by_deficit():
    h = {"a": {"wins": 1, "losses": 4, "ties": 0, "games": 5, "pf": 500.0, "pa": 520.0},
         "b": {"wins": 1, "losses": 4, "ties": 0, "games": 5, "pf": 480.0, "pa": 550.0},
         "c": {"wins": 0, "losses": 4, "ties": 0, "games": 4, "pf": 300.0, "pa": 400.0}}
    assert nemesis(h) == "b"                 # the same win share: the larger points deficit
    assert nemesis({"c": h["c"]}) is None    # winless over 4 games is not yet a nemesis (4.5.7.1)


def test_head_to_head_mirrors(seeded_store):
    """Every pair's record equals its opposite with wins and losses, and points for and against, swapped."""
    for games in (GAMES, league_games(seeded_store, "dynasty")):
        users = sorted({g.user for g in games})
        tables = {u: head_to_head(games, u) for u in users}
        pairs = 0
        for u in users:
            for opp, r in tables[u].items():
                o = tables[opp][u]
                assert (r["wins"], r["losses"], r["ties"], r["games"]) == (o["losses"], o["wins"], o["ties"], o["games"]), (u, opp)
                assert (r["playoff_wins"], r["playoff_losses"]) == (o["playoff_losses"], o["playoff_wins"]), (u, opp)
                assert r["pf"] == pytest.approx(o["pa"], abs=0.01) and r["pa"] == pytest.approx(o["pf"], abs=0.01), (u, opp)
                pairs += 1
        assert pairs


def test_league_wins_equal_losses(seeded_store):
    """Over a league's games, wins equal losses and points for equal points against."""
    for games in (GAMES, league_games(seeded_store, "dynasty")):
        tables = [head_to_head(games, u) for u in sorted({g.user for g in games})]
        rows = [r for t in tables for r in t.values()]
        assert sum(r["wins"] for r in rows) == sum(r["losses"] for r in rows) > 0
        assert sum(r["pf"] for r in rows) == pytest.approx(sum(r["pa"] for r in rows), abs=0.01)


def test_rivalry_week_record_follows_the_roster():
    rivals = Rivals(pairs=((1, 2),), rivalry_week={"2024": 1, "2025": None})
    games = GAMES + _games([("2025", 1, 1, 2, 50.0, 60.0)])
    assert rivalry_record(games, rivals, "u1") == {"wins": 1, "losses": 0, "ties": 0, "seasons": ["2024"]}


def test_rivals_naming_a_missing_roster_are_rejected(seeded_store):
    import pytest

    from ffapp.managers import config_rival, managers_for_league

    manager = next(m for m in managers_for_league(seeded_store, "dynasty").values() if m.current)
    with pytest.raises(ValueError, match="roster 99 does not exist"):
        config_rival(seeded_store, "dynasty", Rivals(pairs=((1, 99),)), manager)


# ---- move windows ---------------------------------------------------------------------------

from ffapp.managers import players_block, windows  # noqa: E402

TIMELINE = [("2024", w) for w in range(1, 15)] + [("2025", w) for w in range(1, 15)]


def _held(weeks_on):
    return {wk: ({"p1"} if wk in weeks_on else {"other"}) for wk in TIMELINE}


def test_dropped_twice_gives_two_departed_windows_and_one_added():
    on = {("2024", w) for w in (1, 2)} | {("2024", w) for w in range(7, 12)}   # dropped in week 3, back in week 7, dropped in week 12
    war = {("2024", w, "p1"): 0.1 for w in range(1, 15)}
    ws = [w for w in windows(TIMELINE, _held(on), war, carry_over=False) if w.player == "p1"]
    kinds = [(w.kind, w.start, w.end, w.returned) for w in ws]
    assert kinds == [("added", ("2024", 1), ("2024", 2), False), ("departed", ("2024", 3), ("2024", 6), True),
                     ("added", ("2024", 7), ("2024", 11), False), ("departed", ("2024", 12), ("2024", 14), False)]
    assert [w.war for w in ws] == [0.2, 0.4, 0.5, 0.3]


def test_redraft_windows_end_with_the_season():
    on = {("2024", w) for w in range(1, 15)}
    ws = [w for w in windows(TIMELINE, _held(on), {}, carry_over=False) if w.player == "p1"]
    assert [(w.kind, w.end) for w in ws] == [("added", ("2024", 14))]   # no departed window into 2025


def test_dynasty_windows_carry_over():
    on = {("2024", w) for w in range(10, 15)} | {("2025", w) for w in range(1, 4)}
    war = {("2025", 8, "p1"): 1.5}
    ws = [w for w in windows(TIMELINE, _held(on), war, carry_over=True) if w.player == "p1"]
    assert [(w.kind, w.start, w.end) for w in ws] == [("added", ("2024", 10), ("2025", 3)), ("departed", ("2025", 4), ("2025", 14))]
    block = players_block(ws, {"p1": "Pat One"})
    assert block["got_away"] == {"player_id": "p1", "name": "Pat One", "war": 1.5, "from": ["2025", 4], "returned": False}
    assert block["most_seasons"]["seasons"] == 2


def test_faab_by_season_reads_budget_and_used(seeded_store):
    from ffapp.managers import faab_by_season, managers_for_league

    manager = next(iter(managers_for_league(seeded_store, "dynasty").values()))
    faab = faab_by_season(seeded_store, "dynasty", manager.user_id)
    assert faab and all(0 <= v["spent"] <= v["budget"] * 1.5 and v["budget"] > 0 for v in faab.values())


def test_redraft_got_away_counts_only_the_latest_season():
    from ffapp.managers import Window
    old = Window("p1", "departed", ("2025", 3), ("2025", 14), [("2025", w) for w in range(3, 15)], war=4.0)
    now = Window("p2", "departed", ("2026", 5), ("2026", 10), [("2026", w) for w in range(5, 11)], war=0.8)
    assert players_block([old, now], {"p1": "Old Star", "p2": "New Guy"})["got_away"]["name"] == "Old Star", "dynasty: the whole history"
    assert players_block([old, now], {"p1": "Old Star", "p2": "New Guy"}, got_away_season="2026")["got_away"]["name"] == "New Guy", "redraft: this season only"


# -- the club page's league comparisons (manager-history 4.5.14 and 4.5.15) ------------------------------------------

from ffapp.manager_report import best_lineup, lineup_comparison, measures_of, rank_among, set_report  # noqa: E402

SLOTS = ["QB", "RB", "RB", "WR", "TE", "FLEX", "DEF"]
REPLACEMENT = {"QB": 17.0, "RB": 8.0, "WR": 9.0, "TE": 6.0, "DEF": 7.0}


def _p(pid, pos, ppg, games=10, **marks):
    return {"id": pid, "name": pid.upper(), "position": pos, "ppg": ppg, "games": games, "reserve": False, "taxi": False, **marks}


def _row(rows, pos):
    return next(r for r in rows if r["pos"] == pos)


def test_lineup_comparison():
    """4.5.14: slots filled by points per game, flex last; a position's value is the sum above replacement."""
    players = [_p("q1", "QB", 20.0), _p("r1", "RB", 18.0), _p("r2", "RB", 15.0), _p("r3", "RB", 12.0), _p("w1", "WR", 11.0), _p("w2", "WR", 10.0),
               _p("t1", "TE", 9.0), _p("d1", "DEF", 8.5)]
    rows = best_lineup(SLOTS, players, REPLACEMENT)
    assert [r["pos"] for r in rows] == ["QB", "RB", "WR", "TE", "FLEX", "DEF"]
    assert _row(rows, "RB")["value"] == pytest.approx(17.0) and [p["player_id"] for p in _row(rows, "RB")["players"]] == ["r1", "r2"]
    assert _row(rows, "FLEX")["value"] == pytest.approx(4.0) and [p["player_id"] for p in _row(rows, "FLEX")["players"]] == ["r3"], "12.0 - 8.0 beats the second WR's 10.0 - 9.0"
    assert _row(rows, "QB")["value"] == pytest.approx(3.0) and _row(rows, "DEF")["value"] == pytest.approx(1.5)
    assert _row(rows, "WR")["players"][0]["ppg"] == 11.0


def test_lineup_eligibility():
    """4.5.14.1: injured reserve, the taxi squad and Players with fewer than 3 games fill no slot."""
    players = [_p("q1", "QB", 25.0, reserve=True), _p("q2", "QB", 30.0, games=2), _p("q3", "QB", 28.0, taxi=True), _p("q4", "QB", 18.0, games=3),
               _p("r1", "RB", 10.0), _p("w1", "WR", 10.0)]
    rows = best_lineup(SLOTS, players, REPLACEMENT)
    assert [p["player_id"] for p in _row(rows, "QB")["players"]] == ["q4"] and _row(rows, "QB")["value"] == pytest.approx(1.0)
    te = _row(rows, "TE")
    assert te["players"] == [] and te["value"] is None, "nobody eligible: no Player and no value"
    assert _row(rows, "RB")["value"] == pytest.approx(2.0), "one of the two slots filled"
    assert _row(rows, "FLEX")["value"] is None


def test_lineup_average_and_rank():
    """4.5.14.2: the mean over the rosters with a value, and the rank among them, 1 for the highest."""
    teams = [{"roster_id": i, "players": [_p(f"q{i}", "QB", 17.0 + i)] + ([_p(f"t{i}", "TE", 6.0 + i)] if i != 12 else [])} for i in range(1, 13)]
    out = lineup_comparison(SLOTS, teams, REPLACEMENT)
    qb = {rid: _row(rows, "QB") for rid, rows in out.items()}
    assert sorted(r["rank"] for r in qb.values()) == list(range(1, 13)) and qb[12]["rank"] == 1 and qb[1]["rank"] == 12
    assert all(r["average"] == pytest.approx(6.5) and r["of"] == 12 for r in qb.values())
    te = {rid: _row(rows, "TE") for rid, rows in out.items()}
    assert te[12]["value"] is None and te[12]["rank"] is None and te[11]["rank"] == 1 and te[11]["of"] == 11
    assert te[1]["average"] == pytest.approx(6.0), "the mean of the eleven with a tight end"


def _manager(uid, wins, losses, ap=(60, 40), playoffs=("2023",), finished=("2023", "2024"), best=5.0, overpaid=10, pace=0.0, elo=1000, po=(1, 1), current=True):
    games = wins + losses
    return {"user_id": uid, "current": current, "all_time": {"wins": wins, "losses": losses, "ties": 0, "win_rate": round(wins / games, 4) if games else None},
            "players": {"best": {"name": "Best", "player_id": "b", "war": best} if best is not None else None},
            "faab": {"2025": {"overpaid": overpaid}}, "rating": {"mu": elo} if elo is not None else None,
            "playoff_record": {"wins": po[0], "losses": po[1], "ties": 0, "win_rate": round(po[0] / sum(po), 4) if sum(po) else None},
            "history": {"finishes": [{"season": s, "place": 1, "final": True} for s in finished] + [{"season": "2025", "place": 3, "final": False}],
                        "honours": {"playoffs": list(playoffs)}, "luck": {"all_play": {"wins": ap[0], "losses": ap[1], "ties": 0}, "wins_above_pace": pace}}}


def test_report_card_measures():
    """4.5.15: the nine values come from the Manager's own figures and the trade rankings."""
    m = _manager("a", 40, 29, ap=(461, 298), playoffs=("2023", "2024"), best=7.55, overpaid=24, pace=-1.91, elo=1338.4, po=(4, 2))
    got = measures_of(m, "2025", 8.43)
    assert got["win_rate"]["value"] == pytest.approx(0.5797, abs=1e-4) and got["all_play"]["value"] == pytest.approx(0.6074, abs=1e-4)
    assert got["best_player"]["value"] == 7.55 and got["faab_overpaid"]["value"] == 24 and got["wins_above_pace"]["value"] == -1.91
    assert got["playoffs"] == {"value": 1.0, "made": 2, "seasons": 2} and got["trade_net"]["value"] == 8.43 and got["elo"]["value"] == 1338
    assert got["playoff_wins"]["value"] == pytest.approx(0.6667, abs=1e-4) and (got["playoff_wins"]["wins"], got["playoff_wins"]["losses"]) == (4, 2)
    body = {"season": "2025", "managers": [m, _manager("gone", 1, 9, current=False)]}
    set_report(body, {"rankings": [{"uid": "a", "trades": 3, "net_initial": 8.43}]})
    assert [r["key"] for r in body["managers"][0]["report"]] == ["win_rate", "best_player", "faab_overpaid", "all_play", "wins_above_pace", "playoffs", "trade_net", "elo", "playoff_wins"]
    assert "report" not in body["managers"][1], "a former Manager has no report card"


def test_report_card_ranks_and_ties():
    """4.5.15.1: 1 for the best, equal values share the rank and are marked tied; less FAAB overpaid is better."""
    ms = [_manager("a", 9, 1, playoffs=("2023", "2024"), overpaid=50), _manager("b", 8, 2, overpaid=5), _manager("c", 7, 3, overpaid=20), _manager("d", 6, 4, overpaid=20),
          _manager("e", 5, 5, playoffs=(), overpaid=90)]
    body = {"season": "2025", "managers": ms}
    set_report(body, None)
    card = lambda uid, key: next(r for r in next(m for m in ms if m["user_id"] == uid)["report"] if r["key"] == key)   # noqa: E731
    assert [card(u, "win_rate")["rank"] for u in "abcde"] == [1, 2, 3, 4, 5] and card("a", "win_rate")["of"] == 5 and not card("a", "win_rate")["tied"]
    assert [card(u, "playoffs")["rank"] for u in "abcde"] == [1, 2, 2, 2, 5], "three at 1 of 2 share rank 2; the next is 5th"
    assert [card(u, "playoffs")["tied"] for u in "abcde"] == [False, True, True, True, False]
    assert [card(u, "faab_overpaid")["rank"] for u in "abcde"] == [4, 1, 2, 2, 5] and card("c", "faab_overpaid")["tied"]
    assert sorted(v["value"] for v in card("a", "win_rate")["values"]) == [0.5, 0.6, 0.7, 0.8, 0.9] and {v["user_id"] for v in card("a", "win_rate")["values"]} == set("abcde")
    assert rank_among({"x": 1.0, "y": None, "z": 1.0}) == {"x": {"rank": 1, "of": 2, "tied": True}, "z": {"rank": 1, "of": 2, "tied": True}}


def test_report_card_without_a_value():
    """4.5.15.2: no trade, no playoff game, no finished season or no rating: no value, no rank, and out of the count."""
    ms = [_manager(f"u{i}", 10 - i, i + 1) for i in range(12)]
    ms[0] = _manager("u0", 10, 1, po=(0, 0), finished=(), playoffs=(), elo=None)
    body = {"season": "2025", "managers": ms}
    set_report(body, {"rankings": [{"uid": f"u{i}", "trades": 2, "net_initial": float(i)} for i in range(3, 12)] + [{"uid": "u1", "trades": 0, "net_initial": 0.0}]})
    card = lambda i, key: next(r for r in ms[i]["report"] if r["key"] == key)   # noqa: E731
    for i in (0, 1, 2):
        assert card(i, "trade_net")["value"] is None and card(i, "trade_net")["rank"] is None and card(i, "trade_net")["of"] == 9
    assert sorted(card(i, "trade_net")["rank"] for i in range(3, 12)) == list(range(1, 10)) and len(card(5, "trade_net")["values"]) == 9
    for key in ("playoff_wins", "playoffs", "elo"):
        assert card(0, key)["value"] is None and card(0, key)["rank"] is None and card(1, key)["of"] == 11, key



# -- the Players who scored most against a Manager (manager-history 4.5.16, 4.5.16.1) ---------------------------------

from ffapp.manager_report import scored_most_against  # noqa: E402
from ffapp.player_journey import against_of  # noqa: E402


def _starts(opp, points, results, season="2024", first_week=1):
    return [{"s": season, "w": first_week + i, "pts": pts, "for": "me", "res": res} for i, (pts, res) in enumerate(zip(points, results))]


def _profile(pid, name, record, ppg, position="WR"):
    return {"id": pid, "name": name, "position": position, "against": against_of(record, ppg)}


def test_scored_most_against():
    """4.5.16: eight starts for 128.7 points, the Manager 3-5; the row agrees with the Player's own file; fewer than ten."""
    eight = _starts("M", [20.1, 15.5, 9.9, 22.0, 18.2, 11.0, 14.0, 18.0], "LLLWWWWW")     # his team won 5: the Manager won 3
    files = {"p1": _profile("p1", "Ace Able", {"M": eight, "N": _starts("N", [30.0], "W")}, {"2024": 15.0})}
    for i in range(2, 7):
        files[f"p{i}"] = _profile(f"p{i}", f"Player {i}", {"M": _starts("M", [10.0 * i], "W")}, {"2024": 12.0}, "RB")
    out = scored_most_against(files)
    row = out["M"][0]
    assert (row["player_id"], row["name"], row["position"], row["starts"], row["points"], row["won"], row["lost"], row["tied"]) == ("p1", "Ace Able", "WR", 8, 128.7, 3, 5, 0)
    assert row["top"] == {"points": 22.0, "week": 4, "season": "2024"}
    mine = next(r for r in files["p1"]["against"] if r["m"] == "M")
    assert row["usual"] == mine["usual"] == round((128.7 - 8 * 15.0) / 8, 1), "the same mean difference as his own file"
    assert row["starts"] == len(mine["games"]) and row["points"] == round(sum(g["pts"] for g in mine["games"]), 1)
    assert len(out["M"]) == 6, "six Players only: six rows"
    assert [r["player_id"] for r in out["N"]] == ["p1"]
    many = {f"q{i}": _profile(f"q{i}", f"Q {i:02d}", {"M": _starts("M", [float(i)], "L")}, {"2024": 5.0}) for i in range(1, 15)}
    assert len(scored_most_against(many)["M"]) == 10 and scored_most_against(many)["M"][0]["points"] == 14.0


def test_scored_most_against_order():
    """4.5.16.1: points, then fewer starts, then name."""
    files = {
        "a": _profile("a", "Zed Six", {"M": _starts("M", [16.1, 16.0, 16.0, 16.0, 16.0, 16.0], "WWWWWW")}, {"2024": 10.0}),
        "b": _profile("b", "Yan Five", {"M": _starts("M", [20.1, 19.0, 19.0, 19.0, 19.0], "WWWWW")}, {"2024": 10.0}),
        "c": _profile("c", "Abe Five", {"M": _starts("M", [20.1, 19.0, 19.0, 19.0, 19.0], "LLLLL")}, {"2024": 10.0}),
        "d": _profile("d", "Top Dog", {"M": _starts("M", [50.0, 50.0], "WW")}, {"2024": 10.0}),
    }
    rows = scored_most_against(files)["M"]
    assert [r["points"] for r in rows] == [100.0, 96.1, 96.1, 96.1]
    assert [r["name"] for r in rows] == ["Top Dog", "Abe Five", "Yan Five", "Zed Six"], "5 starts before 6; then by name"
