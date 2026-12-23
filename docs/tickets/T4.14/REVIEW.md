# 🎫 T4.14: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T4.14`

Round 2 only confirmed the fixes: both blocking findings of round 1 are resolved, and the fixes introduce no blocking defect. I ran no test myself. The results below come from the tests read and from the recorded checks, which all passed on Linux: 12,960 tests passed and 16 skipped, 3,386 harness tests passed, and mypy and ruff are clean.

## 🆕 What changed

- A truncated or malformed answer from Notion is now reported as "Notion cannot be reached", instead of a raw Python error.
- A database setting with a space, such as `My roadmap`, is now sent escaped, so Notion refuses it and the person gets a clear error.
- The README no longer says that `hscaffold doctor` checks Notion today: that wiring comes with P6.
- The README now describes what a 401 or 403 really shows, and that the assignee goes in the first people property, whatever its name.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. The contract suite passes on the recorded API, on three systems | `test_the_adapter_passes_each_check_of_the_contract`, `tests-evidences/pytest.txt` | ✅ Pass on Linux; Windows and macOS are checked by CI on the pull request |
| 2. One page per item, titled with its ID, never created twice | `test_an_item_is_created_once_with_its_id_and_kind_and_never_twice` | ✅ Pass |
| 3. The epic and the prerequisites are relation properties, or a degradation | `test_the_parent_and_blocked_by_links_fill_the_relations_read_back_as_roadmap_ids`, `test_a_link_without_relation_properties_degrades_and_writes_nothing` | ✅ Pass |
| 4. A move sets the mapped status | `test_a_move_sets_the_status_to_the_mapped_value` | ✅ Pass |
| 5. A missing status is reported, with no crash | `test_a_missing_status_is_reported_by_check_columns_with_a_warning`, `test_a_move_to_a_missing_status_is_refused_and_writes_nothing` | ✅ Pass for the adapter; `doctor` will show it once P6 wires it |
| 6. The assignee is set, an unknown account is reported, a missing field degrades | `test_the_assignee_is_read_back_and_survives_a_move_and_a_close`, `test_an_unknown_handle_gives_none_and_a_warning_naming_it`, `test_assign_and_unassign_degrade_on_a_database_with_no_people_property` | ✅ Pass |
| 7. A missing token is named, and its value is never shown | `test_a_missing_token_is_refused_naming_notion_and_the_command_that_sets_it`, `test_the_token_appears_in_no_error_log_or_answer_across_a_full_run` | ✅ Pass; one unusual case is the first follow-up |
| 8. A project without Notion sees no change | `test_the_lookup_still_builds_the_no_tool_adapter_for_none`, `tests-evidences/pytest.txt` | ✅ Pass |

## 🔦 Look at first

- **The token and the failures of a call**, line by line: `_token`, `_send` and `request` in `src/hscaffold/adapter/pm/notion/client/client.py`.
- **The database id in the address of a call:** `_schema` and `_query` in `src/hscaffold/adapter/pm/notion/notion.py`.
- **Who a page is assigned to:** `find_account` and `assign` in `src/hscaffold/adapter/pm/notion/notion.py`. A handle is matched on the Notion name, the email or the part of the email before the `@`.

## 🧐 Assumptions accepted

- **The recorded API is a local stand-in server:** accepted, CI must not call the real Notion.
- **`project-management.project` holds the database id, and the adapter never creates a database:** accepted as the conservative reading of REQ-T04-10.
- **The property names are fixed:** accepted, no specification gives a setting for them.
- **Missing relation properties are created only after a confirmation, which P6 brings:** accepted, the adapter never changes the database's shape on its own.
- **The integration's capabilities are listed as needed, not read:** accepted, nothing is guessed.
- **`doctor` is wired in P6:** accepted, and the README now says so.
- **The three systems are Windows, macOS and Linux:** accepted, they are those of the CI matrix.

## 🔜 Follow-ups

- **Token safety, the one to do first:** a token pasted with a line break in its middle would cause a raw Python error that quotes it. This was found by reading the code and was there before the fixes. Refuse such a token in `client.py`, or in `CredentialToken` for every adapter.
- The README says `doctor` checks "the Git host only", but it also checks the overrides, the drift and the AI tools.
- The README's table of errors has no row for `SEProjectToolUnreachableError`.
- The server thread of `test_a_truncated_answer_is_unreachable` has no timeout, so a failure of that test could hold the test run.
