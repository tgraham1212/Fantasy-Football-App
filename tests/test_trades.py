"""Trade values (league-trades 4.13): asset WAR, lines, exits, picks, Initial and Full Chain, trees, results,
rankings, superlatives and the export. Real-data tests read the committed records under data/; 2026 values
move with every refresh, so they check agreement and finished-season facts, and exact figures use
small synthetic cases."""
from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from ffapp.bracket import BracketRules
from ffapp.config import load_config
from ffapp.draft import round_slot_war, slot_history, slot_war
from ffapp.managers import managers_for_league, move_player_info, roster_owners, roster_weeks, weekly_war, windows
from ffapp.moves import league_moves
from ffapp.store import Store
from ffapp.trades import asset_line, full_chain, partners, rank_rankings, rankings, side_result, superlatives, trades_export, tree_of

DATA = Store("data")
SEP21 = "878107333237170176"                 # Sep 21, 2022: alwaysflexin and MattCyg
ALWAYSFLEXIN = "785995674914312192"
MATTCYG = "475701695121190912"
GIXXERSEAN1 = "780972667925991424"


@pytest.fixture(scope="module")
def config():
    return load_config("config/leagues.yaml")


@pytest.fixture(scope="module")
def dynasty(config):
    return trades_export(DATA, config, "dynasty")


@pytest.fixture(scope="module")
def redraft(config):
    return trades_export(DATA, config, "redraft")


def moves_inputs(league="dynasty"):
    seasons = DATA.seasons(league)
    managers = managers_for_league(DATA, league)
    timeline, held = roster_weeks(DATA, league)
    war = weekly_war(DATA, league)
    carry = not BracketRules.from_league(DATA.read_season(league, seasons[-1]).league).toilet_bowl
    owners = {s: roster_owners(DATA, league, s) for s in seasons}
    wins = {u: windows(timeline, held.get(u, {}), war, carry) for u in managers}
    names, positions = move_player_info(DATA, league)
    return (DATA, league, owners, timeline, wins, war, names, positions), carry


def asset(node, name):
    return next(a for a in node["assets"] if a.get("name") == name)


# -- 4.13.1 asset WAR, 4.13.5 line -------------------------------------------------------------------


def test_asset_war_matches_moves(dynasty):
    """4.13.1: every traded Player's WAR equals the Moves card's for the same trade, and the Moves
    output is the same with and without the trade detail."""
    args, carry = moves_inputs()
    plain = league_moves(*args)
    detail = league_moves(*args, trade_detail=True, carry_over=carry)
    assert json.dumps(plain.moves, sort_keys=True) == json.dumps(detail.moves, sort_keys=True)
    by_trade = {}
    for uid, seasons in plain.moves.items():
        for season, bucket in seasons.items():
            for side in bucket["trades"]:
                for p in side["got"]["players"]:
                    by_trade.setdefault((uid, season, side["week"], p["pid"]), p.get("war"))
    checked = 0
    for node in dynasty["nodes"].values():
        tr = next(t for t in dynasty["trades"] if t["tx"] == node["tx"])
        for a in node["assets"]:
            if a["kind"] == "player":
                assert a["war"] == by_trade[(node["uid"], tr["season"], tr["week"], a["pid"])], (node["id"], a["name"])
                checked += 1
    assert checked > 150
    jacobs = asset(dynasty["nodes"][f"{SEP21}:{ALWAYSFLEXIN}"], "Josh Jacobs")
    assert jacobs["war"] == by_trade[(ALWAYSFLEXIN, "2022", 2, jacobs["pid"])] and jacobs["war"] > 6


def test_asset_line(dynasty):
    """4.13.5: seasons, games and points per game over the move window."""
    lamb = asset(dynasty["nodes"][f"{SEP21}:{ALWAYSFLEXIN}"], "CeeDee Lamb")
    assert lamb["seasons"] == "2022" and lamb["games"] == 11 and lamb["ppg"] == 14.7 and lamb["war"] == 0.81
    jacobs = asset(dynasty["nodes"][f"{SEP21}:{ALWAYSFLEXIN}"], "Josh Jacobs")
    assert jacobs["seasons"] == "2022–26" and jacobs["games"] >= 52
    assert round(sum(s["war"] for s in jacobs["by_season"].values()), 2) == pytest.approx(jacobs["war"], abs=0.02)
    # synthetic: two seasons, a week without a game counts no game
    window = SimpleNamespace(weeks=[("2024", 16), ("2025", 1), ("2025", 2)])
    war = {("2024", 16, "p"): 0.2, ("2025", 1, "p"): 0.1}
    pts = {("2024", 16, "p"): 20.0, ("2025", 1, "p"): 10.0, ("2025", 2, "p"): 0.0}
    line = asset_line(window, "p", war, pts)
    assert line["seasons"] == "2024–25" and line["games"] == 2 and line["ppg"] == 15.0
    assert line["by_season"]["2025"] == {"war": 0.1, "games": 1, "ppg": 10.0}


# -- 4.13.1.1-3 picks, 4.13.4.1 became --------------------------------------------------------------


def test_used_pick_counts_as_player(dynasty):
    """4.13.1.1: a pick kept to its draft counts the drafted Player from week 1 of the draft season."""
    picks = [a for n in dynasty["nodes"].values() for a in n["assets"] if a["kind"] == "pick" and a.get("drafted")]
    claiborne = next(a for a in picks if a.get("name") == "Demond Claiborne")
    assert claiborne["season"] == "2026" and claiborne["round"] == 3 and claiborne["seasons"] == "2026"
    assert min(claiborne["by_season"]) == "2026" and claiborne["war"] is not None
    assert len(picks) > 50


def test_pick_became(dynasty):
    """4.13.4.1: a pick traded on before its draft names the Player, his pick and who drafted him."""
    became = [a for n in dynasty["nodes"].values() for a in n["assets"] if a.get("became")]
    legette = next(a for a in became if a["became"]["name"] == "Xavier Legette")
    assert legette["season"] == "2024" and legette["round"] == 2 and legette["war"] is None
    assert legette["became"]["slot"] == "2.06" and legette["became"]["by"] == MATTCYG
    assert legette["exit"]["type"] == "traded"


def test_unused_pick_value(dynasty):
    """4.13.1.2: unused dynasty picks count their pick value, live; two 2027 2nds count -0.75 each."""
    assert dynasty["pick_values_built"] is True
    unused = [(n, a) for n in dynasty["nodes"].values() for a in n["assets"] if a.get("unresolved")]
    assert unused and all(a["value"] is not None and a["basis"] in ("slot", "forecast", "round_average") for _, a in unused)
    seconds = next(n for n, _ in unused if sum(1 for a in n["assets"] if a.get("unresolved") and a["season"] == "2027" and a["round"] == 2) == 2)
    vals = [a["value"] for a in seconds["assets"] if a.get("unresolved")]
    assert vals == [-0.75, -0.75] and round(sum(vals), 2) == -1.50
    assert all(a["value"] == 1.65 for _, a in unused if a["round"] == 1 and a["basis"] == "round_average")


def test_unused_redraft_pick(config, redraft):
    """4.13.1.3: an unused redraft pick counts the mean slot WAR of its round."""
    _, _, rules, _, history = slot_history(DATA, config, "redraft")
    want = [slot_war(n, history, rules["slots"]) for n in range(25, 37)]
    assert round_slot_war(DATA, config, "redraft", 3) == round(sum(want) / len(want), 2)
    assert redraft["pick_values_built"] is None and redraft["trees"] is False


# -- 4.13.2 Initial, 4.13.3 Full Chain, 4.13.3.1 packages, 4.13.9 trees ----------------------------


def test_initial_war(dynasty):
    """4.13.2: Initial = asset WAR + unused-pick values; Sep 21, 2022 is Kamara + Jacobs + Lamb."""
    for node in dynasty["nodes"].values():
        want = sum(a.get("war") or 0 for a in node["assets"]) + sum(a.get("value") or 0 for a in node["assets"] if a.get("unresolved"))
        assert node["initial"] == pytest.approx(round(want, 2), abs=0.011)
    side = dynasty["nodes"][f"{SEP21}:{ALWAYSFLEXIN}"]
    parts = [asset(side, n)["war"] for n in ("Alvin Kamara", "Josh Jacobs", "CeeDee Lamb")]
    assert parts[0] == 0.79 and parts[2] == 0.81 and side["initial"] == pytest.approx(sum(parts), abs=0.011)


def test_full_chain_war(dynasty):
    """4.13.3: Full Chain = Initial plus each distinct later side reached; Sep 21, 2022 spans 15 sides."""
    side = dynasty["nodes"][f"{SEP21}:{ALWAYSFLEXIN}"]
    assert side["tree_size"] == 15
    assert side["chain"] == pytest.approx(round(sum(dynasty["nodes"][t["id"]]["initial"] for t in side["tree"]), 2), abs=0.011)
    nodes = {"a": {"initial": 1.0, "children": ["b", "c"]}, "b": {"initial": 2.0, "children": ["d"]},
             "c": {"initial": -0.5, "children": []}, "d": {"initial": 0.25, "children": []}}
    total, reach = full_chain(nodes, "a")
    assert total == 2.75 and sorted(reach) == ["a", "b", "c", "d"]


def test_package_counts_once_per_chain():
    """4.13.3.1: a later side fed by two assets of one chain counts once in it, in full in another chain."""
    nodes = {"root": {"initial": 1.0, "children": ["pkg", "pkg"]}, "pkg": {"initial": 3.0, "children": []},
             "other": {"initial": 0.5, "children": ["pkg"]}}
    assert full_chain(nodes, "root")[0] == 4.0
    assert full_chain(nodes, "other")[0] == 3.5


def test_trade_tree(dynasty):
    """4.13.9: the Collins side shows once in the Sep 21, 2022 tree, with Allen and Kamara leading to it."""
    nodes = dynasty["nodes"]
    tree = nodes[f"{SEP21}:{ALWAYSFLEXIN}"]["tree"]
    collins = [t for t in tree if any(a.get("name") == "Nico Collins" for a in nodes[t["id"]]["assets"])]
    assert len(collins) == 1
    led = {nodes[p]["assets"][i].get("name") for p, i in collins[0]["parents"]}
    assert {"Keenan Allen", "Alvin Kamara"} <= led
    gens = {t["id"]: t["gen"] for t in tree}
    assert all(gens[p] < t["gen"] for t in tree for p, _ in t["parents"])
    # synthetic: a diamond gets the longest path
    syn = {"r": {"order": 0, "assets": [{"next": "a"}, {"next": "b"}]}, "a": {"order": 1, "assets": [{"next": "b"}]},
           "b": {"order": 2, "assets": []}}
    out = {t["id"]: t for t in tree_of(syn, "r", ["r", "a", "b"])}
    assert out["b"]["gen"] == 2 and sorted(map(tuple, out["b"]["parents"])) == [("a", 0), ("r", 1)]


# -- 4.13.4 exits -------------------------------------------------------------------------------------


def test_asset_exit(dynasty):
    """4.13.4: traded to whom and when, dropped, or on the roster."""
    side = dynasty["nodes"][f"{SEP21}:{ALWAYSFLEXIN}"]
    lamb = asset(side, "CeeDee Lamb")["exit"]
    assert lamb["type"] == "traded" and lamb["to"] == GIXXERSEAN1 and lamb["season"] == "2023" and lamb["week"] == 1
    kinds = {a["exit"]["type"] for n in dynasty["nodes"].values() for a in n["assets"] if a["kind"] == "player"}
    assert {"traded", "dropped", "roster"} <= kinds


# -- 4.13.6 results, 4.13.7 rankings, 4.13.8 superlatives ------------------------------------------


def test_trade_result(dynasty):
    """4.13.6: a side wins by 0.5 or more; a smaller gap is even."""
    assert [r["result"] for r in side_result([0.40, 0.04])] == ["even", "even"]
    assert [r["result"] for r in side_result([1.0, 0.5])] == ["won", "lost"]
    assert [r["result"] for r in side_result([2.0, 0.0, 1.8])] == ["even", "even", "even"]
    sep = dynasty["nodes"][f"{SEP21}:{ALWAYSFLEXIN}"]
    assert sep["result"] == "won" and sep["margin"] >= 8


def test_manager_rankings(dynasty):
    """4.13.7: net Initial is own minus the other sides' mean; a lone +2.00 / +0.50 trade is +1.50, 1-0-0."""
    nodes = {"x": {"uid": "A", "initial": 2.0, "chain": 2.0, "result": "won"}, "y": {"uid": "B", "initial": 0.5, "chain": 0.5, "result": "lost"}}
    rows = rankings([{"sides": ["x", "y"]}], nodes)
    assert rows[0] == {"uid": "A", "trades": 1, "won": 1, "lost": 0, "even": 0, "net_initial": 1.5, "net_chain": 1.5}
    real = dynasty["rankings"]
    assert sum(r["trades"] for r in real) == sum(len(t["sides"]) for t in dynasty["trades"])
    assert [r["net_initial"] for r in real] == sorted((r["net_initial"] for r in real), reverse=True)
    assert abs(sum(r["net_initial"] for r in real)) < 0.5


def test_manager_trade_ranks(dynasty, redraft):
    """4.13.7.1: ranks by net Initial, net Full Chain and trade count among the Managers with a trade; ties share."""
    rows = [{"uid": f"u{i}", "trades": 40 - 2 * i, "net_initial": 15.0 - i, "net_chain": float(i)} for i in range(15)]
    rows[4]["trades"] = rows[5]["trades"] = 31            # four Managers have made more than these two
    rank_rankings(rows)
    assert (rows[0]["rank_initial"], rows[0]["of"]) == (1, 15) and rows[14]["rank_initial"] == 15
    assert rows[4]["rank_trades"] == rows[5]["rank_trades"] == 5 and rows[6]["rank_trades"] == 7
    assert rows[14]["rank_chain"] == 1 and rows[0]["rank_chain"] == 15
    none = [{"uid": "a", "trades": 2, "net_initial": 1.0, "net_chain": None}, {"uid": "b", "trades": 1, "net_initial": -1.0, "net_chain": None}]
    rank_rankings(none)
    assert all("rank_chain" not in r for r in none) and [r["rank_initial"] for r in none] == [1, 2]
    assert all("rank_chain" not in r for r in redraft["rankings"]), "redraft has no Full Chain WAR"
    real = dynasty["rankings"]
    assert {r["of"] for r in real} == {len(real)} and min(r["rank_initial"] for r in real) == 1
    assert [r["rank_initial"] for r in real] == sorted(r["rank_initial"] for r in real), "the rows are in net Initial order"
    assert all(r["rank_chain"] == 1 + sum(1 for o in real if o["net_chain"] > r["net_chain"]) for r in real)


def test_trade_partners(dynasty):
    """4.13.10: each Manager on another side, with the trades between them, the record and the sum of the margins."""
    node = lambda uid, margin, result: {"uid": uid, "margin": margin, "result": result}   # noqa: E731
    nodes = {"1a": node("A", 2.0, "won"), "1b": node("B", -2.0, "lost"), "2a": node("A", -0.5, "lost"), "2b": node("B", 0.5, "won"),
             "3a": node("A", 0.2, "even"), "3b": node("B", -0.2, "even"),
             "4a": node("A", 1.0, "won"), "4c": node("C", -1.0, "lost"), "4d": node("D", -3.0, "lost")}
    trades = [{"sides": ["1a", "1b"]}, {"sides": ["2a", "2b"]}, {"sides": ["3a", "3b"]}, {"sides": ["4a", "4c", "4d"]}]
    out = partners(trades, nodes)
    assert out["A"][0] == {"uid": "B", "trades": 3, "won": 1, "lost": 1, "even": 1, "net": 1.7}
    assert {r["uid"]: (r["trades"], r["won"], r["net"]) for r in out["A"][1:]} == {"C": (1, 1, 1.0), "D": (1, 1, 1.0)}, "a three-sided trade counts once under each other Manager"
    assert out["B"] == [{"uid": "A", "trades": 3, "won": 1, "lost": 1, "even": 1, "net": -1.7}]
    assert [r["uid"] for r in out["D"]] == ["A", "C"] and out["D"][0]["net"] == -3.0
    real = dynasty["partners"]
    assert set(real) == {r["uid"] for r in dynasty["rankings"]}
    for r in dynasty["rankings"]:
        mine = [n for n in dynasty["nodes"].values() if n["uid"] == r["uid"]]
        sides = {t["tx"]: len(t["sides"]) for t in dynasty["trades"]}
        assert sum(p["trades"] for p in real[r["uid"]]) == sum(sides[n["tx"]] - 1 for n in mine)
        assert abs(sum(p["net"] for p in real[r["uid"]]) - sum(n["margin"] * (sides[n["tx"]] - 1) for n in mine)) < 0.05
        assert [p["trades"] for p in real[r["uid"]]] == sorted((p["trades"] for p in real[r["uid"]]), reverse=True)


def test_superlatives(dynasty, redraft):
    """4.13.8: most lopsided is Sep 21, 2022, alwaysflexin over MattCyg."""
    s = dynasty["superlatives"]
    assert s["lopsided"]["tx"] == SEP21 and s["lopsided"]["winner"] == ALWAYSFLEXIN and s["lopsided"]["loser"] == MATTCYG
    assert s["lopsided"]["gap"] >= 8
    assert s["longest_tree"]["size"] == 15 and s["biggest_chain"]["chain"] >= s["longest_tree"]["chain"]
    assert s["one_sided"]["trades"] >= 3 and s["frequent"]["trades"] >= s["one_sided"]["trades"]
    assert s["blockbuster"]["total"] > 0
    assert redraft["superlatives"]["longest_tree"] is None and redraft["superlatives"]["biggest_chain"] is None
    assert superlatives([], {}) == {}


# -- 4.13 export --------------------------------------------------------------------------------------


def test_export_writes_trades_file(dynasty, redraft, tmp_path):
    """4.13: one trades file per league with every completed trade, newest first."""
    assert len(dynasty["trades"]) >= 104 and len(redraft["trades"]) >= 13
    assert [t["ts"] for t in dynasty["trades"]] == sorted((t["ts"] for t in dynasty["trades"]), reverse=True)
    for t in dynasty["trades"]:
        assert len(t["sides"]) >= 2 and all(n in dynasty["nodes"] for n in t["sides"])
    assert set(dynasty["managers"]) >= {ALWAYSFLEXIN, MATTCYG}
    assert {"trades", "nodes", "rankings", "superlatives", "managers", "pick_values_built"} <= set(dynasty)
    sep = next(t for t in dynasty["trades"] if t["tx"] == SEP21)
    assert sep["date"] == "2022-09-21" and sep["season"] == "2022" and sep["week"] == 2
