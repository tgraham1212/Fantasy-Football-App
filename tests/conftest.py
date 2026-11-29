import copy

import pytest

from ffapp.config import Config, LeagueConfig
from ffapp.projections import upsert_week
from ffapp.sleeper import SleeperClient
from ffapp.store import Store
from ffapp.sync import sync_league
from tests.fixtures import DYNASTY, FixtureSession, load

pytest_plugins = ["tests.progress"]  # a progress line about once a minute on long runs

DYNASTY_CFG = LeagueConfig(key="dynasty", league_id=DYNASTY["2026"], name="Taco Tuesdays")


@pytest.fixture
def dynasty_config():
    return Config(leagues={"dynasty": DYNASTY_CFG})


@pytest.fixture
def seeded_store(tmp_path):
    """A store with the dynasty league synced from fixtures and 2026 projections for every week.

    The 2025 week-1 projections fixture is reused for each 2026 week (season/week
    rewritten), which is enough for lineups and simulations to have real-looking inputs.
    """
    store = Store(tmp_path / "data")
    sync_league(SleeperClient(FixtureSession(), min_interval=0, sleep=lambda s: None), store, DYNASTY_CFG)
    rows = load("projections/2025/1.json")
    for week in range(1, 18):
        reused = copy.deepcopy(rows)
        for row in reused:
            row["season"] = "2026"
            row["week"] = week
        upsert_week(store, "2026", week, reused)
    return store


# -- layout shards (layout-checks 9.4.3.3) --------------------------------------------------------
# The code-push workflow splits the browser layout check across parallel jobs: LAYOUT_SHARD=k/N keeps
# every Nth test under tests/layout/ (round robin over the collected order), so the N jobs together
# run each layout test exactly once. Unset, every test runs, as on a laptop. Other tests are untouched.


def layout_shard(value: str | None) -> tuple[int, int] | None:
    """(k, N) from "k/N", None when unset; raises UsageError on anything malformed."""
    if value is None or not value.strip():
        return None
    try:
        k, n = (int(part) for part in value.strip().split("/"))
    except ValueError:
        raise pytest.UsageError(f"LAYOUT_SHARD must look like k/N (for example 2/8), got {value!r}") from None
    if not (n >= 1 and 1 <= k <= n):
        raise pytest.UsageError(f"LAYOUT_SHARD {value!r} is out of range: k must be between 1 and N")
    return k, n


def pytest_configure(config):
    import os

    # checked before collection, so a malformed value stops the run before anything is collected
    config.layout_shard = layout_shard(os.environ.get("LAYOUT_SHARD"))


def pytest_collection_modifyitems(config, items):
    shard = getattr(config, "layout_shard", None)
    if shard is None:
        return
    k, n = shard
    layout = [item for item in items if "tests/layout/" in item.nodeid.replace("\\", "/")]
    dropped = [item for i, item in enumerate(layout) if i % n != k - 1]
    gone = {id(item) for item in dropped}
    items[:] = [item for item in items if id(item) not in gone]
    config.hook.pytest_deselected(items=dropped)
