"""A Player's stat line for a week: the stats that score in a league, and nothing else.

The line is an ordered list of ``[key, amount]`` pairs: every stat to which the league's scoring gives a
value other than 0 and of which the Player has an amount other than 0 (week-files 2.11.6). Bonuses
(``bonus_*``) and Sleeper's precomputed totals are left out. A defence's points allowed are scored by
bracket (``pts_allow_7_13`` = 1); the line carries one ``pts_allow`` item with the number instead, 0
included (2.11.6.1). ``line_points`` plus ``bonus_points`` equals the Player's points once his game is
final (2.11.6.2), which is the check that the line is complete.
"""

from __future__ import annotations

from ffapp.scoring import POINTS_ALLOWED_BRACKETS, PRECOMPUTED_KEYS, points_allowed_credit

POINTS_ALLOWED = "pts_allow"
BRACKET_KEYS = frozenset(key for _, key in POINTS_ALLOWED_BRACKETS)

# One fixed order: passing, rushing, receiving, turnovers, kicking, defence. A scoring key not listed
# here follows in alphabetical order, so a new league setting never drops a stat from the line.
ORDER = (
    "pass_yd", "pass_td", "pass_int", "pass_2pt",
    "rush_yd", "rush_td", "rush_2pt",
    "rec", "rec_yd", "rec_td", "rec_2pt",
    "fum_lost", "fum_rec_td",
    "fgm_0_19", "fgm_20_29", "fgm_30_39", "fgm_40_49", "fgm_50p", "fgm_yds", "fgmiss", "xpm", "xpmiss",
    "sack", "int", "fum_rec", "ff", "def_td", "def_st_td", "st_td", "safe", "blk_kick",
    "def_st_ff", "def_st_fum_rec", "st_ff", "st_fum_rec",
    POINTS_ALLOWED,
)
_RANK = {key: i for i, key in enumerate(ORDER)}


def is_bonus(key: str) -> bool:
    return key.startswith("bonus_")


def _amount(value) -> float | int:
    number = round(float(value), 2)
    return int(number) if number == int(number) else number


def stat_line(stats: dict | None, scoring: dict[str, float]) -> list[list]:
    """The ordered ``[key, amount]`` pairs of one stat record under one league's scoring."""
    if not stats:
        return []
    line: dict[str, float | int] = {}
    scores_allowed = any(scoring.get(key) for key in BRACKET_KEYS)  # a bracket worth 0 still shows the number
    brackets = False
    for key, value in stats.items():
        if value is None:
            continue
        if key in BRACKET_KEYS:
            brackets = brackets or (scores_allowed and bool(float(value)))
            continue
        if key in PRECOMPUTED_KEYS or is_bonus(key) or not scoring.get(key):
            continue
        if float(value):
            line[key] = _amount(value)
    if brackets:  # the number allowed in place of its bracket, 0 included
        line[POINTS_ALLOWED] = _amount(stats.get(POINTS_ALLOWED) or 0.0)
    return [[key, line[key]] for key in sorted(line, key=lambda k: (_RANK.get(k, len(ORDER)), k))]


def line_points(line: list[list], scoring: dict[str, float]) -> float:
    """Fantasy points of the stats on a line; the points-allowed item scores through its bracket."""
    total = 0.0
    for key, amount in line:
        total += points_allowed_credit(float(amount), scoring) if key == POINTS_ALLOWED else float(amount) * float(scoring.get(key) or 0.0)
    return total


def bonus_points(stats: dict | None, scoring: dict[str, float]) -> float:
    """Fantasy points of the bonuses a stat record earned, which the line leaves out."""
    return sum(float(value) * float(scoring.get(key) or 0.0) for key, value in (stats or {}).items() if is_bonus(key) and value is not None)
