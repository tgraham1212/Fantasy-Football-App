from pathlib import Path

import numpy as np
import pytest

from ffapp.bracket import BracketRules, bracket_game, played_bracket, run_six_team_bracket


def scripted(results):
    """decide() that looks the higher scorer up from {(round, frozenset(pair)): higher}."""

    def decide(round, a, b):
        out = []
        for x, y in zip(a, b):
            out.append(results[(round, frozenset((int(x), int(y))))])
        return np.array(out)

    return decide


SEEDS = [1, 2, 3, 4, 5, 6]
# round 1: 4 beats 5, 6 beats 3
ROUND_ONE = {(1, frozenset((4, 5))): 4, (1, frozenset((3, 6))): 6}


def test_fixed_bracket_pairs_seed_one_with_the_4v5_winner():
    results = dict(ROUND_ONE)
    results.update({(2, frozenset((1, 4))): 1, (2, frozenset((2, 6))): 6, (2, frozenset((5, 3))): 3})
    results.update({(3, frozenset((1, 6))): 6, (3, frozenset((4, 2))): 2})
    out = run_six_team_bracket(SEEDS, scripted(results), reseed=False)
    assert out.game(2, 3).pair() == {1, 4} and out.game(2, 4).pair() == {2, 6}
    assert out.game(2, 5).pair() == {5, 3} and out.game(2, 5).place == 5
    assert out.game(3, 6).pair() == {1, 6} and out.game(3, 7).pair() == {4, 2}
    places = {p: int(t[0]) for p, t in out.places.items()}
    assert places == {1: 6, 2: 1, 3: 2, 4: 4, 5: 3, 6: 5}


def test_reseed_bracket_pairs_seed_one_with_lowest_survivor():
    results = dict(ROUND_ONE)
    results.update({(2, frozenset((1, 6))): 1, (2, frozenset((2, 4))): 4, (2, frozenset((5, 3))): 5})
    results.update({(3, frozenset((1, 4))): 4, (3, frozenset((6, 2))): 2})
    out = run_six_team_bracket(SEEDS, scripted(results), reseed=True)
    assert out.game(2, 3).pair() == {1, 6} and out.game(2, 4).pair() == {2, 4}
    assert int(out.champion[0]) == 4 and int(out.runner_up[0]) == 1
    assert int(out.places[3][0]) == 2 and int(out.places[5][0]) == 5


def test_reseed_when_seed_three_survives():
    results = {(1, frozenset((4, 5))): 5, (1, frozenset((3, 6))): 3}
    results.update({(2, frozenset((1, 5))): 1, (2, frozenset((2, 3))): 2, (2, frozenset((4, 6))): 6})
    results.update({(3, frozenset((1, 2))): 2, (3, frozenset((5, 3))): 3})
    out = run_six_team_bracket(SEEDS, scripted(results), reseed=True)
    assert out.game(2, 3).pair() == {1, 5} and out.game(2, 4).pair() == {2, 3}
    assert int(out.champion[0]) == 2


def test_toilet_bowl_advances_the_lower_scorer():
    # reverse-seeded losers bracket: "top seed" is roster 12
    seeds = [12, 11, 10, 9, 8, 7]
    results = {(1, frozenset((9, 8))): 9, (1, frozenset((10, 7))): 7}  # 8 and 10 lose and advance
    results.update({(2, frozenset((12, 8))): 12, (2, frozenset((11, 10))): 10, (2, frozenset((9, 7))): 9})
    results.update({(3, frozenset((8, 11))): 11, (3, frozenset((12, 10))): 10})
    out = run_six_team_bracket(seeds, scripted(results), reseed=False, advance_loser=True)
    assert out.game(1, 1).pair() == {9, 8} and out.game(1, 2).pair() == {10, 7}
    assert out.game(2, 3).pair() == {12, 8} and out.game(2, 4).pair() == {11, 10}
    assert out.game(3, 6).pair() == {8, 11}
    assert int(out.places[1][0]) == 8, "the team that keeps losing 'wins' the toilet bowl"


def test_vectorized_over_runs():
    runs = 4
    seeds = [np.full(runs, s) for s in SEEDS]
    rng = np.random.default_rng(1)

    def decide(round, a, b):
        return np.where(rng.random(len(a)) < 0.5, a, b)

    out = run_six_team_bracket(seeds, decide, reseed=True)
    assert out.champion.shape == (runs,)
    for run in range(runs):
        placed = sorted(int(out.places[p][run]) for p in range(1, 7))
        assert placed == SEEDS, "every seed gets exactly one place in each run"
        assert int(out.champion[run]) in {int(out.game(3, 6).t1[run]), int(out.game(3, 6).t2[run])}


def test_bracket_rules_from_league_settings():
    dynasty = BracketRules.from_league({"settings": {"playoff_teams": 6, "playoff_week_start": 15, "playoff_seed_type": 1, "playoff_type": 1}})
    redraft = BracketRules.from_league({"settings": {"playoff_teams": 6, "playoff_week_start": 15, "playoff_seed_type": 0, "playoff_type": 0}})
    assert dynasty.reseed and not dynasty.toilet_bowl
    assert not redraft.reseed and redraft.toilet_bowl
    order = list(range(101, 113))
    assert dynasty.losers_seeds(order) == [107, 108, 109, 110, 111, 112]
    assert redraft.losers_seeds(order) == [112, 111, 110, 109, 108, 107]
    assert dynasty.week_for_round(3) == 17
    assert not BracketRules.from_league({"settings": {"playoff_teams": 4}}).supported()


def test_wrong_seed_count_rejected():
    with pytest.raises(ValueError):
        run_six_team_bracket([1, 2, 3], lambda r, a, b: a, reseed=False)


# --- the played bracket: Sleeper's games with their keys, seeds and byes (Calculations section 8) ---

ORDER = list(range(101, 113))  # roster 101 is the 1 seed after the regular season, 112 the 12 seed


def sleeper_entries(seed_list, *, w=None, l=None):
    """A six-team Sleeper bracket after round 1 and part of round 2, as brackets.json stores it."""
    s = dict(enumerate(seed_list, start=1))
    return [
        {"r": 1, "m": 1, "t1": s[4], "t2": s[5], "w": w, "l": l},
        {"r": 1, "m": 2, "t1": s[6], "t2": s[3], "w": w, "l": l},
        {"r": 2, "m": 3, "t1": s[1], "t2": s[4], "w": w, "l": l},
        {"r": 2, "m": 4, "t1": s[2], "t2": None, "w": w, "l": l},
        {"r": 2, "m": 5, "p": 5, "t1": s[5], "t2": s[6], "w": w, "l": l},
        {"r": 3, "m": 6, "p": 1, "t1": None, "t2": None, "t1_from": {"w": 3}, "t2_from": {"w": 4}, "w": w, "l": l},
    ]


def rules(toilet_bowl):
    return BracketRules(playoff_teams=6, playoff_week_start=15, reseed=not toilet_bowl, toilet_bowl=toilet_bowl)


@pytest.mark.parametrize("toilet_bowl", [False, True])
def test_played_bracket_keys_seeds_and_places(toilet_bowl):
    r = rules(toilet_bowl)
    winners, losers = r.winners_seeds(ORDER), r.losers_seeds(ORDER)
    out = played_bracket(r, sleeper_entries(winners), sleeper_entries(losers), ORDER)
    by_key = {g["key"]: g for g in out["games"]}
    assert set(by_key) == {f"{b}-r{n}" for b in ("winners", "losers") for n in ("1-m1", "1-m2", "2-m3", "2-m5")}, \
        "only games with both teams set"
    for name, seed_list in (("winners", winners), ("losers", losers)):
        m1, m2 = by_key[f"{name}-r1-m1"], by_key[f"{name}-r1-m2"]
        assert (m1["bracket"], m1["round"], m1["match"], m1["place"]) == (name, 1, 1, None)
        assert m1["teams"] == [seed_list[3], seed_list[4]] and m1["seeds"] == [4, 5]
        assert m2["teams"] == [seed_list[5], seed_list[2]] and m2["seeds"] == [6, 3], "each seed beside its own team"
        assert by_key[f"{name}-r2-m3"]["seeds"] == [1, 4]
        assert by_key[f"{name}-r2-m5"]["place"] == 5
    assert out["byes"] == [{"bracket": "winners", "seed": 1, "roster_id": 101}, {"bracket": "winners", "seed": 2, "roster_id": 102},
                           {"bracket": "losers", "seed": 1, "roster_id": losers[0]}, {"bracket": "losers", "seed": 2, "roster_id": losers[1]}]
    assert losers[0] == (112 if toilet_bowl else 107), "the toilet bowl's 1 seed is the last-placed team"


def test_played_bracket_never_reads_the_winner():
    """Sleeper fills ``w`` and ``l`` a day after the scores; the played bracket is the same either way."""
    r = rules(False)
    winners, losers = r.winners_seeds(ORDER), r.losers_seeds(ORDER)
    blank = played_bracket(r, sleeper_entries(winners), sleeper_entries(losers), ORDER)
    filled = played_bracket(r, sleeper_entries(winners, w=999, l=998), sleeper_entries(losers, w=999, l=998), ORDER)
    assert blank == filled


def test_played_bracket_finds_a_game_by_round_and_pair():
    r = rules(True)
    out = played_bracket(r, sleeper_entries(r.winners_seeds(ORDER)), sleeper_entries(r.losers_seeds(ORDER)), ORDER)
    assert bracket_game(out, 1, 106, 103)["key"] == "winners-r1-m2"
    assert bracket_game(out, 1, 103, 106)["key"] == "winners-r1-m2", "either team order"
    assert bracket_game(out, 2, 106, 103) is None, "the round must match"
    assert bracket_game(out, 1, 101, 112) is None


REAL = Path(__file__).resolve().parents[1] / "data"


@pytest.mark.skipif(not (REAL / "leagues" / "dynasty" / "2026").exists(), reason="stored league data not present")
@pytest.mark.parametrize("league", ["dynasty", "redraft"])
def test_played_bracket_on_the_stored_2026_brackets(league):
    """Both leagues' stored 2026 brackets: round 1 is seeds 4 v 5 (match 1) and 6 v 3 (match 2) in each bracket,
    and each bracket's byes are its seeds 1 and 2."""
    from ffapp.odds import final_seed_order
    from ffapp.store import Store

    data = Store(REAL).read_season(league, "2026")
    r = BracketRules.from_league(data.league)
    order = final_seed_order(data)
    out = played_bracket(r, data.winners_bracket, data.losers_bracket, order)
    for name, seed_list in (("winners", r.winners_seeds(order)), ("losers", r.losers_seeds(order))):
        first = {g["match"]: g["seeds"] for g in out["games"] if g["bracket"] == name and g["round"] == 1}
        assert first == {1: [4, 5], 2: [6, 3]}, f"{league} {name}: {first}"
        assert [(b["seed"], b["roster_id"]) for b in out["byes"] if b["bracket"] == name] == [(1, seed_list[0]), (2, seed_list[1])]
