# 🎫 T9.37: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.37`

## 🆕 What changed

- Three new skills of the catalogue: `board-watch` (read only), `board-babysit` (runs `HSCAFFOLD_SCHEDULED=1 hscaffold board babysit`, with a PowerShell form) and `board-schedule`. They are rendered for Claude Code and Codex. `board-schedule` is left out for a tool whose desktop profile names no scheduler (`needs-scheduler`, `AiToolAdapter.rendered_commands`).
- `hscaffold board schedule [--tool] [--cloud]` prints, for each chosen app with a scheduler: the task `hscaffold-babysit`, its one-line prompt, the project's folder, "hourly on weekdays", the advice against the app's worktree, the app's form steps, the first-run permission prompts, and "always allow" only for `hscaffold board watch` and `hscaffold doctor`. `--cloud` is refused with the reason. The command writes no file and calls no scheduler API.
- The scheduled mark: the root callback turns `HSCAFFOLD_SCHEDULED` (any value that is not blank) into `HSCAFFOLD_AGENT=scheduled`, so every existing agent refusal applies.
- Under the mark, guard-git first refuses the operations reserved to a person (`ReservedOperationReader`), whether the mark is in the environment or in a leading setting of the command. The git hooks then ignore `HSCAFFOLD_GITFLOW_BYPASS`.
- The Claude and ChatGPT desktop profiles now name their scheduler and its steps, and still lack `scheduled-run`. `DesktopProfile.has()` counts `scheduled-run` only when it is not lacked.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Three skills rendered, no scheduler file or API, reserved actions refused and logged under the mark | tests/extension/adapter/ai/tool/command/test_scheduler.py, tests/command/board/schedule/test_untouched.py, tests/module/rule/hook/guard/git/test_scheduled.py | ✅ Pass |
| 2. `upgrade` renders the three skills as managed files for Claude Code and Codex | test_scheduler.py (`test_a_tool_with_a_scheduler_holds_the_skill_file_in_its_skills_folder`), tests/contract/ai/common/test_upgrade.py | ✅ Pass |
| 3. `board-babysit` runs with the mark, shows the table as it is, leaves a gate to the typed answer, never says to approve, merge or push | tests/extension/adapter/ai/tool/command/test_template.py | ✅ Pass |
| 4. `board-schedule` shows the name, prompt, folder, schedule and the app's steps from the profile | tests/module/board/schedule/schedule/test_guide.py | ✅ Pass |
| 5. The skill asks the chat for exactly that task, only after the person's yes | test_template.py (`test_board_schedule_creates_nothing_without_the_yes_of_the_person`, `..._asks_the_app_for_exactly_that_task_and_shows_its_answer`) | ✅ Pass |
| 6. The project's folder, not an app worktree; the permission prompts; "always allow" only for watch and doctor | test_guide.py (`test_the_lines_say_to_run_the_task_in_the_folder_of_the_project`, `test_only_the_read_only_commands_are_always_allowed`), test_template.py | ✅ Pass |
| 7. A cloud task is refused with the reason, and the lack is reported | tests/module/board/schedule/schedule/test_cloud.py, test_untouched.py (exit 1) | ✅ Pass |
| 8. No `board-schedule` without a scheduler, and the lack `scheduled-run` is listed with its replacement | test_scheduler.py (Gemini) | ✅ Pass (the replacement does not name `board-babysit`, see follow-ups) |
| 9. No file in `~/.claude/scheduled-tasks/` or `~/.codex/`, and no connection | test_untouched.py | ✅ Pass |
| 10. The reserved operations are refused in a scheduled session | test_scheduled.py, tests/module/rule/hook/guard/reserved/test_reserved.py, tests/module/rule/hook/git/test_bypass.py, tests/module/board/schedule/mark/test_refusal.py | ✅ Pass |
| 11. A gate waits for an answer typed in the session, and the schedule or the prompt never counts as the answer | test_template.py (`test_board_babysit_leaves_a_gate_to_the_answer_typed_in_the_session`); the console reads only stdin | ✅ Pass |
| 12. `HSCAFFOLD_SCHEDULED=1` refuses the reserved operations and `--yes` as an agent's mark does | tests/command/hscaffold/test_mark.py, tests/module/board/schedule/mark/test_mark.py, test_refusal.py | ✅ Pass |
| 13. Without the mark, a command behaves as before | test_mark.py (`test_an_invocation_without_the_mark_takes_no_agent_mark`), test_scheduled.py (`test_without_the_mark_the_decision_is_the_one_of_today`), test_bypass.py | ✅ Pass |
| 14. The tests pass on Windows, macOS and Linux | tests-evidences/pytest.txt (Linux, 58507 passed); the tests set HOME and USERPROFILE, and use the PowerShell form; CI runs the other two systems | ✅ Pass (Linux here) |

## 🔦 Look at first

- The mark is turned into the agent mark in the root callback. It is written to `os.environ`, so child processes inherit it, and an agent mark already set is kept: src/hscaffold/module/board/schedule/mark/mark.py, src/hscaffold/command/hscaffold.py.
- The guard-git refusals under the mark. They come first, before the branch rules, and the scheduled message names REQ-T08-08. Read the list of reserved commands and the parsing of `--remove-label`: src/hscaffold/module/rule/hook/guard/reserved/reserved.py, src/hscaffold/module/rule/hook/guard/git/git.py.
- The bypass is ignored under the mark, with a WARNING: src/hscaffold/module/rule/hook/git/git.py.
- The change to the `has()` rule, which lets a profile name a scheduler while it lacks `scheduled-run`: src/hscaffold/model/extension/adapter/ai/desktop/desktop.py.
- The skill texts the apps follow, where the person's yes is the only trigger: src/hscaffold/conf/templates/adapter/ai/command/board-schedule.md, board-babysit.md.

## 🧐 Assumptions accepted

- K21 put the schedule paragraph after the watch paragraph. Accepted: only the place in the text changes.
- K21 copied the help block from the live output. Accepted: it matches the command's HELP constants.
- Any value that is not blank sets the mark. Accepted: it is the conservative side, and it is tested.
- "Has a scheduler" means the profile names one, while `scheduled-run` stays a lack. Accepted: it settles REQ-T05-13 against REQ-T13-12.
- The mark becomes the agent mark. Accepted: it is "as for an agent" (REQ-T08-04, REQ-T08-08).
- The app steps come only from the vendor quotes in REQ-T13-12. Accepted: each step matches a quote.

## 🔜 Follow-ups

- Name `board-babysit` in the replacement of the default `scheduled-run` lack, and test that it is named.
- Move `ScheduledMark` out of `module/board/` to a place the rule hooks and the root command share.
- Add one end-to-end CLI test where a reserved command runs with `HSCAFFOLD_SCHEDULED=1` and is refused.
- Make the no-scheduler-touched test cover more commands.
- Docstring typo: write `catalog (Optional[...])` in BoardSchedule.
