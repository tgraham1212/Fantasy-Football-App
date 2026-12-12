"""The hot run (docs/refresh-modes.md): one bundle, the data folder untouched."""
import base64
import json
from datetime import datetime, timezone

from ffapp.cli import main
from ffapp.config import load_config
from ffapp.hot import bundle_meta, content_hash, run_hot
from tests.test_refresh import client, projections_for_2026, run, stats_for_2026, tree_digest, write_config


def refreshed(tmp_path):
    cfg = write_config(tmp_path)
    assert run(tmp_path, cfg, "refresh", overrides={**projections_for_2026(), **stats_for_2026()}) == 0
    return cfg


def test_hot_run_builds_one_bundle_and_leaves_data_unchanged(tmp_path):
    cfg = refreshed(tmp_path)
    before = tree_digest(tmp_path / "data")
    now = datetime(2026, 11, 16, 20, tzinfo=timezone.utc)
    result = run_hot(client({**projections_for_2026(), **stats_for_2026()}), load_config(cfg), tmp_path / "data", runs=500, now=now)
    assert tree_digest(tmp_path / "data") == before, "the hot run works on a scratch copy"
    bundle = result.bundle
    assert bundle["generated_at"] == "2026-11-16T20:00:00+00:00" and bundle["week"] == 10 and bundle["season"] == "2026"
    assert set(bundle["files"]) == {"dynasty.json", "dynasty/games/index.json", "dynasty/games/week_10.json", "dynasty/leaders.json"}
    assert bundle["files"]["dynasty.json"]["teams"], "the league forecast as the page reads it"
    assert bundle["files"]["dynasty/games/week_10.json"]["games"]
    assert bundle["games"] and all(k.startswith("2026-10-") and "@" in k for k in bundle["games"])
    assert set(bundle["games"].values()) <= {"scheduled", "in_progress", "final"}
    assert bundle["hash"] == content_hash(bundle)


def test_bundle_carries_the_leaders(tmp_path):
    """live-refresh 5.2.3.2: the bundle carries the league's leaders file, built from the week's stat lines."""
    cfg = refreshed(tmp_path)
    now = datetime(2026, 11, 16, 20, tzinfo=timezone.utc)
    result = run_hot(client({**projections_for_2026(), **stats_for_2026()}), load_config(cfg), tmp_path / "data", runs=500, now=now)
    leaders = result.bundle["files"]["dynasty/leaders.json"]
    assert leaders["season"] == "2026" and leaders["current_week"] == 10
    assert leaders["weeks"] and all(int(w) <= 10 for w in leaders["weeks"]), "the stored weeks' lists up to the current week"
    assert leaders["season_top"]["QB"], "and the season's"
    assert all(len(rows) <= 5 for rows in leaders["season_top"].values())


def test_content_hash_ignores_times_and_meta_fits_the_relay():
    bundle = {"generated_at": "a", "games": {"2026-11-NYJ@NE": "final"}, "files": {"x.json": {"generated_at": "a", "teams": [1]}}}
    later = {**bundle, "generated_at": "b", "files": {"x.json": {"generated_at": "b", "teams": [1]}}}
    assert content_hash(bundle) == content_hash(later)
    assert content_hash(bundle) != content_hash({**bundle, "files": {"x.json": {"teams": [2]}}})
    many = {"hash": "h", "generated_at": "2026-11-22T18:00:00+00:00",
            "games": {f"2026-11-T{i:02d}X@T{i:02d}Y": "in_progress" for i in range(16)}}
    meta = bundle_meta(many)
    decoded = json.loads(base64.b64decode(meta))
    assert decoded["g"]["2026-11-T00X@T00Y"] == "i" and len(json.dumps(decoded)) < 1024


def test_unchanged_bundle_gets_a_heartbeat_every_five_minutes():
    """next-site 9.9.9.1: the same content hashes the same within a 5-minute slot, and differently in
    the next slot, so the relay stores it again and the scoreboard's read time stays fresh."""
    def at(t):
        return {"generated_at": t, "games": {"2026-11-NYJ@NE": "in_progress"},
                "files": {"w.json": {"nfl": {"fetched_at": t, "games": []}, "teams": [1]}}}
    assert content_hash(at("2026-11-26T20:01:00+00:00")) == content_hash(at("2026-11-26T20:04:30+00:00"))
    assert content_hash(at("2026-11-26T20:04:30+00:00")) != content_hash(at("2026-11-26T20:05:10+00:00"))


def test_hot_command_writes_the_bundle_and_its_meta(tmp_path, capsys):
    cfg = refreshed(tmp_path)
    out = tmp_path / "live.json"
    argv = ["--config", str(cfg), "--data", str(tmp_path / "data"), "--site-data", str(tmp_path / "site-data"), "hot", "--out", str(out), "--runs", "300"]
    assert main(argv, client=client({**projections_for_2026(), **stats_for_2026()})) == 0
    bundle = json.loads(out.read_text(encoding="utf-8"))
    meta = json.loads(base64.b64decode((tmp_path / "live.json.meta").read_text(encoding="ascii")))
    assert meta["h"] == bundle["hash"] and meta["t"] == bundle["generated_at"]


NOW = datetime(2026, 11, 16, 20, tzinfo=timezone.utc)


def week_ten_stats():
    """The source's answer for the current week: the fixture's played rows, arriving after the cold run."""
    rows = [dict(r, season="2026", week=10) for r in stats_for_2026()["stats/2026/1.json"]]
    return {"stats/2026/10.json": rows}


def played_rows(bundle):
    week = bundle["files"]["dynasty/games/week_10.json"]
    return [r for g in week["games"] for t in g["teams"] for r in t.get("lineup", []) + t.get("bench", []) if r.get("status") in ("in_progress", "final")]


def test_hot_run_reads_the_weeks_stats(tmp_path):
    """live-refresh 5.2.5: stats that reach the source after the last cold run are on the bundle's rows,
    and the data folder stays as the cold run left it (5.2.1)."""
    cfg = refreshed(tmp_path)  # the cold run stored no stats for week 10
    before = tree_digest(tmp_path / "data")
    stale = run_hot(client({**projections_for_2026(), **stats_for_2026()}), load_config(cfg), tmp_path / "data", runs=300, now=NOW)
    assert played_rows(stale.bundle) and not any(r.get("stats") for r in played_rows(stale.bundle))
    fresh = run_hot(client({**projections_for_2026(), **stats_for_2026(), **week_ten_stats()}), load_config(cfg), tmp_path / "data", runs=300, now=NOW)
    with_lines = [r for r in played_rows(fresh.bundle) if r.get("stats")]
    assert with_lines and all(isinstance(k, str) and amount != 0 or k == "pts_allow" for r in with_lines for k, amount in r["stats"])
    assert any(note.startswith("stats    week 10:") and " added" in note for note in fresh.notes)
    assert tree_digest(tmp_path / "data") == before, "the stats are read into the scratch copy only"


def test_hot_run_survives_a_stats_failure(tmp_path):
    """live-refresh 5.2.5.1: the stats source failing, or returning nothing, leaves the bundle written with
    the stat lines of the stats last stored."""
    cfg = refreshed(tmp_path)
    for answer in (503, []):
        result = run_hot(client({**projections_for_2026(), **stats_for_2026(), "stats/2026/10.json": answer}), load_config(cfg), tmp_path / "data", runs=300, now=NOW)
        assert result.bundle["files"]["dynasty/games/week_10.json"]["games"] and result.bundle["hash"]
        assert any("stat lines from the stats last stored" in note for note in result.notes)
    # stats the cold run stored are still used when the hot run's own read fails
    from ffapp.stats import upsert_week
    from ffapp.store import Store

    upsert_week(Store(tmp_path / "data"), "2026", 10, week_ten_stats()["stats/2026/10.json"])
    result = run_hot(client({**projections_for_2026(), **stats_for_2026(), "stats/2026/10.json": 503}), load_config(cfg), tmp_path / "data", runs=300, now=NOW)
    assert any(r.get("stats") for r in played_rows(result.bundle))
