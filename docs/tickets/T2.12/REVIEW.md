# 🎫 T2.12: Review note (confirm fixes, round 1)

**Verdict:** Approved. **Branch:** `feature/tickets`

All three earlier blocking findings are fixed. The fix diff adds no new blocking defect.

## 🔍 What changed in this round

- **`hscaffold init` now accepts a folder after an interview.** If `docs/` holds nothing but `INTERVIEW.md`, the folder check ignores it. If `docs/` holds any other file, the folder is still refused (BR-F1-04). See `FolderCheck._left_by_interview` in `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/setup/folders/folder_check.py`.
- **The criterion 5 end-to-end test now follows the real flow.** It writes `docs/INTERVIEW.md` before the wizard runs, and the wizard still asks no question the interview already answered.
- **Two READMEs were corrected.** The setup README no longer says the modes are missing from the command line. The commands README now explains the `--report` exit codes correctly.

## ☑️ Acceptance criteria

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. A topic with no state: the check exits non-zero and names the topic | `test_a_record_with_a_pending_topic_fails_the_check_and_names_the_topic`, tests-evidences/pytest.txt | Pass |
| 2. A settled record: the coverage report is shown | `test_a_settled_confirmed_record_shows_its_coverage_and_passes_the_check` | Pass (the assertion is weak, see follow-ups) |
| 3. A killed interview continues at the next question, answers unchanged | `test_a_killed_interview_resumes_at_the_next_unanswered_question` | Pass |
| 4. A revisit gives a new answer, keeps the old one in its history and sends the record back to review | `test_a_confirmed_record_revisited_keeps_the_old_answer_and_returns_to_review` | Pass |
| 5. A scripted interview: `harness.yaml` holds the keys and `hscaffold init` asks none of them | `test_a_scripted_interview_carries_its_keys_and_the_wizard_does_not_ask_them` (now writes `docs/INTERVIEW.md`), `test_a_docs_folder_holding_only_the_interview_record_is_accepted`, `test_a_docs_folder_holding_another_file_is_refused` | Pass |
| 6. An unconfirmed record is reported as not confirmed, and nothing is generated | `test_an_unconfirmed_record_says_that_it_is_not_confirmed` | Pass |

Checks: ruff check, ruff format and mypy are clean, and pytest has 6563 passed and 13 skipped (tests-evidences/).

## 🔦 Look at first

- **Folder check:** read `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/modules/setup/folders/folder_check.py`, `_left_by_interview` and `check`. A `docs/` folder is ignored only if it is a directory whose only entry is `INTERVIEW.md`. Any other content still counts as a project.
- **Writing `harness.yaml`:** read `/home/guillaume/Documents/Projects/Others/harness-scaffold/src/hscaffold/config/harness_config_file.py` (`write_keys`). Credentials are checked first, nothing is written when a value is refused, and no value is logged. This code did not change in this round.

## 🧐 Assumptions accepted

- A `docs/` folder that holds only `INTERVIEW.md` is not a project, because BR-F1-04 is read together with BR-F11-07. This is the narrowest exception that lets criterion 5 work.
- The earlier assumptions still stand: differences between the record and `harness.yaml` are listed, not settled; exit codes are 2 for two modes at once, and 0 or 1 for `--report`; the nearest topics use difflib; S-F11-02 is tested with pytest.

## 🔜 Follow-ups

- If a killed interview leaves a stray temp file inside `docs/`, or the system adds a `.DS_Store` there, `init` refuses the folder. Consider ignoring those files inside `docs/` too.
- The folder-check bullet of the setup README should say which interview files do not count as a project.
- The earlier follow-ups stay open:
  - `InterviewReport` reads `harness.yaml` itself instead of through `HarnessConfigFile`.
  - No command calls `InterviewRevisit.save` yet.
  - Only `--resume` carries the keys to `harness.yaml`.
  - The keys line of S-F11-02 in non-interactive output.
  - The weak assertions in the end-to-end tests.
