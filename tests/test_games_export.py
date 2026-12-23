import json
from datetime import datetime, timezone

import pytest

from ffapp.export import export_site
from ffapp.games import update_games
from ffapp.games_export import key_players, week_label
from ffapp.bracket import BracketRules
from tests.test_games import AS_OF, prepare


def test_key_players_rule():
    lineup = [
        ["QB", "q", "QB", 20.0],
        ["RB", "r1", "RB", 11.0],
        ["RB", "r2", "RB", 18.0],
        ["WR", "w1", "WR", 16.0],
        ["WR", "w2", "WR", 13.0],
        ["TE", "t", "TE", 9.0],
        ["FLEX", None, "RB", 8.0],  # replacement fill
    ]
    assert [r[1] for r in key_players(lineup)] == ["q", "r2", "w1", "w2"]


def test_key_players_keep_a_replacement_quarterback():
    lineup = [["QB", None, "QB", 16.9], ["RB", "r", "RB", 21.3], ["WR", "w", "WR", 13.8], ["TE", "t", "TE", 9.3]]
    assert key_players(lineup) == [["QB", None, "QB", 16.9], ["RB", "r", "RB", 21.3], ["WR", "w", "WR", 13.8], ["TE", "t", "TE", 9.3]]


def test_week_labels():
    rules = BracketRules(playoff_teams=6, playoff_week_start=15, reseed=False, toilet_bowl=True)
    assert [week_label(w, rules) for w in (3, 15, 16, 17)] == ["Week 3", "Playoffs round 1 (week 15)", "Semifinals (week 16)", "Final (week 17)"]


def test_export_writes_games_index_and_weeks(seeded_store, dynasty_config, tmp_path):
    prepare(seeded_store, dynasty_config)
    update_games(seeded_store, dynasty_config, "dynasty", now=datetime(2026, 11, 19, 12, tzinfo=timezone.utc))
    out = tmp_path / "site-data"
    written = {p.relative_to(out).as_posix() for p in export_site(seeded_store, dynasty_config, out)}
    assert "dynasty/games/index.json" in written and f"dynasty/games/week_{AS_OF + 1:02d}.json" in written
    index = json.loads((out / "index.json").read_text(encoding="utf-8"))
    assert index["leagues"][0]["games"] == {"file": "dynasty/games/index.json", "current": AS_OF + 1}
    games_index = json.loads((out / "dynasty" / "games" / "index.json").read_text(encoding="utf-8"))
    kinds = {w["week"]: w["kind"] for w in games_index["weeks"]}
    assert kinds[AS_OF] == "final" and kinds[AS_OF + 1] == "current" and kinds[AS_OF + 2] == "upcoming"

    finished = json.loads((out / "dynasty" / "games" / f"week_{AS_OF:02d}.json").read_text(encoding="utf-8"))
    assert finished["kind"] == "final" and finished["source"] == "pre-week" and len(finished["games"]) == 6
    g = finished["games"][0]
    assert g["winner"] in [t["roster_id"] for t in g["teams"]] and all(t["actual"] is not None for t in g["teams"])
    assert all(t["display_name"] for t in g["teams"])

    current = json.loads((out / "dynasty" / "games" / f"week_{AS_OF + 1:02d}.json").read_text(encoding="utf-8"))
    team = current["games"][0]["teams"][0]
    assert current["kind"] == "current" and current["source"] == "forecast" and current["forecast_as_of"] == AS_OF
    assert team["actual"] is None and len(team["lineup"]) == 8 and 1 <= len(team["key_players"]) <= 4
    assert set(team["lineup"][0]) == {"slot", "player_id", "name", "position", "projected", "replacement", "status", "points", "clock", "kickoff", "wpa"}
    assert team["lineup"][0]["status"] is None and team["lineup"][0]["wpa"] is None  # nothing kicked off in this fixture week
    assert finished["games"][0]["teams"][0]["lineup"][0]["status"] == "final"
    finished_wpa = [r["wpa"] for t in finished["games"][0]["teams"] for r in t["lineup"] if r["wpa"] is not None]
    assert finished_wpa, "starters in a finished week carry win probability added"
    assert isinstance(team["not_playing"], list)

    playoff = json.loads((out / "dynasty" / "games" / "week_15.json").read_text(encoding="utf-8"))
    assert playoff["playoffs"] and playoff["label"] == "Playoffs round 1 (week 15)"
    assert [g["match"] for g in playoff["games"]] == [1, 2] and all(g["projected"] and g["frequency"] for g in playoff["games"])
    assert [b["seed"] for b in playoff["byes"]] == [1, 2]  # consolation league: winners-bracket byes only


def test_current_week_carries_the_scoreboard(seeded_store, dynasty_config, tmp_path):
    """next-site 9.9.9.2: the current week file holds the NFL scoreboard it was built with."""
    prepare(seeded_store, dynasty_config)
    update_games(seeded_store, dynasty_config, "dynasty", now=datetime(2026, 11, 19, 12, tzinfo=timezone.utc))
    nfl = seeded_store.read_nfl_week("2026", AS_OF + 1)
    seeded_store.write_nfl_week("2026", AS_OF + 1, {**nfl, "fetched_at": "2026-11-19T12:00:00+00:00"})
    out = tmp_path / "site-data"
    export_site(seeded_store, dynasty_config, out)
    current = json.loads((out / "dynasty" / "games" / f"week_{AS_OF + 1:02d}.json").read_text(encoding="utf-8"))
    block = current["nfl"]
    assert block["fetched_at"] == "2026-11-19T12:00:00+00:00"
    assert len(block["games"]) == len(nfl["games"]) > 0
    assert set(block["games"][0]) == {"away", "home", "kickoff_utc", "state"}
    assert {g["state"] for g in block["games"]} <= {"scheduled", "in_progress", "final"}
    finished = json.loads((out / "dynasty" / "games" / f"week_{AS_OF:02d}.json").read_text(encoding="utf-8"))
    upcoming = json.loads((out / "dynasty" / "games" / f"week_{AS_OF + 2:02d}.json").read_text(encoding="utf-8"))
    assert "nfl" not in finished and "nfl" not in upcoming, "only the current week carries the scoreboard"


def test_export_without_game_files_has_no_games_entry(seeded_store, dynasty_config, tmp_path):
    prepare(seeded_store, dynasty_config)
    out = tmp_path / "site-data"
    export_site(seeded_store, dynasty_config, out)
    index = json.loads((out / "index.json").read_text(encoding="utf-8"))
    assert index["leagues"][0]["games"] is None and not (out / "dynasty" / "games").exists()


def test_export_lineup_views(seeded_store, dynasty_config, tmp_path):
    from ffapp.store import write_json

    prepare(seeded_store, dynasty_config)
    update_games(seeded_store, dynasty_config, "dynasty", now=datetime(2026, 11, 19, 12, tzinfo=timezone.utc))
    out = tmp_path / "site-data"
    export_site(seeded_store, dynasty_config, out)
    read = lambda w: json.loads((out / "dynasty" / "games" / f"week_{w:02d}.json").read_text(encoding="utf-8"))

    rebuilt = read(AS_OF)["games"][0]
    assert rebuilt["default_view"] == "actual" and set(rebuilt["views"]) == {"model", "actual"}
    assert rebuilt["views"]["actual"]["source"] == "rebuilt" and rebuilt["views"]["model"]["source"] == "pre-week"
    actual_rows = [r for t in rebuilt["views"]["actual"]["teams"] for r in t["lineup"]]
    model_rows = [r for t in rebuilt["views"]["model"]["teams"] for r in t["lineup"]]
    assert any(r["wpa"] is not None for r in actual_rows) and all(r["wpa"] is None for r in model_rows)
    assert all("benched" in r for r in model_rows) and all("benched" not in r for r in actual_rows)
    assert all(isinstance(t["lineup_choices"], float) for t in rebuilt["views"]["actual"]["teams"])
    assert rebuilt["teams"] == rebuilt["views"]["actual"]["teams"]  # top level mirrors the default view

    upcoming = read(AS_OF + 1)["games"][0]
    assert list(upcoming["views"]) == ["model"] and upcoming["default_view"] == "model"

    # a finished week without views falls back to its record as the actual view
    from ffapp.store import read_json

    derived_path = seeded_store.games_derived_path("dynasty", "2026", AS_OF)  # views are rebuilt data
    derived = read_json(derived_path)
    derived.pop("views")
    write_json(derived_path, derived)
    export_site(seeded_store, dynasty_config, out)
    fallback = read(AS_OF)["games"][0]
    assert list(fallback["views"]) == ["actual"] and fallback["views"]["actual"]["source"] == "pre-week"


def test_export_logged_week_views(seeded_store, dynasty_config, tmp_path):
    from tests.test_games import WEEK

    prepare(seeded_store, dynasty_config)
    update_games(seeded_store, dynasty_config, "dynasty", now=datetime(2026, 11, 19, 12, tzinfo=timezone.utc))
    data = seeded_store.read_season("dynasty", "2026")
    data.matchups[WEEK] = data.matchups[AS_OF]
    data.league["settings"]["last_scored_leg"] = WEEK
    seeded_store.write_season("dynasty", data)
    update_games(seeded_store, dynasty_config, "dynasty", now=datetime(2026, 11, 24, tzinfo=timezone.utc))
    out = tmp_path / "site-data"
    export_site(seeded_store, dynasty_config, out)
    game = json.loads((out / "dynasty" / "games" / f"week_{WEEK:02d}.json").read_text(encoding="utf-8"))["games"][0]
    assert game["views"]["actual"]["source"] == "log" and game["views"]["model"]["source"] == "model"
    assert game["default_view"] == "actual"


def test_export_card_states_and_impact_key_players(seeded_store, dynasty_config, tmp_path):
    """Every card carries its state (games-page-states); finished cards rank key players by win
    probability added and show the full lineup in the Model view."""
    from ffapp.card_states import POSITION_ORDER, STATES

    prepare(seeded_store, dynasty_config)
    update_games(seeded_store, dynasty_config, "dynasty", now=datetime(2026, 11, 19, 12, tzinfo=timezone.utc))
    out = tmp_path / "site-data"
    export_site(seeded_store, dynasty_config, out)
    read = lambda w: json.loads((out / "dynasty" / "games" / f"week_{w:02d}.json").read_text(encoding="utf-8"))
    assert {g["state"] for g in read(AS_OF)["games"]} == {"final"}
    assert {g["state"] for g in read(AS_OF + 1)["games"]} == {"not_started"}   # nothing has kicked off
    assert {g["state"] for g in read(AS_OF + 2)["games"]} == {"scheduled"}
    assert {g["state"] for g in read(15)["games"]} == {"projected"}
    assert all(g["state"] in STATES for w in (AS_OF, AS_OF + 1, 15) for g in read(w)["games"])

    finished = read(AS_OF)["games"][0]
    for team in finished["views"]["actual"]["teams"]:
        keys = team["key_players"]
        ranks = [(-abs(round((k["wpa"] or 0) * 100)), POSITION_ORDER.get(k["position"], 9)) for k in keys]
        assert len(keys) == 4 and ranks == sorted(ranks), "largest win probability added first, ties by position"
    assert all(t["key_players"] == [] for t in finished["views"]["model"]["teams"]), "Model view shows the full lineup"

    # every game of the current week over, as the schedule saw it: games over, unofficial (O3)
    schedule = seeded_store.read_nfl_week("2026", AS_OF + 1)
    seeded_store.write_nfl_week("2026", AS_OF + 1, {**schedule, "games": [{**g, "state": "final"} for g in schedule["games"]]})
    export_site(seeded_store, dynasty_config, out)
    assert {g["state"] for g in read(AS_OF + 1)["games"]} == {"all_done"}


# -- bench groups (week-files 2.11) ----------------------------------------------------------------

THURSDAY = datetime(2026, 11, 19, 12, tzinfo=timezone.utc)


def roster_setup(store, *, taxi_slots=1, reserve_slots=2):
    """First roster: one IR and one taxi Player from its own week-9 bench; league slots as given."""
    data = store.read_season("dynasty", "2026")
    data.league.setdefault("settings", {}).update(reserve_slots=reserve_slots, taxi_slots=taxi_slots)
    roster = data.rosters[0]
    rid = int(roster["roster_id"])
    row = next(r for r in data.matchups[AS_OF] if int(r["roster_id"]) == rid)
    bench = [str(p) for p in row["players"] if str(p) not in {str(s) for s in row["starters"]}]
    roster["reserve"], roster["taxi"] = [bench[0]], [bench[1]]
    store.write_season("dynasty", data)
    return rid, bench, row


def played_week_ten(store, config):
    """Week 10 logged while current (so its groups are recorded), then played and scored."""
    from tests.test_games import WEEK

    update_games(store, config, "dynasty", now=THURSDAY)
    data = store.read_season("dynasty", "2026")
    data.matchups[WEEK] = data.matchups[AS_OF]
    data.league["settings"]["last_scored_leg"] = WEEK
    store.write_season("dynasty", data)
    update_games(store, config, "dynasty", now=datetime(2026, 11, 24, tzinfo=timezone.utc))
    return WEEK


def export_week(store, config, tmp_path, week):
    out = tmp_path / "site-data"
    export_site(store, config, out)
    return json.loads((out / "dynasty" / "games" / f"week_{week:02d}.json").read_text(encoding="utf-8"))


def team_of(payload, rid):
    return next(t for g in payload["games"] for t in g["teams"] if t["roster_id"] == rid)


def test_week_file_lists_bench_groups(seeded_store, dynasty_config, tmp_path):
    prepare(seeded_store, dynasty_config)
    rid, bench, row = roster_setup(seeded_store)
    week = played_week_ten(seeded_store, dynasty_config)
    team = team_of(export_week(seeded_store, dynasty_config, tmp_path, week), rid)
    assert len(team["bench"]) == len(bench) and team["ir_known"] is True
    by_id = {r["player_id"]: r for r in team["bench"]}
    assert by_id[bench[0]]["group"] == "ir" and by_id[bench[1]]["group"] == "taxi"
    assert all(by_id[p]["group"] == "bench" for p in bench[2:])
    assert [r["group"] for r in team["bench"]] == sorted((r["group"] for r in team["bench"]), key=["bench", "ir", "taxi"].index)
    points = {str(k): v for k, v in row["players_points"].items()}
    assert all(r["points"] == round(float(points.get(r["player_id"], 0.0)), 2) and r["status"] == "final" for r in team["bench"])
    assert set(team["bench"][0]) == {"player_id", "name", "group", "position", "projected", "points", "status", "kickoff"}


def test_bench_rows_follow_the_week_state(seeded_store, dynasty_config, tmp_path):
    from tests.test_games import WEEK

    prepare(seeded_store, dynasty_config)
    rid, bench, _ = roster_setup(seeded_store)
    update_games(seeded_store, dynasty_config, "dynasty", now=THURSDAY)
    later = team_of(export_week(seeded_store, dynasty_config, tmp_path, WEEK + 2), rid)
    assert later["bench"] and all(r["points"] is None and r["status"] is None for r in later["bench"])
    assert any(r["projected"] is not None for r in later["bench"])  # the fixture projects only some Players
    before = team_of(export_week(seeded_store, dynasty_config, tmp_path, WEEK), rid)
    scheduled = [r for r in before["bench"] if r["status"] == "scheduled"]
    assert scheduled and all(r["kickoff"] and r["points"] is None for r in scheduled)
    # games under way: every NFL game in progress, Sleeper's points for the week arriving
    nfl = seeded_store.read_nfl_week("2026", WEEK)
    for g in nfl["games"]:
        g["state"] = "in_progress"
    seeded_store.write_nfl_week("2026", WEEK, nfl)
    data = seeded_store.read_season("dynasty", "2026")
    data.matchups[WEEK] = data.matchups[AS_OF]
    seeded_store.write_season("dynasty", data)
    live = team_of(export_week(seeded_store, dynasty_config, tmp_path, WEEK), rid)
    playing = [r for r in live["bench"] if r["status"] == "in_progress"]
    assert playing and all(r["points"] is not None and r["kickoff"] is None for r in playing)


def test_groups_come_from_the_week_record(seeded_store, dynasty_config, tmp_path):
    prepare(seeded_store, dynasty_config)
    rid, bench, _ = roster_setup(seeded_store)
    week = played_week_ten(seeded_store, dynasty_config)
    data = seeded_store.read_season("dynasty", "2026")
    data.rosters[0]["reserve"] = []  # activated after week 10
    seeded_store.write_season("dynasty", data)
    update_games(seeded_store, dynasty_config, "dynasty", now=datetime(2026, 11, 25, tzinfo=timezone.utc))  # week 11 is current
    then = {r["player_id"]: r["group"] for r in team_of(export_week(seeded_store, dynasty_config, tmp_path, week), rid)["bench"]}
    assert then[bench[0]] == "ir"
    now = team_of(export_week(seeded_store, dynasty_config, tmp_path, week + 1), rid)
    assert all(r["group"] != "ir" for r in now["bench"])


def test_week_without_groups_marks_ir_unknown(seeded_store, dynasty_config, tmp_path):
    prepare(seeded_store, dynasty_config)
    rid, bench, _ = roster_setup(seeded_store)
    update_games(seeded_store, dynasty_config, "dynasty", now=THURSDAY)
    team = team_of(export_week(seeded_store, dynasty_config, tmp_path, AS_OF), rid)  # finished before groups were recorded
    groups = {r["player_id"]: r["group"] for r in team["bench"]}
    assert team["ir_known"] is False and groups[bench[0]] == "bench"
    assert all(g == "bench" for p, g in groups.items() if p != bench[1])


def test_current_taxi_players_fill_earlier_weeks(seeded_store, dynasty_config, tmp_path):
    prepare(seeded_store, dynasty_config)
    rid, bench, row = roster_setup(seeded_store)
    data = seeded_store.read_season("dynasty", "2026")
    # a second taxi Player who joined after week 9: on another roster's week-9 list, on this roster's taxi squad now
    newcomer = next(str(p) for r in data.matchups[AS_OF] if int(r["roster_id"]) != rid for p in r["players"] if str(p) not in {str(s) for s in r["starters"]})
    data.rosters[0]["taxi"].append(newcomer)
    data.rosters[0]["players"].append(newcomer)
    seeded_store.write_season("dynasty", data)
    update_games(seeded_store, dynasty_config, "dynasty", now=THURSDAY)
    team = team_of(export_week(seeded_store, dynasty_config, tmp_path, AS_OF), rid)
    groups = {r["player_id"]: r["group"] for r in team["bench"]}
    assert groups[bench[1]] == "taxi"  # on the taxi squad now and on this roster in week 9
    assert newcomer not in groups  # not on this roster in week 9


def test_redraft_has_no_taxi_group(seeded_store, dynasty_config, tmp_path):
    from tests.test_games import WEEK

    prepare(seeded_store, dynasty_config)
    rid, bench, _ = roster_setup(seeded_store, taxi_slots=0, reserve_slots=1)
    week = played_week_ten(seeded_store, dynasty_config)
    for w in (AS_OF, week, WEEK + 1):
        payload = export_week(seeded_store, dynasty_config, tmp_path, w)
        assert all(r["group"] != "taxi" for g in payload["games"] for t in g["teams"] for r in t["bench"])
    groups = {r["player_id"]: r["group"] for r in team_of(export_week(seeded_store, dynasty_config, tmp_path, week), rid)["bench"]}
    assert groups[bench[1]] == "bench" and groups[bench[0]] == "ir"


def test_rows_carry_the_out_mark(seeded_store, dynasty_config, tmp_path):
    """2.11.4: a starter row and a bench row of a Player whose Projection is marked withdrawn carry the out mark."""
    from ffapp.games_export import named
    from tests.test_games import WEEK

    rows = named([["WR", "a", "WR", 0.0], ["WR", "b", "WR", 9.0], ["TE", None, "TE", 4.1]], {"a": "Ruled Out", "b": "Fit"}, out_ids={"a"})
    assert [r.get("out") for r in rows] == [True, None, None] and rows[0]["projected"] == 0.0
    prepare(seeded_store, dynasty_config)
    rid, bench, _ = roster_setup(seeded_store)
    week = WEEK + 2
    stored = seeded_store.read_projections("2026", week)
    pid = next(p for p in bench if p in stored)
    stored[pid] = {**stored[pid], "withdrawn_at": "2026-12-05T21:30:00Z"}
    seeded_store.write_projections("2026", week, stored)
    update_games(seeded_store, dynasty_config, "dynasty", now=THURSDAY)
    team = team_of(export_week(seeded_store, dynasty_config, tmp_path, week), rid)
    marked = [r for r in team["bench"] + team["lineup"] if r.get("out")]
    assert [r["player_id"] for r in marked] == [pid] and marked[0]["projected"] == 0.0 and marked[0] in team["bench"]


def test_bench_rows_carry_the_game_clock(seeded_store, dynasty_config, tmp_path):
    """2.11.5: a bench row of a Player whose game is in progress carries the quarter and clock; others carry none."""
    from tests.test_games import WEEK

    prepare(seeded_store, dynasty_config)
    rid, bench, _ = roster_setup(seeded_store)
    update_games(seeded_store, dynasty_config, "dynasty", now=THURSDAY)
    before = team_of(export_week(seeded_store, dynasty_config, tmp_path, WEEK), rid)
    assert before["bench"] and all("clock" not in r for r in before["bench"])
    nfl = seeded_store.read_nfl_week("2026", WEEK)
    for g in nfl["games"]:
        g.update(state="in_progress", quarter=3, clock=252.0)
    seeded_store.write_nfl_week("2026", WEEK, nfl)
    live = team_of(export_week(seeded_store, dynasty_config, tmp_path, WEEK), rid)
    playing = [r for r in live["bench"] if r["status"] == "in_progress"]
    assert playing and all(r["clock"] == "Q3 4:12" for r in playing)
    assert all("clock" not in r for r in live["bench"] if r["status"] != "in_progress")


def test_live_week_carries_the_kickoff_ranges(seeded_store, dynasty_config, tmp_path):
    """2.2.3: each game of the live week's file carries the baseline's kickoff ranges in its own team order;
    a week that has not started carries none."""
    from tests.test_games import WEEK

    prepare(seeded_store, dynasty_config)
    update_games(seeded_store, dynasty_config, "dynasty", now=THURSDAY)
    plain = export_week(seeded_store, dynasty_config, tmp_path, WEEK)
    assert all("kickoff_hist" not in g for g in plain["games"])  # no baseline yet: nothing has kicked off
    stored = seeded_store.read_games("dynasty", "2026", WEEK)
    first, second = plain["games"][0], plain["games"][1]
    order = lambda g: [t["roster_id"] for t in g["teams"]]
    hist = {"start": 40.0, "width": 2.0, "shares": [[1, 2, 3], [3, 2, 1]]}
    stored["baseline"] = {first["key"]: {"margin_mean": 1.0, "margin_sd": 20.0, "lineups": {}, "teams": order(first), "hist": hist},
                          second["key"]: {"margin_mean": 1.0, "margin_sd": 20.0, "lineups": {}, "teams": order(second)[::-1], "hist": hist}}
    seeded_store.write_games("dynasty", "2026", WEEK, stored)
    live = {g["key"]: g for g in export_week(seeded_store, dynasty_config, tmp_path, WEEK)["games"]}
    assert live[first["key"]]["kickoff_hist"] == hist
    assert live[second["key"]]["kickoff_hist"]["shares"] == [[3, 2, 1], [1, 2, 3]]  # turned to the game's team order
    assert all("kickoff_hist" not in g for k, g in live.items() if k not in (first["key"], second["key"]))
    later = export_week(seeded_store, dynasty_config, tmp_path, WEEK + 2)
    assert all("kickoff_hist" not in g for g in later["games"])


def test_rows_carry_the_stat_line(seeded_store, dynasty_config, tmp_path):
    """2.11.6: a starter or bench row of a Player whose game is in progress or over carries his stat line,
    the league's scoring stats only; a Player yet to play carries none."""
    from tests.test_games import WEEK

    prepare(seeded_store, dynasty_config)
    rid, bench, row = roster_setup(seeded_store)
    starter = str(next(p for p in row["starters"] if str(p) not in ("0", "")))
    line = {"rush_yd": 52.0, "rec": 2.0, "rec_yd": 21.0, "rec_td": 1.0, "rush_att": 14.0, "off_snp": 40.0, "bonus_rush_yd_100": 0.0}
    for week in (WEEK, WEEK + 2):
        seeded_store.write_stats("2026", week, {starter: {"player_id": starter, "stats": line}, bench[2]: {"player_id": bench[2], "stats": {"rec": 3.0, "rec_yd": 31.0, "rec_tgt": 6.0}},
                                                bench[3]: {"player_id": bench[3], "stats": {"off_snp": 12.0}}})
    update_games(seeded_store, dynasty_config, "dynasty", now=THURSDAY)
    # before any kickoff, and in a later week: no row carries a line
    for week in (WEEK, WEEK + 2):
        team = team_of(export_week(seeded_store, dynasty_config, tmp_path, week), rid)
        assert all("stats" not in r for r in team["lineup"] + team["bench"])
    # games under way: a bench Player in progress carries his line
    nfl = seeded_store.read_nfl_week("2026", WEEK)
    for g in nfl["games"]:
        g["state"] = "in_progress"
    seeded_store.write_nfl_week("2026", WEEK, nfl)
    data = seeded_store.read_season("dynasty", "2026")
    data.matchups[WEEK] = data.matchups[AS_OF]
    seeded_store.write_season("dynasty", data)
    live = {r["player_id"]: r for r in team_of(export_week(seeded_store, dynasty_config, tmp_path, WEEK), rid)["bench"]}
    if live[bench[2]]["status"] == "in_progress":
        assert live[bench[2]]["stats"] == [["rec", 3], ["rec_yd", 31]]
    assert "stats" not in live[bench[3]]  # nothing that scores: no line
    # the week played and scored: starters and bench carry their lines
    played_week_ten(seeded_store, dynasty_config)
    team = team_of(export_week(seeded_store, dynasty_config, tmp_path, WEEK), rid)
    rows = {r["player_id"]: r for r in team["lineup"] + team["bench"]}
    assert rows[starter]["stats"] == [["rush_yd", 52], ["rec", 2], ["rec_yd", 21], ["rec_td", 1]]
    assert rows[bench[2]]["stats"] == [["rec", 3], ["rec_yd", 31]]
    assert "stats" not in rows[bench[3]]
    assert all("stats" not in r for pid, r in rows.items() if pid not in (starter, bench[2]))  # no stat record: no line


def test_starter_in_progress_carries_the_live_projection():
    """2.11.7: points so far plus the share of the game left times the pregame Projection, a defence's less its
    points-allowed credit; a finished or waiting starter carries none."""
    from ffapp.games_export import named

    rows = [["RB", "1", "RB", 19.4, "in_progress", 14.3, "Q3 0:00", 0.5],
            ["DEF", "GB", "DEF", 9.2, "in_progress", 8.0, "Q3 0:00", 0.5, 4.0],
            ["WR", "2", "WR", 15.2, "final", 25.2, None, 0.0],
            ["TE", "3", "TE", 12.3],
            ["QB", "4", "QB", 20.61, "in_progress", 3.14, "Q1 7:30", 0.875]]
    out = {r["player_id"]: r for r in named(rows, {}, kickoffs={"3": "2026-11-22T21:25:00Z"})}
    assert out["1"]["live_projected"] == 24.0
    assert out["GB"]["live_projected"] == 10.6
    assert out["4"]["live_projected"] == round(3.14 + 0.875 * 20.61, 2)
    assert "live_projected" not in out["2"] and "live_projected" not in out["3"]


# --- finished playoff weeks keep their bracket (week-files 2.2.4, 2.2.4.1) ---

def sleeper_bracket(seed_list):
    """A Sleeper six-team bracket through the final, by seed: round 1 is 4 v 5 and 6 v 3; seeds 4 and 6 win."""
    s = dict(enumerate(seed_list, start=1))
    return [
        {"r": 1, "m": 1, "t1": s[4], "t2": s[5], "w": None, "l": None},
        {"r": 1, "m": 2, "t1": s[6], "t2": s[3], "w": None, "l": None},
        {"r": 2, "m": 3, "t1": s[1], "t2": s[4], "w": None, "l": None},
        {"r": 2, "m": 4, "t1": s[2], "t2": s[6], "w": None, "l": None},
        {"r": 2, "m": 5, "p": 5, "t1": s[5], "t2": s[3], "w": None, "l": None},
        {"r": 3, "m": 6, "p": 1, "t1": s[1], "t2": s[6], "w": None, "l": None},
        {"r": 3, "m": 7, "p": 3, "t1": s[4], "t2": s[2], "w": None, "l": None},
    ]


def finished_playoffs(store, config, *, toilet_bowl, through=17):
    """The fixture league with its playoff weeks 15 to ``through`` final: Sleeper's brackets seeded from the
    stored regular season, and each week's stored record as ``record_from_log`` writes it (pair keys, no
    round, match, place, seeds or byes), built from the record of a finished regular-season week.
    Each record game lists Sleeper's ``t2`` team first, so seeds must follow the game's own team order.
    Returns ``(games_export payload, winners seed list, losers seed list)``."""
    import copy
    from dataclasses import replace

    from ffapp.games import game_key
    from ffapp.games_export import games_export
    from ffapp.odds import final_seed_order

    prepare(store, config)
    update_games(store, config, "dynasty", now=datetime(2026, 11, 19, 12, tzinfo=timezone.utc))
    data = store.read_season("dynasty", "2026")
    data.league["settings"].update(last_scored_leg=through, playoff_week_start=15, playoff_teams=6,
                                   playoff_type=0 if toilet_bowl else 1)
    rules = BracketRules.from_league(data.league)
    order = final_seed_order(data)
    winners, losers = rules.winners_seeds(order), rules.losers_seeds(order)
    data = replace(data, winners_bracket=sleeper_bracket(winners), losers_bracket=sleeper_bracket(losers))
    store.write_season("dynasty", data)
    template = store.read_games("dynasty", "2026", AS_OF)["record"]
    carried = [("winners", data.winners_bracket)] + ([("losers", data.losers_bracket)] if toilet_bowl else [])
    for week in range(15, through + 1):
        games = []
        for name, entries in carried:
            for e in entries:
                if e["r"] != week - 14:
                    continue
                g = copy.deepcopy(template["games"][0])
                g["teams"][0]["roster_id"], g["teams"][1]["roster_id"] = e["t2"], e["t1"]
                g.update(key=game_key(e["t2"], e["t1"]), bracket=name, actual=[120.5, 98.25], winner=e["t2"])
                games.append(g)
        store.write_games("dynasty", "2026", week, {"record": {**template, "games": games}})
    owners = {int(r["roster_id"]): {"display_name": f"Manager {r['roster_id']}", "team_name": None} for r in data.rosters}
    return games_export(store, config, "dynasty", owners), winners, losers


@pytest.mark.parametrize("toilet_bowl", [False, True], ids=["consolation", "toilet-bowl"])
def test_final_playoff_week_keeps_its_bracket(seeded_store, dynasty_config, toilet_bowl):
    """2.2.4: a finished playoff week's games carry the bracket key, round, match, place and seeds, each seed
    beside its own team; the 5th place game carries place 5 and the final place 1."""
    payload, winners, losers = finished_playoffs(seeded_store, dynasty_config, toilet_bowl=toilet_bowl)
    weeks = payload["weeks"]
    assert all(weeks[w]["kind"] == "final" for w in (15, 16, 17))

    def by_key(week):
        return {g["key"]: g for g in weeks[week]["games"]}

    brackets = [("winners", winners)] + ([("losers", losers)] if toilet_bowl else [])
    expected_keys = {15: ["r1-m1", "r1-m2"], 16: ["r2-m3", "r2-m4", "r2-m5"], 17: ["r3-m6", "r3-m7"]}
    for week, keys in expected_keys.items():
        assert sorted(by_key(week)) == sorted(f"{name}-{k}" for name, _ in brackets for k in keys), f"week {week}"
    for name, seed_list in brackets:
        m1 = by_key(15)[f"{name}-r1-m1"]
        assert (m1["bracket"], m1["round"], m1["match"], m1["place"]) == (name, 1, 1, None)
        assert [t["roster_id"] for t in m1["teams"]] == [seed_list[4], seed_list[3]] and m1["seeds"] == [5, 4], \
            "each seed beside its own team"
        assert by_key(15)[f"{name}-r1-m2"]["seeds"] == [3, 6]
        assert by_key(16)[f"{name}-r2-m5"]["place"] == 5 and by_key(16)[f"{name}-r2-m3"]["seeds"] == [4, 1]
        final = by_key(17)[f"{name}-r3-m6"]
        assert (final["round"], final["match"], final["place"], final["seeds"]) == (3, 6, 1, [6, 1])
        assert final["winner"] == seed_list[5] and final["state"] == "final"


@pytest.mark.parametrize("toilet_bowl", [False, True], ids=["consolation", "toilet-bowl"])
def test_final_first_playoff_week_lists_the_byes(seeded_store, dynasty_config, toilet_bowl):
    """2.2.4.1: once the first playoff week is final its file lists seeds 1 and 2 of the championship bracket,
    and of the toilet bowl in a toilet-bowl league only; later playoff weeks list none."""
    payload, winners, losers = finished_playoffs(seeded_store, dynasty_config, toilet_bowl=toilet_bowl, through=16)
    byes = payload["weeks"][15]["byes"]
    expected = [("winners", 1, winners[0]), ("winners", 2, winners[1])]
    if toilet_bowl:
        expected += [("losers", 1, losers[0]), ("losers", 2, losers[1])]
    assert [(b["bracket"], b["seed"], b["roster_id"]) for b in byes] == expected
    assert all(b["display_name"] == f"Manager {b['roster_id']}" for b in byes)
    assert payload["weeks"][16]["byes"] == []
