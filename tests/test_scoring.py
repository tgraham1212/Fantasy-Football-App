from ffapp.projections import is_projection, to_record
from ffapp.scoring import projected_points, record_points
from tests.fixtures import REDRAFT, load

REDRAFT_SCORING = {k: float(v) for k, v in load(f"league/{REDRAFT['2026']}.json")["scoring_settings"].items()}


def test_kicker_field_goal_yards_and_extra_points():
    scoring = {"fgm_yds": 0.1, "xpm": 1.0, "fgm_0_19": 0.0, "fgm_50p": 0.0}
    assert projected_points({"fgm_yds": 120, "xpm": 3, "fga": 4, "fgm_50p": 1}, scoring) == 15.0


def test_missing_projection_counts_as_zero():
    assert record_points(None, REDRAFT_SCORING) == 0.0
    assert projected_points(None, REDRAFT_SCORING) == 0.0
    assert projected_points({}, REDRAFT_SCORING) == 0.0


def test_withdrawn_projection_counts_as_zero():
    """6.3.6.1: a Projection whose total the source withdrew counts as 0, so the model's lineup passes him over."""
    from ffapp.lineup import Candidate, best_lineup

    out = {"stats": {"rec": 6.0, "rec_yd": 80.0, "rec_td": 0.6}, "withdrawn_at": "2026-11-28T21:30:00Z"}
    fit = {"stats": {"rec": 3.0, "rec_yd": 40.0, "rec_td": 0.2}}
    assert record_points({"stats": out["stats"]}, REDRAFT_SCORING) > record_points(fit, REDRAFT_SCORING) > 0
    assert record_points(out, REDRAFT_SCORING) == 0.0
    picked = best_lineup(["WR"], [Candidate("out", "WR", ("WR",), record_points(out, REDRAFT_SCORING)),
                                  Candidate("fit", "WR", ("WR",), record_points(fit, REDRAFT_SCORING))])
    assert [s.player_id for s in picked] == ["fit"]


def test_precomputed_totals_are_ignored_but_def_buckets_are_not():
    scoring = {"pts_allow_14_20": 1.0, "sack": 1.0, "pts_ppr": 1.0, "pts_half_ppr": 1.0, "pts_std": 1.0}
    stats = {"pts_allow_14_20": 0.4, "sack": 2.5, "pts_ppr": 50, "pts_half_ppr": 50, "pts_std": 50, "pts_allow": 21}
    assert projected_points(stats, scoring) == 2.9


def test_half_ppr_receiver_matches_league_scoring():
    scoring = {"rec": 0.5, "rec_yd": 0.1, "rec_td": 6.0, "rush_yd": 0.1, "fum_lost": -2.0}
    stats = {"rec": 6, "rec_yd": 80, "rec_td": 0.5, "rush_yd": 5, "fum_lost": 0.1, "rec_tgt": 8}
    assert projected_points(stats, scoring) == 3 + 8 + 3 + 0.5 - 0.2


def test_fixture_projections_score_close_to_sleeper_half_ppr():
    """Our league-scored projections should land near Sleeper's own half-PPR totals for skill players."""
    rows = [r for r in load("projections/2025/1.json") if is_projection(r)]
    diffs = []
    for row in rows:
        if row["player"]["position"] in ("QB", "RB", "WR", "TE"):
            ours = record_points(to_record(row), REDRAFT_SCORING)
            diffs.append(abs(ours - row["stats"]["pts_half_ppr"]))
    assert diffs
    diffs.sort()
    assert diffs[len(diffs) // 2] < 0.5, f"median diff {diffs[len(diffs) // 2]:.2f}"


def test_points_allowed_credit_reads_the_leagues_brackets():
    """1.1.12.5.2: the credit for the points allowed so far comes from the league's scoring settings, every bracket."""
    from ffapp.scoring import points_allowed_credit

    values = {"pts_allow_0": 10.0, "pts_allow_1_6": 7.0, "pts_allow_7_13": 4.0, "pts_allow_14_20": 1.0, "pts_allow_21_27": 0.0,
              "pts_allow_28_34": -1.0, "pts_allow_35p": -4.0}
    assert {k: REDRAFT_SCORING[k] for k in values} == values                  # the stored league's own settings
    edges = {0: 10.0, 1: 7.0, 6: 7.0, 7: 4.0, 13: 4.0, 14: 1.0, 20: 1.0, 21: 0.0, 27: 0.0, 28: -1.0, 34: -1.0, 35: -4.0, 63: -4.0}
    assert {allowed: points_allowed_credit(allowed, REDRAFT_SCORING) for allowed in edges} == edges
    other = {"pts_allow_0": 5.0, "pts_allow_1_6": 3.0}                          # another league's values, some not set
    assert points_allowed_credit(0, other) == 5.0 and points_allowed_credit(3, other) == 3.0 and points_allowed_credit(17, other) == 0.0
    assert points_allowed_credit(0, {}) == 0.0
