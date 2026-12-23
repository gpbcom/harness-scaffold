# 🎫 T2.09: Review note

**Verdict:** ✅ Approved · **Branch:** `ticket/T2.09`

## 🆕 What changed

- The setup state `.hscaffold/setup.json` (E-F1-02) is a frozen, kebab-case Pydantic pair, `SetupState` and `SetupStep`. The state's hash is checked as `sha256:` plus 64 lowercase hex characters, and step ids and orders must be unique.
- `SetupSequence` saves a step as `running` before its runner starts, and as `done` or `skipped` only after `perform` returns. A step that raises an SE error is saved as `failed`; any other exception (a kill) leaves it `running`. A rerun removes the leftover temporary files of `running` and `failed` steps before running them again. The state is removed once every step has finished.
- Every write goes through `AtomicWrite`: a temporary `.hscaffold-tmp` name, then `os.replace`, and identical bytes are not rewritten. The state file is saved this way after each change.
- `SetupResume` follows UC-F1-09: it refuses a damaged state, a finished setup (a manifest but no state) and a missing or changed `harness.yaml`, each before any write and each naming the file. It then shows the steps and asks "Resume the setup?" only in a terminal without `--config`, and plays the steps that are not done.
- No command calls the resume yet: `SetupStepRunner` is the interface the generation (T2.07) implements, and T2.13 wires `hscaffold init`.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Killed during step 3, rerun skips steps 1 and 2 and ends byte for byte like an uninterrupted run | `test_a_killed_run_skips_the_finished_steps_and_ends_like_an_uninterrupted_run`, `test_a_kill_during_a_step_leaves_it_running_and_the_next_play_resumes_there`; tests-evidences/pytest.txt | ✅ Pass (module level; the `init` entry is T2.13's) |
| 2. A `running` or `failed` step reruns from its start after its leftovers are removed, and is recorded `done` only after its files are written | `test_a_step_killed_half_way_is_rerun_from_its_start`, `test_a_failed_step_is_rerun_on_resume`, `test_a_step_is_running_in_the_saved_state_while_it_is_performed` | ✅ Pass |
| 3. A step that wrote its files but was killed before it was recorded reruns with the same bytes | `test_a_step_that_wrote_its_files_but_was_not_recorded_is_rerun_with_the_same_bytes`, `test_a_kill_after_the_files_are_written_runs_the_step_again` | ✅ Pass |
| 4. A finished setup is refused and no file changes | `test_a_finished_setup_is_refused_and_no_file_changes` | ✅ Pass |
| 5. A changed `harness.yaml` or an unparsable state stops the run, names the file and writes nothing | `test_an_edited_harness_yaml_stops_the_run_and_names_the_file`, `test_a_missing_harness_yaml_stops_the_run`, `test_a_state_that_is_not_json_stops_the_run_and_names_the_file_and_the_line`, the invalid-field tests of `test_state_file.py` | ✅ Pass |
| 6. No terminal, or `--config`, resumes without a question | `test_a_console_without_a_terminal_resumes_without_a_question`, `test_the_config_option_resumes_without_a_question_on_an_interactive_console` | ✅ Pass |
| 7. When the last step is `done`, the state is removed | `test_the_state_is_removed_at_the_end`, `test_an_uninterrupted_play_performs_the_five_steps_and_removes_the_state`, the `remove` tests of `test_state_file.py` | ✅ Pass |

The static checks also pass: tests-evidences/ruff-check.txt, ruff-format.txt and mypy.txt, and tests-evidences/pytest.txt (6218 passed, conventions included).

## 🔦 Look at first

- **The order of recording around `perform`:** `src/hscaffold/modules/setup/sequences/sequence.py`, `_play_step` and `play`. Check that a kill leaves `running`, that only an SE error becomes `failed`, and that `remove` runs only once every step has finished.
- **No refusal writes before its checks:** `src/hscaffold/modules/setup/resumes/resume.py`, `resume()` (find, then the manifest, then the hash, then show, then confirm, then play). Also look at `confirm()`, where input that ends in a terminal resumes (follow-up).
- **The paths come from the state file:** `src/hscaffold/models/setup/steps/step.py`, `validate_files`, which refuses absolute paths, drive letters, backslashes and `.` or `..` parts, and `AtomicWrite.remove_leftovers`, which only removes `<file>.hscaffold-tmp`. A tampered `setup.json` therefore cannot reach outside the project.
- **What is logged:** `src/hscaffold/modules/setup/states/state_file.py` logs only paths and exception type names. No values and no JSON text from the file reach the logs. There is no company data or identity concern in this engine.

## 🧐 Assumptions accepted

- Construction by alias only (kebab-case, D38), `files` required (E-F1-02), and `engine_version` free-form: all accepted, as they match the entity page.
- The Proposed items of E-F1-02 and UC-F1-09 (the state file, the engine version, the refusals, no resume option) are built as written.
- A missing `harness.yaml` counts as a changed configuration: accepted, as it is the conservative refusal.
- Input that ends in a terminal counts as unattended and resumes: accepted for the merge, but a follow-up asks for the conservative choice.
- No command calls the resume yet: accepted, because T2.13 wires `init` with the resume, as the roadmap says.
- The example `setup.json` in the README uses placeholder values: accepted.

## 🔜 Follow-ups

- `resume.py` `confirm()`: treat input that ends in a terminal as a no (UC-F1-09 4a), or let the error propagate as SummaryConfirmation does, and test it.
- `models/setup/README.md`: sort the keys of the example JSON as `to_json` writes them, and say that `reason` is absent when it is not set, rather than when it is empty.
- `modules/setup/README.md`: the status note says the wizard and the summary are still to come, which contradicts the sentences before it.
- `tests/conventions/helpers.py`: the reason given for the `step_runners` exemption names the wrong sibling folder.
- `tests/modules/setup/resumes/test_enums.py` is apart from the rest of the resume's tests in `tests/setup/resumes/`.
- `AtomicWrite` is the third temporary-and-rename writer: share it later, and consider an fsync before the rename for NFR-REL-04's power cut.
