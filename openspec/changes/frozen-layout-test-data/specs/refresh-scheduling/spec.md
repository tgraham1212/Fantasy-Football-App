## ADDED Requirements

### Requirement: 5.6.3 Live code only from a passing deploy
The cold run and the hot runs SHALL build and publish with the code of the last code-push deploy whose tests passed, taking only the stored records from the newest `main`.

**Rationale:** Pushes went live through the cold run while their deploys failed.
**Traces to:** 5.6; 5.5; 10
**Verified by:** Test: `tests/test_workflows.py::test_refresh_and_hot_runs_use_the_deployed_code`; Demonstration: a cold run during a push's tests, recorded in the inspection checklist

#### Scenario: Failing deploy
- **WHEN** a push's layout check fails and a cold run follows
- **THEN** the cold run publishes the new records with the code of the previous passing deploy

#### Scenario: Passing deploy
- **WHEN** a push's code-push deploy passes
- **THEN** that deploy publishes the new code, and every later cold and hot run builds with it

#### Scenario: Stored records from a newer sync
- **WHEN** a cold run syncs week 16's scores while the deployed code is two pushes behind `main`
- **THEN** it commits the new records to `main` and publishes them built by the deployed code

### Requirement: 5.6.3.1 Deployed commit marked
Each code-push deploy that passes SHALL move the `site-deployed` branch to the commit it deployed.

**Traces to:** 5.6.3
**Verified by:** Test: `tests/test_workflows.py::test_passing_deploy_moves_the_deployed_branch`

#### Scenario: Deploy passes
- **WHEN** the deploy of commit `abc1234` passes its tests and publishes
- **THEN** `site-deployed` points at `abc1234`

#### Scenario: No deployed commit
- **WHEN** a cold run starts and `site-deployed` does not exist
- **THEN** the run fails before it commits or deploys, leaving the published site unchanged, as for any failed required step
