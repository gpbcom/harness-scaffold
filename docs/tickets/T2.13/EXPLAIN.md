# 🎫 T2.13: The `init` command wired end to end, with the resume

**Status:** ✅ Done · **Ticket:** [TICKET.md](TICKET.md) · **Choices and trade-offs:** [IMPLEMENTATION.md](IMPLEMENTATION.md) · **Review:** [REVIEW.md](REVIEW.md)

## 🔭 What it does

- `hscaffold init` runs the whole setup in one command: wizard, summary and its confirmation, `harness.yaml`, generation with progress, done screen.
- An `init` started on a folder with an interrupted setup resumes it before asking any question.
- Refusing the summary, or pressing Ctrl+C before the answer, leaves the folder as it was.
- The saved `harness.yaml` replays to the same files in another folder.

## 🏗️ How it works

1. **Launch:** `SetupLaunch.launch` first asks `SetupInterruption` to resume, then picks `InitFlow` (no configuration file) or `SetupReplay`, in [`src/hscaffold/modules/setup/launches/launch.py:54`](../../../src/hscaffold/modules/setup/launches/launch.py#L54). The resume call is at [line 68](../../../src/hscaffold/modules/setup/launches/launch.py#L68), the flow at [line 76](../../../src/hscaffold/modules/setup/launches/launch.py#L76), the replay at [line 78](../../../src/hscaffold/modules/setup/launches/launch.py#L78).
2. **Resume:** `SetupInterruption.resume` returns `None` when no setup state exists, so the launch goes on, in [`src/hscaffold/modules/setup/interruptions/interruption.py:106`](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L106). Otherwise it loads `harness.yaml` (a missing or invalid one raises `SESetupResumeConfigChanged`), builds the performer and runs `SetupResume` at [line 142](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L142). A declined resume exits 0 ([line 145](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L145)); a resumed one shows the done screen through `finish` ([line 152](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L152)); verification problems end in `finish` too ([line 161](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L161)); Ctrl+C prints the stopped line and exits 130 ([line 164](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L164)).
3. **Wizard:** `InitFlow.init` runs the wizard, which ends in memory, in [`src/hscaffold/modules/setup/init_flows/init_flow.py:189`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L189).
4. **Folder:** the project folder is created only now, recording the missing folders, because the summary and `harness.yaml` need it: [`src/hscaffold/modules/setup/init_flows/init_flow.py:110`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L110).
5. **Configuration:** `WizardConfiguration.build` turns the answers into a `HarnessConfig`, refusing missing sections with `SESetupConfigurationIncompleteError`, in [`src/hscaffold/modules/setup/configurations/configuration.py:59`](../../../src/hscaffold/modules/setup/configurations/configuration.py#L59).
6. **Preview and summary:** `SetupPreview.summary` gathers the files the packs and AI tool adapters will write, in [`src/hscaffold/modules/setup/previews/preview.py:85`](../../../src/hscaffold/modules/setup/previews/preview.py#L85).
7. **Confirmation:** `InitFlow.confirm` loops on edits, going back to the chosen step, until YES or NO, in [`src/hscaffold/modules/setup/init_flows/init_flow.py:159`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L159).
8. **Cleanup:** a `finally` removes the created folders, deepest first and only when empty, unless the answer is YES ([`init_flow.py:200`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L200), [`_remove_created`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L123)). Ctrl+C prints the cancelled line and exits 130 ([line 198](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L198)); NO exits 0 ([line 204](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L204)).
9. **Generation:** on YES, `SetupGeneration.generate` runs the steps ([`src/hscaffold/modules/setup/generations/generation.py:158`](../../../src/hscaffold/modules/setup/generations/generation.py#L158)), called from [`init_flow.py:214`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L214). The done screen is the public `finish`, shared with the resume, at [`generation.py:124`](../../../src/hscaffold/modules/setup/generations/generation.py#L124).
10. **End-to-end proof:** a `TerminalSession` drives the real console script under a pseudo-terminal ([`tests/e2e/inits/terminal_session.py:18`](../../../tests/e2e/inits/terminal_session.py#L18)), including the kill and the second `init` of [`test_init_resume.py:26`](../../../tests/e2e/inits/test_init_resume.py#L26).

## 📁 Files and lines changed

<!-- changes -->
| File | Change | Lines in the new version | Added | Removed |
| --- | --- | --- | --- | --- |
| [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) | Modified | [63](../../../src/hscaffold/commands/README.md#L63), [175-195](../../../src/hscaffold/commands/README.md#L175), [198-199](../../../src/hscaffold/commands/README.md#L198) | +24 | −14 |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | Modified | [16](../../../src/hscaffold/modules/setup/README.md#L16), [22-26](../../../src/hscaffold/modules/setup/README.md#L22), [28-29](../../../src/hscaffold/modules/setup/README.md#L28), [50](../../../src/hscaffold/modules/setup/README.md#L50), [161-225](../../../src/hscaffold/modules/setup/README.md#L161), [245-246](../../../src/hscaffold/modules/setup/README.md#L245), [285](../../../src/hscaffold/modules/setup/README.md#L285), [287](../../../src/hscaffold/modules/setup/README.md#L287), [674-678](../../../src/hscaffold/modules/setup/README.md#L674), [734-735](../../../src/hscaffold/modules/setup/README.md#L734), [737-738](../../../src/hscaffold/modules/setup/README.md#L737) | +87 | −19 |
| [`src/hscaffold/modules/setup/configurations/__init__.py`](../../../src/hscaffold/modules/setup/configurations/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/configurations/configuration.py`](../../../src/hscaffold/modules/setup/configurations/configuration.py) | Added | [1-91](../../../src/hscaffold/modules/setup/configurations/configuration.py#L1) | +91 | −0 |
| [`src/hscaffold/modules/setup/configurations/exceptions/__init__.py`](../../../src/hscaffold/modules/setup/configurations/exceptions/__init__.py) | Added | [1-11](../../../src/hscaffold/modules/setup/configurations/exceptions/__init__.py#L1) | +11 | −0 |
| [`src/hscaffold/modules/setup/configurations/exceptions/setup_configuration_errors.py`](../../../src/hscaffold/modules/setup/configurations/exceptions/setup_configuration_errors.py) | Added | [1-22](../../../src/hscaffold/modules/setup/configurations/exceptions/setup_configuration_errors.py#L1) | +22 | −0 |
| [`src/hscaffold/modules/setup/generations/generation.py`](../../../src/hscaffold/modules/setup/generations/generation.py) | Modified | [6](../../../src/hscaffold/modules/setup/generations/generation.py#L6), [124-157](../../../src/hscaffold/modules/setup/generations/generation.py#L124), [185](../../../src/hscaffold/modules/setup/generations/generation.py#L185) | +36 | −14 |
| [`src/hscaffold/modules/setup/init_flows/__init__.py`](../../../src/hscaffold/modules/setup/init_flows/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/init_flows/init_flow.py`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py) | Added | [1-220](../../../src/hscaffold/modules/setup/init_flows/init_flow.py#L1) | +220 | −0 |
| [`src/hscaffold/modules/setup/interruptions/__init__.py`](../../../src/hscaffold/modules/setup/interruptions/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/interruptions/interruption.py`](../../../src/hscaffold/modules/setup/interruptions/interruption.py) | Added | [1-166](../../../src/hscaffold/modules/setup/interruptions/interruption.py#L1) | +166 | −0 |
| [`src/hscaffold/modules/setup/launches/launch.py`](../../../src/hscaffold/modules/setup/launches/launch.py) | Modified | [10-12](../../../src/hscaffold/modules/setup/launches/launch.py#L10), [17](../../../src/hscaffold/modules/setup/launches/launch.py#L17), [55](../../../src/hscaffold/modules/setup/launches/launch.py#L55), [58](../../../src/hscaffold/modules/setup/launches/launch.py#L58), [61-64](../../../src/hscaffold/modules/setup/launches/launch.py#L61), [66-73](../../../src/hscaffold/modules/setup/launches/launch.py#L66), [75-76](../../../src/hscaffold/modules/setup/launches/launch.py#L75), [removed after 13](../../../src/hscaffold/modules/setup/launches/launch.py#L13), [removed after 77](../../../src/hscaffold/modules/setup/launches/launch.py#L77) | +20 | −8 |
| [`src/hscaffold/modules/setup/previews/__init__.py`](../../../src/hscaffold/modules/setup/previews/__init__.py) | Added | ➖ | +0 | −0 |
| [`src/hscaffold/modules/setup/previews/preview.py`](../../../src/hscaffold/modules/setup/previews/preview.py) | Added | [1-97](../../../src/hscaffold/modules/setup/previews/preview.py#L1) | +97 | −0 |
| [`tests/e2e/.graphify/GRAPH_REPORT.md`](../../../tests/e2e/.graphify/GRAPH_REPORT.md) | Modified | 🔄 generated | +57 | −37 |
| [`tests/e2e/.graphify/graph.svg`](../../../tests/e2e/.graphify/graph.svg) | Modified | 🔄 generated | +4867 | −2616 |
| [`tests/e2e/README.md`](../../../tests/e2e/README.md) | Modified | [25](../../../tests/e2e/README.md#L25), [66-79](../../../tests/e2e/README.md#L66), [157-171](../../../tests/e2e/README.md#L157), [293-299](../../../tests/e2e/README.md#L293), [311](../../../tests/e2e/README.md#L311), [327-330](../../../tests/e2e/README.md#L327) | +42 | −0 |
| [`tests/e2e/inits/conftest.py`](../../../tests/e2e/inits/conftest.py) | Added | [1-135](../../../tests/e2e/inits/conftest.py#L1) | +135 | −0 |
| [`tests/e2e/inits/terminal_session.py`](../../../tests/e2e/inits/terminal_session.py) | Added | [1-160](../../../tests/e2e/inits/terminal_session.py#L1) | +160 | −0 |
| [`tests/e2e/inits/test_init_refusals.py`](../../../tests/e2e/inits/test_init_refusals.py) | Added | [1-42](../../../tests/e2e/inits/test_init_refusals.py#L1) | +42 | −0 |
| [`tests/e2e/inits/test_init_replay.py`](../../../tests/e2e/inits/test_init_replay.py) | Added | [1-20](../../../tests/e2e/inits/test_init_replay.py#L1) | +20 | −0 |
| [`tests/e2e/inits/test_init_resume.py`](../../../tests/e2e/inits/test_init_resume.py) | Added | [1-68](../../../tests/e2e/inits/test_init_resume.py#L1) | +68 | −0 |
| [`tests/e2e/inits/test_init_setup.py`](../../../tests/e2e/inits/test_init_setup.py) | Added | [1-44](../../../tests/e2e/inits/test_init_setup.py#L1) | +44 | −0 |
| [`tests/setup/configurations/exceptions/test_setup_configuration_errors.py`](../../../tests/setup/configurations/exceptions/test_setup_configuration_errors.py) | Added | [1-43](../../../tests/setup/configurations/exceptions/test_setup_configuration_errors.py#L1) | +43 | −0 |
| [`tests/setup/configurations/test_configuration.py`](../../../tests/setup/configurations/test_configuration.py) | Added | [1-85](../../../tests/setup/configurations/test_configuration.py#L1) | +85 | −0 |
| [`tests/setup/generations/test_generation.py`](../../../tests/setup/generations/test_generation.py) | Modified | [21](../../../tests/setup/generations/test_generation.py#L21), [27](../../../tests/setup/generations/test_generation.py#L27), [155-167](../../../tests/setup/generations/test_generation.py#L155) | +15 | −0 |
| [`tests/setup/init_flows/init_flow/conftest.py`](../../../tests/setup/init_flows/init_flow/conftest.py) | Added | [1-81](../../../tests/setup/init_flows/init_flow/conftest.py#L1) | +81 | −0 |
| [`tests/setup/init_flows/init_flow/test_init_flow_edits.py`](../../../tests/setup/init_flows/init_flow/test_init_flow_edits.py) | Added | [1-51](../../../tests/setup/init_flows/init_flow/test_init_flow_edits.py#L1) | +51 | −0 |
| [`tests/setup/init_flows/init_flow/test_init_flow_refusals.py`](../../../tests/setup/init_flows/init_flow/test_init_flow_refusals.py) | Added | [1-58](../../../tests/setup/init_flows/init_flow/test_init_flow_refusals.py#L1) | +58 | −0 |
| [`tests/setup/init_flows/init_flow/test_init_flow_setup.py`](../../../tests/setup/init_flows/init_flow/test_init_flow_setup.py) | Added | [1-39](../../../tests/setup/init_flows/init_flow/test_init_flow_setup.py#L1) | +39 | −0 |
| [`tests/setup/interruptions/conftest.py`](../../../tests/setup/interruptions/conftest.py) | Added | [1-50](../../../tests/setup/interruptions/conftest.py#L1) | +50 | −0 |
| [`tests/setup/interruptions/stand_in_runner.py`](../../../tests/setup/interruptions/stand_in_runner.py) | Added | [1-14](../../../tests/setup/interruptions/stand_in_runner.py#L1) | +14 | −0 |
| [`tests/setup/interruptions/test_interruption.py`](../../../tests/setup/interruptions/test_interruption.py) | Added | [1-92](../../../tests/setup/interruptions/test_interruption.py#L1) | +92 | −0 |
| [`tests/setup/launches/test_launch.py`](../../../tests/setup/launches/test_launch.py) | Modified | [3](../../../tests/setup/launches/test_launch.py#L3), [9-10](../../../tests/setup/launches/test_launch.py#L9), [13](../../../tests/setup/launches/test_launch.py#L13), [18-19](../../../tests/setup/launches/test_launch.py#L18), [22](../../../tests/setup/launches/test_launch.py#L22), [36-59](../../../tests/setup/launches/test_launch.py#L36), [116-151](../../../tests/setup/launches/test_launch.py#L116) | +67 | −0 |
| [`tests/setup/previews/test_preview.py`](../../../tests/setup/previews/test_preview.py) | Added | [1-55](../../../tests/setup/previews/test_preview.py#L1) | +55 | −0 |
| **35 files** | | | **+6859** | **−2708** |
<!-- /changes -->

- [`src/hscaffold/modules/setup/configurations/configuration.py`](../../../src/hscaffold/modules/setup/configurations/configuration.py) and its [`exceptions`](../../../src/hscaffold/modules/setup/configurations/exceptions/setup_configuration_errors.py): answers to `HarnessConfig`, with a refusal of missing sections.
- [`src/hscaffold/modules/setup/previews/preview.py`](../../../src/hscaffold/modules/setup/previews/preview.py): the summary of what an init writes.
- [`src/hscaffold/modules/setup/init_flows/init_flow.py`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py): wizard, summary, cleanup and generation as one flow.
- [`src/hscaffold/modules/setup/interruptions/interruption.py`](../../../src/hscaffold/modules/setup/interruptions/interruption.py): the resume of an interrupted setup with its exit codes.
- [`src/hscaffold/modules/setup/generations/generation.py`](../../../src/hscaffold/modules/setup/generations/generation.py), lines [`124-156`](../../../src/hscaffold/modules/setup/generations/generation.py#L124-L156): the done screen moved into the public `finish`.
- [`src/hscaffold/modules/setup/launches/launch.py`](../../../src/hscaffold/modules/setup/launches/launch.py), lines [`54-78`](../../../src/hscaffold/modules/setup/launches/launch.py#L54-L78): resume first, then the flow or the replay.
- [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) and [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md): describe `init` from start to finish and the exit codes 0, 1, 2 and 130.
- [`tests/setup/`](../../../tests/setup/previews/test_preview.py) tests (configurations, previews, init flows, interruptions, launches, generations): unit tests of each new class.
- [`tests/e2e/inits/`](../../../tests/e2e/inits/conftest.py) and [`tests/e2e/README.md`](../../../tests/e2e/README.md): five test files over a pseudo-terminal for the five acceptance criteria.

## 🧪 How to test it

```bash
uv run pytest tests/e2e/inits -rs
uv run pytest tests/setup -n 2
```

## 🧾 Evidence

- [pytest](tests-evidences/pytest.txt): 6709 passed, 13 skipped.
- [mypy](tests-evidences/mypy.txt): success.
- [ruff check](tests-evidences/ruff-check.txt) and [ruff format](tests-evidences/ruff-format.txt).
- [onto develop](tests-evidences/onto-develop.txt), [ticket refs](tests-evidences/ticket-refs.txt), [reused verdict](tests-evidences/reused-verdict.txt).

## 🧐 Assumptions accepted

- The roadmap gives no exit code for a refused summary. The code returns 0 with nothing written, and [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) documents it. Accepted.
- Adding [`src/hscaffold/commands/README.md`](../../../src/hscaffold/commands/README.md) to K12's files in PLAN.md is an ownership fix with no change of scope. Accepted.

## 🔜 Follow-ups

| File | What to change |
| --- | --- |
| [`src/hscaffold/modules/setup/interruptions/interruption.py`](../../../src/hscaffold/modules/setup/interruptions/interruption.py), [`tests/setup/interruptions/test_interruption.py`](../../../tests/setup/interruptions/test_interruption.py) | `resume()` prints the "Generating <name>" header before `SetupResume` checks the hash and asks. A changed hash is refused after that header, against the class Note, and answering no shows "Generating demo" then "Nothing was changed.". Move the header and tracker into the RESUMED path, or correct the Note. Assert empty output in the changed-config test. |
| [`src/hscaffold/modules/setup/launches/launch.py`](../../../src/hscaffold/modules/setup/launches/launch.py), [`tests/setup/launches/test_launch.py`](../../../tests/setup/launches/test_launch.py) | With a pending state, `--config <path>` only switches the question off. The path is never compared with the folder's `harness.yaml`, where the replay would exit 2 with `SESetupReplayConfigElsewhereError`. Decide the rule, record it as an assumption, add a test. |
| [`src/hscaffold/commands/init/init.py`](../../../src/hscaffold/commands/init/init.py) | The docstring of `InitCommand.init` and its exit codes do not mention the resume, the generation after the summary, or 130 during the generation. |
| [`tests-evidences/pytest.txt`](tests-evidences/pytest.txt) | 13 skipped tests are not named, so nothing shows the seven pseudo-terminal tests of `tests/e2e/inits` ran. Add a `-rs` run of that folder. |
| [`src/hscaffold/modules/setup/interruptions/interruption.py`](../../../src/hscaffold/modules/setup/interruptions/interruption.py), [`src/hscaffold/modules/setup/generations/generation.py`](../../../src/hscaffold/modules/setup/generations/generation.py) | "problems from performer.diagnostic" is written twice in `SetupInterruption.resume` and again in `SetupGeneration.generate`. Move it into one helper, for example `finish(config, performer, started)` computing the problems itself. |
| [`src/hscaffold/modules/setup/interruptions/interruption.py`](../../../src/hscaffold/modules/setup/interruptions/interruption.py), [`src/hscaffold/modules/setup/init_flows/init_flow.py`](../../../src/hscaffold/modules/setup/init_flows/init_flow.py) | `SetupInterruption.resume` shares its name with `SetupResume.resume`, and `InitFlow.init` with `SetupWizard.init`, with other meanings and return types. Rename one of each pair or give each a base. |
| [`tests/e2e/inits/test_init_resume.py`](../../../tests/e2e/inits/test_init_resume.py) | The kill polls every 10 ms for a later step running. On a fast machine it can miss it and the run ends first. Consider a slower hook or a retry. |
| [`src/hscaffold/modules/setup/README.md`](../../../src/hscaffold/modules/setup/README.md) | The Structure tree lists the five new folders out of order, and line 174 joins two sentences with a semicolon. Wording only. |
| [`tests-evidences/`](tests-evidences/pytest.txt) | No evidence records a run of `readmes.py check` for the setup and commands folders after the README rewrite. Add it. |
