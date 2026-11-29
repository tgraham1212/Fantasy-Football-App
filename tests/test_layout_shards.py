"""Layout shards (layout-checks 9.4.3.3): LAYOUT_SHARD=k/N splits the browser layout check across the
code-push workflow's parallel jobs; together the shards run every layout test exactly once."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def collected(shard: str | None) -> tuple[int, list[str]]:
    env = {k: v for k, v in os.environ.items() if k != "LAYOUT_SHARD"}
    if shard is not None:
        env["LAYOUT_SHARD"] = shard
    env["PROGRESS_SECONDS"] = "0"
    run = subprocess.run([sys.executable, "-X", "utf8", "-m", "pytest", "tests/layout", "--collect-only", "-o", "addopts=", "-q", "-p", "no:cacheprovider"],
                         cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8")
    ids = [line.strip() for line in run.stdout.splitlines() if line.startswith("tests/layout/") and "::" in line]
    return run.returncode, ids


@pytest.mark.parametrize("n", [4, 9])
def test_shards_cover_every_test_once(n):
    code, whole = collected(None)
    assert code == 0 and len(whole) > 100, "the unsharded layout check collects every test"
    seen = []
    for k in range(1, n + 1):
        code, part = collected(f"{k}/{n}")
        assert code == 0 and part, f"shard {k}/{n} collects tests"
        seen += part
    assert len(seen) == len(set(seen)), "no layout test runs in two shards"
    assert sorted(seen) == sorted(whole), "every layout test runs in one shard"


@pytest.mark.parametrize("bad", ["0/4", "5/4", "x", "2/"])
def test_malformed_shard_is_refused(bad):
    code, ids = collected(bad)
    assert code != 0 and not ids, f"LAYOUT_SHARD={bad!r} must stop the run, not run nothing"
