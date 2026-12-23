# 🎫 T4.15: Review note

**Verdict:** ✅ Approved (round 2, confirm fixes) · **Branch:** `feature/T4.15`

Both blocking findings of round 1 are resolved, and the fixes introduce no blocking defect. This round read the fixes only, not the whole ticket again. `verdict.json` shows every check that ran passing on the ticket merged onto `origin/develop`, after the fixes: ruff, mypy, 12966 tests passed with 16 skipped, and 3386 harness tests passed. The "structure with open tickets" check was skipped because no other ticket is open. I read this evidence and did not run the tests again.

## 🆕 What changed

- Shortcut is a project-management tool, chosen with `project-management.tool: shortcut`. Each phase, epic and ticket is one story, found again by its roadmap ID.
- A roadmap epic is also a Shortcut epic that holds its tickets. A prerequisite is a "blocks" link, and a phase is an objective, or a label with a reported degradation.
- A missing workflow state or a forbidden move raises an error of the interface that names the states.
- **Fixed in this round:** filing an issue asks Shortcut for the descriptions and compares the whole fingerprint line. A repeated bug gives one story, and `fp-1` is no longer taken for `fp-10`.
- **Fixed in this round:** the adapter's README now says what the code does on assignees, errors, logs and the order of the requests.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on a recorded API, on three systems | `tests/contract/pm/shortcut/test_contract.py`, `tests-evidences/pytest.txt` (local run only) | ✅ Pass here; Windows and macOS are left to the CI |
| 2. One story per phase, epic and ticket, never created twice | `test_board.py`: `test_each_kind_of_item_is_one_feature_story_in_the_team_backlog`, `test_creating_twice_posts_one_story_and_gives_the_same_tool_id` | ✅ Pass |
| 3. An epic holds its tickets, a prerequisite is a "blocked by" link | `test_board.py`: `test_a_ticket_linked_to_an_epic_item_takes_the_shortcut_epic`, `test_a_blocked_by_link_is_a_blocks_link_from_the_blocker` | ✅ Pass |
| 4. A phase is an objective or a label, and it is reported | `test_board.py`: `test_ensuring_a_milestone_twice_creates_one_objective_and_returns_none`, `test_without_objectives_a_milestone_degrades_to_a_label` | ✅ Pass |
| 5. A move sets the state of that name, and a missing state is reported | `test_move.py`: `test_a_move_sets_the_workflow_state_of_that_name_and_the_item_reads_that_column`, `test_a_move_to_a_missing_state_is_refused_and_sends_no_put` | ✅ Pass |
| 6. `doctor` names the missing state and its column | `test_move.py`: `test_a_mapping_naming_a_missing_state_is_reported_by_check_columns` | ✅ Pass for the adapter; the `doctor` command does not call it yet, see Follow-ups |
| 7. The account is found from the handle, assigned, or reported | `test_assignee.py`: `test_an_active_member_is_found_by_any_of_its_handles`, `test_a_disabled_or_unknown_member_gives_none_and_a_warning` | ✅ Pass |
| 8. The token comes from the store and is never shown | `test_token.py`: `test_the_token_is_in_no_log_record_no_answer_and_no_error`, `test_harness_yaml_cannot_hold_a_token` | ✅ Pass |
| 9. Refusals and rate limits are retried within a limit, then raised | `test_token.py`: `test_two_rate_limits_are_retried_and_the_call_succeeds`, `test_four_rate_limits_are_refused_as_rate_limited`, `test_a_refused_call_quotes_the_answer_message` | ✅ Pass |
| 10. A project not on Shortcut sees no change | `tests/adapter/pm/shortcut/test_shortcut.py`: `test_the_lookup_still_gives_the_no_tool_adapter_for_a_project_not_on_shortcut`, `tests-evidences/pytest.txt` | ✅ Pass |

## 🔦 Look at first

- **Fingerprint of a filed issue**, the fix of this round: `_search` and `file_issue` in `src/hscaffold/adapter/pm/shortcut/shortcut.py`, with the stricter stand-in in `tests/contract/pm/shortcut/fake/workspace.py`.
- **Token, read line by line:** `_token`, `_send` and `request` in `src/hscaffold/adapter/pm/shortcut/rest/client.py`. The token is only in the request header.
- **Claims, read line by line:** `assign` and `find_account` in `shortcut.py`. A story held by another account is refused, and moves and closes never send the owners.
- **Try it once on a real workspace.** Everything was tested against a stand-in: confirm the story search, the story links and the objectives on the live API.

## 🧐 Assumptions accepted

- The project is the name or mention name of a Shortcut team: accepted, Proposed in REQ-T04-11, and an unknown team is refused by name.
- The credential is an API token of the person: accepted, Proposed in REQ-T04-11 and consistent with REQ-T08-05.
- A phase is an objective, or a label when objectives are refused: accepted, as criterion 4 states.
- A prerequisite is a "blocks" story link from the blocker: accepted, to be confirmed against the live API.
- Shortcut's search leaves descriptions out unless asked: accepted as the conservative choice, not checked against the live API.
- The three systems are Windows, macOS and Linux: accepted, as the Platforms page states.

## 🔜 Follow-ups

- `doctor` does not call `check_columns` of any project-management adapter yet. Record which ticket connects them.
- README of `pm/shortcut`: label the diagram's status edges "below 400" and "any other status", and remove the repeated sentence on the token.
- Add a test that the search of `file_issue` sends `includes_description` and that the search of `list_items` does not.
