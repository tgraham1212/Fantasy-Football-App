"""A Player's journey and his record against each Manager (player-profile 3.9.11.9, 3.9.11.10)."""

import pytest

from ffapp.league_records import REGULAR, season_games
from ffapp.managers import roster_owners
from ffapp.player_journey import (ACQUIRED, against_of, draft_events, honour_events, journey_of, league_against, league_journeys, pick_events,
                                  stints_of, transaction_events, unrecorded_events)
from ffapp.player_profile import profile_export
from ffapp.players_hub import hub_export
from ffapp.store import write_json
from ffapp.war import war_path

OWNERS = {1: "A", 2: "B", 3: "C"}
DRAFT_2023 = 1_693_960_000_000                 # September 2023


def _tx(kind, leg, ts, adds=None, drops=None, status="complete", bid=None, tx="t"):
    row = {"type": kind, "status": status, "leg": leg, "status_updated": ts, "adds": adds, "drops": drops, "transaction_id": tx}
    if bid is not None:
        row["settings"] = {"waiver_bid": bid}
    return row


def test_journey_events():
    """3.9.11.9: one event for each draft pick, trade, drop and claim, with its season, week and Managers, in time order;
    honours come after the season's last week."""
    draft = {"seasons": {"2023": {"picks": [{"player": {"id": "9"}, "user": "A", "label": "1.01", "hit_bust": "hit", "adp_rank": 1, "keeper": False},
                                            {"player": {"id": "7"}, "user": "B", "label": "2.04", "keeper": True}]}}}
    events = {"9": list(draft_events(draft, {"2023": DRAFT_2023})["9"])}
    events["9"] += transaction_events([_tx("trade", 6, 10, adds={"9": 2}, drops={"9": 1}, tx="tr1")], OWNERS, "2024", None)["9"]
    events["9"] += transaction_events([_tx("waiver", 3, 50, adds={"9": 3}, bid=12), _tx("free_agent", 3, 40, drops={"9": 2})], OWNERS, "2025", None)["9"]
    got = journey_of("9", {"events": events}, [{"season": "2023", "kind": "champion"}, {"season": "2023", "kind": "all_rookie"}], {"2023": "A"})
    assert [(e["k"], e["s"]) for e in got] == [("draft", "2023"), ("award", "2023"), ("title", "2023"), ("trade", "2024"), ("drop", "2025"), ("claim", "2025")]
    draft_e, award, title, trade, drop, claim = got
    assert (draft_e["m"], draft_e["label"], draft_e["grade"], draft_e["adp"]) == ("A", "1.01", "hit", 1)
    assert (trade["m"], trade["from"], trade["w"], trade["tx"]) == ("B", "A", 6, "tr1")
    assert (drop["m"], drop["w"]) == ("B", 3) and (claim["m"], claim["bid"], claim["w"]) == ("C", 12, 3)
    assert award["h"] == "all_rookie" and title["m"] == "A" and all("ph" not in e for e in got)
    assert draft_events(draft, {})["7"][0]["k"] == "keeper"                                      # a kept Player is a keeper event, not a pick
    # a move before the draft's start sorts ahead of the draft; a pickup by a free agent add is its own kind
    early = transaction_events([_tx("free_agent", 1, DRAFT_2023 - 5, adds={"9": 2})], OWNERS, "2023", DRAFT_2023)["9"]
    assert [e["k"] for e in journey_of("9", {"events": {"9": early + draft_events(draft, {"2023": DRAFT_2023})["9"]}}, [], {})] == ["pickup", "draft"]
    assert transaction_events([_tx("waiver", 2, 5, adds={"9": 1}, status="failed")], OWNERS, "2023", None) == {}     # a failed claim is no event
    assert honour_events([], {}) == []


def test_waiver_claim_detail():
    """3.9.11.9.2: the winning bid and the number of other Managers whose claim for him failed in the same run."""
    rows = [_tx("waiver", 4, 100, adds={"9": 1}, bid=31), _tx("waiver", 4, 100, adds={"9": 2}, status="failed", bid=20),
            _tx("waiver", 4, 100, adds={"9": 3}, status="failed", bid=5), _tx("waiver", 4, 100, adds={"8": 3}, status="failed", bid=9),
            _tx("waiver", 5, 200, adds={"9": 2}, status="failed", bid=40)]                             # another run: not counted
    claim = transaction_events(rows, OWNERS, "2025", None)["9"][0]
    assert (claim["k"], claim["bid"], claim["others"]) == ("claim", 31, 2)
    alone = transaction_events([_tx("waiver", 4, 100, adds={"9": 1}, bid=0)], OWNERS, "2025", None)["9"][0]
    assert (alone["bid"], alone["others"]) == (0, 0)


def test_pick_traded_before_draft():
    """3.9.11.9.3: an event for each trade of the pick that drafted him, before his draft event, naming who received it."""
    trades = {"trades": [{"tx": "t1", "season": "2022", "week": 10, "ts": 1_668_000_000_000}],
              "nodes": {"t1:A": {"tx": "t1", "uid": "A", "assets": [
                  {"kind": "pick", "season": "2023", "round": 1, "from": "C", "became": {"pid": "9", "by": "A"}},
                  {"kind": "pick", "season": "2023", "round": 2, "from": "C"},                              # not used yet: no Player
                  {"kind": "player", "pid": "5"}]},
                  "t1:C": {"tx": "t1", "uid": "C", "assets": [{"kind": "pick", "season": "2022", "round": 3, "from": "A", "drafted": True, "pid": "4"}]}}}
    got = pick_events(trades, {"2023": DRAFT_2023})
    assert set(got) == {"9", "4"}
    pick = got["9"][0]
    assert (pick["k"], pick["s"], pick["m"], pick["of"], pick["round"], pick["pick_season"], pick["tx"]) == ("pick", "2022", "A", "C", 1, "2023", "t1")
    draft = draft_events({"seasons": {"2023": {"picks": [{"player": {"id": "9"}, "user": "A", "label": "1.01"}]}}}, {"2023": DRAFT_2023})["9"]
    assert [e["k"] for e in journey_of("9", {"events": {"9": draft + got["9"]}}, [], {})] == ["pick", "draft"]
    assert pick_events(None, {}) == {}


TIMELINE = [("2022", 1), ("2022", 2), ("2022", 3), ("2023", 1), ("2023", 2)]


def _held(by_week):
    """{Manager: {timeline position: Players}} -> the shape roster_weeks gives."""
    return {uid: {TIMELINE[i]: set(pids) for i, pids in weeks.items()} for uid, weeks in by_week.items()}


def test_journey_agrees_with_rosters(seeded_store, dynasty_config):
    """3.9.11.9.1: every stint in the weekly rosters begins with an event that puts him on that roster, stored or
    unrecorded-change: opening roster, roster taken over, joined; a stint that ends with no drop or trade gets a left
    event, except at a redraft season's end."""
    stints = stints_of(TIMELINE, _held({"A": {0: ["9"], 1: ["9"], 2: ["9"]}, "B": {3: ["9"], 4: ["9"]}}))
    assert stints["9"] == [{"m": "A", "a": 0, "b": 2}, {"m": "B", "a": 3, "b": 4}]
    kinds = lambda found: [(e["k"], e["s"], e["m"]) for e in found]
    # no stored event at all: an opening roster, then he left A and joined B between the seasons
    assert kinds(unrecorded_events(stints["9"], [], TIMELINE, redraft=False)) == [("opening", "2022", "A"), ("left", "2023", "A"), ("joined", "2023", "B")]
    # B took A's roster over: one takeover event, and A's stint does not end with "left"
    took = unrecorded_events(stints["9"], [], TIMELINE, redraft=False, takeovers={("2023", "B"): "A"})
    assert kinds(took) == [("opening", "2022", "A"), ("takeover", "2023", "B")] and took[1]["from"] == "A"
    # stored events explain both stints: a draft pick for A, a trade from A to B before 2023
    stored = [{"k": "draft", "s": "2022", "m": "A"}, {"k": "trade", "s": "2023", "w": 1, "m": "B", "from": "A"}]
    assert unrecorded_events(stints["9"], stored, TIMELINE, redraft=False) == []
    # a redraft roster is emptied for the draft: the stint's end at the season's last week is no event
    assert kinds(unrecorded_events(stints["9"][:1], [{"k": "draft", "s": "2022", "m": "A"}], TIMELINE, redraft=True)) == []
    # dropped in Week 2 with no record, then claimed back in Week 3
    gap = stints_of(TIMELINE, _held({"A": {0: ["9"], 2: ["9"], 3: ["9"], 4: ["9"]}}))["9"]
    claim = {"k": "claim", "s": "2022", "w": 3, "m": "A"}
    assert kinds(unrecorded_events(gap, [{"k": "draft", "s": "2022", "m": "A"}, claim], TIMELINE, redraft=False)) == [("left", "2022", "A")]
    # the new Manager of a roster let him go before a week was played: the takeover is told, and the drop is his
    heir = unrecorded_events(stints["9"][:1], [{"k": "draft", "s": "2022", "m": "A"}, {"k": "drop", "s": "2023", "w": 1, "m": "B"}], TIMELINE,
                             redraft=False, takeovers={("2023", "B"): "A"})
    assert kinds(heir) == [("takeover", "2023", "B")]

    # every Player of the stored league
    from ffapp.draft import draft_export

    league = league_journeys(seeded_store, "dynasty", draft_export(seeded_store, dynasty_config, "dynasty", None, None), None)
    assert league["stints"]
    starts = ACQUIRED + ("opening", "takeover", "joined")
    for pid, runs in league["stints"].items():
        for st in runs:
            assert any(e["k"] in starts and e.get("m") == st["m"] for e in league["events"].get(pid, [])), (pid, st)


def test_record_against_managers(seeded_store):
    """3.9.11.10: each started Meaningful Game against a Manager, with his points from the matchup, the Manager he
    played for and his team's result; a game that is not a Meaningful Game is in no record."""
    got = league_against(seeded_store, "dynasty")
    lines = 0
    for season in seeded_store.seasons("dynasty"):
        data = seeded_store.read_season("dynasty", season)
        owners = roster_owners(seeded_store, "dynasty", season)
        games = season_games(seeded_store, "dynasty", season)
        paired = {(g.week, roster) for g in games for _, _, roster, _, _ in g.sides()}
        for g in games:
            rows = {int(r["roster_id"]): r for r in data.matchups[g.week]}
            for user, opp, roster, points, opp_points in g.sides():
                starters = [str(p) for p in rows[roster].get("starters") or [] if p and str(p) != "0"]
                lines += len(starters)
                for pid in starters:
                    mine = [x for x in got[pid][opp] if (x["s"], x["w"]) == (str(season), g.week)]
                    assert len(mine) == 1 and mine[0]["for"] == user == owners[roster]
                    assert mine[0]["pts"] == pytest.approx(float((rows[roster].get("players_points") or {}).get(pid) or 0.0), abs=0.005)
                    assert mine[0]["res"] == ("W" if points > opp_points else "L" if points < opp_points else "T")
                    assert ("kind" in mine[0]) == (g.kind != REGULAR)
        # a roster with a matchup that is not a Meaningful Game (a placement game): its starters get no game that week
        for week, rows in data.matchups.items():
            for r in rows:
                if (week, int(r["roster_id"])) not in paired:
                    for pid in r.get("starters") or []:
                        assert not any((x["s"], x["w"]) == (str(season), week) and x["for"] == owners.get(int(r["roster_id"]))
                                       for games_ in got.get(str(pid), {}).values() for x in games_)
    assert lines and lines == sum(len(g) for record in got.values() for g in record.values())


def test_difference_from_usual():
    """3.9.11.10.1: each game's points less his points per game that season; a Manager's value is the mean, to 0.1."""
    record = {"X": [{"s": "2023", "w": 4, "pts": 20.0, "for": "A", "res": "W"}, {"s": "2025", "w": 2, "pts": 20.0, "for": "A", "res": "L"}],
              "Y": [{"s": "2025", "w": 9, "pts": 50.0, "for": "A", "res": "W"}], "Z": [{"s": "2021", "w": 1, "pts": 5.0, "for": "A", "res": "L"}]}
    got = against_of(record, {"2023": 12.0, "2025": 24.0})
    assert [r["m"] for r in got] == ["Y", "X", "Z"]                                        # most points first
    x = got[1]
    assert [(g["s"], g["d"]) for g in x["games"]] == [("2025", -4.0), ("2023", 8.0)] and x["usual"] == 2.0     # newest game first
    assert got[0]["usual"] == 26.0 and got[2]["usual"] is None and got[2]["games"][0]["d"] is None             # a season with no average: no difference
    assert against_of(None, {}) == []


def _seed_matchup_scores(store):
    """WAR records whose weekly scores are the stored matchups' points, so the game lines and the record against
    Managers are built from the same games by their two paths."""
    for season in store.seasons("dynasty"):
        data = store.read_season("dynasty", season)
        week = min(data.matchups)
        players = {}
        for row in data.matchups[week]:
            for pid in (row.get("starters") or [])[:3]:
                score = float((row.get("players_points") or {}).get(str(pid)) or 0.0)
                players[str(pid)] = {"name": f"Player {pid}", "position": "RB", "war": 0.1, "games": 1, "points": score,
                                     "weekly": [{"week": week, "played": True, "p": 0.5, "score": score}]}
        write_json(war_path(store, "dynasty", season), {"season": season, "weeks": [week], "through_week": week,
                                                        "constants": {"slot_mean": {"RB": 10.0}, "opponent_sd": 20.0}, "replacement": {"RB": {"level": 8.0}}, "players": players})


def test_points_against_agree_with_game_log(seeded_store, dynasty_config):
    """3.9.11.10.2: a game in the record against Managers and that week's game line agree: the points to within 0.05,
    started, and the same Manager."""
    _seed_matchup_scores(seeded_store)
    hub = hub_export(seeded_store, dynasty_config, "dynasty")
    got = profile_export(seeded_store, dynasty_config, "dynasty", hub)
    checked = 0
    for body in got["files"].values():
        assert isinstance(body["journey"], list) and isinstance(body["against"], list)
        for record in body["against"]:
            for game in record["games"]:
                line = next((x for x in (body["seasons"].get(game["s"]) or {}).get("log", []) if x["w"] == game["w"]), None)
                if not line or line.get("pts") is None:
                    continue
                assert line["pts"] == pytest.approx(game["pts"], abs=0.05) and line["started"] and line["mgr"] == game["for"]
                assert game["d"] == pytest.approx(game["pts"] - body["seasons"][game["s"]]["ppg"], abs=0.051)
                checked += 1
    assert checked >= 20
