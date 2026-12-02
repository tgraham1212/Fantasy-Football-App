"""Player bios (player-bios 6.8): Sleeper's Player details kept as a durable record, and the rookie season."""

from datetime import date

from ffapp.bios import bios_from_players, draft_rookie_seasons, rookie_seasons, save_bios
from ffapp.store import Store

PLAYERS = {
    "1": {"position": "RB", "full_name": "Runner One", "birth_date": "2002-03-20", "college": "Alabama", "height": "69", "weight": "200",
          "number": 26, "team": "DET", "years_exp": 3},
    "2": {"position": "WR", "first_name": "Wide", "last_name": "Two", "birth_date": "2004-01-02", "college": None, "years_exp": 0, "team": "SEA"},
    "3": {"position": "OL", "full_name": "Line Three", "years_exp": 5},          # not a fantasy position
    "4": {"position": "DEF", "team": "DET"},
    "5": {"position": "FB", "fantasy_positions": ["RB"], "full_name": "Full Back", "years_exp": 9},   # listed as a fullback
}


def test_bios_keep_fantasy_positions_and_the_listed_fields():
    out = bios_from_players(PLAYERS)
    assert set(out) == {"1", "2", "4", "5"} and out["5"]["position"] == "RB"
    assert out["1"] == {"birth_date": "2002-03-20", "college": "Alabama", "height": "69", "weight": "200", "number": 26, "team": "DET",
                        "position": "RB", "years_exp": 3, "name": "Runner One"}
    assert "college" not in out["2"] and out["2"]["birth_date"] == "2004-01-02" and out["2"]["name"] == "Wide Two"


def test_store_round_trip(tmp_path):
    store = Store(tmp_path / "data")
    assert store.read_bios() is None
    store.write_bios({"saved_at": "2026-12-01", "players": {"1": {"position": "RB"}}})
    assert store.read_bios() == {"saved_at": "2026-12-01", "players": {"1": {"position": "RB"}}}
    assert store.bios_path() == tmp_path / "data" / "players" / "bios.json"


def test_rookie_season_is_set_once(tmp_path):
    store = Store(tmp_path / "data")
    assert save_bios(store, PLAYERS, "2026", date(2026, 12, 1)) == "saved"
    assert store.read_bios()["players"]["1"]["rookie_season"] == 2023
    later = {**PLAYERS, "1": {**PLAYERS["1"], "years_exp": 4, "team": "KC"}}
    assert save_bios(store, later, "2027", date(2027, 9, 10)) == "saved"
    one = store.read_bios()["players"]["1"]
    assert one["rookie_season"] == 2023 and one["years_exp"] == 4 and one["team"] == "KC"
    # Sleeper bumps the experience late: the rookie season set at the first save stays
    assert save_bios(store, later, "2028", date(2028, 9, 10)) == "saved"
    assert store.read_bios()["players"]["1"]["rookie_season"] == 2023
    assert "rookie_season" not in store.read_bios()["players"]["4"]


def test_a_player_who_leaves_the_list_keeps_his_bio(tmp_path):
    store = Store(tmp_path / "data")
    save_bios(store, PLAYERS, "2026", date(2026, 12, 1))
    before = store.read_bios()["players"]["2"]
    save_bios(store, {k: v for k, v in PLAYERS.items() if k != "2"}, "2026", date(2026, 12, 20))
    assert store.read_bios()["players"]["2"] == before


def test_bios_are_saved_at_most_weekly(tmp_path):
    store = Store(tmp_path / "data")
    save_bios(store, PLAYERS, "2026", date(2026, 12, 1))
    moved = {**PLAYERS, "1": {**PLAYERS["1"], "team": "KC"}}
    assert save_bios(store, moved, "2026", date(2026, 12, 2)) == "fresh"
    assert store.read_bios()["players"]["1"]["team"] == "DET" and store.read_bios()["saved_at"] == "2026-12-01"
    assert save_bios(store, moved, "2026", date(2026, 12, 8)) == "saved"
    assert store.read_bios()["players"]["1"]["team"] == "KC"


def test_failed_fetch_leaves_bios_unchanged(tmp_path):
    store = Store(tmp_path / "data")
    save_bios(store, PLAYERS, "2026", date(2026, 12, 1))
    before = store.read_bios()
    for payload in (None, {}, ["not", "a", "player", "list"]):
        assert save_bios(store, payload, "2026", date(2026, 12, 20)) == "failed"
        assert store.read_bios() == before


def test_rookie_season_falls_back_to_the_draft():
    drafts = {"2022": [{"player": {"id": "9", "exp": 0, "pos": "RB"}}, {"player": {"id": "8", "exp": 4, "pos": "WR"}}],
              "2023": [{"player": {"id": "9", "exp": 1, "pos": "RB"}}, {"player": {"id": "7", "exp": 0, "pos": "DEF"}}]}
    assert draft_rookie_seasons(drafts) == {"9": 2022}
    seasons = rookie_seasons({"players": {"1": {"position": "RB", "rookie_season": 2023}}}, drafts)
    assert seasons == {"1": 2023, "9": 2022}       # the veteran (8) has no rookie season; the bio wins where there is one
