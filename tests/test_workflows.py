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
    for job in ("unit", "deploy"):
        assert cache_paths("site.yml", job) == expected, f"site.yml {job}"
    assert cache_paths("site.yml", "layout") == set(), "the layout shards read the frozen snapshots, not site/data"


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


def test_layout_shards_build_no_site_data():
    """layout-checks 9.4.6: the shards serve the checked-in snapshots, so they neither build nor restore site/data;
    the unit job fetches the snapshots' pinned record commits by hash for the structure check (9.4.6.3)."""
    layout = expanded_steps("site.yml", "layout")
    assert not any("ffapp build" in text(s) or "ffapp export" in text(s) or "actions/cache" in text(s) for s in layout)
    unit = steps("site.yml", "unit")
    fetch = [i for i, s in enumerate(unit) if "git fetch" in text(s) and "phases.json" in text(s)]
    test = [i for i, s in enumerate(unit) if "pytest" in text(s)]
    assert fetch and test and fetch[0] < test[0], "the pinned commits are fetched before the unit tests"


def test_passing_deploy_moves_the_deployed_branch():
    """refresh-scheduling 5.6.3.1: after a successful publish the deploy job, and only it, force-moves site-deployed
    to the deployed commit; no step runs it on failure."""
    deploy = load("site.yml")["jobs"]["deploy"]
    assert deploy["permissions"]["contents"] == "write"
    assert {"pages", "id-token"} <= set(deploy["permissions"]), "the job keeps its Pages permissions"
    run = deploy["steps"]
    marks = [i for i, s in enumerate(run) if "refs/heads/site-deployed" in text(s)]
    assert len(marks) == 1, "one step moves site-deployed"
    mark = run[marks[0]]
    assert "git push origin HEAD:refs/heads/site-deployed --force" in mark["run"]
    publish = max(i for i, s in enumerate(run) if "deploy-pages" in text(s))
    assert marks[0] > publish, "the branch moves after the publish"
    assert "if" not in mark and not mark.get("continue-on-error"), "it runs only when every step before it passed"
    for name in ("refresh.yml", "hot.yml"):
        assert "refs/heads/site-deployed" not in (WORKFLOWS / name).read_text(encoding="utf-8"), name


def test_refresh_and_hot_runs_use_the_deployed_code():
    """refresh-scheduling 5.6.3: the cold and hot runs check main out at the root (records, workflow, commit) and
    site-deployed into deployed/, link deployed/data to the root's records and run every ffapp step from deployed/;
    a missing site-deployed fails the run (no fallback to main). The build cache paths stay at the root, the same
    in every workflow, with deployed/site/data linked to the root's site/data."""
    for name, job in (("refresh.yml", "refresh"), ("hot.yml", "hot")):
        spec = load(name)["jobs"][job]
        assert spec["defaults"]["run"]["working-directory"] == "deployed", name
        run = spec["steps"]
        checkouts = [s for s in run if str(s.get("uses", "")).startswith("actions/checkout")]
        assert len(checkouts) == 2 and "path" not in (checkouts[0].get("with") or {}), name
        deployed = checkouts[1]["with"]
        assert deployed["ref"] == "site-deployed" and deployed["path"] == "deployed", name
        assert not checkouts[1].get("continue-on-error") and "if" not in checkouts[1], f"{name}: no fallback to main"
        link = next(s for s in run if "ln -s" in str(s.get("run", "")))["run"]
        assert "rm -rf data" in link and "ln -s ../data data" in link and "ln -s ../../site/data site/data" in link, name
        assert run.index(next(s for s in run if "ln -s" in str(s.get("run", "")))) < run.index(
            next(s for s in run if "pip install" in str(s.get("run", "")))), f"{name}: link before install"
        for step in run:
            body = str(step.get("run", ""))
            if step.get("working-directory") not in (None, "deployed"):
                # hold-tallies works on the root's git index and reads no code-dependent files
                assert "python -m ffapp" not in body.replace("python -m ffapp hold-tallies", ""), f"{name}: {step.get('name')} runs ffapp at the root"
                assert step.get("id") == "commit", f"{name}: only the commit step runs at the root"
    commit = next(s for s in steps("refresh.yml", "refresh") if s.get("id") == "commit")
    assert commit["working-directory"] == "." and "git add data" in commit["run"]
    upload = next(s for s in steps("refresh.yml", "refresh") if "upload-pages-artifact" in str(s.get("uses", "")))
    assert upload["with"]["path"] == "deployed/site"
