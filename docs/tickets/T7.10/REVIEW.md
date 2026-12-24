# 🎫 T7.10: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets` (main checkout)

No finding blocks the merge. The relayed user request ("Yes, add the helpers.py fix to T7.10's plan") was addressed to the coordinator. The fix is already in PLAN.md as K20, and this review did nothing for it.

## 🆕 What changed

- `adopt` has a new DRAW step after CAPTURE. It drafts one screen specification per screen found. The engine checks each draft (sections, a "(Proposed)" mark and a real `file#Lline` or screenshot source on every statement, known states) before anything is written.
- The drafting agent is read-only and runs through the AI tool adapter (project scope only). The engine records every project file before and after the run. If any file changed, the run is refused and exits 1, with nothing written.
- Without an AI tool, each screen gets a skeleton page built from the inventory and screenshots, and the report says an agent is needed.
- A page already drawn is never touched. A new draft goes to `<retro>/screen-proposals/`, and unchanged inputs (tracked by a digest in `screen-drawing.json`) change no file.
- Each screen's coverage row now names its page, through the new `SpecCoverageFile.cover`. K20 fixes a race in the T7.09 test helper `watched_processes()`: it now keeps every command line seen for a pid.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. One page per screen, each statement Proposed with its source | `test_drawn.py::test_each_screen_is_written_with_its_page_and_waiting_count`, `::test_every_statement_of_a_page_is_marked_and_sourced` | ✅ Pass |
| 2. A drawn page passes the P3 check | `test_drawn.py::test_the_specifications_folder_passes_the_check_after_the_drawing`, `test_skeleton.py::test_the_specifications_folder_passes_the_check_with_skeletons` | ✅ Pass |
| 3. A statement with no source, or a missing source, means no page and the statement is named | `test_refusal.py::test_a_bad_draft_is_retried_once_then_refused_and_named`, `test_check.py` | ✅ Pass |
| 4. An agent writing outside the specifications is refused, the run fails, the folder is unchanged | `test_refusal.py::test_an_agent_that_writes_outside_the_specifications_changes_nothing_there` | ✅ Pass |
| 5. Confirmed statements are unchanged on a re-run | `test_again.py::test_a_confirmed_statement_is_kept_and_the_new_draft_is_a_proposal` | ✅ Pass |
| 6. The coverage row names its page | `test_drawn.py::test_each_screen_coverage_row_names_its_page`, `test_file.py::test_cover_*` | ✅ Pass |
| 7. No AI tool gives skeleton pages, and the report says an agent is needed | `test_skeleton.py::test_without_an_ai_tool_each_screen_gets_a_skeleton_page`, `::test_the_console_says_an_ai_coding_tool_is_needed` | ✅ Pass |
| 8. No inventory or no screenshots names the step to run first, exits 2, writes no page | `test_refusal.py::test_a_missing_input_is_a_usage_error_that_names_the_step_to_run_first` | ✅ Pass |
| 9. Same structure on all three systems, forward-slash links | `test_drawn.py::test_no_written_file_holds_a_backslash` (Linux only, see follow-ups) | ✅ Pass |

Full gate: `tests-evidences/verdict.json` passed, and `tests-evidences/pytest.txt` gives 37558 passed. That run happened after the K20 change.

## 🔦 Look at first

- **The read-only guarantee:** `src/hscaffold/module/adoption/screen/spec/agent/agent.py` (`_snapshot`, `_refuse_writes`, and `draw` passing `READ_ONLY_TOOLS`). The check runs even when the agent failed, so a write is never hidden by a failure.
- **Source checks:** `src/hscaffold/module/adoption/screen/spec/check/check.py` (`_exists`). It rejects absolute paths, backslashes, `..` and symlinks that leave the root, and it checks that the cited line is within the file.
- **Write order:** `src/hscaffold/module/adoption/screen/spec/drawing/drawing.py:188-245`. Every screen is drawn before any write, and the record is written last, so a screen left half written is drawn again.
- **Shared code:** `src/hscaffold/module/spec/coverage/file/file.py` (`cover`). It fills only an empty cell and keeps every other byte.
- **The K20 test-helper fix:** `tests/module/adoption/capture/step/step/helpers.py`. It is small, approved by the person, and leaves the return type as it was.

## 🧐 Assumptions accepted

- **K20, full suite not run by the worker:** accepted. `checks.py` ran it afterwards, and it passed.
- **Read-only agent, no command, proposals in place of overwrites, project-scope tools only, unowned interfaces reported, one retry, no rejected-statement list, no cost limit, confirming by removing the mark:** accepted. Each is the more cautious reading, or a point marked Proposed in UC-F10-08 and the roadmap.

## 🔜 Follow-ups

- EXPLAIN.md and IMPLEMENTATION.md are older than K20 and do not explain the `watched_processes()` fix.
- A skeleton page is never replaced by the agent's draft once a tool is configured. The draft only becomes a proposal.
- Refuse, or warn about, a retro folder inside the specifications tree (carried over).
- Add unit tests for `DrawnPage.proposal_of` and for the proposal line of the report (carried over).
- Fix the wording of README step 9, the retry loop in the Mermaid diagram, and the `DraftEntry.digest` docstring.
- Show AC 9 on Windows and macOS once CI has those jobs.
