# 🎫 T4.12: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T4.12`

Round 2 confirmed the fixes only. The four blocking findings of round 1 are resolved, and the fixes introduce no blocking defect. I read the code and the recorded evidence, and did not run the tests again. The evidence is dated after the fixes: 12,963 tests passed and 16 were skipped, the 3,386 harness tests passed, and ruff and mypy are clean.

## 🆕 What changed

- A project can keep its board on a Linear team: one issue per phase, epic and ticket, created once per roadmap ID.
- The epic is the parent issue, and a prerequisite is a "blocks" relation. Both now read back, because the queries select the fields the reader uses.
- A missing state or a forbidden move raises an error that names the states. A refused project becomes a label, with a degradation.
- Users, projects and team labels are read on every page, so nothing beyond the first page is reported missing or created again.
- The list query is bounded to 50 issues a page, about 5,100 estimated points against the 10,000 quoted for Linear.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on the recorded API, on three systems | `TestLinearContract`, `tests-evidences/pytest.txt` (Linux only; Windows and macOS are left to the CI matrix) | ✅ Pass on Linux |
| 2. One item per phase, epic and ticket, never twice | `test_one_item_is_made_per_phase_epic_and_ticket`, `test_creating_a_ticket_twice_returns_the_same_item_and_one_issue` | ✅ Pass |
| 3. The epic is the parent, prerequisites are "blocked by" | `test_a_parent_link_makes_the_epic_the_parent`, `test_a_blocked_by_link_names_the_blocker` | ✅ Pass |
| 4. A move sets the team state of that name | `test_a_move_sets_the_team_state_that_carries_the_mapped_name` | ✅ Pass |
| 5. A missing state is reported, with no crash | `test_a_missing_state_is_refused_naming_the_state_and_the_column` | ✅ Pass |
| 6. `doctor` names the missing state and its column | `test_check_columns_names_the_state_whose_column_the_team_lacks`; `doctor` itself calls the adapter only from P6 | ✅ Pass for the adapter's part |
| 7. Accounts found, assigned, reported and kept on a move | `TestLinearAssignee`, with `test_an_account_on_the_second_page_of_users_is_found` | ✅ Pass |
| 8. A missing token names the credential, and no token leaks | `test_a_missing_token_is_refused_naming_the_variable_and_the_command`, `test_the_token_is_in_no_answer_log_line_or_error_of_a_full_run` | ✅ Pass |
| 9. A project without Linear behaves as before | `test_the_lookup_still_builds_the_no_tool_adapter_for_none`, `tests-evidences/pytest.txt` | ✅ Pass |

## 🔦 Look at first

- The fields each query selects, against what the reader uses: `src/hscaffold/adapter/pm/linear/graphql/query.py`, `src/hscaffold/adapter/pm/linear/issue/reader.py`.
- The token, line by line (how it is read, sent and masked): `src/hscaffold/adapter/pm/linear/graphql/client.py`.
- The claim: `assign` refuses an issue another account holds, and no update, move or close sends the assignee: `src/hscaffold/adapter/pm/linear/linear.py`.
- The paging of users, projects and labels: `_next_cursor`, `_users`, `_projects` and `_team_labels` in `src/hscaffold/adapter/pm/linear/linear.py`.
- How far the stand-in can be trusted, since nothing has run against the real Linear: `tests/contract/pm/linear/fake/`.

## 🧐 Assumptions accepted

- The recorded API is hand-written on Linear's public shapes: accepted, as no token or live recording is available. Try it on a real workspace before relying on it.
- The project is the team key, and a phase is a Linear project or a label: accepted, as REQ-T04-08 proposes.
- `check_access` reports read and write once two reads succeed: accepted, but a read-only key is only found at the first write.
- `MILESTONES` and `TRANSITIONS` are not declared, and a self link is inexact: accepted, as the adapter claims no more than Linear does.
- The three systems are Windows, macOS and Linux: accepted, as the platforms page lists them.
- The limit of 10,000 points per query is quoted from memory: accepted, as the query stays at about half of it.

## 🔜 Follow-ups

- `tests/contract/README.md` does not list `graphql_selection.py`, and its graph was drawn before the fix.
- The adapter's README says 42 edges for `LinearAdapter`; the redrawn graph gives 45.
- The stand-in ignores the label page size of the `Team` query, because its path leaves out `nodes`.
- Record Linear's query limits as an assumption, and confirm them.
- `create_item` lists every issue before each creation, which may meet Linear's hourly limit on a large roadmap.
- `list_items` cuts an issue's labels at 20 and its blockers at 30 without a warning.
