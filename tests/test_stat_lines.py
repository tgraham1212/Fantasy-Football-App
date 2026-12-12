"""The stat line rule (week-files 2.11.6): scoring stats only, a defence's points allowed, agreement with the points."""

import pytest

from ffapp.scoring import projected_points
from ffapp.stat_lines import bonus_points, line_points, stat_line

DYNASTY = {
    "pass_yd": 0.04, "pass_td": 4.0, "pass_int": -2.0, "pass_2pt": 2.0,
    "rush_yd": 0.1, "rush_td": 6.0, "rush_2pt": 2.0,
    "rec": 0.5, "rec_yd": 0.1, "rec_td": 6.0, "rec_2pt": 2.0, "fum_lost": -2.0,
    "bonus_rec_yd_100": 2.0, "bonus_rush_yd_100": 2.0, "bonus_pass_yd_300": 2.0,
    "sack": 1.0, "int": 2.0, "fum_rec": 2.0, "def_td": 6.0, "safe": 2.0,
    "pts_allow_0": 10.0, "pts_allow_1_6": 7.0, "pts_allow_7_13": 4.0, "pts_allow_14_20": 1.0,
    "pts_allow_21_27": 0.0, "pts_allow_28_34": -1.0, "pts_allow_35p": -4.0,
}
REDRAFT = {**{k: v for k, v in DYNASTY.items() if not k.startswith("bonus_")}, "fgm_yds": 0.1, "xpm": 1.0}


def test_line_holds_scoring_stats_only():
    # the receiver: targets and snaps do not score, so they stay off the line
    receiver = {"rec_tgt": 9.0, "rec": 2.0, "rec_yd": 14.0, "off_snp": 56.0, "rec_td": 0.0, "pts_ppr": 3.4, "pts_half_ppr": 2.4}
    assert stat_line(receiver, DYNASTY) == [["rec", 2], ["rec_yd", 14]]
    # a bonus is left out, in the league that scores it
    big_day = {"rec": 12.0, "rec_yd": 172.0, "bonus_rec_yd_100": 1.0}
    assert stat_line(big_day, DYNASTY) == [["rec", 12], ["rec_yd", 172]]
    # a stat scored in one league only: field goal yards and extra points count in redraft
    kicker = {"fgm": 3.0, "fgm_yds": 112.0, "fgm_40_49": 1.0, "xpm": 3.0, "fga": 3.0}
    assert stat_line(kicker, REDRAFT) == [["fgm_yds", 112], ["xpm", 3]]
    assert stat_line(kicker, DYNASTY) == []
    # one fixed order whatever the record's own order, and a fraction kept
    back = {"rec_td": 1.0, "rec_yd": 21.0, "fum_lost": 1.0, "rec": 2.0, "rush_yd": 52.0}
    assert [k for k, _ in stat_line(back, DYNASTY)] == ["rush_yd", "rec", "rec_yd", "rec_td", "fum_lost"]
    assert stat_line({"sack": 2.5}, DYNASTY) == [["sack", 2.5]]
    # no record, or nothing that scores: no line
    assert stat_line(None, DYNASTY) == [] and stat_line({"off_snp": 40.0}, DYNASTY) == []


def test_line_keeps_a_scoring_stat_it_has_no_place_for():
    scoring = {**DYNASTY, "kr_yd": 0.05, "aaa_new": 1.0}
    line = stat_line({"rush_yd": 10.0, "kr_yd": 40.0, "aaa_new": 2.0}, scoring)
    assert line == [["rush_yd", 10], ["aaa_new", 2], ["kr_yd", 40]]


def test_defence_line_carries_points_allowed():
    seven = {"sack": 2.0, "int": 1.0, "pts_allow": 7.0, "pts_allow_7_13": 1.0, "yds_allow": 193.0, "tkl": 53.0}
    assert stat_line(seven, DYNASTY) == [["sack", 2], ["int", 1], ["pts_allow", 7]]
    # a shutout so far: 0 allowed still shows, whether or not the source sends the number
    assert stat_line({"pts_allow_0": 1.0}, DYNASTY) == [["pts_allow", 0]]
    assert stat_line({"pts_allow_0": 1.0, "pts_allow": 0.0}, DYNASTY) == [["pts_allow", 0]]
    # the bracket that scores 0 in this league still shows the number allowed
    assert stat_line({"sack": 1.0, "pts_allow": 24.0, "pts_allow_21_27": 1.0}, DYNASTY) == [["sack", 1], ["pts_allow", 24]]
    # a Player who is not a defence carries no points allowed
    assert stat_line({"rush_yd": 30.0}, DYNASTY) == [["rush_yd", 30]]


@pytest.mark.parametrize("stats, scoring", [
    ({"rush_yd": 85.0, "rec": 3.0, "rec_yd": 33.0, "rec_td": 1.0, "rush_att": 20.0}, DYNASTY),
    ({"rec": 12.0, "rec_yd": 172.0, "bonus_rec_yd_100": 1.0, "rec_tgt": 15.0}, DYNASTY),
    ({"pass_yd": 315.0, "pass_int": 2.0, "pass_2pt": 1.0, "rush_yd": 26.0, "bonus_pass_yd_300": 1.0}, DYNASTY),
    ({"sack": 4.0, "int": 1.0, "fum_rec": 1.0, "pts_allow": 17.0, "pts_allow_14_20": 1.0}, DYNASTY),
    ({"sack": 3.0, "int": 2.0, "def_td": 1.0, "pts_allow": 9.0, "pts_allow_7_13": 1.0}, REDRAFT),
    ({"fgm_yds": 112.0, "xpm": 3.0, "fgm": 3.0}, REDRAFT),
    ({"rec": 3.0, "rec_yd": 64.0, "rec_td": 1.0, "fum_lost": 1.0}, REDRAFT),
])
def test_final_lines_agree_with_the_points(stats, scoring):
    """The stats on the line plus the bonuses come to the Player's points, to 0.05 (2.11.6.2)."""
    points = projected_points(stats, scoring)  # how the source's stat line scores under the league
    assert line_points(stat_line(stats, scoring), scoring) + bonus_points(stats, scoring) == pytest.approx(points, abs=0.05)
    if any(k.startswith("bonus_") for k in stats):
        assert bonus_points(stats, scoring) > 0 and line_points(stat_line(stats, scoring), scoring) < points
