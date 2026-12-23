# 🎫 T4.10: Review note

**Verdict:** ✅ Approved (round 2, confirm fixes) · **Branch:** `feature/tickets`

The four blocking findings of round 1 are resolved, and the fixes introduce no blocking defect. The full checks ran again after the last code change: 13,061 project tests passed with 16 skipped, and 3,386 harness tests passed. I read that evidence and the diff, and did not run the tests myself.

## 🆕 What changed

- The Jira adapter creates, links, moves, assigns and files issues through the REST API v3, with no new dependency.
- A move takes the direct transition when there is one. Otherwise it walks the mapped columns, and a blocked move names the current status, the target and the transitions allowed.
- **Fixed in this round:** a 403 names the credential, the operation and the permissions it needs.
- **Fixed in this round:** the declared permissions are complete, nine in all, so `check_access` no longer misses the ones `create_item` and `find_account` need.
- **Fixed in this round:** a Jira status is matched to its column without regard to case, when an item is read and when it is moved.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on the recorded API, on three systems | `tests/contract/pm/jira/test_contract.py`, `tests-evidences/pytest.txt` | ✅ Pass on Linux; Windows and macOS are checked by CI on the pull request |
| 2. One issue per phase, epic and ticket, and no second one | `test_an_item_becomes_one_issue_of_its_type_titled_with_its_roadmap_id`, `test_creating_an_item_again_returns_the_same_issue_without_a_second_post` | ✅ Pass |
| 3. A phase with no level above an epic is a version and a label, and is reported | `test_a_phase_without_an_initiative_type_becomes_a_version_and_a_label` | ✅ Pass |
| 4. A move finds the transition, or walks several | `test_on_the_linear_workflow_a_move_from_backlog_to_running_walks_three_transitions`, `test_a_mapping_whose_case_differs_from_the_statuses_still_reads_back_its_column` | ✅ Pass |
| 5. A forbidden transition is reported, with no crash | `test_a_move_no_transition_allows_names_the_statuses_and_leaves_the_issue_where_it_is` | ✅ Pass |
| 6. A missing status is named with its state | `test_check_columns_lists_the_state_whose_status_is_missing_and_warns` | ✅ Pass at the adapter level; the `doctor` wiring is P6 |
| 7. The epic is the parent and a prerequisite is "blocked by" | `test_linking_a_parent_reads_back_the_roadmap_id_of_the_epic`, `test_linking_blocked_by_posts_a_blocks_link_and_reads_back_the_blocker` | ✅ Pass |
| 8. Credentials come from the store and never leak; permissions are documented and checked | `test_a_full_run_leaks_neither_the_email_nor_the_token`, `test_a_refused_call_names_the_operation_and_the_permissions_it_needs`, `test_the_permissions_of_create_item_and_find_account_are_pinned` | ✅ Pass |

## 🔦 Look at first

- **Credentials, line by line:** how the credential is read and split, and what the errors quote: `_connect` in `src/hscaffold/adapter/pm/jira/jira.py`, `_failure` and `_once` in `src/hscaffold/adapter/pm/jira/client/client.py`.
- **Permissions, line by line:** `PERMISSIONS` and `NEEDED` in `src/hscaffold/adapter/pm/jira/jira.py`, against the table of `src/hscaffold/adapter/pm/jira/README.md`. Compare `USER_PICKER` and `RESOLVE_ISSUES` with Atlassian's pages.
- **The walk through the workflow:** `_walk_to` in `src/hscaffold/adapter/pm/jira/jira.py` and `src/hscaffold/adapter/pm/jira/transition/walk.py`.

## 🧐 Assumptions accepted

- One `jira` credential holds `<email>:<api-token>`: accepted, REQ-T04-03 proposes the pair and T4.01 stays untouched.
- `USER_PICKER` and `RESOLVE_ISSUES` are the right Jira Cloud permissions: accepted from knowledge of Jira Cloud, not from a file of the repository.
- A phase's label is carried by its epics and tickets: accepted, Jira has no label without an issue.
- Criterion 6 stops at `check_columns`: accepted, the `doctor` wiring is in P6.
- The `docs/technical/` permission page is not delivered: accepted, its path is Proposed and the README holds the table.
- Only Jira Cloud is tested, on a local stand-in: accepted, as REQ-T04-03 proposes.

## 🔜 Follow-ups

- Correct the README's edge count of `IssueFields`: 24, not 23.
- Run the case-difference test on the linear workflow too, so that it covers the walk.
- Point the 403 message to `check_access`, which names the exact permission that is missing.
- Record the source of `USER_PICKER` and `RESOLVE_ISSUES` as an assumption.
- Remove `tests-evidences/reused-verdict.txt`: it describes the code before these fixes.
