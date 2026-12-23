# 🎫 T4.09: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T4.09`

Round 3 only confirmed the fix of the last blocking finding and read the diff since the previous tree. That diff holds one README paragraph, a redrawn graph of `tests/contract/` and refreshed evidence. No code or test changed. I did not repeat the full review of round 1.

## 🆕 What changed

- The adapter's README now says when `check_access` returns a degradation: only when GitHub gives no scopes for the token (a fine-grained token or an app). A missing scope is named in the access check itself.
- The ticket as a whole puts the roadmap on a GitHub project: one issue per phase, epic and ticket, moved through the Status field.
- Repeated runs create nothing twice, and a parent link falls back to a task-list line when GitHub refuses the sub-issue.

## ☑️ Acceptance criteria

The tests below are in `tests/contract/pm/github/project/`. The last run passed on this ticket's changes merged onto `origin/develop` 7a706108: 12,954 passed and 16 skipped (`tests-evidences/pytest.txt`), and 3,386 harness tests passed (`tests-evidences/pytest-harness.txt`). In `verdict.json` every check passed except "structure with open tickets", which is marked skipped; its output reports no folder over the limit with T4.10.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on Windows, macOS and Linux | `test_contract.py`, `tests-evidences/pytest.txt` | ✅ Pass on the local run; the three systems are covered by the CI matrix, which has yet to run on the pull request |
| 2. The board is created with one issue per roadmap item | `test_board.py`: `test_each_roadmap_item_is_an_issue_of_the_project_titled_with_its_id`, `test_read_item_gives_back_the_roadmap_id_kind_labels_and_milestone` | ✅ Pass |
| 3. A move sets the column of the state | `test_move.py`: `test_a_move_puts_the_status_in_the_column_of_the_mapping` | ✅ Pass |
| 4. Native parent link, and "blocked by" mentions | `test_link.py`: `test_a_parent_link_is_the_sub_issue_of_the_tool`, `test_a_blocked_by_link_is_a_mention_in_the_body` | ✅ Pass |
| 5. A missing column is named, and the move does not crash | `test_move.py`: `test_the_columns_the_status_field_lacks_are_listed_in_board_order`, `test_a_move_to_a_missing_column_names_its_state_and_column` | ✅ Pass for the adapter; `doctor` does not call it yet (see Assumptions) |
| 6. Creating the board twice duplicates nothing | `test_board.py`: `test_creating_the_roadmap_twice_duplicates_nothing` | ✅ Pass |
| 7. Token from the credential store, scopes documented and checked | `test_token.py`: `test_a_missing_token_is_refused_by_name_before_any_request`, `test_check_access_names_the_missing_scopes`; `scope/test_page.py` | ✅ Pass for the adapter; `doctor` does not call it yet (see Assumptions) |
| 8. A move leaves the assignee as it is | `test_move.py`: `test_a_claimed_item_keeps_its_assignee_after_a_move_and_a_close` | ✅ Pass |

## 🔦 Look at first

- **The token, read line by line:** how it is read, sent and kept out of errors and logs, in `src/hscaffold/adapter/pm/github/project/api/client.py`, with `test_token.py` and `api/test_client.py`.
- **Claims and assignees, read line by line:** `assign`, `unassign` and `move_item` in `src/hscaffold/adapter/pm/github/project/project.py`.
- **Access check:** `check_access` in the same file, against the corrected paragraph of the README and `docs/technical/adapters/github-projects.md`.

## 🧐 Assumptions accepted

- `hscaffold doctor` does not show the results of `check_access` and `check_columns` yet: accepted, because the approved plan leaves that wiring to P6 (T6.02 and T6.08). Criteria 5 and 7 are therefore met at the adapter only.

## 🔜 Follow-ups

- `src/hscaffold/adapter/pm/github/project/README.md`, line 68: rewrap the corrected paragraph, whose line is 131 characters long.
