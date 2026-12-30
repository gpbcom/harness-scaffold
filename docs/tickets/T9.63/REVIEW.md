# 🎫 T9.63: Review note

**Verdict:** ✅ Approved (confirm fixes, round 2) · **Branch:** `feature/T9.63`

## 🆕 What changed

- `hscaffold rule check` looks for lesson citations with a pruned `os.walk`. It never enters `.git`, `.venv`, `venv`, `node_modules`, `site-packages`, `dist`, `build` or `__pycache__`, so a skill vendored in a dependency can no longer fail the project's check, and the walk stays within the 2-second budget. A skill or agent folder that happens to be named `build` or `dist` is still read.
- The rule README now says exactly what the code does. The icons check runs only on the lessons page, through `LessonCheck`. Each test a closed lesson names must be listed by one of its rules. `list --open` prints every lesson that is not closed.
- The command and conf READMEs now name the lessons page as `rules.lessons-file`, with the template as its head. `LessonLog` uses `LessonPageFile` and `LessonProof`, and the reader link of `templates/rule/` is `lesson/page/page.py`.

## ☑️ Acceptance criteria

The fixes changed only the walk of criterion 4 and three READMEs. The other criteria were reviewed in round 1 and are unchanged.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. `lesson add` records the next `L-<n>`, open, dated | tests-evidences/pytest.txt (tests/module/rule/lesson/test_add.py) | ✅ Pass |
| 2. Closing without a test, or with an unknown or unlisted test, exits 1 and changes nothing | tests-evidences/pytest.txt (tests/module/rule/lesson/test_update.py, proof/test_proof.py) | ✅ Pass |
| 3. Worked around and by design | tests-evidences/pytest.txt (test_update.py) | ✅ Pass |
| 4. `rule check` names a bad shape, a missing part, a duplicate ID and an unknown citation | tests-evidences/pytest.txt (tests/module/rule/lesson/check/test_check.py, including the new tests `test_the_harness_folders_of_a_dependency_or_a_build_are_not_read` and `test_a_skill_or_an_agent_named_as_a_skipped_folder_is_read`) | ✅ Pass |
| 5. `list --open` prints the lessons not closed | tests-evidences/pytest.txt (test_list.py) | ✅ Pass |
| 6. Same bytes twice, icons from the one list | tests-evidences/pytest.txt (page/test_render.py) | ✅ Pass |
| 7. No page until the first lesson | tests-evidences/pytest.txt | ✅ Pass |
| 8. The icons check reports a heading with no icon | tests-evidences/pytest.txt (tests/module/rule/icon/test_icon.py) | ✅ Pass |
| 9. `spec check` matches old pages by their words | tests-evidences/pytest.txt | ✅ Pass |
| 10. Both parity rows `carried`, no `xfail` | tests-evidences/pytest.txt (tests/e2e/parity/) | ✅ Pass |

verdict.json: passed. mypy is clean now (it had 2 errors before). The full suite passes: 48660 passed.

## 🔦 Look at first

- The pruning logic of `LessonCheck._documents`, in /home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.63/src/hscaffold/module/rule/lesson/check/check.py. The folders directly below `skills/` or `agents/` are never pruned. The fix narrows what K13 pinned ('every *.md file below root'), so approve that narrowing during your code review.
- No identity, permissions or company-data code is touched. The check reads files only and logs paths and counts, never their text.

## 🧐 Assumptions accepted

- Folders of dependencies and builds are not the project's harness, so they are never searched for citations. This is the conservative reading (TKT-8). It is accepted, but it is a plan change for you to confirm.
- The '(Proposed)' items of REQ-T07-12 are built as written. Accepted: TICKET.md records them as such.

## 🔜 Follow-ups

- Update the K13 brief, the interface and the assumption on PLAN.md line 60 to the pruned walk, and record the decision in IMPLEMENTATION.md (TKT-11).
- Folders directly below a citing folder are not pruned: `skills/.git` or `skills/node_modules` would still be walked.
- Reword the proof sentence of the rule README: 'each of those tests to be listed by at least one of the rules it names'.
