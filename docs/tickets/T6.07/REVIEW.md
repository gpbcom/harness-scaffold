# 🎫 T6.07: Review note

**Verdict:** ✅ Approved (round 2, confirming the fixes) · **Branch:** `feature/T6.07`

## 🆕 What changed

- `hscaffold upgrade` now renders the host's issue forms again, under the same manifest gate as the pipeline. A project no longer loses `.github/ISSUE_TEMPLATE/*.yml` or `.gitlab/issue_templates/*.md` on its first upgrade.
- A host change or a move to plain Git treats the forms as it treats the pipeline: the old host's forms are removed and the new host's forms are added.
- The board and lifecycle READMEs now describe the refresh, and the board README no longer says T6.08 holds it.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Forms are rendered for GitHub, GitLab and Bitbucket and pass their schema | tests-evidences/pytest.txt (tests/module/board/issue/form/form/) | ✅ Pass |
| 2. The form files are listed in the manifest (and, since this round, kept by upgrade) | tests-evidences/pytest.txt (test_issue_form.py, test_a_manifest_that_lists_issue_forms_renders_them_again) | ✅ Pass |
| 3. An issue an agent creates carries the approval label and sits in the first column | tests-evidences/pytest.txt (tests/module/board/issue/filing/) | ✅ Pass |
| 4. The agent role's removal of the label is refused and logged | tests-evidences/pytest.txt (tests/extension/adapter/git/label/, tests/module/board/issue/approval/) | ✅ Pass |
| 5. After a maintainer removes the label, the issue may be planned | tests-evidences/pytest.txt (tests/module/board/issue/approval/) | ✅ Pass |
| 6. The bug form requires a description and two confirmations, and warns against secrets and personal data | tests-evidences/pytest.txt (form/test_github.py) | ✅ Pass |
| 7. Blank issues are off and the security policy is linked | tests-evidences/pytest.txt (form/test_github.py) | ✅ Pass |
| 8. `git.host: plain` writes no form and lists the feature as off | tests-evidences/pytest.txt (form/test_off.py) | ✅ Pass |
| 9. When the board is down, the issue is still created and the failure is reported | tests-evidences/pytest.txt (filing/test_filing.py) | ✅ Pass |

`checks.py` passes on the ticket's changes merged onto origin/develop d5dd77d86838 (tests-evidences/verdict.json: ruff, mypy, pytest with 29988 passed).

## 🔦 Look at first

- The upgrade gate: `src/hscaffold/module/lifecycle/upgrade/render/render.py`, in `_has_pipeline` and `_pipeline`. The forms are listed with a Git-host tool and kind `ci`, so the forms alone also satisfy the gate.
- The approval label guard, reviewed in round 1 for the agent's rights (REQ-T08-04): `src/hscaffold/extension/adapter/git/label/label.py` and `src/hscaffold/module/board/issue/approval/approval.py`.

## 🧐 Assumptions accepted

- The Proposed keys and values of UC-F6-07 are used: they are the most conservative option.
- Rendering per host, with a degradation for Bitbucket: this matches REQ-T03-04.
- The label's colour and description are the ticket's choice: the specifications leave them open.
- The `board sync` repair is not built: no ticket is given it.
- The forms follow the pipeline on upgrade: this is consistent with D15 and REQ-T07-02.

## 🔜 Follow-ups

- The board README says the refresh 'is built with T6.08'. This ticket built it.
- Add an UpgradeDiff-level test showing that no form is reported `removed`, plus GitLab and host-change cases for the forms.
- Record in IMPLEMENTATION.md that the first upgrade of a project with a pipeline from before T6.07 adds the forms. The alternative is to gate the forms on their own manifest entry.
- The `doctor` line for the forms is still to come.
