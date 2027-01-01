<p align="center">
  <h1 align="center">🧪 <code>e2e/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.13" src="https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <b>The end-to-end tests</b> run the product as a user does. They run a whole <b>generation</b> of <code>hscaffold init</code>
  on a temporary folder and check the project it writes, and they run the <b>interview</b> of <code>hscaffold</code> on a
  project and check the record it keeps: which topics are settled, what a revisit changes, and what a resume or a
  scripted run does with the answers. They also <b>replay</b> a <code>harness.yaml</code> through the installed
  <code>hscaffold</code> script, with no terminal, and check the bytes, the refusals and the second run. They run the real
  steps, with no stand-in for the generation or the interview. The <b>parity</b> suite proves that the engine does everything
  the bootstrap harness does before that harness is removed.
</p>

> [!NOTE]
> **Status:** `generation/` checks the generation that [`SetupGeneration`](../../src/hscaffold/module/setup/generation/generation.py)
> runs (T2.07). `interview/` checks the interview flow of F11, the pause, the review, the revisit and the scripted keys
> (T2.12). `replay/` checks the replay of a `harness.yaml` through the `hscaffold` script (T2.08). The checks of Windows,
> macOS and Linux are judged by CI, not by the machine that writes the tests. The generation and the interview are called
> directly, except the two command checks of the interview and every replay, which run the `hscaffold` script.
> `init/` runs the real `hscaffold init` under a pseudo-terminal (T2.13), with its wizard, its summary and its resume.
> `adoption/` checks the adoption of an existing Python project and of a TypeScript one with `hscaffold adopt --yes`
> (UC-F2-07, BR-F2-01): the backups, the doctor and the second run, on temporary copies of the samples.
> `packaging/install/` runs the install scripts `install.sh` and `install.ps1` against a stand-in release (T9.05).
> `benchmark/` checks the head-to-head against BMAD and OpenSpec (REQ-T11-06, T9.15): its harness part runs in CI with
> stand-in agents, and its full run is paid and left to the maintainer.
> `parity/` (T5.27) proves the engine does everything the bootstrap harness does before it is removed. A row the engine
> lacks is a strict expected failure, and its `failing` row holds that removal.

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [🚀 Usage](#-usage)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

This folder holds the tests that run the product as a user does: a generation writes a project in a temporary folder, and
the test reads what it wrote; an interview writes its record in a project, and the test reads the record back and runs
the command that reports it. The tests of each module sit beside its code, in `tests/`; the tests here cross several
modules at once, so they live apart. Each file of `generation/` is one class, `TestOutcomes` or `TestToolchains`, and
each runs one generation per test. `interview/` holds one class, `TestInterviewFlow`, whose tests each run one step of
the interview on its own project. `replay/` runs the installed `hscaffold` script, with no terminal, on a
`harness.yaml`: its `conftest.py` provides the runner, the file writer and the folder reader, and each of its two files
holds one class, `TestReplayOutcomes` or `TestReplayRefusals`. `adoption/` runs the installed `hscaffold adopt --yes` on
a temporary copy of an existing project, built from Python strings by its `sample.py`: a Python sample in `test_python.py`
and a TypeScript one in `test_typescript.py`, and a second run on the same project in `test_rerun.py`. Each test gets its
own copy in its `tmp_path`, so no sample is shared between tests.

The folder is specified by [02-functional](../../docs/specs/02-functional/README.md). The generation is the use case
[UC-F1-07](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
The interview flow is specified by the business rules
[BR-F11-01](../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-01-every-topic-is-answered-left-open-or-not-applicable-with-its-reason.md)
and [BR-F11-07](../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-07-a-technical-answer-already-given-is-not-asked-again-by-the-setup-wizard.md),
and the use cases
[UC-F11-04](../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-04-pause-and-resume-an-interview.md),
[UC-F11-05](../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-05-review-and-confirm-the-interview-record.md)
and [UC-F11-06](../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md).
The replay is specified by the use case
[UC-F1-08](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), its flow
[FL-F1-02](../../docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md), and the measure of
[reliability and repeatability](../../docs/specs/05-non-functional/reliability-and-repeatability.md#measure).
`benchmark/` holds the head-to-head: the measures, the scores, the spreads, the result page and the claim check of the
comparison, specified by [REQ-T11-06](../../docs/specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
and [D46](../../docs/specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md). Its own page is
[benchmark/README.md](benchmark/README.md).

The folder is filled from P2 of the [roadmap](../../docs/specs/00-vision/roadmap/README.md) on.

## 💼 Business logic

### The setup

`init/` checks the acceptance criteria of [UC-F1-09](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md),
[UC-F1-06](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
and [UC-F1-01](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) that a person meets
in a terminal:

| File | Criteria | What it checks |
| --- | --- | --- |
| `test_setup.py` | UC-F1-01 and UC-F1-06, criterion 3 | The screens come in order, and `harness.yaml` is saved, loads and leaves the state file gone |
| `test_refusals.py` | UC-F1-06, criterion 2 | Answering no at the summary writes nothing and exits 0; Ctrl+C at the summary exits 130 and writes nothing |
| `test_resume.py` | UC-F1-09, criteria 1, 2 and 5 | A killed setup is resumed before any question and gives the files of an uninterrupted run; a finished setup is refused |
| `test_replay.py` | FL-F1-02 | The saved `harness.yaml`, replayed in another folder with `--config`, gives the same files |

### The generation

The acceptance criteria 1 to 10 of [T2.07](../../docs/tickets/T2.07/TICKET.md) are the business checks. Each one is a test:

| Criterion | What it says | Test |
| --- | --- | --- |
| 1 | A Python project with its default toolchain passes `uv sync`, `uv run ruff check`, `uv run mypy` and `uv run pytest`, and holds `CLAUDE.md` and a manifest | `TestToolchains.test_a_python_project_with_its_default_toolchain_passes_uv_ruff_mypy_and_pytest` |
| 2 | A `harness.yaml` with a non-default toolchain gives that toolchain's skeleton, and the project passes its commands | `TestToolchains.test_a_python_project_with_the_poetry_toolchain_passes_the_poetry_commands` |
| 3 | The TypeScript pack passes `pnpm install`, `pnpm run lint`, `pnpm run test` and `pnpm run build` | `TestToolchains.test_a_typescript_project_passes_pnpm_install_lint_test_and_build` |
| 4 | `hscaffold doctor` reports the project healthy with exit code 0, and the manifest lists each managed file with its hash | `TestToolchains.test_hscaffold_doctor_reports_the_generated_project_healthy` and `TestToolchains.test_the_manifest_lists_each_managed_file_with_its_hash` |
| 5 | With `NO_COLOR` or no terminal, the progress is plain, one line at the start and one at the end of each step, with no question asked | `TestOutcomes.test_the_plain_output_has_no_escape_code_and_one_line_at_the_start_and_end_of_each_step` and `TestOutcomes.test_no_question_is_read_while_the_project_is_generated` |
| 6 | A failure in the third step leaves steps one and two `done`, the third `failed` with its cause, and no half-written file | `TestOutcomes.test_a_failure_in_the_third_step_leaves_the_first_two_done_and_the_third_failed` and `TestOutcomes.test_a_failure_leaves_no_half_written_file` |
| 7 | A file that exists and is in no manifest makes the step fail, names the file and leaves it unchanged | `TestOutcomes.test_an_existing_unmanaged_file_makes_the_step_fail_naming_it` and `TestOutcomes.test_an_existing_unmanaged_file_is_left_unchanged` |
| 8 | A Git host or a management tool whose adapter is not built is `skipped` with the reason `adapter not available yet`, and the exit code is 0 | `TestOutcomes.test_a_host_and_a_management_tool_without_adapter_are_skipped_and_the_exit_code_is_zero` |
| 9 | A summary that is not confirmed starts no generation, and the folder is as it was | `TestOutcomes.test_without_a_harness_file_the_generation_raises_and_the_folder_is_unchanged` (the closest check: without `harness.yaml`, nothing is written) |
| 10 | No key of `harness.yaml` and no generated file holds a credential | `TestToolchains.test_no_credential_of_the_environment_is_written_anywhere` |

Three more checks come from the same use case: two generations in two folders give the same bytes
(`TestOutcomes.test_two_generations_in_two_folders_give_the_same_bytes`), and a Python project with Claude Code is generated
in under five seconds (`TestOutcomes.test_a_python_project_with_claude_code_is_generated_in_under_five_seconds`).

A GitHub project is the one whose CI pipeline is written: its `.github/workflows/ci.yml` is on the disk, and the output holds no skipped CI line for `github`
(`TestOutcomes.test_a_github_project_ends_with_its_workflow_on_the_disk_and_no_skipped_ci_line`). The management tool without an adapter is still skipped.

### The interview

The tests of `interview/` check the business rules of F11 on a real record, written to `docs/INTERVIEW.md` of a project.
Each test proves one point of the flow:

| Test in `TestInterviewFlow` | What it proves | Rule or use case |
| --- | --- | --- |
| `test_a_record_with_a_pending_topic_fails_the_check_and_names_the_topic` | The check of `hscaffold interview --report` fails on a topic with no state, and names it (`TT-02`) | BR-F11-01 |
| `test_a_settled_confirmed_record_shows_its_coverage_and_passes_the_check` | A record whose topics are all settled and confirmed shows its coverage, and the check passes with exit code 0 | BR-F11-01, UC-F11-05 |
| `test_an_unconfirmed_record_says_that_it_is_not_confirmed` | A record that is settled but not confirmed is reported as `not confirmed`, and the check still passes | UC-F11-05 |
| `test_a_killed_interview_resumes_at_the_next_unanswered_question` | A stray half-written file left by a killed run is ignored, the record is not changed by the resume, and the next question is `FT-01.1` | UC-F11-04 |
| `test_a_record_with_every_topic_settled_has_no_next_question` | Once every topic is settled, a resume has no question left to ask | UC-F11-04 |
| `test_a_confirmed_record_revisited_keeps_the_old_answer_and_returns_to_review` | A revisit of a confirmed answer replaces it, keeps the old answer in its history, and sends the record back to review | UC-F11-06 |
| `test_a_scripted_interview_carries_its_keys_and_the_wizard_does_not_ask_them` | The keys of a scripted interview (`languages`, `git.host`) are written to `harness.yaml`, and the setup wizard skips the questions they answer, marking them `[from the interview]` | BR-F11-07 |

### The replay

The replay is the use case of a setup written by hand or by a previous run, run again on another machine or in CI. The
acceptance criteria 1 to 7 of [T2.08](../../docs/tickets/T2.08/TICKET.md) are the business checks, each run through the
installed `hscaffold` script, with no terminal. The tests of `replay/` check them:

| Criterion | What it says | Test |
| --- | --- | --- |
| 1 | Two folders replayed from the same `harness.yaml` hold the same bytes | `TestReplayOutcomes.test_the_same_file_replayed_in_two_folders_gives_the_same_bytes` |
| 2 | A language entry `{id, toolchain}` gives the skeleton of the named toolchain | `TestReplayOutcomes.test_a_poetry_language_entry_gives_the_poetry_skeleton` |
| 3 | With no terminal, the output is plain and no question is asked | `TestReplayOutcomes.test_a_run_without_a_terminal_prints_plain_output_and_asks_nothing` |
| 4 | An invalid file exits with code 2, names the field, and leaves the folder as it was | `TestReplayRefusals.test_an_invalid_file_exits_2_names_the_field_and_leaves_the_folder_as_it_was` |
| 5 | A file holding a token is refused with code 2, the field is named and the token is never printed | `TestReplayRefusals.test_a_file_holding_a_token_exits_2_names_the_field_and_never_prints_the_token` |
| 6 | A folder that holds a project exits with code 1, names the folder and changes nothing | `TestReplayRefusals.test_a_folder_that_holds_a_project_exits_1_and_names_the_folder` |
| 7 | A second run in the same folder changes no file and is not an error | `TestReplayOutcomes.test_a_second_run_in_the_same_folder_changes_no_file` |

A further check, `TestReplayRefusals.test_a_config_path_in_another_folder_exits_2`, covers a `--config` path that points
outside the folder of the command.

The byte-for-byte equality of criterion 1 is judged by CI on Windows and macOS, as well as on Linux, because CI runs the
same tests on each platform.

### Commands skipped when their tool is missing

The toolchain commands run on the machine that runs the tests, so a test that needs a tool the machine does not have is
skipped, not failed. [`run_command()`](generation/helpers.py) checks the executable named by the first word of each command
with `require()`, and calls `pytest.skip` with its name when it is not on the `PATH`. The tests that need one of them are:

| Executable | Needed by |
| --- | --- |
| `uv` | The Python default toolchain (criterion 1) |
| `poetry` | The Poetry toolchain (criterion 2) |
| `pnpm` | The TypeScript pack (criterion 3) |
| `git` | The `git-init` step, in the outcome tests and the generation of the project |
| `hscaffold` | The doctor check (criterion 4), and the interview's report, found beside the tests by `console_script()` |

A skip is reported by pytest with its reason, so a run on a machine without `pnpm` shows the TypeScript test as skipped,
and never as passed.

### The install scripts

`packaging/install/` checks the install scripts of [REQ-T10-05](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-05-install-scripts.md)
and the refusals of [REQ-T10-06](../../docs/specs/03-technical/t10-distribution/requirements/req-t10-06-checksums-and-signatures.md).
The acceptance criteria 1 to 10 of [T9.05](../../docs/tickets/T9.05/TICKET.md) are the business checks:

| Criterion | What it says | Test |
| --- | --- | --- |
| 1 | `install.sh` puts the entry script and the program under the home folder, with no question asked | `TestShellInstall.test_a_default_install_puts_the_entry_and_the_program_under_home` |
| 2 | The install folder setting moves the entry script | `TestShellInstall.test_the_install_dir_setting_moves_the_entry` |
| 3 | A requested version is downloaded from its own tag, and the output reports the installed version | `TestShellInstall.test_a_requested_version_is_downloaded_from_its_own_tag` and `TestShellInstall.test_the_run_prints_what_it_installed_and_the_program_version` |
| 4 | A second run changes nothing, and a folder off the Path gets its one Path line | `TestShellInstall.test_a_second_run_does_nothing` and `TestShellInstall.test_a_folder_off_the_path_gets_an_export_line_for_bash` |
| 5 | `install.ps1` installs under `%LOCALAPPDATA%`, adds the folder to the user Path only with `-AddToPath`, and adds it once | `TestPowershellInstall.test_the_user_path_is_unchanged_without_the_add_to_path_switch` and `TestPowershellInstall.test_the_add_to_path_switch_adds_the_folder_once` |
| 6 | A tampered archive is refused with exit code 1, and nothing is installed | `TestShellRefusal.test_a_tampered_archive_is_refused_and_leaves_nothing` and `TestPowershellRefusal.test_a_tampered_archive_is_refused_and_nothing_is_installed` |
| 7 | An invalid setting exits with code 2 before any request | `TestShellRefusal.test_a_version_that_is_not_a_version_is_refused` and `TestPowershellRefusal.test_an_invalid_setting_is_refused_before_any_request` |
| 8 | The output is plain, with no escape code, and stdin is closed | `TestShellInstall.test_the_output_has_no_escape_code_and_the_run_reads_no_input` and `TestPowershellInstall.test_the_output_has_no_escape_code_and_stdin_is_closed` |
| 9 | No request carries a credential, and no Python on the Path is run | `TestShellInstall.test_no_token_is_read_or_sent` and `TestShellInstall.test_a_python_on_the_path_is_never_run` |
| 10 | The temporary folder is empty after each run | `TestShellInstall.test_the_temp_folder_is_empty_after_the_run` and `TestPowershellInstall.test_the_temp_folder_is_empty_after_the_run` |

`test_lint.py` adds the static checks: the shebang, the stop on errors, `shellcheck` and `PSScriptAnalyzer` finding nothing,
and the `-AddToPath` switch.

### The parity with the bootstrap

The bootstrap harness, SimpleERP's ticket harness copied into `.claude/` ([D34](../../docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)),
is removed once phase P5 is done. [REQ-T06-19](../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md)
requires that the engine does everything the bootstrap does first. The parity checklist of [`docs/technical/parity.md`](../../docs/technical/parity.md)
lists each TKT rule, command and script of the bootstrap with the engine feature that replaces it, and `parity/` checks
it. The behaviour that must not change is the one of [D47](../../docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).
The criteria of [T5.27](../../docs/tickets/T5.27/TICKET.md) are checked as follows:

| Criterion of T5.27 | Checked by |
| --- | --- |
| 1. The checklist has one row for each item of the bootstrap | `TestParityCheck`, in [`check/test_check.py`](check/test_check.py), and the reading of the page in `checklist/` |
| 2. A TKT rule, a command or a script with no row fails and is named | `TestParityCheck`, in [`check/test_check.py`](check/test_check.py) |
| 3. A line with no test fails and names its line | `TestParityCheck`, in [`check/test_check.py`](check/test_check.py) |
| 4. A row's test proves the feature on a sample project, on the three systems | The area folders below, one test file per feature |
| 5. A row dropped on purpose states why and the owner's decision | `TestParityCheck`, in [`check/test_check.py`](check/test_check.py) |
| 6. Any failing row holds the removal and is named | `TestParityHold`, in [`check/test_hold.py`](check/test_hold.py) |
| 7. The check changes no byte of the bootstrap | `TestParityCheck` and `TestParityRepository`, on the real page of [`docs/technical/parity.md`](../../docs/technical/parity.md) |
| 8. The `default` pack reproduces today's flow | The existing tests of the engine, which must pass unchanged |

[`TestParityRepository`](check/test_repository.py) runs the check on the real `docs/technical/parity.md`, and so checks
the repository itself. The area folders hold the tests of the rows, one folder for each area:

| Folder | Features the rows prove |
| --- | --- |
| `plan/` | Opening a ticket, the task graph of a plan, and the approval of the plan |
| `run/` | The waves of a run, the worktree of each task, and the fixes of a hand-off |
| `review/` | The review of a ticket, its done state, and the push after the person's review |
| `start/` | The start rule, the assignee of a ticket, and the groups of issues |
| `progress/` | The progress report, the timing of a ticket, the efficiency report and the throttle of agents (the cap of starts per minute, `TKT-35`, and the hold while a provider is held) |
| `git/` | The branches, the board, the flow of GitFlow, the publication and the release |
| `hook/` | The hooks, the enforcer, the skills and the conventions of the harness |
| `team/` | The workers, their roles, the repair of a team and the screens of a front end |
| `doc/` | The icons of the documents and the README of each folder |

## ⚙️ How it works

### The install scripts against a stand-in release

[`StandInRelease`](packaging/install/stand_in_release.py) is a local HTTP server, on the loopback address, that serves the
GitHub release paths of a folder (`SHA256SUMS`, the archives, `latest/download` and `download/v<version>`) and records every
request it receives. The fixtures of [`conftest.py`](packaging/install/conftest.py) build the release in `tmp_path`:
`release_version` and `release` write a stub archive per platform and its sums, `server` starts the stand-in, and `home`
and `temp` are empty folders. `environment` points `HSCAFFOLD_DOWNLOAD_URL` at the server, sets the home and the temporary
folder, and drops the variables that would change the run. The helpers of [`helpers.py`](packaging/install/helpers.py) run
`install.sh` with `sh` and `install.ps1` with PowerShell, and take a snapshot of the folders to compare before and after a
refusal. The PowerShell suites skip when PowerShell is not installed, and the lint checks skip when `shellcheck` or
`PSScriptAnalyzer` is missing. The frozen archive of the build is read from the folder named by `HSCAFFOLD_FROZEN_ARCHIVE`,
and the install tests need it on Windows, where they skip without it.

### The setup under a pseudo-terminal

`init/` runs the installed `hscaffold` script as a child process, under a real pseudo-terminal:
[`TerminalSession`](init/terminal_session.py) opens the pair with `os.openpty()`, sets its size to 120 by 40, and reads
the output with the control sequences removed. The test waits for a text with `expect`, answers with `send`, kills the
process with `kill` to simulate a stop, and reads its exit code with `wait`. The environment of the child drops `CI`, `GITHUB_ACTIONS`, `NO_COLOR`, `COLUMNS`, `LINES`, `TERM`, `HOME` and
`USERPROFILE`, then sets `NO_COLOR=1`, `COLUMNS=120`, `LINES=40`, `TERM=xterm-256color`, `HOME` and `USERPROFILE` to a
temporary home, and a Git author and committer identity (`End to end`, `e2e@example.com`). `UV_CACHE_DIR` keeps the real
home's uv cache, so `uv` does not download again. The child runs in a new session, so Ctrl+C reaches it as on a keyboard.
[`conftest.py`](init/conftest.py) holds the answers to each prompt of the wizard, and the fixtures (`console_script`,
`home`, `start`, `answer`, `initialise`, `read`, `compare`). The root [`conftest.py`](conftest.py) lists `init` in
`collect_ignore` on Windows, since `fcntl` and `termios` do not exist there: the folder is not even collected.

The suite skips, with a reason, when it cannot run:

- on any system but Linux (macOS included), every test is skipped;
- when `git` or `uv` is not on the `PATH`, each test is skipped, since the generation needs both;
- when no `hscaffold` script is installed beside the Python of the environment, each test is skipped.

### The generation

Each test of `generation/` calls the helpers of [`generation/helpers.py`](generation/helpers.py). They write a `harness.yaml`
in a temporary folder, build the roots and a console that writes to a buffer, run the generation, and then read the files back.

```mermaid
flowchart TD
    test[Test in TestToolchains or TestOutcomes] --> cfg[write_config: harness.yaml in tmp_path]
    cfg --> roots[roots: the project and home folders]
    roots --> gen[generate: SetupGeneration.generate]
    gen --> project[(Generated project in tmp_path)]
    project --> cmd[run_command: the toolchain commands]
    cmd --> need{Executable on the PATH?}
    need -- no --> skip[pytest.skip with its name]
    need -- yes --> assert[Assert the exit code and the files]
    project --> tree[tree: the bytes of every file]
    tree --> same[Compare two generations]
```

1. **Write the configuration.** [`write_config()`](generation/helpers.py) writes `harness.yaml` in the temporary folder, with the
   languages, the AI tools and the modules the test chooses.
2. **Build the roots and the console.** [`roots()`](generation/helpers.py) gives the project and home folders, and
   [`plain_console()`](generation/helpers.py) gives a console without colour, which the plain-output check reads.
3. **Generate.** [`generate()`](generation/helpers.py) runs `SetupGeneration`, as `hscaffold init` will, on the folder.
4. **Run the commands.** [`run_command()`](generation/helpers.py) runs a command in the generated project. It skips the test
   when the executable is missing, and [`console_script()`](generation/helpers.py) finds the `hscaffold` script of the
   environment that runs the tests.
5. **Compare the bytes.** [`tree()`](generation/helpers.py) reads every file of a folder, so that two generations can be
   compared byte for byte, as the determinism check does.

The folders are the temporary ones of pytest, under its own `tmp_path`.

### The replay

Each test of `replay/` runs the `hscaffold` script in a folder of its own, from the `run` fixture of
[`replay/conftest.py`](replay/conftest.py). The runner gives the process a home folder of its own, removes `NO_COLOR`
from the environment, and closes its standard input, so that no question can wait for an answer.

```mermaid
flowchart TD
    test[Test in TestReplayOutcomes or TestReplayRefusals] --> write[write_harness: harness.yaml in the folder]
    write --> run[run: hscaffold init --config harness.yaml, no terminal]
    run --> code{Exit code}
    code -- 0 --> same[tree_of: the bytes of every file]
    code -- 2 --> refused[Refusal: field named, folder unchanged]
    code -- 1 --> project[Folder holds a project: named, folder unchanged]
    same --> compare[Two folders, or a second run, compared]
```

1. **Write the file.** [`write_harness`](replay/conftest.py) writes a valid `harness.yaml` with
   [`HarnessConfigFile`](../../src/hscaffold/core/config/file.py), or the raw data a test gives it, such as an
   invalid value or a token.
2. **Run the script.** [`run`](replay/conftest.py) calls the console script found beside the interpreter, and returns
   its exit code, its standard output and its standard error.
3. **Check the exit code.** Code 0 is a replay that wrote the project, 2 is a refused file, and 1 is a folder that already
   holds a project. A refusal is checked for the field it names and for the absence of any token in its output.
4. **Compare the folders.** [`tree_of`](replay/conftest.py) reads every file of a folder, without its `.git` folder, so
   that two replays, or a replay and its second run, are compared byte for byte.

The temporary folders are the ones of pytest, and the git check of each test skips the test when `git` is not on the `PATH`.

### The interview

Each test of `interview/` builds its record with the `AnswerRecorder` of the interview, writes it to `docs/INTERVIEW.md`
with `InterviewRecordFile`, and then runs one step on the project. The steps are:

```mermaid
flowchart TD
    rec[AnswerRecorder: begin, choose, leave_open] --> file[(docs/INTERVIEW.md)]
    file --> report[hscaffold interview --report: subprocess]
    report --> verdict{Every topic settled?}
    verdict -- no --> fail[Exit code not 0, the pending topic named]
    verdict -- yes --> confirm{Record confirmed?}
    confirm -- no --> notconf[Reported as not confirmed]
    confirm -- yes --> ok[Coverage shown, exit code 0]
    file --> resume[InterviewResume: next_question]
    resume --> next[Next unanswered question, the file unchanged]
    file --> revisit[InterviewRevisit: save]
    revisit --> history[New answer, old one in history, status in review]
    rec --> carry[InterviewAnswers.carry: the keys]
    carry --> keys[(harness.yaml)]
    keys --> wizard[SetupWizard: skips the keys, marks them from the interview]
```

1. **Record the answers.** [`AnswerRecorder`](../../src/hscaffold/module/setup/interview/answer/recorder.py)
   begins the record with the topics of the question source, then chooses, or leaves open, the answers of the test.
2. **Read the report.** The two `--report` tests run the `hscaffold` script with `interview --report`, in the project, and
   read its exit code and its output, which are compared with the rules above.
3. **Resume.** [`InterviewResume`](../../src/hscaffold/module/setup/interview/mode/resume/resume.py) returns the next
   unanswered question of the record, and the test checks that the stray `.INTERVIEW.md.killed.tmp` of a killed run changes
   nothing.
4. **Revisit.** [`InterviewRevisit`](../../src/hscaffold/module/setup/interview/mode/revisit/revisit.py) saves a new answer
   for a confirmed topic, keeps the old one in its history, and sends the record back to review.
5. **Carry the keys.** [`InterviewAnswers`](../../src/hscaffold/module/setup/interview/answer/config/config.py)
   writes the answers that set `harness.yaml` with `carry`, and reads them back with `read`, which records that they came
   from the interview, so that [`SetupWizard`](../../src/hscaffold/module/setup/wizard/wizard.py) does not ask them again.

The temporary folders are the ones of pytest, under its own `tmp_path`, and the interview tests use a home folder beside the project.

### The parity check

`ParityCheck` in [`check/check.py`](check/check.py) compares the items of the bootstrap with the rows of the checklist,
and gives a `CheckVerdict` in [`check/verdict.py`](check/verdict.py). A held verdict names each of its lines.

```mermaid
flowchart LR
    BI[BootstrapInventory] --> PC[ParityCheck]
    PL[ParityChecklist] --> PC
    PC --> CV[CheckVerdict]
    CV -->|no finding| OK[Removal not held]
    CV -->|a finding| HELD[Removal held, each line named]
```

The verdict lists five kinds of finding, in this order: a missing row, a stale row, an untested row, an undecided
dropped row and a failing row.

### The failing rows

A row the engine lacks has the state `failing`. Its test is a strict expected failure (`xfail`, strict), so the suite
stays green while the feature is missing. Once the engine does it, the test reports an unexpected pass, which strict mode
turns into a failure: the suite goes red, and the row must move to `carried` with its mark removed. A `failing` row holds the
removal of the bootstrap, and `TestParityRepository` checks that each one names such a test. A row that is `carried`
must name a test that is not an expected failure.

### The babysit suite

`tests/e2e/board/babysit/` runs `hscaffold board babysit` as a user's schedule does: one new process per run, on a
project with a bare remote, two ticket branches with their approved plans, and a pull request host that is a stand-in.
Each test runs the schedule until nothing moves, then checks the watch files, the ticket's plan and the calls made to the
host (UC-F6-09, BR-F6-09). Nothing reaches GitHub, and no agent runs: the stand-ins answer for them.

```mermaid
sequenceDiagram
    participant T as Test
    participant R as Scheduled run (BoardBabysit)
    participant H as RecordingHost
    participant Q as ScriptedQa
    T->>R: babysit, one process per run
    R->>H: read the open pull requests and their comments
    R->>R: FixPlanGate writes the fix plan, the round waits
    T->>R: the plan approved (approve_plan)
    R->>R: FixBuild, then FixDiffMeasure against the bounds
    R->>Q: the verdict of the built commit
    T->>R: the push approved after review (approve_push)
    R->>H: push under the lease, then one reply per comment
```

- **The gates** (`test_gate.py`). Without an approval nothing is built and nothing is written to the host. One answer
  approves the plans, then the pushes, of several pull requests; answers given one by one apply to their own pull
  request.
- **The push** (`test_push.py`). An approved round pushes one commit holding both fixes and answers each comment once.
  A branch that moved on the host is not overwritten, and a run after a push pushes and answers nothing more. An answer
  that cannot be posted is posted once by a later run.
- **The safety** (`test_safety.py`). A comment that asks to merge and is not simple starts no round and no merge. A
  comment reaches the agents only as quoted data, and the same round makes the same calls whatever the system and the
  folder.
- **The stops** (`test_stop.py`). A project with no QA fleet stops before the push question. A verdict that does not pass
  pushes nothing. A fix past the line bound is dropped, a fix plan that fails its check holds the round with the
  check's message, and a pull request merged or closed during a round drops it and its worktrees.

The stand-ins of `fake/` replace what the round would call outside the project:

| Stand-in | Replaces | Behaviour |
| --- | --- | --- |
| `RecordingHost` (`fake/host.py`) | The Git host | Serves the pull requests and records each reply; its branch can move during a push, and its replies can fail |
| `HostLookup` (`fake/lookup.py`) | The adapter lookup | Gives the stand-in host whatever the configuration names |
| `AgentBuild` (`fake/agent.py`) | The ticket's build | Writes the fix files the way an integrated hand-off leaves them, with no agent run |
| `BarePush` (`fake/push.py`) | The push of a fix | Makes a real commit on the ticket's branch of the bare remote, with no done check, and keeps the real lease |
| `ScriptedQa` (`fake/qa.py`) | The QA fleet | Answers the verdict it is given, and records each ticket it is asked about |

`helpers.py` builds the project (`a_project`, `a_first_pull`, `a_second_pull`), the approved plans (`a_ticket_plan`), the
person's answers (`ScriptedApproval`, `approve_plan`, `approve_push`) and the schedule (`babysit`, `settle`), and
`conftest.py` provides the `run` fixture: one scheduled run, on a new command each time.

## 🕸️ Code graph

![graphify graph of e2e](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the tests of this folder: each node is a
test, a helper or a class, each colour a community of tests that use each other, and a dashed edge a link graphify inferred
rather than read. Its most
connected nodes are `TerminalSession` (18 edges), `TestOutcomes` (12), `TestInterviewFlow` (12), `generate()` (10) and
`TestToolchains` (8).

```bash
python3 .claude/scripts/docs/readmes.py graph --folder tests/e2e
```

## 📁 Structure

```text
e2e/
├── README.md                # This page
├── conftest.py              # Leaves init/ out of the collection on Windows
├── adoption/                # hscaffold adopt --yes on a temporary copy of an existing project
│   ├── sample.py            # AdoptionSample: the Python and TypeScript samples, and the run of hscaffold in them
│   ├── test_python.py       # TestPythonAdoption: the same-bytes backups, the report, the paths and the doctor
│   ├── test_rerun.py        # TestAdoptionRerun: a second run changes no file, and no run without --yes writes
│   └── test_typescript.py   # TestTypeScriptAdoption: the same checks on the TypeScript sample
├── generation/              # The generation of a project, checked end to end
│   ├── helpers.py           # write_config, roots, generate, run_command, require, tree
│   ├── test_outcomes.py     # TestOutcomes: the plain output, the failures, the skips and the determinism
│   └── test_toolchains.py   # TestToolchains: the toolchain commands, doctor, the manifest and the credentials
├── init/                    # hscaffold init under a pseudo-terminal, from the screens to the resume
│   ├── conftest.py          # The starter, the wizard answers and the skip rules
│   ├── terminal_session.py  # TerminalSession: the child process on a pseudo-terminal
│   ├── test_refusals.py     # TestInitRefusals: no at the summary and Ctrl+C
│   ├── test_replay.py       # TestInitReplay: the replay of harness.yaml with --config
│   ├── test_resume.py       # TestInitResume: the killed setup and the finished one
│   └── test_setup.py        # TestInitSetup: the screens in order and the saved harness.yaml
├── benchmark/               # The head-to-head against BMAD and OpenSpec, its harness part (see its README)
│   ├── catalog/             # The catalogue of the head-to-head, read from app.yaml
│   ├── claim/               # ClaimCheck: the lines of the documentation that claim what no result shows
│   └── run/                 # HeadToHead: every contender through the same steps on both samples
├── board/                   # The board's babysitting run (UC-F6-08, UC-F6-09) on a stand-in host
│   └── babysit/             # The gates, the push, the answers and the stops of a fix round
│       ├── conftest.py      # The run fixture, one scheduled process each time
│       ├── helpers.py       # The project, the approved plans, the answers and the schedule
│       ├── fake/           # The stand-ins of the host, the build, the push and the QA fleet
│       │   ├── agent.py     # AgentBuild: writes the fix files as an integrated hand-off does
│       │   ├── host.py      # RecordingHost: the host, whose branch can move and whose replies can fail
│       │   ├── lookup.py    # HostLookup: gives the stand-in host whatever the configuration names
│       │   ├── push.py      # BarePush: a real commit on the bare remote, with no done check
│       │   └── qa.py        # ScriptedQa: a fleet that answers the verdict it is given
│       ├── test_gate.py     # TestGate: the plan and push gates, given together or one by one
│       ├── test_push.py     # TestPush: one commit for both fixes, a moved branch and the answers
│       ├── test_safety.py   # TestSafety: a merge refused, quoted data only and the same calls anywhere
│       └── test_stop.py     # TestStop: no QA fleet, a failed verdict, the bounds and a merged pull request
├── interview/               # The interview flow of F11, checked on its record
│   └── test_flow.py         # TestInterviewFlow: the report, the resume, the revisit and the scripted keys
├── parity/                  # The engine does everything the bootstrap does (T5.27)
│   ├── check/               # ParityCheck and CheckVerdict, and the tests that hold the removal
│   ├── checklist/           # ParityChecklist: the rows of docs/technical/parity.md
│   ├── inventory/           # BootstrapInventory: the items of the bootstrap on disk
│   ├── plan/                # Rows of the planning: opening, graph and approval
│   ├── run/                 # Rows of the runs: waves, worktrees and fixes
│   ├── review/              # Rows of the review, the done state and the push
│   ├── start/               # Rows of the start: rule, assignee and groups
│   ├── progress/            # Rows of the progress: report, timing, throttle and efficiency
│   ├── git/                 # Rows of the git flow: branches, board, publication and release
│   ├── hook/                # Rows of the hooks, skills and conventions
│   ├── team/                # Rows of the team: workers, roles, repair and screens
│   └── doc/                 # Rows of the documents: icons and READMEs
├── packaging/
│   └── install/             # The install scripts install.sh and install.ps1 against a stand-in release
│       ├── conftest.py      # The release, server, home, temp and environment fixtures
│       ├── helpers.py       # The stub archives, the sums, the runners of sh and PowerShell, the snapshot
│       ├── stand_in_release.py # StandInRelease: the local release server that records each request
│       ├── test_lint.py     # TestInstallLint: the shebang, shellcheck, PSScriptAnalyzer and the switch
│       ├── shell/           # The install.sh checks, install and refusal
│       └── powershell/      # The install.ps1 checks, install and refusal
└── replay/                  # The replay of a harness.yaml through the hscaffold script
    ├── conftest.py          # The run, write_harness, harness_data and tree_of fixtures
    ├── test_outcomes.py     # TestReplayOutcomes: the bytes, the toolchain, the plain output and the second run
    └── test_refusals.py     # TestReplayRefusals: the refusals, the token and the project folder
```

## 🚀 Usage

```bash
uv run pytest tests/e2e/adoption -n 2
uv run pytest tests/e2e/init -n 2
uv run pytest tests/e2e/replay -n 2
uv run pytest tests/e2e/generation -n 2
uv run pytest tests/e2e/interview -n 2
uv run pytest tests/e2e/packaging/install -n 2
uv run pytest tests/e2e/benchmark/run -n 2
uv run pytest tests/e2e/benchmark/claim -n 2
uv run pytest tests/e2e/parity -n 2
```

The tests run from the repository root, with the environment of `uv sync`. A test that needs a missing tool is skipped.
The replay tests, and the two interview tests that run the script, need the `hscaffold` script of the environment. The
replay suite skips every test when `git` is not on the `PATH`.

## ✅ Testing

The folder is itself the test suite: its tests are the checks above. CI runs them on each platform, where the toolchains
are installed. Run one file at a time while developing:

```bash
uv run pytest tests/e2e/adoption -n 2
uv run pytest tests/e2e/adoption/test_python.py -n 2
uv run pytest tests/e2e/adoption/test_typescript.py -n 2
uv run pytest tests/e2e/adoption/test_rerun.py -n 2
uv run pytest tests/e2e/init/test_setup.py -n 2
uv run pytest tests/e2e/init/test_refusals.py -n 2
uv run pytest tests/e2e/init/test_resume.py -n 2
uv run pytest tests/e2e/init/test_replay.py -n 2
uv run pytest tests/e2e/replay/test_outcomes.py -n 2
uv run pytest tests/e2e/replay/test_refusals.py -n 2
uv run pytest tests/e2e/generation/test_outcomes.py -n 2
uv run pytest tests/e2e/generation/test_toolchains.py -n 2
uv run pytest tests/e2e/interview -n 2
uv run pytest tests/e2e/packaging/install/shell -n 2
uv run pytest tests/e2e/packaging/install/powershell -n 2
uv run pytest tests/e2e/packaging/install/test_lint.py -n 2
uv run pytest tests/e2e/benchmark/catalog -n 2
uv run pytest tests/e2e/benchmark/claim -n 2
uv run pytest tests/e2e/parity/check -n 2
uv run pytest tests/e2e/parity/checklist -n 2
uv run pytest tests/e2e/parity/inventory -n 2
uv run pytest tests/e2e/parity/plan -n 2
uv run pytest tests/e2e/parity/run -n 2
uv run pytest tests/e2e/parity/review -n 2
uv run pytest tests/e2e/parity/start -n 2
uv run pytest tests/e2e/parity/progress -n 2
uv run pytest tests/e2e/parity/git -n 2
uv run pytest tests/e2e/parity/hook -n 2
uv run pytest tests/e2e/parity/team -n 2
uv run pytest tests/e2e/parity/doc -n 2
```

## 📖 Related documentation

- [The parity checklist of the bootstrap harness](../../docs/technical/parity.md), with [REQ-T06-19](../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md) and [D34](../../docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md).
- [F1, the project setup](../../docs/specs/02-functional/f01-project-setup/README.md), with [UC-F1-07, the generation](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md).
- [F11, the requirements interview](../../docs/specs/02-functional/f11-requirements-interview/README.md), with its
  [business rules](../../docs/specs/02-functional/f11-requirements-interview/business-rules/) and
  [use cases](../../docs/specs/02-functional/f11-requirements-interview/use-cases/).
- [UC-F1-08, the replay of a setup from `harness.yaml`](../../docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md),
  [FL-F1-02, the replay in CI](../../docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md) and
  [reliability and repeatability](../../docs/specs/05-non-functional/reliability-and-repeatability.md#measure).
- [The setup module](../../src/hscaffold/module/setup/README.md), which holds the generation and the interview the tests run.
- [T2.07, the generation with progress bars](../../docs/tickets/T2.07/TICKET.md), [T2.08, the replay](../../docs/tickets/T2.08/TICKET.md) and [T2.12, the interview flow](../../docs/tickets/T2.12/TICKET.md).

<p align="center"><sub>Part of <a href="../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
