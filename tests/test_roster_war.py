"""WAR by roster and club score (roster-war 3.3.9; Calculations.txt section 31)."""

import pytest

from ffapp.roster_war import (TIER_RULES, SeasonInfo, honours_of, meaningful_games, one_step, roster_war, roster_war_export, season_marks, set_tiers,
                              starting_spots, tier_by_seasons)
from ffapp.store import SeasonData, write_json
from ffapp.war import war_path

DYN, RED = TIER_RULES["dynasty"], TIER_RULES["redraft"]
WEEKS = list(range(1, 15))


def _info(players, team_games=None, end_week=None, places=None):
    return SeasonInfo(war_weeks=WEEKS, team_games=team_games or {}, end_week=end_week, places=places or {},
                      through_week=14, players=players)


def _held(uid, season, pid, weeks):
    return {uid: {(season, w): {pid} for w in weeks}}


def _merge(*parts):
    out = {}
    for part in parts:
        for uid, weeks in part.items():
            for wk, pids in weeks.items():
                out.setdefault(uid, {}).setdefault(wk, set()).update(pids)
    return out


def _run(seasons, war, held, started=None):
    return roster_war(seasons, war, held, started or {}, {"A": "Ann", "B": "Bo", "C": "Cy"})


def _pair(body, uid, pid):
    return next(r for r in body["managers"][uid]["players"] if r["player_id"] == pid)


def test_mid_season_trade_splits_war():
    war = {("2025", w, "rb"): 0.18 for w in range(1, 6)} | {("2025", w, "rb"): 1.4 / 9 for w in range(6, 15)}
    held = _merge(_held("A", "2025", "rb", range(1, 6)), _held("B", "2025", "rb", range(6, 15)))
    body = _run({"2025": _info({"rb": {"name": "Run", "position": "RB", "war": 2.3}})}, war, held)
    assert _pair(body, "A", "rb")["seasons"]["2025"]["war"] == pytest.approx(0.9, abs=0.01)
    assert _pair(body, "B", "rb")["seasons"]["2025"]["war"] == pytest.approx(1.4, abs=0.01)
    assert body["players"]["rb"]["seasons"]["2025"]["rosters"] == {"A": pytest.approx(0.9, abs=0.01), "B": pytest.approx(1.4, abs=0.01)}


def test_bench_week_counts_on_roster_not_started():
    war = {("2025", 1, "wr"): 0.3, ("2025", 2, "wr"): 0.5, ("2025", 3, "wr"): 0.5}
    held = _held("A", "2025", "wr", [1, 2, 3])
    started = _held("A", "2025", "wr", [2, 3])
    body = _run({"2025": _info({"wr": {"name": "Wide", "position": "WR", "war": 1.3}})}, war, held, started)
    c = _pair(body, "A", "wr")["seasons"]["2025"]
    assert (c["war"], c["started"], c["weeks"], c["starts"]) == (pytest.approx(1.3), pytest.approx(1.0), 3, 2)


def test_shares_add_up_to_season_war():
    # week 1 on no roster, week 2 with no matchup roster stored at all: both are free-agent weeks
    war = {("2025", 1, "te"): -0.1, ("2025", 2, "te"): -0.1, ("2025", 3, "te"): 0.3, ("2025", 4, "te"): 0.3}
    held = _merge(_held("C", "2025", "te", [3, 4]), {"A": {("2025", 1): {"other"}}})
    body = _run({"2025": _info({"te": {"name": "Tight", "position": "TE", "war": 0.4}})}, war, held)
    entry = body["players"]["te"]["seasons"]["2025"]
    assert entry["free_agent"] == pytest.approx(-0.2)
    assert sum(entry["rosters"].values()) + entry["free_agent"] == pytest.approx(entry["war"], abs=0.01)


def test_manager_totals_by_position():
    war = {("2025", 1, "r1"): 9.0, ("2026", 1, "r2"): 5.4, ("2026", 2, "q1"): 1.0}
    held = _merge(_held("A", "2025", "r1", [1]), _held("A", "2026", "r2", [1]), _held("A", "2026", "q1", [2]))
    seasons = {"2025": _info({"r1": {"name": "R1", "position": "RB", "war": 9.0}}),
               "2026": _info({"r2": {"name": "R2", "position": "RB", "war": 5.4}, "q1": {"name": "Q1", "position": "QB", "war": 1.0}})}
    totals = _run(seasons, war, held)["managers"]["A"]["totals"]
    assert totals["2025"]["by_position"] == {"RB": pytest.approx(9.0)}
    assert totals["2026"]["by_position"] == {"QB": pytest.approx(1.0), "RB": pytest.approx(5.4)}
    assert totals["all"]["by_position"]["RB"] == pytest.approx(14.4)
    assert totals["all"]["war"] == pytest.approx(15.4)


def test_season_roster_rank():
    """3.3.9.3.1: each season's rank by total roster WAR among the Managers with a roster that season."""
    users = [f"U{i:02d}" for i in range(1, 13)]
    war, held, p25, p26 = {}, {}, {}, {}
    for i, u in enumerate(users, 1):
        war[("2025", 1, f"r{i}")] = float(i)
        held = _merge(held, _held(u, "2025", f"r{i}", [1]))
        p25[f"r{i}"] = {"name": f"R{i}", "position": "RB", "war": float(i)}
    for i, u in enumerate(users[:3], 1):          # only three of them held a roster in 2026
        war[("2026", 1, f"s{i}")] = float(-i)
        held = _merge(held, _held(u, "2026", f"s{i}", [1]))
        p26[f"s{i}"] = {"name": f"S{i}", "position": "WR", "war": float(-i)}
    managers = _run({"2025": _info(p25), "2026": _info(p26)}, war, held)["managers"]
    assert [managers[u]["totals"]["2025"]["rank"] for u in users] == list(range(12, 0, -1)) and managers["U12"]["totals"]["2025"]["of"] == 12
    assert [managers[u]["totals"]["2026"]["rank"] for u in users[:3]] == [1, 2, 3] and managers["U01"]["totals"]["2026"]["of"] == 3
    assert "2026" not in managers["U04"]["totals"], "no roster that season: no rank"
    assert "rank" not in managers["U01"]["totals"]["all"]


def test_title_goes_to_end_of_season_roster():
    full = list(range(1, 18))
    games = {"A": full, "B": full}
    war = {("2025", w, "qb"): 0.1 for w in WEEKS} | {("2025", w, "rb"): 0.1 for w in WEEKS} | {("2023", w, "rb"): 0.1 for w in WEEKS}
    held = _merge(_held("A", "2025", "qb", range(1, 9)), _held("B", "2025", "qb", range(9, 18)),
                  _held("A", "2023", "rb", full), _held("B", "2025", "rb", full))
    players25 = {"qb": {"name": "Q", "position": "QB", "war": 1.4}, "rb": {"name": "R", "position": "RB", "war": 1.4}}
    seasons = {"2023": _info({"rb": players25["rb"]}, games, 17, {"A": 1, "B": 4}),
               "2025": _info(players25, games, 17, {"A": 7, "B": 1})}
    # the 2025 champion is B here; the quarterback left A (7th) for B in week 9
    body = _run(seasons, war, held)
    assert _pair(body, "A", "qb")["seasons"]["2025"]["place"] is None
    assert _pair(body, "B", "qb")["seasons"]["2025"]["place"] == 1
    assert body["players"]["rb"]["titles"] == [{"season": "2023", "user": "A"}, {"season": "2025", "user": "B"}]
    assert body["players"]["qb"]["titles"] == [{"season": "2025", "user": "B"}]


def test_club_score():
    games = {"A": WEEKS}
    war = {(s, w, "wr"): 0.1 for s in ("2023", "2024", "2025") for w in WEEKS}
    held = _merge(*(_held("A", s, "wr", WEEKS) for s in ("2023", "2024", "2025")))
    wr = {"wr": {"name": "W", "position": "WR", "war": 1.4}}
    seasons = {"2023": _info(wr, games, 14, {"A": 1}), "2024": _info(wr, games, 14, {"A": 5}), "2025": _info(wr, games, 14, {"A": 8})}
    started = _merge(*(_held("A", s, "wr", WEEKS) for s in ("2023", "2024")), _held("A", "2025", "wr", range(1, 8)))
    row = _pair(_run(seasons, war, held, started), "A", "wr")
    assert row["war"] == pytest.approx(4.2)
    assert row["club_score"] == pytest.approx(4.2 + 1.5 + 1.5)

    assert row["placings"] == {"1": 1, "2": 0, "3": 0}
    assert row["tier"] is None      # the score sets no tier; set_tiers counts seasons (3.3.9.6.1)


def _league(playoff_type):
    settings = {"playoff_type": playoff_type, "playoff_teams": 6, "playoff_week_start": 15, "start_week": 1, "last_scored_leg": 17}
    league = {"season": "2025", "league_id": "1", "status": "complete", "settings": settings}
    matchups = {w: [{"roster_id": r, "matchup_id": (r + 1) // 2} for r in range(1, 13)] for w in WEEKS}
    winners = [{"r": 1, "m": 1, "t1": 3, "t2": 6, "w": 3}, {"r": 1, "m": 2, "t1": 4, "t2": 5, "w": 4},
               {"r": 2, "m": 3, "t1": 1, "t2": 4, "w": 1}, {"r": 2, "m": 4, "t1": 2, "t2": 3, "w": 2},
               {"r": 2, "m": 5, "p": 5, "t1": 6, "t2": 5, "w": 5},
               {"r": 3, "m": 6, "p": 1, "t1": 1, "t2": 2, "w": 1}, {"r": 3, "m": 7, "p": 3, "t1": 4, "t2": 3, "w": 3}]
    losers = [{"r": 1, "m": 1, "t1": 9, "t2": 10, "w": 9}, {"r": 2, "m": 3, "p": 5, "t1": 10, "t2": 11, "w": 10},
              {"r": 3, "m": 4, "p": 1, "t1": 9, "t2": 12, "w": 9}, {"r": 3, "m": 5, "p": 3, "t1": 7, "t2": 8, "w": 7}]
    return SeasonData(league=league, users=[], rosters=[], matchups=matchups, winners_bracket=winners, losers_bracket=losers)


def test_season_share_is_prorated():
    owners = {r: f"u{r}" for r in range(1, 13)}
    consolation = meaningful_games(_league(1), owners)
    assert consolation["u3"] == WEEKS + [15, 16, 17]      # 14 regular-season games and 3 winners-bracket games
    assert consolation["u6"] == WEEKS + [15]              # the 5th place game is left out
    assert consolation["u9"] == WEEKS                     # consolation games never count
    toilet = meaningful_games(_league(0), owners)
    assert toilet["u9"] == WEEKS + [15, 17]               # toilet bowl games count, its 5th place game does not
    assert toilet["u7"] == WEEKS                          # nor its 3rd place game

    war = {("2025", w, "rb"): 0.0 for w in range(8, 15)}
    held = _held("u3", "2025", "rb", range(8, 18))
    seasons = {"2025": _info({"rb": {"name": "R", "position": "RB", "war": 0.0}}, consolation)}
    row = _pair(roster_war(seasons, war, held, {}, {}), "u3", "rb")
    assert (row["seasons"]["2025"]["games"], row["seasons"]["2025"]["team_games"]) == (10, 17)
    assert row["club_score"] == pytest.approx(0.5 * 10 / 17, abs=0.01)


def _counts(counted=0, solid=0, elite=0, great=None, major=0):
    return {"counted": counted, "solid": solid, "elite": elite, "great": elite if great is None else great, "major": major}


def _credit(games=14, team_games=14, war=0.5, rank=None, place=None, weeks=14, starts=14):
    return {"games": games, "team_games": team_games, "war": war, "rank": rank, "place": place, "weeks": weeks, "starts": starts}


def test_club_tiers():
    # the club score no longer sets a tier: two elite seasons in dynasty make an Icon, whatever the score
    assert tier_by_seasons(_counts(counted=2, solid=2, elite=2), 9.0, DYN) == "icon"
    assert tier_by_seasons(_counts(counted=5, solid=5, elite=3), 2.0, DYN) == "legend"      # the highest rule met
    assert tier_by_seasons(_counts(counted=4, solid=2, elite=1), 1.6, DYN) == "icon"        # meets Icon and Favorite
    assert tier_by_seasons(_counts(counted=1), 0.4, DYN) is None                            # one season, no elite, no honour


def test_counted_seasons():
    assert not season_marks(_credit(games=6, team_games=15), 24, set())["counted"]
    assert season_marks(_credit(games=8, team_games=15), 24, set())["counted"]
    assert not season_marks(_credit(games=0, team_games=0), 24, set())["counted"]
    # an elite rank in a season that is not counted is not an elite season
    assert not season_marks(_credit(games=6, team_games=15, rank=1), 24, set())["elite"]


def test_elite_and_solid_seasons():
    assert starting_spots(["QB", "RB", "RB", "WR", "WR", "TE", "FLEX", "FLEX", "BN", "BN"], 12) == {"QB": 12, "RB": 24, "WR": 24, "TE": 12}
    eighth, ninth = season_marks(_credit(rank=8), 24, set()), season_marks(_credit(rank=9), 24, set())
    assert (eighth["elite"], eighth["solid"]) == (True, True) and (ninth["elite"], ninth["solid"]) == (False, True)
    te = season_marks(_credit(rank=5), 12, set())
    assert (te["elite"], te["solid"]) == (False, True)
    assert not season_marks(_credit(rank=25), 24, set())["solid"]
    negative = season_marks(_credit(rank=3, war=-0.1), 24, set())          # a top rank earned elsewhere
    assert (negative["elite"], negative["solid"]) == (False, False)
    assert season_marks(_credit(rank=30), 24, {"second_team"})["elite"] and season_marks(_credit(rank=30), 24, {"mvp"})["elite"]
    assert not season_marks(_credit(rank=30), 24, {"championship_mvp"})["elite"]


def test_great_seasons():
    both = season_marks(_credit(rank=1), 24, {"mvp", "first_team"})
    assert both["great"] and both["major"]                                  # one season, however many honours
    assert season_marks(_credit(rank=30), 24, {"championship_mvp"})["great"]
    assert season_marks(_credit(rank=30, place=1), 24, set())["great"]      # a title as a starter
    assert not season_marks(_credit(rank=30, place=1, starts=6), 24, set())["great"]   # a title from the bench
    assert not season_marks(_credit(rank=30, place=2), 24, set())["great"]
    awards = {"seasons": {
        "2024": {"status": "final", "player": {"mvp": {"leaders": [{"id": "p", "manager": "A"}, {"id": "q", "manager": "B"}]},
                                              "all_fantasy": {"first": [{"id": "p", "manager": "A"}], "second": [{"id": "r", "manager": "B"}]}},
                 "playoff": {"championship": {"status": "final", "id": "s", "manager": "A"}}},
        "2025": {"status": "provisional", "player": {"mvp": {"leaders": [{"id": "p", "manager": "A"}]}}}}}
    assert honours_of(awards) == {("A", "p", "2024"): {"mvp", "first_team"}, ("B", "r", "2024"): {"second_team"}, ("A", "s", "2024"): {"championship_mvp"}}


def test_legend_rule():
    assert tier_by_seasons(_counts(counted=3, solid=3, elite=3), 4.0, DYN) == "legend"
    assert tier_by_seasons(_counts(counted=5, solid=5, elite=2), 4.0, DYN) == "icon"        # two elite seasons in five
    assert tier_by_seasons(_counts(counted=3, solid=3, elite=2), 4.0, RED) == "legend"
    assert tier_by_seasons(_counts(counted=2, solid=2, elite=2), 4.0, RED) == "icon"        # two counted seasons


def test_icon_rule():
    assert tier_by_seasons(_counts(counted=2, great=2), 0.2, DYN) == "icon"                 # two great seasons
    assert tier_by_seasons(_counts(counted=4, solid=2), 1.5, DYN) == "icon"                 # a long stay as a good Player
    assert tier_by_seasons(_counts(counted=3, solid=2), 1.5, DYN) is None                   # three seasons is not a long stay in dynasty
    assert tier_by_seasons(_counts(counted=3, solid=2), 1.0, RED) == "icon"
    assert tier_by_seasons(_counts(counted=1, elite=1, major=1), 2.0, DYN) == "favorite"    # one MVP season
    assert tier_by_seasons(_counts(counted=5, solid=2), 0.31, DYN) == "favorite"            # a long stay just above zero


def test_favorite_rule():
    assert tier_by_seasons(_counts(counted=5), 0.31, DYN) == "favorite"                     # five seasons around average
    assert tier_by_seasons(_counts(counted=5), -0.2, DYN) is None
    assert tier_by_seasons(_counts(counted=2, elite=1), -0.2, DYN) == "favorite"            # two seasons, one elite
    assert tier_by_seasons(_counts(counted=1, elite=1), 1.0, DYN) is None
    assert tier_by_seasons(_counts(counted=1, great=1, major=1), 0.1, DYN) == "favorite"    # Championship MVP
    assert tier_by_seasons(_counts(counted=1, great=1), 0.4, DYN) is None                   # a title only


def test_one_step_from_a_tier():
    icon = _counts(counted=4, solid=4, elite=2)
    assert tier_by_seasons(icon, 3.0, DYN) == "icon" and one_step(icon, 3.0, "icon", DYN) == "legend"
    assert one_step(_counts(counted=5, solid=2, elite=0), 2.0, "icon", DYN) is None         # an Icon far from Legend
    assert one_step(_counts(counted=1, elite=1, major=1), 1.0, "favorite", DYN) == "icon"
    assert one_step(_counts(counted=3, solid=3, elite=3), 4.0, "legend", DYN) is None
    assert one_step(_counts(counted=1), 0.2, None, DYN) == "favorite"


def test_set_tiers_reads_ranks_and_honours():
    players = {"wr": {"name": "Wide", "position": "WR", "war": 2.0}} | {f"w{i}": {"name": f"W{i}", "position": "WR", "war": 3.0 + i} for i in range(8)}
    seasons = {s: _info(players, {"A": WEEKS}) for s in ("2023", "2024", "2025")}
    war = {(s, w, "wr"): 2.0 / 14 for s in seasons for w in WEEKS}
    held = _merge(*[_held("A", s, "wr", WEEKS) for s in seasons])
    body = _run(seasons, war, held)
    row = _pair(body, "A", "wr")
    assert row["tier"] is None and row["seasons"]["2024"]["rank"] == 9 and body["tiers"] == {"rules": DYN, "spots": {"QB": 12, "RB": 24, "WR": 24, "TE": 12}}
    set_tiers(body, None)
    assert row["tier_counts"] == {"counted": 3, "solid": 3, "elite": 0, "great": 0} and row["tier"] is None and row["next_tier"] == "icon"   # a fourth season would be a long stay
    all_fantasy = {"status": "final", "player": {"all_fantasy": {"second": [{"id": "wr", "manager": "A"}]}}}
    set_tiers(body, {"seasons": {"2023": all_fantasy, "2024": all_fantasy}})
    assert row["tier_counts"]["elite"] == 2 and row["tier"] == "icon" and row["next_tier"] == "legend"
    assert row["seasons"]["2023"]["marks"] == ["counted", "solid", "elite", "great"] and row["seasons"]["2025"]["marks"] == ["counted", "solid"]


def test_def_and_k_have_no_tier():
    war = {("2025", w, "def"): 9.0 / 14 for w in WEEKS}
    body = _run({"2025": _info({"def": {"name": "Broncos", "position": "DEF", "war": 9.0}}, {"A": WEEKS})}, war, _held("A", "2025", "def", WEEKS))
    set_tiers(body, {"seasons": {"2025": {"status": "final", "player": {"mvp": {"leaders": [{"id": "def", "manager": "A"}]}}}}})
    row = _pair(body, "A", "def")
    assert row["club_score"] == pytest.approx(9.5) and row["tier"] is None and row["next_tier"] is None


def _seed_war(store):
    seasons = store.seasons("dynasty")
    for season in seasons:
        data = store.read_season("dynasty", season)
        week = min(data.matchups)
        pid = next(str(p) for r in data.matchups[week] for p in r.get("players") or [])
        write_json(war_path(store, "dynasty", season), {
            "season": season, "weeks": [week], "through_week": week,
            "constants": {"slot_mean": {"RB": 10.0}, "opponent_sd": 20.0}, "replacement": {"RB": {"level": 8.0}},
            "players": {pid: {"name": "Test Back", "position": "RB", "war": 0.5, "weekly": [{"week": week, "played": True, "p": 0.6}]}},
        })
    return seasons


def test_export_covers_every_war_season(seeded_store):
    seasons = _seed_war(seeded_store)
    body = roster_war_export(seeded_store, "dynasty")
    assert body["seasons"] == sorted(str(s) for s in seasons)
    assert set(body["through_week"]) == set(body["seasons"])
    assert body["tiers"]["rules"] == TIER_RULES["dynasty"] and set(body["tiers"]["spots"]) == {"QB", "RB", "WR", "TE"}
    assert body["managers"]


def test_export_is_deterministic(seeded_store):
    _seed_war(seeded_store)
    a, b = roster_war_export(seeded_store, "dynasty"), roster_war_export(seeded_store, "dynasty")
    a.pop("generated_at"), b.pop("generated_at")
    assert a == b


def test_place_bonus_scales_with_share_and_starts():
    team = list(range(1, 18))
    war = {("2025", w, "wr"): 0.0 for w in WEEKS}
    # on the champion's roster for the last 7 regular weeks and all 3 playoff games, started 4 of those 7 weeks
    held = _held("A", "2025", "wr", range(8, 18))
    started = _held("A", "2025", "wr", range(8, 12))
    seasons = {"2025": _info({"wr": {"name": "W", "position": "WR", "war": 0.0}}, {"A": team}, 17, {"A": 1})}
    row = _pair(_run(seasons, war, held, started), "A", "wr")
    share = 10 / 17
    assert row["club_score"] == pytest.approx(0.5 * share + 1.5 * share * 4 / 7, abs=0.001)
    assert row["placings"]["1"] == 1
    # a final-week pickup who never started a regular-season week gets no place bonus
    late = _pair(_run(seasons, war, _held("A", "2025", "wr", [17])), "A", "wr")
    assert late["club_score"] == pytest.approx(0.5 / 17, abs=0.001)

