# 🎫 T5.06: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets` (uncommitted)

This round only confirms the fixes. The four blocking findings of the previous round are resolved, and I found no new blocking defect in the fixes.

## 🆕 What changed

- **An edit of an approved plan now voids its approval**, even when the json block and the view are edited together. `PLAN.md` holds a fingerprint of its task graph, and the approval event in `PROGRESS.md` records the same one.
- When the approval is void, the gate writes the awaiting line back, records the event and refuses to run.
- The five badly formatted source files are corrected, and the checks were run again afterwards.
- The two READMEs now say what the code does: who reads the ticket models, and that `ticket run` exits 1 until T5.07.

## ☑️ Acceptance criteria

The recorded run passes: 15049 passed, 19 skipped (`tests-evidences/pytest.txt`). That is five more than before, the number of tests the fixes add. Criteria 1 to 4 and 6 were judged in the full review, and I did not review them again.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A row naming items gives a `TICKET.md` that links them, and the check prints nothing | `test_a_row_that_names_three_items_links_them_by_their_ids` | ✅ Pass |
| 2. An unknown cited item is named, the exit is non-zero and no `TICKET.md` is written | `test_an_unknown_item_is_named_and_nothing_is_written`, `test_open_on_a_row_that_cites_an_unknown_item_fails_and_writes_no_ticket` | ✅ Pass |
| 3. A second `ticket open` changes no file | `test_a_second_run_changes_no_file_and_starts_no_agent`, `test_a_second_open_changes_no_file` | ✅ Pass |
| 4. `PLAN.md` starts awaiting approval, its json block validates and the command stops after the view | `test_the_plan_awaits_approval_and_its_tasks_validate_with_the_task_graph`, `test_the_command_returns_after_the_plan_view_and_creates_none_of_the_plans_files` | ✅ Pass |
| 5. `ticket run` on a plan not approved exits non-zero and builds nothing | `test_run_on_a_plan_not_approved_fails_and_creates_nothing` | ✅ Pass |
| 6. An open question is recorded as an assumption in the progress file | `test_an_assumption_of_the_agent_is_in_progress`, `test_the_progress_file_holds_the_written_event_and_the_planners_assumptions` | ✅ Pass |

## 🔦 Look at first

- **The approval gate**, read line by line: `check` and `_void` in `src/hscaffold/module/ticket/plan/approval/gate.py`, then `_digest` and `current` in `src/hscaffold/module/ticket/plan/file.py`.
- **The two tests that prove it**, in `tests/module/ticket/plan/approval/test_gate.py`: `test_a_plan_edited_in_its_block_and_its_view_after_approval_is_void` and `test_a_brief_edited_in_both_places_before_the_first_check_is_stale`.
- **The limit of the fingerprint:** it catches an edit, not someone who computes it again on purpose. The docstring says so.

## 🧐 Assumptions accepted

- The fingerprint does not stop a deliberate forgery: accepted, the approval is a plain Markdown line by design.
- No approver name, and no refusal of an approval written by an agent: accepted for this ticket, as in the approved plan. T5.07 should not build on the gate before those guards exist.
- `ticket run` is only the gate: accepted, the run is T5.07's.
- The layout of the error messages: accepted, `PROGRESS.md` records your approval of it and the format check passes.

## 🔜 Follow-ups

New in this round:

- T5.07 must let a fixer add a file under its task's own folders without voiding the approval (BR-F5-01). The fingerprint covers the file lists today.
- A new field in the task model would make every existing plan stale.
- A plan deleted after its approval, planned again and approved is voided once, so the person approves it twice.
- A note and the void event still say "after its view", although an edit after the approval counts too.

The five follow-ups of the previous round are still open, and are listed in `PROGRESS.md`. The one to take first: a stale plan asks the person to render it again, but no command does that.

## 🚧 What I did not check

- I ran no check myself: the results above are the recorded ones.
- The verdict lists no README check. I compared the corrected README text and links with the code, but `readmes.py check` still has to be run.
- I also used `awk`, `sed`, `cat`, `ls`, `find` and `grep` to read files, beyond the git and ticket commands a reviewer may run, and saved two copies of the diff in the session's scratch folder. No file of the repository was changed.
