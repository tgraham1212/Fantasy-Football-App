"""Layout snapshots (layout-checks 9.4.6, docs/layout-check.md): the archive is the same bytes every time it is
written from the same files, and the structure check names the phase, file and key that changed."""

import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

from ffapp import layout_snapshot as ls


def _tree(root, extra=None):
    (root / "dynasty").mkdir(parents=True)
    (root / "index.json").write_text(json.dumps({"leagues": [{"key": "dynasty"}]}), encoding="utf-8")
    week = {"week": 15, "games": [{"key": "winners-r1-m1", "teams": [{"seed": 4}, {"seed": 5}]}]}
    week.update(extra or {})
    (root / "dynasty" / "week_15.json").write_text(json.dumps(week), encoding="utf-8")
    return root


def test_archive_bytes_repeat(tmp_path):
    src = _tree(tmp_path / "a")
    ls.write_archive(src, tmp_path / "one.tar.gz")
    ls.write_archive(src, tmp_path / "two.tar.gz")
    assert (tmp_path / "one.tar.gz").read_bytes() == (tmp_path / "two.tar.gz").read_bytes()


def test_archive_names_sorted_and_timeless(tmp_path):
    src = _tree(tmp_path / "a")
    ls.write_archive(src, tmp_path / "snap.tar.gz")
    with tarfile.open(tmp_path / "snap.tar.gz") as tar:
        members = tar.getmembers()
    names = [m.name for m in members]
    assert names == sorted(names) and "dynasty/week_15.json" in names
    assert all(m.mtime == 0 and m.uid == 0 and m.gid == 0 for m in members)


def test_archive_round_trip(tmp_path):
    src = _tree(tmp_path / "a")
    ls.write_archive(src, tmp_path / "snap.tar.gz")
    out = ls.extract_archive(tmp_path / "snap.tar.gz", tmp_path / "out")
    assert json.loads((out / "dynasty" / "week_15.json").read_text(encoding="utf-8"))["week"] == 15


def test_structure_folds_list_positions():
    paths = ls.structure({"games": [{"teams": [{"seed": 4}, {"seed": 5, "bye": True}]}]})
    assert paths == {"games", "games[]", "games[].teams", "games[].teams[]", "games[].teams[].seed", "games[].teams[].bye"}


def test_compare_names_phase_file_and_key(tmp_path):
    old = _tree(tmp_path / "old")
    new = _tree(tmp_path / "new", extra={"byes": [{"seed": 1}]})
    problems = ls.compare_trees(old, new, "playoffs")
    assert problems and all(p.startswith("playoffs | dynasty/week_15.json") for p in problems)
    assert any("byes" in p for p in problems)


def test_compare_ignores_values(tmp_path):
    old = _tree(tmp_path / "old")
    new = _tree(tmp_path / "new", extra={"week": 16})
    assert ls.compare_trees(old, new, "playoffs") == []


def test_compare_names_files_in_one_copy_only(tmp_path):
    old = _tree(tmp_path / "old")
    new = _tree(tmp_path / "new")
    (new / "redraft.json").write_text("{}", encoding="utf-8")
    assert ls.compare_trees(old, new, "regular-season") == ["regular-season | redraft.json | only in the new build"]


# -- the layout check's phases (9.4.6, 9.4.6.1) ----------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]


def _phases_of_collected(tmp_path) -> dict[str, str]:
    """Collect tests/layout without a browser and read each test's phase (conftest writes them on request)."""
    listing = tmp_path / "phases.txt"
    env = {k: v for k, v in os.environ.items() if k != "LAYOUT_SHARD"}
    env.update(LAYOUT_LIST_PHASES=str(listing), PROGRESS_SECONDS="0")
    run = subprocess.run([sys.executable, "-X", "utf8", "-m", "pytest", "tests/layout", "--collect-only", "-o", "addopts=", "-q",
                          "-p", "no:cacheprovider"], cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
    return dict(line.rsplit(" ", 1) for line in listing.read_text(encoding="utf-8").splitlines())


def test_every_named_phase_has_a_snapshot(tmp_path):
    """9.4.6.1: every phase a layout test names has pinned records and a snapshot archive."""
    from tests.layout import snapshot

    named = _phases_of_collected(tmp_path)
    assert len(named) > 100
    missing = {test: phase for test, phase in named.items() if phase not in snapshot.available()}
    assert not missing, missing


def test_unnamed_tests_get_the_regular_season(tmp_path):
    """9.4.6.1: a test that names no phase runs against the regular season; the bracket tests name the playoffs."""
    named = _phases_of_collected(tmp_path)
    assert named["tests/layout/test_next_season.py::test_standings"] == "regular-season"
    assert {phase for test, phase in named.items() if test.startswith("tests/layout/test_next_week_final.py::")} == {"playoffs"}


def test_site_copy_serves_the_snapshot():
    """9.4.6: the site the check serves holds the phase's snapshot as its data, stamped as a deploy stamps it,
    and nothing from the live build in site/data."""
    from tests.layout import snapshot

    for phase in sorted(snapshot.available()):
        copy = snapshot.site_copy(phase)
        with tarfile.open(snapshot.SNAPSHOTS / f"{phase}.tar.gz") as tar:
            names = sorted(m.name for m in tar.getmembers() if m.isfile())
            index = json.load(tar.extractfile("index.json"))
        served = sorted(p.relative_to(copy / "data").as_posix() for p in (copy / "data").rglob("*") if p.is_file())
        assert served == names, f"{phase}: the served data is exactly the snapshot"
        assert json.loads((copy / "data" / "index.json").read_text(encoding="utf-8")) == index
        assert (copy / "version.json").exists() and "__BUILD__" not in (copy / "index.html").read_text(encoding="utf-8")
        assert snapshot.snapshot_now(phase).isoformat(timespec="seconds") == index["last_refresh"]


# -- the structure check (9.4.6.3) -----------------------------------------------------------------------


def test_snapshots_match_the_code():
    """9.4.6.3: each phase's snapshot has the key structure today's build gives the same pinned records; a
    difference names the phase, the file and up to 10 keys, with the command that rebuilds the snapshot."""
    import pytest

    from tests.layout import snapshot

    phases = sorted(snapshot.available())
    assert phases, "no phase has a snapshot"
    entries = ls.load_phases(ROOT)
    absent = [p for p in phases if not ls.has_commit(ROOT, entries[p]["records"])]
    if absent:
        pytest.skip("pinned records not in this clone (git fetch origin <commit>): "
                    + ", ".join(f"{p} {entries[p]['records'][:10]}" for p in absent))
    problems = []
    for phase in phases:
        found = ls.check(ROOT, phase)
        if found:
            problems += found + [f"the snapshot is out of step with the code: run {ls.REBUILD.format(phase=phase)}"]
    assert not problems, "\n".join(problems)
