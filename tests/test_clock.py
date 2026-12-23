"""The run's clock (layout-checks 9.4.6.2): a fixed time reaches every made-at stamp the build writes, so a
layout snapshot rebuilt from the same records is the same file byte for byte."""

import json
from datetime import datetime, timezone

import pytest

from ffapp import clock

FIXED = datetime(2026, 12, 13, 15, 34, 29, tzinfo=timezone.utc)
STAMPS = ("generated_at", "built_at", "made_at")


@pytest.fixture(autouse=True)
def _real_clock(monkeypatch):
    monkeypatch.delenv(clock.ENV, raising=False)
    clock.set_now(None)
    yield
    clock.set_now(None)


def test_real_time_without_a_fixed_one():
    before = datetime.now(timezone.utc)
    assert before <= clock.now() <= datetime.now(timezone.utc)
    assert clock.now().tzinfo is not None


def test_a_set_time_wins():
    clock.set_now(FIXED)
    assert clock.now() == FIXED
    assert clock.stamp() == "2026-12-13T15:34:29+00:00"


def test_the_environment_sets_it(monkeypatch):
    monkeypatch.setenv(clock.ENV, "2026-12-13T15:34:29Z")
    assert clock.now() == FIXED


def test_fixed_block_restores_the_clock():
    with clock.fixed(FIXED):
        assert clock.now() == FIXED
    assert clock.now() != FIXED


def _stamps(value, path=""):
    if isinstance(value, dict):
        for k, v in value.items():
            if k in STAMPS:
                yield f"{path}.{k}", v
            yield from _stamps(v, f"{path}.{k}")
    elif isinstance(value, list):
        for v in value:
            yield from _stamps(v, f"{path}[]")


def test_every_export_stamp_uses_the_fixed_clock(seeded_store, dynasty_config, tmp_path):
    """With the clock fixed, every made-at stamp in every site file the export writes is that time."""
    from ffapp.export import export_site
    from tests.test_export import simulate_weeks

    with clock.fixed(FIXED):
        simulate_weeks(seeded_store, dynasty_config, [0, 1])
        out = tmp_path / "site-data"
        export_site(seeded_store, dynasty_config, out)
    found = {}
    for path in out.rglob("*.json"):
        for where, value in _stamps(json.loads(path.read_text(encoding="utf-8"))):
            found[f"{path.relative_to(out).as_posix()}{where}"] = value
    assert found, "the export writes made-at stamps"
    wrong = {k: v for k, v in found.items() if v != FIXED.isoformat(timespec="seconds")}
    assert not wrong, wrong
