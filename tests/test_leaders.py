"""The leaders file (league-leaders 6.4.3.1 to 6.4.3.1.4): src/ffapp/leaders.py.

Synthetic stat lines on the seeded dynasty store (2026, week 1 matchups from the fixtures), so each test
knows exactly who should lead.
"""

from ffapp.leaders import DEPTH, leaders_export, startable_positions

SEASON = "2026"


def line(position, first, last, team="KC", **stats):
    return {"position": position, "first_name": first, "last_name": last, "team": team, "stats": stats}


def matchup_rows(store, week=1):
    return store.read_matchups("dynasty", SEASON, week)


def owner_of(store):
    return {int(r["roster_id"]): str(r["owner_id"]) for r in store.read_rosters("dynasty", SEASON)}


def test_leaders_file(seeded_store, dynasty_config):
    """6.4.3.1: a week list and a season list of 5 per startable position, points under the league's scoring."""
    records = {f"rb{i}": line("RB", "Back", f"Number{i}", rush_yd=100 + 10 * i) for i in range(8)}
    records["qb1"] = line("QB", "Quarter", "Back", pass_yd=300)
    seeded_store.write_stats(SEASON, 1, records)
    seeded_store.write_stats(SEASON, 2, {"rb0": line("RB", "Back", "Number0", rush_yd=200)})
    out = leaders_export(seeded_store, dynasty_config, "dynasty", current_week=2)
    assert out["season"] == SEASON and out["current_week"] == 2
    assert out["positions"] == ["QB", "RB", "WR", "TE", "DEF"]
    assert set(out["weeks"]) == {"1", "2"}
    week1 = out["weeks"]["1"]["RB"]
    assert len(week1) == DEPTH
    assert [e["pid"] for e in week1] == ["rb7", "rb6", "rb5", "rb4", "rb3"]
    assert week1[0]["pts"] == 17.0 and week1[0]["name"] == "Back Number7" and week1[0]["team"] == "KC"
    assert out["weeks"]["1"]["QB"][0]["pts"] == 12.0      # 300 yards at 0.04
    season = out["season_top"]["RB"]
    assert season[0]["pid"] == "rb0" and season[0]["pts"] == 30.0   # 10 + 20 over two weeks
    assert out["weeks"]["1"]["WR"] == []


def test_startable_positions():
    """6.4.3.1.1: the positions the starting slots can hold; flex slots open theirs; bench and taxi add none."""
    assert startable_positions({"roster_positions": ["QB", "RB", "WR", "TE", "FLEX", "DEF", "BN", "TAXI"]}) == ["QB", "RB", "WR", "TE", "DEF"]
    assert startable_positions({"roster_positions": ["QB", "WR", "K", "BN"]}) == ["QB", "WR", "K"]
    assert startable_positions({"roster_positions": ["SUPER_FLEX", "DEF"]}) == ["QB", "RB", "WR", "TE", "DEF"]
    assert startable_positions({"roster_positions": ["WRRB_FLEX"]}) == ["RB", "WR"]


def test_free_agents_count(seeded_store, dynasty_config):
    """6.4.3.1.2: a Player on no roster leads after scoring most; positions the league cannot start are left out."""
    rostered = {str(p) for row in matchup_rows(seeded_store) for p in row.get("players") or []}
    assert "fa9" not in rostered
    seeded_store.write_stats(SEASON, 1, {
        "fa9": line("WR", "Free", "Agent", rec=12),
        "k1": line("K", "Place", "Kicker", fgm_50p=5),
    })
    out = leaders_export(seeded_store, dynasty_config, "dynasty", current_week=1)
    top = out["weeks"]["1"]["WR"][0]
    assert top["pid"] == "fa9" and top["where"] == ["fa", None]
    assert "K" not in out["weeks"]["1"]


def test_where_a_leader_was(seeded_store, dynasty_config):
    """6.4.3.1.3: started, on a roster but not started, or on no roster, with the Manager's user ID."""
    row = matchup_rows(seeded_store)[0]
    starter = next(str(p) for p in row["starters"] if str(p) != "0")
    bench = next(str(p) for p in row["players"] if str(p) not in {str(s) for s in row["starters"]})
    uid = owner_of(seeded_store)[int(row["roster_id"])]
    seeded_store.write_stats(SEASON, 1, {
        starter: line("QB", "Started", "Player", pass_yd=500),
        bench: line("QB", "Benched", "Player", pass_yd=400),
        "fa1": line("QB", "Free", "Player", pass_yd=300),
    })
    out = leaders_export(seeded_store, dynasty_config, "dynasty", current_week=1)
    where = {e["pid"]: e["where"] for e in out["weeks"]["1"]["QB"]}
    assert where[starter] == ["start", uid]
    assert where[bench] == ["bench", uid]
    assert where["fa1"] == ["fa", None]
    assert {e["pid"]: e["where"] for e in out["season_top"]["QB"]} == where


def test_ties_by_name(seeded_store, dynasty_config):
    """6.4.3.1.4: Players level on points (to 0.01) are listed by name."""
    seeded_store.write_stats(SEASON, 1, {
        "t1": line("TE", "Zed", "Tight", rec=4),
        "t2": line("TE", "Abe", "Tight", rec=4),
        "t3": line("TE", "Moe", "Tight", rec=4, rec_yd=0.0001),
    })
    out = leaders_export(seeded_store, dynasty_config, "dynasty", current_week=1)
    assert [e["name"] for e in out["weeks"]["1"]["TE"]] == ["Abe Tight", "Moe Tight", "Zed Tight"]
