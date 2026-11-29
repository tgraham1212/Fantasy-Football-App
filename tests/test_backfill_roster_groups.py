"""The one-time roster-groups backfill picks the roster as it stood at each week's end."""

import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from backfill_roster_groups import pick_commit  # noqa: E402


def utc(*args):
    return datetime(*args, tzinfo=timezone.utc)


COMMITS = [("a", utc(2026, 11, 13, 20, 44)), ("b", utc(2026, 11, 15, 17)), ("c", utc(2026, 11, 18, 9))]


def test_last_commit_at_or_before_the_week_end():
    assert pick_commit(COMMITS, utc(2026, 11, 17, 13, 15)) == "b"  # week 10 ends between b and c
    assert pick_commit(COMMITS, utc(2026, 11, 15, 17)) == "b"  # a commit at the cut-off counts
    assert pick_commit(COMMITS, utc(2026, 11, 30)) == "c"


def test_no_commit_before_the_history_starts():
    assert pick_commit(COMMITS, utc(2026, 11, 10, 13, 15)) is None  # week 9: unknown, left without groups
    assert pick_commit([], utc(2026, 11, 30)) is None
