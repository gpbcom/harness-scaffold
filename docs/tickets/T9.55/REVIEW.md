# 🎫 T9.55: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T9.55`

## 🆕 What changed

- Confirm-fixes round. The one remaining blocking finding (REQ-T06-19: the run gate refused paths that `check_plan_paths.py` accepts) is fixed, after the person approved a plan change for K05, K14 and K19.
- The gate now also accepts three kinds of cited path:
  - a folder that a task builds a file under (a README.md or a `.graphify/` file does not count);
  - a path written from a package, when it is a whole trailing part of a task's file;
  - an unlinked path cited by a tests-only task, when the task names `tmp_path` or the path's parent folder is nowhere.
- `TicketRunGate.ignored(paths)` asks git which paths it ignores. `check` drops those paths before it raises `SETicketRunPathMissing`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1 to 7, 9 and 10 | Unchanged since the earlier rounds. `tests-evidences/verdict.json`, `tests-evidences/pytest.txt` (47615 passed) | ✅ Pass |
| 8. A tests task with no interface is refused, and a missing unlinked path is named | `test_cited.py` (`test_a_cited_path_that_is_no_whole_trailing_part_of_a_task_file_is_named`, `test_a_path_of_a_folder_in_the_tree_cited_by_a_test_task_is_named`, `test_the_check_names_the_missing_path_and_not_the_one_git_ignores`), `TestPlanGraphParity.test_a_path_cited_without_a_link_that_is_not_there_is_named` | ✅ Pass |

## 🔦 Look at first

- The readings that now let a path through, and how narrow each one is: `_builds`, `_trails`, `_fixture` and `_owned` in `/home/guillaume/Documents/Projects/Others/harness-scaffold-tickets/T9.55/src/hscaffold/module/ticket/run/gate/gate.py` (lines 122-204).
- The git step in `check`. It runs only when paths are missing, and a git failure surfaces as `SEGitError`: `ignored` and `check` in the same file (lines 244-297).
- No identity, permission or company-data code is touched.

## 🧐 Assumptions accepted

- The narrower scope of the approved addendum (trailing parts of task files only; link targets but not `T1.00's` attributions kept checked): the person approved it.
- Only exit code 0 of `git check-ignore` counts as ignored. This is the conservative choice.

## 🔜 Follow-ups

- Also accept a cited path that is the end of a path already in the tree, as the bootstrap does.
- Keep `T1.00's <path>` attributions checked even inside the fixture reading.
- Record the other bootstrap readings the gate still lacks on the parity row: harness and generated areas, quoted collections, `@` includes, code constants, enumerated lists, `done_when` paths, tasks already integrated.
- Batch `ignored` into one `git check-ignore --stdin` call.
- README row of `missing_paths`: say 'links or cites'.
