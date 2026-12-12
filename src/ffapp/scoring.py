"""Turn a projected (or actual) stat line into fantasy points under league scoring."""

from __future__ import annotations

# Sleeper's own precomputed totals for standard formats. They are ignored when
# scoring so that each league's actual settings decide the points. Note that
# DEF bucket keys such as ``pts_allow_14_20`` also start with ``pts_`` and ARE
# real scoring categories, so only these exact keys are excluded.
PRECOMPUTED_KEYS = frozenset({"pts_ppr", "pts_half_ppr", "pts_std"})


def projected_points(stats: dict | None, scoring: dict[str, float]) -> float:
    """Dot product of a stat line with the league's scoring settings.

    Keys present in only one side contribute nothing; precomputed totals are skipped.
    """
    if not stats:
        return 0.0
    total = 0.0
    for key, value in stats.items():
        if key in PRECOMPUTED_KEYS or value is None:
            continue
        weight = scoring.get(key)
        if weight:
            total += float(value) * float(weight)
    return total


# A defence's points-allowed brackets: (the most points allowed that still earn it, the scoring key).
POINTS_ALLOWED_BRACKETS = ((0, "pts_allow_0"), (6, "pts_allow_1_6"), (13, "pts_allow_7_13"), (20, "pts_allow_14_20"),
                           (27, "pts_allow_21_27"), (34, "pts_allow_28_34"), (None, "pts_allow_35p"))


def points_allowed_credit(allowed: float, scoring: dict[str, float]) -> float:
    """The points a defence holds for the points it has allowed so far, from the league's own scoring settings
    (10 for none allowed in both of this repo's leagues, falling to -4 for 35 or more); a value the league
    does not set counts as 0 (live-scoring 1.1.12.5.2)."""
    for most, key in POINTS_ALLOWED_BRACKETS:
        if most is None or allowed <= most:
            return float(scoring.get(key) or 0.0)
    return 0.0


def record_points(record: dict | None, scoring: dict[str, float]) -> float:
    """Projected points for a stored projection record; a missing record counts as 0, and so does
    one whose points total the source has withdrawn (the Player was ruled out; player-projections 6.3.6.1)."""
    if record is None or record.get("withdrawn_at"):
        return 0.0
    return projected_points(record.get("stats"), scoring)
