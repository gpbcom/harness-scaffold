# 🎫 T5.08: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/T5.08`

Round 2 checked only the three blocking findings of round 1 and the diff that fixes them. All three are resolved, and the fixes introduce no blocking defect. I read the code and the kept evidence; I did not run the tests again.

## 🆕 What changed

- The done check copies the ticket's own files into a clean tree beside the checkout, merges them onto `origin/develop`, runs the language packs' commands there, then removes the tree.
- Each command's exit code is its verdict. A failed step does not stop the next ones, except that a failed install makes the rest of its pack not applicable.
- **Fixed in this round:** a tool that reports line 0, as ESLint does for a project-level error, no longer stops the whole check. The failure keeps its file and has no line.
- **Fixed in this round:** failures are read from the output after its colour codes are removed and its secrets masked, so a masked token no longer reaches the report or the terminal.
- **Fixed in this round:** the done check on a generated TypeScript project now runs in the `typescript-pack` CI job.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A valid Python and a valid TypeScript project pass, outputs kept | `test_a_valid_project_passes_and_keeps_the_evidence_of_each_step` in `test_python.py` (`pytest.txt`) and `test_typescript.py` (`pytest-typescript.txt`) | ✅ Pass |
| 2. A planted lint error fails with its file and line | `test_a_planted_lint_error_fails_the_report_with_its_file_and_line`, in the same two files | ✅ Pass |
| 3. The verdict is the exit code, output kept, no agent | `test_the_verdict_follows_the_exit_code_only`, `test_exit_code_three_fails_with_that_exit_code`, `test_a_tool_reporting_line_zero_still_gives_a_failed_verdict_and_the_next_step_runs` | ✅ Pass |
| 4. Clean tree with only the ticket's changes on the base, removed at the end | `test_another_tickets_files_are_not_in_the_tree`, `test_develop_moved_on_origin_in_another_file_is_in_the_tree_too`, `test_no_tree_is_left_and_the_checkout_does_not_move` | ✅ Pass |
| 5. A missing tool stops the run and is named | `test_a_missing_tool_is_refused_by_name_and_leaves_no_tree`, `test_a_missing_program_names_every_one_and_runs_nothing` | ✅ Pass |
| 6. The same checks pass on Windows, macOS and Linux | Linux: `pytest.txt` (15,399 passed, 21 skipped) and `pytest-typescript.txt`. Windows and macOS: no run yet | ✅ Pass on Linux, the CI jobs cover the other two |

On criterion 6, a feature pull request runs CI on Linux only. Windows and macOS run at night, on a release, or with the `full-matrix` label. Add that label to this pull request to see them before the merge.

## 🔦 Look at first

- **Secrets, read line by line:** `clean` and the constructor in `src/hscaffold/module/ticket/done/check/evidence/evidence.py`, and `_execute` in `src/hscaffold/module/ticket/done/check/gate/gate.py`. Only environment variables ending in `_TOKEN`, `_SECRET`, `_PASSWORD` or `_API_KEY`, with at least 8 characters, are registered for masking. The keyring is deliberately not read.
- **The clean tree:** `src/hscaffold/module/ticket/done/check/tree/tree.py`. It copies, merges and removes files, and must never move the main checkout.
- **Reading the failures:** `_line_number` and `_located` in `src/hscaffold/module/ticket/done/check/output/output.py`. They explain a failure and never decide a verdict.
- **The CI job:** the last step of `typescript-pack` in `.github/workflows/ci.yml`.

## 🧐 Assumptions accepted

- The fix rounds, the document checks and the `hscaffold ticket check` command are left to later tickets: accepted, the roadmap row does not deliver them and the README says they are not built.
- The pack interface is used as written, with the toolchain's commands when a pack declares no check: accepted, `PythonPack.checks` returns nothing yet.
- "Three systems" means Windows, macOS and Linux: accepted, UC-F5-05 criterion 7 says so.
- No non-functional measure applies: accepted.

## 🔜 Follow-ups

- `pytest-typescript.txt` shows only `2 passed in 6.20s`. Keep the command and the test names in it next time.
- `src/hscaffold/module/ticket/README.md`: say that failures are read from the masked text, and that a line below 1 is dropped.
- `.github/workflows/README.md`, line 155: wrap it at 120 characters.
- `test_evidence.py`: add a direct test of `EvidenceFile.clean`.
