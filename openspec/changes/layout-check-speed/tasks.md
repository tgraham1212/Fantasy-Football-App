# Tasks

## 1. Shard Selection in the Test Suite

- [x] 1.1 Add a `pytest_collection_modifyitems` hook to `tests/conftest.py`. It reads `LAYOUT_SHARD=k/N` and keeps the `tests/layout/` items with `index % N == k - 1`, leaving other items alone. An unset or empty value keeps everything, and a malformed or out-of-range value stops the run with a usage error. Verify with `LAYOUT_SHARD=1/4 python -X utf8 -m pytest tests/layout --collect-only -q`, which collects about a quarter of the 1,348 layout tests.
- [x] 1.2 Add `tests/test_layout_shards.py`:
  - `test_shards_cover_every_test_once`, which collects with shards 1/4 to 4/4 (and 1/9 to 9/9) through `pytest --collect-only` in a subprocess, and checks the union equals the unsharded collection with no duplicates;
  - a test that `0/4`, `5/4` and `x` are refused.

  Verify with `python -X utf8 -m pytest tests/test_layout_shards.py`.
- [x] 1.3 Correct the run-length notes in `tests/progress.py` ("about 15 minutes") and `tests/layout/conftest.py` (the `OTHER_ENGINE_WIDTHS` comment) to point at 9.4.3.2 and the shards. Verify by reading the diff.

## 2. Workflow Split

- [x] 2.1 Move the repeated checkout, Python, install, build cache and export steps into `.github/actions/site-data/action.yml`, and use it from the test and deploy jobs. Make `cache_paths()` in `tests/test_workflows.py` read the composite action. Verify `python -X utf8 -m pytest tests/test_workflows.py tests/test_site_files.py` passes.
- [x] 2.2 Split `site.yml` into three jobs:
  - `unit`: `pytest --ignore=tests/layout`;
  - `layout`: a matrix of `shard: [1..N]` with N = 8 to start, `fail-fast: false`, WebKit and Firefox installed, `LAYOUT_REQUIRED=1` and `LAYOUT_SHARD=${{ matrix.shard }}/8`;
  - `deploy`: `needs: [unit, layout]`.

  Move `concurrency: refresh-odds` from the workflow to the `deploy` job. Verify with the workflow tests in 2.3.
- [x] 2.3 Add `tests/test_workflows.py::test_site_tests_run_every_layout_shard`. It checks that the matrix lists 1..N, that `LAYOUT_SHARD` uses the same N, that the deploy needs both test jobs, and that `refresh-odds` is on `site.yml`'s `deploy` job and on the cold run. Verify it passes, and that it fails when a shard is removed from the matrix.
- [x] 2.4 Add a line to `docs/refresh-modes.md` saying the code deploy, not the code-push tests, shares the cold run's concurrency group. Verify `python -X utf8 -m pytest tests/test_feature_docs.py` passes.

## 3. Requirements

- [x] 3.1 Run `python -X utf8 tools/requirements_impact.py 9.4.3`, and review 5.6.1 (concurrency wording unchanged) and the requirements under 9.4.3. Re-inspect the 9.4.3 and 5.6.1 checklist rows for the new job layout. Verify `python -X utf8 -m pytest tests/test_requirements.py` passes.
- [x] 3.2 Redo the dated standard review of `layout-checks` in `openspec/inspection-checklist.md` (9.4.3.2 and 9.4.3.3 added), and redraw with `python -X utf8 tools/requirements_diagram.py`. Verify `tests/test_requirements.py` and `tests/test_feature_docs.py` pass.

## 4. Measure and Tune on the Runner

- [ ] 4.1 Run the split workflow once, on push or `workflow_dispatch`. Record each job's time and the slowest shard's tests (`--durations=30` added for this run only) in the change notes. If the slowest shard is more than 25% over the average, switch to the file-weighted fallback (design.md, decision 1). Adjust N so the whole run takes 20 minutes or less. Verify from the run's job times.
- [ ] 4.2 Record the run time, date and shard count as the Demonstration for 9.4.3.2 in `openspec/inspection-checklist.md`. Verify `tests/test_requirements.py` passes.

## Workflow follow-up

- Commit and push when the owner asks (fetch and rebase first). Group 4 needs the push to measure.
- Then tick `next-foundation` task 9.1, whose time budget this change restores, and archive both changes after the owner confirms.
