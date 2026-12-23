**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📏 BR-F1-03 A replay asks no question](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md#statement)
- [📝 UC-F1-08 Replay a setup from `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow)
- [📝 UC-F1-07 Generate the skeleton and the harness](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md)
- [🔀 FL-F1-02 Replay a setup in CI](../../specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md)
- [📜 D39](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice)
- [error flows of UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows)
- [errors of FL-F1-02](../../specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md#errors)
- [non-functional notes of UC-F1-08](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#non-functional-notes)
- [📝 UC-F1-08 Replay a setup from `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md)
- [📝 UC-F1-06 Confirm the summary and save `harness.yaml`](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md)
- [📝 UC-F1-09 Resume an interrupted setup](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)
- [📏 BR-F1-03 A replay asks no question](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)
- [📏 BR-F1-01 Nothing is written before the summary is confirmed](../../specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md)
- [📏 BR-F1-04 `init` refuses a folder that holds a project](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)
- [📏 BR-F1-05 Each step can run again and skips what is done](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
- [📏 BR-F1-06 No credential is ever written to `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md)
- [🗃️ E-F1-01 Harness configuration (`harness.yaml`)](../../specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md)
- [🗃️ E-F1-02 Setup step](../../specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md)
- [📌 REQ-T01-02 `harness.yaml` validated with clear errors](../../specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [📌 REQ-T01-04 Logs on stderr, a stable stdout for scripts](../../specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md)
- [📌 REQ-T09-02 Non-interactive mode asks nothing](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md)
- [📌 REQ-T09-03 Plain output without a TTY or with `NO_COLOR`](../../specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md)
- [📜 D39 The toolchain of each language pack is chosen in the wizard](../../specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md)
- [🔌 I-T01-02 `harness.yaml` schema](../../specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T2.08 is planned as 18 tasks in 7 waves. It adds `hscaffold init --config harness.yaml`, a replay of a saved setup that asks no question, on top of the wizard (T2.05), the summary (T2.06), the generation (T2.07) and the setup state (T2.09). Those four must merge first: the plan pins the interfaces their approved plans give.

Wave 1 has 8 test-writer tasks (K01-K08). Each writes the tests of one class:
- CredentialScan;
- RegistryCheck;
- UnattendedSummary;
- the replay errors;
- SetupReplay;
- SetupLaunch;
- the `--config` option of the init command;
- an end-to-end suite in `tests/e2e/replays/` for acceptance criteria 1 to 7.

The implementers then build the code bottom up, each class in its own entity folder of `src/hscaffold/modules/setup/`. The folder names clash with none that T2.05 to T2.09 plan.
- `replays/exceptions/`: SESetupReplayError and its subclasses, all with exit code 2.
- `credential_scans/`: refuses any value of harness.yaml that looks like a token, naming the field and never printing the value.
- `registry_checks/`: checks every language and AI tool against the registry, naming the field and the value. Each language's toolchain is then checked against what its pack declares (D39).
- `unattended_summaries/`: prints the S-F1-03 summary without its question, and refuses with exit 2 a summary that has a clash.
- `replays/replay.py`: SetupReplay runs the UC-F1-08 order (load, credentials, registry, folder, summary), then calls T2.07's SetupGeneration.
- `launches/`: SetupLaunch picks the wizard or the replay, so the command holds no branch.

Last, InitCommand in `src/hscaffold/commands/init/init.py` gains the `--config` option and calls SetupLaunch. No file is added to `commands/`, which already holds five.

Three doc-writer tasks then update the READMEs and `.graphify/` folders of `src/hscaffold/modules/setup`, `src/hscaffold/commands` and `tests/e2e`. No task touches `pyproject.toml` or `uv.lock` (held by T2.02), a container README, a pack file or a specification.

The prompt relayed no user request. Nothing in the plan was changed for one (TKT-19).

## 🧐 Assumptions

- PROGRESS.md and tests-evidences/ already existed and were kept; only TICKET.md was missing and was written.
- The summary of T2.06 and the generation of T2.07 are not committed yet, so the replay calls them through the interfaces those tickets deliver and starts after both merge.
- --dry-run, saving a copy of a file that is not the folder's own harness.yaml, and refusing answer options next to --config are Proposed in UC-F1-08 and not in the roadmap row, so they are left out.
- Exit codes 1 and 2 are taken from UC-F1-08; resume of an interrupted setup (alternative flow 4a) belongs to T2.09.
- Byte-for-byte equality on Windows, macOS and Linux is judged by CI, not by this ticket.
- No screen is linked: S-F1-03, S-F1-04 and S-F1-05 are terminal screens whose file names do not match the screen page pattern, as in T2.07.
- I-T01-01 and I-T01-02 are linked without a heading anchor, since their headings were not read.
- T2.08 runs after T2.05, T2.06, T2.07 and T2.09 merge. They share src/hscaffold/modules/setup/ and src/hscaffold/commands/init/ with it, and none is committed yet (planner facts). The plan pins their interfaces from their approved PLAN.md files: FolderCheck, TokenCheck, SetupWizard and InitCommand (T2.05); SummaryBuilder, SummaryScreen, LanguageConfig and HarnessConfig.check_toolchains (T2.06); PackSet and SetupGeneration (T2.07). A worker that finds one missing or different reports blocked_by (TKT-19).
- Step 6 of UC-F1-08, saving a copy of a file that is not the folder's own harness.yaml, is Proposed and left out by TICKET.md. T2.07's SetupGeneration loads <folder>/harness.yaml. So `--config` must name the project folder's own harness.yaml: any other path is refused with exit code 2 (SESetupReplayConfigElsewhereError) before anything is written.
- Criterion 7, UC-F1-08 criterion 6 and REQ-T01-03 want a second run to end without an error. BR-F1-04's table gives exit code 1 for a finished setup. With --config, the replay reads FolderCheck's SESetupFolderAlreadySetUpError as 'already set up from this file': it prints that and the `hscaffold upgrade` hint, writes nothing and exits 0. The wizard keeps exit code 1. The reviewer checks this reading.
- UC-F1-08 error flow 2 (Proposed) gives exit code 2 for a file that is missing, unreadable or not YAML. HarnessConfigFile's errors exit with 1, so the replay raises them again as SESetupReplayFileError (exit code 2), keeping their cause, path and line. src/hscaffold/config/ is not changed.
- The registry check covers each language (and the toolchain its entry names, D39) and each AI coding tool. The Git host and the project-management tool are already limited to their enum values at validation, and their adapters come in P4: T2.07's generation skips their steps with 'adapter not available yet'. Modules are fixed keys of the model. So these three are not looked up in the registry.
- BR-F1-06 is checked twice:
  - HarnessSection already refuses a key that names a credential;
  - the replay also refuses any value that T2.05's TokenCheck takes for a token.
  It names the field and never the value, in messages or logs.
- A clash in the summary could only be settled by a question (S-F1-03's edit). The replay cannot ask one, so it refuses with exit code 2 (UC-F1-08: 'The tool would have to ask'). The summary of the replay has no skipped item and no warning; the done screen of T2.07 lists the skipped steps.
- The resume of an interrupted setup (UC-F1-08 alternative flow 4a) is left to T2.09, as TICKET.md says. T2.09's plan expects the init command of T2.05 or T2.08 to call SetupResume.resume(). This plan does not wire it, so a folder holding .hscaffold/setup.json is refused by FolderCheck until that call is wired. This gap is left for the reviewer and the person.
- The entry methods are named replay() and launch(), never run(). The runnable-lifecycle convention requires a class with run to subclass Runnable, and a runnable is built only in factories/.
- Unit tests mirror their sources in tests/setup/<entity>/, as AGENT.md's Tests section and T2.05 to T2.09 do. The acceptance tests are in tests/e2e/replays/, the area TICKET.md names. Shared test code goes in conftest.py fixtures or in a helper class in its own file, not in module-level helper functions.
- --dry-run and the refusal of answer options next to --config are Proposed and left out, as TICKET.md says. Byte-for-byte equality on Windows and macOS is judged by CI.
- No task touches pyproject.toml or uv.lock (held by T2.02), a pack file, src/hscaffold/config/, src/hscaffold/models/ or a container README (src/hscaffold/README.md, src/hscaffold/modules/README.md), which ticket_tree.py integrate redraws. src/hscaffold/commands/ is at 5 of 5 files, so the only command file changed is T2.05's commands/init/init.py.
- No relayed user request reached this planner. Nothing in the plan was changed for one (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09) | 1 of 1 |
| 3 | [K10](#k10), [K11](#k11), [K12](#k12) | 3 of 3 |
| 4 | [K13](#k13) | 1 of 1 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K15](#k15), [K16](#k16) | 2 of 2 |
| 7 | [K17](#k17), [K18](#k18) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of CredentialScan: a value of harness.yaml that looks like a token is refused, its field named, its value never shown | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K02](#k02) Tests of RegistryCheck: every language and AI tool of harness.yaml installed, every toolchain declared | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K03](#k03) Tests of UnattendedSummary: the S-F1-03 summary printed without its question, a clash refused | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K04](#k04) Tests of the replay errors: one family, exit code 2, sorted exports | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests of SetupReplay: load, credentials, registry, folder, summary without question, generation | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests of SetupLaunch: the wizard without --config, the replay with it | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the --config option of hscaffold init, run as a child process | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) End-to-end tests of the replay: acceptance criteria 1 to 7 through the console script | 🧪 test-writer | none | [K15](#k15) |
| 2 | [K09](#k09) Build the replay errors package | 🐍 implementer | [K04](#k04) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) |
| 3 | [K10](#k10) Build CredentialScan | 🐍 implementer | [K01](#k01), [K09](#k09) | [K13](#k13) |
| 3 | [K11](#k11) Build RegistryCheck | 🐍 implementer | [K02](#k02), [K09](#k09) | [K13](#k13) |
| 3 | [K12](#k12) Build UnattendedSummary | 🐍 implementer | [K03](#k03), [K09](#k09) | [K13](#k13) |
| 4 | [K13](#k13) Build SetupReplay, the replay of UC-F1-08 | 🐍 implementer | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14) |
| 5 | [K14](#k14) Build SetupLaunch, the wizard or the replay | 🐍 implementer | [K06](#k06), [K13](#k13) | [K15](#k15), [K16](#k16) |
| 6 | [K15](#k15) Add the --config option to hscaffold init | 🐍 implementer | [K07](#k07), [K08](#k08), [K14](#k14) | [K17](#k17), [K18](#k18) |
| 6 | [K16](#k16) README and graph of modules/setup: the replay | 📝 doc-writer | [K14](#k14) | none |
| 7 | [K17](#k17) README and graph of commands: the --config option of init | 📝 doc-writer | [K15](#k15) | none |
| 7 | [K18](#k18) README and graph of tests/e2e: the replay suite | 📝 doc-writer | [K15](#k15) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of CredentialScan: a value of harness.yaml that looks like a token is refused, its field named, its value never shown"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of RegistryCheck: every language and AI tool of harness.yaml installed, every toolchain declared"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of UnattendedSummary: the S-F1-03 summary printed without its question, a clash refused"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the replay errors: one family, exit code 2, sorted exports"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of SetupReplay: load, credentials, registry, folder, summary without question, generation"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of SetupLaunch: the wizard without --config, the replay with it"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the --config option of hscaffold init, run as a child process"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>End-to-end tests of the replay: acceptance criteria 1 to 7 through the console script"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Build the replay errors package"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Build CredentialScan"]:::implementer
    K11["K11 · 🐍 implementer<br/>Build RegistryCheck"]:::implementer
    K12["K12 · 🐍 implementer<br/>Build UnattendedSummary"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Build SetupReplay, the replay of UC-F1-08"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Build SetupLaunch, the wizard or the replay"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 🐍 implementer<br/>Add the --config option to hscaffold init"]:::implementer
    K16["K16 · 📝 doc-writer<br/>README and graph of modules/setup: the replay"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>README and graph of commands: the --config option of init"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>README and graph of tests/e2e: the replay suite"]:::doc_writer
  end
  K04 --> K09
  K01 --> K10
  K09 --> K10
  K02 --> K11
  K09 --> K11
  K03 --> K12
  K09 --> K12
  K05 --> K13
  K09 --> K13
  K10 --> K13
  K11 --> K13
  K12 --> K13
  K06 --> K14
  K13 --> K14
  K07 --> K15
  K08 --> K15
  K14 --> K15
  K14 --> K16
  K15 --> K17
  K15 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of CredentialScan: a value of harness.yaml that looks like a token is refused, its field named, its value never shown

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/setup/credential_scans/test_credential_scan.py`

**Done when:** `uv run ruff check tests/setup/credential_scans` and `uv run ruff format --check tests/setup/credential_scans` pass. `uv run pytest --collect-only -q tests/setup/credential_scans/test_credential_scan.py` fails only on the import of hscaffold.modules.setup.credential_scans or hscaffold.modules.setup.replays, which are not written yet.

**Brief:**

Write the tests of CredentialScan before the code exists. CredentialScan is the replay's check that no value of harness.yaml holds a credential. Specified by:
- [📏 BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);
- the error flow 'A field would hold a secret' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);
- [🗃️ E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md);
- acceptance criterion 5 of docs/tickets/T2.08/TICKET.md.

File: tests/setup/credential_scans/test_credential_scan.py, with one TestCredentialScan class. Build each HarnessConfig with hscaffold.config.harness_config_file.HarnessConfigFile().validate(data). Read src/hscaffold/models/config/ for the keys. The free-text fields project.description, git.main_branch and project-management.project accept any one-line string. Use the real TokenCheck. Cover:
- A valid config with no token-like value: find_credential returns None and scan_config returns None.
- Parametrised token values put in project.description: 'ghp_' followed by 36 letters, 'glpat-' followed by 20 letters and digits, and a 40-character word mixing letters and digits. find_credential returns 'project.description'. scan_config raises SESetupReplayCredentialError: its str holds 'project.description' and never the value, and its exit_code is ExitCode.USAGE.
- A token in project-management.project gives the dotted path 'project-management.project', the alias form.
- With caplog at DEBUG, the token value appears in no log record.
- An address such as 'https://acme.atlassian.net' and a short key such as 'ACME' are not taken for tokens.

Follow AGENT.md, section Tests:
- no __init__.py;
- no mocks;
- test names as sentences;
- pytest.raises with the specific exception;
- pytest.mark.parametrize for the cases of one behaviour.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.credential_scans.credential_scan (new entity folder src/hscaffold/modules/setup/credential_scans/ with an empty __init__.py): class CredentialScan.
- __init__(self, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None. Attributes: tokens, which is TokenCheck() built with no logger when None, and logger.
- find_credential(self, config: HarnessConfig) -> Optional[str]: walks config.model_dump(mode='json', by_alias=True, exclude_none=True) depth first, keys in their order. It returns the dotted path of the first string value for which tokens.looks_like_token(value) is True: 'key.sub' for a mapping key and 'key[i]' for a list item, the way HarnessConfigFile._find_credential names paths. It returns None when no value looks like a token, and never logs a value.
- scan_config(self, config: HarnessConfig) -> None: when find_credential returns a path, it raises SESetupReplayCredentialError with cause f'Invalid {path}: harness.yaml never holds a credential.' and action 'Remove the value and keep the credential in the keyring or in an environment variable.' The refusal is logged at ERROR with the path only. The value is never in the cause, the action or a log. Otherwise it returns None. It writes nothing.
It builds on:
- TokenCheck from hscaffold.modules.setup.tokens.token_check (T2.05): looks_like_token(value: str) -> bool, True for a stripped value starting with ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xoxb-, xoxp- or ATATT, or one word of 32 characters or more holding both letters and digits; False for an address holding '://', an empty value or a short key such as 'ACME'.
- HarnessConfig from hscaffold.models.config.harness_config.harness_config.
- SESetupReplayCredentialError from hscaffold.modules.setup.replays.exceptions: a subclass of SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE and the constructor (cause: str, action: str).
- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).

### <a id="k02"></a>K02: Tests of RegistryCheck: every language and AI tool of harness.yaml installed, every toolchain declared

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/setup/registry_checks/test_registry_check.py`
- `tests/setup/registry_checks/stand_in_scanner.py`

**Done when:** `uv run ruff check tests/setup/registry_checks` and `uv run ruff format --check tests/setup/registry_checks` pass. `uv run pytest --collect-only -q tests/setup/registry_checks/test_registry_check.py` fails only on the import of hscaffold.modules.setup.registry_checks or hscaffold.modules.setup.replays, which are not written yet.

**Brief:**

Write the tests of RegistryCheck before the code exists. RegistryCheck is step 3 of the replay: each name harness.yaml uses must be in the registry. Specified by:
- main flow step 3 and the error flow '3. A name is not in the registry' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);
- check_registry of [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md);
- [📜 D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) (a toolchain must be one its pack declares);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- acceptance criterion 4 of docs/tickets/T2.08/TICKET.md.

Files:
- tests/setup/registry_checks/stand_in_scanner.py holds one class, StandInScanner, a real subclass of hscaffold.registry.entry_point.EntryPointScanner. Its constructor takes the RegistryKind values to hide. Its scan(kind) returns [] for a hidden kind and the real scanner's entries otherwise. Read src/hscaffold/registry/entry_point.py for the signature.
- tests/setup/registry_checks/test_registry_check.py holds one TestRegistryCheck class. Build each HarnessConfig with HarnessConfigFile().validate(data); read src/hscaffold/models/config/ for the keys. Use the real Registry(), which holds the python pack of T2.02, the typescript pack of T2.03 and the AI coding tool adapters.

Cover:
- python as a bare id with claude-code: check_names returns a mapping whose 'python' entry starts with the default toolchain, and tmp_path is unchanged.
- {id: python, toolchain: poetry} passes. {id: python, toolchain: maven} raises SELanguageConfigUnknownToolchain.
- languages ['cobol'] raises SESetupReplayUnknownNameError:
  - its cause holds 'languages' and "'cobol'";
  - its exit_code is ExitCode.USAGE;
  - its __cause__ is an SERegistryUnknownNameError.
- Registry(scanner=StandInScanner({RegistryKind.AI_TOOL})) with an AI tool listed raises SESetupReplayUnknownNameError naming 'ai-tools' and the tool id.
- Registry(scanner=StandInScanner({RegistryKind.GIT_HOST, RegistryKind.PM_TOOL})) still passes for git host github and project-management tool jira: those kinds are not looked up.

Follow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception, parametrize.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.registry_checks.registry_check (new entity folder src/hscaffold/modules/setup/registry_checks/ with an empty __init__.py): class RegistryCheck.
- ClassVars: LANGUAGES_FIELD: str = 'languages'; AI_TOOLS_FIELD: str = 'ai-tools'.
- __init__(self, registry: Optional[Registry] = None, packs: Optional[PackSet] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - registry: Registry() when None;
  - packs: PackSet(self.registry) when None;
  - builder: SummaryBuilder() when None;
  - logger.
  Nothing is built with a logger.
- check_names(self, config: HarnessConfig) -> Dict[str, List[str]], in this order, reading and writing no file:
  1. For each (pack_id, _) of packs.entries(config): registry.check(RegistryKind.LANGUAGE_PACK, pack_id).
  2. For each tool of config.ai_tools: registry.check(RegistryKind.AI_TOOL, tool.id.value).
  3. An SERegistryUnknownNameError of step 1 or 2 is logged at ERROR and raised again from the error as SESetupReplayUnknownNameError(f'Invalid {field}: {name!r}. ' + error.cause, error.action), field being LANGUAGES_FIELD or AI_TOOLS_FIELD. The cause, one sentence per source line, names the field, the value and the installed names.
  4. toolchains = builder.toolchains(packs.packs(config)), then config.check_toolchains(toolchains). SELanguageConfigUnknownToolchain (an SEInvalidModelException with EXIT_CODE ExitCode.USAGE, naming the pack and its toolchains) is logged at ERROR and raised again unchanged.
  5. It returns toolchains: each pack id mapped to its declared toolchains, the default first.
- config.git.host, config.project_management.tool and config.modules are not looked up in the registry.
It builds on:
- Registry from hscaffold.registry.registry: Registry(contracts=None, scanner=None, verifier=None), and check(kind, name) -> str, which raises SERegistryUnknownNameError of hscaffold.registry.exceptions (EXIT_CODE ExitCode.USAGE) for a name no package installs.
- RegistryKind from hscaffold.models.registry.enums: LANGUAGE_PACK 'language-pack', GIT_HOST 'git-host', PM_TOOL 'pm-tool', AI_TOOL 'ai-tool'.
- EntryPointScanner from hscaffold.registry.entry_point: scan(kind) -> List[RegistryEntry].
- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry), entries(config) -> List[Tuple[str, Optional[str]]], packs(config) -> List[LanguagePack].
- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]].
- HarnessConfig from hscaffold.models.config.harness_config.harness_config (T2.06): languages entries with id and toolchain, and check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None.
- SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions.
- SESetupReplayUnknownNameError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).
- ExitCode from hscaffold.exceptions.enums.

### <a id="k03"></a>K03: Tests of UnattendedSummary: the S-F1-03 summary printed without its question, a clash refused

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/setup/unattended_summaries/test_unattended_summary.py`
- `tests/setup/unattended_summaries/clashing_summary.py`

**Done when:** `uv run ruff check tests/setup/unattended_summaries` and `uv run ruff format --check tests/setup/unattended_summaries` pass. `uv run pytest --collect-only -q tests/setup/unattended_summaries/test_unattended_summary.py` fails only on the import of hscaffold.modules.setup.unattended_summaries or hscaffold.modules.setup.replays, which are not written yet.

**Brief:**

Write the tests of UnattendedSummary before the code exists. It is step 5 of the replay: the summary of UC-F1-06, printed without asking to confirm, because the file is the confirmation. Specified by:
- main flow step 5 and the error flow 'The tool would have to ask' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) (the summary);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- [📏 BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md);
- [📌 REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md).

Files:
- tests/setup/unattended_summaries/clashing_summary.py holds one class, ClashingSummary(UnattendedSummary). Its groups(config) returns two SummaryFileGroup that both claim 'README.md': kind skeleton, sources 'python' and 'typescript', step languages. Read hscaffold.models.setup.summaries for the models.
- tests/setup/unattended_summaries/test_unattended_summary.py holds one TestUnattendedSummary class.

Use a plain console: TerminalConsole(probe=ModeProbe(environment={'NO_COLOR': '1'}, stdout=io.StringIO(), stdin=io.StringIO(''))). Build the HarnessConfig with HarnessConfigFile().validate(data) for python and claude-code at the project scope. Use the real PackSet, Toolset, SummaryBuilder and SummaryScreen. Cover:
- display_summary returns a SetupSummary with file_count > 0.
- The output holds 'Summary', the project name, 'Will write', a group line for python and one for claude-code, and no '\x1b'.
- The output holds neither SummaryConfirmation.QUESTION ('Write these files?') nor any other question, and nothing was read from stdin (its position is still 0).
- tmp_path is unchanged after the call.
- groups lists the pack group first, then the AI tool groups.
- {id: python, toolchain: poetry} gives the poetry skeleton's paths in the python group: compare with PythonPack().toolchain_skeleton(config, ['.'], 'poetry').
- ClashingSummary(console).display_summary(...) raises SESetupReplayClashError, whose cause names 'README.md', 'python' and 'typescript'. Its exit_code is ExitCode.USAGE and nothing is written.

Follow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.unattended_summaries.unattended_summary (new entity folder src/hscaffold/modules/setup/unattended_summaries/ with an empty __init__.py): class UnattendedSummary, the S-F1-03 summary printed without its question.
- __init__(self, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, screen: Optional[SummaryScreen] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - console: TerminalConsole() when None;
  - packs: PackSet() when None;
  - toolset: Toolset() when None;
  - builder: SummaryBuilder() when None;
  - screen: SummaryScreen(self.console) when None;
  - logger.
  Nothing is built with a logger.
- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
  - first, builder.pack_group(pack, config, packs.folders(config, pack)) for each pack of packs.packs(config), in order;
  - then, for each scope of toolset.scopes(config, None), builder.ai_tool_group(adapter, tool, config) for each pair of zip(toolset.adapters(config, scope, None), [tool for tool in config.ai_tools if tool.scope == scope]).
- display_summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:
  1. summary = builder.build(config, folder, groups(config)), with no skipped item and no warning.
  2. screen.display(summary).
  3. When summary.is_clashing, with clash = summary.clashes[0], it raises SESetupReplayClashError, logged at ERROR. Its cause is f'{clash.path} is written by both ' + ' and '.join(clash.sources) + '.', and its action is 'Change harness.yaml so that one source writes it, then run `hscaffold init --config harness.yaml` again.'
  4. It returns summary.
  It never reads from the console, never asks a question (no 'Write these files?' line) and writes no file.
It builds on:
- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.
- SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (T2.06): SummaryScreen(console).display(summary) prints, in order, the header 'Summary', the answers table, 'Will write &lt;n> files in &lt;m> folders', one line per group, then the clashes.
- SetupSummary from hscaffold.models.setup.summaries.summary: file_count, is_clashing, and clashes with path, sources and steps.
- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.
- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): packs(config) -> List[LanguagePack], folders(config, pack) -> List[str].
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); scopes(config, chosen) -> List[AiToolScope]; adapters(config, scope, chosen) -> List[AiToolAdapter].
- TerminalConsole from hscaffold.terminal.consoles.console.
- ModeProbe from hscaffold.terminal.modes.mode.
- HarnessConfig from hscaffold.models.config.harness_config.harness_config.
- SESetupReplayClashError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).
- ExitCode from hscaffold.exceptions.enums.

### <a id="k04"></a>K04: Tests of the replay errors: one family, exit code 2, sorted exports

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/setup/replays/exceptions/test_replay_errors.py`

**Done when:** `uv run ruff check tests/setup/replays/exceptions` and `uv run ruff format --check tests/setup/replays/exceptions` pass. `uv run pytest --collect-only -q tests/setup/replays/exceptions/test_replay_errors.py` fails only on the import of hscaffold.modules.setup.replays, which is not written yet.

**Brief:**

Write the tests of the replay's error family before the code exists. Every refusal of a replay ends with exit code 2 and names what is at fault. Specified by:
- the error flows of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);
- the errors of [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md#errors);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- the exit codes of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

File: tests/setup/replays/exceptions/test_replay_errors.py, with one TestReplayErrors class. Cover:
- SESetupReplayError subclasses hscaffold.exceptions.SEError and has EXIT_CODE ExitCode.USAGE.
- Parametrised over the five subclasses, each:
  - is a direct subclass of SESetupReplayError;
  - has exit_code ExitCode.USAGE;
  - keeps its cause and its action;
  - gives a message of the cause, a line break and the action.
- hscaffold.modules.setup.replays.exceptions.__all__ is sorted and lists the six classes.

Follow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, parametrize.

Interface (the tests and the code meet on it): Package hscaffold.modules.setup.replays.exceptions: a new folder src/hscaffold/modules/setup/replays/exceptions/, and src/hscaffold/modules/setup/replays/__init__.py is empty. Its __init__.py re-exports every class of the grouped file replay_errors.py, in a sorted __all__. Every class takes (cause: str, action: str) from hscaffold.exceptions.SEException and has a one-line docstring 'Raised when ...'.
- class SESetupReplayError(hscaffold.exceptions.SEError), first in the file: the base of every refusal of a replay. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), from hscaffold.exceptions.enums.
- Then, sorted by name, each a direct subclass of SESetupReplayError that inherits EXIT_CODE ExitCode.USAGE:
  - SESetupReplayClashError: two sources of the summary write the same path, which only a question could settle.
  - SESetupReplayConfigElsewhereError: --config names a file that is not the project folder's own harness.yaml.
  - SESetupReplayCredentialError: a value of harness.yaml looks like a credential.
  - SESetupReplayFileError: the file given to --config is missing, unreadable or not YAML.
  - SESetupReplayUnknownNameError: a name of harness.yaml is not installed in the registry.
- SEException gives cause, action, exit_code (its class's EXIT_CODE) and message (the cause, a line break and the action).

### <a id="k05"></a>K05: Tests of SetupReplay: load, credentials, registry, folder, summary without question, generation

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/setup/replays/conftest.py`
- `tests/setup/replays/test_replay.py`

**Done when:** `uv run ruff check tests/setup/replays/conftest.py tests/setup/replays/test_replay.py` and `uv run ruff format --check tests/setup/replays/conftest.py tests/setup/replays/test_replay.py` pass. `uv run pytest --collect-only -q tests/setup/replays/test_replay.py` fails only on the import of hscaffold.modules.setup.replays, which is not written yet.

**Brief:**

Write the tests of SetupReplay before the code exists. SetupReplay is the replay of a saved setup behind `hscaffold init --config harness.yaml`. Specified by:
- [📝 UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md): main flow, error flows, non-functional notes;
- [🔀 FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) and [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);
- [📌 REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md);
- [🗃️ E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) and [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

Files:
- tests/setup/replays/conftest.py holds the fixtures:
  - a project folder and a home folder in tmp_path;
  - a plain console: TerminalConsole(probe=ModeProbe(environment={'NO_COLOR': '1'}, stdout=io.StringIO(), stdin=io.StringIO(''), non_interactive=True));
  - a function that writes harness.yaml text into the project folder. The valid file names a project, python, git host github, project-management tool none, claude-code at the project scope and the default modules. Read src/hscaffold/models/config/ and I-T01-02 for the keys.
- tests/setup/replays/test_replay.py holds one TestSetupReplay class. Build SetupReplay(project, project / 'harness.yaml', home=home, console=console, engine_version='0.1.0').

Cover:
- Success (skip when git is not on PATH):
  - replay returns ExitCode.SUCCESS;
  - the plain output shows the summary ('Summary', 'Will write') before 'Generating', and ends with 'Setup finished';
  - it holds no '\x1b' and no 'Write these files?';
  - the folder holds CLAUDE.md and .hscaffold/manifest.json.
- Run twice: the second replay returns ExitCode.SUCCESS and prints SetupReplay.ALREADY_SET_UP with the path, and every file keeps its bytes and its modification time.
- A config_path in another folder raises SESetupReplayConfigElsewhereError, and both folders are unchanged.
- A missing harness.yaml raises SESetupReplayFileError naming the path, with exit_code ExitCode.USAGE. Text that is not YAML raises it naming the line.
- Exit code 2, folder unchanged, nothing generated:
  - parametrised unknown key, invalid value (git host 'svn') and missing 'languages' each raise an SEInvalidHarnessConfigException subclass naming the field;
  - languages ['cobol'] raises SESetupReplayUnknownNameError naming 'languages' and 'cobol'.
- A token, 'ghp_' followed by 36 letters:
  - in project.description it raises SESetupReplayCredentialError naming 'project.description';
  - under a key git.token it raises SEHarnessConfigCredential naming 'git.token';
  - in both cases the token is in neither the exception's str, the console output nor caplog.
- A folder holding pyproject.toml and harness.yaml raises SESetupFolderHoldsProjectError naming the folder, with exit_code ExitCode.FAILURE, and the folder is unchanged.

Follow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception, parametrize.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.replays.replay (entity folder src/hscaffold/modules/setup/replays/, beside its exceptions/ package): class SetupReplay, the replay of UC-F1-08 behind `hscaffold init --config <file>`.
- ClassVars:
  - CONFIG_FILE: str = 'harness.yaml';
  - ALREADY_SET_UP: str = 'Already set up from {path}: nothing to do.';
  - UPGRADE_HINT: str = 'Use `hscaffold upgrade` to change it.'
- __init__(self, folder: Path, config_path: Path, home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - folder: folder.resolve();
  - config_path: config_path.resolve(), so that a relative path is read from the working folder;
  - roots: ScopeRoots(project=self.folder, home=home if home else Path.home());
  - registry: Registry() when None;
  - console: TerminalConsole() when None;
  - engine_version: kept as given, and None lets SetupGeneration read the installed version;
  - config_file: HarnessConfigFile();
  - credentials: CredentialScan();
  - names: RegistryCheck(self.registry);
  - folder_check: FolderCheck();
  - summary: UnattendedSummary(self.console, PackSet(self.registry), Toolset(self.registry));
  - logger.
  Nothing is built with a logger.
- load_config(self) -> HarnessConfig:
  1. When config_path is not (folder / CONFIG_FILE).resolve(), it raises SESetupReplayConfigElsewhereError naming config_path and folder / CONFIG_FILE. Its action says to copy the file to that path, or to run the command from the file's folder.
  2. It returns config_file.load(config_path):
     - an SEHarnessFileError (SEHarnessFileMissing, SEHarnessFileUnreadable or SEHarnessFileUnparsable of hscaffold.config.exceptions) is raised again from the error as SESetupReplayFileError(error.cause, error.action), so the path and the line stay named and the exit code is 2;
     - an SEInvalidHarnessConfigException passes unchanged: an unknown key, an invalid value, a missing key or a credential key, each with EXIT_CODE ExitCode.USAGE and a cause naming the field.
  Each refusal is logged at ERROR, with paths and type names only.
- replay(self) -> ExitCode, in the order of UC-F1-08. It asks no question at any point, whether a terminal is attached or not:
  1. config = load_config().
  2. credentials.scan_config(config).
  3. names.check_names(config).
  4. folder_check.check(folder):
     - SESetupFolderAlreadySetUpError (a finished setup) is caught. It calls console.line(LineKind.INFORMATION, ALREADY_SET_UP.format(path=config_path)) and console.line(LineKind.NEXT_STEP, UPGRADE_HINT), then returns ExitCode.SUCCESS with no file written;
     - SESetupFolderHoldsProjectError (EXIT_CODE ExitCode.FAILURE, naming the folder) passes unchanged.
  5. summary.display_summary(config, folder) prints the summary without its question. SESetupReplayClashError passes.
  6. It returns SetupGeneration(roots, engine_version=engine_version, packs=PackSet(registry), toolset=Toolset(registry), console=console).run(): the generation of UC-F1-07, with its progress and its done screen, giving ExitCode.SUCCESS or ExitCode.FAILURE.
  Every refusal of steps 1 to 5 is raised before any file is written. Each SEException carries its EXIT_CODE to ErrorReport.guard.
It builds on:
- CredentialScan from hscaffold.modules.setup.credential_scans.credential_scan: scan_config(config) -> None, raising SESetupReplayCredentialError.
- RegistryCheck from hscaffold.modules.setup.registry_checks.registry_check: RegistryCheck(registry); check_names(config) -> Dict[str, List[str]], raising SESetupReplayUnknownNameError or SELanguageConfigUnknownToolchain.
- UnattendedSummary from hscaffold.modules.setup.unattended_summaries.unattended_summary: UnattendedSummary(console, packs, toolset); display_summary(config, folder) -> SetupSummary, raising SESetupReplayClashError.
- The errors of hscaffold.modules.setup.replays.exceptions: SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE, and its subclasses SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayFileError and SESetupReplayUnknownNameError.
- FolderCheck from hscaffold.modules.setup.folders.folder_check (T2.05): check(folder) -> CheckResult, raising SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError of hscaffold.modules.setup.exceptions. It accepts a folder holding only .git, .DS_Store, Thumbs.db, INTERVIEW.md and harness.yaml.
- SetupGeneration from hscaffold.modules.setup.generations.generation (T2.07): SetupGeneration(roots, engine_version=None, packs=None, toolset=None, console=None, clock=None); run() -> ExitCode loads roots.project / 'harness.yaml'.
- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.
- SEHarnessFileError and its subclasses from hscaffold.config.exceptions.
- SEInvalidHarnessConfigException and SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions.
- PackSet from hscaffold.modules.setup.pack_sets.pack_set.
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.
- Registry from hscaffold.registry.registry.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots.
- TerminalConsole from hscaffold.terminal.consoles.console.
- ModeProbe from hscaffold.terminal.modes.mode.
- LineKind from hscaffold.terminal.themes.enums.
- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).

### <a id="k06"></a>K06: Tests of SetupLaunch: the wizard without --config, the replay with it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/setup/launches/test_launch.py`
- `tests/setup/launches/stdin_watch.py`

**Done when:** `uv run ruff check tests/setup/launches` and `uv run ruff format --check tests/setup/launches` pass. `uv run pytest --collect-only -q tests/setup/launches/test_launch.py` fails only on the import of hscaffold.modules.setup.launches or hscaffold.modules.setup.replays, which are not written yet.

**Brief:**

Write the tests of SetupLaunch before the code exists. SetupLaunch is what the init command calls. It starts the wizard of T2.05 when no --config is given, and the replay otherwise, so that the command holds no branch. Specified by:
- [📝 UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) (trigger);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- [📌 REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md);
- the init command of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);
- the rule that commands/ holds no logic, in [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

File: tests/setup/launches/test_launch.py, with one TestSetupLaunch class. Under pytest, stdin is no terminal. Write harness.yaml text yourself; read src/hscaffold/models/config/ for the keys. None of these tests runs a generation. Cover:
- With no config_path, launch raises SESetupNoTerminalError, the wizard's refusal with no terminal, and tmp_path is unchanged.
- With a config_path in another folder, launch raises SESetupReplayConfigElsewhereError, and both folders are unchanged.
- With config_path = folder / 'harness.yaml' naming languages ['cobol']:
  - launch raises SESetupReplayUnknownNameError naming 'languages' and 'cobol';
  - the folder holds only harness.yaml;
  - nothing was read from stdin.
- After monkeypatch.chdir(folder), SetupLaunch(None, Path('harness.yaml'), '0.1.0').launch() with the same file raises SESetupReplayUnknownNameError. This shows that the folder defaults to the working folder and that a relative path is read from it.
- SetupLaunch(None, None, '').folder == Path.cwd().

Follow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception.

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (new entity folder src/hscaffold/modules/setup/launches/ with an empty __init__.py): class SetupLaunch. The init command calls it, and it picks the wizard or the replay so that the command holds no branch.
- __init__(self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.
- launch(self) -> ExitCode:
  - when config_path is None, it returns SetupWizard(self.folder, self.version).init(), the wizard of T2.05, unchanged. With no terminal, the wizard raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE).
  - otherwise, it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), which never asks a question.
  It logs at DEBUG which path it took. The exceptions of the wizard and of the replay pass unchanged.
It builds on:
- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version), init() -> ExitCode.
- SetupReplay from hscaffold.modules.setup.replays.replay: SetupReplay(folder, config_path, home=None, registry=None, console=None, engine_version=None), replay() -> ExitCode. It raises SESetupReplayConfigElsewhereError, SESetupReplayFileError, SESetupReplayCredentialError, SESetupReplayUnknownNameError and SESetupReplayClashError of hscaffold.modules.setup.replays.exceptions, all with EXIT_CODE ExitCode.USAGE.
- SESetupNoTerminalError from hscaffold.modules.setup.exceptions.
- ExitCode from hscaffold.exceptions.enums.

### <a id="k07"></a>K07: Tests of the --config option of hscaffold init, run as a child process

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/setup/commands/test_init_config.py`

**Done when:** `uv run ruff check tests/setup/commands/test_init_config.py` and `uv run ruff format --check tests/setup/commands/test_init_config.py` pass. `uv run pytest --collect-only -q tests/setup/commands/test_init_config.py` collects. Its tests fail only because `--config` is not built yet.

**Brief:**

Write the tests of the `--config` option of `hscaffold init` before the code exists. They run the installed console script as a child process. Specified by:
- the init command and its exit codes in [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);
- [📝 UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- [📌 REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);
- [📌 REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).

File: tests/setup/commands/test_init_config.py, with one TestInitConfig class.

Find the script the way tests/commands/test_second_run.py does: shutil.which('hscaffold', path=sysconfig.get_path('scripts')). Run it with:
- subprocess.run, stdin=subprocess.DEVNULL and capture_output=True;
- an environment with NO_COLOR=1, and HOME and USERPROFILE set to a temporary home.

Cover:
- `hscaffold init --help` exits 0 and lists '--config'.
- In an empty folder, `hscaffold init --config <other folder>/harness.yaml` exits 2. The output names the harness.yaml path, and the folder is unchanged.
- In a folder whose harness.yaml names languages ['cobol'], `hscaffold init --config harness.yaml` exits 2. stdout and stderr together name 'languages' and 'cobol', no prompt is printed, and the folder holds only harness.yaml.
- `hscaffold init <folder> --config <folder>/harness.yaml`, run from another working folder, gives the same refusal.

Write the harness.yaml text yourself; read src/hscaffold/models/config/ for the keys. Follow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences.

Interface (the tests and the code meet on it): hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.
- New ClassVar CONFIG_HELP: str = "Replay the folder's harness.yaml and ask no question."
- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.
- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.
- Exit codes:
  - 0 when the replay ends healthy, or when the folder is already set up from the file;
  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;
  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.
- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.
It builds on:
- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.
- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().
- PackageVersion from hscaffold.terminal.package_version: read() -> str.
- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).

### <a id="k08"></a>K08: End-to-end tests of the replay: acceptance criteria 1 to 7 through the console script

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/e2e/replays/conftest.py`
- `tests/e2e/replays/test_replay_outcomes.py`
- `tests/e2e/replays/test_replay_refusals.py`

**Done when:** `uv run ruff check tests/e2e/replays` and `uv run ruff format --check tests/e2e/replays` pass. `uv run pytest --collect-only -q tests/e2e/replays` collects. Its tests fail only because `--config` is not built yet.

**Brief:**

Write the end-to-end tests of `hscaffold init --config harness.yaml` before the code exists. They follow acceptance criteria 1 to 7 of docs/tickets/T2.08/TICKET.md. Specified by:
- [📝 UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) and [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);
- [📜 D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md);
- [📌 REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) and [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md);
- the budget of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure).

Files, in tests/e2e/replays/:
- conftest.py holds the fixtures:
  - the console script path, found with shutil.which('hscaffold', path=sysconfig.get_path('scripts'));
  - a runner fixture that runs the script with cwd, stdin=subprocess.DEVNULL, capture_output=True, and HOME and USERPROFILE set to a temporary home, and returns (exit code, stdout, stderr);
  - a fixture that writes a harness.yaml the way T2.06 saves it: HarnessConfigFile().write(HarnessConfigFile().validate(data), path), for python, git host github, project-management tool none, claude-code at the project scope and the default modules;
  - a tree fixture that maps every relative path to its bytes, .git/ left out.
  Skip with a reason when git is not on PATH.
- test_replay_outcomes.py holds one TestReplayOutcomes class:
  - Criterion 1: the same harness.yaml in two empty folders, each replayed. Both exit 0 and the two trees are equal byte for byte.
  - Criterion 2: {id: python, toolchain: poetry} gives the poetry skeleton. The target paths of PythonPack().toolchain_skeleton(config, ['.'], 'poetry') all exist, and pyproject.toml differs from the one a bare python replay writes.
  - Criterion 3: with no terminal and no NO_COLOR, the run:
    - exits 0;
    - holds no '\x1b' on stdout;
    - prints the summary ('Summary', 'Will write') then 'Setup finished';
    - prints no 'Write these files?' and no other question.
  - Criterion 7: run twice in the same folder. The second run exits 0, and every file keeps its bytes and its modification time.
- test_replay_refusals.py holds one TestReplayRefusals class. Each case leaves the folder exactly as it was:
  - Criterion 4, parametrised:
    - languages ['cobol'] exits 2, naming 'languages' and 'cobol';
    - git host 'svn' exits 2, naming the field and the value;
    - a file with no 'languages' exits 2, naming 'languages'.
  - Criterion 5, parametrised: a key git.token holding 'ghp_' plus 36 letters, and the same token in project.description. Each exits 2 and names the field, and the token is in neither stdout nor stderr.
  - Criterion 6: a folder holding pyproject.toml beside harness.yaml exits 1 and names the folder.
  - A --config path in another folder exits 2.

Byte-for-byte equality on Windows and macOS is judged by CI. Follow AGENT.md, section Tests: one Test&lt;Subject> class per file, no __init__.py, no mocks, test names as sentences, parametrize.

Interface (the tests and the code meet on it): hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.
- New ClassVar CONFIG_HELP: str = "Replay the folder's harness.yaml and ask no question."
- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.
- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.
- Exit codes:
  - 0 when the replay ends healthy, or when the folder is already set up from the file;
  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;
  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.
- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.
It builds on:
- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.
- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().
- PackageVersion from hscaffold.terminal.package_version: read() -> str.
- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).

### <a id="k09"></a>K09: Build the replay errors package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/replays/__init__.py`
- `src/hscaffold/modules/setup/replays/exceptions/__init__.py`
- `src/hscaffold/modules/setup/replays/exceptions/replay_errors.py`
- `src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py`

**Done when:** `uv run pytest tests/setup/replays/exceptions -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/replays` and `uv run mypy src/hscaffold/modules/setup/replays` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create the replay's error family. Every refusal of a replay exits with code 2 and names what is at fault. Specified by:
- the error flows of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);
- the errors of [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md#errors);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- the exit codes of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

Write:
- src/hscaffold/modules/setup/replays/__init__.py, empty;
- the grouped file exceptions/replay_errors.py, with the base class first, then its subclasses sorted by name;
- exceptions/__init__.py, which re-exports them in a sorted __all__.

Follow AGENT.md, sections Exceptions and Docstrings: a one-line docstring 'Raised when ...' on each class, an Attributes: section where EXIT_CODE is set, no group comments in the exception files and `from __future__ import annotations` first. The tests are in tests/setup/replays/exceptions/test_replay_errors.py (K04).

Interface (the tests and the code meet on it): Package hscaffold.modules.setup.replays.exceptions: a new folder src/hscaffold/modules/setup/replays/exceptions/, and src/hscaffold/modules/setup/replays/__init__.py is empty. Its __init__.py re-exports every class of the grouped file replay_errors.py, in a sorted __all__. Every class takes (cause: str, action: str) from hscaffold.exceptions.SEException and has a one-line docstring 'Raised when ...'.
- class SESetupReplayError(hscaffold.exceptions.SEError), first in the file: the base of every refusal of a replay. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), from hscaffold.exceptions.enums.
- Then, sorted by name, each a direct subclass of SESetupReplayError that inherits EXIT_CODE ExitCode.USAGE:
  - SESetupReplayClashError: two sources of the summary write the same path, which only a question could settle.
  - SESetupReplayConfigElsewhereError: --config names a file that is not the project folder's own harness.yaml.
  - SESetupReplayCredentialError: a value of harness.yaml looks like a credential.
  - SESetupReplayFileError: the file given to --config is missing, unreadable or not YAML.
  - SESetupReplayUnknownNameError: a name of harness.yaml is not installed in the registry.
- SEException gives cause, action, exit_code (its class's EXIT_CODE) and message (the cause, a line break and the action).

### <a id="k10"></a>K10: Build CredentialScan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K01](#k01), [K09](#k09) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/credential_scans/__init__.py`
- `src/hscaffold/modules/setup/credential_scans/credential_scan.py`

**Done when:** `uv run pytest tests/setup/credential_scans -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/credential_scans` and `uv run mypy src/hscaffold/modules/setup/credential_scans` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build CredentialScan, the replay's refusal of any value of harness.yaml that looks like a credential. Specified by:
- [📏 BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);
- the error flow 'A field would hold a secret' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);
- [🗃️ E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).

The model already refuses a key that names a credential. This class adds the check of the values, with T2.05's TokenCheck.

Write an empty __init__.py and credential_scan.py with the one class. **Never put the value in a message or a log**: the path only. Follow AGENT.md:
- the banners, sync methods before async ones;
- Google docstrings with Args, Returns and Raises;
- lazy logging, ERROR just before the raise;
- the exception-and-log-messages skill for the messages;
- `from __future__ import annotations` and the three import groups.

The tests are in tests/setup/credential_scans/ (K01).

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.credential_scans.credential_scan (new entity folder src/hscaffold/modules/setup/credential_scans/ with an empty __init__.py): class CredentialScan.
- __init__(self, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None. Attributes: tokens, which is TokenCheck() built with no logger when None, and logger.
- find_credential(self, config: HarnessConfig) -> Optional[str]: walks config.model_dump(mode='json', by_alias=True, exclude_none=True) depth first, keys in their order. It returns the dotted path of the first string value for which tokens.looks_like_token(value) is True: 'key.sub' for a mapping key and 'key[i]' for a list item, the way HarnessConfigFile._find_credential names paths. It returns None when no value looks like a token, and never logs a value.
- scan_config(self, config: HarnessConfig) -> None: when find_credential returns a path, it raises SESetupReplayCredentialError with cause f'Invalid {path}: harness.yaml never holds a credential.' and action 'Remove the value and keep the credential in the keyring or in an environment variable.' The refusal is logged at ERROR with the path only. The value is never in the cause, the action or a log. Otherwise it returns None. It writes nothing.
It builds on:
- TokenCheck from hscaffold.modules.setup.tokens.token_check (T2.05): looks_like_token(value: str) -> bool, True for a stripped value starting with ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xoxb-, xoxp- or ATATT, or one word of 32 characters or more holding both letters and digits; False for an address holding '://', an empty value or a short key such as 'ACME'.
- HarnessConfig from hscaffold.models.config.harness_config.harness_config.
- SESetupReplayCredentialError from hscaffold.modules.setup.replays.exceptions: a subclass of SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE and the constructor (cause: str, action: str).
- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).

### <a id="k11"></a>K11: Build RegistryCheck

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K09](#k09) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/registry_checks/__init__.py`
- `src/hscaffold/modules/setup/registry_checks/registry_check.py`

**Done when:** `uv run pytest tests/setup/registry_checks -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/registry_checks` and `uv run mypy src/hscaffold/modules/setup/registry_checks` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build RegistryCheck, step 3 of the replay: every language and AI coding tool harness.yaml names is installed, and every toolchain a languages entry names is one its pack declares. Specified by:
- main flow step 3 and the error flow '3. A name is not in the registry' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);
- check_registry of [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md);
- [📜 D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice);
- [📌 REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md).

The Git host and the project-management tool are already restricted by their enums at validation. Their adapters come in P4, and the generation skips their steps, so they are not looked up.

Write an empty __init__.py and registry_check.py with the one class. The cause of SESetupReplayUnknownNameError has two or more sentences: one sentence per source line, the first ending with `# noqa: E501`. Follow AGENT.md:
- the banners;
- Google docstrings;
- lazy logging, ERROR just before each raise;
- the exception-and-log-messages skill;
- `raise ... from error`.

The tests are in tests/setup/registry_checks/ (K02).

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.registry_checks.registry_check (new entity folder src/hscaffold/modules/setup/registry_checks/ with an empty __init__.py): class RegistryCheck.
- ClassVars: LANGUAGES_FIELD: str = 'languages'; AI_TOOLS_FIELD: str = 'ai-tools'.
- __init__(self, registry: Optional[Registry] = None, packs: Optional[PackSet] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - registry: Registry() when None;
  - packs: PackSet(self.registry) when None;
  - builder: SummaryBuilder() when None;
  - logger.
  Nothing is built with a logger.
- check_names(self, config: HarnessConfig) -> Dict[str, List[str]], in this order, reading and writing no file:
  1. For each (pack_id, _) of packs.entries(config): registry.check(RegistryKind.LANGUAGE_PACK, pack_id).
  2. For each tool of config.ai_tools: registry.check(RegistryKind.AI_TOOL, tool.id.value).
  3. An SERegistryUnknownNameError of step 1 or 2 is logged at ERROR and raised again from the error as SESetupReplayUnknownNameError(f'Invalid {field}: {name!r}. ' + error.cause, error.action), field being LANGUAGES_FIELD or AI_TOOLS_FIELD. The cause, one sentence per source line, names the field, the value and the installed names.
  4. toolchains = builder.toolchains(packs.packs(config)), then config.check_toolchains(toolchains). SELanguageConfigUnknownToolchain (an SEInvalidModelException with EXIT_CODE ExitCode.USAGE, naming the pack and its toolchains) is logged at ERROR and raised again unchanged.
  5. It returns toolchains: each pack id mapped to its declared toolchains, the default first.
- config.git.host, config.project_management.tool and config.modules are not looked up in the registry.
It builds on:
- Registry from hscaffold.registry.registry: Registry(contracts=None, scanner=None, verifier=None), and check(kind, name) -> str, which raises SERegistryUnknownNameError of hscaffold.registry.exceptions (EXIT_CODE ExitCode.USAGE) for a name no package installs.
- RegistryKind from hscaffold.models.registry.enums: LANGUAGE_PACK 'language-pack', GIT_HOST 'git-host', PM_TOOL 'pm-tool', AI_TOOL 'ai-tool'.
- EntryPointScanner from hscaffold.registry.entry_point: scan(kind) -> List[RegistryEntry].
- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry), entries(config) -> List[Tuple[str, Optional[str]]], packs(config) -> List[LanguagePack].
- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]].
- HarnessConfig from hscaffold.models.config.harness_config.harness_config (T2.06): languages entries with id and toolchain, and check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None.
- SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions.
- SESetupReplayUnknownNameError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).
- ExitCode from hscaffold.exceptions.enums.

### <a id="k12"></a>K12: Build UnattendedSummary

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K09](#k09) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/unattended_summaries/__init__.py`
- `src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py`

**Done when:** `uv run pytest tests/setup/unattended_summaries -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/unattended_summaries` and `uv run mypy src/hscaffold/modules/setup/unattended_summaries` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build UnattendedSummary, step 5 of the replay. It prints the S-F1-03 summary of UC-F1-06 without asking to confirm, because the file is the confirmation. A clash, which only a question could settle, is refused with exit code 2. Specified by:
- main flow step 5 and the error flow 'The tool would have to ask' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);
- [📝 UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md) and [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md);
- [📌 REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md).

Write an empty __init__.py and unattended_summary.py with the one class. It prints only through the console and never with print. Follow AGENT.md: the banners, Google docstrings, lazy logging (INFO for the summary shown, ERROR just before the raise) and the exception-and-log-messages skill. The tests are in tests/setup/unattended_summaries/ (K03).

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.unattended_summaries.unattended_summary (new entity folder src/hscaffold/modules/setup/unattended_summaries/ with an empty __init__.py): class UnattendedSummary, the S-F1-03 summary printed without its question.
- __init__(self, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, screen: Optional[SummaryScreen] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - console: TerminalConsole() when None;
  - packs: PackSet() when None;
  - toolset: Toolset() when None;
  - builder: SummaryBuilder() when None;
  - screen: SummaryScreen(self.console) when None;
  - logger.
  Nothing is built with a logger.
- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:
  - first, builder.pack_group(pack, config, packs.folders(config, pack)) for each pack of packs.packs(config), in order;
  - then, for each scope of toolset.scopes(config, None), builder.ai_tool_group(adapter, tool, config) for each pair of zip(toolset.adapters(config, scope, None), [tool for tool in config.ai_tools if tool.scope == scope]).
- display_summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:
  1. summary = builder.build(config, folder, groups(config)), with no skipped item and no warning.
  2. screen.display(summary).
  3. When summary.is_clashing, with clash = summary.clashes[0], it raises SESetupReplayClashError, logged at ERROR. Its cause is f'{clash.path} is written by both ' + ' and '.join(clash.sources) + '.', and its action is 'Change harness.yaml so that one source writes it, then run `hscaffold init --config harness.yaml` again.'
  4. It returns summary.
  It never reads from the console, never asks a question (no 'Write these files?' line) and writes no file.
It builds on:
- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.
- SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (T2.06): SummaryScreen(console).display(summary) prints, in order, the header 'Summary', the answers table, 'Will write &lt;n> files in &lt;m> folders', one line per group, then the clashes.
- SetupSummary from hscaffold.models.setup.summaries.summary: file_count, is_clashing, and clashes with path, sources and steps.
- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.
- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): packs(config) -> List[LanguagePack], folders(config, pack) -> List[str].
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); scopes(config, chosen) -> List[AiToolScope]; adapters(config, scope, chosen) -> List[AiToolAdapter].
- TerminalConsole from hscaffold.terminal.consoles.console.
- ModeProbe from hscaffold.terminal.modes.mode.
- HarnessConfig from hscaffold.models.config.harness_config.harness_config.
- SESetupReplayClashError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).
- ExitCode from hscaffold.exceptions.enums.

### <a id="k13"></a>K13: Build SetupReplay, the replay of UC-F1-08

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/replays/replay.py`

**Done when:** `uv run pytest tests/setup/replays -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/replays` and `uv run mypy src/hscaffold/modules/setup/replays` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build SetupReplay in src/hscaffold/modules/setup/replays/replay.py. It replays a saved setup and asks no question, with or without a terminal. In the order of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow), it:
1. loads and validates the file;
2. refuses a credential;
3. checks the names against the registry;
4. checks the folder (BR-F1-04);
5. prints the summary without its question;
6. runs T2.07's generation, which prints its progress and the done screen.

Specified by:
- [📝 UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) and [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);
- [📝 UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md);
- [📌 REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md);
- [📜 D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md);
- [🔌 I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

Rules:
- The entry method is named replay, not run. The runnable-lifecycle convention makes a class with run subclass Runnable.
- Call T2.07's SetupGeneration by the entry method it delivered (run in its plan). If it is missing, report blocked_by naming T2.07's file rather than working around it (TKT-19).
- Do not wire the resume of an interrupted setup: it is T2.09's (TICKET.md, Assumptions).
- Follow AGENT.md: the banners, Google docstrings, lazy logging (INFO for what was replayed, ERROR just before each raise, paths and type names only), `raise ... from error` and the exception-and-log-messages skill.

The tests are in tests/setup/replays/test_replay.py (K05). The end-to-end tests of tests/e2e/replays/ (K08) pass once the command is wired (K15).

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.replays.replay (entity folder src/hscaffold/modules/setup/replays/, beside its exceptions/ package): class SetupReplay, the replay of UC-F1-08 behind `hscaffold init --config <file>`.
- ClassVars:
  - CONFIG_FILE: str = 'harness.yaml';
  - ALREADY_SET_UP: str = 'Already set up from {path}: nothing to do.';
  - UPGRADE_HINT: str = 'Use `hscaffold upgrade` to change it.'
- __init__(self, folder: Path, config_path: Path, home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes:
  - folder: folder.resolve();
  - config_path: config_path.resolve(), so that a relative path is read from the working folder;
  - roots: ScopeRoots(project=self.folder, home=home if home else Path.home());
  - registry: Registry() when None;
  - console: TerminalConsole() when None;
  - engine_version: kept as given, and None lets SetupGeneration read the installed version;
  - config_file: HarnessConfigFile();
  - credentials: CredentialScan();
  - names: RegistryCheck(self.registry);
  - folder_check: FolderCheck();
  - summary: UnattendedSummary(self.console, PackSet(self.registry), Toolset(self.registry));
  - logger.
  Nothing is built with a logger.
- load_config(self) -> HarnessConfig:
  1. When config_path is not (folder / CONFIG_FILE).resolve(), it raises SESetupReplayConfigElsewhereError naming config_path and folder / CONFIG_FILE. Its action says to copy the file to that path, or to run the command from the file's folder.
  2. It returns config_file.load(config_path):
     - an SEHarnessFileError (SEHarnessFileMissing, SEHarnessFileUnreadable or SEHarnessFileUnparsable of hscaffold.config.exceptions) is raised again from the error as SESetupReplayFileError(error.cause, error.action), so the path and the line stay named and the exit code is 2;
     - an SEInvalidHarnessConfigException passes unchanged: an unknown key, an invalid value, a missing key or a credential key, each with EXIT_CODE ExitCode.USAGE and a cause naming the field.
  Each refusal is logged at ERROR, with paths and type names only.
- replay(self) -> ExitCode, in the order of UC-F1-08. It asks no question at any point, whether a terminal is attached or not:
  1. config = load_config().
  2. credentials.scan_config(config).
  3. names.check_names(config).
  4. folder_check.check(folder):
     - SESetupFolderAlreadySetUpError (a finished setup) is caught. It calls console.line(LineKind.INFORMATION, ALREADY_SET_UP.format(path=config_path)) and console.line(LineKind.NEXT_STEP, UPGRADE_HINT), then returns ExitCode.SUCCESS with no file written;
     - SESetupFolderHoldsProjectError (EXIT_CODE ExitCode.FAILURE, naming the folder) passes unchanged.
  5. summary.display_summary(config, folder) prints the summary without its question. SESetupReplayClashError passes.
  6. It returns SetupGeneration(roots, engine_version=engine_version, packs=PackSet(registry), toolset=Toolset(registry), console=console).run(): the generation of UC-F1-07, with its progress and its done screen, giving ExitCode.SUCCESS or ExitCode.FAILURE.
  Every refusal of steps 1 to 5 is raised before any file is written. Each SEException carries its EXIT_CODE to ErrorReport.guard.
It builds on:
- CredentialScan from hscaffold.modules.setup.credential_scans.credential_scan: scan_config(config) -> None, raising SESetupReplayCredentialError.
- RegistryCheck from hscaffold.modules.setup.registry_checks.registry_check: RegistryCheck(registry); check_names(config) -> Dict[str, List[str]], raising SESetupReplayUnknownNameError or SELanguageConfigUnknownToolchain.
- UnattendedSummary from hscaffold.modules.setup.unattended_summaries.unattended_summary: UnattendedSummary(console, packs, toolset); display_summary(config, folder) -> SetupSummary, raising SESetupReplayClashError.
- The errors of hscaffold.modules.setup.replays.exceptions: SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE, and its subclasses SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayFileError and SESetupReplayUnknownNameError.
- FolderCheck from hscaffold.modules.setup.folders.folder_check (T2.05): check(folder) -> CheckResult, raising SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError of hscaffold.modules.setup.exceptions. It accepts a folder holding only .git, .DS_Store, Thumbs.db, INTERVIEW.md and harness.yaml.
- SetupGeneration from hscaffold.modules.setup.generations.generation (T2.07): SetupGeneration(roots, engine_version=None, packs=None, toolset=None, console=None, clock=None); run() -> ExitCode loads roots.project / 'harness.yaml'.
- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.
- SEHarnessFileError and its subclasses from hscaffold.config.exceptions.
- SEInvalidHarnessConfigException and SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions.
- PackSet from hscaffold.modules.setup.pack_sets.pack_set.
- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.
- Registry from hscaffold.registry.registry.
- ScopeRoots from hscaffold.models.lifecycle.roots.roots.
- TerminalConsole from hscaffold.terminal.consoles.console.
- ModeProbe from hscaffold.terminal.modes.mode.
- LineKind from hscaffold.terminal.themes.enums.
- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).

### <a id="k14"></a>K14: Build SetupLaunch, the wizard or the replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K13](#k13) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/launches/__init__.py`
- `src/hscaffold/modules/setup/launches/launch.py`
- `tests/conventions/scanners/shape/entity_folder.py`

**Done when:** `uv run pytest tests/setup/launches -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/launches` and `uv run mypy src/hscaffold/modules/setup/launches` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Build SetupLaunch, the module the init command calls. With no --config it starts T2.05's wizard, unchanged, and with --config it starts SetupReplay. This way the command class holds no branch, as [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout) and AGENT.md's Harness-Scaffold section require. Specified by:
- the trigger of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- [📌 REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md);
- the init command of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).

Write an empty __init__.py and launch.py with the one class. The entry method is launch, not run: the runnable-lifecycle convention makes a class with run subclass Runnable. Follow AGENT.md: the banners, Google docstrings and lazy DEBUG logging of the path taken. The tests are in tests/setup/launches/ (K06).

Interface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (new entity folder src/hscaffold/modules/setup/launches/ with an empty __init__.py): class SetupLaunch. The init command calls it, and it picks the wizard or the replay so that the command holds no branch.
- __init__(self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.
- launch(self) -> ExitCode:
  - when config_path is None, it returns SetupWizard(self.folder, self.version).init(), the wizard of T2.05, unchanged. With no terminal, the wizard raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE).
  - otherwise, it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), which never asks a question.
  It logs at DEBUG which path it took. The exceptions of the wizard and of the replay pass unchanged.
It builds on:
- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version), init() -> ExitCode.
- SetupReplay from hscaffold.modules.setup.replays.replay: SetupReplay(folder, config_path, home=None, registry=None, console=None, engine_version=None), replay() -> ExitCode. It raises SESetupReplayConfigElsewhereError, SESetupReplayFileError, SESetupReplayCredentialError, SESetupReplayUnknownNameError and SESetupReplayClashError of hscaffold.modules.setup.replays.exceptions, all with EXIT_CODE ExitCode.USAGE.
- SESetupNoTerminalError from hscaffold.modules.setup.exceptions.
- ExitCode from hscaffold.exceptions.enums.

### <a id="k15"></a>K15: Add the --config option to hscaffold init

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K08](#k08), [K14](#k14) | [K17](#k17), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/init/init.py`

**Done when:** `uv run pytest tests/setup/commands tests/e2e/replays tests/commands -n 2` passes. `uv run ruff check src/hscaffold/commands` and `uv run mypy src/hscaffold/commands` pass. `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Change T2.05's InitCommand in src/hscaffold/commands/init/init.py. Add the `--config <file>` option of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), and make the callback call SetupLaunch instead of SetupWizard. Applies:
- [📝 UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);
- [📏 BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);
- [📌 REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);
- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).

Rules:
- The command class holds no logic: no branch, loop, try, with or comprehension (the command-logic convention).
- Typer is imported only in src/hscaffold/commands/.
- Add no file to src/hscaffold/commands/, which holds five, and do not touch HscaffoldCommand, which T2.05 already registers InitCommand in.
- Keep T2.05's tests in tests/setup/commands/test_init.py and tests/commands/ passing.
- Update the class docstring: the option and the exit codes.

The tests are tests/setup/commands/test_init_config.py (K07) and the end-to-end suite tests/e2e/replays/ (K08), which must pass now.

Interface (the tests and the code meet on it): hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.
- New ClassVar CONFIG_HELP: str = "Replay the folder's harness.yaml and ask no question."
- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.
- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.
- Exit codes:
  - 0 when the replay ends healthy, or when the folder is already set up from the file;
  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;
  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.
- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.
It builds on:
- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.
- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().
- PackageVersion from hscaffold.terminal.package_version: read() -> str.
- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).

### <a id="k16"></a>K16: README and graph of modules/setup: the replay

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/README.md`
- `src/hscaffold/modules/setup/.graphify/graph.svg`
- `src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.

**Brief:**

Update src/hscaffold/modules/setup/README.md for the replay this ticket adds, in the shape of the root README (the `readme` skill in .claude/skills/readme/, TKT-29). Add:
- What the replay does:
  - SetupLaunch picks the wizard or the replay;
  - SetupReplay loads harness.yaml, then CredentialScan refuses a token-like value and RegistryCheck checks each language, toolchain and AI tool against the registry;
  - FolderCheck runs, and a finished setup is reported with exit 0 and nothing written;
  - UnattendedSummary prints the summary without its question, and a clash is refused;
  - T2.07's SetupGeneration runs.
- The replay errors and their exit code 2.
- A Mermaid flowchart of that order, after [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow).
- How it is used: `hscaffold init --config harness.yaml`, run from the folder that holds the file.

Keep what the README already says about the wizard, the summary, the generation and the resume. Link [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md), [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) and [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).

Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`. Write in plain British English, with no em dash. Do not touch the container READMEs (src/hscaffold/README.md, src/hscaffold/modules/README.md), which the integration redraws.

### <a id="k17"></a>K17: README and graph of commands: the --config option of init

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/commands/README.md`
- `src/hscaffold/commands/.graphify/graph.svg`
- `src/hscaffold/commands/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.

**Brief:**

Update src/hscaffold/commands/README.md for the `--config <file>` option of `hscaffold init`, in the shape of the root README (the `readme` skill, TKT-29). Cover:
- InitCommand in commands/init/ now calls SetupLaunch of modules/setup/, which picks the wizard or the replay, and still holds no logic.
- `hscaffold init --config harness.yaml` asks no question, with or without a terminal.
- Its exit codes:
  - 0 for a healthy replay, or a folder already set up from the file;
  - 1 for a folder that holds a project, or a generation with problems;
  - 2 for a refused file.

Link [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md). Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`. Write in plain British English, with no em dash, and leave the container READMEs to the integration.

### <a id="k18"></a>K18: README and graph of tests/e2e: the replay suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `tests/e2e/README.md`
- `tests/e2e/.graphify/graph.svg`
- `tests/e2e/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` prints nothing.

**Brief:**

Update tests/e2e/README.md for the new suite tests/e2e/replays/, in the shape of the root README (the `readme` skill, TKT-29). Cover:
- What the suite checks: acceptance criteria 1 to 7 of docs/tickets/T2.08/TICKET.md, run through the installed `hscaffold` console script with no terminal:
  - the same bytes in two folders;
  - the toolchain the file names;
  - plain output and no question;
  - the refusals with exit code 2, the token never printed;
  - a folder that holds a project, with exit code 1;
  - a second run that changes nothing.
- How to run it: `uv run pytest tests/e2e/replays -n 2`. It skips when git is missing.
- That byte-for-byte equality on Windows and macOS is judged by CI.

Keep what the README says about the other suites. Link [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md) and [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure). Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/e2e`. Write in plain British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of CredentialScan: a value of harness.yaml that looks like a token is refused, its field named, its value never shown",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/credential_scans/test_credential_scan.py"
    ],
    "brief": "Write the tests of CredentialScan before the code exists. CredentialScan is the replay's check that no value of harness.yaml holds a credential. Specified by:\n- [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);\n- the error flow 'A field would hold a secret' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);\n- [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md);\n- acceptance criterion 5 of docs/tickets/T2.08/TICKET.md.\n\nFile: tests/setup/credential_scans/test_credential_scan.py, with one TestCredentialScan class. Build each HarnessConfig with hscaffold.config.harness_config_file.HarnessConfigFile().validate(data). Read src/hscaffold/models/config/ for the keys. The free-text fields project.description, git.main_branch and project-management.project accept any one-line string. Use the real TokenCheck. Cover:\n- A valid config with no token-like value: find_credential returns None and scan_config returns None.\n- Parametrised token values put in project.description: 'ghp_' followed by 36 letters, 'glpat-' followed by 20 letters and digits, and a 40-character word mixing letters and digits. find_credential returns 'project.description'. scan_config raises SESetupReplayCredentialError: its str holds 'project.description' and never the value, and its exit_code is ExitCode.USAGE.\n- A token in project-management.project gives the dotted path 'project-management.project', the alias form.\n- With caplog at DEBUG, the token value appears in no log record.\n- An address such as 'https://acme.atlassian.net' and a short key such as 'ACME' are not taken for tokens.\n\nFollow AGENT.md, section Tests:\n- no __init__.py;\n- no mocks;\n- test names as sentences;\n- pytest.raises with the specific exception;\n- pytest.mark.parametrize for the cases of one behaviour.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.credential_scans.credential_scan (new entity folder src/hscaffold/modules/setup/credential_scans/ with an empty __init__.py): class CredentialScan.\n- __init__(self, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None. Attributes: tokens, which is TokenCheck() built with no logger when None, and logger.\n- find_credential(self, config: HarnessConfig) -> Optional[str]: walks config.model_dump(mode='json', by_alias=True, exclude_none=True) depth first, keys in their order. It returns the dotted path of the first string value for which tokens.looks_like_token(value) is True: 'key.sub' for a mapping key and 'key[i]' for a list item, the way HarnessConfigFile._find_credential names paths. It returns None when no value looks like a token, and never logs a value.\n- scan_config(self, config: HarnessConfig) -> None: when find_credential returns a path, it raises SESetupReplayCredentialError with cause f'Invalid {path}: harness.yaml never holds a credential.' and action 'Remove the value and keep the credential in the keyring or in an environment variable.' The refusal is logged at ERROR with the path only. The value is never in the cause, the action or a log. Otherwise it returns None. It writes nothing.\nIt builds on:\n- TokenCheck from hscaffold.modules.setup.tokens.token_check (T2.05): looks_like_token(value: str) -> bool, True for a stripped value starting with ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xoxb-, xoxp- or ATATT, or one word of 32 characters or more holding both letters and digits; False for an address holding '://', an empty value or a short key such as 'ACME'.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayCredentialError from hscaffold.modules.setup.replays.exceptions: a subclass of SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE and the constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "done_when": "`uv run ruff check tests/setup/credential_scans` and `uv run ruff format --check tests/setup/credential_scans` pass. `uv run pytest --collect-only -q tests/setup/credential_scans/test_credential_scan.py` fails only on the import of hscaffold.modules.setup.credential_scans or hscaffold.modules.setup.replays, which are not written yet.",
    "interface": "Module hscaffold.modules.setup.credential_scans.credential_scan (new entity folder src/hscaffold/modules/setup/credential_scans/ with an empty __init__.py): class CredentialScan.\n- __init__(self, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None. Attributes: tokens, which is TokenCheck() built with no logger when None, and logger.\n- find_credential(self, config: HarnessConfig) -> Optional[str]: walks config.model_dump(mode='json', by_alias=True, exclude_none=True) depth first, keys in their order. It returns the dotted path of the first string value for which tokens.looks_like_token(value) is True: 'key.sub' for a mapping key and 'key[i]' for a list item, the way HarnessConfigFile._find_credential names paths. It returns None when no value looks like a token, and never logs a value.\n- scan_config(self, config: HarnessConfig) -> None: when find_credential returns a path, it raises SESetupReplayCredentialError with cause f'Invalid {path}: harness.yaml never holds a credential.' and action 'Remove the value and keep the credential in the keyring or in an environment variable.' The refusal is logged at ERROR with the path only. The value is never in the cause, the action or a log. Otherwise it returns None. It writes nothing.\nIt builds on:\n- TokenCheck from hscaffold.modules.setup.tokens.token_check (T2.05): looks_like_token(value: str) -> bool, True for a stripped value starting with ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xoxb-, xoxp- or ATATT, or one word of 32 characters or more holding both letters and digits; False for an address holding '://', an empty value or a short key such as 'ACME'.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayCredentialError from hscaffold.modules.setup.replays.exceptions: a subclass of SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE and the constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of RegistryCheck: every language and AI tool of harness.yaml installed, every toolchain declared",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/registry_checks/test_registry_check.py",
      "tests/setup/registry_checks/stand_in_scanner.py"
    ],
    "brief": "Write the tests of RegistryCheck before the code exists. RegistryCheck is step 3 of the replay: each name harness.yaml uses must be in the registry. Specified by:\n- main flow step 3 and the error flow '3. A name is not in the registry' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);\n- check_registry of [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md);\n- [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) (a toolchain must be one its pack declares);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- acceptance criterion 4 of docs/tickets/T2.08/TICKET.md.\n\nFiles:\n- tests/setup/registry_checks/stand_in_scanner.py holds one class, StandInScanner, a real subclass of hscaffold.registry.entry_point.EntryPointScanner. Its constructor takes the RegistryKind values to hide. Its scan(kind) returns [] for a hidden kind and the real scanner's entries otherwise. Read src/hscaffold/registry/entry_point.py for the signature.\n- tests/setup/registry_checks/test_registry_check.py holds one TestRegistryCheck class. Build each HarnessConfig with HarnessConfigFile().validate(data); read src/hscaffold/models/config/ for the keys. Use the real Registry(), which holds the python pack of T2.02, the typescript pack of T2.03 and the AI coding tool adapters.\n\nCover:\n- python as a bare id with claude-code: check_names returns a mapping whose 'python' entry starts with the default toolchain, and tmp_path is unchanged.\n- {id: python, toolchain: poetry} passes. {id: python, toolchain: maven} raises SELanguageConfigUnknownToolchain.\n- languages ['cobol'] raises SESetupReplayUnknownNameError:\n  - its cause holds 'languages' and \"'cobol'\";\n  - its exit_code is ExitCode.USAGE;\n  - its __cause__ is an SERegistryUnknownNameError.\n- Registry(scanner=StandInScanner({RegistryKind.AI_TOOL})) with an AI tool listed raises SESetupReplayUnknownNameError naming 'ai-tools' and the tool id.\n- Registry(scanner=StandInScanner({RegistryKind.GIT_HOST, RegistryKind.PM_TOOL})) still passes for git host github and project-management tool jira: those kinds are not looked up.\n\nFollow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception, parametrize.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.registry_checks.registry_check (new entity folder src/hscaffold/modules/setup/registry_checks/ with an empty __init__.py): class RegistryCheck.\n- ClassVars: LANGUAGES_FIELD: str = 'languages'; AI_TOOLS_FIELD: str = 'ai-tools'.\n- __init__(self, registry: Optional[Registry] = None, packs: Optional[PackSet] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - registry: Registry() when None;\n  - packs: PackSet(self.registry) when None;\n  - builder: SummaryBuilder() when None;\n  - logger.\n  Nothing is built with a logger.\n- check_names(self, config: HarnessConfig) -> Dict[str, List[str]], in this order, reading and writing no file:\n  1. For each (pack_id, _) of packs.entries(config): registry.check(RegistryKind.LANGUAGE_PACK, pack_id).\n  2. For each tool of config.ai_tools: registry.check(RegistryKind.AI_TOOL, tool.id.value).\n  3. An SERegistryUnknownNameError of step 1 or 2 is logged at ERROR and raised again from the error as SESetupReplayUnknownNameError(f'Invalid {field}: {name!r}. ' + error.cause, error.action), field being LANGUAGES_FIELD or AI_TOOLS_FIELD. The cause, one sentence per source line, names the field, the value and the installed names.\n  4. toolchains = builder.toolchains(packs.packs(config)), then config.check_toolchains(toolchains). SELanguageConfigUnknownToolchain (an SEInvalidModelException with EXIT_CODE ExitCode.USAGE, naming the pack and its toolchains) is logged at ERROR and raised again unchanged.\n  5. It returns toolchains: each pack id mapped to its declared toolchains, the default first.\n- config.git.host, config.project_management.tool and config.modules are not looked up in the registry.\nIt builds on:\n- Registry from hscaffold.registry.registry: Registry(contracts=None, scanner=None, verifier=None), and check(kind, name) -> str, which raises SERegistryUnknownNameError of hscaffold.registry.exceptions (EXIT_CODE ExitCode.USAGE) for a name no package installs.\n- RegistryKind from hscaffold.models.registry.enums: LANGUAGE_PACK 'language-pack', GIT_HOST 'git-host', PM_TOOL 'pm-tool', AI_TOOL 'ai-tool'.\n- EntryPointScanner from hscaffold.registry.entry_point: scan(kind) -> List[RegistryEntry].\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry), entries(config) -> List[Tuple[str, Optional[str]]], packs(config) -> List[LanguagePack].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config (T2.06): languages entries with id and toolchain, and check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None.\n- SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions.\n- SESetupReplayUnknownNameError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run ruff check tests/setup/registry_checks` and `uv run ruff format --check tests/setup/registry_checks` pass. `uv run pytest --collect-only -q tests/setup/registry_checks/test_registry_check.py` fails only on the import of hscaffold.modules.setup.registry_checks or hscaffold.modules.setup.replays, which are not written yet.",
    "interface": "Module hscaffold.modules.setup.registry_checks.registry_check (new entity folder src/hscaffold/modules/setup/registry_checks/ with an empty __init__.py): class RegistryCheck.\n- ClassVars: LANGUAGES_FIELD: str = 'languages'; AI_TOOLS_FIELD: str = 'ai-tools'.\n- __init__(self, registry: Optional[Registry] = None, packs: Optional[PackSet] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - registry: Registry() when None;\n  - packs: PackSet(self.registry) when None;\n  - builder: SummaryBuilder() when None;\n  - logger.\n  Nothing is built with a logger.\n- check_names(self, config: HarnessConfig) -> Dict[str, List[str]], in this order, reading and writing no file:\n  1. For each (pack_id, _) of packs.entries(config): registry.check(RegistryKind.LANGUAGE_PACK, pack_id).\n  2. For each tool of config.ai_tools: registry.check(RegistryKind.AI_TOOL, tool.id.value).\n  3. An SERegistryUnknownNameError of step 1 or 2 is logged at ERROR and raised again from the error as SESetupReplayUnknownNameError(f'Invalid {field}: {name!r}. ' + error.cause, error.action), field being LANGUAGES_FIELD or AI_TOOLS_FIELD. The cause, one sentence per source line, names the field, the value and the installed names.\n  4. toolchains = builder.toolchains(packs.packs(config)), then config.check_toolchains(toolchains). SELanguageConfigUnknownToolchain (an SEInvalidModelException with EXIT_CODE ExitCode.USAGE, naming the pack and its toolchains) is logged at ERROR and raised again unchanged.\n  5. It returns toolchains: each pack id mapped to its declared toolchains, the default first.\n- config.git.host, config.project_management.tool and config.modules are not looked up in the registry.\nIt builds on:\n- Registry from hscaffold.registry.registry: Registry(contracts=None, scanner=None, verifier=None), and check(kind, name) -> str, which raises SERegistryUnknownNameError of hscaffold.registry.exceptions (EXIT_CODE ExitCode.USAGE) for a name no package installs.\n- RegistryKind from hscaffold.models.registry.enums: LANGUAGE_PACK 'language-pack', GIT_HOST 'git-host', PM_TOOL 'pm-tool', AI_TOOL 'ai-tool'.\n- EntryPointScanner from hscaffold.registry.entry_point: scan(kind) -> List[RegistryEntry].\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry), entries(config) -> List[Tuple[str, Optional[str]]], packs(config) -> List[LanguagePack].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config (T2.06): languages entries with id and toolchain, and check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None.\n- SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions.\n- SESetupReplayUnknownNameError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of UnattendedSummary: the S-F1-03 summary printed without its question, a clash refused",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/unattended_summaries/test_unattended_summary.py",
      "tests/setup/unattended_summaries/clashing_summary.py"
    ],
    "brief": "Write the tests of UnattendedSummary before the code exists. It is step 5 of the replay: the summary of UC-F1-06, printed without asking to confirm, because the file is the confirmation. Specified by:\n- main flow step 5 and the error flow 'The tool would have to ask' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md) (the summary);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md);\n- [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md).\n\nFiles:\n- tests/setup/unattended_summaries/clashing_summary.py holds one class, ClashingSummary(UnattendedSummary). Its groups(config) returns two SummaryFileGroup that both claim 'README.md': kind skeleton, sources 'python' and 'typescript', step languages. Read hscaffold.models.setup.summaries for the models.\n- tests/setup/unattended_summaries/test_unattended_summary.py holds one TestUnattendedSummary class.\n\nUse a plain console: TerminalConsole(probe=ModeProbe(environment={'NO_COLOR': '1'}, stdout=io.StringIO(), stdin=io.StringIO(''))). Build the HarnessConfig with HarnessConfigFile().validate(data) for python and claude-code at the project scope. Use the real PackSet, Toolset, SummaryBuilder and SummaryScreen. Cover:\n- display_summary returns a SetupSummary with file_count > 0.\n- The output holds 'Summary', the project name, 'Will write', a group line for python and one for claude-code, and no '\\x1b'.\n- The output holds neither SummaryConfirmation.QUESTION ('Write these files?') nor any other question, and nothing was read from stdin (its position is still 0).\n- tmp_path is unchanged after the call.\n- groups lists the pack group first, then the AI tool groups.\n- {id: python, toolchain: poetry} gives the poetry skeleton's paths in the python group: compare with PythonPack().toolchain_skeleton(config, ['.'], 'poetry').\n- ClashingSummary(console).display_summary(...) raises SESetupReplayClashError, whose cause names 'README.md', 'python' and 'typescript'. Its exit_code is ExitCode.USAGE and nothing is written.\n\nFollow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.unattended_summaries.unattended_summary (new entity folder src/hscaffold/modules/setup/unattended_summaries/ with an empty __init__.py): class UnattendedSummary, the S-F1-03 summary printed without its question.\n- __init__(self, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, screen: Optional[SummaryScreen] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - console: TerminalConsole() when None;\n  - packs: PackSet() when None;\n  - toolset: Toolset() when None;\n  - builder: SummaryBuilder() when None;\n  - screen: SummaryScreen(self.console) when None;\n  - logger.\n  Nothing is built with a logger.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, builder.pack_group(pack, config, packs.folders(config, pack)) for each pack of packs.packs(config), in order;\n  - then, for each scope of toolset.scopes(config, None), builder.ai_tool_group(adapter, tool, config) for each pair of zip(toolset.adapters(config, scope, None), [tool for tool in config.ai_tools if tool.scope == scope]).\n- display_summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:\n  1. summary = builder.build(config, folder, groups(config)), with no skipped item and no warning.\n  2. screen.display(summary).\n  3. When summary.is_clashing, with clash = summary.clashes[0], it raises SESetupReplayClashError, logged at ERROR. Its cause is f'{clash.path} is written by both ' + ' and '.join(clash.sources) + '.', and its action is 'Change harness.yaml so that one source writes it, then run `hscaffold init --config harness.yaml` again.'\n  4. It returns summary.\n  It never reads from the console, never asks a question (no 'Write these files?' line) and writes no file.\nIt builds on:\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (T2.06): SummaryScreen(console).display(summary) prints, in order, the header 'Summary', the answers table, 'Will write <n> files in <m> folders', one line per group, then the clashes.\n- SetupSummary from hscaffold.models.setup.summaries.summary: file_count, is_clashing, and clashes with path, sources and steps.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): packs(config) -> List[LanguagePack], folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); scopes(config, chosen) -> List[AiToolScope]; adapters(config, scope, chosen) -> List[AiToolAdapter].\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayClashError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run ruff check tests/setup/unattended_summaries` and `uv run ruff format --check tests/setup/unattended_summaries` pass. `uv run pytest --collect-only -q tests/setup/unattended_summaries/test_unattended_summary.py` fails only on the import of hscaffold.modules.setup.unattended_summaries or hscaffold.modules.setup.replays, which are not written yet.",
    "interface": "Module hscaffold.modules.setup.unattended_summaries.unattended_summary (new entity folder src/hscaffold/modules/setup/unattended_summaries/ with an empty __init__.py): class UnattendedSummary, the S-F1-03 summary printed without its question.\n- __init__(self, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, screen: Optional[SummaryScreen] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - console: TerminalConsole() when None;\n  - packs: PackSet() when None;\n  - toolset: Toolset() when None;\n  - builder: SummaryBuilder() when None;\n  - screen: SummaryScreen(self.console) when None;\n  - logger.\n  Nothing is built with a logger.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, builder.pack_group(pack, config, packs.folders(config, pack)) for each pack of packs.packs(config), in order;\n  - then, for each scope of toolset.scopes(config, None), builder.ai_tool_group(adapter, tool, config) for each pair of zip(toolset.adapters(config, scope, None), [tool for tool in config.ai_tools if tool.scope == scope]).\n- display_summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:\n  1. summary = builder.build(config, folder, groups(config)), with no skipped item and no warning.\n  2. screen.display(summary).\n  3. When summary.is_clashing, with clash = summary.clashes[0], it raises SESetupReplayClashError, logged at ERROR. Its cause is f'{clash.path} is written by both ' + ' and '.join(clash.sources) + '.', and its action is 'Change harness.yaml so that one source writes it, then run `hscaffold init --config harness.yaml` again.'\n  4. It returns summary.\n  It never reads from the console, never asks a question (no 'Write these files?' line) and writes no file.\nIt builds on:\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (T2.06): SummaryScreen(console).display(summary) prints, in order, the header 'Summary', the answers table, 'Will write <n> files in <m> folders', one line per group, then the clashes.\n- SetupSummary from hscaffold.models.setup.summaries.summary: file_count, is_clashing, and clashes with path, sources and steps.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): packs(config) -> List[LanguagePack], folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); scopes(config, chosen) -> List[AiToolScope]; adapters(config, scope, chosen) -> List[AiToolAdapter].\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayClashError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the replay errors: one family, exit code 2, sorted exports",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/replays/exceptions/test_replay_errors.py"
    ],
    "brief": "Write the tests of the replay's error family before the code exists. Every refusal of a replay ends with exit code 2 and names what is at fault. Specified by:\n- the error flows of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);\n- the errors of [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md#errors);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- the exit codes of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).\n\nFile: tests/setup/replays/exceptions/test_replay_errors.py, with one TestReplayErrors class. Cover:\n- SESetupReplayError subclasses hscaffold.exceptions.SEError and has EXIT_CODE ExitCode.USAGE.\n- Parametrised over the five subclasses, each:\n  - is a direct subclass of SESetupReplayError;\n  - has exit_code ExitCode.USAGE;\n  - keeps its cause and its action;\n  - gives a message of the cause, a line break and the action.\n- hscaffold.modules.setup.replays.exceptions.__all__ is sorted and lists the six classes.\n\nFollow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, parametrize.\n\nInterface (the tests and the code meet on it): Package hscaffold.modules.setup.replays.exceptions: a new folder src/hscaffold/modules/setup/replays/exceptions/, and src/hscaffold/modules/setup/replays/__init__.py is empty. Its __init__.py re-exports every class of the grouped file replay_errors.py, in a sorted __all__. Every class takes (cause: str, action: str) from hscaffold.exceptions.SEException and has a one-line docstring 'Raised when ...'.\n- class SESetupReplayError(hscaffold.exceptions.SEError), first in the file: the base of every refusal of a replay. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), from hscaffold.exceptions.enums.\n- Then, sorted by name, each a direct subclass of SESetupReplayError that inherits EXIT_CODE ExitCode.USAGE:\n  - SESetupReplayClashError: two sources of the summary write the same path, which only a question could settle.\n  - SESetupReplayConfigElsewhereError: --config names a file that is not the project folder's own harness.yaml.\n  - SESetupReplayCredentialError: a value of harness.yaml looks like a credential.\n  - SESetupReplayFileError: the file given to --config is missing, unreadable or not YAML.\n  - SESetupReplayUnknownNameError: a name of harness.yaml is not installed in the registry.\n- SEException gives cause, action, exit_code (its class's EXIT_CODE) and message (the cause, a line break and the action).",
    "done_when": "`uv run ruff check tests/setup/replays/exceptions` and `uv run ruff format --check tests/setup/replays/exceptions` pass. `uv run pytest --collect-only -q tests/setup/replays/exceptions/test_replay_errors.py` fails only on the import of hscaffold.modules.setup.replays, which is not written yet.",
    "interface": "Package hscaffold.modules.setup.replays.exceptions: a new folder src/hscaffold/modules/setup/replays/exceptions/, and src/hscaffold/modules/setup/replays/__init__.py is empty. Its __init__.py re-exports every class of the grouped file replay_errors.py, in a sorted __all__. Every class takes (cause: str, action: str) from hscaffold.exceptions.SEException and has a one-line docstring 'Raised when ...'.\n- class SESetupReplayError(hscaffold.exceptions.SEError), first in the file: the base of every refusal of a replay. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), from hscaffold.exceptions.enums.\n- Then, sorted by name, each a direct subclass of SESetupReplayError that inherits EXIT_CODE ExitCode.USAGE:\n  - SESetupReplayClashError: two sources of the summary write the same path, which only a question could settle.\n  - SESetupReplayConfigElsewhereError: --config names a file that is not the project folder's own harness.yaml.\n  - SESetupReplayCredentialError: a value of harness.yaml looks like a credential.\n  - SESetupReplayFileError: the file given to --config is missing, unreadable or not YAML.\n  - SESetupReplayUnknownNameError: a name of harness.yaml is not installed in the registry.\n- SEException gives cause, action, exit_code (its class's EXIT_CODE) and message (the cause, a line break and the action).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of SetupReplay: load, credentials, registry, folder, summary without question, generation",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/replays/conftest.py",
      "tests/setup/replays/test_replay.py"
    ],
    "brief": "Write the tests of SetupReplay before the code exists. SetupReplay is the replay of a saved setup behind `hscaffold init --config harness.yaml`. Specified by:\n- [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md): main flow, error flows, non-functional notes;\n- [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) and [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);\n- [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md);\n- [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md) and [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\nFiles:\n- tests/setup/replays/conftest.py holds the fixtures:\n  - a project folder and a home folder in tmp_path;\n  - a plain console: TerminalConsole(probe=ModeProbe(environment={'NO_COLOR': '1'}, stdout=io.StringIO(), stdin=io.StringIO(''), non_interactive=True));\n  - a function that writes harness.yaml text into the project folder. The valid file names a project, python, git host github, project-management tool none, claude-code at the project scope and the default modules. Read src/hscaffold/models/config/ and I-T01-02 for the keys.\n- tests/setup/replays/test_replay.py holds one TestSetupReplay class. Build SetupReplay(project, project / 'harness.yaml', home=home, console=console, engine_version='0.1.0').\n\nCover:\n- Success (skip when git is not on PATH):\n  - replay returns ExitCode.SUCCESS;\n  - the plain output shows the summary ('Summary', 'Will write') before 'Generating', and ends with 'Setup finished';\n  - it holds no '\\x1b' and no 'Write these files?';\n  - the folder holds CLAUDE.md and .hscaffold/manifest.json.\n- Run twice: the second replay returns ExitCode.SUCCESS and prints SetupReplay.ALREADY_SET_UP with the path, and every file keeps its bytes and its modification time.\n- A config_path in another folder raises SESetupReplayConfigElsewhereError, and both folders are unchanged.\n- A missing harness.yaml raises SESetupReplayFileError naming the path, with exit_code ExitCode.USAGE. Text that is not YAML raises it naming the line.\n- Exit code 2, folder unchanged, nothing generated:\n  - parametrised unknown key, invalid value (git host 'svn') and missing 'languages' each raise an SEInvalidHarnessConfigException subclass naming the field;\n  - languages ['cobol'] raises SESetupReplayUnknownNameError naming 'languages' and 'cobol'.\n- A token, 'ghp_' followed by 36 letters:\n  - in project.description it raises SESetupReplayCredentialError naming 'project.description';\n  - under a key git.token it raises SEHarnessConfigCredential naming 'git.token';\n  - in both cases the token is in neither the exception's str, the console output nor caplog.\n- A folder holding pyproject.toml and harness.yaml raises SESetupFolderHoldsProjectError naming the folder, with exit_code ExitCode.FAILURE, and the folder is unchanged.\n\nFollow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception, parametrize.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.replays.replay (entity folder src/hscaffold/modules/setup/replays/, beside its exceptions/ package): class SetupReplay, the replay of UC-F1-08 behind `hscaffold init --config <file>`.\n- ClassVars:\n  - CONFIG_FILE: str = 'harness.yaml';\n  - ALREADY_SET_UP: str = 'Already set up from {path}: nothing to do.';\n  - UPGRADE_HINT: str = 'Use `hscaffold upgrade` to change it.'\n- __init__(self, folder: Path, config_path: Path, home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder: folder.resolve();\n  - config_path: config_path.resolve(), so that a relative path is read from the working folder;\n  - roots: ScopeRoots(project=self.folder, home=home if home else Path.home());\n  - registry: Registry() when None;\n  - console: TerminalConsole() when None;\n  - engine_version: kept as given, and None lets SetupGeneration read the installed version;\n  - config_file: HarnessConfigFile();\n  - credentials: CredentialScan();\n  - names: RegistryCheck(self.registry);\n  - folder_check: FolderCheck();\n  - summary: UnattendedSummary(self.console, PackSet(self.registry), Toolset(self.registry));\n  - logger.\n  Nothing is built with a logger.\n- load_config(self) -> HarnessConfig:\n  1. When config_path is not (folder / CONFIG_FILE).resolve(), it raises SESetupReplayConfigElsewhereError naming config_path and folder / CONFIG_FILE. Its action says to copy the file to that path, or to run the command from the file's folder.\n  2. It returns config_file.load(config_path):\n     - an SEHarnessFileError (SEHarnessFileMissing, SEHarnessFileUnreadable or SEHarnessFileUnparsable of hscaffold.config.exceptions) is raised again from the error as SESetupReplayFileError(error.cause, error.action), so the path and the line stay named and the exit code is 2;\n     - an SEInvalidHarnessConfigException passes unchanged: an unknown key, an invalid value, a missing key or a credential key, each with EXIT_CODE ExitCode.USAGE and a cause naming the field.\n  Each refusal is logged at ERROR, with paths and type names only.\n- replay(self) -> ExitCode, in the order of UC-F1-08. It asks no question at any point, whether a terminal is attached or not:\n  1. config = load_config().\n  2. credentials.scan_config(config).\n  3. names.check_names(config).\n  4. folder_check.check(folder):\n     - SESetupFolderAlreadySetUpError (a finished setup) is caught. It calls console.line(LineKind.INFORMATION, ALREADY_SET_UP.format(path=config_path)) and console.line(LineKind.NEXT_STEP, UPGRADE_HINT), then returns ExitCode.SUCCESS with no file written;\n     - SESetupFolderHoldsProjectError (EXIT_CODE ExitCode.FAILURE, naming the folder) passes unchanged.\n  5. summary.display_summary(config, folder) prints the summary without its question. SESetupReplayClashError passes.\n  6. It returns SetupGeneration(roots, engine_version=engine_version, packs=PackSet(registry), toolset=Toolset(registry), console=console).run(): the generation of UC-F1-07, with its progress and its done screen, giving ExitCode.SUCCESS or ExitCode.FAILURE.\n  Every refusal of steps 1 to 5 is raised before any file is written. Each SEException carries its EXIT_CODE to ErrorReport.guard.\nIt builds on:\n- CredentialScan from hscaffold.modules.setup.credential_scans.credential_scan: scan_config(config) -> None, raising SESetupReplayCredentialError.\n- RegistryCheck from hscaffold.modules.setup.registry_checks.registry_check: RegistryCheck(registry); check_names(config) -> Dict[str, List[str]], raising SESetupReplayUnknownNameError or SELanguageConfigUnknownToolchain.\n- UnattendedSummary from hscaffold.modules.setup.unattended_summaries.unattended_summary: UnattendedSummary(console, packs, toolset); display_summary(config, folder) -> SetupSummary, raising SESetupReplayClashError.\n- The errors of hscaffold.modules.setup.replays.exceptions: SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE, and its subclasses SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayFileError and SESetupReplayUnknownNameError.\n- FolderCheck from hscaffold.modules.setup.folders.folder_check (T2.05): check(folder) -> CheckResult, raising SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError of hscaffold.modules.setup.exceptions. It accepts a folder holding only .git, .DS_Store, Thumbs.db, INTERVIEW.md and harness.yaml.\n- SetupGeneration from hscaffold.modules.setup.generations.generation (T2.07): SetupGeneration(roots, engine_version=None, packs=None, toolset=None, console=None, clock=None); run() -> ExitCode loads roots.project / 'harness.yaml'.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError and its subclasses from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException and SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- LineKind from hscaffold.terminal.themes.enums.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "done_when": "`uv run ruff check tests/setup/replays/conftest.py tests/setup/replays/test_replay.py` and `uv run ruff format --check tests/setup/replays/conftest.py tests/setup/replays/test_replay.py` pass. `uv run pytest --collect-only -q tests/setup/replays/test_replay.py` fails only on the import of hscaffold.modules.setup.replays, which is not written yet.",
    "interface": "Module hscaffold.modules.setup.replays.replay (entity folder src/hscaffold/modules/setup/replays/, beside its exceptions/ package): class SetupReplay, the replay of UC-F1-08 behind `hscaffold init --config <file>`.\n- ClassVars:\n  - CONFIG_FILE: str = 'harness.yaml';\n  - ALREADY_SET_UP: str = 'Already set up from {path}: nothing to do.';\n  - UPGRADE_HINT: str = 'Use `hscaffold upgrade` to change it.'\n- __init__(self, folder: Path, config_path: Path, home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder: folder.resolve();\n  - config_path: config_path.resolve(), so that a relative path is read from the working folder;\n  - roots: ScopeRoots(project=self.folder, home=home if home else Path.home());\n  - registry: Registry() when None;\n  - console: TerminalConsole() when None;\n  - engine_version: kept as given, and None lets SetupGeneration read the installed version;\n  - config_file: HarnessConfigFile();\n  - credentials: CredentialScan();\n  - names: RegistryCheck(self.registry);\n  - folder_check: FolderCheck();\n  - summary: UnattendedSummary(self.console, PackSet(self.registry), Toolset(self.registry));\n  - logger.\n  Nothing is built with a logger.\n- load_config(self) -> HarnessConfig:\n  1. When config_path is not (folder / CONFIG_FILE).resolve(), it raises SESetupReplayConfigElsewhereError naming config_path and folder / CONFIG_FILE. Its action says to copy the file to that path, or to run the command from the file's folder.\n  2. It returns config_file.load(config_path):\n     - an SEHarnessFileError (SEHarnessFileMissing, SEHarnessFileUnreadable or SEHarnessFileUnparsable of hscaffold.config.exceptions) is raised again from the error as SESetupReplayFileError(error.cause, error.action), so the path and the line stay named and the exit code is 2;\n     - an SEInvalidHarnessConfigException passes unchanged: an unknown key, an invalid value, a missing key or a credential key, each with EXIT_CODE ExitCode.USAGE and a cause naming the field.\n  Each refusal is logged at ERROR, with paths and type names only.\n- replay(self) -> ExitCode, in the order of UC-F1-08. It asks no question at any point, whether a terminal is attached or not:\n  1. config = load_config().\n  2. credentials.scan_config(config).\n  3. names.check_names(config).\n  4. folder_check.check(folder):\n     - SESetupFolderAlreadySetUpError (a finished setup) is caught. It calls console.line(LineKind.INFORMATION, ALREADY_SET_UP.format(path=config_path)) and console.line(LineKind.NEXT_STEP, UPGRADE_HINT), then returns ExitCode.SUCCESS with no file written;\n     - SESetupFolderHoldsProjectError (EXIT_CODE ExitCode.FAILURE, naming the folder) passes unchanged.\n  5. summary.display_summary(config, folder) prints the summary without its question. SESetupReplayClashError passes.\n  6. It returns SetupGeneration(roots, engine_version=engine_version, packs=PackSet(registry), toolset=Toolset(registry), console=console).run(): the generation of UC-F1-07, with its progress and its done screen, giving ExitCode.SUCCESS or ExitCode.FAILURE.\n  Every refusal of steps 1 to 5 is raised before any file is written. Each SEException carries its EXIT_CODE to ErrorReport.guard.\nIt builds on:\n- CredentialScan from hscaffold.modules.setup.credential_scans.credential_scan: scan_config(config) -> None, raising SESetupReplayCredentialError.\n- RegistryCheck from hscaffold.modules.setup.registry_checks.registry_check: RegistryCheck(registry); check_names(config) -> Dict[str, List[str]], raising SESetupReplayUnknownNameError or SELanguageConfigUnknownToolchain.\n- UnattendedSummary from hscaffold.modules.setup.unattended_summaries.unattended_summary: UnattendedSummary(console, packs, toolset); display_summary(config, folder) -> SetupSummary, raising SESetupReplayClashError.\n- The errors of hscaffold.modules.setup.replays.exceptions: SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE, and its subclasses SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayFileError and SESetupReplayUnknownNameError.\n- FolderCheck from hscaffold.modules.setup.folders.folder_check (T2.05): check(folder) -> CheckResult, raising SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError of hscaffold.modules.setup.exceptions. It accepts a folder holding only .git, .DS_Store, Thumbs.db, INTERVIEW.md and harness.yaml.\n- SetupGeneration from hscaffold.modules.setup.generations.generation (T2.07): SetupGeneration(roots, engine_version=None, packs=None, toolset=None, console=None, clock=None); run() -> ExitCode loads roots.project / 'harness.yaml'.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError and its subclasses from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException and SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- LineKind from hscaffold.terminal.themes.enums.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of SetupLaunch: the wizard without --config, the replay with it",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/launches/test_launch.py",
      "tests/setup/launches/stdin_watch.py"
    ],
    "brief": "Write the tests of SetupLaunch before the code exists. SetupLaunch is what the init command calls. It starts the wizard of T2.05 when no --config is given, and the replay otherwise, so that the command holds no branch. Specified by:\n- [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) (trigger);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md);\n- the init command of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);\n- the rule that commands/ holds no logic, in [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nFile: tests/setup/launches/test_launch.py, with one TestSetupLaunch class. Under pytest, stdin is no terminal. Write harness.yaml text yourself; read src/hscaffold/models/config/ for the keys. None of these tests runs a generation. Cover:\n- With no config_path, launch raises SESetupNoTerminalError, the wizard's refusal with no terminal, and tmp_path is unchanged.\n- With a config_path in another folder, launch raises SESetupReplayConfigElsewhereError, and both folders are unchanged.\n- With config_path = folder / 'harness.yaml' naming languages ['cobol']:\n  - launch raises SESetupReplayUnknownNameError naming 'languages' and 'cobol';\n  - the folder holds only harness.yaml;\n  - nothing was read from stdin.\n- After monkeypatch.chdir(folder), SetupLaunch(None, Path('harness.yaml'), '0.1.0').launch() with the same file raises SESetupReplayUnknownNameError. This shows that the folder defaults to the working folder and that a relative path is read from it.\n- SetupLaunch(None, None, '').folder == Path.cwd().\n\nFollow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences, the specific exception.\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (new entity folder src/hscaffold/modules/setup/launches/ with an empty __init__.py): class SetupLaunch. The init command calls it, and it picks the wizard or the replay so that the command holds no branch.\n- __init__(self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  - when config_path is None, it returns SetupWizard(self.folder, self.version).init(), the wizard of T2.05, unchanged. With no terminal, the wizard raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE).\n  - otherwise, it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), which never asks a question.\n  It logs at DEBUG which path it took. The exceptions of the wizard and of the replay pass unchanged.\nIt builds on:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version), init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay: SetupReplay(folder, config_path, home=None, registry=None, console=None, engine_version=None), replay() -> ExitCode. It raises SESetupReplayConfigElsewhereError, SESetupReplayFileError, SESetupReplayCredentialError, SESetupReplayUnknownNameError and SESetupReplayClashError of hscaffold.modules.setup.replays.exceptions, all with EXIT_CODE ExitCode.USAGE.\n- SESetupNoTerminalError from hscaffold.modules.setup.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run ruff check tests/setup/launches` and `uv run ruff format --check tests/setup/launches` pass. `uv run pytest --collect-only -q tests/setup/launches/test_launch.py` fails only on the import of hscaffold.modules.setup.launches or hscaffold.modules.setup.replays, which are not written yet.",
    "interface": "Module hscaffold.modules.setup.launches.launch (new entity folder src/hscaffold/modules/setup/launches/ with an empty __init__.py): class SetupLaunch. The init command calls it, and it picks the wizard or the replay so that the command holds no branch.\n- __init__(self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  - when config_path is None, it returns SetupWizard(self.folder, self.version).init(), the wizard of T2.05, unchanged. With no terminal, the wizard raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE).\n  - otherwise, it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), which never asks a question.\n  It logs at DEBUG which path it took. The exceptions of the wizard and of the replay pass unchanged.\nIt builds on:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version), init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay: SetupReplay(folder, config_path, home=None, registry=None, console=None, engine_version=None), replay() -> ExitCode. It raises SESetupReplayConfigElsewhereError, SESetupReplayFileError, SESetupReplayCredentialError, SESetupReplayUnknownNameError and SESetupReplayClashError of hscaffold.modules.setup.replays.exceptions, all with EXIT_CODE ExitCode.USAGE.\n- SESetupNoTerminalError from hscaffold.modules.setup.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the --config option of hscaffold init, run as a child process",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/commands/test_init_config.py"
    ],
    "brief": "Write the tests of the `--config` option of `hscaffold init` before the code exists. They run the installed console script as a child process. Specified by:\n- the init command and its exit codes in [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md);\n- [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);\n- [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md).\n\nFile: tests/setup/commands/test_init_config.py, with one TestInitConfig class.\n\nFind the script the way tests/commands/test_second_run.py does: shutil.which('hscaffold', path=sysconfig.get_path('scripts')). Run it with:\n- subprocess.run, stdin=subprocess.DEVNULL and capture_output=True;\n- an environment with NO_COLOR=1, and HOME and USERPROFILE set to a temporary home.\n\nCover:\n- `hscaffold init --help` exits 0 and lists '--config'.\n- In an empty folder, `hscaffold init --config <other folder>/harness.yaml` exits 2. The output names the harness.yaml path, and the folder is unchanged.\n- In a folder whose harness.yaml names languages ['cobol'], `hscaffold init --config harness.yaml` exits 2. stdout and stderr together name 'languages' and 'cobol', no prompt is printed, and the folder holds only harness.yaml.\n- `hscaffold init <folder> --config <folder>/harness.yaml`, run from another working folder, gives the same refusal.\n\nWrite the harness.yaml text yourself; read src/hscaffold/models/config/ for the keys. Follow AGENT.md, section Tests: no __init__.py, no mocks, test names as sentences.\n\nInterface (the tests and the code meet on it): hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.\n- New ClassVar CONFIG_HELP: str = \"Replay the folder's harness.yaml and ask no question.\"\n- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.\n- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.\n- Exit codes:\n  - 0 when the replay ends healthy, or when the folder is already set up from the file;\n  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;\n  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.\n- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.\nIt builds on:\n- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.\n- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().\n- PackageVersion from hscaffold.terminal.package_version: read() -> str.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "done_when": "`uv run ruff check tests/setup/commands/test_init_config.py` and `uv run ruff format --check tests/setup/commands/test_init_config.py` pass. `uv run pytest --collect-only -q tests/setup/commands/test_init_config.py` collects. Its tests fail only because `--config` is not built yet.",
    "interface": "hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.\n- New ClassVar CONFIG_HELP: str = \"Replay the folder's harness.yaml and ask no question.\"\n- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.\n- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.\n- Exit codes:\n  - 0 when the replay ends healthy, or when the folder is already set up from the file;\n  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;\n  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.\n- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.\nIt builds on:\n- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.\n- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().\n- PackageVersion from hscaffold.terminal.package_version: read() -> str.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "End-to-end tests of the replay: acceptance criteria 1 to 7 through the console script",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/e2e/replays/conftest.py",
      "tests/e2e/replays/test_replay_outcomes.py",
      "tests/e2e/replays/test_replay_refusals.py"
    ],
    "brief": "Write the end-to-end tests of `hscaffold init --config harness.yaml` before the code exists. They follow acceptance criteria 1 to 7 of docs/tickets/T2.08/TICKET.md. Specified by:\n- [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) and [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);\n- [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md);\n- [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md) and [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md);\n- the budget of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure).\n\nFiles, in tests/e2e/replays/:\n- conftest.py holds the fixtures:\n  - the console script path, found with shutil.which('hscaffold', path=sysconfig.get_path('scripts'));\n  - a runner fixture that runs the script with cwd, stdin=subprocess.DEVNULL, capture_output=True, and HOME and USERPROFILE set to a temporary home, and returns (exit code, stdout, stderr);\n  - a fixture that writes a harness.yaml the way T2.06 saves it: HarnessConfigFile().write(HarnessConfigFile().validate(data), path), for python, git host github, project-management tool none, claude-code at the project scope and the default modules;\n  - a tree fixture that maps every relative path to its bytes, .git/ left out.\n  Skip with a reason when git is not on PATH.\n- test_replay_outcomes.py holds one TestReplayOutcomes class:\n  - Criterion 1: the same harness.yaml in two empty folders, each replayed. Both exit 0 and the two trees are equal byte for byte.\n  - Criterion 2: {id: python, toolchain: poetry} gives the poetry skeleton. The target paths of PythonPack().toolchain_skeleton(config, ['.'], 'poetry') all exist, and pyproject.toml differs from the one a bare python replay writes.\n  - Criterion 3: with no terminal and no NO_COLOR, the run:\n    - exits 0;\n    - holds no '\\x1b' on stdout;\n    - prints the summary ('Summary', 'Will write') then 'Setup finished';\n    - prints no 'Write these files?' and no other question.\n  - Criterion 7: run twice in the same folder. The second run exits 0, and every file keeps its bytes and its modification time.\n- test_replay_refusals.py holds one TestReplayRefusals class. Each case leaves the folder exactly as it was:\n  - Criterion 4, parametrised:\n    - languages ['cobol'] exits 2, naming 'languages' and 'cobol';\n    - git host 'svn' exits 2, naming the field and the value;\n    - a file with no 'languages' exits 2, naming 'languages'.\n  - Criterion 5, parametrised: a key git.token holding 'ghp_' plus 36 letters, and the same token in project.description. Each exits 2 and names the field, and the token is in neither stdout nor stderr.\n  - Criterion 6: a folder holding pyproject.toml beside harness.yaml exits 1 and names the folder.\n  - A --config path in another folder exits 2.\n\nByte-for-byte equality on Windows and macOS is judged by CI. Follow AGENT.md, section Tests: one Test<Subject> class per file, no __init__.py, no mocks, test names as sentences, parametrize.\n\nInterface (the tests and the code meet on it): hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.\n- New ClassVar CONFIG_HELP: str = \"Replay the folder's harness.yaml and ask no question.\"\n- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.\n- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.\n- Exit codes:\n  - 0 when the replay ends healthy, or when the folder is already set up from the file;\n  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;\n  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.\n- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.\nIt builds on:\n- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.\n- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().\n- PackageVersion from hscaffold.terminal.package_version: read() -> str.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "done_when": "`uv run ruff check tests/e2e/replays` and `uv run ruff format --check tests/e2e/replays` pass. `uv run pytest --collect-only -q tests/e2e/replays` collects. Its tests fail only because `--config` is not built yet.",
    "interface": "hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.\n- New ClassVar CONFIG_HELP: str = \"Replay the folder's harness.yaml and ask no question.\"\n- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.\n- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.\n- Exit codes:\n  - 0 when the replay ends healthy, or when the folder is already set up from the file;\n  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;\n  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.\n- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.\nIt builds on:\n- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.\n- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().\n- PackageVersion from hscaffold.terminal.package_version: read() -> str.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Build the replay errors package",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/modules/setup/replays/__init__.py",
      "src/hscaffold/modules/setup/replays/exceptions/__init__.py",
      "src/hscaffold/modules/setup/replays/exceptions/replay_errors.py",
      "src/hscaffold/modules/setup/replays/exceptions/setup_replay_errors.py"
    ],
    "brief": "Create the replay's error family. Every refusal of a replay exits with code 2 and names what is at fault. Specified by:\n- the error flows of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);\n- the errors of [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md#errors);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- the exit codes of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).\n\nWrite:\n- src/hscaffold/modules/setup/replays/__init__.py, empty;\n- the grouped file exceptions/replay_errors.py, with the base class first, then its subclasses sorted by name;\n- exceptions/__init__.py, which re-exports them in a sorted __all__.\n\nFollow AGENT.md, sections Exceptions and Docstrings: a one-line docstring 'Raised when ...' on each class, an Attributes: section where EXIT_CODE is set, no group comments in the exception files and `from __future__ import annotations` first. The tests are in tests/setup/replays/exceptions/test_replay_errors.py (K04).\n\nInterface (the tests and the code meet on it): Package hscaffold.modules.setup.replays.exceptions: a new folder src/hscaffold/modules/setup/replays/exceptions/, and src/hscaffold/modules/setup/replays/__init__.py is empty. Its __init__.py re-exports every class of the grouped file replay_errors.py, in a sorted __all__. Every class takes (cause: str, action: str) from hscaffold.exceptions.SEException and has a one-line docstring 'Raised when ...'.\n- class SESetupReplayError(hscaffold.exceptions.SEError), first in the file: the base of every refusal of a replay. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), from hscaffold.exceptions.enums.\n- Then, sorted by name, each a direct subclass of SESetupReplayError that inherits EXIT_CODE ExitCode.USAGE:\n  - SESetupReplayClashError: two sources of the summary write the same path, which only a question could settle.\n  - SESetupReplayConfigElsewhereError: --config names a file that is not the project folder's own harness.yaml.\n  - SESetupReplayCredentialError: a value of harness.yaml looks like a credential.\n  - SESetupReplayFileError: the file given to --config is missing, unreadable or not YAML.\n  - SESetupReplayUnknownNameError: a name of harness.yaml is not installed in the registry.\n- SEException gives cause, action, exit_code (its class's EXIT_CODE) and message (the cause, a line break and the action).",
    "done_when": "`uv run pytest tests/setup/replays/exceptions -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/replays` and `uv run mypy src/hscaffold/modules/setup/replays` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Package hscaffold.modules.setup.replays.exceptions: a new folder src/hscaffold/modules/setup/replays/exceptions/, and src/hscaffold/modules/setup/replays/__init__.py is empty. Its __init__.py re-exports every class of the grouped file replay_errors.py, in a sorted __all__. Every class takes (cause: str, action: str) from hscaffold.exceptions.SEException and has a one-line docstring 'Raised when ...'.\n- class SESetupReplayError(hscaffold.exceptions.SEError), first in the file: the base of every refusal of a replay. EXIT_CODE: ClassVar[ExitCode] = ExitCode.USAGE (2), from hscaffold.exceptions.enums.\n- Then, sorted by name, each a direct subclass of SESetupReplayError that inherits EXIT_CODE ExitCode.USAGE:\n  - SESetupReplayClashError: two sources of the summary write the same path, which only a question could settle.\n  - SESetupReplayConfigElsewhereError: --config names a file that is not the project folder's own harness.yaml.\n  - SESetupReplayCredentialError: a value of harness.yaml looks like a credential.\n  - SESetupReplayFileError: the file given to --config is missing, unreadable or not YAML.\n  - SESetupReplayUnknownNameError: a name of harness.yaml is not installed in the registry.\n- SEException gives cause, action, exit_code (its class's EXIT_CODE) and message (the cause, a line break and the action).",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Build CredentialScan",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K09"
    ],
    "files": [
      "src/hscaffold/modules/setup/credential_scans/__init__.py",
      "src/hscaffold/modules/setup/credential_scans/credential_scan.py"
    ],
    "brief": "Build CredentialScan, the replay's refusal of any value of harness.yaml that looks like a credential. Specified by:\n- [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);\n- the error flow 'A field would hold a secret' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#error-flows);\n- [E-F1-01](docs/specs/02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).\n\nThe model already refuses a key that names a credential. This class adds the check of the values, with T2.05's TokenCheck.\n\nWrite an empty __init__.py and credential_scan.py with the one class. **Never put the value in a message or a log**: the path only. Follow AGENT.md:\n- the banners, sync methods before async ones;\n- Google docstrings with Args, Returns and Raises;\n- lazy logging, ERROR just before the raise;\n- the exception-and-log-messages skill for the messages;\n- `from __future__ import annotations` and the three import groups.\n\nThe tests are in tests/setup/credential_scans/ (K01).\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.credential_scans.credential_scan (new entity folder src/hscaffold/modules/setup/credential_scans/ with an empty __init__.py): class CredentialScan.\n- __init__(self, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None. Attributes: tokens, which is TokenCheck() built with no logger when None, and logger.\n- find_credential(self, config: HarnessConfig) -> Optional[str]: walks config.model_dump(mode='json', by_alias=True, exclude_none=True) depth first, keys in their order. It returns the dotted path of the first string value for which tokens.looks_like_token(value) is True: 'key.sub' for a mapping key and 'key[i]' for a list item, the way HarnessConfigFile._find_credential names paths. It returns None when no value looks like a token, and never logs a value.\n- scan_config(self, config: HarnessConfig) -> None: when find_credential returns a path, it raises SESetupReplayCredentialError with cause f'Invalid {path}: harness.yaml never holds a credential.' and action 'Remove the value and keep the credential in the keyring or in an environment variable.' The refusal is logged at ERROR with the path only. The value is never in the cause, the action or a log. Otherwise it returns None. It writes nothing.\nIt builds on:\n- TokenCheck from hscaffold.modules.setup.tokens.token_check (T2.05): looks_like_token(value: str) -> bool, True for a stripped value starting with ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xoxb-, xoxp- or ATATT, or one word of 32 characters or more holding both letters and digits; False for an address holding '://', an empty value or a short key such as 'ACME'.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayCredentialError from hscaffold.modules.setup.replays.exceptions: a subclass of SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE and the constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "done_when": "`uv run pytest tests/setup/credential_scans -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/credential_scans` and `uv run mypy src/hscaffold/modules/setup/credential_scans` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module hscaffold.modules.setup.credential_scans.credential_scan (new entity folder src/hscaffold/modules/setup/credential_scans/ with an empty __init__.py): class CredentialScan.\n- __init__(self, tokens: Optional[TokenCheck] = None, logger: Optional[Logger] = None) -> None. Attributes: tokens, which is TokenCheck() built with no logger when None, and logger.\n- find_credential(self, config: HarnessConfig) -> Optional[str]: walks config.model_dump(mode='json', by_alias=True, exclude_none=True) depth first, keys in their order. It returns the dotted path of the first string value for which tokens.looks_like_token(value) is True: 'key.sub' for a mapping key and 'key[i]' for a list item, the way HarnessConfigFile._find_credential names paths. It returns None when no value looks like a token, and never logs a value.\n- scan_config(self, config: HarnessConfig) -> None: when find_credential returns a path, it raises SESetupReplayCredentialError with cause f'Invalid {path}: harness.yaml never holds a credential.' and action 'Remove the value and keep the credential in the keyring or in an environment variable.' The refusal is logged at ERROR with the path only. The value is never in the cause, the action or a log. Otherwise it returns None. It writes nothing.\nIt builds on:\n- TokenCheck from hscaffold.modules.setup.tokens.token_check (T2.05): looks_like_token(value: str) -> bool, True for a stripped value starting with ghp_, gho_, ghu_, ghs_, ghr_, github_pat_, glpat-, xoxb-, xoxp- or ATATT, or one word of 32 characters or more holding both letters and digits; False for an address holding '://', an empty value or a short key such as 'ACME'.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayCredentialError from hscaffold.modules.setup.replays.exceptions: a subclass of SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE and the constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "Build RegistryCheck",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K09"
    ],
    "files": [
      "src/hscaffold/modules/setup/registry_checks/__init__.py",
      "src/hscaffold/modules/setup/registry_checks/registry_check.py"
    ],
    "brief": "Build RegistryCheck, step 3 of the replay: every language and AI coding tool harness.yaml names is installed, and every toolchain a languages entry names is one its pack declares. Specified by:\n- main flow step 3 and the error flow '3. A name is not in the registry' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);\n- check_registry of [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md);\n- [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md#choice);\n- [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md).\n\nThe Git host and the project-management tool are already restricted by their enums at validation. Their adapters come in P4, and the generation skips their steps, so they are not looked up.\n\nWrite an empty __init__.py and registry_check.py with the one class. The cause of SESetupReplayUnknownNameError has two or more sentences: one sentence per source line, the first ending with `# noqa: E501`. Follow AGENT.md:\n- the banners;\n- Google docstrings;\n- lazy logging, ERROR just before each raise;\n- the exception-and-log-messages skill;\n- `raise ... from error`.\n\nThe tests are in tests/setup/registry_checks/ (K02).\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.registry_checks.registry_check (new entity folder src/hscaffold/modules/setup/registry_checks/ with an empty __init__.py): class RegistryCheck.\n- ClassVars: LANGUAGES_FIELD: str = 'languages'; AI_TOOLS_FIELD: str = 'ai-tools'.\n- __init__(self, registry: Optional[Registry] = None, packs: Optional[PackSet] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - registry: Registry() when None;\n  - packs: PackSet(self.registry) when None;\n  - builder: SummaryBuilder() when None;\n  - logger.\n  Nothing is built with a logger.\n- check_names(self, config: HarnessConfig) -> Dict[str, List[str]], in this order, reading and writing no file:\n  1. For each (pack_id, _) of packs.entries(config): registry.check(RegistryKind.LANGUAGE_PACK, pack_id).\n  2. For each tool of config.ai_tools: registry.check(RegistryKind.AI_TOOL, tool.id.value).\n  3. An SERegistryUnknownNameError of step 1 or 2 is logged at ERROR and raised again from the error as SESetupReplayUnknownNameError(f'Invalid {field}: {name!r}. ' + error.cause, error.action), field being LANGUAGES_FIELD or AI_TOOLS_FIELD. The cause, one sentence per source line, names the field, the value and the installed names.\n  4. toolchains = builder.toolchains(packs.packs(config)), then config.check_toolchains(toolchains). SELanguageConfigUnknownToolchain (an SEInvalidModelException with EXIT_CODE ExitCode.USAGE, naming the pack and its toolchains) is logged at ERROR and raised again unchanged.\n  5. It returns toolchains: each pack id mapped to its declared toolchains, the default first.\n- config.git.host, config.project_management.tool and config.modules are not looked up in the registry.\nIt builds on:\n- Registry from hscaffold.registry.registry: Registry(contracts=None, scanner=None, verifier=None), and check(kind, name) -> str, which raises SERegistryUnknownNameError of hscaffold.registry.exceptions (EXIT_CODE ExitCode.USAGE) for a name no package installs.\n- RegistryKind from hscaffold.models.registry.enums: LANGUAGE_PACK 'language-pack', GIT_HOST 'git-host', PM_TOOL 'pm-tool', AI_TOOL 'ai-tool'.\n- EntryPointScanner from hscaffold.registry.entry_point: scan(kind) -> List[RegistryEntry].\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry), entries(config) -> List[Tuple[str, Optional[str]]], packs(config) -> List[LanguagePack].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config (T2.06): languages entries with id and toolchain, and check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None.\n- SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions.\n- SESetupReplayUnknownNameError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest tests/setup/registry_checks -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/registry_checks` and `uv run mypy src/hscaffold/modules/setup/registry_checks` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module hscaffold.modules.setup.registry_checks.registry_check (new entity folder src/hscaffold/modules/setup/registry_checks/ with an empty __init__.py): class RegistryCheck.\n- ClassVars: LANGUAGES_FIELD: str = 'languages'; AI_TOOLS_FIELD: str = 'ai-tools'.\n- __init__(self, registry: Optional[Registry] = None, packs: Optional[PackSet] = None, builder: Optional[SummaryBuilder] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - registry: Registry() when None;\n  - packs: PackSet(self.registry) when None;\n  - builder: SummaryBuilder() when None;\n  - logger.\n  Nothing is built with a logger.\n- check_names(self, config: HarnessConfig) -> Dict[str, List[str]], in this order, reading and writing no file:\n  1. For each (pack_id, _) of packs.entries(config): registry.check(RegistryKind.LANGUAGE_PACK, pack_id).\n  2. For each tool of config.ai_tools: registry.check(RegistryKind.AI_TOOL, tool.id.value).\n  3. An SERegistryUnknownNameError of step 1 or 2 is logged at ERROR and raised again from the error as SESetupReplayUnknownNameError(f'Invalid {field}: {name!r}. ' + error.cause, error.action), field being LANGUAGES_FIELD or AI_TOOLS_FIELD. The cause, one sentence per source line, names the field, the value and the installed names.\n  4. toolchains = builder.toolchains(packs.packs(config)), then config.check_toolchains(toolchains). SELanguageConfigUnknownToolchain (an SEInvalidModelException with EXIT_CODE ExitCode.USAGE, naming the pack and its toolchains) is logged at ERROR and raised again unchanged.\n  5. It returns toolchains: each pack id mapped to its declared toolchains, the default first.\n- config.git.host, config.project_management.tool and config.modules are not looked up in the registry.\nIt builds on:\n- Registry from hscaffold.registry.registry: Registry(contracts=None, scanner=None, verifier=None), and check(kind, name) -> str, which raises SERegistryUnknownNameError of hscaffold.registry.exceptions (EXIT_CODE ExitCode.USAGE) for a name no package installs.\n- RegistryKind from hscaffold.models.registry.enums: LANGUAGE_PACK 'language-pack', GIT_HOST 'git-host', PM_TOOL 'pm-tool', AI_TOOL 'ai-tool'.\n- EntryPointScanner from hscaffold.registry.entry_point: scan(kind) -> List[RegistryEntry].\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): PackSet(registry), entries(config) -> List[Tuple[str, Optional[str]]], packs(config) -> List[LanguagePack].\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): toolchains(packs) -> Dict[str, List[str]].\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config (T2.06): languages entries with id and toolchain, and check_toolchains(toolchains: Mapping[str, Sequence[str]]) -> None.\n- SELanguageConfigUnknownToolchain from hscaffold.models.config.languages.exceptions.\n- SESetupReplayUnknownNameError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "Build UnattendedSummary",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K09"
    ],
    "files": [
      "src/hscaffold/modules/setup/unattended_summaries/__init__.py",
      "src/hscaffold/modules/setup/unattended_summaries/unattended_summary.py"
    ],
    "brief": "Build UnattendedSummary, step 5 of the replay. It prints the S-F1-03 summary of UC-F1-06 without asking to confirm, because the file is the confirmation. A clash, which only a question could settle, is refused with exit code 2. Specified by:\n- main flow step 5 and the error flow 'The tool would have to ask' of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow);\n- [UC-F1-06](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-06-confirm-the-summary-and-save-harness-yaml.md);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md) and [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md);\n- [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md).\n\nWrite an empty __init__.py and unattended_summary.py with the one class. It prints only through the console and never with print. Follow AGENT.md: the banners, Google docstrings, lazy logging (INFO for the summary shown, ERROR just before the raise) and the exception-and-log-messages skill. The tests are in tests/setup/unattended_summaries/ (K03).\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.unattended_summaries.unattended_summary (new entity folder src/hscaffold/modules/setup/unattended_summaries/ with an empty __init__.py): class UnattendedSummary, the S-F1-03 summary printed without its question.\n- __init__(self, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, screen: Optional[SummaryScreen] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - console: TerminalConsole() when None;\n  - packs: PackSet() when None;\n  - toolset: Toolset() when None;\n  - builder: SummaryBuilder() when None;\n  - screen: SummaryScreen(self.console) when None;\n  - logger.\n  Nothing is built with a logger.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, builder.pack_group(pack, config, packs.folders(config, pack)) for each pack of packs.packs(config), in order;\n  - then, for each scope of toolset.scopes(config, None), builder.ai_tool_group(adapter, tool, config) for each pair of zip(toolset.adapters(config, scope, None), [tool for tool in config.ai_tools if tool.scope == scope]).\n- display_summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:\n  1. summary = builder.build(config, folder, groups(config)), with no skipped item and no warning.\n  2. screen.display(summary).\n  3. When summary.is_clashing, with clash = summary.clashes[0], it raises SESetupReplayClashError, logged at ERROR. Its cause is f'{clash.path} is written by both ' + ' and '.join(clash.sources) + '.', and its action is 'Change harness.yaml so that one source writes it, then run `hscaffold init --config harness.yaml` again.'\n  4. It returns summary.\n  It never reads from the console, never asks a question (no 'Write these files?' line) and writes no file.\nIt builds on:\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (T2.06): SummaryScreen(console).display(summary) prints, in order, the header 'Summary', the answers table, 'Will write <n> files in <m> folders', one line per group, then the clashes.\n- SetupSummary from hscaffold.models.setup.summaries.summary: file_count, is_clashing, and clashes with path, sources and steps.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): packs(config) -> List[LanguagePack], folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); scopes(config, chosen) -> List[AiToolScope]; adapters(config, scope, chosen) -> List[AiToolAdapter].\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayClashError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest tests/setup/unattended_summaries -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/unattended_summaries` and `uv run mypy src/hscaffold/modules/setup/unattended_summaries` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module hscaffold.modules.setup.unattended_summaries.unattended_summary (new entity folder src/hscaffold/modules/setup/unattended_summaries/ with an empty __init__.py): class UnattendedSummary, the S-F1-03 summary printed without its question.\n- __init__(self, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, toolset: Optional[Toolset] = None, builder: Optional[SummaryBuilder] = None, screen: Optional[SummaryScreen] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - console: TerminalConsole() when None;\n  - packs: PackSet() when None;\n  - toolset: Toolset() when None;\n  - builder: SummaryBuilder() when None;\n  - screen: SummaryScreen(self.console) when None;\n  - logger.\n  Nothing is built with a logger.\n- groups(self, config: HarnessConfig) -> List[SummaryFileGroup]:\n  - first, builder.pack_group(pack, config, packs.folders(config, pack)) for each pack of packs.packs(config), in order;\n  - then, for each scope of toolset.scopes(config, None), builder.ai_tool_group(adapter, tool, config) for each pair of zip(toolset.adapters(config, scope, None), [tool for tool in config.ai_tools if tool.scope == scope]).\n- display_summary(self, config: HarnessConfig, folder: Path) -> SetupSummary:\n  1. summary = builder.build(config, folder, groups(config)), with no skipped item and no warning.\n  2. screen.display(summary).\n  3. When summary.is_clashing, with clash = summary.clashes[0], it raises SESetupReplayClashError, logged at ERROR. Its cause is f'{clash.path} is written by both ' + ' and '.join(clash.sources) + '.', and its action is 'Change harness.yaml so that one source writes it, then run `hscaffold init --config harness.yaml` again.'\n  4. It returns summary.\n  It never reads from the console, never asks a question (no 'Write these files?' line) and writes no file.\nIt builds on:\n- SummaryBuilder from hscaffold.modules.setup.summaries.summary_builder (T2.06): pack_group(pack, config, folders) -> SummaryFileGroup; ai_tool_group(adapter, tool, config) -> SummaryFileGroup; build(config, folder, groups, skipped=(), warnings=()) -> SetupSummary.\n- SummaryScreen from hscaffold.modules.setup.summaries.screens.summary_screen (T2.06): SummaryScreen(console).display(summary) prints, in order, the header 'Summary', the answers table, 'Will write <n> files in <m> folders', one line per group, then the clashes.\n- SetupSummary from hscaffold.models.setup.summaries.summary: file_count, is_clashing, and clashes with path, sources and steps.\n- SummaryFileGroup from hscaffold.models.setup.summaries.file_groups.summary_file_group: kind, source, step, paths.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set (T2.07): packs(config) -> List[LanguagePack], folders(config, pack) -> List[str].\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset: Toolset(registry=None); scopes(config, chosen) -> List[AiToolScope]; adapters(config, scope, chosen) -> List[AiToolAdapter].\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- HarnessConfig from hscaffold.models.config.harness_config.harness_config.\n- SESetupReplayClashError from hscaffold.modules.setup.replays.exceptions: EXIT_CODE ExitCode.USAGE, constructor (cause: str, action: str).\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Build SetupReplay, the replay of UC-F1-08",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K10",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/modules/setup/replays/replay.py"
    ],
    "brief": "Build SetupReplay in src/hscaffold/modules/setup/replays/replay.py. It replays a saved setup and asks no question, with or without a terminal. In the order of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow), it:\n1. loads and validates the file;\n2. refuses a credential;\n3. checks the names against the registry;\n4. checks the folder (BR-F1-04);\n5. prints the summary without its question;\n6. runs T2.07's generation, which prints its progress and the done screen.\n\nSpecified by:\n- [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-01](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-01-nothing-is-written-before-the-summary-is-confirmed.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) and [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md);\n- [UC-F1-07](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-07-generate-the-skeleton-and-the-harness.md);\n- [REQ-T01-02](docs/specs/03-technical/t01-engine-core/requirements/req-t01-02-harness-yaml-validated-with-clear-errors.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md), [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md) and [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md);\n- [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md);\n- [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\nRules:\n- The entry method is named replay, not run. The runnable-lifecycle convention makes a class with run subclass Runnable.\n- Call T2.07's SetupGeneration by the entry method it delivered (run in its plan). If it is missing, report blocked_by naming T2.07's file rather than working around it (TKT-19).\n- Do not wire the resume of an interrupted setup: it is T2.09's (TICKET.md, Assumptions).\n- Follow AGENT.md: the banners, Google docstrings, lazy logging (INFO for what was replayed, ERROR just before each raise, paths and type names only), `raise ... from error` and the exception-and-log-messages skill.\n\nThe tests are in tests/setup/replays/test_replay.py (K05). The end-to-end tests of tests/e2e/replays/ (K08) pass once the command is wired (K15).\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.replays.replay (entity folder src/hscaffold/modules/setup/replays/, beside its exceptions/ package): class SetupReplay, the replay of UC-F1-08 behind `hscaffold init --config <file>`.\n- ClassVars:\n  - CONFIG_FILE: str = 'harness.yaml';\n  - ALREADY_SET_UP: str = 'Already set up from {path}: nothing to do.';\n  - UPGRADE_HINT: str = 'Use `hscaffold upgrade` to change it.'\n- __init__(self, folder: Path, config_path: Path, home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder: folder.resolve();\n  - config_path: config_path.resolve(), so that a relative path is read from the working folder;\n  - roots: ScopeRoots(project=self.folder, home=home if home else Path.home());\n  - registry: Registry() when None;\n  - console: TerminalConsole() when None;\n  - engine_version: kept as given, and None lets SetupGeneration read the installed version;\n  - config_file: HarnessConfigFile();\n  - credentials: CredentialScan();\n  - names: RegistryCheck(self.registry);\n  - folder_check: FolderCheck();\n  - summary: UnattendedSummary(self.console, PackSet(self.registry), Toolset(self.registry));\n  - logger.\n  Nothing is built with a logger.\n- load_config(self) -> HarnessConfig:\n  1. When config_path is not (folder / CONFIG_FILE).resolve(), it raises SESetupReplayConfigElsewhereError naming config_path and folder / CONFIG_FILE. Its action says to copy the file to that path, or to run the command from the file's folder.\n  2. It returns config_file.load(config_path):\n     - an SEHarnessFileError (SEHarnessFileMissing, SEHarnessFileUnreadable or SEHarnessFileUnparsable of hscaffold.config.exceptions) is raised again from the error as SESetupReplayFileError(error.cause, error.action), so the path and the line stay named and the exit code is 2;\n     - an SEInvalidHarnessConfigException passes unchanged: an unknown key, an invalid value, a missing key or a credential key, each with EXIT_CODE ExitCode.USAGE and a cause naming the field.\n  Each refusal is logged at ERROR, with paths and type names only.\n- replay(self) -> ExitCode, in the order of UC-F1-08. It asks no question at any point, whether a terminal is attached or not:\n  1. config = load_config().\n  2. credentials.scan_config(config).\n  3. names.check_names(config).\n  4. folder_check.check(folder):\n     - SESetupFolderAlreadySetUpError (a finished setup) is caught. It calls console.line(LineKind.INFORMATION, ALREADY_SET_UP.format(path=config_path)) and console.line(LineKind.NEXT_STEP, UPGRADE_HINT), then returns ExitCode.SUCCESS with no file written;\n     - SESetupFolderHoldsProjectError (EXIT_CODE ExitCode.FAILURE, naming the folder) passes unchanged.\n  5. summary.display_summary(config, folder) prints the summary without its question. SESetupReplayClashError passes.\n  6. It returns SetupGeneration(roots, engine_version=engine_version, packs=PackSet(registry), toolset=Toolset(registry), console=console).run(): the generation of UC-F1-07, with its progress and its done screen, giving ExitCode.SUCCESS or ExitCode.FAILURE.\n  Every refusal of steps 1 to 5 is raised before any file is written. Each SEException carries its EXIT_CODE to ErrorReport.guard.\nIt builds on:\n- CredentialScan from hscaffold.modules.setup.credential_scans.credential_scan: scan_config(config) -> None, raising SESetupReplayCredentialError.\n- RegistryCheck from hscaffold.modules.setup.registry_checks.registry_check: RegistryCheck(registry); check_names(config) -> Dict[str, List[str]], raising SESetupReplayUnknownNameError or SELanguageConfigUnknownToolchain.\n- UnattendedSummary from hscaffold.modules.setup.unattended_summaries.unattended_summary: UnattendedSummary(console, packs, toolset); display_summary(config, folder) -> SetupSummary, raising SESetupReplayClashError.\n- The errors of hscaffold.modules.setup.replays.exceptions: SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE, and its subclasses SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayFileError and SESetupReplayUnknownNameError.\n- FolderCheck from hscaffold.modules.setup.folders.folder_check (T2.05): check(folder) -> CheckResult, raising SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError of hscaffold.modules.setup.exceptions. It accepts a folder holding only .git, .DS_Store, Thumbs.db, INTERVIEW.md and harness.yaml.\n- SetupGeneration from hscaffold.modules.setup.generations.generation (T2.07): SetupGeneration(roots, engine_version=None, packs=None, toolset=None, console=None, clock=None); run() -> ExitCode loads roots.project / 'harness.yaml'.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError and its subclasses from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException and SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- LineKind from hscaffold.terminal.themes.enums.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "done_when": "`uv run pytest tests/setup/replays -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/replays` and `uv run mypy src/hscaffold/modules/setup/replays` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module hscaffold.modules.setup.replays.replay (entity folder src/hscaffold/modules/setup/replays/, beside its exceptions/ package): class SetupReplay, the replay of UC-F1-08 behind `hscaffold init --config <file>`.\n- ClassVars:\n  - CONFIG_FILE: str = 'harness.yaml';\n  - ALREADY_SET_UP: str = 'Already set up from {path}: nothing to do.';\n  - UPGRADE_HINT: str = 'Use `hscaffold upgrade` to change it.'\n- __init__(self, folder: Path, config_path: Path, home: Optional[Path] = None, registry: Optional[Registry] = None, console: Optional[TerminalConsole] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None. Attributes:\n  - folder: folder.resolve();\n  - config_path: config_path.resolve(), so that a relative path is read from the working folder;\n  - roots: ScopeRoots(project=self.folder, home=home if home else Path.home());\n  - registry: Registry() when None;\n  - console: TerminalConsole() when None;\n  - engine_version: kept as given, and None lets SetupGeneration read the installed version;\n  - config_file: HarnessConfigFile();\n  - credentials: CredentialScan();\n  - names: RegistryCheck(self.registry);\n  - folder_check: FolderCheck();\n  - summary: UnattendedSummary(self.console, PackSet(self.registry), Toolset(self.registry));\n  - logger.\n  Nothing is built with a logger.\n- load_config(self) -> HarnessConfig:\n  1. When config_path is not (folder / CONFIG_FILE).resolve(), it raises SESetupReplayConfigElsewhereError naming config_path and folder / CONFIG_FILE. Its action says to copy the file to that path, or to run the command from the file's folder.\n  2. It returns config_file.load(config_path):\n     - an SEHarnessFileError (SEHarnessFileMissing, SEHarnessFileUnreadable or SEHarnessFileUnparsable of hscaffold.config.exceptions) is raised again from the error as SESetupReplayFileError(error.cause, error.action), so the path and the line stay named and the exit code is 2;\n     - an SEInvalidHarnessConfigException passes unchanged: an unknown key, an invalid value, a missing key or a credential key, each with EXIT_CODE ExitCode.USAGE and a cause naming the field.\n  Each refusal is logged at ERROR, with paths and type names only.\n- replay(self) -> ExitCode, in the order of UC-F1-08. It asks no question at any point, whether a terminal is attached or not:\n  1. config = load_config().\n  2. credentials.scan_config(config).\n  3. names.check_names(config).\n  4. folder_check.check(folder):\n     - SESetupFolderAlreadySetUpError (a finished setup) is caught. It calls console.line(LineKind.INFORMATION, ALREADY_SET_UP.format(path=config_path)) and console.line(LineKind.NEXT_STEP, UPGRADE_HINT), then returns ExitCode.SUCCESS with no file written;\n     - SESetupFolderHoldsProjectError (EXIT_CODE ExitCode.FAILURE, naming the folder) passes unchanged.\n  5. summary.display_summary(config, folder) prints the summary without its question. SESetupReplayClashError passes.\n  6. It returns SetupGeneration(roots, engine_version=engine_version, packs=PackSet(registry), toolset=Toolset(registry), console=console).run(): the generation of UC-F1-07, with its progress and its done screen, giving ExitCode.SUCCESS or ExitCode.FAILURE.\n  Every refusal of steps 1 to 5 is raised before any file is written. Each SEException carries its EXIT_CODE to ErrorReport.guard.\nIt builds on:\n- CredentialScan from hscaffold.modules.setup.credential_scans.credential_scan: scan_config(config) -> None, raising SESetupReplayCredentialError.\n- RegistryCheck from hscaffold.modules.setup.registry_checks.registry_check: RegistryCheck(registry); check_names(config) -> Dict[str, List[str]], raising SESetupReplayUnknownNameError or SELanguageConfigUnknownToolchain.\n- UnattendedSummary from hscaffold.modules.setup.unattended_summaries.unattended_summary: UnattendedSummary(console, packs, toolset); display_summary(config, folder) -> SetupSummary, raising SESetupReplayClashError.\n- The errors of hscaffold.modules.setup.replays.exceptions: SESetupReplayError(SEError) with EXIT_CODE ExitCode.USAGE, and its subclasses SESetupReplayClashError, SESetupReplayConfigElsewhereError, SESetupReplayCredentialError, SESetupReplayFileError and SESetupReplayUnknownNameError.\n- FolderCheck from hscaffold.modules.setup.folders.folder_check (T2.05): check(folder) -> CheckResult, raising SESetupFolderAlreadySetUpError or SESetupFolderHoldsProjectError of hscaffold.modules.setup.exceptions. It accepts a folder holding only .git, .DS_Store, Thumbs.db, INTERVIEW.md and harness.yaml.\n- SetupGeneration from hscaffold.modules.setup.generations.generation (T2.07): SetupGeneration(roots, engine_version=None, packs=None, toolset=None, console=None, clock=None); run() -> ExitCode loads roots.project / 'harness.yaml'.\n- HarnessConfigFile from hscaffold.config.harness_config_file: load(path) -> HarnessConfig.\n- SEHarnessFileError and its subclasses from hscaffold.config.exceptions.\n- SEInvalidHarnessConfigException and SEHarnessConfigCredential from hscaffold.models.config.harness_config.exceptions.\n- PackSet from hscaffold.modules.setup.pack_sets.pack_set.\n- Toolset from hscaffold.modules.lifecycle.toolsets.toolset.\n- Registry from hscaffold.registry.registry.\n- ScopeRoots from hscaffold.models.lifecycle.roots.roots.\n- TerminalConsole from hscaffold.terminal.consoles.console.\n- ModeProbe from hscaffold.terminal.modes.mode.\n- LineKind from hscaffold.terminal.themes.enums.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Build SetupLaunch, the wizard or the replay",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13"
    ],
    "files": [
      "src/hscaffold/modules/setup/launches/__init__.py",
      "src/hscaffold/modules/setup/launches/launch.py",
      "tests/conventions/scanners/shape/entity_folder.py"
    ],
    "brief": "Build SetupLaunch, the module the init command calls. With no --config it starts T2.05's wizard, unchanged, and with --config it starts SetupReplay. This way the command class holds no branch, as [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout) and AGENT.md's Harness-Scaffold section require. Specified by:\n- the trigger of [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- [REQ-T09-02](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-02-non-interactive-mode-asks-nothing.md);\n- the init command of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md).\n\nWrite an empty __init__.py and launch.py with the one class. The entry method is launch, not run: the runnable-lifecycle convention makes a class with run subclass Runnable. Follow AGENT.md: the banners, Google docstrings and lazy DEBUG logging of the path taken. The tests are in tests/setup/launches/ (K06).\n\nInterface (the tests and the code meet on it): Module hscaffold.modules.setup.launches.launch (new entity folder src/hscaffold/modules/setup/launches/ with an empty __init__.py): class SetupLaunch. The init command calls it, and it picks the wizard or the replay so that the command holds no branch.\n- __init__(self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  - when config_path is None, it returns SetupWizard(self.folder, self.version).init(), the wizard of T2.05, unchanged. With no terminal, the wizard raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE).\n  - otherwise, it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), which never asks a question.\n  It logs at DEBUG which path it took. The exceptions of the wizard and of the replay pass unchanged.\nIt builds on:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version), init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay: SetupReplay(folder, config_path, home=None, registry=None, console=None, engine_version=None), replay() -> ExitCode. It raises SESetupReplayConfigElsewhereError, SESetupReplayFileError, SESetupReplayCredentialError, SESetupReplayUnknownNameError and SESetupReplayClashError of hscaffold.modules.setup.replays.exceptions, all with EXIT_CODE ExitCode.USAGE.\n- SESetupNoTerminalError from hscaffold.modules.setup.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "done_when": "`uv run pytest tests/setup/launches -n 2` passes. `uv run ruff check src/hscaffold/modules/setup/launches` and `uv run mypy src/hscaffold/modules/setup/launches` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module hscaffold.modules.setup.launches.launch (new entity folder src/hscaffold/modules/setup/launches/ with an empty __init__.py): class SetupLaunch. The init command calls it, and it picks the wizard or the replay so that the command holds no branch.\n- __init__(self, folder: Optional[Path] = None, config_path: Optional[Path] = None, version: str = '', logger: Optional[Logger] = None) -> None. Attributes: folder (Path.cwd() when None), config_path, version and logger.\n- launch(self) -> ExitCode:\n  - when config_path is None, it returns SetupWizard(self.folder, self.version).init(), the wizard of T2.05, unchanged. With no terminal, the wizard raises SESetupNoTerminalError (EXIT_CODE ExitCode.USAGE).\n  - otherwise, it returns SetupReplay(self.folder, self.config_path, engine_version=self.version if self.version else None).replay(), which never asks a question.\n  It logs at DEBUG which path it took. The exceptions of the wizard and of the replay pass unchanged.\nIt builds on:\n- SetupWizard from hscaffold.modules.setup.wizards.wizard (T2.05): SetupWizard(folder, version), init() -> ExitCode.\n- SetupReplay from hscaffold.modules.setup.replays.replay: SetupReplay(folder, config_path, home=None, registry=None, console=None, engine_version=None), replay() -> ExitCode. It raises SESetupReplayConfigElsewhereError, SESetupReplayFileError, SESetupReplayCredentialError, SESetupReplayUnknownNameError and SESetupReplayClashError of hscaffold.modules.setup.replays.exceptions, all with EXIT_CODE ExitCode.USAGE.\n- SESetupNoTerminalError from hscaffold.modules.setup.exceptions.\n- ExitCode from hscaffold.exceptions.enums.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "Add the --config option to hscaffold init",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K08",
      "K14"
    ],
    "files": [
      "src/hscaffold/commands/init/init.py"
    ],
    "brief": "Change T2.05's InitCommand in src/hscaffold/commands/init/init.py. Add the `--config <file>` option of [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), and make the callback call SetupLaunch instead of SetupWizard. Applies:\n- [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md);\n- [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md);\n- [REQ-T01-04](docs/specs/03-technical/t01-engine-core/requirements/req-t01-04-logs-on-stderr-a-stable-stdout-for-scripts.md);\n- [Repository layout](docs/specs/03-technical/repository-layout.md#rules-of-the-layout).\n\nRules:\n- The command class holds no logic: no branch, loop, try, with or comprehension (the command-logic convention).\n- Typer is imported only in src/hscaffold/commands/.\n- Add no file to src/hscaffold/commands/, which holds five, and do not touch HscaffoldCommand, which T2.05 already registers InitCommand in.\n- Keep T2.05's tests in tests/setup/commands/test_init.py and tests/commands/ passing.\n- Update the class docstring: the option and the exit codes.\n\nThe tests are tests/setup/commands/test_init_config.py (K07) and the end-to-end suite tests/e2e/replays/ (K08), which must pass now.\n\nInterface (the tests and the code meet on it): hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.\n- New ClassVar CONFIG_HELP: str = \"Replay the folder's harness.yaml and ask no question.\"\n- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.\n- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.\n- Exit codes:\n  - 0 when the replay ends healthy, or when the folder is already set up from the file;\n  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;\n  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.\n- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.\nIt builds on:\n- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.\n- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().\n- PackageVersion from hscaffold.terminal.package_version: read() -> str.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "done_when": "`uv run pytest tests/setup/commands tests/e2e/replays tests/commands -n 2` passes. `uv run ruff check src/hscaffold/commands` and `uv run mypy src/hscaffold/commands` pass. `uv run pytest tests/conventions -n 2` passes.",
    "interface": "hscaffold.commands.init.init.InitCommand: T2.05's class in src/hscaffold/commands/init/init.py, changed here. commands/ itself holds five files and gets no new one.\n- New ClassVar CONFIG_HELP: str = \"Replay the folder's harness.yaml and ask no question.\"\n- init(self, ctx: typer.Context, folder: Annotated[Optional[Path], typer.Argument(help=InitCommand.FOLDER_HELP)] = None, config: Annotated[Optional[Path], typer.Option('--config', help=InitCommand.CONFIG_HELP)] = None) -> None calls self._leave(ctx, SetupLaunch(folder, config, self.version.read()).launch()). It holds no branch, loop, try, with or comprehension.\n- The console script is `hscaffold init [FOLDER] --config <file>`, and `hscaffold init --help` lists `--config`.\n- Exit codes:\n  - 0 when the replay ends healthy, or when the folder is already set up from the file;\n  - 1 for a folder that holds a project (naming it), or a generation that ends with problems;\n  - 2 for a refused file: missing, not YAML, an unknown key, an invalid value, a missing key, a credential, a name not installed, a toolchain the pack does not declare, a clash, or a --config that is not the folder's own harness.yaml.\n- The cause and the action of an SE exception reach the output through ErrorReport.guard. A credential's value never does, and no question is ever printed or read.\nIt builds on:\n- SetupLaunch from hscaffold.modules.setup.launches.launch: SetupLaunch(folder, config_path, version), launch() -> ExitCode.\n- LifecycleCommand from hscaffold.commands.lifecycle: _leave(ctx, code), register(app), callback().\n- PackageVersion from hscaffold.terminal.package_version: read() -> str.\n- ExitCode from hscaffold.exceptions.enums (SUCCESS 0, FAILURE 1, USAGE 2).",
    "wave": 6
  },
  {
    "id": "K16",
    "title": "README and graph of modules/setup: the replay",
    "agent": "doc-writer",
    "depends_on": [
      "K14"
    ],
    "files": [
      "src/hscaffold/modules/setup/README.md",
      "src/hscaffold/modules/setup/.graphify/graph.svg",
      "src/hscaffold/modules/setup/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update src/hscaffold/modules/setup/README.md for the replay this ticket adds, in the shape of the root README (the `readme` skill in .claude/skills/readme/, TKT-29). Add:\n- What the replay does:\n  - SetupLaunch picks the wizard or the replay;\n  - SetupReplay loads harness.yaml, then CredentialScan refuses a token-like value and RegistryCheck checks each language, toolchain and AI tool against the registry;\n  - FolderCheck runs, and a finished setup is reported with exit 0 and nothing written;\n  - UnattendedSummary prints the summary without its question, and a clash is refused;\n  - T2.07's SetupGeneration runs.\n- The replay errors and their exit code 2.\n- A Mermaid flowchart of that order, after [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md#main-flow).\n- How it is used: `hscaffold init --config harness.yaml`, run from the folder that holds the file.\n\nKeep what the README already says about the wizard, the summary, the generation and the resume. Link [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md), [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md), [BR-F1-06](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-06-no-credential-is-ever-written-to-harness-yaml.md), [D39](docs/specs/06-decisions/product/d39-toolchain-chosen-per-pack-in-the-wizard.md) and [I-T01-02](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md).\n\nThen redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/modules/setup`. Write in plain British English, with no em dash. Do not touch the container READMEs (src/hscaffold/README.md, src/hscaffold/modules/README.md), which the integration redraws.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K17",
    "title": "README and graph of commands: the --config option of init",
    "agent": "doc-writer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "src/hscaffold/commands/README.md",
      "src/hscaffold/commands/.graphify/graph.svg",
      "src/hscaffold/commands/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update src/hscaffold/commands/README.md for the `--config <file>` option of `hscaffold init`, in the shape of the root README (the `readme` skill, TKT-29). Cover:\n- InitCommand in commands/init/ now calls SetupLaunch of modules/setup/, which picks the wizard or the replay, and still holds no logic.\n- `hscaffold init --config harness.yaml` asks no question, with or without a terminal.\n- Its exit codes:\n  - 0 for a healthy replay, or a folder already set up from the file;\n  - 1 for a folder that holds a project, or a generation with problems;\n  - 2 for a refused file.\n\nLink [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md) and [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md). Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/commands`. Write in plain British English, with no em dash, and leave the container READMEs to the integration.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/commands` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "README and graph of tests/e2e: the replay suite",
    "agent": "doc-writer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "tests/e2e/README.md",
      "tests/e2e/.graphify/graph.svg",
      "tests/e2e/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update tests/e2e/README.md for the new suite tests/e2e/replays/, in the shape of the root README (the `readme` skill, TKT-29). Cover:\n- What the suite checks: acceptance criteria 1 to 7 of docs/tickets/T2.08/TICKET.md, run through the installed `hscaffold` console script with no terminal:\n  - the same bytes in two folders;\n  - the toolchain the file names;\n  - plain output and no question;\n  - the refusals with exit code 2, the token never printed;\n  - a folder that holds a project, with exit code 1;\n  - a second run that changes nothing.\n- How to run it: `uv run pytest tests/e2e/replays -n 2`. It skips when git is missing.\n- That byte-for-byte equality on Windows and macOS is judged by CI.\n\nKeep what the README says about the other suites. Link [UC-F1-08](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-08-replay-a-setup-from-harness-yaml.md), [FL-F1-02](docs/specs/02-functional/f01-project-setup/flows/fl-f1-02-replay-a-setup-in-ci.md) and [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md#measure). Then redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/e2e`. Write in plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/e2e` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
