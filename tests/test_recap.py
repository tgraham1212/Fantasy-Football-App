"""The weekly recap (weekly-recap 2.13): findings, scores, stories, awards, tags, record band, movement
and the recap files. Week dicts are hand-built in the shape of site/data/<league>/games/week_NN.json."""

from __future__ import annotations

import json

import pytest

from ffapp import recap

USERS = {1: "u1", 2: "u2", 3: "u3", 4: "u4"}
NAMES = {"u1": "Alpha", "u2": "Bravo", "u3": "Charlie", "u4": "Delta"}


def row(pid, points, *, pos="RB", projected=10.0, wpa=None, name=None):
    return {"player_id": pid, "name": name or f"Player {pid}", "position": pos, "points": points,
            "projected": projected, "wpa": wpa, "slot": pos, "status": "final"}


def team(rid, actual, *, win_prob=0.5, lc=None, lineup=None):
    return {"roster_id": rid, "display_name": NAMES[USERS[rid]], "actual": actual, "win_prob": win_prob,
            "lineup_choices": lc, "lineup": lineup or []}


def game(a, b, *, key=None, bracket="regular", place=None):
    return {"key": key or f"{a['roster_id']}-{b['roster_id']}", "state": "final", "bracket": bracket, "place": place, "teams": [a, b]}


def week(n, games, *, playoffs=False, kind="final"):
    return {"week": n, "label": f"Week {n}", "kind": kind, "playoffs": playoffs, "games": games}


def simple_week(n, s1, s2, s3, s4, **kw):
    """u1 v u2 and u3 v u4 with the given scores."""
    return week(n, [game(team(1, s1), team(2, s2)), game(team(3, s3), team(4, s4))], **kw)


def kinds(found, kind):
    return [f for f in found if f["kind"] == kind]


# ---- findings ------------------------------------------------------------------------------------

def test_findings_carry_kind_names_values_and_score():
    w = week(11, [game(team(1, 81.2, win_prob=0.6), team(2, 87.1, win_prob=0.4))])
    [f] = recap.upset_findings(w, USERS)
    assert set(f) == {"kind", "users", "players", "values", "score"}
    assert f["kind"] == "upset" and f["users"] == ["u2", "u1"]
    assert f["values"] == {"points": 87.1, "opp_points": 81.2, "win_prob": 0.4}
    assert f["score"] == pytest.approx(0.20, abs=0.01)


def test_upset_finding():
    w = week(11, [game(team(1, 86.0, win_prob=0.47), team(2, 80.0, win_prob=0.53)),
                  game(team(3, 100.0, win_prob=0.7), team(4, 90.0, win_prob=0.3))])
    found = recap.upset_findings(w, USERS)
    assert [f["users"][0] for f in found] == ["u1"]           # the favourite winning is no upset
    assert found[0]["score"] == pytest.approx(0.06, abs=0.01)


def test_close_game_finding():
    w = week(3, [game(team(1, 100.9), team(2, 101.4)), game(team(3, 120.0), team(4, 110.0))])
    [f] = recap.close_game_findings(w, USERS)
    assert f["users"] == ["u2", "u1"] and f["values"]["margin"] == 0.5
    assert f["score"] == pytest.approx(0.90, abs=0.01)


def test_lineup_choices_finding():
    w = week(11, [game(team(1, 131.6, lc=-18.8), team(2, 107.8, lc=9.9))])
    [f] = recap.lineup_findings(w, USERS)                     # 9.9 is under the 10-point floor
    assert f["users"] == ["u1"] and f["values"]["points"] == -18.8 and f["values"]["result"] == "W"
    assert f["score"] == pytest.approx(0.31, abs=0.01)


def test_forecast_move_finding():
    forecasts = {5: {"u1": 0.11}, 9: {"u1": 0.40}, 10: {"u1": 0.56}, 11: {"u1": 0.84}}
    [f] = recap.forecast_findings(11, forecasts)
    assert f["kind"] == "forecast_move"
    assert f["values"] == {"before": 0.56, "after": 0.84, "change": 0.28, "extreme": 0.11, "extreme_week": 5}
    assert f["score"] == pytest.approx(0.56, abs=0.01)
    assert recap.forecast_findings(11, {10: {"u1": 0.50}, 11: {"u1": 0.55}}) == []   # under 10 points


def test_forecast_moves_stay_out_of_playoff_weeks():
    weeks = {15: simple_week(15, 100, 90, 80, 70, playoffs=True)}
    found = recap.week_findings(15, weeks, {14: {"u1": 0.2}, 15: {"u1": 0.9}}, USERS)
    assert not kinds(found, "forecast_move")


def test_clinched_and_out_findings():
    forecasts = {9: {"u1": 0.95, "u2": 0.02}, 10: {"u1": 0.99, "u2": 0.01}, 11: {"u1": 1.0, "u2": 0.0}, 12: {"u1": 1.0, "u2": 0.0}}
    found = recap.forecast_findings(11, forecasts)
    assert {(f["kind"], f["users"][0]) for f in found} == {("clinched", "u1"), ("out", "u2")}
    assert all(f["score"] == 0.3 for f in found)
    assert recap.forecast_findings(12, forecasts) == []        # only the first week


def test_streak_finding():
    weeks = {w: simple_week(w, 100, 90, 80, 85) for w in range(8, 12)}   # u1 and u4 win every week
    found = recap.streak_findings(11, weeks, USERS)
    by_user = {f["users"][0]: f for f in found}
    assert by_user["u1"]["values"] == {"result": "W", "length": 4}
    assert by_user["u1"]["score"] == pytest.approx(0.20, abs=0.01)
    assert by_user["u2"]["values"] == {"result": "L", "length": 4}
    weeks[11] = simple_week(11, 80, 90, 80, 85)                          # u1 loses week 11
    assert "u1" not in {f["users"][0] for f in recap.streak_findings(11, weeks, USERS)}


def test_champion_finding():
    w = week(17, [game(team(1, 120.0), team(2, 110.0), bracket="winners", place=1),
                  game(team(3, 130.0), team(4, 90.0), bracket="winners", place=3)], playoffs=True)
    weeks = {17: w}
    found = recap.week_findings(17, weeks, {}, USERS)
    champs = kinds(found, "champion")
    assert [f["users"][0] for f in champs] == ["u1"] and champs[0]["score"] == 1.0
    lead, _ = recap.pick_stories(found, NAMES)
    assert lead["user"] == "u1" and lead["kind"] == "champion"


@pytest.mark.parametrize("toilet_bowl", [False, True], ids=["consolation", "toilet-bowl"])
def test_champion_finding_from_an_exported_final_week(seeded_store, dynasty_config, toilet_bowl):
    """2.13.1.7 on a real export: the week 17 file written once the final is scored (not a hand-built week)
    still marks the final with place 1, so its recap names the champion."""
    from tests.test_games_export import finished_playoffs

    payload, winners, _ = finished_playoffs(seeded_store, dynasty_config, toilet_bowl=toilet_bowl)
    users = {rid: f"u{rid}" for rid in range(1, 13)}
    found = recap.week_findings(17, payload["weeks"], {}, users)
    champs = kinds(found, "champion")
    assert [f["users"] for f in champs] == [[users[winners[5]], users[winners[0]]]], "the 6 seed beat the 1 seed in the fixture"


# ---- stories -------------------------------------------------------------------------------------

def test_stories_grouped_by_manager():
    f = recap.finding
    found = [f("forecast_move", ["u2"], {}, 0.56), f("upset", ["u2", "u1"], {}, 0.20),
             f("lineup_choices", ["u3"], {}, 0.40), f("streak", ["u4"], {}, 0.30), f("streak", ["u1"], {}, 0.30)]
    lead, stories = recap.pick_stories(found, NAMES)
    assert lead["user"] == "u2" and lead["kind"] == "forecast_move"
    assert [x["kind"] for x in lead["findings"]] == ["forecast_move", "upset"]
    assert lead["score"] == pytest.approx(0.66)
    assert [s["user"] for s in stories] == ["u3", "u1"]      # u1 and u4 tie at 0.30: Alpha before Delta
    assert "u2" not in {s["user"] for s in stories}
    lead, stories = recap.pick_stories([f("streak", ["u1"], {}, 0.3), f("close_game", ["u2", "u3"], {}, 0.04)], NAMES)
    assert lead["user"] == "u1" and stories == []           # under the 0.05 floor alone: no story
    assert recap.pick_stories([], NAMES) == (None, [])


# ---- awards --------------------------------------------------------------------------------------

def awards_week(n, *, wpa=True, top=131.6):
    return week(n, [
        game(team(1, top, lc=12.2, lineup=[row("p1", 37.9, pos="QB", projected=20.9, wpa=0.05 if wpa else None, name="Dak Prescott")]),
             team(2, 107.8, lc=-4.0, lineup=[row("p2", 4.7, projected=13.4, wpa=-0.12 if wpa else None, name="Jonathan Taylor")])),
        game(team(3, 87.1, lc=1.0, lineup=[row("p3", 20.0)]), team(4, 81.2, lc=3.0, lineup=[row("p4", 15.0)])),
    ])


def test_six_awards():
    out = recap.awards(11, {11: awards_week(11)}, {}, "2026", USERS)
    by = {a["kind"]: a for a in out}
    assert [a["kind"] for a in out] == list(recap.AWARD_ORDER)
    assert (by["top_score"]["user"], by["top_score"]["value"], by["top_score"]["margin"]) == ("u1", 131.6, 23.8)
    assert (by["low_score"]["user"], by["low_score"]["value"]) == ("u4", 81.2)
    assert by["best_player"]["player"]["name"] == "Dak Prescott" and by["best_player"]["projected"] == 20.9
    assert (by["best_lineup"]["user"], by["best_lineup"]["value"], by["best_lineup"]["result"]) == ("u1", 12.2, "W")
    assert by["costliest_player"]["player"]["name"] == "Jonathan Taylor" and by["costliest_player"]["value"] == -0.12
    assert (by["closest_game"]["user"], by["closest_game"]["opp"], by["closest_game"]["value"]) == ("u3", "u4", 5.9)


def test_costliest_player_needs_wpa():
    out = recap.awards(11, {11: awards_week(11, wpa=False)}, {}, "2026", USERS)
    assert len(out) == 5 and "costliest_player" not in {a["kind"] for a in out}


def test_league_record_tag():
    records = {"weekly": {"low_team": [{"season": "2026", "week": 11, "user": "u4", "value": 81.2},
                                       {"season": "2022", "week": 3, "user": "u2", "value": 82.0}],
                          "high_team": [{"season": "2026", "week": 12, "user": "u1", "value": 140.0},   # later: not yet set
                                        {"season": "2023", "week": 1, "user": "u3", "value": 135.0}]}}
    by = {a["kind"]: a for a in recap.awards(11, {11: awards_week(11)}, records, "2026", USERS)}
    assert by["low_score"]["tag"] == "league_record"
    assert by["top_score"]["tag"] is None                    # 2023's 135.0 still stood after week 11


def test_season_best_tag():
    weeks = {w: awards_week(w, top=120.0 + w) for w in range(1, 5)} | {5: awards_week(5, top=175.4)}
    by = {a["kind"]: a for a in recap.awards(5, weeks, {"weekly": {"high_team": [{"season": "2022", "week": 1, "user": "u2", "value": 190.0}]}}, "2026", USERS)}
    assert by["top_score"]["tag"] == "season_best"
    early = {a["kind"]: a for a in recap.awards(3, weeks, {}, "2026", USERS)}
    assert early["top_score"]["tag"] is None                 # week 3 beats weeks 1 and 2, too few to count


# ---- record band and movement --------------------------------------------------------------------

def test_records_held_this_season():
    records = {"weekly": {
        "low_team": [{"season": "2026", "week": 11, "user": "u4", "value": 38.7, "opp": "u1"}],
        "high_team": [{"season": "2026", "week": 3, "user": "u1", "value": 182.1}],
        "closest": [{"season": "2023", "week": 4, "user": "u2", "value": 0.12}],
        "low_win": [{"season": "2026", "week": 12, "user": "u2", "value": 60.0}, {"season": "2026", "week": 6, "user": "u3", "value": 66.6}],
    }}
    held = {h["kind"]: h for h in recap.records_held(11, records, "2026")}
    assert set(held) == {"low_team", "high_team", "low_win"}
    assert held["low_team"]["new"] and not held["high_team"]["new"]
    assert held["low_win"]["value"] == 66.6 and held["low_win"]["week"] == 6   # week 12's entry is later


def test_season_best_player_games():
    w8 = week(8, [game(team(1, 100, lineup=[row("qb", 41.5, pos="QB", name="Joe Burrow")]), team(2, 90, lineup=[row("te", 20.0, pos="TE")]))])
    w9 = week(9, [game(team(1, 100, lineup=[row("qb2", 30.0, pos="QB")]), team(2, 90, lineup=[row("wr", 45.0, pos="WR")]))])
    weeks = {8: w8, 9: w9}
    at8 = {b["position"]: b for b in recap.season_best_players(8, weeks, USERS)}
    assert at8["QB"]["player"]["name"] == "Joe Burrow" and at8["QB"]["new"] and at8["QB"]["user"] == "u1"
    at9 = {b["position"]: b for b in recap.season_best_players(9, weeks, USERS)}
    assert at9["QB"]["week"] == 8 and not at9["QB"]["new"]
    assert at9["ALL"]["value"] == 45.0 and at9["ALL"]["new"]
    assert list(at9) == ["ALL", "QB", "WR", "TE"]


def test_forecast_movement():
    forecasts = {10: {u: 0.5 for u in NAMES}, 11: {"u1": 0.84, "u2": 0.44, "u3": 0.5, "u4": 0.1}}
    moves = recap.movement(11, simple_week(11, 1, 2, 3, 4), forecasts)
    assert len(moves) == 4 and moves[0] == {"user": "u1", "before": 0.5, "after": 0.84}
    assert recap.movement(15, simple_week(15, 1, 2, 3, 4, playoffs=True), forecasts) is None


# ---- files ---------------------------------------------------------------------------------------

def test_every_finished_week_has_a_recap():
    weeks = {w: simple_week(w, 100 + w, 90, 80, 85) for w in range(1, 12)}
    weeks[12] = simple_week(12, 0, 0, 0, 0, kind="live")
    weeks[13] = simple_week(13, 0, 0, 0, 0, kind="upcoming")
    out = recap.season_recaps(weeks, {}, {}, USERS, NAMES, "dynasty", "2026")
    assert sorted(out["files"]) == list(range(1, 12))
    assert out["index"]["latest"] == 11 and out["index"]["weeks"][-1]["file"] == "week_11.json"


def test_rebuild_gives_the_same_recap():
    weeks = {w: simple_week(w, 100 + w, 90, 80, 85) for w in range(1, 5)}
    a = recap.season_recaps(weeks, {}, {}, USERS, NAMES, "dynasty", "2026")["files"]
    b = recap.season_recaps(weeks, {}, {}, USERS, NAMES, "dynasty", "2026")["files"]
    strip = lambda files: json.dumps({w: {k: v for k, v in r.items() if k != "generated_at"} for w, r in files.items()}, sort_keys=True)  # noqa: E731
    assert strip(a) == strip(b)


def test_season_table():
    weeks = {1: simple_week(1, 100, 90, 80, 85), 2: simple_week(2, 70, 95, 110, 60), 3: simple_week(3, 0, 0, 0, 0, kind="live")}
    table = recap.season_table(3, weeks, USERS)
    by = {r["user"]: r for r in table}
    assert len(table) == 4 and all(len(r["weeks"]) == 2 for r in table)        # the live week is left out
    assert by["u1"]["weeks"][0] == {"week": 1, "points": 100, "rank": 1, "result": "W"}
    assert by["u1"]["weeks"][1] == {"week": 2, "points": 70, "rank": 3, "result": "L"}
    assert by["u4"]["record"] == {"w": 1, "l": 1, "t": 0} and by["u4"]["points_for"] == 145
    assert [r["user"] for r in table] == ["u3", "u2", "u1", "u4"]              # 1-1 each, so by points for


def test_player_record_awards():
    def wk(n, qb_pts, k_pts=None, slot_k=False):
        lineup1 = [row("qb1", qb_pts, pos="QB", name="Joe Burrow"), row("rb1", 50.0, pos="RB")]
        if slot_k:
            lineup1.append(row("k1", k_pts, pos="K", name="Kicker One"))
        flex = row("wr9", 60.0, pos="WR")
        flex["slot"] = "FLEX"                                   # a flex slot gets no award of its own
        return week(n, [game(team(1, 120, lineup=lineup1 + [flex]), team(2, 90, lineup=[row("qb2", 10.0, pos="QB")]))])
    weeks = {w: wk(w, 20.0 + w, 8.0, slot_k=True) for w in range(1, 5)} | {5: wk(5, 41.5, 15.0, slot_k=True)}
    records = {"players": {"best_games": {"QB": [{"season": "2026", "week": 5, "player_id": "qb1", "value": 41.5, "user": "u1"}],
                                          "K": [{"season": "2023", "week": 2, "player_id": "kx", "value": 22.0, "user": "u3"}]}}}
    out = {a["position"]: a for a in recap.player_record_awards(5, weeks, records, "2026", USERS)}
    assert out["QB"]["tag"] == "league_record" and out["QB"]["player"]["name"] == "Joe Burrow" and out["QB"]["user"] == "u1"
    assert out["K"]["tag"] == "season_best"                     # 15.0 beats weeks 1-4 but not 2023's 22.0
    assert "RB" not in out and "WR" not in out                  # no record; WR only played in the flex slot
    assert recap.player_record_awards(3, weeks, {}, "2026", USERS) == []   # before week 4, no Season best
    same = {"kind": "best_player", "tag": "league_record", "player": {"player_id": "qb1"}}
    assert "QB" not in {a["position"] for a in recap.player_record_awards(5, weeks, records, "2026", USERS, same)}
