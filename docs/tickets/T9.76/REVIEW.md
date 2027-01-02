# 🎫 T9.76: Review note (round 2, confirm fixes)

**Verdict:** ✅ Approved · **Branch:** `feature/T9.76`

## 🆕 What changed

- **Collection failures now fail the shards on GitLab and Bitbucket.** Before, a suite that could not be collected (an import error in a module or conftest, or pytest not running at all) dropped out silently and every shard passed. Now a collection failure prints the marker id `collection-failed::see-the-log`. That id goes to one shard, and that shard fails. GitHub already worked this way.
- **The new collect form has no `$`.** GitLab expands `$` in `variables:` values, and Bitbucket's `export X="..."` would run a `$(...)`, so the form avoids it. The two shard programs themselves are unchanged.
- **New tests run real pytest suites.** For each of the three hosts, they run every shard over a suite that collects and over suites that cannot be collected.

## ☑️ Acceptance criteria

This round only confirms the round 1 fix. Only AC3 and AC4 were affected.

| Criterion | Evidence | Result |
| --- | --- | --- |
| AC3. Every test runs in exactly one shard, and none is lost | `test_a_suite_that_cannot_be_collected_fails_a_shard`, `test_the_shards_of_a_suite_that_collects_run_all_of_it`, `tests-evidences/pytest.txt` (63752 passed) | ✅ Pass |
| AC4. A pull request is not merged when a shard did not pass | `test_a_suite_that_cannot_be_collected_fails_a_shard` (module, conftest and no-test cases, every host), `tests-evidences/verdict.json` (passed) | ✅ Pass |

The other criteria are unchanged since round 1.

## 🔦 Look at first

- **The GitLab and Bitbucket collect parts:** `src/hscaffold/conf/templates/adapter/git/gitlab/pipeline/shard/runner/pytest-collect.txt` and `src/hscaffold/conf/templates/adapter/git/bitbucket/pipeline/shard/runner/pytest-collect.txt`. The part is rendered through `json.dumps`, in `ShardJob._quoted`. It lands in GitLab's `variables:` and in Bitbucket's `export` line, inside a `|` block scalar, so there is no YAML or shell expansion.
- **The new tests:** the `_pytest_shards` helper in `tests/extension/adapter/git/pipeline/shard/check/test_program.py`.

## 🧐 Assumptions accepted

- **A suite with no test at all fails a shard on every host.** This is accepted: it fails closed, as REQ-T03-10 asks, and the hosts now agree.

## 🔜 Follow-ups

- **The tests skip the rendered quoting.** They put the filled part straight into the environment, so nothing checks that the GitLab and Bitbucket parts stay free of `$`. An assertion for that, or one run through the rendered Bitbucket `export` line, would cover it.
