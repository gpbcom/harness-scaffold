# 🎫 T4.11: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T4.11`

Round 2 only confirmed the fixes: the three blocking findings of round 1 are resolved, and the fixes introduce no blocking defect. I ran no test myself. The results below come from `tests-evidences/`, written after the last code change, on the ticket's changes merged onto `origin/develop` (cb163433038e): 15668 tests passed and 21 skipped, 3431 harness tests passed, and ruff and mypy are clean.

## 🆕 What changed

- GitLab issues and boards can now be the project-management tool, selected by `project-management.tool: gitlab`.
- `ensure_project` finds or creates one list per mapped column, so a run stopped half-way is completed by the next one (fixed in this round).
- `update_item` refuses a filed issue or an issue with no roadmap ID before it writes anything (fixed in this round).
- A move swaps the column label in one request. Done closes the issue, any other state reopens it, and the assignee is never sent.
- A parent link is a group epic when GitLab has one, otherwise `relates_to`, reported as not exact.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on Windows, macOS and Linux | `tests-evidences/pytest.txt`, `tests/contract/pm/gitlab/test_contract.py` | ✅ Pass on the machine that ran the checks; Windows and macOS are only proven by the CI of the pull request |
| 2. One issue per phase, epic and ticket, with labels, milestone, parent links and the mapped lists | `test_a_roadmap_creates_its_issues_milestones_labels_parents_and_board`, `test_a_run_stopped_after_one_list_is_completed_by_a_new_object`, `test_a_board_holding_some_mapped_lists_gets_the_others` | ✅ Pass |
| 3. A move replaces the column label, and Done closes the issue | `test_a_move_leaves_exactly_one_column_label_and_reads_back_as_the_state`, `test_done_closes_the_issue_and_a_move_back_reopens_it` | ✅ Pass |
| 4. Without epics, the closest link is used and reported | `test_a_parent_the_instance_cannot_make_an_epic_of_is_a_relates_to_link_with_a_warning` | ✅ Pass |
| 5. Calls go to the configured instance and project | `test_the_calls_go_to_the_site_and_the_project_of_the_configuration` | ✅ Pass |
| 6. Both GitLab adapters read the same credential, and their scopes are documented | `test_both_gitlab_adapters_read_the_same_entry_of_the_store`, `test_the_section_names_every_scope_of_both_adapters` | ✅ Pass |
| 7. A missing label is created once, and two runs duplicate nothing | `test_a_missing_label_is_created_once_for_two_items`, `test_the_same_run_again_with_a_new_adapter_creates_nothing` | ✅ Pass |

## 🔦 Look at first

- **Completing the board:** `ensure` in `src/hscaffold/extension/adapter/pm/gitlab/board/board.py` (lines 258 to 293). It reads the board again before it lists what is missing. It now also adds the missing mapped lists to an existing board named `Roadmap`, even one a person set up. Nothing is ever deleted, and boards of another name are left alone.
- **Refusing before writing:** `_read` and `update_item` in `src/hscaffold/extension/adapter/pm/gitlab/gitlab.py` (lines 190 to 213 and 508 to 529).
- **Credential, read line by line:** `src/hscaffold/extension/adapter/pm/gitlab/client/client.py`, with `tests/contract/pm/gitlab/test_token.py`, which checks that the token is in no log, answer or error.
- **Claims:** `assign` and `unassign` in `gitlab.py`, the only two operations that send `assignee_ids`.

## 🧐 Assumptions accepted

- The criteria are the seven of REQ-T04-04, with the use case and rule it cites: accepted, the roadmap names no others.
- The recorded GitLab API is a stand-in written from GitLab's documentation: accepted, like the other adapters' suites. No live GitLab has been tried, so its paid-tier behaviour is unverified.
- A mapped column is the exact name of a label, and Open and Closed are never labels: accepted, as the example of BR-F6-06 shows.
- Operations that need a label create it, while a move to a column missing from the board is refused: accepted, it meets both criterion 7 and BR-F6-06.
- One line is added to `pyproject.toml` while T5.28 is open on it: accepted, the adapter can only be registered there.
- The interface and setting names are still Proposed: accepted, the code follows them as they are now.

## 🔜 Follow-ups

- `gitlab.py`: remove the condition in `update_item` that can never be true, and document its refusal.
- `test_item.py`: give the filed issue of the new test a title with a roadmap ID, so that only its marker causes the refusal.
- `test_board.py`: remove two unused parameters of the new helper, and consider a stand-in that fails on the second list.
- GitLab `README.md`: add the calls still missing from the operations table, correct where the reader takes the column from, and wrap two long lines.
- `gitlab-issues.md`: say that a list is the mapped column, whatever its name.
- `src/hscaffold/README.md` and `src/hscaffold/extension/README.md`: according to the plan they still say this adapter is to come. T5.28 holds both files.
