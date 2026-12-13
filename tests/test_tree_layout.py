"""history-page 4.14.9.5.3.5.1: every trade tree of both leagues checked against the tree-line rule with the site's
own layout (site/next/tree-layout.js), outside a browser. The check is tests/js/tree_layout.test.mjs, run with
Node's built-in test runner; this wrapper runs it in the local pytest suite (docs/trades.md)."""

import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEST = ROOT / "tests" / "js" / "tree_layout.test.mjs"


def test_every_tree_laid_out():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is not installed, so the trade tree check (tests/js/tree_layout.test.mjs) cannot run")
    if not (ROOT / "site" / "data" / "index.json").exists():
        pytest.skip("site/data is not built (python -m ffapp build)")
    run = subprocess.run([node, "--test", str(TEST)], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=120)
    assert run.returncode == 0, run.stdout[-4000:] + run.stderr[-2000:]
