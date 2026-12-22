"""The refresh workflows keep to docs/refresh-modes.md: the hot run never commits or deploys, the
cold run commits and deploys only on change, and every workflow carries the same rebuilt paths."""
from pathlib import Path

import yaml

from ffapp.store import DERIVED_PATHS

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
ACTIONS = WORKFLOWS.parent / "actions"


def load(name):
    return yaml.safe_load((WORKFLOWS / name).read_text(encoding="utf-8"))


def steps(name, job):
    return load(name)["jobs"][job]["steps"]


def text(step):
    return str(step.get("run", "")) + str(step.get("uses", "")) + str(step.get("with", ""))


def test_hot_run_never_commits_pushes_or_deploys():
    wf = load("hot.yml")
    assert wf["permissions"] == {"contents": "read"}
    assert wf["concurrency"]["group"] == "hot-run"  # its own group, apart from the cold run and the deploy
    for step in steps("hot.yml", "hot"):
        body = text(step)
        assert "git commit" not in body and "git push" not in body and "pages" not in body, step


def test_cold_run_has_no_gate_or_test_suite_and_deploys_on_change():
    wf = load("refresh.yml")
    assert list(wf["jobs"]) == ["refresh"], "the gate job is gone: the relay's clock decides"
    run = steps("refresh.yml", "refresh")
    assert not any("pytest" in text(s) or "should-run" in text(s) for s in run)
    deploy = [s for s in run if "deploy-pages" in text(s) or "upload-pages-artifact" in text(s) or "stamp-site" in text(s)]
    assert deploy and all(s.get("if", "").startswith("steps.site.outputs.deploy == 'true'") for s in deploy)
    assert run[-1]["uses"].startswith("actions/cache/save"), "the cache is saved last, after a successful deploy"
    assert any("git diff --cached --quiet" in text(s) for s in run), "commit only when a record changed"
    triggers = wf[True] if True in wf else wf["on"]  # PyYAML reads the bare key `on` as True
    assert triggers["schedule"] == [{"cron": "0 11 * * *"}], "only the daily fallback is scheduled on GitHub"


def test_cold_run_starts_from_the_newest_main():
    """A queued cold run checks out main as it stands when the job starts, not the commit current when the
    run was queued, so it never rebuilds records an earlier run has replaced and its push never conflicts."""
    checkout = next(s for s in steps("refresh.yml", "refresh") if str(s.get("uses", "")).startswith("actions/checkout"))
    assert (checkout.get("with") or {}).get("ref") == "main"


def expanded_steps(name, job):
    """A job's steps with any local composite action (uses: ./.github/actions/<x>) replaced by its own steps."""
    out = []
    for step in steps(name, job):
        uses = str(step.get("uses", ""))
        if uses.startswith("./.github/actions/"):
            action = yaml.safe_load((ACTIONS / uses.rsplit("/", 1)[-1] / "action.yml").read_text(encoding="utf-8"))
            out += action["runs"]["steps"]
        else:
            out.append(step)
    return out


def cache_paths(name, job):
    for step in expanded_steps(name, job):
        if "actions/cache/" in str(step.get("uses", "")):
            paths = step["with"]["path"]
            if "env.BUILD_PATHS" in paths:
                paths = load(name)["env"]["BUILD_PATHS"]
            return {line.strip() for line in paths.splitlines() if line.strip()}
    return set()


def test_every_workflow_carries_the_same_rebuilt_paths():
    expected = {f"data/{p}" for p in DERIVED_PATHS} | {"site/data"}
    assert cache_paths("refresh.yml", "refresh") == expected
    assert cache_paths("hot.yml", "hot") == expected
    for job in ("unit", "layout", "deploy"):
        assert cache_paths("site.yml", job) == expected, f"site.yml {job}"


def test_site_tests_run_every_layout_shard():
    """layout-checks 9.4.3.3: the layout job's matrix lists shards 1..N, LAYOUT_SHARD uses the same N,
    the unit job leaves the layout check to the shards, and the deploy waits for both test jobs.
    refresh-scheduling 5.6.1: the deploy, and only the deploy, shares the cold run's concurrency group."""
    wf = load("site.yml")
    jobs = wf["jobs"]
    shards = jobs["layout"]["strategy"]["matrix"]["shard"]
    n = len(shards)
    assert shards == list(range(1, n + 1)), f"the layout shards must be 1..N, got {shards}"
    assert jobs["layout"]["strategy"]["fail-fast"] is False, "one failing shard must not cancel the others"
    run = [s for s in jobs["layout"]["steps"] if "pytest" in str(s.get("run", ""))]
    assert len(run) == 1 and run[0]["run"].strip() == "pytest tests/layout"
    assert run[0]["env"]["LAYOUT_SHARD"] == f"${{{{ matrix.shard }}}}/{n}", "LAYOUT_SHARD's N must match the matrix"
    assert run[0]["env"]["LAYOUT_REQUIRED"] == "1"
    unit = [s for s in jobs["unit"]["steps"] if "pytest" in str(s.get("run", ""))]
    assert len(unit) == 1 and "--ignore=tests/layout" in unit[0]["run"]
    assert set(jobs["deploy"]["needs"]) == {"unit", "layout"}
    assert "concurrency" not in wf, "the tests must not hold the refresh group"
    assert jobs["deploy"]["concurrency"]["group"] == load("refresh.yml")["concurrency"]["group"] == "refresh-odds"
    assert not any("concurrency" in jobs[j] for j in ("unit", "layout"))


def test_gitignore_matches_the_rebuilt_paths():
    ignore = (WORKFLOWS.parent.parent / ".gitignore").read_text(encoding="utf-8").splitlines()
    for path in DERIVED_PATHS:
        assert f"data/{path}" in ignore or f"data/{path}/" in ignore, path
    assert "site/data/" in ignore


def test_cold_run_holds_same_day_tallies_before_committing():
    commit = next(s for s in steps("refresh.yml", "refresh") if s.get("id") == "commit")["run"]
    assert commit.index("git add data") < commit.index("python -m ffapp hold-tallies") < commit.index("git diff --cached --quiet")
