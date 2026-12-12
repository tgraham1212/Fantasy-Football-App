import copy
import hashlib
from datetime import datetime, timezone

import pytest

from ffapp.projections import (
    ProjectionsError,
    clear_played_marks,
    fetch_week,
    is_projection,
    is_withdrawn,
    refresh_projections,
    refresh_season,
    upsert_week,
    validate_rows,
)
from ffapp.sleeper import SleeperClient, SleeperError
from ffapp.store import Store
from tests.fixtures import FixtureSession, load

ROWS = load("projections/2025/1.json")
PROJECTED = [r for r in ROWS if is_projection(r)]


def make_client(overrides=None):
    return SleeperClient(FixtureSession(overrides), min_interval=0, sleep=lambda s: None)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


# -- 3.1 source function and shape checks -------------------------------------


def test_fetch_week_accepts_fixture():
    rows = fetch_week(make_client(), "2025", 1)
    assert len(rows) == len(ROWS)
    assert sum(is_projection(r) for r in rows) == len(PROJECTED)


@pytest.mark.parametrize(
    "payload, message",
    [
        ({"rows": []}, "expected a list"),
        ([{"player_id": "1", "season": "2025", "week": 1}], "missing stats"),
        ([{"player_id": "1", "season": "2025", "week": 1, "stats": None}], "stats is not an object"),
        (["nope"], "not an object"),
        ([{"player_id": "1", "season": "2024", "week": 1, "stats": {}}], "is for 2024"),
    ],
)
def test_validate_rejects_bad_shapes(payload, message):
    with pytest.raises(ProjectionsError, match=message):
        validate_rows(payload, "2025", 1)


def test_source_errors_write_nothing(tmp_path):
    store = Store(tmp_path)
    # non-list body
    report = refresh_season(make_client({"projections/2025/1.json": {"rows": []}}), store, "2025", weeks=[1])
    assert not report.ok and "expected a list" in report.errors[0]
    # missing stats on a row
    bad = copy.deepcopy(ROWS)
    del bad[0]["stats"]
    report = refresh_season(make_client({"projections/2025/1.json": bad}), store, "2025", weeks=[1])
    assert not report.ok and "missing stats" in report.errors[0]
    # HTTP error
    report = refresh_season(make_client({"projections/2025/1.json": 500}), store, "2025", weeks=[1])
    assert not report.ok and "HTTP 500" in report.errors[0]
    assert not (tmp_path / "projections").exists(), "nothing was written"


def test_a_failing_week_blocks_the_whole_season_write(tmp_path):
    store = Store(tmp_path)
    # week 1 is fine, week 2 404s (no fixture): nothing is written for the season
    report = refresh_season(make_client(), store, "2025", weeks=[1, 2])
    assert not report.ok and "week 2" in report.errors[0]
    assert not store.projections_path("2025", 1).exists()


# -- 3.2 upsert ----------------------------------------------------------------


def test_upsert_drops_adp_only_rows_and_stores_records(tmp_path):
    store = Store(tmp_path)
    result = upsert_week(store, "2025", 1, ROWS)
    assert result.added == len(PROJECTED) and result.dropped == len(ROWS) - len(PROJECTED) and result.written
    stored = store.read_projections("2025", 1)
    assert len(stored) == len(PROJECTED)
    record = stored[str(PROJECTED[0]["player_id"])]
    assert record["stats"] == PROJECTED[0]["stats"]
    for key in ("position", "team", "opponent", "date", "company", "last_modified"):
        assert record[key] is not None, key
    assert record["date"] == PROJECTED[0]["date"]


# -- withdrawn Projections (6.3.6): Sleeper removes the total of a Player who is ruled out ------------------

SATURDAY = datetime(2025, 9, 6, 21, 30, tzinfo=timezone.utc)


def _without_total(row: dict, later: int = 1000) -> dict:
    """The row as Sleeper returns it for a Player ruled out: the ADP keys stay, the points totals go."""
    out = copy.deepcopy(row)
    out["stats"] = {"adp_dd_ppr": 1000.0}
    out["last_modified"] = int(row.get("last_modified") or 0) + later
    return out


def test_row_without_a_total_marks_the_stored_projection(tmp_path):
    """6.3.6: the stored Projection is kept and marked withdrawn with the time of the refresh."""
    store = Store(tmp_path)
    upsert_week(store, "2025", 1, ROWS)
    pid = str(PROJECTED[0]["player_id"])
    before = store.read_projections("2025", 1)[pid]
    rows = [_without_total(r) if str(r["player_id"]) == pid else r for r in ROWS]
    result = upsert_week(store, "2025", 1, rows, now=SATURDAY)
    after = store.read_projections("2025", 1)
    assert result.withdrawn == 1 and result.written and len(after) == len(PROJECTED)
    assert after[pid] == {**before, "withdrawn_at": "2025-09-06T21:30:00Z"} and is_withdrawn(after[pid])
    assert sum(is_withdrawn(r) for r in after.values()) == 1
    # a Player never stored gets no record, and the same answer a second time writes nothing
    path = store.projections_path("2025", 1)
    stamp = digest(path)
    again = upsert_week(store, "2025", 1, rows, now=datetime(2025, 9, 7, 12, 0, tzinfo=timezone.utc))
    assert again.withdrawn == 0 and not again.written and digest(path) == stamp


def test_total_returned_again_clears_the_mark(tmp_path):
    """6.3.6.2: a total coming back is stored and the mark is cleared, with new values or the same ones."""
    store = Store(tmp_path)
    upsert_week(store, "2025", 1, ROWS)
    first, second = PROJECTED[0], PROJECTED[1]
    rows = [_without_total(r) if r is first or r is second else r for r in ROWS]
    assert upsert_week(store, "2025", 1, rows, now=SATURDAY).withdrawn == 2
    back = copy.deepcopy(first)
    back["stats"] = {**first["stats"], "pts_half_ppr": 7.2}
    back["last_modified"] = int(first["last_modified"]) + 5000
    result = upsert_week(store, "2025", 1, [back if r is first else r for r in ROWS], now=SATURDAY)
    after = store.read_projections("2025", 1)
    assert result.restored == 2 and result.written and not any(is_withdrawn(r) for r in after.values())
    assert after[str(first["player_id"])]["stats"]["pts_half_ppr"] == 7.2
    assert after[str(second["player_id"])]["stats"] == second["stats"]          # the same values: only the mark went


def test_mark_cleared_for_a_player_who_played(tmp_path):
    """6.3.6.3: a withdrawn mark on a Player with a game played that week is cleared when his stats are stored,
    and a later refresh does not mark him again."""
    store = Store(tmp_path)
    upsert_week(store, "2025", 1, ROWS)
    played, sat = str(PROJECTED[0]["player_id"]), str(PROJECTED[1]["player_id"])
    rows = [_without_total(r) if str(r["player_id"]) in (played, sat) else r for r in ROWS]
    upsert_week(store, "2025", 1, rows, now=SATURDAY)
    store.write_stats("2025", 1, {played: {"player_id": played, "stats": {"gp": 1.0, "pts_half_ppr": 4.0}}})
    assert clear_played_marks(store, "2025", 1) == 1
    after = store.read_projections("2025", 1)
    assert not is_withdrawn(after[played]) and is_withdrawn(after[sat])
    assert after[played]["stats"] == PROJECTED[0]["stats"]
    assert clear_played_marks(store, "2025", 1) == 0
    again = upsert_week(store, "2025", 1, rows, now=SATURDAY)
    assert again.withdrawn == 0 and not again.written and not is_withdrawn(store.read_projections("2025", 1)[played])


def test_record_without_a_date_still_loads(tmp_path):
    store = Store(tmp_path)
    rows = copy.deepcopy(PROJECTED[:1])
    rows[0].pop("date", None)
    upsert_week(store, "2025", 1, rows)
    assert store.read_projections("2025", 1)[str(rows[0]["player_id"])]["date"] is None


def test_upsert_unchanged_when_same_version(tmp_path):
    store = Store(tmp_path)
    upsert_week(store, "2025", 1, ROWS)
    before = digest(store.projections_path("2025", 1))
    result = upsert_week(store, "2025", 1, copy.deepcopy(ROWS))
    assert result.unchanged == len(PROJECTED) and result.added == 0 and result.updated == 0
    assert not result.written and digest(store.projections_path("2025", 1)) == before


def test_upsert_replaces_only_newer_versions(tmp_path):
    store = Store(tmp_path)
    upsert_week(store, "2025", 1, ROWS)
    newer = copy.deepcopy(PROJECTED[0])
    newer["last_modified"] += 1000
    newer["stats"]["pts_half_ppr"] = 99.9
    older = copy.deepcopy(PROJECTED[1])
    older["last_modified"] -= 1000
    older["stats"]["pts_half_ppr"] = -1.0
    result = upsert_week(store, "2025", 1, [newer, older])
    assert result.updated == 1 and result.unchanged == 1
    stored = store.read_projections("2025", 1)
    assert stored[str(newer["player_id"])]["stats"]["pts_half_ppr"] == 99.9
    assert stored[str(older["player_id"])]["stats"] == PROJECTED[1]["stats"]
    assert len(stored) == len(PROJECTED), "players missing from the response are kept"


def test_upsert_empty_response_leaves_file_untouched(tmp_path):
    store = Store(tmp_path)
    upsert_week(store, "2025", 1, ROWS)
    before = digest(store.projections_path("2025", 1))
    assert not upsert_week(store, "2025", 1, []).written
    adp_only = [r for r in ROWS if not is_projection(r)]
    assert not upsert_week(store, "2025", 1, adp_only).written
    assert digest(store.projections_path("2025", 1)) == before


def test_upsert_empty_response_for_new_week_creates_nothing(tmp_path):
    store = Store(tmp_path)
    upsert_week(store, "2025", 7, [])
    assert not store.projections_path("2025", 7).exists()


# -- refresh scope ---------------------------------------------------------------


def test_refresh_requires_synced_seasons(tmp_path):
    report = refresh_projections(make_client(), Store(tmp_path), ["dynasty"])
    assert not report.ok and "run `ffapp sync` first" in report.errors[0]


def test_upsert_ignores_a_touched_but_unchanged_record(tmp_path):
    """Sleeper bumps last_modified without changing values: not a new record, nothing written."""
    store = Store(tmp_path)
    upsert_week(store, "2025", 1, ROWS)
    before = digest(store.projections_path("2025", 1))
    touched = copy.deepcopy(ROWS)
    for row in touched:
        row["last_modified"] = int(row.get("last_modified") or 0) + 1000
    result = upsert_week(store, "2025", 1, touched)
    assert result.updated == 0 and not result.written and digest(store.projections_path("2025", 1)) == before
