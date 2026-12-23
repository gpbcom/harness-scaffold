# 🎫 Review of T9.02, round 2 (confirm fixes)

**Verdict:** approve. The one blocking finding from round 1 is fixed, and the fix adds no new blocking defect.

## 🆕 What changed

- Installing from the test index is now its own job, `test-install`, with `contents: read` only. It has no `id-token` and no environment, so code fetched from test.pypi can never mint an OIDC token.
- Only `harness-scaffold==$VERSION` is taken from the test index (`uvx pip download --no-deps`). The wheel is installed with `uv tool install testindex/*.whl`, so every dependency comes from PyPI. `unsafe-best-match` is gone.
- `test-index` now only checks whether the version exists and publishes. `pypi` waits for `build`, `test-index` and `test-install`.

## ☑️ Acceptance criteria

Round 2 only confirms fixes. REQ-T10-02 AC6, a safe publish path through the test index: the tests in `tests/packaging/pypi/test_workflow.py` pass. They include `test_the_test_index_never_resolves_a_dependency`, `test_the_job_that_installs_from_the_test_index_cannot_mint_a_token` and `test_the_test_index_install_step_installs_and_runs_the_tool`. Evidence: `docs/tickets/T9.02/tests-evidences/pytest.txt` (23225 passed). `verdict.json` passes every check, and onto-develop now merges cleanly.

## 🔦 What to look at first

- `.github/workflows/package-pypi.yml`, jobs `test-install` and `pypi`: the permission split and the `needs` chain.
- `.github/workflows/README.md`, sections 11, 11b and 12.

## 🧐 Assumptions accepted

None new in this round.

## 🔜 Follow-ups

- README: the Mermaid diagram leaves out `test-install`. Section 12 says "the same permissions" where it should name them. Fix the numbering (11b, and the duplicated 9).
- Workflow: add `--only-binary :all:` to the download, and drop the checkout from `test-install` (or set `persist-credentials: false`).
