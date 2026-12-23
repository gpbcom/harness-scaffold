# 🎫 T2.09: Resume of an interrupted setup

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- Records each setup step in `.hscaffold/setup.json` as it starts and ends, so that a stop loses at most the step in progress.
- Plays the steps in order and, on a rerun, skips the ones that are `done` and runs again those left `running` or `failed`, after removing their leftover temporary files.
- Refuses to resume a damaged state, a finished setup, or a setup whose `harness.yaml` changed, each naming its file and writing nothing.
- Asks "Resume the setup?" only in a terminal without `--config`, and removes the state when the last step has finished.
- No command calls it yet: the generation (T2.07) supplies the step runner and T2.13 wires `hscaffold init`.

## 🏗️ How it works

1. **The model:** a step is a frozen, kebab-case Pydantic model with an id, an order, a state, its files and its times, in [`src/hscaffold/models/setup/steps/step.py`](../../../src/hscaffold/models/setup/steps/step.py). Its files are relative paths only, checked in [`src/hscaffold/models/setup/steps/step.py:141`](../../../src/hscaffold/models/setup/steps/step.py#L141), and the moves `as_running`, `as_done`, `as_failed` and `as_skipped` start at [`src/hscaffold/models/setup/steps/step.py:298`](../../../src/hscaffold/models/setup/steps/step.py#L298). The states are in [`src/hscaffold/models/setup/steps/enums.py`](../../../src/hscaffold/models/setup/steps/enums.py).
2. **The state:** [`src/hscaffold/models/setup/states/state.py`](../../../src/hscaffold/models/setup/states/state.py) holds the config hash and the steps. The hash is `sha256:` and 64 lowercase hex characters ([`state.py:52`](../../../src/hscaffold/models/setup/states/state.py#L52)), ids and orders are unique, and `with_step` rebuilds and revalidates the state ([`state.py:161`](../../../src/hscaffold/models/setup/states/state.py#L161)).
3. **The atomic write:** [`src/hscaffold/modules/setup/atomic_writes/atomic_write.py:50`](../../../src/hscaffold/modules/setup/atomic_writes/atomic_write.py#L50) writes a `.hscaffold-tmp` file then `os.replace`, and skips identical bytes. `remove_leftovers` ([`atomic_write.py:84`](../../../src/hscaffold/modules/setup/atomic_writes/atomic_write.py#L84)) removes only those temporary files of a step.
4. **The state file:** [`src/hscaffold/modules/setup/states/state_file.py`](../../../src/hscaffold/modules/setup/states/state_file.py) reads (`parse`, [`line 171`](../../../src/hscaffold/modules/setup/states/state_file.py#L171)), writes (`save`, [`line 200`](../../../src/hscaffold/modules/setup/states/state_file.py#L200)) and removes (`remove`, [`line 225`](../../../src/hscaffold/modules/setup/states/state_file.py#L225)) it. A model refusal becomes `SESetupStateFileInvalid` ([`line 102`](../../../src/hscaffold/modules/setup/states/state_file.py#L102)).
5. **The runner interface:** [`src/hscaffold/modules/setup/step_runners/step_runner.py:20`](../../../src/hscaffold/modules/setup/step_runners/step_runner.py#L20) declares `perform`, which returns `None` for done or a reason for skipped. T2.07 implements it.
6. **Beginning:** `begin` builds the state with the hash of `harness.yaml` and saves it ([`src/hscaffold/modules/setup/sequences/sequence.py:144`](../../../src/hscaffold/modules/setup/sequences/sequence.py#L144)).
7. **Playing a step:** `_play_step` removes the step's leftovers, saves it `running`, then calls the runner ([`sequence.py:91`](../../../src/hscaffold/modules/setup/sequences/sequence.py#L91)). Only after `perform` returns is it saved `done` or `skipped`. An `SEException` saves `failed` and raises `SESetupSequenceStepFailed`; any other exception (a kill) leaves `running`.
8. **Playing the sequence:** `play` runs `steps_to_run()` in order and removes the state once every step has finished ([`sequence.py:161`](../../../src/hscaffold/modules/setup/sequences/sequence.py#L161)).
9. **Resuming:** `resume()` ([`src/hscaffold/modules/setup/resumes/resume.py:163`](../../../src/hscaffold/modules/setup/resumes/resume.py#L163)) does, in this order: `find` ([`line 84`](../../../src/hscaffold/modules/setup/resumes/resume.py#L84), a damaged state refuses), the manifest check (a manifest without a state is a finished setup), `check_config` ([`line 102`](../../../src/hscaffold/modules/setup/resumes/resume.py#L102), a missing or changed `harness.yaml` refuses), `show` ([`line 123`](../../../src/hscaffold/modules/setup/resumes/resume.py#L123)), `confirm` ([`line 142`](../../../src/hscaffold/modules/setup/resumes/resume.py#L142), no question with `--config` or no terminal), then `play`. No refusal writes before its check.

```mermaid
flowchart TD
    A[resume] --> B{state file}
    B -- damaged --> X1[refuse, name file]
    B -- none, manifest --> X2[refuse, finished]
    B -- none --> N[no setup]
    B -- found --> C{harness.yaml hash}
    C -- changed or missing --> X3[refuse, name file]
    C -- same --> D[show steps] --> E{confirm}
    E -- no --> F[declined, nothing changed]
    E -- yes --> G[play steps not done] --> H[remove state]
```

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/models/setup/README.md`](../../../src/hscaffold/models/setup/README.md) | Modified | [18-19](../../../src/hscaffold/models/setup/README.md#L18), [166-257](../../../src/hscaffold/models/setup/README.md#L166), [286-292](../../../src/hscaffold/models/setup/README.md#L286), [302-303](../../../src/hscaffold/models/setup/README.md#L302) | +103 | −1 |
| [`src/hscaffold/models/setup/states/__init__.py`](../../../src/hscaffold/models/setup/states/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/states/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/states/exceptions/__init__.py`](../../../src/hscaffold/models/setup/states/exceptions/__init__.py) | Added | [1-21](../../../src/hscaffold/models/setup/states/exceptions/__init__.py#L1) | +21 | −0 |
| [`src/hscaffold/models/setup/states/exceptions/setup_state_exceptions.py`](../../../src/hscaffold/models/setup/states/exceptions/setup_state_exceptions.py) | Added | [1-32](../../../src/hscaffold/models/setup/states/exceptions/setup_state_exceptions.py#L1) | +32 | −0 |
| [`src/hscaffold/models/setup/states/state.py`](../../../src/hscaffold/models/setup/states/state.py) | Added | [1-203](../../../src/hscaffold/models/setup/states/state.py#L1) | +203 | −0 |
| [`src/hscaffold/models/setup/steps/__init__.py`](../../../src/hscaffold/models/setup/steps/__init__.py) | Added | [1](../../../src/hscaffold/models/setup/steps/__init__.py#L1) | +1 | −0 |
| [`src/hscaffold/models/setup/steps/enums.py`](../../../src/hscaffold/models/setup/steps/enums.py) | Added | [1-44](../../../src/hscaffold/models/setup/steps/enums.py#L1) | +44 | −0 |
| [`src/hscaffold/models/setup/steps/exceptions/__init__.py`](../../../src/hscaffold/models/setup/steps/exceptions/__init__.py) | Added | [1-25](../../../src/hscaffold/models/setup/steps/exceptions/__init__.py#L1) | +25 | −0 |
| [`src/hscaffold/models/setup/steps/exceptions/setup_step_exceptions.py`](../../../src/hscaffold/models/setup/steps/exceptions/setup_step_exceptions.py) | Added | [1-40](../../../src/hscaffold/models/setup/steps/exceptions/setup_step_exceptions.py#L1) | +40 | −0 |
| [`src/hscaffold/models/setup/steps/step.py`](../../../src/hscaffold/models/setup/steps/step.py) | Added | [1-342](../../../src/hscaffold/models/setup/steps/step.py#L1) | +342 | −0 |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Modified | [25-28](../../../src/hscaffold/modules/setup/README.md#L25), [185-240](../../../src/hscaffold/modules/setup/README.md#L185), [309](../../../src/hscaffold/modules/setup/README.md#L309), [323-326](../../../src/hscaffold/modules/setup/README.md#L323) | +65 | −2 |
| [`src/hscaffold/modules/setup/atomic_writes/__init__.py`](../../../src/hscaffold/modules/setup/atomic_writes/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/atomic_writes/atomic_write.py`](../../../src/hscaffold/modules/setup/atomic_writes/atomic_write.py) | Added | [1-113](../../../src/hscaffold/modules/setup/atomic_writes/atomic_write.py#L1) | +113 | −0 |
| [`src/hscaffold/modules/setup/atomic_writes/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/atomic_writes/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/modules/setup/atomic_writes/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/modules/setup/atomic_writes/exceptions/atomic_write_errors.py`](../../../src/hscaffold/modules/setup/atomic_writes/exceptions/atomic_write_errors.py) | Added | [1-38](../../../src/hscaffold/modules/setup/atomic_writes/exceptions/atomic_write_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/modules/setup/resumes/__init__.py`](../../../src/hscaffold/modules/setup/resumes/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/resumes/enums.py`](../../../src/hscaffold/modules/setup/resumes/enums.py) | Added | [1-19](../../../src/hscaffold/modules/setup/resumes/enums.py#L1) | +19 | −0 |
| [`src/hscaffold/modules/setup/resumes/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/resumes/exceptions/__init__.py) | Added | [1-15](../../../src/hscaffold/modules/setup/resumes/exceptions/__init__.py#L1) | +15 | −0 |
| [`src/hscaffold/modules/setup/resumes/exceptions/setup_resume_errors.py`](../../../src/hscaffold/modules/setup/resumes/exceptions/setup_resume_errors.py) | Added | [1-48](../../../src/hscaffold/modules/setup/resumes/exceptions/setup_resume_errors.py#L1) | +48 | −0 |
| [`src/hscaffold/modules/setup/resumes/resume.py`](../../../src/hscaffold/modules/setup/resumes/resume.py) | Added | [1-190](../../../src/hscaffold/modules/setup/resumes/resume.py#L1) | +190 | −0 |
| [`src/hscaffold/modules/setup/sequences/__init__.py`](../../../src/hscaffold/modules/setup/sequences/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/sequences/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/sequences/exceptions/__init__.py) | Added | [1-13](../../../src/hscaffold/modules/setup/sequences/exceptions/__init__.py#L1) | +13 | −0 |
| [`src/hscaffold/modules/setup/sequences/exceptions/setup_sequence_errors.py`](../../../src/hscaffold/modules/setup/sequences/exceptions/setup_sequence_errors.py) | Added | [1-38](../../../src/hscaffold/modules/setup/sequences/exceptions/setup_sequence_errors.py#L1) | +38 | −0 |
| [`src/hscaffold/modules/setup/sequences/sequence.py`](../../../src/hscaffold/modules/setup/sequences/sequence.py) | Added | [1-178](../../../src/hscaffold/modules/setup/sequences/sequence.py#L1) | +178 | −0 |
| [`src/hscaffold/modules/setup/states/__init__.py`](../../../src/hscaffold/modules/setup/states/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/states/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/states/exceptions/__init__.py) | Added | [1-17](../../../src/hscaffold/modules/setup/states/exceptions/__init__.py#L1) | +17 | −0 |
| [`src/hscaffold/modules/setup/states/exceptions/setup_state_file_errors.py`](../../../src/hscaffold/modules/setup/states/exceptions/setup_state_file_errors.py) | Added | [1-58](../../../src/hscaffold/modules/setup/states/exceptions/setup_state_file_errors.py#L1) | +58 | −0 |
| [`src/hscaffold/modules/setup/states/state_file.py`](../../../src/hscaffold/modules/setup/states/state_file.py) | Added | [1-252](../../../src/hscaffold/modules/setup/states/state_file.py#L1) | +252 | −0 |
| [`src/hscaffold/modules/setup/step_runners/__init__.py`](../../../src/hscaffold/modules/setup/step_runners/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/step_runners/step_runner.py`](../../../src/hscaffold/modules/setup/step_runners/step_runner.py) | Added | [1-35](../../../src/hscaffold/modules/setup/step_runners/step_runner.py#L1) | +35 | −0 |
| [`tests/conventions/helpers.py`](../../../tests/conventions/helpers.py) | Modified | [32](../../../tests/conventions/helpers.py#L32) | +1 | −0 |
| [`tests/models/setup/states/test_state.py`](../../../tests/models/setup/states/test_state.py) | Added | [1-214](../../../tests/models/setup/states/test_state.py#L1) | +214 | −0 |
| [`tests/models/setup/steps/test_enums.py`](../../../tests/models/setup/steps/test_enums.py) | Added | [1-51](../../../tests/models/setup/steps/test_enums.py#L1) | +51 | −0 |
| [`tests/models/setup/steps/test_step.py`](../../../tests/models/setup/steps/test_step.py) | Added | [1-329](../../../tests/models/setup/steps/test_step.py#L1) | +329 | −0 |
| [`tests/modules/setup/resumes/test_enums.py`](../../../tests/modules/setup/resumes/test_enums.py) | Added | [1-26](../../../tests/modules/setup/resumes/test_enums.py#L1) | +26 | −0 |
| [`tests/setup/atomic_writes/test_atomic_write.py`](../../../tests/setup/atomic_writes/test_atomic_write.py) | Added | [1-101](../../../tests/setup/atomic_writes/test_atomic_write.py#L1) | +101 | −0 |
| [`tests/setup/helpers.py`](../../../tests/setup/helpers.py) | Added | [1-34](../../../tests/setup/helpers.py#L1) | +34 | −0 |
| [`tests/setup/resumes/test_resume.py`](../../../tests/setup/resumes/test_resume.py) | Added | [1-220](../../../tests/setup/resumes/test_resume.py#L1) | +220 | −0 |
| [`tests/setup/scripted_runner.py`](../../../tests/setup/scripted_runner.py) | Added | [1-48](../../../tests/setup/scripted_runner.py#L1) | +48 | −0 |
| [`tests/setup/sequences/state_reading_runner.py`](../../../tests/setup/sequences/state_reading_runner.py) | Added | [1-24](../../../tests/setup/sequences/state_reading_runner.py#L1) | +24 | −0 |
| [`tests/setup/sequences/test_sequence.py`](../../../tests/setup/sequences/test_sequence.py) | Added | [1-153](../../../tests/setup/sequences/test_sequence.py#L1) | +153 | −0 |
| [`tests/setup/states/test_state_file.py`](../../../tests/setup/states/test_state_file.py) | Added | [1-166](../../../tests/setup/states/test_state_file.py#L1) | +166 | −0 |
| **42 files** | | | **+3271** | **−3** |
<!-- /changes -->

- [`src/hscaffold/models/setup/steps/`](../../../src/hscaffold/models/setup/steps/step.py) and [`states/`](../../../src/hscaffold/models/setup/states/state.py): new `SetupStep`, `SetupState`, their enums and exceptions (steps 1 and 2).
- [`src/hscaffold/modules/setup/atomic_writes/`](../../../src/hscaffold/modules/setup/atomic_writes/atomic_write.py): the temporary-name-and-rename writer and its errors.
- [`src/hscaffold/modules/setup/states/state_file.py`](../../../src/hscaffold/modules/setup/states/state_file.py): read, write and remove `setup.json`, with its error family.
- [`src/hscaffold/modules/setup/step_runners/step_runner.py`](../../../src/hscaffold/modules/setup/step_runners/step_runner.py): the interface T2.07 implements.
- [`src/hscaffold/modules/setup/sequences/sequence.py`](../../../src/hscaffold/modules/setup/sequences/sequence.py): the recording order around `perform`.
- [`src/hscaffold/modules/setup/resumes/resume.py`](../../../src/hscaffold/modules/setup/resumes/resume.py) and [`enums.py`](../../../src/hscaffold/modules/setup/resumes/enums.py): the resume and its `ResumeOutcome`.
- [`src/hscaffold/models/setup/README.md`](../../../src/hscaffold/models/setup/README.md) and [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md): the setup state (line 166) and "Resuming an interrupted setup" (line 185) sections.
- [`tests/conventions/helpers.py:30`](../../../tests/conventions/helpers.py#L30): `modules/setup/step_runners` added to `UNRELATED_SIBLINGS`.
- Tests: [`tests/models/setup/`](../../../tests/models/setup/states/test_state.py) for the models, [`tests/setup/`](../../../tests/setup/sequences/test_sequence.py) for the writer, state file, sequence and resume, with the helpers [`tests/setup/helpers.py`](../../../tests/setup/helpers.py) and [`tests/setup/scripted_runner.py`](../../../tests/setup/scripted_runner.py), and [`tests/modules/setup/resumes/test_enums.py`](../../../tests/modules/setup/resumes/test_enums.py).

## 🧪 How to test it

```bash
uv run pytest tests/models/setup tests/setup tests/modules -n 2
uv run pytest tests/conventions -n 2
uv run ruff check src tests && uv run mypy src
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 6218 passed, 13 skipped, conventions included.
- [ruff check](tests-evidences/ruff-check.txt), [ruff format](tests-evidences/ruff-format.txt) and [mypy](tests-evidences/mypy.txt): pass.
- [Onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [plan view](tests-evidences/plan-view.txt) and [planner facts](tests-evidences/planner-facts.md).

## 🧐 Assumptions accepted

- K02/K08/K11: `SetupState` and `SetupStep` are validated by alias only (kebab-case keys), so states are built through `model_validate` (D38).
- K02: `SetupStep` requires `files`, as E-F1-02 marks it required.
- K08: `EXIT_CODE` USAGE is inherited from `SEInvalidModelException`, as in the sibling exception files.
- K08: `engine_version` is only stripped and checked non-empty, as E-F1-02 gives no format.
- K08: the `config_hash` format is repeated through two `ClassVar`s, because the models layer may not import `hscaffold.managed`.
- K04: the tests compare `ordered_steps()`, `config_hash` and `engine_version`; file-level sorting stays covered by the `to_json` test.
- K10: a missing path surfaces as `SESetupStateFileUnreadable` from `parse()`, and `read()` returns `None` first.
- K10/K11: the error families redeclare `EXIT_CODE` to satisfy the Attributes docstring rule.
- K10: model validation errors are re-raised as `SESetupStateFileInvalid`, prefixed with the path, with the model's cause and action kept.
- K11: `step_runners` is in `UNRELATED_SIBLINGS` because the interface fixes the name.
- K11: `_play_step` catches only `SEException`, so a kill leaves the step running.
- K06: the enum test was moved, not copied.
- K12: a missing or unreadable `harness.yaml` is `SESetupResumeConfigChanged`, the conservative refusal.
- K12: the wording of `SESetupResumeFinished`'s action is the agent's own.
- K12: end of input in a terminal counts as unattended; accepted for the merge, with a follow-up.
- K13: the setup READMEs were extended, and say the resume is not called by any command (T2.13 wires it).
- K13: the example `setup.json` uses placeholder values; the key-order fix is a follow-up.
- K13: the god nodes of the `modules/setup` README were kept; TKT-29 graphs are dormant here.
- K01: the `a_step` helper's type was widened to `Union[JsonValue, datetime]`.
- TICKET: the state file, the engine version, the refusals and the absence of a resume option are Proposed in E-F1-02 and UC-F1-09, and built as written.
- TICKET: the steps are not built here; T2.07 implements `SetupStepRunner` and T2.13 wires `init`.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/modules/setup/resumes/resume.py`](../../../src/hscaffold/modules/setup/resumes/resume.py), [`tests/setup/resumes/test_resume.py`](../../../tests/setup/resumes/test_resume.py), [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | `confirm()` ([`lines 152-156`](../../../src/hscaffold/modules/setup/resumes/resume.py#L152-L156)) turns `SETerminalNonInteractiveError` into UNATTENDED, so input that ends in a real terminal (Ctrl+D at the question) resumes. Treat it as a refusal (4a: exit 0, nothing changed) or let the error propagate as `SummaryConfirmation` does. Test the choice and update step 5 of the README. |
| [`src/hscaffold/models/setup/README.md`](../../../src/hscaffold/models/setup/README.md) | The example `setup.json` is said to come from `to_json` (`sort_keys=True`) but its step keys are not sorted: sort them (ended-at, files, id, order, reason, started-at, state, title). Say `reason` is absent when it is not set, not when empty: an empty reason is refused and `None` is left out. |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | The status note says the wizard and summary are still to come, contradicting the sentences before it. Limit it to the generation (T2.07), the replay (T2.08) and the init wiring (T2.13). |
| [`tests/conventions/helpers.py`](../../../tests/conventions/helpers.py) | The reason for `modules/setup/step_runners` names the wrong sibling. It clashes with `modules/setup/steps/`, the base of the wizard steps; reword it, for example "The runner of a generation step, unrelated to the wizard steps of steps/". |
| [`tests/modules/setup/resumes/test_enums.py`](../../../tests/modules/setup/resumes/test_enums.py) | The enum test is apart from the other resume tests in `tests/setup/resumes/`, forced by the enum-tests scanner. Bring them together by teaching the scanner the `tests/setup` mirror or moving the other tests. |
| [`src/hscaffold/modules/setup/atomic_writes/atomic_write.py`](../../../src/hscaffold/modules/setup/atomic_writes/atomic_write.py) | `AtomicWrite` is the third temporary-and-rename writer, after `HarnessConfigFile` and `InterviewRecordFile`: make it the shared one. Consider an fsync before `os.replace`, so a power cut cannot leave `setup.json` empty (it would be refused as damaged). |
