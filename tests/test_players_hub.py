"""The Players hub's data (players-page 3.8.11)."""

import pytest

from ffapp.awards import awards_export, mvp_scores, pool_sizes
from ffapp.players_hub import age_curves, age_in, early_history_fetch, history_totals, hub_export, pickup_lists, player_rows, season_wpa, spread
from ffapp.store import write_json
from ffapp.war import war_path

SLOTS = ["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "K", "DEF"]
FIELDS = {"id", "name", "position", "team", "manager", "games", "points", "ppg", "war", "mvp_score", "spread", "wpa", "weekly"}


def _stored():
    """One season's stored WAR record: seven backs, a kicker and a Player who missed a week."""
    players = {f"RB{i}": {"name": f"Back {i}", "position": "RB", "team": "DET", "owner": "U1" if i < 3 else None, "war": 2.0 - i * 0.3, "games": 3,
                          "points": 60.0 - i, "weekly": [{"week": w, "played": True, "score": s} for w, s in ((1, 10.0), (2, 20.0), (3, 30.0))]}
               for i in range(7)}
    players["K1"] = {"name": "Kicker", "position": "K", "team": "DAL", "owner": "U2", "war": 0.2, "games": 2, "points": 17.0,
                     "weekly": [{"week": 1, "played": True, "score": 9.0}, {"week": 2, "played": False, "score": 0.0}, {"week": 3, "played": True, "score": 8.0}]}
    return {"season": "2026", "weeks": [1, 2, 3], "through_week": 3, "players": players}


def test_spread():
    assert spread([10.0, 20.0, 30.0]) == 8.16      # population standard deviation, to 0.01 point
    assert spread([12.0]) is None and spread([]) is None


def test_season_wpa():
    row = lambda pid, wpa: {"player_id": pid, "wpa": wpa}
    weeks = {1: {"games": [{"state": "final", "teams": [{"lineup": [row("7", 0.12), row("8", None)]}, {"lineup": []}]}]},
             2: {"games": [{"state": "final", "teams": [{"lineup": [row("7", -0.05)]}]},
                           {"state": "live", "teams": [{"lineup": [row("7", 0.4)]}]}]}}        # a game in progress is left out
    assert season_wpa(weeks) == {"7": 0.07}
    assert season_wpa({1: {"games": [{"state": "final", "teams": [{"lineup": [row("7", None)]}]}]}}) is None   # a season with no stored WPA


def test_player_rows():
    rows = player_rows(_stored(), {"RB": 4}, {"RB0": 0.31})
    assert [r["id"] for r in rows][:2] == ["RB0", "RB1"] and all(set(r) == FIELDS for r in rows)
    first, kicker = rows[0], next(r for r in rows if r["id"] == "K1")
    assert first["ppg"] == 20.0 and first["spread"] == 8.16 and first["weekly"] == [10.0, 20.0, 30.0] and first["wpa"] == 0.31
    assert first["manager"] == "U1" and next(r for r in rows if r["id"] == "RB6")["manager"] is None
    assert kicker["weekly"] == [9.0, None, 8.0] and kicker["spread"] == 0.5 and kicker["mvp_score"] is None   # no MVP score at K
    assert kicker["wpa"] == 0.0                          # a season with WPA: a Player who never started has none added
    assert all(r["wpa"] is None for r in player_rows(_stored(), {"RB": 4}, None))


def test_mvp_score_matches_awards():
    stored = _stored()
    rows = {r["id"]: r for r in player_rows(stored, {"RB": 4}, None)}
    scores = mvp_scores({pid: {"position": p["position"], "war": p["war"]} for pid, p in stored["players"].items()}, {"RB": 4})
    assert scores and all(rows[pid]["mvp_score"] == round(score, 2) for pid, score in scores.items())


def test_age_curves():
    assert age_in("2000-09-01", "2026") == 26 and age_in("2000-09-02", "2026") == 25 and age_in(None, "2026") is None and age_in("bad", "2026") is None
    # ten running backs aged 24, 25 and 26 over three seasons: +2.0 a game, then -1.0; three older ones are too few
    bios = {f"A{i}": {"birth_date": "2000-03-01"} for i in range(11)} | {f"B{i}": {"birth_date": "1994-03-01"} for i in range(3)}
    def season(ppg, old):
        out = {pid: {"position": "RB", "games": 10, "points": (ppg if pid[0] == "A" else old) * 10} for pid in bios}
        out["X"] = {"position": "RB", "games": 10, "points": 300.0}       # no birth date: not counted
        return out
    seasons = {"2024": season(10.0, 8.0), "2025": season(12.0, 7.0), "2026": season(11.0, 6.0)}
    seasons["2025"]["A10"]["games"] = 7              # under 8 games: neither of his two pairs counts
    seasons["2026"]["A9"]["position"] = "WR"         # changed position: that pair does not count
    curves = age_curves(seasons, bios)
    # age 26 has nine pairs: the curve ends at 25. The anchor is 24 (11 Player seasons at 10.0 a game; 25 has 10)
    assert curves["RB"] == [{"age": 24, "ppg": 10.0, "n": 0}, {"age": 25, "ppg": 12.0, "n": 10}]
    seasons["2026"]["A9"]["position"] = "RB"
    assert age_curves(seasons, bios)["RB"][-1] == {"age": 26, "ppg": 11.0, "n": 10}
    # the height comes from the anchor age alone: a lone 24-year-old at 32.0 a game lifts the whole curve by 2.0
    bios["Z"] = {"birth_date": "2000-03-01"}
    seasons["2024"]["Z"] = {"position": "RB", "games": 10, "points": 340.0}
    assert [p["ppg"] for p in age_curves(seasons, bios)["RB"]] == [12.0, 14.0, 13.0]
    assert curves["QB"] == [] and set(curves) == {"QB", "RB", "WR", "TE"}
    # a thin age ends the curve even when a later age has enough pairs
    assert age_curves(seasons, bios, min_pairs=3)["RB"][-1]["age"] == 26


def test_history_totals(seeded_store):
    """3.8.11.3.1: a history season's games and points, scored with the league's rules; league seasons are skipped."""
    from ffapp.pick_values import HistoryStore

    hs = HistoryStore(seeded_store)
    line = lambda pos, yd: {"position": pos, "stats": {"gp": 1.0, "pts_ppr": 1.0, "rush_yd": yd}}
    hs.write_stats("2015", 1, {"7": line("RB", 100.0), "8": line("K", 10.0), "9": {"position": "RB", "stats": {}}})
    hs.write_stats("2015", 2, {"7": line("RB", 50.0)})
    hs.write_stats("2021", 1, {"7": line("RB", 80.0)})
    hs.write_stats("2011", 1, {"7": line("RB", 80.0)})          # stored, and left out: too few Players kept (3.8.11.3.1)
    hs.write_stats("2012", 1, {"7": line("RB", 30.0)})
    got = history_totals(seeded_store, "dynasty", {"rush_yd": 0.1}, skip={"2021"})
    assert got == {"2012": {"7": {"position": "RB", "games": 1, "points": pytest.approx(3.0)}},
                   "2015": {"7": {"position": "RB", "games": 2, "points": pytest.approx(15.0)}}}      # no kicker, no unplayed line, no 2021, no 2011


def test_early_history_fetch(seeded_store):
    """3.8.11.3.1.1: weeks 1 to 14 of each early season, played lines only, slimmed; stored weeks are left alone."""
    from ffapp.pick_values import HistoryStore

    calls = []

    class Client:
        def stats(self, season, week):
            calls.append((str(season), week))
            row = {"season": str(season), "week": week}
            return [{**row, "player_id": "7", "player": {"position": "RB", "first_name": "A", "last_name": "B"}, "stats": {"gp": 1.0, "pts_ppr": 5.0, "rush_yd": 50.0, "off_snp": 30.0}},
                    {**row, "player_id": "8", "player": {"position": "RB"}, "stats": {}}]

    hs = HistoryStore(seeded_store)
    hs.write_stats("2009", 1, {"kept": {"position": "RB", "stats": {}}})
    assert early_history_fetch(Client(), seeded_store, seasons=("2009", "2010")) == (27, 1)
    assert ("2009", 1) not in calls and len(calls) == 27 and hs.read_stats("2009", 1) == {"kept": {"position": "RB", "stats": {}}}
    week = hs.read_stats("2010", 14)
    assert set(week) == {"7"} and week["7"]["position"] == "RB" and "off_snp" not in week["7"]["stats"] and week["7"]["stats"]["rush_yd"] == 50.0
    assert early_history_fetch(Client(), seeded_store, seasons=("2009", "2010")) == (0, 28) and len(calls) == 27


def test_pickup_lists():
    add = lambda pid, week, war, bid=3: {"pid": pid, "name": f"P{pid}", "pos": "RB", "via": "waiver", "week": week, "bid": bid, "war": war}
    managers = {"managers": [{"user_id": "U1", "name": "one", "moves": {"2026": {"added": [add(1, 3, 0.66), add(2, 2, 0.43), add(9, 4, None)]},
                                                                        "2025": {"added": [add(3, 1, 5.43)]}}},
                             {"user_id": "U2", "name": "two", "moves": {"2026": {"added": [add(4, 2, 0.65)] + [add(10 + i, 5, 0.1) for i in range(5)]}}}]}
    lists = pickup_lists(managers)
    assert [r["war"] for r in lists["by_season"]["2026"]] == [0.66, 0.65, 0.43, 0.1, 0.1]
    assert lists["all_time"][0] == {"id": "3", "name": "P3", "position": "RB", "manager": "U1", "season": "2025", "week": 1, "bid": 3, "via": "waiver", "war": 5.43}
    assert len(lists["all_time"]) == 5 and pickup_lists(None) == {"all_time": [], "by_season": {}}


def _seed(store):
    for season in store.seasons("dynasty"):
        data = store.read_season("dynasty", season)
        week = min(data.matchups)
        pids = [str(p) for r in data.matchups[week] for p in (r.get("players") or [])][:12]
        write_json(war_path(store, "dynasty", season), {
            "season": season, "weeks": [week], "through_week": week,
            "constants": {"slot_mean": {"RB": 10.0}, "opponent_sd": 20.0}, "replacement": {"RB": {"level": 8.0}},
            "players": {pid: {"name": f"Back {i}", "position": "RB", "war": 1.0 - i * 0.1, "games": 1, "points": 20.0 - i,
                              "weekly": [{"week": week, "played": True, "p": 0.6, "score": 20.0 - i}]} for i, pid in enumerate(pids)},
        })


def test_hub_file(seeded_store, dynasty_config):
    assert hub_export(seeded_store, dynasty_config, "dynasty") is None        # no WAR records: nothing to write
    _seed(seeded_store)
    hub = hub_export(seeded_store, dynasty_config, "dynasty")
    seasons = [str(s) for s in seeded_store.seasons("dynasty")]
    assert set(hub["files"]) == set(seasons) and hub["index"]["seasons"] == sorted(seasons) and hub["index"]["current"] == sorted(seasons)[-1]
    assert set(hub["index"]) == {"league_key", "generated_at", "seasons", "current", "managers", "pickups", "age_curves", "curve_rules"}
    for body in hub["files"].values():
        assert set(body) == {"league_key", "season", "status", "through_week", "weeks", "has_wpa", "players"}
        assert len(body["players"]) == 12 and all(set(p) == FIELDS for p in body["players"]) and body["has_wpa"] is False
    awards = awards_export(seeded_store, dynasty_config, "dynasty")
    for season, body in hub["files"].items():                              # the two files agree on the MVP score (3.8.11.5)
        by_id = {p["id"]: p for p in body["players"]}
        for leader in (awards["seasons"][season]["player"]["mvp"] or {}).get("leaders", []):
            assert by_id[leader["id"]]["mvp_score"] == pytest.approx(leader["score"], abs=0.005)
