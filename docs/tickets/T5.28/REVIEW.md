# 🎫 T5.28: Review note

**Verdict:** ✅ Approved · **Branch:** `feature/tickets` (uncommitted, main checkout)

Round 2 only confirmed the fixes: the six blocking findings of round 1 are resolved, and the fixes introduced no blocking defect. `verdict.json` was written after the fixes and reports every check that ran as passed: 15,733 engine tests and 3,433 harness tests, on the ticket's changes merged onto `origin/develop` 05ea576d. I read that evidence and did not run the tests again.

## 🆕 What changed

- The interview can be facilitated, topic by topic, by a panel of five role agents or by one technique. It is off by default.
- A proposal enters the record only when the person keeps it or types an answer. The rest is dropped.
- An objective keeps the value given, and the other bands are asked about. A band left open is recorded with its question.
- The engine's YAML data is in `src/hscaffold/conf/app.yaml`, its logging in `conf/logger.yaml` and its templates in `conf/templates/` (D56).
- **Round 2:** the error for a missing coverage section now names the file, with a test, and the READMEs describe the new places of the data.

## ☑️ Acceptance criteria

Round 1 left no blocking finding on a criterion. Round 2 did not review them again in full: the tests below are in `tests/module/setup/interview/facilitation/` and pass in `tests-evidences/pytest.txt`.

| Criterion | Evidence | Result |
| --- | --- | --- |
| 1. Facilitation off: same questions, same record, no agent | `test_it_is_off_by_default_when_not_enabled`, `test_a_facilitation_that_is_not_offered_changes_nothing_and_asks_no_agent`; no existing interview test was changed | ✅ Pass |
| 2. Each role proposes alone and is named | `test_each_ask_holds_only_the_record_text_and_the_topic`, `test_each_proposal_says_which_role_made_it` | ✅ Pass |
| 3. Only an accepted proposal enters the record | `test_a_proposal_is_never_recorded_unchosen_and_the_record_given_is_unchanged`, `test_a_kept_option_is_answered_by_the_person_with_the_role_as_its_source` | ✅ Pass |
| 4. The value is kept and the other bands are asked about | `test_a_value_given_is_kept_and_only_the_other_two_bands_are_asked`, `test_an_objective_with_one_value_is_never_refused`, `test_record_writes_one_answered_answer_and_one_open_answer_per_band_left_open` | ✅ Pass |
| 5. A technique that is stopped keeps what was kept | `test_a_technique_keeps_the_first_proposal_and_drops_the_rest_after_stop` | ✅ Pass |
| 6. A failure is printed and changes nothing | `test_a_failing_agent_prints_the_cause_and_changes_nothing`, `test_a_failing_technique_prints_the_cause_and_changes_nothing`, `test_it_is_not_offered_without_an_agent` | ✅ Pass, with a follow-up: a missing AI tool is only logged |

## 🔦 Look at first

- **Facilitation cannot be started by a user yet.** No command or configuration key calls it: `src/hscaffold/module/setup/interview/facilitation/facilitation.py`.
- **What enters the record, and in whose name:** `facilitation/choice/choice.py` and `facilitation/band/`. Read these line by line.
- **The agents get no tool**, and their output is validated before use: `facilitation/agent/headless/headless.py`.
- **The shared configuration reader.** Parsed documents are shared in the process, so a caller must never change a value in place: `src/hscaffold/core/config/app/file.py`.
- **The log file holds `DEBUG` lines at every level chosen.** Secrets are masked in both handlers: `src/hscaffold/core/terminal/log/setup.py`, `src/hscaffold/conf/logger.yaml`.

## 🧐 Assumptions accepted

- Facilitation is not wired into the command or `harness.yaml`: accepted, as UC-F11-08 marks those names as Proposed.
- Proposals not chosen are dropped: accepted, as criterion 3 asks.
- The facilitation never writes a file, the caller does: accepted, as it makes criterion 6 hold.
- Agents run at tier MID, with no tools and a 600-second timeout: accepted as the conservative choice, since no specification fixes them.
- One failing role fails the whole panel: accepted, as error flow 1 of UC-F11-08 allows.
- Duplicate questions are compared without case or extra spaces: accepted, as the use case gives no method.
- No agent proposes band values: accepted, since the bands are still asked about and never refused.
- The move to `conf/` has no acceptance criterion: accepted, as the person asked for it (`PROGRESS.md`, Events) and D56 states it.

## 🔜 Follow-ups

- `extension/adapter/ai/codex/README.md`, lines 189-190: the fix left a broken sentence.
- `conf/README.md`: the footer link to the root README leads above the repository.
- `extension/README.md`, lines 91-92: an unparsable `app.yaml` raises `SECatalogUnreadable`, not `SECatalogUnparsable`.
- `module/ticket/README.md`: line 304 still shows `plan/template/planner.md`, which was moved, and line 273 says T5.28 holds the Python pack's checks, which it does not build.
- Several corrected README lines are longer than 120 characters.
- `facilitation.py`: write the missing AI coding tool on the console, not only in the log.
