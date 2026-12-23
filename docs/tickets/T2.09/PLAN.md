# 🎫 T2.09 plan: Resume of an interrupted setup

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [🗃️ E-F1-02 Setup step](../../specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md)
- [📝 UC-F1-09 Resume an interrupted setup](../../specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md)
- [📏 BR-F1-05 Each step can run again and skips what is done](../../specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)
- [📏 BR-F1-02 Every answer is saved in `harness.yaml`](../../specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)
- [📏 BR-F1-03 A replay asks no question](../../specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)
- [📏 BR-F1-04 `init` refuses a folder that holds a project](../../specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md)
- [📌 REQ-T01-03 Every command can run again and does nothing twice](../../specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md)
- [Reliability and repeatability](../../specs/05-non-functional/reliability-and-repeatability.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T2.09 builds the setup state of E-F1-02 and the resume of UC-F1-09 in 13 tasks over 7 waves. Wave 1 has six test-writer tasks: the step model, the state model, the atomic write, the state file, the step sequence (which also writes the scripted test runner and the shared test helpers) and the resume, whose tests import those helpers by their full paths, written at the same time. Each implementer then builds the layer its tests pin, bottom up. The Pydantic models SetupStep and SetupState go in src/hscaffold/models/setup/. The rest goes in src/hscaffold/modules/setup/: AtomicWrite (write to a temporary name, then rename, and remove leftovers), SetupStateFile (.hscaffold/setup.json), the abstract SetupStepRunner that T2.07's generation will implement, SetupSequence (records each step and marks it done only after its files are written, then removes the state at the end) and SetupResume (finds the state, refuses a changed harness.yaml, a damaged state or a finished setup, shows the steps, asks only in a terminal without --config, then plays the steps that are not done). A doc-writer task last updates the setup READMEs and their graphs.

The planner facts gave no prerequisite interface: T2.01 to T2.04, T2.10 and T2.11 are not committed. So the plan builds only on what is on develop: ContentDigest, ManifestFile, TerminalConsole, ConfirmPrompt, LineKind and the SE exception roots. It touches no pyproject.toml, uv.lock or container README.

The relayed /issue-plan P2 request was addressed to the coordinator; it asked nothing of this planner, and nothing in the plan was changed for it.

## 🧐 Assumptions

- The state file .hscaffold/setup.json, the engine version in the state, the refusals on a changed harness.yaml or a damaged state, and the absence of a dedicated resume option are Proposed in E-F1-02 and UC-F1-09: built as written.
- Sprints are ordering groups: the ticket records and reads steps through the interface the generation (T2.07) exposes and does not build the steps themselves.
- The Ctrl+C exit code 130 is Proposed in S-F1-04 and belongs to T2.07; this ticket only requires a stopped step to stay running for the next run.
- No duration measure is given for a resume, so none is fixed.
- S-F1-04 is listed under Screens touched because it is the screen of a resume, but the ticket changes no front end.
- check_ticket.py could not be run (no shell available in this session), so the ticket is unchecked by the script.
- The planner facts give no interface for T2.01 to T2.04, T2.10 or T2.11 (none is committed). So this ticket builds only on code already on develop: ContentDigest, ManifestFile, TerminalConsole, ConfirmPrompt, LineKind and the SE exception roots. It relies on no pack, adapter or generation of those tickets.
- This ticket owns the E-F1-02 model and the setup state file, as T2.06's TICKET.md says ('belongs to E-F1-02, which the roadmap gives to T2.09'). T2.07's generation records its steps through SetupSequence and implements the abstract SetupStepRunner.perform pinned here. This ticket builds no generation step itself, as TICKET.md's assumptions say.
- D37 puts Pydantic models in src/hscaffold/models/<domain>/<entity>/. So SetupStep and SetupState go in src/hscaffold/models/setup/ with their tests in tests/models/setup/, beside the src/hscaffold/modules/setup/ and tests/setup/ that TICKET.md names. models/lifecycle sets the precedent.
- The specifications fix no temporary file name. AtomicWrite pins it: '<name>.hscaffold-tmp' in the target's own folder. Leftovers are removed only for the files a step lists. T2.07's steps must write through AtomicWrite so that the resume finds their leftovers.
- A 'skipped' step is treated like 'done' on a resume: kept and not run again. E-F1-02 names only 'running' and 'failed' as treated as pending, and S-F1-04 shows the end state as 'every step done or skipped'.
- The setup state has no format-version key, because E-F1-02 lists none: only the steps, config-hash and the engine version (Proposed).
- config-hash is ContentDigest's 'sha256:<hex>' of harness.yaml's bytes, normalised for CRLF and a byte order mark, the hash the manifest already uses. A missing harness.yaml on a resume is refused like a changed one.
- UC-F1-09 fixes no exit code for its refusals. A damaged state, a changed harness.yaml and a finished setup end with code 1 (SEError's FAILURE), matching T2.08's reading of BR-F1-04. A step that fails again ends with 1, as UC-F1-09 states.
- The 'Resume the setup?' question defaults to yes ('[Y/n]' in UC-F1-09). With no terminal (ConfirmAnswer.UNATTENDED) or with --config, the resume goes on with no question (BR-F1-03). A no prints 'Nothing was changed.' and changes nothing (flow 4a).
- This ticket adds no `init` command class: the wizard (T2.05) and the replay (T2.08) own src/hscaffold/commands/ and call SetupResume.resume(). The criteria phrased as 'hscaffold init runs again' are tested through SetupResume with a real scripted runner on temporary folders.
- The state is removed by SetupSequence.play once every step is done or skipped, and .hscaffold/ is removed only when it is then empty. The 'verify' step and the done screen (S-F1-05) belong to T2.07.
- Only SEException from a runner is recorded as 'failed'. KeyboardInterrupt and other exceptions are not caught, so the step stays 'running' for the next run (S-F1-04, Ctrl+C). The exit code 130 belongs to T2.07.
- The relayed user request (/issue-plan P2) was addressed to the coordinator. It asks nothing of this planner, and nothing in the plan was changed for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07), [K09](#k09) | 2 of 2 |
| 3 | [K08](#k08) | 1 of 1 |
| 4 | [K10](#k10) | 1 of 1 |
| 5 | [K11](#k11) | 1 of 1 |
| 6 | [K12](#k12) | 1 of 1 |
| 7 | [K13](#k13) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the setup step model and its enums (E-F1-02) | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the setup state model (E-F1-02) | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests of the atomic write and the leftover removal (BR-F1-05) | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests of the setup state file .hscaffold/setup.json (E-F1-02, UC-F1-09) | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K05](#k05) Tests of the step sequence that records each step (BR-F1-05), with the scripted runner and the shared helpers | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests of the resume of an interrupted setup (UC-F1-09) | 🧪 test-writer | none | [K12](#k12) |
| 2 | [K07](#k07) Build the setup step model and its enums (E-F1-02) | 🐍 implementer | [K01](#k01) | [K08](#k08) |
| 2 | [K09](#k09) Build the atomic write and the leftover removal (BR-F1-05) | 🐍 implementer | [K03](#k03) | [K10](#k10) |
| 3 | [K08](#k08) Build the setup state model (E-F1-02) | 🐍 implementer | [K02](#k02), [K07](#k07) | [K10](#k10), [K13](#k13) |
| 4 | [K10](#k10) Build the setup state file .hscaffold/setup.json (E-F1-02) | 🐍 implementer | [K04](#k04), [K08](#k08), [K09](#k09) | [K11](#k11) |
| 5 | [K11](#k11) Build the step runner interface and the step sequence that records each step (BR-F1-05) | 🐍 implementer | [K05](#k05), [K10](#k10) | [K12](#k12) |
| 6 | [K12](#k12) Build the resume of an interrupted setup (UC-F1-09) | 🐍 implementer | [K06](#k06), [K11](#k11) | [K13](#k13) |
| 7 | [K13](#k13) READMEs and graphs of modules/setup and models/setup (TKT-29) | 📝 doc-writer | [K08](#k08), [K12](#k12) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the setup step model and its enums (E-F1-02)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the setup state model (E-F1-02)"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the atomic write and the leftover removal (BR-F1-05)"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the setup state file .hscaffold/setup.json (E-F1-02, UC-F1-09)"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the step sequence that records each step (BR-F1-05), with the scripted runner and the shared helpers"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of the resume of an interrupted setup (UC-F1-09)"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Build the setup step model and its enums (E-F1-02)"]:::implementer
    K09["K09 · 🐍 implementer<br/>Build the atomic write and the leftover removal (BR-F1-05)"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Build the setup state model (E-F1-02)"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Build the setup state file .hscaffold/setup.json (E-F1-02)"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Build the step runner interface and the step sequence that records each step (BR-F1-05)"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K12["K12 · 🐍 implementer<br/>Build the resume of an interrupted setup (UC-F1-09)"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K13["K13 · 📝 doc-writer<br/>READMEs and graphs of modules/setup and models/setup (TKT-29)"]:::doc_writer
  end
  K01 --> K07
  K03 --> K09
  K02 --> K08
  K07 --> K08
  K04 --> K10
  K08 --> K10
  K09 --> K10
  K05 --> K11
  K10 --> K11
  K06 --> K12
  K11 --> K12
  K08 --> K13
  K12 --> K13
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the setup step model and its enums (E-F1-02)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/models/setup/steps/test_enums.py`
- `tests/models/setup/steps/test_step.py`

**Done when:** Both files exist. `uv run ruff check tests/models/setup/steps` and `uv run ruff format --check tests/models/setup/steps` pass. `uv run pytest tests/models/setup/steps -n 2` fails only because hscaffold.models.setup.steps does not exist yet.

**Brief:**

Write the tests of the setup step model before the code exists. It is one row of the setup state: [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), governed by [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) (a running or failed step is treated as pending) and placed as [Repository layout](docs/specs/03-technical/repository-layout.md) and D37 say (models in src/hscaffold/models/&lt;domain>/&lt;entity>/).

- tests/models/setup/steps/test_enums.py: one TestEnums class that checks every member and value of SetupStepKind and SetupStepState (kebab-case values, D38).
- tests/models/setup/steps/test_step.py: one TestSetupStep class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), and tests of: the id rule ("git-init", "skeleton:python" and "harness:claude-code:project" accepted; "unknown:x", "skeleton:", "" and "skeleton:a b" refused with SESetupStepInvalidId); order 0 and True refused (SESetupStepInvalidOrder); files with a backslash, an absolute path, a ".." part, a duplicate or an empty string refused (SESetupStepInvalidFiles); a naive datetime refused, and an ISO string with "Z" accepted and kept in UTC (SESetupStepInvalidStartedAt, SESetupStepInvalidEndedAt); an empty reason refused (SESetupStepInvalidReason); the kebab keys "started-at" and "ended-at" read and written, and "started_at" refused; kind; needs_run() true for pending, running and failed only; is_finished() true for done and skipped only; each as_* transition and the fields it sets or clears, the original step unchanged (frozen).
- Use pytest.mark.parametrize for cases of one behaviour, and assert the specific exception. No mocks, no docstrings and no __init__.py. Name the tests as sentences.
- Follow AGENT.md, section Tests. Run `uv run ruff check` and `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Package hscaffold.models.setup (new, empty __init__.py), entity folder hscaffold.models.setup.steps (new, empty __init__.py).

Module hscaffold.models.setup.steps.enums (src/hscaffold/models/setup/steps/enums.py). Both are @unique StrEnum, sorted by name, with their members under Attributes:
- class SetupStepKind(StrEnum): CI = "ci", GIT_INIT = "git-init", HARNESS = "harness", MODULE = "module", SKELETON = "skeleton", VERIFY = "verify".
- class SetupStepState(StrEnum): DONE = "done", FAILED = "failed", PENDING = "pending", RUNNING = "running", SKIPPED = "skipped".

Package hscaffold.models.setup.steps.exceptions: grouped file exceptions/setup_step_exceptions.py, re-exported by exceptions/__init__.py in a sorted __all__. The base is SEInvalidSetupStepException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState, SESetupStepInvalidTitle.

Module hscaffold.models.setup.steps.step: class SetupStep(pydantic.BaseModel)
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), as hscaffold.models.managed.manifests.manifest.Manifest. Keys are read and written in kebab-case only.
- ClassVar ORDER_MIN: int = 1.
- Fields, with the key in the file in brackets:
  - id: str ["id"]. Stripped. Either "&lt;kind>" or "&lt;kind>:&lt;name>", where &lt;kind> is a SetupStepKind value and &lt;name> (all the text after the first colon, which may hold more colons, as in "harness:claude-code:project") is non-empty and holds no whitespace. Anything else raises SESetupStepInvalidId.
  - title: str ["title"]. Stripped and non-empty, else SESetupStepInvalidTitle.
  - order: int ["order"]. An int, not a bool, >= ORDER_MIN, else SESetupStepInvalidOrder.
  - state: SetupStepState ["state"]. A SetupStepState or one of its values, else SESetupStepInvalidState.
  - files: List[str] ["files"]. A list, possibly empty, of stripped, non-empty, unique, relative POSIX paths: no backslash, no leading "/", no drive such as "C:", and no "." or ".." part. Anything else raises SESetupStepInvalidFiles.
  - started_at: Optional[datetime] ["started-at"] = None. None, a timezone-aware datetime, or an ISO 8601 string with "Z" or an offset, converted to UTC. A naive datetime or any other value raises SESetupStepInvalidStartedAt.
  - ended_at: Optional[datetime] ["ended-at"] = None. The same rule, raising SESetupStepInvalidEndedAt.
  - reason: Optional[str] ["reason"] = None. None, or a stripped non-empty string, else SESetupStepInvalidReason.
- Validators are validate_&lt;field>, mode="before", with no @classmethod. Each raises its own exception with the message "Invalid &lt;key>: {value!r}." then "Must be ...".
- Public members. A model never logs:
  - kind (property) -> SetupStepKind: the kind before the first colon of id.
  - needs_run() -> bool: True when state is PENDING, RUNNING or FAILED.
  - is_finished() -> bool: True when state is DONE or SKIPPED.
  - as_pending() -> SetupStep: a new step in state PENDING, with started_at, ended_at and reason None and the other fields kept.
  - as_running(at: datetime) -> SetupStep: state RUNNING, started_at=at, ended_at and reason None.
  - as_done(at: datetime) -> SetupStep: state DONE, ended_at=at, reason None, started_at kept.
  - as_failed(at: datetime, reason: str) -> SetupStep: state FAILED, ended_at=at, reason=reason.
  - as_skipped(at: datetime, reason: str) -> SetupStep: state SKIPPED, ended_at=at, reason=reason.
  - Each as_* method builds the new step with model_validate on the dumped data, so the validators and their exceptions apply.
- model_dump(mode="json", by_alias=True, exclude_none=True) gives kebab keys and UTC timestamps written with a trailing "Z", such as "2026-12-03T10:00:00Z".

### <a id="k02"></a>K02: Tests of the setup state model (E-F1-02)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/models/setup/states/test_state.py`

**Done when:** The file exists. `uv run ruff check tests/models/setup/states` and `uv run ruff format --check tests/models/setup/states` pass. `uv run pytest tests/models/setup/states -n 2` fails only because hscaffold.models.setup.states does not exist yet.

**Brief:**

Write the tests of the setup state model before the code exists. It is the list of steps kept while a setup is under way, with config-hash (the hash of harness.yaml at the confirmation) and the engine version: [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md). Placement follows [Repository layout](docs/specs/03-technical/repository-layout.md) and D37.

- tests/models/setup/states/test_state.py: one TestSetupState class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also test the following:
  - a config-hash without the "sha256:" prefix, in upper case or of the wrong length is refused (SESetupStateInvalidConfigHash);
  - an empty engine-version is refused (SESetupStateInvalidEngineVersion);
  - an empty list of steps, or steps that are no list, are refused (SESetupStateInvalidSteps);
  - duplicate ids are refused (SESetupStateDuplicateId), and so are duplicate orders (SESetupStateDuplicateOrder);
  - ordered_steps() sorts by order;
  - step() finds a step or gives None;
  - with_step() replaces a step by its id and leaves the original state unchanged, and an unknown id raises SESetupStateUnknownStep;
  - steps_to_run() holds the pending, running and failed steps in order, and leaves out the done and skipped ones;
  - first_to_run() gives the first of them;
  - is_complete() holds only when every step is done or skipped.
- Build steps with hscaffold.models.setup.steps.step.SetupStep, which another task builds at the same time: its fields are id, title, order, state, files, started_at ["started-at"], ended_at ["ended-at"] and reason, and it validates by alias. Use valid hashes such as "sha256:" + 64 "a". Use parametrize for cases of one behaviour, assert the specific exception, and write no mocks, no docstrings and no __init__.py.

Interface (the tests and the code meet on it): Entity folder hscaffold.models.setup.states (new, empty __init__.py). It builds on hscaffold.models.setup.steps.step.SetupStep and hscaffold.models.setup.steps.enums.SetupStepState:
- SetupStep is a frozen model with kebab keys. Its fields are id, title, order, state, files, started_at ["started-at"], ended_at ["ended-at"] and reason.
- SetupStep.needs_run() -> bool is True for pending, running and failed. SetupStep.is_finished() -> bool is True for done and skipped.

Package hscaffold.models.setup.states.exceptions: grouped file exceptions/setup_state_exceptions.py, re-exported in a sorted __all__. The base is SEInvalidSetupStateException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep.

Module hscaffold.models.setup.states.state: class SetupState(pydantic.BaseModel)
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True).
- ClassVar CONFIG_HASH_PREFIX: str = "sha256:". ClassVar CONFIG_HASH_HEX_LENGTH: int = 64.
- Fields:
  - config_hash: str ["config-hash"]. "sha256:" followed by exactly 64 lowercase hexadecimal characters, the format of hscaffold.managed.digests.digest.ContentDigest. Else SESetupStateInvalidConfigHash.
  - engine_version: str ["engine-version"]. Stripped and non-empty, else SESetupStateInvalidEngineVersion.
  - steps: List[SetupStep] ["steps"]. A non-empty list, else SESetupStateInvalidSteps.
- Validators are validate_&lt;field>, mode="before", with no @classmethod. Each raises its own exception with the message "Invalid &lt;key>: {value!r}." then "Must be ...".
- @model_validator(mode="after") validate_unique_steps: two steps with one id raise SESetupStateDuplicateId, and two with one order raise SESetupStateDuplicateOrder.
- Public methods. A model never logs:
  - ordered_steps() -> List[SetupStep]: the steps sorted by order.
  - step(step_id: str) -> Optional[SetupStep]: the step with that id, or None.
  - with_step(step: SetupStep) -> SetupState: a new state in which the step with the same id is replaced. Raises SESetupStateUnknownStep when no step has that id.
  - steps_to_run() -> List[SetupStep]: the steps whose needs_run() is True, sorted by order.
  - first_to_run() -> Optional[SetupStep]: the first of steps_to_run(), or None.
  - is_complete() -> bool: True when every step is_finished().

### <a id="k03"></a>K03: Tests of the atomic write and the leftover removal (BR-F1-05)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/setup/atomic_writes/test_atomic_write.py`

**Done when:** The file exists. `uv run ruff check tests/setup/atomic_writes` and `uv run ruff format --check tests/setup/atomic_writes` pass. `uv run pytest tests/setup/atomic_writes -n 2` fails only because hscaffold.modules.setup.atomic_writes does not exist yet.

**Brief:**

Write the tests of AtomicWrite before the code exists. It writes a file to a temporary name and renames it, so that a file is whole or absent, and it removes the leftover temporary files of an interrupted step. This applies [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) ("A step writes a file in place and is killed halfway: Fails: files are written to a temporary name and renamed"), [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) step 5 (leftover temporary files removed) and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md).

- tests/setup/atomic_writes/test_atomic_write.py: one TestAtomicWrite class, run on tmp_path. Cover the following:
  - temporary_path is in the target's folder and ends with ".hscaffold-tmp";
  - write creates the missing folders, writes the exact bytes, leaves no temporary file and returns True;
  - a second write of the same bytes returns False and does not change the file's mtime_ns;
  - writing new bytes replaces the old ones;
  - when the target's folder cannot be created (a regular file stands where the folder should be), write raises SEAtomicWriteUnwritable naming the target and leaves no temporary file;
  - remove_leftovers removes only the temporary files of the listed paths, returns them in the order of the list, ignores paths with no leftover and leaves the targets and every other file untouched.
- Use real files, no mocks, no docstrings and no __init__.py. Name the tests as sentences.

Interface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.atomic_writes (new, empty __init__.py).

Package hscaffold.modules.setup.atomic_writes.exceptions: grouped file exceptions/atomic_write_errors.py, re-exported in a sorted __all__. The base is SEAtomicWriteError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable.

Module hscaffold.modules.setup.atomic_writes.atomic_write: class AtomicWrite
- ClassVar TEMPORARY_SUFFIX: str = ".hscaffold-tmp".
- __init__(self, logger: Optional[Logger] = None) -> None stores self.logger = logger if logger else getLogger(__name__).
- temporary_path(self, target: Path) -> Path: target.with_name(target.name + TEMPORARY_SUFFIX), in the same folder as target.
- write(self, target: Path, content: bytes) -> bool:
  - When target is already a file holding exactly content, it leaves the file untouched and returns False.
  - Else it creates the missing parent folders, writes content to temporary_path(target), replaces target with it through os.replace, and returns True.
  - On an OSError it removes the temporary file if there is one and raises SEAtomicWriteUnwritable, whose cause names target. Target is never left half-written.
- remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:
  - For each relative POSIX path in files, it removes temporary_path(root / path) when that file exists.
  - It returns the removed paths in the order of files and leaves every other file untouched.
  - An OSError while removing raises SEAtomicWriteLeftoverStuck, whose cause names the path.
- It logs only paths and counts, never content: DEBUG for the steps, INFO for what was written or removed, ERROR before each raise.

### <a id="k04"></a>K04: Tests of the setup state file .hscaffold/setup.json (E-F1-02, UC-F1-09)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/setup/states/test_state_file.py`

**Done when:** The file exists. `uv run ruff check tests/setup/states` and `uv run ruff format --check tests/setup/states` pass. `uv run pytest tests/setup/states -n 2` fails only because hscaffold.modules.setup.states does not exist yet.

**Brief:**

Write the tests of SetupStateFile before the code exists. It is the one class that reads, writes and removes .hscaffold/setup.json, as JSON in UTF-8 written to a temporary name and renamed after each change. A file that does not parse is refused and named with its line. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (Where it is stored, Format and validation) and in the error flows of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md). It is removed at the end so that two setups leave identical folders ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).

- tests/setup/states/test_state_file.py: one TestSetupStateFile class, run on tmp_path. Cover the following:
  - location is &lt;root>/.hscaffold/setup.json;
  - read gives None with no file;
  - save then read round-trips a state whose steps are given out of order, and save returns the path;
  - to_json has sorted keys, kebab keys ("config-hash", "engine-version", "started-at"), steps sorted by order, no null value and one final "\n";
  - save leaves no "setup.json.hscaffold-tmp";
  - a file that is not JSON raises SESetupStateFileUnparsable, whose cause holds the path and "line";
  - valid JSON with a bad field, such as a config-hash "md5:x", raises SESetupStateFileInvalid, whose cause starts with the path;
  - a file that is not UTF-8 raises SESetupStateFileUnreadable;
  - a folder in place of .hscaffold raises SESetupStateFileUnwritable on save;
  - remove deletes setup.json and a leftover setup.json.hscaffold-tmp, and returns True;
  - remove deletes .hscaffold/ when it is then empty, but keeps it, with its other files such as manifest.json, when it is not;
  - remove returns False with no file.
- Build the states with hscaffold.models.setup.states.state.SetupState and hscaffold.models.setup.steps.step.SetupStep, which other tasks build (kebab keys: "config-hash", "engine-version", "steps"; a step has "id", "title", "order", "state" and "files"). Write no mocks, no docstrings and no __init__.py.

Interface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.states (new, empty __init__.py). It uses:
- hscaffold.models.setup.states.state.SetupState: fields config_hash ["config-hash"], engine_version ["engine-version"] and steps; method ordered_steps().
- hscaffold.models.setup.states.exceptions.SEInvalidSetupStateException and hscaffold.models.setup.steps.exceptions.SEInvalidSetupStepException.
- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX ".hscaffold-tmp", temporary_path(target) -> Path, and write(target, content) -> bool, which raises SEAtomicWriteUnwritable from hscaffold.modules.setup.atomic_writes.exceptions.

Package hscaffold.modules.setup.states.exceptions: grouped file exceptions/setup_state_file_errors.py, re-exported in a sorted __all__. The base is SESetupStateFileError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable.

Module hscaffold.modules.setup.states.state_file: class SetupStateFile
- ClassVar FOLDER_NAME: str = ".hscaffold". ClassVar FILE_NAME: str = "setup.json".
- __init__(self, logger: Optional[Logger] = None) -> None. Attributes: atomic_write (AtomicWrite(), built without a logger) and logger.
- location(self, project_root: Path) -> Path: project_root / ".hscaffold" / "setup.json".
- exists(self, project_root: Path) -> bool: whether that file exists.
- read(self, project_root: Path) -> Optional[SetupState]: None when the file does not exist, else parse(location(project_root)).
- parse(self, path: Path) -> SetupState. Every cause holds the path. It raises:
  - SESetupStateFileUnreadable when path is a folder, cannot be read or is not UTF-8;
  - SESetupStateFileUnparsable when the text is not JSON, with the cause "Cannot parse {path} at line {lineno}, column {colno}.";
  - SESetupStateFileInvalid on an SEInvalidSetupStateException, an SEInvalidSetupStepException or a pydantic ValidationError, with a cause that starts with the path and names the field.
- to_json(self, state: SetupState) -> str: model_dump(mode="json", by_alias=True, exclude_none=True) with the steps sorted by order, then json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n".
- save(self, state: SetupState, project_root: Path) -> Path: writes to_json(state), encoded as UTF-8, through AtomicWrite.write (a temporary name, then a rename), creating .hscaffold/ if needed, and returns the path. SEAtomicWriteUnwritable becomes SESetupStateFileUnwritable, raised from the error.
- remove(self, project_root: Path) -> bool:
  - It removes setup.json and its leftover setup.json.hscaffold-tmp, then removes the .hscaffold/ folder only when it is empty.
  - It returns True when setup.json existed.
  - An OSError raises SESetupStateFileUnwritable.
- It logs only paths and type names, never the file's text.

### <a id="k05"></a>K05: Tests of the step sequence that records each step (BR-F1-05), with the scripted runner and the shared helpers

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/setup/scripted_runner.py`
- `tests/setup/helpers.py`
- `tests/setup/sequences/test_sequence.py`
- `tests/setup/sequences/state_reading_runner.py`

**Done when:** The three files exist. `uv run ruff check tests/setup` and `uv run ruff format --check tests/setup/scripted_runner.py tests/setup/helpers.py tests/setup/sequences` pass. `uv run pytest tests/setup/sequences -n 2` fails only because hscaffold.modules.setup.sequences or hscaffold.modules.setup.step_runners does not exist yet.

**Brief:**

Write the tests of SetupSequence before the code exists. It saves the setup state, runs the steps not done in order, and records each step running before it starts and done only after all its files are written. A running or failed step is redone from its start after its leftover temporary files are removed, a done step is never run again, and the state is removed once every step is done or skipped. This applies [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), the Lifecycle of [E-F1-02](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), step 5 and alternative flow 5a of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), and NFR-REL-01 and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md).

Also write two shared test files, which the resume tests of another task import by their full paths:
- tests/setup/scripted_runner.py, class ScriptedStepRunner(SetupStepRunner), a real runner that writes real files:
  - __init__(self, kill_at: Optional[str] = None, kill_after_files: bool = False, fail_at: Optional[str] = None, skip: Optional[Dict[str, str]] = None) -> None. Attribute performed: List[str], the step ids passed to perform, in order.
  - content(self, step: SetupStep, path: str) -> bytes: f"{step.id} {path}\n".encode("utf-8").
  - perform(self, step: SetupStep, project_root: Path) -> Optional[str], in this order:
    - it appends step.id to performed;
    - when step.id is in skip, it returns the reason;
    - when step.id == fail_at, it raises SEAtomicWriteUnwritable("Cannot write {first file}.", "Fix the permission, then run hscaffold init again.");
    - when step.id == kill_at and not kill_after_files, it writes the first half of the first file's content to AtomicWrite().temporary_path(project_root / first file), or writes nothing when the step has no file, and raises KeyboardInterrupt;
    - otherwise it writes each file with AtomicWrite().write(project_root / path, content), raises KeyboardInterrupt after the files when step.id == kill_at, and returns None.
- tests/setup/helpers.py:
  - CONFIG_TEXT, a few lines of harness.yaml text;
  - write_config(root: Path) -> Path, which writes harness.yaml;
  - setup_steps() -> List[SetupStep], five pending steps: 1 "git-init" (title "Git repository", no file), 2 "skeleton:python" ("pyproject.toml", "src/app/__init__.py"), 3 "module:tickets" ("docs/tickets/README.md"), 4 "harness:claude-code:project" ("CLAUDE.md"), 5 "verify" (no file);
  - tree(root: Path) -> Dict[str, bytes], every file below root by POSIX path, for byte-for-byte comparisons.

tests/setup/sequences/test_sequence.py: one TestSetupSequence class, run on tmp_path. Cover the following:
- begin saves a state whose config-hash is ContentDigest().of_file(harness.yaml) and whose steps are all pending;
- begin without harness.yaml raises SESetupSequenceConfigUnreadable;
- an uninterrupted play performs the five steps in order, writes every file and removes .hscaffold/setup.json and the empty .hscaffold/;
- a kill (KeyboardInterrupt) during step 3 leaves steps 1 and 2 done and step 3 running in the saved state, and the next play performs only steps 3, 4 and 5, removes the leftover temporary file, and ends with tree() equal to the uninterrupted run's;
- a kill after step 3 wrote its files but before it was recorded: the next play runs step 3 again and the bytes equal the uninterrupted run's;
- a failure at step 3 records it failed with the error's cause as reason, keeps steps 1 and 2 done, raises SESetupSequenceStepFailed (EXIT_CODE 1, the cause naming the step) and leaves no temporary file;
- a skipped step is recorded skipped with its reason and is not performed again on a later play;
- a step is still running in the saved state while perform runs (check it from a runner subclass defined in the test, or by reading the state after a kill);
- a fixed clock gives the started-at and ended-at written.

Write no mocks, no docstrings and no __init__.py.

Interface (the tests and the code meet on it): Entity folders hscaffold.modules.setup.step_runners and hscaffold.modules.setup.sequences, each new with an empty __init__.py. They use:
- hscaffold.models.setup.steps.step.SetupStep: id, title, order, files, needs_run(), as_pending(), as_running(at), as_done(at), as_failed(at, reason), as_skipped(at, reason).
- hscaffold.models.setup.states.state.SetupState(config_hash, engine_version, steps): with_step(step), steps_to_run(), is_complete(), ordered_steps().
- hscaffold.modules.setup.states.state_file.SetupStateFile: location(root), read(root), save(state, root) -> Path raising SESetupStateFileUnwritable, remove(root) -> bool.
- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX ".hscaffold-tmp", temporary_path(target), write(target, content) -> bool, remove_leftovers(root, files) -> List[Path] raising SEAtomicWriteLeftoverStuck.
- hscaffold.managed.digests.digest.ContentDigest: of_file(path) -> str, "sha256:&lt;64 hex>".
- hscaffold.exceptions.SEException: attributes cause and action.

Module hscaffold.modules.setup.step_runners.step_runner: class SetupStepRunner(ABC)
- @abstractmethod perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
  - It writes every file of step, each through AtomicWrite.write, so that a file is whole or absent.
  - It returns None when the step is done, or the reason (str) when the step does not apply and is skipped.
  - It raises an SEException subclass when it fails.
  - It is the interface the generation of T2.07 implements.

Package hscaffold.modules.setup.sequences.exceptions: grouped file exceptions/setup_sequence_errors.py, re-exported in a sorted __all__. The base is SESetupSequenceError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupSequenceConfigUnreadable, SESetupSequenceStepFailed.

Module hscaffold.modules.setup.sequences.sequence: class SetupSequence
- ClassVar CONFIG_FILE: str = "harness.yaml".
- __init__(self, project_root: Path, runner: SetupStepRunner, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None.
  - Attributes: project_root, runner, clock (a callable returning datetime.now(UTC) when None), state_file (SetupStateFile()), atomic_write (AtomicWrite()), digest (ContentDigest()) and logger. The three objects are built without a logger.
- config_hash(self) -> str: ContentDigest.of_file(project_root / "harness.yaml"). An OSError raises SESetupSequenceConfigUnreadable naming the file.
- begin(self, steps: Sequence[SetupStep], engine_version: str) -> SetupState: builds SetupState(config_hash=config_hash(), engine_version, steps), saves it with SetupStateFile.save(state, project_root) and returns it. It raises SESetupSequenceConfigUnreadable, SESetupStateFileUnwritable and the model exceptions of SetupState.
- play(self, state: SetupState) -> SetupState:
  - For each step of state.steps_to_run(), in order:
    1. it removes the leftover temporary files of step.files with AtomicWrite.remove_leftovers(project_root, step.files);
    2. it records the step as_pending().as_running(clock()) with with_step, and saves the state;
    3. it calls runner.perform(running step, project_root);
    4. only after perform returns, it records the step as_done(clock()), or as_skipped(clock(), reason) when perform returned a reason, and saves the state.
  - A step already done or skipped is never passed to the runner.
  - When perform raises an SEException, it records the step as_failed(clock(), error.cause), saves the state, logs at ERROR, and raises SESetupSequenceStepFailed from the error. Its cause names the step's order and title and the error's cause, and its action is the error's action.
  - Any other exception, KeyboardInterrupt included, is not caught, so the step stays running in the saved state.
  - When state.is_complete(), it removes the state with SetupStateFile.remove(project_root) and returns the final state.

### <a id="k06"></a>K06: Tests of the resume of an interrupted setup (UC-F1-09)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/setup/resumes/test_resume.py`
- `tests/setup/resumes/test_enums.py`
- `tests/modules/setup/resumes/test_enums.py`

**Done when:** Both files exist. `uv run ruff check tests/setup/resumes` and `uv run ruff format --check tests/setup/resumes` pass. `uv run pytest tests/setup/resumes -n 2` fails only because hscaffold.modules.setup.resumes (or a module it imports that is still to be built, tests.setup.helpers and tests.setup.scripted_runner included) does not exist yet.

**Brief:**

Write the tests of SetupResume before the code exists. It is the flow of [UC-F1-09 Resume an interrupted setup](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), which covers the acceptance criteria of TICKET.md:
- AC1: a run killed during the third step skips the first two on the next run and ends byte for byte like an uninterrupted run ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md));
- AC2: a running or failed step is rerun from its start after its leftovers are removed;
- AC3: a step that wrote its files but was not recorded is rerun with the same bytes;
- AC4: a finished setup (no state but a manifest) is refused and no file changes ([BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md));
- AC5: a changed harness.yaml ([BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)) or a damaged state stops the run, names the file and writes nothing;
- AC6: with no terminal, or with --config, the resume asks nothing ([BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md));
- AC7: the state is removed at the end.

The lines shown follow the Resume state of [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md).

- tests/setup/resumes/test_enums.py: one TestEnums class for ResumeOutcome.
- tests/setup/resumes/test_resume.py: one TestSetupResume class, run on tmp_path, with real consoles: TerminalConsole(probe=TtyProbe(answers, interactive)) from tests.lifecycle.tty.TtyProbe, whose .output is a StringIO. Use the helpers that another task writes at the same time, imported by their full paths (they may be absent from your worktree; write against the signatures below):
  - tests.setup.scripted_runner.ScriptedStepRunner(kill_at=None, kill_after_files=False, fail_at=None, skip=None), with performed: List[str]. Its perform writes f"{step.id} {path}\n" through AtomicWrite, kills (KeyboardInterrupt) at kill_at, either after a half-written temporary file or after all the files when kill_after_files, and raises SEAtomicWriteUnwritable at fail_at.
  - tests.setup.helpers: write_config(root) -> Path, setup_steps() -> List[SetupStep] (five steps: git-init, skeleton:python, module:tickets, harness:claude-code:project, verify), tree(root) -> Dict[str, bytes].
  - Interrupt a run with SetupSequence(root, ScriptedStepRunner(kill_at=...)): begin(setup_steps(), "1.0.0") then play() inside pytest.raises(KeyboardInterrupt). Then resume with a new SetupResume and a fresh ScriptedStepRunner.
- Cover the following:
  - AC1 to AC3 and AC7, comparing tree() with that of an uninterrupted run in another tmp folder, and checking performed;
  - a failed step is rerun on resume;
  - a step that fails again raises SESetupSequenceStepFailed with exit code 1;
  - no state and no manifest gives ResumeOutcome.NO_SETUP with the folder unchanged;
  - no state but .hscaffold/manifest.json raises SESetupResumeFinished with tree() unchanged;
  - an edited harness.yaml raises SESetupResumeConfigChanged, whose cause names harness.yaml, with tree() unchanged and nothing performed;
  - a setup.json that is not JSON raises SESetupResumeStateDamaged, whose cause names setup.json and the line, with tree() unchanged;
  - the answer "n" gives DECLINED, prints "Nothing was changed." and leaves tree() unchanged;
  - an interactive console with an empty answer (Enter) resumes;
  - a non-interactive console resumes without printing "Resume the setup?", and so does config_given=True on an interactive console;
  - show() prints "Resuming a setup that stopped at step 3.", "1 Git repository: already done, skipped." and "3 ...: will run.".
- Write no mocks, no docstrings and no __init__.py.

Interface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.resumes (new, empty __init__.py). It uses:
- hscaffold.modules.setup.sequences.sequence.SetupSequence(project_root, runner, clock=None): config_hash() -> str, begin(steps, engine_version) -> SetupState, play(state) -> SetupState, which raises hscaffold.modules.setup.sequences.exceptions.SESetupSequenceStepFailed and removes the state when every step is done or skipped.
- hscaffold.modules.setup.step_runners.step_runner.SetupStepRunner.
- hscaffold.modules.setup.states.state_file.SetupStateFile: read(root) -> Optional[SetupState], location(root). Its errors come from hscaffold.modules.setup.states.exceptions: SESetupStateFileError and its subclasses.
- hscaffold.models.setup.states.state.SetupState: config_hash, ordered_steps(), first_to_run().
- hscaffold.models.setup.steps.step.SetupStep: order, title, state, reason, needs_run(), is_finished(). hscaffold.models.setup.steps.enums.SetupStepState.
- hscaffold.managed.manifests.manifest_file.ManifestFile: location(scope_root) -> Path, the file .hscaffold/manifest.json.
- hscaffold.terminal.consoles.console.TerminalConsole: line(kind: LineKind, text: str), and probe.is_interactive().
- hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default=True).ask() -> hscaffold.terminal.prompts.enums.ConfirmAnswer, which is YES, NO, or UNATTENDED when no terminal can answer.
- hscaffold.terminal.themes.enums.LineKind: DONE, INFORMATION, SKIPPED, WAITING.

Module hscaffold.modules.setup.resumes.enums: @unique class ResumeOutcome(StrEnum): DECLINED = "declined", NO_SETUP = "no-setup", RESUMED = "resumed".

Package hscaffold.modules.setup.resumes.exceptions: grouped file exceptions/setup_resume_errors.py, re-exported in a sorted __all__. The base is SESetupResumeError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE (1). Its subclasses, sorted: SESetupResumeConfigChanged, SESetupResumeFinished, SESetupResumeStateDamaged.

Module hscaffold.modules.setup.resumes.resume: class SetupResume
- ClassVar CONFIG_FILE: str = "harness.yaml". ClassVar CONFIG_OPTION: str = "--config". ClassVar QUESTION: str = "Resume the setup?".
- __init__(self, project_root: Path, runner: SetupStepRunner, config_given: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None.
  - Attributes: project_root, runner, config_given, console (TerminalConsole() when None), state_file (SetupStateFile()), manifest_file (ManifestFile()), sequence (SetupSequence(project_root, runner)) and logger. Nothing is built with a logger.
- find(self) -> Optional[SetupState]: SetupStateFile.read(project_root). Any SESetupStateFileError becomes SESetupResumeStateDamaged, raised from the error. Its cause keeps the state file's path and, for a JSON error, the line. Its action says to remove .hscaffold/setup.json to start the setup over.
- check_config(self, state: SetupState) -> None: raises SESetupResumeConfigChanged, whose cause names project_root / "harness.yaml", when that file is missing or when sequence.config_hash() differs from state.config_hash. Its action says to restore the file or to remove .hscaffold/setup.json to start over. It writes nothing.
- show(self, state: SetupState) -> None:
  - First console.line(LineKind.INFORMATION, f"Resuming a setup that stopped at step {n}."), where n is the order of state.first_to_run().
  - Then one line per step of state.ordered_steps(): a done step gives LineKind.DONE f"{order} {title}: already done, skipped.", a skipped step gives LineKind.SKIPPED f"{order} {title}: skipped.", and any other step gives LineKind.WAITING f"{order} {title}: will run.".
- confirm(self) -> bool: True, with no question and nothing read, when config_given. Else ConfirmPrompt(console, QUESTION, CONFIG_OPTION, default=True).ask(): YES and UNATTENDED (no terminal) give True, and NO gives False.
- resume(self) -> ResumeOutcome:
  - state = find().
  - With no state, it raises SESetupResumeFinished naming the folder when manifest_file.location(project_root) exists (BR-F1-04). Otherwise it returns NO_SETUP and writes nothing.
  - With a state, it calls check_config(state), show(state) and confirm(). On a refusal it prints console.line(LineKind.INFORMATION, "Nothing was changed.") and returns DECLINED with no file changed. Otherwise it calls sequence.play(state), which removes the state at the end, and returns RESUMED.
  - SESetupResumeStateDamaged, SESetupResumeConfigChanged and SESetupResumeFinished are raised before any file is written. SESetupSequenceStepFailed passes through. Each refusal is logged at ERROR before it is raised.

### <a id="k07"></a>K07: Build the setup step model and its enums (E-F1-02)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/setup/__init__.py`
- `src/hscaffold/models/setup/steps/__init__.py`
- `src/hscaffold/models/setup/steps/enums.py`
- `src/hscaffold/models/setup/steps/step.py`
- `src/hscaffold/models/setup/steps/exceptions/__init__.py`
- `src/hscaffold/models/setup/steps/exceptions/setup_step_exceptions.py`

**Done when:** `uv run pytest tests/models/setup/steps -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/models/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/models/setup.

**Brief:**

Build the Pydantic model of one setup step and its enums, as the interface pins them, so that tests/models/setup/steps/ passes. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (Fields, Lifecycle) and [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md). Placed as [Repository layout](docs/specs/03-technical/repository-layout.md) and D37 say.

- Follow AGENT.md, sections Pydantic models, Exceptions, File shape, Docstrings and Typing. Copy the shape of src/hscaffold/models/managed/manifests/manifest.py: kebab aliases, frozen, validators named validate_&lt;field> in mode="before" with no @classmethod, and the message "Invalid &lt;key>: {value!r}." then "Must be ...".
- The models layer imports only hscaffold.models and hscaffold.exceptions, and never logs.
- The exceptions sit in exceptions/setup_step_exceptions.py, with SEInvalidSetupStepException first and the others sorted after it, re-exported by exceptions/__init__.py in a sorted __all__.
- The enums are in enums.py, sorted by name, each with @unique and its members under Attributes:.
- The __init__.py files are empty but for `from __future__ import annotations` where the package needs it, as the other models packages do.
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Package hscaffold.models.setup (new, empty __init__.py), entity folder hscaffold.models.setup.steps (new, empty __init__.py).

Module hscaffold.models.setup.steps.enums (src/hscaffold/models/setup/steps/enums.py). Both are @unique StrEnum, sorted by name, with their members under Attributes:
- class SetupStepKind(StrEnum): CI = "ci", GIT_INIT = "git-init", HARNESS = "harness", MODULE = "module", SKELETON = "skeleton", VERIFY = "verify".
- class SetupStepState(StrEnum): DONE = "done", FAILED = "failed", PENDING = "pending", RUNNING = "running", SKIPPED = "skipped".

Package hscaffold.models.setup.steps.exceptions: grouped file exceptions/setup_step_exceptions.py, re-exported by exceptions/__init__.py in a sorted __all__. The base is SEInvalidSetupStepException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState, SESetupStepInvalidTitle.

Module hscaffold.models.setup.steps.step: class SetupStep(pydantic.BaseModel)
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), as hscaffold.models.managed.manifests.manifest.Manifest. Keys are read and written in kebab-case only.
- ClassVar ORDER_MIN: int = 1.
- Fields, with the key in the file in brackets:
  - id: str ["id"]. Stripped. Either "&lt;kind>" or "&lt;kind>:&lt;name>", where &lt;kind> is a SetupStepKind value and &lt;name> (all the text after the first colon, which may hold more colons, as in "harness:claude-code:project") is non-empty and holds no whitespace. Anything else raises SESetupStepInvalidId.
  - title: str ["title"]. Stripped and non-empty, else SESetupStepInvalidTitle.
  - order: int ["order"]. An int, not a bool, >= ORDER_MIN, else SESetupStepInvalidOrder.
  - state: SetupStepState ["state"]. A SetupStepState or one of its values, else SESetupStepInvalidState.
  - files: List[str] ["files"]. A list, possibly empty, of stripped, non-empty, unique, relative POSIX paths: no backslash, no leading "/", no drive such as "C:", and no "." or ".." part. Anything else raises SESetupStepInvalidFiles.
  - started_at: Optional[datetime] ["started-at"] = None. None, a timezone-aware datetime, or an ISO 8601 string with "Z" or an offset, converted to UTC. A naive datetime or any other value raises SESetupStepInvalidStartedAt.
  - ended_at: Optional[datetime] ["ended-at"] = None. The same rule, raising SESetupStepInvalidEndedAt.
  - reason: Optional[str] ["reason"] = None. None, or a stripped non-empty string, else SESetupStepInvalidReason.
- Validators are validate_&lt;field>, mode="before", with no @classmethod. Each raises its own exception with the message "Invalid &lt;key>: {value!r}." then "Must be ...".
- Public members. A model never logs:
  - kind (property) -> SetupStepKind: the kind before the first colon of id.
  - needs_run() -> bool: True when state is PENDING, RUNNING or FAILED.
  - is_finished() -> bool: True when state is DONE or SKIPPED.
  - as_pending() -> SetupStep: a new step in state PENDING, with started_at, ended_at and reason None and the other fields kept.
  - as_running(at: datetime) -> SetupStep: state RUNNING, started_at=at, ended_at and reason None.
  - as_done(at: datetime) -> SetupStep: state DONE, ended_at=at, reason None, started_at kept.
  - as_failed(at: datetime, reason: str) -> SetupStep: state FAILED, ended_at=at, reason=reason.
  - as_skipped(at: datetime, reason: str) -> SetupStep: state SKIPPED, ended_at=at, reason=reason.
  - Each as_* method builds the new step with model_validate on the dumped data, so the validators and their exceptions apply.
- model_dump(mode="json", by_alias=True, exclude_none=True) gives kebab keys and UTC timestamps written with a trailing "Z", such as "2026-12-03T10:00:00Z".

### <a id="k09"></a>K09: Build the atomic write and the leftover removal (BR-F1-05)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/atomic_writes/__init__.py`
- `src/hscaffold/modules/setup/atomic_writes/atomic_write.py`
- `src/hscaffold/modules/setup/atomic_writes/exceptions/__init__.py`
- `src/hscaffold/modules/setup/atomic_writes/exceptions/atomic_write_errors.py`

**Done when:** `uv run pytest tests/setup/atomic_writes -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup/atomic_writes` pass, and `uv run mypy src/hscaffold` reports no error in that folder.

**Brief:**

Build AtomicWrite as the interface pins it, so that tests/setup/atomic_writes/ passes. It writes each file to a temporary name and renames it, so that a kill never leaves a half-written file, and it removes the leftover temporary files of a step before the step runs again. This applies [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), step 5 of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md). The code goes in src/hscaffold/modules/setup/, as [Repository layout](docs/specs/03-technical/repository-layout.md) says.

- Follow AGENT.md, sections Logging, Exceptions, Messages and File shape: the logger as last argument, stored by the class itself; lazy log arguments; DEBUG for the steps, INFO for what was done, WARNING for what it recovers from, ERROR just before each raise; `raise ... from error`; one sentence per message line, the first ending with `# noqa: E501` when there are two.
- Copy the error-file shape of src/hscaffold/managed/exceptions/manifest_file_errors.py: base first, re-exported by exceptions/__init__.py in a sorted __all__.
- Use os.replace for the rename, and open files with encoding only where text is written. Here every write is bytes.
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.atomic_writes (new, empty __init__.py).

Package hscaffold.modules.setup.atomic_writes.exceptions: grouped file exceptions/atomic_write_errors.py, re-exported in a sorted __all__. The base is SEAtomicWriteError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable.

Module hscaffold.modules.setup.atomic_writes.atomic_write: class AtomicWrite
- ClassVar TEMPORARY_SUFFIX: str = ".hscaffold-tmp".
- __init__(self, logger: Optional[Logger] = None) -> None stores self.logger = logger if logger else getLogger(__name__).
- temporary_path(self, target: Path) -> Path: target.with_name(target.name + TEMPORARY_SUFFIX), in the same folder as target.
- write(self, target: Path, content: bytes) -> bool:
  - When target is already a file holding exactly content, it leaves the file untouched and returns False.
  - Else it creates the missing parent folders, writes content to temporary_path(target), replaces target with it through os.replace, and returns True.
  - On an OSError it removes the temporary file if there is one and raises SEAtomicWriteUnwritable, whose cause names target. Target is never left half-written.
- remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:
  - For each relative POSIX path in files, it removes temporary_path(root / path) when that file exists.
  - It returns the removed paths in the order of files and leaves every other file untouched.
  - An OSError while removing raises SEAtomicWriteLeftoverStuck, whose cause names the path.
- It logs only paths and counts, never content: DEBUG for the steps, INFO for what was written or removed, ERROR before each raise.

### <a id="k08"></a>K08: Build the setup state model (E-F1-02)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07) | [K10](#k10), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/setup/states/__init__.py`
- `src/hscaffold/models/setup/states/state.py`
- `src/hscaffold/models/setup/states/exceptions/__init__.py`
- `src/hscaffold/models/setup/states/exceptions/setup_state_exceptions.py`

**Done when:** `uv run pytest tests/models/setup -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/models/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/models/setup.

**Brief:**

Build the Pydantic model of the setup state, with its steps, config-hash and engine version, as the interface pins it, so that tests/models/setup/states/ passes. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) ("The state also holds config-hash ... and the engine version", Lifecycle), [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md). Placed as [Repository layout](docs/specs/03-technical/repository-layout.md) and D37 say.

- Follow AGENT.md, sections Pydantic models, Exceptions, File shape, Docstrings and Typing. Copy the shape of src/hscaffold/models/managed/manifests/manifest.py, including its @model_validator(mode="after") with `# noqa: N804`.
- The models layer imports only hscaffold.models and hscaffold.exceptions, and never logs.
- The exceptions sit in exceptions/setup_state_exceptions.py, base first, re-exported in a sorted __all__.
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Entity folder hscaffold.models.setup.states (new, empty __init__.py). It builds on hscaffold.models.setup.steps.step.SetupStep and hscaffold.models.setup.steps.enums.SetupStepState:
- SetupStep is a frozen model with kebab keys. Its fields are id, title, order, state, files, started_at ["started-at"], ended_at ["ended-at"] and reason.
- SetupStep.needs_run() -> bool is True for pending, running and failed. SetupStep.is_finished() -> bool is True for done and skipped.

Package hscaffold.models.setup.states.exceptions: grouped file exceptions/setup_state_exceptions.py, re-exported in a sorted __all__. The base is SEInvalidSetupStateException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep.

Module hscaffold.models.setup.states.state: class SetupState(pydantic.BaseModel)
- model_config = ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True).
- ClassVar CONFIG_HASH_PREFIX: str = "sha256:". ClassVar CONFIG_HASH_HEX_LENGTH: int = 64.
- Fields:
  - config_hash: str ["config-hash"]. "sha256:" followed by exactly 64 lowercase hexadecimal characters, the format of hscaffold.managed.digests.digest.ContentDigest. Else SESetupStateInvalidConfigHash.
  - engine_version: str ["engine-version"]. Stripped and non-empty, else SESetupStateInvalidEngineVersion.
  - steps: List[SetupStep] ["steps"]. A non-empty list, else SESetupStateInvalidSteps.
- Validators are validate_&lt;field>, mode="before", with no @classmethod. Each raises its own exception with the message "Invalid &lt;key>: {value!r}." then "Must be ...".
- @model_validator(mode="after") validate_unique_steps: two steps with one id raise SESetupStateDuplicateId, and two with one order raise SESetupStateDuplicateOrder.
- Public methods. A model never logs:
  - ordered_steps() -> List[SetupStep]: the steps sorted by order.
  - step(step_id: str) -> Optional[SetupStep]: the step with that id, or None.
  - with_step(step: SetupStep) -> SetupState: a new state in which the step with the same id is replaced. Raises SESetupStateUnknownStep when no step has that id.
  - steps_to_run() -> List[SetupStep]: the steps whose needs_run() is True, sorted by order.
  - first_to_run() -> Optional[SetupStep]: the first of steps_to_run(), or None.
  - is_complete() -> bool: True when every step is_finished().

### <a id="k10"></a>K10: Build the setup state file .hscaffold/setup.json (E-F1-02)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K08](#k08), [K09](#k09) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/states/__init__.py`
- `src/hscaffold/modules/setup/states/state_file.py`
- `src/hscaffold/modules/setup/states/exceptions/__init__.py`
- `src/hscaffold/modules/setup/states/exceptions/setup_state_file_errors.py`

**Done when:** `uv run pytest tests/setup/states -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup/states` pass, and `uv run mypy src/hscaffold` reports no error in that folder.

**Brief:**

Build SetupStateFile as the interface pins it, so that tests/setup/states/ passes. It is the one class that reads, validates, writes (to a temporary name, then a rename) and removes .hscaffold/setup.json. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (Where it is stored, Format and validation) and the error flow "The setup state is damaged" of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), which names the file and the line. The file is removed at the end so that two setups leave identical folders ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).

- Copy the shape of src/hscaffold/managed/manifests/manifest_file.py (_read_text, _parse_json, parse, to_model, to_json, save), with these changes: write through AtomicWrite, and turn model exceptions and ValidationError into SESetupStateFileInvalid with the path in the cause.
- Follow AGENT.md, sections Logging, Exceptions, Messages, File shape and Data (encoding="utf-8"). Never log the file's text or an exception message, only paths and type(error).__name__.
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.states (new, empty __init__.py). It uses:
- hscaffold.models.setup.states.state.SetupState: fields config_hash ["config-hash"], engine_version ["engine-version"] and steps; method ordered_steps().
- hscaffold.models.setup.states.exceptions.SEInvalidSetupStateException and hscaffold.models.setup.steps.exceptions.SEInvalidSetupStepException.
- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX ".hscaffold-tmp", temporary_path(target) -> Path, and write(target, content) -> bool, which raises SEAtomicWriteUnwritable from hscaffold.modules.setup.atomic_writes.exceptions.

Package hscaffold.modules.setup.states.exceptions: grouped file exceptions/setup_state_file_errors.py, re-exported in a sorted __all__. The base is SESetupStateFileError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable.

Module hscaffold.modules.setup.states.state_file: class SetupStateFile
- ClassVar FOLDER_NAME: str = ".hscaffold". ClassVar FILE_NAME: str = "setup.json".
- __init__(self, logger: Optional[Logger] = None) -> None. Attributes: atomic_write (AtomicWrite(), built without a logger) and logger.
- location(self, project_root: Path) -> Path: project_root / ".hscaffold" / "setup.json".
- exists(self, project_root: Path) -> bool: whether that file exists.
- read(self, project_root: Path) -> Optional[SetupState]: None when the file does not exist, else parse(location(project_root)).
- parse(self, path: Path) -> SetupState. Every cause holds the path. It raises:
  - SESetupStateFileUnreadable when path is a folder, cannot be read or is not UTF-8;
  - SESetupStateFileUnparsable when the text is not JSON, with the cause "Cannot parse {path} at line {lineno}, column {colno}.";
  - SESetupStateFileInvalid on an SEInvalidSetupStateException, an SEInvalidSetupStepException or a pydantic ValidationError, with a cause that starts with the path and names the field.
- to_json(self, state: SetupState) -> str: model_dump(mode="json", by_alias=True, exclude_none=True) with the steps sorted by order, then json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n".
- save(self, state: SetupState, project_root: Path) -> Path: writes to_json(state), encoded as UTF-8, through AtomicWrite.write (a temporary name, then a rename), creating .hscaffold/ if needed, and returns the path. SEAtomicWriteUnwritable becomes SESetupStateFileUnwritable, raised from the error.
- remove(self, project_root: Path) -> bool:
  - It removes setup.json and its leftover setup.json.hscaffold-tmp, then removes the .hscaffold/ folder only when it is empty.
  - It returns True when setup.json existed.
  - An OSError raises SESetupStateFileUnwritable.
- It logs only paths and type names, never the file's text.

### <a id="k11"></a>K11: Build the step runner interface and the step sequence that records each step (BR-F1-05)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K05](#k05), [K10](#k10) | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/step_runners/__init__.py`
- `src/hscaffold/modules/setup/step_runners/step_runner.py`
- `src/hscaffold/modules/setup/sequences/__init__.py`
- `src/hscaffold/modules/setup/sequences/sequence.py`
- `src/hscaffold/modules/setup/sequences/exceptions/__init__.py`
- `src/hscaffold/modules/setup/sequences/exceptions/setup_sequence_errors.py`
- `tests/conventions/helpers.py`

**Done when:** `uv run pytest tests/setup/sequences -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/modules/setup.

**Brief:**

Build the abstract SetupStepRunner, which T2.07's generation implements, and SetupSequence, as the interface pins them, so that tests/setup/sequences/ passes. The sequence:
- saves the setup state, with the hash of harness.yaml;
- runs only the steps not done, in order, after removing the leftover temporary files of each;
- records a step running before it starts, and done or skipped only after perform has returned, that is, after all its files are written;
- records a failure as failed with its cause, and leaves a step running when it is killed;
- removes the state when every step is done or skipped.

Specified in [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), the Lifecycle of [E-F1-02](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), step 5 and flow 5a of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), and NFR-REL-01 and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md).

- The runner's method is perform, never run: the runnable-lifecycle rule refuses a run method outside Runnable.
- Catch only SEException from perform. KeyboardInterrupt and other exceptions pass through untouched, so that a stop leaves the step running (S-F1-04, Ctrl+C).
- Follow AGENT.md, sections Logging (INFO per step recorded, ERROR before each raise, no file content), Exceptions, Messages and File shape. Build SetupStateFile, AtomicWrite and ContentDigest without a logger.
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Entity folders hscaffold.modules.setup.step_runners and hscaffold.modules.setup.sequences, each new with an empty __init__.py. They use:
- hscaffold.models.setup.steps.step.SetupStep: id, title, order, files, needs_run(), as_pending(), as_running(at), as_done(at), as_failed(at, reason), as_skipped(at, reason).
- hscaffold.models.setup.states.state.SetupState(config_hash, engine_version, steps): with_step(step), steps_to_run(), is_complete(), ordered_steps().
- hscaffold.modules.setup.states.state_file.SetupStateFile: location(root), read(root), save(state, root) -> Path raising SESetupStateFileUnwritable, remove(root) -> bool.
- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX ".hscaffold-tmp", temporary_path(target), write(target, content) -> bool, remove_leftovers(root, files) -> List[Path] raising SEAtomicWriteLeftoverStuck.
- hscaffold.managed.digests.digest.ContentDigest: of_file(path) -> str, "sha256:&lt;64 hex>".
- hscaffold.exceptions.SEException: attributes cause and action.

Module hscaffold.modules.setup.step_runners.step_runner: class SetupStepRunner(ABC)
- @abstractmethod perform(self, step: SetupStep, project_root: Path) -> Optional[str]:
  - It writes every file of step, each through AtomicWrite.write, so that a file is whole or absent.
  - It returns None when the step is done, or the reason (str) when the step does not apply and is skipped.
  - It raises an SEException subclass when it fails.
  - It is the interface the generation of T2.07 implements.

Package hscaffold.modules.setup.sequences.exceptions: grouped file exceptions/setup_sequence_errors.py, re-exported in a sorted __all__. The base is SESetupSequenceError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupSequenceConfigUnreadable, SESetupSequenceStepFailed.

Module hscaffold.modules.setup.sequences.sequence: class SetupSequence
- ClassVar CONFIG_FILE: str = "harness.yaml".
- __init__(self, project_root: Path, runner: SetupStepRunner, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None.
  - Attributes: project_root, runner, clock (a callable returning datetime.now(UTC) when None), state_file (SetupStateFile()), atomic_write (AtomicWrite()), digest (ContentDigest()) and logger. The three objects are built without a logger.
- config_hash(self) -> str: ContentDigest.of_file(project_root / "harness.yaml"). An OSError raises SESetupSequenceConfigUnreadable naming the file.
- begin(self, steps: Sequence[SetupStep], engine_version: str) -> SetupState: builds SetupState(config_hash=config_hash(), engine_version, steps), saves it with SetupStateFile.save(state, project_root) and returns it. It raises SESetupSequenceConfigUnreadable, SESetupStateFileUnwritable and the model exceptions of SetupState.
- play(self, state: SetupState) -> SetupState:
  - For each step of state.steps_to_run(), in order:
    1. it removes the leftover temporary files of step.files with AtomicWrite.remove_leftovers(project_root, step.files);
    2. it records the step as_pending().as_running(clock()) with with_step, and saves the state;
    3. it calls runner.perform(running step, project_root);
    4. only after perform returns, it records the step as_done(clock()), or as_skipped(clock(), reason) when perform returned a reason, and saves the state.
  - A step already done or skipped is never passed to the runner.
  - When perform raises an SEException, it records the step as_failed(clock(), error.cause), saves the state, logs at ERROR, and raises SESetupSequenceStepFailed from the error. Its cause names the step's order and title and the error's cause, and its action is the error's action.
  - Any other exception, KeyboardInterrupt included, is not caught, so the step stays running in the saved state.
  - When state.is_complete(), it removes the state with SetupStateFile.remove(project_root) and returns the final state.

### <a id="k12"></a>K12: Build the resume of an interrupted setup (UC-F1-09)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K06](#k06), [K11](#k11) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/resumes/__init__.py`
- `src/hscaffold/modules/setup/resumes/enums.py`
- `src/hscaffold/modules/setup/resumes/resume.py`
- `src/hscaffold/modules/setup/resumes/exceptions/__init__.py`
- `src/hscaffold/modules/setup/resumes/exceptions/setup_resume_errors.py`

**Done when:** `uv run pytest tests/setup -n 2`, `uv run pytest tests/models/setup -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/modules/setup.

**Brief:**

Build SetupResume and ResumeOutcome as the interface pins them, so that tests/setup/resumes/ passes. This is the main flow of [UC-F1-09 Resume an interrupted setup](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and its flowchart:
- find the setup state;
- refuse a damaged state, naming the file and the line;
- refuse a harness.yaml whose hash changed ([BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)), saying to restore it or to remove the state;
- with no state but a manifest, refuse a finished setup ([BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md));
- show the steps with done ones marked "already done, skipped" (the Resume state of [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md));
- ask "Resume the setup? [Y/n]" only in a terminal without --config ([BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)), where a no exits with nothing changed (flow 4a);
- play the steps that are not done ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)), which removes the state at the end.

- No refusal writes a file: the checks run before SetupSequence.play.
- Branch on ConfirmAnswer with match/case. Print only through TerminalConsole.line, never print().
- Follow AGENT.md, sections Logging, Exceptions, Messages, File shape and Data and enums (ResumeOutcome in resumes/enums.py, @unique, members under Attributes:). Build SetupStateFile, ManifestFile, SetupSequence, TerminalConsole and ConfirmPrompt without a logger.
- This ticket wires no command: the `hscaffold init` command class belongs to the wizard and replay tickets, which call SetupResume.resume().
- Run `uv run ruff format` on your files only.

Interface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.resumes (new, empty __init__.py). It uses:
- hscaffold.modules.setup.sequences.sequence.SetupSequence(project_root, runner, clock=None): config_hash() -> str, begin(steps, engine_version) -> SetupState, play(state) -> SetupState, which raises hscaffold.modules.setup.sequences.exceptions.SESetupSequenceStepFailed and removes the state when every step is done or skipped.
- hscaffold.modules.setup.step_runners.step_runner.SetupStepRunner.
- hscaffold.modules.setup.states.state_file.SetupStateFile: read(root) -> Optional[SetupState], location(root). Its errors come from hscaffold.modules.setup.states.exceptions: SESetupStateFileError and its subclasses.
- hscaffold.models.setup.states.state.SetupState: config_hash, ordered_steps(), first_to_run().
- hscaffold.models.setup.steps.step.SetupStep: order, title, state, reason, needs_run(), is_finished(). hscaffold.models.setup.steps.enums.SetupStepState.
- hscaffold.managed.manifests.manifest_file.ManifestFile: location(scope_root) -> Path, the file .hscaffold/manifest.json.
- hscaffold.terminal.consoles.console.TerminalConsole: line(kind: LineKind, text: str), and probe.is_interactive().
- hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default=True).ask() -> hscaffold.terminal.prompts.enums.ConfirmAnswer, which is YES, NO, or UNATTENDED when no terminal can answer.
- hscaffold.terminal.themes.enums.LineKind: DONE, INFORMATION, SKIPPED, WAITING.

Module hscaffold.modules.setup.resumes.enums: @unique class ResumeOutcome(StrEnum): DECLINED = "declined", NO_SETUP = "no-setup", RESUMED = "resumed".

Package hscaffold.modules.setup.resumes.exceptions: grouped file exceptions/setup_resume_errors.py, re-exported in a sorted __all__. The base is SESetupResumeError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE (1). Its subclasses, sorted: SESetupResumeConfigChanged, SESetupResumeFinished, SESetupResumeStateDamaged.

Module hscaffold.modules.setup.resumes.resume: class SetupResume
- ClassVar CONFIG_FILE: str = "harness.yaml". ClassVar CONFIG_OPTION: str = "--config". ClassVar QUESTION: str = "Resume the setup?".
- __init__(self, project_root: Path, runner: SetupStepRunner, config_given: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None.
  - Attributes: project_root, runner, config_given, console (TerminalConsole() when None), state_file (SetupStateFile()), manifest_file (ManifestFile()), sequence (SetupSequence(project_root, runner)) and logger. Nothing is built with a logger.
- find(self) -> Optional[SetupState]: SetupStateFile.read(project_root). Any SESetupStateFileError becomes SESetupResumeStateDamaged, raised from the error. Its cause keeps the state file's path and, for a JSON error, the line. Its action says to remove .hscaffold/setup.json to start the setup over.
- check_config(self, state: SetupState) -> None: raises SESetupResumeConfigChanged, whose cause names project_root / "harness.yaml", when that file is missing or when sequence.config_hash() differs from state.config_hash. Its action says to restore the file or to remove .hscaffold/setup.json to start over. It writes nothing.
- show(self, state: SetupState) -> None:
  - First console.line(LineKind.INFORMATION, f"Resuming a setup that stopped at step {n}."), where n is the order of state.first_to_run().
  - Then one line per step of state.ordered_steps(): a done step gives LineKind.DONE f"{order} {title}: already done, skipped.", a skipped step gives LineKind.SKIPPED f"{order} {title}: skipped.", and any other step gives LineKind.WAITING f"{order} {title}: will run.".
- confirm(self) -> bool: True, with no question and nothing read, when config_given. Else ConfirmPrompt(console, QUESTION, CONFIG_OPTION, default=True).ask(): YES and UNATTENDED (no terminal) give True, and NO gives False.
- resume(self) -> ResumeOutcome:
  - state = find().
  - With no state, it raises SESetupResumeFinished naming the folder when manifest_file.location(project_root) exists (BR-F1-04). Otherwise it returns NO_SETUP and writes nothing.
  - With a state, it calls check_config(state), show(state) and confirm(). On a refusal it prints console.line(LineKind.INFORMATION, "Nothing was changed.") and returns DECLINED with no file changed. Otherwise it calls sequence.play(state), which removes the state at the end, and returns RESUMED.
  - SESetupResumeStateDamaged, SESetupResumeConfigChanged and SESetupResumeFinished are raised before any file is written. SESetupSequenceStepFailed passes through. Each refusal is logged at ERROR before it is raised.

### <a id="k13"></a>K13: READMEs and graphs of modules/setup and models/setup (TKT-29)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K08](#k08), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/modules/setup/README.md`
- `src/hscaffold/modules/setup/.graphify/`
- `src/hscaffold/models/setup/README.md`
- `src/hscaffold/models/setup/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/setup` print nothing.

**Brief:**

Write src/hscaffold/modules/setup/README.md, which today is a three-line stub, and the new src/hscaffold/models/setup/README.md, each in the shape of the root README (the readme skill in .claude/skills/readme/): the header, the sections in order, prose on how it works, a Mermaid diagram and the graphify graph drawn by `python3 .claude/scripts/docs/readmes.py graph --folder <folder>` into the folder's .graphify/.

- modules/setup covers what this ticket adds: AtomicWrite (a temporary name, then a rename, and the removal of leftovers), SetupStateFile (.hscaffold/setup.json), SetupStepRunner (the interface the generation implements), SetupSequence (each step recorded running, then done only after its files are written, and the state removed at the end) and SetupResume (find, refuse, show, ask, play).
- Draw the flowchart of the resume from [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), and link [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [E-F1-02](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), [BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) and [Repository layout](docs/specs/03-technical/repository-layout.md).
- Say that the wizard, summary, generation and replay parts of the folder come with their own tickets.
- models/setup covers SetupStep, with its kinds, states and lifecycle, SetupState, with config-hash and engine-version, and the kebab keys of setup.json, with an example of the file.
- Write plain British English with no em dash. Describe only what the code does (TKT-8).
- Do not touch the container READMEs (src/hscaffold/README.md, src/hscaffold/models/README.md, src/hscaffold/modules/README.md): `ticket_tree.py integrate` redraws them.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the setup step model and its enums (E-F1-02)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/setup/steps/test_enums.py",
      "tests/models/setup/steps/test_step.py"
    ],
    "brief": "Write the tests of the setup step model before the code exists. It is one row of the setup state: [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), governed by [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) (a running or failed step is treated as pending) and placed as [Repository layout](docs/specs/03-technical/repository-layout.md) and D37 say (models in src/hscaffold/models/<domain>/<entity>/).\n\n- tests/models/setup/steps/test_enums.py: one TestEnums class that checks every member and value of SetupStepKind and SetupStepState (kebab-case values, D38).\n- tests/models/setup/steps/test_step.py: one TestSetupStep class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip), and tests of: the id rule (\"git-init\", \"skeleton:python\" and \"harness:claude-code:project\" accepted; \"unknown:x\", \"skeleton:\", \"\" and \"skeleton:a b\" refused with SESetupStepInvalidId); order 0 and True refused (SESetupStepInvalidOrder); files with a backslash, an absolute path, a \"..\" part, a duplicate or an empty string refused (SESetupStepInvalidFiles); a naive datetime refused, and an ISO string with \"Z\" accepted and kept in UTC (SESetupStepInvalidStartedAt, SESetupStepInvalidEndedAt); an empty reason refused (SESetupStepInvalidReason); the kebab keys \"started-at\" and \"ended-at\" read and written, and \"started_at\" refused; kind; needs_run() true for pending, running and failed only; is_finished() true for done and skipped only; each as_* transition and the fields it sets or clears, the original step unchanged (frozen).\n- Use pytest.mark.parametrize for cases of one behaviour, and assert the specific exception. No mocks, no docstrings and no __init__.py. Name the tests as sentences.\n- Follow AGENT.md, section Tests. Run `uv run ruff check` and `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Package hscaffold.models.setup (new, empty __init__.py), entity folder hscaffold.models.setup.steps (new, empty __init__.py).\n\nModule hscaffold.models.setup.steps.enums (src/hscaffold/models/setup/steps/enums.py). Both are @unique StrEnum, sorted by name, with their members under Attributes:\n- class SetupStepKind(StrEnum): CI = \"ci\", GIT_INIT = \"git-init\", HARNESS = \"harness\", MODULE = \"module\", SKELETON = \"skeleton\", VERIFY = \"verify\".\n- class SetupStepState(StrEnum): DONE = \"done\", FAILED = \"failed\", PENDING = \"pending\", RUNNING = \"running\", SKIPPED = \"skipped\".\n\nPackage hscaffold.models.setup.steps.exceptions: grouped file exceptions/setup_step_exceptions.py, re-exported by exceptions/__init__.py in a sorted __all__. The base is SEInvalidSetupStepException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState, SESetupStepInvalidTitle.\n\nModule hscaffold.models.setup.steps.step: class SetupStep(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), as hscaffold.models.managed.manifests.manifest.Manifest. Keys are read and written in kebab-case only.\n- ClassVar ORDER_MIN: int = 1.\n- Fields, with the key in the file in brackets:\n  - id: str [\"id\"]. Stripped. Either \"<kind>\" or \"<kind>:<name>\", where <kind> is a SetupStepKind value and <name> (all the text after the first colon, which may hold more colons, as in \"harness:claude-code:project\") is non-empty and holds no whitespace. Anything else raises SESetupStepInvalidId.\n  - title: str [\"title\"]. Stripped and non-empty, else SESetupStepInvalidTitle.\n  - order: int [\"order\"]. An int, not a bool, >= ORDER_MIN, else SESetupStepInvalidOrder.\n  - state: SetupStepState [\"state\"]. A SetupStepState or one of its values, else SESetupStepInvalidState.\n  - files: List[str] [\"files\"]. A list, possibly empty, of stripped, non-empty, unique, relative POSIX paths: no backslash, no leading \"/\", no drive such as \"C:\", and no \".\" or \"..\" part. Anything else raises SESetupStepInvalidFiles.\n  - started_at: Optional[datetime] [\"started-at\"] = None. None, a timezone-aware datetime, or an ISO 8601 string with \"Z\" or an offset, converted to UTC. A naive datetime or any other value raises SESetupStepInvalidStartedAt.\n  - ended_at: Optional[datetime] [\"ended-at\"] = None. The same rule, raising SESetupStepInvalidEndedAt.\n  - reason: Optional[str] [\"reason\"] = None. None, or a stripped non-empty string, else SESetupStepInvalidReason.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- Public members. A model never logs:\n  - kind (property) -> SetupStepKind: the kind before the first colon of id.\n  - needs_run() -> bool: True when state is PENDING, RUNNING or FAILED.\n  - is_finished() -> bool: True when state is DONE or SKIPPED.\n  - as_pending() -> SetupStep: a new step in state PENDING, with started_at, ended_at and reason None and the other fields kept.\n  - as_running(at: datetime) -> SetupStep: state RUNNING, started_at=at, ended_at and reason None.\n  - as_done(at: datetime) -> SetupStep: state DONE, ended_at=at, reason None, started_at kept.\n  - as_failed(at: datetime, reason: str) -> SetupStep: state FAILED, ended_at=at, reason=reason.\n  - as_skipped(at: datetime, reason: str) -> SetupStep: state SKIPPED, ended_at=at, reason=reason.\n  - Each as_* method builds the new step with model_validate on the dumped data, so the validators and their exceptions apply.\n- model_dump(mode=\"json\", by_alias=True, exclude_none=True) gives kebab keys and UTC timestamps written with a trailing \"Z\", such as \"2026-12-03T10:00:00Z\".",
    "done_when": "Both files exist. `uv run ruff check tests/models/setup/steps` and `uv run ruff format --check tests/models/setup/steps` pass. `uv run pytest tests/models/setup/steps -n 2` fails only because hscaffold.models.setup.steps does not exist yet.",
    "interface": "Package hscaffold.models.setup (new, empty __init__.py), entity folder hscaffold.models.setup.steps (new, empty __init__.py).\n\nModule hscaffold.models.setup.steps.enums (src/hscaffold/models/setup/steps/enums.py). Both are @unique StrEnum, sorted by name, with their members under Attributes:\n- class SetupStepKind(StrEnum): CI = \"ci\", GIT_INIT = \"git-init\", HARNESS = \"harness\", MODULE = \"module\", SKELETON = \"skeleton\", VERIFY = \"verify\".\n- class SetupStepState(StrEnum): DONE = \"done\", FAILED = \"failed\", PENDING = \"pending\", RUNNING = \"running\", SKIPPED = \"skipped\".\n\nPackage hscaffold.models.setup.steps.exceptions: grouped file exceptions/setup_step_exceptions.py, re-exported by exceptions/__init__.py in a sorted __all__. The base is SEInvalidSetupStepException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState, SESetupStepInvalidTitle.\n\nModule hscaffold.models.setup.steps.step: class SetupStep(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), as hscaffold.models.managed.manifests.manifest.Manifest. Keys are read and written in kebab-case only.\n- ClassVar ORDER_MIN: int = 1.\n- Fields, with the key in the file in brackets:\n  - id: str [\"id\"]. Stripped. Either \"<kind>\" or \"<kind>:<name>\", where <kind> is a SetupStepKind value and <name> (all the text after the first colon, which may hold more colons, as in \"harness:claude-code:project\") is non-empty and holds no whitespace. Anything else raises SESetupStepInvalidId.\n  - title: str [\"title\"]. Stripped and non-empty, else SESetupStepInvalidTitle.\n  - order: int [\"order\"]. An int, not a bool, >= ORDER_MIN, else SESetupStepInvalidOrder.\n  - state: SetupStepState [\"state\"]. A SetupStepState or one of its values, else SESetupStepInvalidState.\n  - files: List[str] [\"files\"]. A list, possibly empty, of stripped, non-empty, unique, relative POSIX paths: no backslash, no leading \"/\", no drive such as \"C:\", and no \".\" or \"..\" part. Anything else raises SESetupStepInvalidFiles.\n  - started_at: Optional[datetime] [\"started-at\"] = None. None, a timezone-aware datetime, or an ISO 8601 string with \"Z\" or an offset, converted to UTC. A naive datetime or any other value raises SESetupStepInvalidStartedAt.\n  - ended_at: Optional[datetime] [\"ended-at\"] = None. The same rule, raising SESetupStepInvalidEndedAt.\n  - reason: Optional[str] [\"reason\"] = None. None, or a stripped non-empty string, else SESetupStepInvalidReason.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- Public members. A model never logs:\n  - kind (property) -> SetupStepKind: the kind before the first colon of id.\n  - needs_run() -> bool: True when state is PENDING, RUNNING or FAILED.\n  - is_finished() -> bool: True when state is DONE or SKIPPED.\n  - as_pending() -> SetupStep: a new step in state PENDING, with started_at, ended_at and reason None and the other fields kept.\n  - as_running(at: datetime) -> SetupStep: state RUNNING, started_at=at, ended_at and reason None.\n  - as_done(at: datetime) -> SetupStep: state DONE, ended_at=at, reason None, started_at kept.\n  - as_failed(at: datetime, reason: str) -> SetupStep: state FAILED, ended_at=at, reason=reason.\n  - as_skipped(at: datetime, reason: str) -> SetupStep: state SKIPPED, ended_at=at, reason=reason.\n  - Each as_* method builds the new step with model_validate on the dumped data, so the validators and their exceptions apply.\n- model_dump(mode=\"json\", by_alias=True, exclude_none=True) gives kebab keys and UTC timestamps written with a trailing \"Z\", such as \"2026-12-03T10:00:00Z\".",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the setup state model (E-F1-02)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/setup/states/test_state.py"
    ],
    "brief": "Write the tests of the setup state model before the code exists. It is the list of steps kept while a setup is under way, with config-hash (the hash of harness.yaml at the confirmation) and the engine version: [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md). Placement follows [Repository layout](docs/specs/03-technical/repository-layout.md) and D37.\n\n- tests/models/setup/states/test_state.py: one TestSetupState class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Also test the following:\n  - a config-hash without the \"sha256:\" prefix, in upper case or of the wrong length is refused (SESetupStateInvalidConfigHash);\n  - an empty engine-version is refused (SESetupStateInvalidEngineVersion);\n  - an empty list of steps, or steps that are no list, are refused (SESetupStateInvalidSteps);\n  - duplicate ids are refused (SESetupStateDuplicateId), and so are duplicate orders (SESetupStateDuplicateOrder);\n  - ordered_steps() sorts by order;\n  - step() finds a step or gives None;\n  - with_step() replaces a step by its id and leaves the original state unchanged, and an unknown id raises SESetupStateUnknownStep;\n  - steps_to_run() holds the pending, running and failed steps in order, and leaves out the done and skipped ones;\n  - first_to_run() gives the first of them;\n  - is_complete() holds only when every step is done or skipped.\n- Build steps with hscaffold.models.setup.steps.step.SetupStep, which another task builds at the same time: its fields are id, title, order, state, files, started_at [\"started-at\"], ended_at [\"ended-at\"] and reason, and it validates by alias. Use valid hashes such as \"sha256:\" + 64 \"a\". Use parametrize for cases of one behaviour, assert the specific exception, and write no mocks, no docstrings and no __init__.py.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.models.setup.states (new, empty __init__.py). It builds on hscaffold.models.setup.steps.step.SetupStep and hscaffold.models.setup.steps.enums.SetupStepState:\n- SetupStep is a frozen model with kebab keys. Its fields are id, title, order, state, files, started_at [\"started-at\"], ended_at [\"ended-at\"] and reason.\n- SetupStep.needs_run() -> bool is True for pending, running and failed. SetupStep.is_finished() -> bool is True for done and skipped.\n\nPackage hscaffold.models.setup.states.exceptions: grouped file exceptions/setup_state_exceptions.py, re-exported in a sorted __all__. The base is SEInvalidSetupStateException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep.\n\nModule hscaffold.models.setup.states.state: class SetupState(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True).\n- ClassVar CONFIG_HASH_PREFIX: str = \"sha256:\". ClassVar CONFIG_HASH_HEX_LENGTH: int = 64.\n- Fields:\n  - config_hash: str [\"config-hash\"]. \"sha256:\" followed by exactly 64 lowercase hexadecimal characters, the format of hscaffold.managed.digests.digest.ContentDigest. Else SESetupStateInvalidConfigHash.\n  - engine_version: str [\"engine-version\"]. Stripped and non-empty, else SESetupStateInvalidEngineVersion.\n  - steps: List[SetupStep] [\"steps\"]. A non-empty list, else SESetupStateInvalidSteps.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- @model_validator(mode=\"after\") validate_unique_steps: two steps with one id raise SESetupStateDuplicateId, and two with one order raise SESetupStateDuplicateOrder.\n- Public methods. A model never logs:\n  - ordered_steps() -> List[SetupStep]: the steps sorted by order.\n  - step(step_id: str) -> Optional[SetupStep]: the step with that id, or None.\n  - with_step(step: SetupStep) -> SetupState: a new state in which the step with the same id is replaced. Raises SESetupStateUnknownStep when no step has that id.\n  - steps_to_run() -> List[SetupStep]: the steps whose needs_run() is True, sorted by order.\n  - first_to_run() -> Optional[SetupStep]: the first of steps_to_run(), or None.\n  - is_complete() -> bool: True when every step is_finished().",
    "done_when": "The file exists. `uv run ruff check tests/models/setup/states` and `uv run ruff format --check tests/models/setup/states` pass. `uv run pytest tests/models/setup/states -n 2` fails only because hscaffold.models.setup.states does not exist yet.",
    "interface": "Entity folder hscaffold.models.setup.states (new, empty __init__.py). It builds on hscaffold.models.setup.steps.step.SetupStep and hscaffold.models.setup.steps.enums.SetupStepState:\n- SetupStep is a frozen model with kebab keys. Its fields are id, title, order, state, files, started_at [\"started-at\"], ended_at [\"ended-at\"] and reason.\n- SetupStep.needs_run() -> bool is True for pending, running and failed. SetupStep.is_finished() -> bool is True for done and skipped.\n\nPackage hscaffold.models.setup.states.exceptions: grouped file exceptions/setup_state_exceptions.py, re-exported in a sorted __all__. The base is SEInvalidSetupStateException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep.\n\nModule hscaffold.models.setup.states.state: class SetupState(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True).\n- ClassVar CONFIG_HASH_PREFIX: str = \"sha256:\". ClassVar CONFIG_HASH_HEX_LENGTH: int = 64.\n- Fields:\n  - config_hash: str [\"config-hash\"]. \"sha256:\" followed by exactly 64 lowercase hexadecimal characters, the format of hscaffold.managed.digests.digest.ContentDigest. Else SESetupStateInvalidConfigHash.\n  - engine_version: str [\"engine-version\"]. Stripped and non-empty, else SESetupStateInvalidEngineVersion.\n  - steps: List[SetupStep] [\"steps\"]. A non-empty list, else SESetupStateInvalidSteps.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- @model_validator(mode=\"after\") validate_unique_steps: two steps with one id raise SESetupStateDuplicateId, and two with one order raise SESetupStateDuplicateOrder.\n- Public methods. A model never logs:\n  - ordered_steps() -> List[SetupStep]: the steps sorted by order.\n  - step(step_id: str) -> Optional[SetupStep]: the step with that id, or None.\n  - with_step(step: SetupStep) -> SetupState: a new state in which the step with the same id is replaced. Raises SESetupStateUnknownStep when no step has that id.\n  - steps_to_run() -> List[SetupStep]: the steps whose needs_run() is True, sorted by order.\n  - first_to_run() -> Optional[SetupStep]: the first of steps_to_run(), or None.\n  - is_complete() -> bool: True when every step is_finished().",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the atomic write and the leftover removal (BR-F1-05)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/atomic_writes/test_atomic_write.py"
    ],
    "brief": "Write the tests of AtomicWrite before the code exists. It writes a file to a temporary name and renames it, so that a file is whole or absent, and it removes the leftover temporary files of an interrupted step. This applies [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md) (\"A step writes a file in place and is killed halfway: Fails: files are written to a temporary name and renamed\"), [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) step 5 (leftover temporary files removed) and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md).\n\n- tests/setup/atomic_writes/test_atomic_write.py: one TestAtomicWrite class, run on tmp_path. Cover the following:\n  - temporary_path is in the target's folder and ends with \".hscaffold-tmp\";\n  - write creates the missing folders, writes the exact bytes, leaves no temporary file and returns True;\n  - a second write of the same bytes returns False and does not change the file's mtime_ns;\n  - writing new bytes replaces the old ones;\n  - when the target's folder cannot be created (a regular file stands where the folder should be), write raises SEAtomicWriteUnwritable naming the target and leaves no temporary file;\n  - remove_leftovers removes only the temporary files of the listed paths, returns them in the order of the list, ignores paths with no leftover and leaves the targets and every other file untouched.\n- Use real files, no mocks, no docstrings and no __init__.py. Name the tests as sentences.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.atomic_writes (new, empty __init__.py).\n\nPackage hscaffold.modules.setup.atomic_writes.exceptions: grouped file exceptions/atomic_write_errors.py, re-exported in a sorted __all__. The base is SEAtomicWriteError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable.\n\nModule hscaffold.modules.setup.atomic_writes.atomic_write: class AtomicWrite\n- ClassVar TEMPORARY_SUFFIX: str = \".hscaffold-tmp\".\n- __init__(self, logger: Optional[Logger] = None) -> None stores self.logger = logger if logger else getLogger(__name__).\n- temporary_path(self, target: Path) -> Path: target.with_name(target.name + TEMPORARY_SUFFIX), in the same folder as target.\n- write(self, target: Path, content: bytes) -> bool:\n  - When target is already a file holding exactly content, it leaves the file untouched and returns False.\n  - Else it creates the missing parent folders, writes content to temporary_path(target), replaces target with it through os.replace, and returns True.\n  - On an OSError it removes the temporary file if there is one and raises SEAtomicWriteUnwritable, whose cause names target. Target is never left half-written.\n- remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:\n  - For each relative POSIX path in files, it removes temporary_path(root / path) when that file exists.\n  - It returns the removed paths in the order of files and leaves every other file untouched.\n  - An OSError while removing raises SEAtomicWriteLeftoverStuck, whose cause names the path.\n- It logs only paths and counts, never content: DEBUG for the steps, INFO for what was written or removed, ERROR before each raise.",
    "done_when": "The file exists. `uv run ruff check tests/setup/atomic_writes` and `uv run ruff format --check tests/setup/atomic_writes` pass. `uv run pytest tests/setup/atomic_writes -n 2` fails only because hscaffold.modules.setup.atomic_writes does not exist yet.",
    "interface": "Entity folder hscaffold.modules.setup.atomic_writes (new, empty __init__.py).\n\nPackage hscaffold.modules.setup.atomic_writes.exceptions: grouped file exceptions/atomic_write_errors.py, re-exported in a sorted __all__. The base is SEAtomicWriteError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable.\n\nModule hscaffold.modules.setup.atomic_writes.atomic_write: class AtomicWrite\n- ClassVar TEMPORARY_SUFFIX: str = \".hscaffold-tmp\".\n- __init__(self, logger: Optional[Logger] = None) -> None stores self.logger = logger if logger else getLogger(__name__).\n- temporary_path(self, target: Path) -> Path: target.with_name(target.name + TEMPORARY_SUFFIX), in the same folder as target.\n- write(self, target: Path, content: bytes) -> bool:\n  - When target is already a file holding exactly content, it leaves the file untouched and returns False.\n  - Else it creates the missing parent folders, writes content to temporary_path(target), replaces target with it through os.replace, and returns True.\n  - On an OSError it removes the temporary file if there is one and raises SEAtomicWriteUnwritable, whose cause names target. Target is never left half-written.\n- remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:\n  - For each relative POSIX path in files, it removes temporary_path(root / path) when that file exists.\n  - It returns the removed paths in the order of files and leaves every other file untouched.\n  - An OSError while removing raises SEAtomicWriteLeftoverStuck, whose cause names the path.\n- It logs only paths and counts, never content: DEBUG for the steps, INFO for what was written or removed, ERROR before each raise.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the setup state file .hscaffold/setup.json (E-F1-02, UC-F1-09)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/states/test_state_file.py"
    ],
    "brief": "Write the tests of SetupStateFile before the code exists. It is the one class that reads, writes and removes .hscaffold/setup.json, as JSON in UTF-8 written to a temporary name and renamed after each change. A file that does not parse is refused and named with its line. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (Where it is stored, Format and validation) and in the error flows of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md). It is removed at the end so that two setups leave identical folders ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).\n\n- tests/setup/states/test_state_file.py: one TestSetupStateFile class, run on tmp_path. Cover the following:\n  - location is <root>/.hscaffold/setup.json;\n  - read gives None with no file;\n  - save then read round-trips a state whose steps are given out of order, and save returns the path;\n  - to_json has sorted keys, kebab keys (\"config-hash\", \"engine-version\", \"started-at\"), steps sorted by order, no null value and one final \"\\n\";\n  - save leaves no \"setup.json.hscaffold-tmp\";\n  - a file that is not JSON raises SESetupStateFileUnparsable, whose cause holds the path and \"line\";\n  - valid JSON with a bad field, such as a config-hash \"md5:x\", raises SESetupStateFileInvalid, whose cause starts with the path;\n  - a file that is not UTF-8 raises SESetupStateFileUnreadable;\n  - a folder in place of .hscaffold raises SESetupStateFileUnwritable on save;\n  - remove deletes setup.json and a leftover setup.json.hscaffold-tmp, and returns True;\n  - remove deletes .hscaffold/ when it is then empty, but keeps it, with its other files such as manifest.json, when it is not;\n  - remove returns False with no file.\n- Build the states with hscaffold.models.setup.states.state.SetupState and hscaffold.models.setup.steps.step.SetupStep, which other tasks build (kebab keys: \"config-hash\", \"engine-version\", \"steps\"; a step has \"id\", \"title\", \"order\", \"state\" and \"files\"). Write no mocks, no docstrings and no __init__.py.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.states (new, empty __init__.py). It uses:\n- hscaffold.models.setup.states.state.SetupState: fields config_hash [\"config-hash\"], engine_version [\"engine-version\"] and steps; method ordered_steps().\n- hscaffold.models.setup.states.exceptions.SEInvalidSetupStateException and hscaffold.models.setup.steps.exceptions.SEInvalidSetupStepException.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target) -> Path, and write(target, content) -> bool, which raises SEAtomicWriteUnwritable from hscaffold.modules.setup.atomic_writes.exceptions.\n\nPackage hscaffold.modules.setup.states.exceptions: grouped file exceptions/setup_state_file_errors.py, re-exported in a sorted __all__. The base is SESetupStateFileError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable.\n\nModule hscaffold.modules.setup.states.state_file: class SetupStateFile\n- ClassVar FOLDER_NAME: str = \".hscaffold\". ClassVar FILE_NAME: str = \"setup.json\".\n- __init__(self, logger: Optional[Logger] = None) -> None. Attributes: atomic_write (AtomicWrite(), built without a logger) and logger.\n- location(self, project_root: Path) -> Path: project_root / \".hscaffold\" / \"setup.json\".\n- exists(self, project_root: Path) -> bool: whether that file exists.\n- read(self, project_root: Path) -> Optional[SetupState]: None when the file does not exist, else parse(location(project_root)).\n- parse(self, path: Path) -> SetupState. Every cause holds the path. It raises:\n  - SESetupStateFileUnreadable when path is a folder, cannot be read or is not UTF-8;\n  - SESetupStateFileUnparsable when the text is not JSON, with the cause \"Cannot parse {path} at line {lineno}, column {colno}.\";\n  - SESetupStateFileInvalid on an SEInvalidSetupStateException, an SEInvalidSetupStepException or a pydantic ValidationError, with a cause that starts with the path and names the field.\n- to_json(self, state: SetupState) -> str: model_dump(mode=\"json\", by_alias=True, exclude_none=True) with the steps sorted by order, then json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + \"\\n\".\n- save(self, state: SetupState, project_root: Path) -> Path: writes to_json(state), encoded as UTF-8, through AtomicWrite.write (a temporary name, then a rename), creating .hscaffold/ if needed, and returns the path. SEAtomicWriteUnwritable becomes SESetupStateFileUnwritable, raised from the error.\n- remove(self, project_root: Path) -> bool:\n  - It removes setup.json and its leftover setup.json.hscaffold-tmp, then removes the .hscaffold/ folder only when it is empty.\n  - It returns True when setup.json existed.\n  - An OSError raises SESetupStateFileUnwritable.\n- It logs only paths and type names, never the file's text.",
    "done_when": "The file exists. `uv run ruff check tests/setup/states` and `uv run ruff format --check tests/setup/states` pass. `uv run pytest tests/setup/states -n 2` fails only because hscaffold.modules.setup.states does not exist yet.",
    "interface": "Entity folder hscaffold.modules.setup.states (new, empty __init__.py). It uses:\n- hscaffold.models.setup.states.state.SetupState: fields config_hash [\"config-hash\"], engine_version [\"engine-version\"] and steps; method ordered_steps().\n- hscaffold.models.setup.states.exceptions.SEInvalidSetupStateException and hscaffold.models.setup.steps.exceptions.SEInvalidSetupStepException.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target) -> Path, and write(target, content) -> bool, which raises SEAtomicWriteUnwritable from hscaffold.modules.setup.atomic_writes.exceptions.\n\nPackage hscaffold.modules.setup.states.exceptions: grouped file exceptions/setup_state_file_errors.py, re-exported in a sorted __all__. The base is SESetupStateFileError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable.\n\nModule hscaffold.modules.setup.states.state_file: class SetupStateFile\n- ClassVar FOLDER_NAME: str = \".hscaffold\". ClassVar FILE_NAME: str = \"setup.json\".\n- __init__(self, logger: Optional[Logger] = None) -> None. Attributes: atomic_write (AtomicWrite(), built without a logger) and logger.\n- location(self, project_root: Path) -> Path: project_root / \".hscaffold\" / \"setup.json\".\n- exists(self, project_root: Path) -> bool: whether that file exists.\n- read(self, project_root: Path) -> Optional[SetupState]: None when the file does not exist, else parse(location(project_root)).\n- parse(self, path: Path) -> SetupState. Every cause holds the path. It raises:\n  - SESetupStateFileUnreadable when path is a folder, cannot be read or is not UTF-8;\n  - SESetupStateFileUnparsable when the text is not JSON, with the cause \"Cannot parse {path} at line {lineno}, column {colno}.\";\n  - SESetupStateFileInvalid on an SEInvalidSetupStateException, an SEInvalidSetupStepException or a pydantic ValidationError, with a cause that starts with the path and names the field.\n- to_json(self, state: SetupState) -> str: model_dump(mode=\"json\", by_alias=True, exclude_none=True) with the steps sorted by order, then json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + \"\\n\".\n- save(self, state: SetupState, project_root: Path) -> Path: writes to_json(state), encoded as UTF-8, through AtomicWrite.write (a temporary name, then a rename), creating .hscaffold/ if needed, and returns the path. SEAtomicWriteUnwritable becomes SESetupStateFileUnwritable, raised from the error.\n- remove(self, project_root: Path) -> bool:\n  - It removes setup.json and its leftover setup.json.hscaffold-tmp, then removes the .hscaffold/ folder only when it is empty.\n  - It returns True when setup.json existed.\n  - An OSError raises SESetupStateFileUnwritable.\n- It logs only paths and type names, never the file's text.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the step sequence that records each step (BR-F1-05), with the scripted runner and the shared helpers",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/scripted_runner.py",
      "tests/setup/helpers.py",
      "tests/setup/sequences/test_sequence.py",
      "tests/setup/sequences/state_reading_runner.py"
    ],
    "brief": "Write the tests of SetupSequence before the code exists. It saves the setup state, runs the steps not done in order, and records each step running before it starts and done only after all its files are written. A running or failed step is redone from its start after its leftover temporary files are removed, a done step is never run again, and the state is removed once every step is done or skipped. This applies [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), the Lifecycle of [E-F1-02](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), step 5 and alternative flow 5a of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), and NFR-REL-01 and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md).\n\nAlso write two shared test files, which the resume tests of another task import by their full paths:\n- tests/setup/scripted_runner.py, class ScriptedStepRunner(SetupStepRunner), a real runner that writes real files:\n  - __init__(self, kill_at: Optional[str] = None, kill_after_files: bool = False, fail_at: Optional[str] = None, skip: Optional[Dict[str, str]] = None) -> None. Attribute performed: List[str], the step ids passed to perform, in order.\n  - content(self, step: SetupStep, path: str) -> bytes: f\"{step.id} {path}\\n\".encode(\"utf-8\").\n  - perform(self, step: SetupStep, project_root: Path) -> Optional[str], in this order:\n    - it appends step.id to performed;\n    - when step.id is in skip, it returns the reason;\n    - when step.id == fail_at, it raises SEAtomicWriteUnwritable(\"Cannot write {first file}.\", \"Fix the permission, then run hscaffold init again.\");\n    - when step.id == kill_at and not kill_after_files, it writes the first half of the first file's content to AtomicWrite().temporary_path(project_root / first file), or writes nothing when the step has no file, and raises KeyboardInterrupt;\n    - otherwise it writes each file with AtomicWrite().write(project_root / path, content), raises KeyboardInterrupt after the files when step.id == kill_at, and returns None.\n- tests/setup/helpers.py:\n  - CONFIG_TEXT, a few lines of harness.yaml text;\n  - write_config(root: Path) -> Path, which writes harness.yaml;\n  - setup_steps() -> List[SetupStep], five pending steps: 1 \"git-init\" (title \"Git repository\", no file), 2 \"skeleton:python\" (\"pyproject.toml\", \"src/app/__init__.py\"), 3 \"module:tickets\" (\"docs/tickets/README.md\"), 4 \"harness:claude-code:project\" (\"CLAUDE.md\"), 5 \"verify\" (no file);\n  - tree(root: Path) -> Dict[str, bytes], every file below root by POSIX path, for byte-for-byte comparisons.\n\ntests/setup/sequences/test_sequence.py: one TestSetupSequence class, run on tmp_path. Cover the following:\n- begin saves a state whose config-hash is ContentDigest().of_file(harness.yaml) and whose steps are all pending;\n- begin without harness.yaml raises SESetupSequenceConfigUnreadable;\n- an uninterrupted play performs the five steps in order, writes every file and removes .hscaffold/setup.json and the empty .hscaffold/;\n- a kill (KeyboardInterrupt) during step 3 leaves steps 1 and 2 done and step 3 running in the saved state, and the next play performs only steps 3, 4 and 5, removes the leftover temporary file, and ends with tree() equal to the uninterrupted run's;\n- a kill after step 3 wrote its files but before it was recorded: the next play runs step 3 again and the bytes equal the uninterrupted run's;\n- a failure at step 3 records it failed with the error's cause as reason, keeps steps 1 and 2 done, raises SESetupSequenceStepFailed (EXIT_CODE 1, the cause naming the step) and leaves no temporary file;\n- a skipped step is recorded skipped with its reason and is not performed again on a later play;\n- a step is still running in the saved state while perform runs (check it from a runner subclass defined in the test, or by reading the state after a kill);\n- a fixed clock gives the started-at and ended-at written.\n\nWrite no mocks, no docstrings and no __init__.py.\n\nInterface (the tests and the code meet on it): Entity folders hscaffold.modules.setup.step_runners and hscaffold.modules.setup.sequences, each new with an empty __init__.py. They use:\n- hscaffold.models.setup.steps.step.SetupStep: id, title, order, files, needs_run(), as_pending(), as_running(at), as_done(at), as_failed(at, reason), as_skipped(at, reason).\n- hscaffold.models.setup.states.state.SetupState(config_hash, engine_version, steps): with_step(step), steps_to_run(), is_complete(), ordered_steps().\n- hscaffold.modules.setup.states.state_file.SetupStateFile: location(root), read(root), save(state, root) -> Path raising SESetupStateFileUnwritable, remove(root) -> bool.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target), write(target, content) -> bool, remove_leftovers(root, files) -> List[Path] raising SEAtomicWriteLeftoverStuck.\n- hscaffold.managed.digests.digest.ContentDigest: of_file(path) -> str, \"sha256:<64 hex>\".\n- hscaffold.exceptions.SEException: attributes cause and action.\n\nModule hscaffold.modules.setup.step_runners.step_runner: class SetupStepRunner(ABC)\n- @abstractmethod perform(self, step: SetupStep, project_root: Path) -> Optional[str]:\n  - It writes every file of step, each through AtomicWrite.write, so that a file is whole or absent.\n  - It returns None when the step is done, or the reason (str) when the step does not apply and is skipped.\n  - It raises an SEException subclass when it fails.\n  - It is the interface the generation of T2.07 implements.\n\nPackage hscaffold.modules.setup.sequences.exceptions: grouped file exceptions/setup_sequence_errors.py, re-exported in a sorted __all__. The base is SESetupSequenceError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupSequenceConfigUnreadable, SESetupSequenceStepFailed.\n\nModule hscaffold.modules.setup.sequences.sequence: class SetupSequence\n- ClassVar CONFIG_FILE: str = \"harness.yaml\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, clock (a callable returning datetime.now(UTC) when None), state_file (SetupStateFile()), atomic_write (AtomicWrite()), digest (ContentDigest()) and logger. The three objects are built without a logger.\n- config_hash(self) -> str: ContentDigest.of_file(project_root / \"harness.yaml\"). An OSError raises SESetupSequenceConfigUnreadable naming the file.\n- begin(self, steps: Sequence[SetupStep], engine_version: str) -> SetupState: builds SetupState(config_hash=config_hash(), engine_version, steps), saves it with SetupStateFile.save(state, project_root) and returns it. It raises SESetupSequenceConfigUnreadable, SESetupStateFileUnwritable and the model exceptions of SetupState.\n- play(self, state: SetupState) -> SetupState:\n  - For each step of state.steps_to_run(), in order:\n    1. it removes the leftover temporary files of step.files with AtomicWrite.remove_leftovers(project_root, step.files);\n    2. it records the step as_pending().as_running(clock()) with with_step, and saves the state;\n    3. it calls runner.perform(running step, project_root);\n    4. only after perform returns, it records the step as_done(clock()), or as_skipped(clock(), reason) when perform returned a reason, and saves the state.\n  - A step already done or skipped is never passed to the runner.\n  - When perform raises an SEException, it records the step as_failed(clock(), error.cause), saves the state, logs at ERROR, and raises SESetupSequenceStepFailed from the error. Its cause names the step's order and title and the error's cause, and its action is the error's action.\n  - Any other exception, KeyboardInterrupt included, is not caught, so the step stays running in the saved state.\n  - When state.is_complete(), it removes the state with SetupStateFile.remove(project_root) and returns the final state.",
    "done_when": "The three files exist. `uv run ruff check tests/setup` and `uv run ruff format --check tests/setup/scripted_runner.py tests/setup/helpers.py tests/setup/sequences` pass. `uv run pytest tests/setup/sequences -n 2` fails only because hscaffold.modules.setup.sequences or hscaffold.modules.setup.step_runners does not exist yet.",
    "interface": "Entity folders hscaffold.modules.setup.step_runners and hscaffold.modules.setup.sequences, each new with an empty __init__.py. They use:\n- hscaffold.models.setup.steps.step.SetupStep: id, title, order, files, needs_run(), as_pending(), as_running(at), as_done(at), as_failed(at, reason), as_skipped(at, reason).\n- hscaffold.models.setup.states.state.SetupState(config_hash, engine_version, steps): with_step(step), steps_to_run(), is_complete(), ordered_steps().\n- hscaffold.modules.setup.states.state_file.SetupStateFile: location(root), read(root), save(state, root) -> Path raising SESetupStateFileUnwritable, remove(root) -> bool.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target), write(target, content) -> bool, remove_leftovers(root, files) -> List[Path] raising SEAtomicWriteLeftoverStuck.\n- hscaffold.managed.digests.digest.ContentDigest: of_file(path) -> str, \"sha256:<64 hex>\".\n- hscaffold.exceptions.SEException: attributes cause and action.\n\nModule hscaffold.modules.setup.step_runners.step_runner: class SetupStepRunner(ABC)\n- @abstractmethod perform(self, step: SetupStep, project_root: Path) -> Optional[str]:\n  - It writes every file of step, each through AtomicWrite.write, so that a file is whole or absent.\n  - It returns None when the step is done, or the reason (str) when the step does not apply and is skipped.\n  - It raises an SEException subclass when it fails.\n  - It is the interface the generation of T2.07 implements.\n\nPackage hscaffold.modules.setup.sequences.exceptions: grouped file exceptions/setup_sequence_errors.py, re-exported in a sorted __all__. The base is SESetupSequenceError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupSequenceConfigUnreadable, SESetupSequenceStepFailed.\n\nModule hscaffold.modules.setup.sequences.sequence: class SetupSequence\n- ClassVar CONFIG_FILE: str = \"harness.yaml\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, clock (a callable returning datetime.now(UTC) when None), state_file (SetupStateFile()), atomic_write (AtomicWrite()), digest (ContentDigest()) and logger. The three objects are built without a logger.\n- config_hash(self) -> str: ContentDigest.of_file(project_root / \"harness.yaml\"). An OSError raises SESetupSequenceConfigUnreadable naming the file.\n- begin(self, steps: Sequence[SetupStep], engine_version: str) -> SetupState: builds SetupState(config_hash=config_hash(), engine_version, steps), saves it with SetupStateFile.save(state, project_root) and returns it. It raises SESetupSequenceConfigUnreadable, SESetupStateFileUnwritable and the model exceptions of SetupState.\n- play(self, state: SetupState) -> SetupState:\n  - For each step of state.steps_to_run(), in order:\n    1. it removes the leftover temporary files of step.files with AtomicWrite.remove_leftovers(project_root, step.files);\n    2. it records the step as_pending().as_running(clock()) with with_step, and saves the state;\n    3. it calls runner.perform(running step, project_root);\n    4. only after perform returns, it records the step as_done(clock()), or as_skipped(clock(), reason) when perform returned a reason, and saves the state.\n  - A step already done or skipped is never passed to the runner.\n  - When perform raises an SEException, it records the step as_failed(clock(), error.cause), saves the state, logs at ERROR, and raises SESetupSequenceStepFailed from the error. Its cause names the step's order and title and the error's cause, and its action is the error's action.\n  - Any other exception, KeyboardInterrupt included, is not caught, so the step stays running in the saved state.\n  - When state.is_complete(), it removes the state with SetupStateFile.remove(project_root) and returns the final state.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of the resume of an interrupted setup (UC-F1-09)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/setup/resumes/test_resume.py",
      "tests/setup/resumes/test_enums.py",
      "tests/modules/setup/resumes/test_enums.py"
    ],
    "brief": "Write the tests of SetupResume before the code exists. It is the flow of [UC-F1-09 Resume an interrupted setup](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), which covers the acceptance criteria of TICKET.md:\n- AC1: a run killed during the third step skips the first two on the next run and ends byte for byte like an uninterrupted run ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md));\n- AC2: a running or failed step is rerun from its start after its leftovers are removed;\n- AC3: a step that wrote its files but was not recorded is rerun with the same bytes;\n- AC4: a finished setup (no state but a manifest) is refused and no file changes ([BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md));\n- AC5: a changed harness.yaml ([BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)) or a damaged state stops the run, names the file and writes nothing;\n- AC6: with no terminal, or with --config, the resume asks nothing ([BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md));\n- AC7: the state is removed at the end.\n\nThe lines shown follow the Resume state of [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md).\n\n- tests/setup/resumes/test_enums.py: one TestEnums class for ResumeOutcome.\n- tests/setup/resumes/test_resume.py: one TestSetupResume class, run on tmp_path, with real consoles: TerminalConsole(probe=TtyProbe(answers, interactive)) from tests.lifecycle.tty.TtyProbe, whose .output is a StringIO. Use the helpers that another task writes at the same time, imported by their full paths (they may be absent from your worktree; write against the signatures below):\n  - tests.setup.scripted_runner.ScriptedStepRunner(kill_at=None, kill_after_files=False, fail_at=None, skip=None), with performed: List[str]. Its perform writes f\"{step.id} {path}\\n\" through AtomicWrite, kills (KeyboardInterrupt) at kill_at, either after a half-written temporary file or after all the files when kill_after_files, and raises SEAtomicWriteUnwritable at fail_at.\n  - tests.setup.helpers: write_config(root) -> Path, setup_steps() -> List[SetupStep] (five steps: git-init, skeleton:python, module:tickets, harness:claude-code:project, verify), tree(root) -> Dict[str, bytes].\n  - Interrupt a run with SetupSequence(root, ScriptedStepRunner(kill_at=...)): begin(setup_steps(), \"1.0.0\") then play() inside pytest.raises(KeyboardInterrupt). Then resume with a new SetupResume and a fresh ScriptedStepRunner.\n- Cover the following:\n  - AC1 to AC3 and AC7, comparing tree() with that of an uninterrupted run in another tmp folder, and checking performed;\n  - a failed step is rerun on resume;\n  - a step that fails again raises SESetupSequenceStepFailed with exit code 1;\n  - no state and no manifest gives ResumeOutcome.NO_SETUP with the folder unchanged;\n  - no state but .hscaffold/manifest.json raises SESetupResumeFinished with tree() unchanged;\n  - an edited harness.yaml raises SESetupResumeConfigChanged, whose cause names harness.yaml, with tree() unchanged and nothing performed;\n  - a setup.json that is not JSON raises SESetupResumeStateDamaged, whose cause names setup.json and the line, with tree() unchanged;\n  - the answer \"n\" gives DECLINED, prints \"Nothing was changed.\" and leaves tree() unchanged;\n  - an interactive console with an empty answer (Enter) resumes;\n  - a non-interactive console resumes without printing \"Resume the setup?\", and so does config_given=True on an interactive console;\n  - show() prints \"Resuming a setup that stopped at step 3.\", \"1 Git repository: already done, skipped.\" and \"3 ...: will run.\".\n- Write no mocks, no docstrings and no __init__.py.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.resumes (new, empty __init__.py). It uses:\n- hscaffold.modules.setup.sequences.sequence.SetupSequence(project_root, runner, clock=None): config_hash() -> str, begin(steps, engine_version) -> SetupState, play(state) -> SetupState, which raises hscaffold.modules.setup.sequences.exceptions.SESetupSequenceStepFailed and removes the state when every step is done or skipped.\n- hscaffold.modules.setup.step_runners.step_runner.SetupStepRunner.\n- hscaffold.modules.setup.states.state_file.SetupStateFile: read(root) -> Optional[SetupState], location(root). Its errors come from hscaffold.modules.setup.states.exceptions: SESetupStateFileError and its subclasses.\n- hscaffold.models.setup.states.state.SetupState: config_hash, ordered_steps(), first_to_run().\n- hscaffold.models.setup.steps.step.SetupStep: order, title, state, reason, needs_run(), is_finished(). hscaffold.models.setup.steps.enums.SetupStepState.\n- hscaffold.managed.manifests.manifest_file.ManifestFile: location(scope_root) -> Path, the file .hscaffold/manifest.json.\n- hscaffold.terminal.consoles.console.TerminalConsole: line(kind: LineKind, text: str), and probe.is_interactive().\n- hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default=True).ask() -> hscaffold.terminal.prompts.enums.ConfirmAnswer, which is YES, NO, or UNATTENDED when no terminal can answer.\n- hscaffold.terminal.themes.enums.LineKind: DONE, INFORMATION, SKIPPED, WAITING.\n\nModule hscaffold.modules.setup.resumes.enums: @unique class ResumeOutcome(StrEnum): DECLINED = \"declined\", NO_SETUP = \"no-setup\", RESUMED = \"resumed\".\n\nPackage hscaffold.modules.setup.resumes.exceptions: grouped file exceptions/setup_resume_errors.py, re-exported in a sorted __all__. The base is SESetupResumeError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE (1). Its subclasses, sorted: SESetupResumeConfigChanged, SESetupResumeFinished, SESetupResumeStateDamaged.\n\nModule hscaffold.modules.setup.resumes.resume: class SetupResume\n- ClassVar CONFIG_FILE: str = \"harness.yaml\". ClassVar CONFIG_OPTION: str = \"--config\". ClassVar QUESTION: str = \"Resume the setup?\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, config_given: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, config_given, console (TerminalConsole() when None), state_file (SetupStateFile()), manifest_file (ManifestFile()), sequence (SetupSequence(project_root, runner)) and logger. Nothing is built with a logger.\n- find(self) -> Optional[SetupState]: SetupStateFile.read(project_root). Any SESetupStateFileError becomes SESetupResumeStateDamaged, raised from the error. Its cause keeps the state file's path and, for a JSON error, the line. Its action says to remove .hscaffold/setup.json to start the setup over.\n- check_config(self, state: SetupState) -> None: raises SESetupResumeConfigChanged, whose cause names project_root / \"harness.yaml\", when that file is missing or when sequence.config_hash() differs from state.config_hash. Its action says to restore the file or to remove .hscaffold/setup.json to start over. It writes nothing.\n- show(self, state: SetupState) -> None:\n  - First console.line(LineKind.INFORMATION, f\"Resuming a setup that stopped at step {n}.\"), where n is the order of state.first_to_run().\n  - Then one line per step of state.ordered_steps(): a done step gives LineKind.DONE f\"{order} {title}: already done, skipped.\", a skipped step gives LineKind.SKIPPED f\"{order} {title}: skipped.\", and any other step gives LineKind.WAITING f\"{order} {title}: will run.\".\n- confirm(self) -> bool: True, with no question and nothing read, when config_given. Else ConfirmPrompt(console, QUESTION, CONFIG_OPTION, default=True).ask(): YES and UNATTENDED (no terminal) give True, and NO gives False.\n- resume(self) -> ResumeOutcome:\n  - state = find().\n  - With no state, it raises SESetupResumeFinished naming the folder when manifest_file.location(project_root) exists (BR-F1-04). Otherwise it returns NO_SETUP and writes nothing.\n  - With a state, it calls check_config(state), show(state) and confirm(). On a refusal it prints console.line(LineKind.INFORMATION, \"Nothing was changed.\") and returns DECLINED with no file changed. Otherwise it calls sequence.play(state), which removes the state at the end, and returns RESUMED.\n  - SESetupResumeStateDamaged, SESetupResumeConfigChanged and SESetupResumeFinished are raised before any file is written. SESetupSequenceStepFailed passes through. Each refusal is logged at ERROR before it is raised.",
    "done_when": "Both files exist. `uv run ruff check tests/setup/resumes` and `uv run ruff format --check tests/setup/resumes` pass. `uv run pytest tests/setup/resumes -n 2` fails only because hscaffold.modules.setup.resumes (or a module it imports that is still to be built, tests.setup.helpers and tests.setup.scripted_runner included) does not exist yet.",
    "interface": "Entity folder hscaffold.modules.setup.resumes (new, empty __init__.py). It uses:\n- hscaffold.modules.setup.sequences.sequence.SetupSequence(project_root, runner, clock=None): config_hash() -> str, begin(steps, engine_version) -> SetupState, play(state) -> SetupState, which raises hscaffold.modules.setup.sequences.exceptions.SESetupSequenceStepFailed and removes the state when every step is done or skipped.\n- hscaffold.modules.setup.step_runners.step_runner.SetupStepRunner.\n- hscaffold.modules.setup.states.state_file.SetupStateFile: read(root) -> Optional[SetupState], location(root). Its errors come from hscaffold.modules.setup.states.exceptions: SESetupStateFileError and its subclasses.\n- hscaffold.models.setup.states.state.SetupState: config_hash, ordered_steps(), first_to_run().\n- hscaffold.models.setup.steps.step.SetupStep: order, title, state, reason, needs_run(), is_finished(). hscaffold.models.setup.steps.enums.SetupStepState.\n- hscaffold.managed.manifests.manifest_file.ManifestFile: location(scope_root) -> Path, the file .hscaffold/manifest.json.\n- hscaffold.terminal.consoles.console.TerminalConsole: line(kind: LineKind, text: str), and probe.is_interactive().\n- hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default=True).ask() -> hscaffold.terminal.prompts.enums.ConfirmAnswer, which is YES, NO, or UNATTENDED when no terminal can answer.\n- hscaffold.terminal.themes.enums.LineKind: DONE, INFORMATION, SKIPPED, WAITING.\n\nModule hscaffold.modules.setup.resumes.enums: @unique class ResumeOutcome(StrEnum): DECLINED = \"declined\", NO_SETUP = \"no-setup\", RESUMED = \"resumed\".\n\nPackage hscaffold.modules.setup.resumes.exceptions: grouped file exceptions/setup_resume_errors.py, re-exported in a sorted __all__. The base is SESetupResumeError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE (1). Its subclasses, sorted: SESetupResumeConfigChanged, SESetupResumeFinished, SESetupResumeStateDamaged.\n\nModule hscaffold.modules.setup.resumes.resume: class SetupResume\n- ClassVar CONFIG_FILE: str = \"harness.yaml\". ClassVar CONFIG_OPTION: str = \"--config\". ClassVar QUESTION: str = \"Resume the setup?\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, config_given: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, config_given, console (TerminalConsole() when None), state_file (SetupStateFile()), manifest_file (ManifestFile()), sequence (SetupSequence(project_root, runner)) and logger. Nothing is built with a logger.\n- find(self) -> Optional[SetupState]: SetupStateFile.read(project_root). Any SESetupStateFileError becomes SESetupResumeStateDamaged, raised from the error. Its cause keeps the state file's path and, for a JSON error, the line. Its action says to remove .hscaffold/setup.json to start the setup over.\n- check_config(self, state: SetupState) -> None: raises SESetupResumeConfigChanged, whose cause names project_root / \"harness.yaml\", when that file is missing or when sequence.config_hash() differs from state.config_hash. Its action says to restore the file or to remove .hscaffold/setup.json to start over. It writes nothing.\n- show(self, state: SetupState) -> None:\n  - First console.line(LineKind.INFORMATION, f\"Resuming a setup that stopped at step {n}.\"), where n is the order of state.first_to_run().\n  - Then one line per step of state.ordered_steps(): a done step gives LineKind.DONE f\"{order} {title}: already done, skipped.\", a skipped step gives LineKind.SKIPPED f\"{order} {title}: skipped.\", and any other step gives LineKind.WAITING f\"{order} {title}: will run.\".\n- confirm(self) -> bool: True, with no question and nothing read, when config_given. Else ConfirmPrompt(console, QUESTION, CONFIG_OPTION, default=True).ask(): YES and UNATTENDED (no terminal) give True, and NO gives False.\n- resume(self) -> ResumeOutcome:\n  - state = find().\n  - With no state, it raises SESetupResumeFinished naming the folder when manifest_file.location(project_root) exists (BR-F1-04). Otherwise it returns NO_SETUP and writes nothing.\n  - With a state, it calls check_config(state), show(state) and confirm(). On a refusal it prints console.line(LineKind.INFORMATION, \"Nothing was changed.\") and returns DECLINED with no file changed. Otherwise it calls sequence.play(state), which removes the state at the end, and returns RESUMED.\n  - SESetupResumeStateDamaged, SESetupResumeConfigChanged and SESetupResumeFinished are raised before any file is written. SESetupSequenceStepFailed passes through. Each refusal is logged at ERROR before it is raised.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Build the setup step model and its enums (E-F1-02)",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/setup/__init__.py",
      "src/hscaffold/models/setup/steps/__init__.py",
      "src/hscaffold/models/setup/steps/enums.py",
      "src/hscaffold/models/setup/steps/step.py",
      "src/hscaffold/models/setup/steps/exceptions/__init__.py",
      "src/hscaffold/models/setup/steps/exceptions/setup_step_exceptions.py"
    ],
    "brief": "Build the Pydantic model of one setup step and its enums, as the interface pins them, so that tests/models/setup/steps/ passes. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (Fields, Lifecycle) and [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md). Placed as [Repository layout](docs/specs/03-technical/repository-layout.md) and D37 say.\n\n- Follow AGENT.md, sections Pydantic models, Exceptions, File shape, Docstrings and Typing. Copy the shape of src/hscaffold/models/managed/manifests/manifest.py: kebab aliases, frozen, validators named validate_<field> in mode=\"before\" with no @classmethod, and the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- The models layer imports only hscaffold.models and hscaffold.exceptions, and never logs.\n- The exceptions sit in exceptions/setup_step_exceptions.py, with SEInvalidSetupStepException first and the others sorted after it, re-exported by exceptions/__init__.py in a sorted __all__.\n- The enums are in enums.py, sorted by name, each with @unique and its members under Attributes:.\n- The __init__.py files are empty but for `from __future__ import annotations` where the package needs it, as the other models packages do.\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Package hscaffold.models.setup (new, empty __init__.py), entity folder hscaffold.models.setup.steps (new, empty __init__.py).\n\nModule hscaffold.models.setup.steps.enums (src/hscaffold/models/setup/steps/enums.py). Both are @unique StrEnum, sorted by name, with their members under Attributes:\n- class SetupStepKind(StrEnum): CI = \"ci\", GIT_INIT = \"git-init\", HARNESS = \"harness\", MODULE = \"module\", SKELETON = \"skeleton\", VERIFY = \"verify\".\n- class SetupStepState(StrEnum): DONE = \"done\", FAILED = \"failed\", PENDING = \"pending\", RUNNING = \"running\", SKIPPED = \"skipped\".\n\nPackage hscaffold.models.setup.steps.exceptions: grouped file exceptions/setup_step_exceptions.py, re-exported by exceptions/__init__.py in a sorted __all__. The base is SEInvalidSetupStepException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState, SESetupStepInvalidTitle.\n\nModule hscaffold.models.setup.steps.step: class SetupStep(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), as hscaffold.models.managed.manifests.manifest.Manifest. Keys are read and written in kebab-case only.\n- ClassVar ORDER_MIN: int = 1.\n- Fields, with the key in the file in brackets:\n  - id: str [\"id\"]. Stripped. Either \"<kind>\" or \"<kind>:<name>\", where <kind> is a SetupStepKind value and <name> (all the text after the first colon, which may hold more colons, as in \"harness:claude-code:project\") is non-empty and holds no whitespace. Anything else raises SESetupStepInvalidId.\n  - title: str [\"title\"]. Stripped and non-empty, else SESetupStepInvalidTitle.\n  - order: int [\"order\"]. An int, not a bool, >= ORDER_MIN, else SESetupStepInvalidOrder.\n  - state: SetupStepState [\"state\"]. A SetupStepState or one of its values, else SESetupStepInvalidState.\n  - files: List[str] [\"files\"]. A list, possibly empty, of stripped, non-empty, unique, relative POSIX paths: no backslash, no leading \"/\", no drive such as \"C:\", and no \".\" or \"..\" part. Anything else raises SESetupStepInvalidFiles.\n  - started_at: Optional[datetime] [\"started-at\"] = None. None, a timezone-aware datetime, or an ISO 8601 string with \"Z\" or an offset, converted to UTC. A naive datetime or any other value raises SESetupStepInvalidStartedAt.\n  - ended_at: Optional[datetime] [\"ended-at\"] = None. The same rule, raising SESetupStepInvalidEndedAt.\n  - reason: Optional[str] [\"reason\"] = None. None, or a stripped non-empty string, else SESetupStepInvalidReason.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- Public members. A model never logs:\n  - kind (property) -> SetupStepKind: the kind before the first colon of id.\n  - needs_run() -> bool: True when state is PENDING, RUNNING or FAILED.\n  - is_finished() -> bool: True when state is DONE or SKIPPED.\n  - as_pending() -> SetupStep: a new step in state PENDING, with started_at, ended_at and reason None and the other fields kept.\n  - as_running(at: datetime) -> SetupStep: state RUNNING, started_at=at, ended_at and reason None.\n  - as_done(at: datetime) -> SetupStep: state DONE, ended_at=at, reason None, started_at kept.\n  - as_failed(at: datetime, reason: str) -> SetupStep: state FAILED, ended_at=at, reason=reason.\n  - as_skipped(at: datetime, reason: str) -> SetupStep: state SKIPPED, ended_at=at, reason=reason.\n  - Each as_* method builds the new step with model_validate on the dumped data, so the validators and their exceptions apply.\n- model_dump(mode=\"json\", by_alias=True, exclude_none=True) gives kebab keys and UTC timestamps written with a trailing \"Z\", such as \"2026-12-03T10:00:00Z\".",
    "done_when": "`uv run pytest tests/models/setup/steps -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/models/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/models/setup.",
    "interface": "Package hscaffold.models.setup (new, empty __init__.py), entity folder hscaffold.models.setup.steps (new, empty __init__.py).\n\nModule hscaffold.models.setup.steps.enums (src/hscaffold/models/setup/steps/enums.py). Both are @unique StrEnum, sorted by name, with their members under Attributes:\n- class SetupStepKind(StrEnum): CI = \"ci\", GIT_INIT = \"git-init\", HARNESS = \"harness\", MODULE = \"module\", SKELETON = \"skeleton\", VERIFY = \"verify\".\n- class SetupStepState(StrEnum): DONE = \"done\", FAILED = \"failed\", PENDING = \"pending\", RUNNING = \"running\", SKIPPED = \"skipped\".\n\nPackage hscaffold.models.setup.steps.exceptions: grouped file exceptions/setup_step_exceptions.py, re-exported by exceptions/__init__.py in a sorted __all__. The base is SEInvalidSetupStepException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStepInvalidEndedAt, SESetupStepInvalidFiles, SESetupStepInvalidId, SESetupStepInvalidOrder, SESetupStepInvalidReason, SESetupStepInvalidStartedAt, SESetupStepInvalidState, SESetupStepInvalidTitle.\n\nModule hscaffold.models.setup.steps.step: class SetupStep(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True), as hscaffold.models.managed.manifests.manifest.Manifest. Keys are read and written in kebab-case only.\n- ClassVar ORDER_MIN: int = 1.\n- Fields, with the key in the file in brackets:\n  - id: str [\"id\"]. Stripped. Either \"<kind>\" or \"<kind>:<name>\", where <kind> is a SetupStepKind value and <name> (all the text after the first colon, which may hold more colons, as in \"harness:claude-code:project\") is non-empty and holds no whitespace. Anything else raises SESetupStepInvalidId.\n  - title: str [\"title\"]. Stripped and non-empty, else SESetupStepInvalidTitle.\n  - order: int [\"order\"]. An int, not a bool, >= ORDER_MIN, else SESetupStepInvalidOrder.\n  - state: SetupStepState [\"state\"]. A SetupStepState or one of its values, else SESetupStepInvalidState.\n  - files: List[str] [\"files\"]. A list, possibly empty, of stripped, non-empty, unique, relative POSIX paths: no backslash, no leading \"/\", no drive such as \"C:\", and no \".\" or \"..\" part. Anything else raises SESetupStepInvalidFiles.\n  - started_at: Optional[datetime] [\"started-at\"] = None. None, a timezone-aware datetime, or an ISO 8601 string with \"Z\" or an offset, converted to UTC. A naive datetime or any other value raises SESetupStepInvalidStartedAt.\n  - ended_at: Optional[datetime] [\"ended-at\"] = None. The same rule, raising SESetupStepInvalidEndedAt.\n  - reason: Optional[str] [\"reason\"] = None. None, or a stripped non-empty string, else SESetupStepInvalidReason.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- Public members. A model never logs:\n  - kind (property) -> SetupStepKind: the kind before the first colon of id.\n  - needs_run() -> bool: True when state is PENDING, RUNNING or FAILED.\n  - is_finished() -> bool: True when state is DONE or SKIPPED.\n  - as_pending() -> SetupStep: a new step in state PENDING, with started_at, ended_at and reason None and the other fields kept.\n  - as_running(at: datetime) -> SetupStep: state RUNNING, started_at=at, ended_at and reason None.\n  - as_done(at: datetime) -> SetupStep: state DONE, ended_at=at, reason None, started_at kept.\n  - as_failed(at: datetime, reason: str) -> SetupStep: state FAILED, ended_at=at, reason=reason.\n  - as_skipped(at: datetime, reason: str) -> SetupStep: state SKIPPED, ended_at=at, reason=reason.\n  - Each as_* method builds the new step with model_validate on the dumped data, so the validators and their exceptions apply.\n- model_dump(mode=\"json\", by_alias=True, exclude_none=True) gives kebab keys and UTC timestamps written with a trailing \"Z\", such as \"2026-12-03T10:00:00Z\".",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Build the atomic write and the leftover removal (BR-F1-05)",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/modules/setup/atomic_writes/__init__.py",
      "src/hscaffold/modules/setup/atomic_writes/atomic_write.py",
      "src/hscaffold/modules/setup/atomic_writes/exceptions/__init__.py",
      "src/hscaffold/modules/setup/atomic_writes/exceptions/atomic_write_errors.py"
    ],
    "brief": "Build AtomicWrite as the interface pins it, so that tests/setup/atomic_writes/ passes. It writes each file to a temporary name and renames it, so that a kill never leaves a half-written file, and it removes the leftover temporary files of a step before the step runs again. This applies [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), step 5 of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md). The code goes in src/hscaffold/modules/setup/, as [Repository layout](docs/specs/03-technical/repository-layout.md) says.\n\n- Follow AGENT.md, sections Logging, Exceptions, Messages and File shape: the logger as last argument, stored by the class itself; lazy log arguments; DEBUG for the steps, INFO for what was done, WARNING for what it recovers from, ERROR just before each raise; `raise ... from error`; one sentence per message line, the first ending with `# noqa: E501` when there are two.\n- Copy the error-file shape of src/hscaffold/managed/exceptions/manifest_file_errors.py: base first, re-exported by exceptions/__init__.py in a sorted __all__.\n- Use os.replace for the rename, and open files with encoding only where text is written. Here every write is bytes.\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.atomic_writes (new, empty __init__.py).\n\nPackage hscaffold.modules.setup.atomic_writes.exceptions: grouped file exceptions/atomic_write_errors.py, re-exported in a sorted __all__. The base is SEAtomicWriteError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable.\n\nModule hscaffold.modules.setup.atomic_writes.atomic_write: class AtomicWrite\n- ClassVar TEMPORARY_SUFFIX: str = \".hscaffold-tmp\".\n- __init__(self, logger: Optional[Logger] = None) -> None stores self.logger = logger if logger else getLogger(__name__).\n- temporary_path(self, target: Path) -> Path: target.with_name(target.name + TEMPORARY_SUFFIX), in the same folder as target.\n- write(self, target: Path, content: bytes) -> bool:\n  - When target is already a file holding exactly content, it leaves the file untouched and returns False.\n  - Else it creates the missing parent folders, writes content to temporary_path(target), replaces target with it through os.replace, and returns True.\n  - On an OSError it removes the temporary file if there is one and raises SEAtomicWriteUnwritable, whose cause names target. Target is never left half-written.\n- remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:\n  - For each relative POSIX path in files, it removes temporary_path(root / path) when that file exists.\n  - It returns the removed paths in the order of files and leaves every other file untouched.\n  - An OSError while removing raises SEAtomicWriteLeftoverStuck, whose cause names the path.\n- It logs only paths and counts, never content: DEBUG for the steps, INFO for what was written or removed, ERROR before each raise.",
    "done_when": "`uv run pytest tests/setup/atomic_writes -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup/atomic_writes` pass, and `uv run mypy src/hscaffold` reports no error in that folder.",
    "interface": "Entity folder hscaffold.modules.setup.atomic_writes (new, empty __init__.py).\n\nPackage hscaffold.modules.setup.atomic_writes.exceptions: grouped file exceptions/atomic_write_errors.py, re-exported in a sorted __all__. The base is SEAtomicWriteError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SEAtomicWriteLeftoverStuck, SEAtomicWriteUnwritable.\n\nModule hscaffold.modules.setup.atomic_writes.atomic_write: class AtomicWrite\n- ClassVar TEMPORARY_SUFFIX: str = \".hscaffold-tmp\".\n- __init__(self, logger: Optional[Logger] = None) -> None stores self.logger = logger if logger else getLogger(__name__).\n- temporary_path(self, target: Path) -> Path: target.with_name(target.name + TEMPORARY_SUFFIX), in the same folder as target.\n- write(self, target: Path, content: bytes) -> bool:\n  - When target is already a file holding exactly content, it leaves the file untouched and returns False.\n  - Else it creates the missing parent folders, writes content to temporary_path(target), replaces target with it through os.replace, and returns True.\n  - On an OSError it removes the temporary file if there is one and raises SEAtomicWriteUnwritable, whose cause names target. Target is never left half-written.\n- remove_leftovers(self, root: Path, files: Sequence[str]) -> List[Path]:\n  - For each relative POSIX path in files, it removes temporary_path(root / path) when that file exists.\n  - It returns the removed paths in the order of files and leaves every other file untouched.\n  - An OSError while removing raises SEAtomicWriteLeftoverStuck, whose cause names the path.\n- It logs only paths and counts, never content: DEBUG for the steps, INFO for what was written or removed, ERROR before each raise.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Build the setup state model (E-F1-02)",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      "src/hscaffold/models/setup/states/__init__.py",
      "src/hscaffold/models/setup/states/state.py",
      "src/hscaffold/models/setup/states/exceptions/__init__.py",
      "src/hscaffold/models/setup/states/exceptions/setup_state_exceptions.py"
    ],
    "brief": "Build the Pydantic model of the setup state, with its steps, config-hash and engine version, as the interface pins it, so that tests/models/setup/states/ passes. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (\"The state also holds config-hash ... and the engine version\", Lifecycle), [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md). Placed as [Repository layout](docs/specs/03-technical/repository-layout.md) and D37 say.\n\n- Follow AGENT.md, sections Pydantic models, Exceptions, File shape, Docstrings and Typing. Copy the shape of src/hscaffold/models/managed/manifests/manifest.py, including its @model_validator(mode=\"after\") with `# noqa: N804`.\n- The models layer imports only hscaffold.models and hscaffold.exceptions, and never logs.\n- The exceptions sit in exceptions/setup_state_exceptions.py, base first, re-exported in a sorted __all__.\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.models.setup.states (new, empty __init__.py). It builds on hscaffold.models.setup.steps.step.SetupStep and hscaffold.models.setup.steps.enums.SetupStepState:\n- SetupStep is a frozen model with kebab keys. Its fields are id, title, order, state, files, started_at [\"started-at\"], ended_at [\"ended-at\"] and reason.\n- SetupStep.needs_run() -> bool is True for pending, running and failed. SetupStep.is_finished() -> bool is True for done and skipped.\n\nPackage hscaffold.models.setup.states.exceptions: grouped file exceptions/setup_state_exceptions.py, re-exported in a sorted __all__. The base is SEInvalidSetupStateException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep.\n\nModule hscaffold.models.setup.states.state: class SetupState(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True).\n- ClassVar CONFIG_HASH_PREFIX: str = \"sha256:\". ClassVar CONFIG_HASH_HEX_LENGTH: int = 64.\n- Fields:\n  - config_hash: str [\"config-hash\"]. \"sha256:\" followed by exactly 64 lowercase hexadecimal characters, the format of hscaffold.managed.digests.digest.ContentDigest. Else SESetupStateInvalidConfigHash.\n  - engine_version: str [\"engine-version\"]. Stripped and non-empty, else SESetupStateInvalidEngineVersion.\n  - steps: List[SetupStep] [\"steps\"]. A non-empty list, else SESetupStateInvalidSteps.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- @model_validator(mode=\"after\") validate_unique_steps: two steps with one id raise SESetupStateDuplicateId, and two with one order raise SESetupStateDuplicateOrder.\n- Public methods. A model never logs:\n  - ordered_steps() -> List[SetupStep]: the steps sorted by order.\n  - step(step_id: str) -> Optional[SetupStep]: the step with that id, or None.\n  - with_step(step: SetupStep) -> SetupState: a new state in which the step with the same id is replaced. Raises SESetupStateUnknownStep when no step has that id.\n  - steps_to_run() -> List[SetupStep]: the steps whose needs_run() is True, sorted by order.\n  - first_to_run() -> Optional[SetupStep]: the first of steps_to_run(), or None.\n  - is_complete() -> bool: True when every step is_finished().",
    "done_when": "`uv run pytest tests/models/setup -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/models/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/models/setup.",
    "interface": "Entity folder hscaffold.models.setup.states (new, empty __init__.py). It builds on hscaffold.models.setup.steps.step.SetupStep and hscaffold.models.setup.steps.enums.SetupStepState:\n- SetupStep is a frozen model with kebab keys. Its fields are id, title, order, state, files, started_at [\"started-at\"], ended_at [\"ended-at\"] and reason.\n- SetupStep.needs_run() -> bool is True for pending, running and failed. SetupStep.is_finished() -> bool is True for done and skipped.\n\nPackage hscaffold.models.setup.states.exceptions: grouped file exceptions/setup_state_exceptions.py, re-exported in a sorted __all__. The base is SEInvalidSetupStateException(hscaffold.exceptions.SEInvalidModelException), with constructor (cause: str, action: str) and EXIT_CODE ExitCode.USAGE. Its subclasses, sorted: SESetupStateDuplicateId, SESetupStateDuplicateOrder, SESetupStateInvalidConfigHash, SESetupStateInvalidEngineVersion, SESetupStateInvalidSteps, SESetupStateUnknownStep.\n\nModule hscaffold.models.setup.states.state: class SetupState(pydantic.BaseModel)\n- model_config = ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=False, serialize_by_alias=True).\n- ClassVar CONFIG_HASH_PREFIX: str = \"sha256:\". ClassVar CONFIG_HASH_HEX_LENGTH: int = 64.\n- Fields:\n  - config_hash: str [\"config-hash\"]. \"sha256:\" followed by exactly 64 lowercase hexadecimal characters, the format of hscaffold.managed.digests.digest.ContentDigest. Else SESetupStateInvalidConfigHash.\n  - engine_version: str [\"engine-version\"]. Stripped and non-empty, else SESetupStateInvalidEngineVersion.\n  - steps: List[SetupStep] [\"steps\"]. A non-empty list, else SESetupStateInvalidSteps.\n- Validators are validate_<field>, mode=\"before\", with no @classmethod. Each raises its own exception with the message \"Invalid <key>: {value!r}.\" then \"Must be ...\".\n- @model_validator(mode=\"after\") validate_unique_steps: two steps with one id raise SESetupStateDuplicateId, and two with one order raise SESetupStateDuplicateOrder.\n- Public methods. A model never logs:\n  - ordered_steps() -> List[SetupStep]: the steps sorted by order.\n  - step(step_id: str) -> Optional[SetupStep]: the step with that id, or None.\n  - with_step(step: SetupStep) -> SetupState: a new state in which the step with the same id is replaced. Raises SESetupStateUnknownStep when no step has that id.\n  - steps_to_run() -> List[SetupStep]: the steps whose needs_run() is True, sorted by order.\n  - first_to_run() -> Optional[SetupStep]: the first of steps_to_run(), or None.\n  - is_complete() -> bool: True when every step is_finished().",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Build the setup state file .hscaffold/setup.json (E-F1-02)",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/modules/setup/states/__init__.py",
      "src/hscaffold/modules/setup/states/state_file.py",
      "src/hscaffold/modules/setup/states/exceptions/__init__.py",
      "src/hscaffold/modules/setup/states/exceptions/setup_state_file_errors.py"
    ],
    "brief": "Build SetupStateFile as the interface pins it, so that tests/setup/states/ passes. It is the one class that reads, validates, writes (to a temporary name, then a rename) and removes .hscaffold/setup.json. Specified in [E-F1-02 Setup step](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md) (Where it is stored, Format and validation) and the error flow \"The setup state is damaged\" of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), which names the file and the line. The file is removed at the end so that two setups leave identical folders ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)).\n\n- Copy the shape of src/hscaffold/managed/manifests/manifest_file.py (_read_text, _parse_json, parse, to_model, to_json, save), with these changes: write through AtomicWrite, and turn model exceptions and ValidationError into SESetupStateFileInvalid with the path in the cause.\n- Follow AGENT.md, sections Logging, Exceptions, Messages, File shape and Data (encoding=\"utf-8\"). Never log the file's text or an exception message, only paths and type(error).__name__.\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.states (new, empty __init__.py). It uses:\n- hscaffold.models.setup.states.state.SetupState: fields config_hash [\"config-hash\"], engine_version [\"engine-version\"] and steps; method ordered_steps().\n- hscaffold.models.setup.states.exceptions.SEInvalidSetupStateException and hscaffold.models.setup.steps.exceptions.SEInvalidSetupStepException.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target) -> Path, and write(target, content) -> bool, which raises SEAtomicWriteUnwritable from hscaffold.modules.setup.atomic_writes.exceptions.\n\nPackage hscaffold.modules.setup.states.exceptions: grouped file exceptions/setup_state_file_errors.py, re-exported in a sorted __all__. The base is SESetupStateFileError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable.\n\nModule hscaffold.modules.setup.states.state_file: class SetupStateFile\n- ClassVar FOLDER_NAME: str = \".hscaffold\". ClassVar FILE_NAME: str = \"setup.json\".\n- __init__(self, logger: Optional[Logger] = None) -> None. Attributes: atomic_write (AtomicWrite(), built without a logger) and logger.\n- location(self, project_root: Path) -> Path: project_root / \".hscaffold\" / \"setup.json\".\n- exists(self, project_root: Path) -> bool: whether that file exists.\n- read(self, project_root: Path) -> Optional[SetupState]: None when the file does not exist, else parse(location(project_root)).\n- parse(self, path: Path) -> SetupState. Every cause holds the path. It raises:\n  - SESetupStateFileUnreadable when path is a folder, cannot be read or is not UTF-8;\n  - SESetupStateFileUnparsable when the text is not JSON, with the cause \"Cannot parse {path} at line {lineno}, column {colno}.\";\n  - SESetupStateFileInvalid on an SEInvalidSetupStateException, an SEInvalidSetupStepException or a pydantic ValidationError, with a cause that starts with the path and names the field.\n- to_json(self, state: SetupState) -> str: model_dump(mode=\"json\", by_alias=True, exclude_none=True) with the steps sorted by order, then json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + \"\\n\".\n- save(self, state: SetupState, project_root: Path) -> Path: writes to_json(state), encoded as UTF-8, through AtomicWrite.write (a temporary name, then a rename), creating .hscaffold/ if needed, and returns the path. SEAtomicWriteUnwritable becomes SESetupStateFileUnwritable, raised from the error.\n- remove(self, project_root: Path) -> bool:\n  - It removes setup.json and its leftover setup.json.hscaffold-tmp, then removes the .hscaffold/ folder only when it is empty.\n  - It returns True when setup.json existed.\n  - An OSError raises SESetupStateFileUnwritable.\n- It logs only paths and type names, never the file's text.",
    "done_when": "`uv run pytest tests/setup/states -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup/states` pass, and `uv run mypy src/hscaffold` reports no error in that folder.",
    "interface": "Entity folder hscaffold.modules.setup.states (new, empty __init__.py). It uses:\n- hscaffold.models.setup.states.state.SetupState: fields config_hash [\"config-hash\"], engine_version [\"engine-version\"] and steps; method ordered_steps().\n- hscaffold.models.setup.states.exceptions.SEInvalidSetupStateException and hscaffold.models.setup.steps.exceptions.SEInvalidSetupStepException.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target) -> Path, and write(target, content) -> bool, which raises SEAtomicWriteUnwritable from hscaffold.modules.setup.atomic_writes.exceptions.\n\nPackage hscaffold.modules.setup.states.exceptions: grouped file exceptions/setup_state_file_errors.py, re-exported in a sorted __all__. The base is SESetupStateFileError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupStateFileInvalid, SESetupStateFileUnparsable, SESetupStateFileUnreadable, SESetupStateFileUnwritable.\n\nModule hscaffold.modules.setup.states.state_file: class SetupStateFile\n- ClassVar FOLDER_NAME: str = \".hscaffold\". ClassVar FILE_NAME: str = \"setup.json\".\n- __init__(self, logger: Optional[Logger] = None) -> None. Attributes: atomic_write (AtomicWrite(), built without a logger) and logger.\n- location(self, project_root: Path) -> Path: project_root / \".hscaffold\" / \"setup.json\".\n- exists(self, project_root: Path) -> bool: whether that file exists.\n- read(self, project_root: Path) -> Optional[SetupState]: None when the file does not exist, else parse(location(project_root)).\n- parse(self, path: Path) -> SetupState. Every cause holds the path. It raises:\n  - SESetupStateFileUnreadable when path is a folder, cannot be read or is not UTF-8;\n  - SESetupStateFileUnparsable when the text is not JSON, with the cause \"Cannot parse {path} at line {lineno}, column {colno}.\";\n  - SESetupStateFileInvalid on an SEInvalidSetupStateException, an SEInvalidSetupStepException or a pydantic ValidationError, with a cause that starts with the path and names the field.\n- to_json(self, state: SetupState) -> str: model_dump(mode=\"json\", by_alias=True, exclude_none=True) with the steps sorted by order, then json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + \"\\n\".\n- save(self, state: SetupState, project_root: Path) -> Path: writes to_json(state), encoded as UTF-8, through AtomicWrite.write (a temporary name, then a rename), creating .hscaffold/ if needed, and returns the path. SEAtomicWriteUnwritable becomes SESetupStateFileUnwritable, raised from the error.\n- remove(self, project_root: Path) -> bool:\n  - It removes setup.json and its leftover setup.json.hscaffold-tmp, then removes the .hscaffold/ folder only when it is empty.\n  - It returns True when setup.json existed.\n  - An OSError raises SESetupStateFileUnwritable.\n- It logs only paths and type names, never the file's text.",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "Build the step runner interface and the step sequence that records each step (BR-F1-05)",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/modules/setup/step_runners/__init__.py",
      "src/hscaffold/modules/setup/step_runners/step_runner.py",
      "src/hscaffold/modules/setup/sequences/__init__.py",
      "src/hscaffold/modules/setup/sequences/sequence.py",
      "src/hscaffold/modules/setup/sequences/exceptions/__init__.py",
      "src/hscaffold/modules/setup/sequences/exceptions/setup_sequence_errors.py",
      "tests/conventions/helpers.py"
    ],
    "brief": "Build the abstract SetupStepRunner, which T2.07's generation implements, and SetupSequence, as the interface pins them, so that tests/setup/sequences/ passes. The sequence:\n- saves the setup state, with the hash of harness.yaml;\n- runs only the steps not done, in order, after removing the leftover temporary files of each;\n- records a step running before it starts, and done or skipped only after perform has returned, that is, after all its files are written;\n- records a failure as failed with its cause, and leaves a step running when it is killed;\n- removes the state when every step is done or skipped.\n\nSpecified in [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), the Lifecycle of [E-F1-02](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), step 5 and flow 5a of [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), [REQ-T01-03](docs/specs/03-technical/t01-engine-core/requirements/req-t01-03-every-command-can-run-again-and-does-nothing-twice.md), and NFR-REL-01 and NFR-REL-04 of [Reliability and repeatability](docs/specs/05-non-functional/reliability-and-repeatability.md).\n\n- The runner's method is perform, never run: the runnable-lifecycle rule refuses a run method outside Runnable.\n- Catch only SEException from perform. KeyboardInterrupt and other exceptions pass through untouched, so that a stop leaves the step running (S-F1-04, Ctrl+C).\n- Follow AGENT.md, sections Logging (INFO per step recorded, ERROR before each raise, no file content), Exceptions, Messages and File shape. Build SetupStateFile, AtomicWrite and ContentDigest without a logger.\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Entity folders hscaffold.modules.setup.step_runners and hscaffold.modules.setup.sequences, each new with an empty __init__.py. They use:\n- hscaffold.models.setup.steps.step.SetupStep: id, title, order, files, needs_run(), as_pending(), as_running(at), as_done(at), as_failed(at, reason), as_skipped(at, reason).\n- hscaffold.models.setup.states.state.SetupState(config_hash, engine_version, steps): with_step(step), steps_to_run(), is_complete(), ordered_steps().\n- hscaffold.modules.setup.states.state_file.SetupStateFile: location(root), read(root), save(state, root) -> Path raising SESetupStateFileUnwritable, remove(root) -> bool.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target), write(target, content) -> bool, remove_leftovers(root, files) -> List[Path] raising SEAtomicWriteLeftoverStuck.\n- hscaffold.managed.digests.digest.ContentDigest: of_file(path) -> str, \"sha256:<64 hex>\".\n- hscaffold.exceptions.SEException: attributes cause and action.\n\nModule hscaffold.modules.setup.step_runners.step_runner: class SetupStepRunner(ABC)\n- @abstractmethod perform(self, step: SetupStep, project_root: Path) -> Optional[str]:\n  - It writes every file of step, each through AtomicWrite.write, so that a file is whole or absent.\n  - It returns None when the step is done, or the reason (str) when the step does not apply and is skipped.\n  - It raises an SEException subclass when it fails.\n  - It is the interface the generation of T2.07 implements.\n\nPackage hscaffold.modules.setup.sequences.exceptions: grouped file exceptions/setup_sequence_errors.py, re-exported in a sorted __all__. The base is SESetupSequenceError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupSequenceConfigUnreadable, SESetupSequenceStepFailed.\n\nModule hscaffold.modules.setup.sequences.sequence: class SetupSequence\n- ClassVar CONFIG_FILE: str = \"harness.yaml\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, clock (a callable returning datetime.now(UTC) when None), state_file (SetupStateFile()), atomic_write (AtomicWrite()), digest (ContentDigest()) and logger. The three objects are built without a logger.\n- config_hash(self) -> str: ContentDigest.of_file(project_root / \"harness.yaml\"). An OSError raises SESetupSequenceConfigUnreadable naming the file.\n- begin(self, steps: Sequence[SetupStep], engine_version: str) -> SetupState: builds SetupState(config_hash=config_hash(), engine_version, steps), saves it with SetupStateFile.save(state, project_root) and returns it. It raises SESetupSequenceConfigUnreadable, SESetupStateFileUnwritable and the model exceptions of SetupState.\n- play(self, state: SetupState) -> SetupState:\n  - For each step of state.steps_to_run(), in order:\n    1. it removes the leftover temporary files of step.files with AtomicWrite.remove_leftovers(project_root, step.files);\n    2. it records the step as_pending().as_running(clock()) with with_step, and saves the state;\n    3. it calls runner.perform(running step, project_root);\n    4. only after perform returns, it records the step as_done(clock()), or as_skipped(clock(), reason) when perform returned a reason, and saves the state.\n  - A step already done or skipped is never passed to the runner.\n  - When perform raises an SEException, it records the step as_failed(clock(), error.cause), saves the state, logs at ERROR, and raises SESetupSequenceStepFailed from the error. Its cause names the step's order and title and the error's cause, and its action is the error's action.\n  - Any other exception, KeyboardInterrupt included, is not caught, so the step stays running in the saved state.\n  - When state.is_complete(), it removes the state with SetupStateFile.remove(project_root) and returns the final state.",
    "done_when": "`uv run pytest tests/setup/sequences -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/modules/setup.",
    "interface": "Entity folders hscaffold.modules.setup.step_runners and hscaffold.modules.setup.sequences, each new with an empty __init__.py. They use:\n- hscaffold.models.setup.steps.step.SetupStep: id, title, order, files, needs_run(), as_pending(), as_running(at), as_done(at), as_failed(at, reason), as_skipped(at, reason).\n- hscaffold.models.setup.states.state.SetupState(config_hash, engine_version, steps): with_step(step), steps_to_run(), is_complete(), ordered_steps().\n- hscaffold.modules.setup.states.state_file.SetupStateFile: location(root), read(root), save(state, root) -> Path raising SESetupStateFileUnwritable, remove(root) -> bool.\n- hscaffold.modules.setup.atomic_writes.atomic_write.AtomicWrite: TEMPORARY_SUFFIX \".hscaffold-tmp\", temporary_path(target), write(target, content) -> bool, remove_leftovers(root, files) -> List[Path] raising SEAtomicWriteLeftoverStuck.\n- hscaffold.managed.digests.digest.ContentDigest: of_file(path) -> str, \"sha256:<64 hex>\".\n- hscaffold.exceptions.SEException: attributes cause and action.\n\nModule hscaffold.modules.setup.step_runners.step_runner: class SetupStepRunner(ABC)\n- @abstractmethod perform(self, step: SetupStep, project_root: Path) -> Optional[str]:\n  - It writes every file of step, each through AtomicWrite.write, so that a file is whole or absent.\n  - It returns None when the step is done, or the reason (str) when the step does not apply and is skipped.\n  - It raises an SEException subclass when it fails.\n  - It is the interface the generation of T2.07 implements.\n\nPackage hscaffold.modules.setup.sequences.exceptions: grouped file exceptions/setup_sequence_errors.py, re-exported in a sorted __all__. The base is SESetupSequenceError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE. Its subclasses, sorted: SESetupSequenceConfigUnreadable, SESetupSequenceStepFailed.\n\nModule hscaffold.modules.setup.sequences.sequence: class SetupSequence\n- ClassVar CONFIG_FILE: str = \"harness.yaml\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, clock: Optional[Callable[[], datetime]] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, clock (a callable returning datetime.now(UTC) when None), state_file (SetupStateFile()), atomic_write (AtomicWrite()), digest (ContentDigest()) and logger. The three objects are built without a logger.\n- config_hash(self) -> str: ContentDigest.of_file(project_root / \"harness.yaml\"). An OSError raises SESetupSequenceConfigUnreadable naming the file.\n- begin(self, steps: Sequence[SetupStep], engine_version: str) -> SetupState: builds SetupState(config_hash=config_hash(), engine_version, steps), saves it with SetupStateFile.save(state, project_root) and returns it. It raises SESetupSequenceConfigUnreadable, SESetupStateFileUnwritable and the model exceptions of SetupState.\n- play(self, state: SetupState) -> SetupState:\n  - For each step of state.steps_to_run(), in order:\n    1. it removes the leftover temporary files of step.files with AtomicWrite.remove_leftovers(project_root, step.files);\n    2. it records the step as_pending().as_running(clock()) with with_step, and saves the state;\n    3. it calls runner.perform(running step, project_root);\n    4. only after perform returns, it records the step as_done(clock()), or as_skipped(clock(), reason) when perform returned a reason, and saves the state.\n  - A step already done or skipped is never passed to the runner.\n  - When perform raises an SEException, it records the step as_failed(clock(), error.cause), saves the state, logs at ERROR, and raises SESetupSequenceStepFailed from the error. Its cause names the step's order and title and the error's cause, and its action is the error's action.\n  - Any other exception, KeyboardInterrupt included, is not caught, so the step stays running in the saved state.\n  - When state.is_complete(), it removes the state with SetupStateFile.remove(project_root) and returns the final state.",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "Build the resume of an interrupted setup (UC-F1-09)",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K11"
    ],
    "files": [
      "src/hscaffold/modules/setup/resumes/__init__.py",
      "src/hscaffold/modules/setup/resumes/enums.py",
      "src/hscaffold/modules/setup/resumes/resume.py",
      "src/hscaffold/modules/setup/resumes/exceptions/__init__.py",
      "src/hscaffold/modules/setup/resumes/exceptions/setup_resume_errors.py"
    ],
    "brief": "Build SetupResume and ResumeOutcome as the interface pins them, so that tests/setup/resumes/ passes. This is the main flow of [UC-F1-09 Resume an interrupted setup](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md) and its flowchart:\n- find the setup state;\n- refuse a damaged state, naming the file and the line;\n- refuse a harness.yaml whose hash changed ([BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md)), saying to restore it or to remove the state;\n- with no state but a manifest, refuse a finished setup ([BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md));\n- show the steps with done ones marked \"already done, skipped\" (the Resume state of [S-F1-04](docs/specs/02-functional/f01-project-setup/screens/s-f1-04-generation-progress.md));\n- ask \"Resume the setup? [Y/n]\" only in a terminal without --config ([BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md)), where a no exits with nothing changed (flow 4a);\n- play the steps that are not done ([BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md)), which removes the state at the end.\n\n- No refusal writes a file: the checks run before SetupSequence.play.\n- Branch on ConfirmAnswer with match/case. Print only through TerminalConsole.line, never print().\n- Follow AGENT.md, sections Logging, Exceptions, Messages, File shape and Data and enums (ResumeOutcome in resumes/enums.py, @unique, members under Attributes:). Build SetupStateFile, ManifestFile, SetupSequence, TerminalConsole and ConfirmPrompt without a logger.\n- This ticket wires no command: the `hscaffold init` command class belongs to the wizard and replay tickets, which call SetupResume.resume().\n- Run `uv run ruff format` on your files only.\n\nInterface (the tests and the code meet on it): Entity folder hscaffold.modules.setup.resumes (new, empty __init__.py). It uses:\n- hscaffold.modules.setup.sequences.sequence.SetupSequence(project_root, runner, clock=None): config_hash() -> str, begin(steps, engine_version) -> SetupState, play(state) -> SetupState, which raises hscaffold.modules.setup.sequences.exceptions.SESetupSequenceStepFailed and removes the state when every step is done or skipped.\n- hscaffold.modules.setup.step_runners.step_runner.SetupStepRunner.\n- hscaffold.modules.setup.states.state_file.SetupStateFile: read(root) -> Optional[SetupState], location(root). Its errors come from hscaffold.modules.setup.states.exceptions: SESetupStateFileError and its subclasses.\n- hscaffold.models.setup.states.state.SetupState: config_hash, ordered_steps(), first_to_run().\n- hscaffold.models.setup.steps.step.SetupStep: order, title, state, reason, needs_run(), is_finished(). hscaffold.models.setup.steps.enums.SetupStepState.\n- hscaffold.managed.manifests.manifest_file.ManifestFile: location(scope_root) -> Path, the file .hscaffold/manifest.json.\n- hscaffold.terminal.consoles.console.TerminalConsole: line(kind: LineKind, text: str), and probe.is_interactive().\n- hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default=True).ask() -> hscaffold.terminal.prompts.enums.ConfirmAnswer, which is YES, NO, or UNATTENDED when no terminal can answer.\n- hscaffold.terminal.themes.enums.LineKind: DONE, INFORMATION, SKIPPED, WAITING.\n\nModule hscaffold.modules.setup.resumes.enums: @unique class ResumeOutcome(StrEnum): DECLINED = \"declined\", NO_SETUP = \"no-setup\", RESUMED = \"resumed\".\n\nPackage hscaffold.modules.setup.resumes.exceptions: grouped file exceptions/setup_resume_errors.py, re-exported in a sorted __all__. The base is SESetupResumeError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE (1). Its subclasses, sorted: SESetupResumeConfigChanged, SESetupResumeFinished, SESetupResumeStateDamaged.\n\nModule hscaffold.modules.setup.resumes.resume: class SetupResume\n- ClassVar CONFIG_FILE: str = \"harness.yaml\". ClassVar CONFIG_OPTION: str = \"--config\". ClassVar QUESTION: str = \"Resume the setup?\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, config_given: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, config_given, console (TerminalConsole() when None), state_file (SetupStateFile()), manifest_file (ManifestFile()), sequence (SetupSequence(project_root, runner)) and logger. Nothing is built with a logger.\n- find(self) -> Optional[SetupState]: SetupStateFile.read(project_root). Any SESetupStateFileError becomes SESetupResumeStateDamaged, raised from the error. Its cause keeps the state file's path and, for a JSON error, the line. Its action says to remove .hscaffold/setup.json to start the setup over.\n- check_config(self, state: SetupState) -> None: raises SESetupResumeConfigChanged, whose cause names project_root / \"harness.yaml\", when that file is missing or when sequence.config_hash() differs from state.config_hash. Its action says to restore the file or to remove .hscaffold/setup.json to start over. It writes nothing.\n- show(self, state: SetupState) -> None:\n  - First console.line(LineKind.INFORMATION, f\"Resuming a setup that stopped at step {n}.\"), where n is the order of state.first_to_run().\n  - Then one line per step of state.ordered_steps(): a done step gives LineKind.DONE f\"{order} {title}: already done, skipped.\", a skipped step gives LineKind.SKIPPED f\"{order} {title}: skipped.\", and any other step gives LineKind.WAITING f\"{order} {title}: will run.\".\n- confirm(self) -> bool: True, with no question and nothing read, when config_given. Else ConfirmPrompt(console, QUESTION, CONFIG_OPTION, default=True).ask(): YES and UNATTENDED (no terminal) give True, and NO gives False.\n- resume(self) -> ResumeOutcome:\n  - state = find().\n  - With no state, it raises SESetupResumeFinished naming the folder when manifest_file.location(project_root) exists (BR-F1-04). Otherwise it returns NO_SETUP and writes nothing.\n  - With a state, it calls check_config(state), show(state) and confirm(). On a refusal it prints console.line(LineKind.INFORMATION, \"Nothing was changed.\") and returns DECLINED with no file changed. Otherwise it calls sequence.play(state), which removes the state at the end, and returns RESUMED.\n  - SESetupResumeStateDamaged, SESetupResumeConfigChanged and SESetupResumeFinished are raised before any file is written. SESetupSequenceStepFailed passes through. Each refusal is logged at ERROR before it is raised.",
    "done_when": "`uv run pytest tests/setup -n 2`, `uv run pytest tests/models/setup -n 2`, `uv run pytest tests/conventions -n 2` and `uv run ruff check src/hscaffold/modules/setup` pass, and `uv run mypy src/hscaffold` reports no error in src/hscaffold/modules/setup.",
    "interface": "Entity folder hscaffold.modules.setup.resumes (new, empty __init__.py). It uses:\n- hscaffold.modules.setup.sequences.sequence.SetupSequence(project_root, runner, clock=None): config_hash() -> str, begin(steps, engine_version) -> SetupState, play(state) -> SetupState, which raises hscaffold.modules.setup.sequences.exceptions.SESetupSequenceStepFailed and removes the state when every step is done or skipped.\n- hscaffold.modules.setup.step_runners.step_runner.SetupStepRunner.\n- hscaffold.modules.setup.states.state_file.SetupStateFile: read(root) -> Optional[SetupState], location(root). Its errors come from hscaffold.modules.setup.states.exceptions: SESetupStateFileError and its subclasses.\n- hscaffold.models.setup.states.state.SetupState: config_hash, ordered_steps(), first_to_run().\n- hscaffold.models.setup.steps.step.SetupStep: order, title, state, reason, needs_run(), is_finished(). hscaffold.models.setup.steps.enums.SetupStepState.\n- hscaffold.managed.manifests.manifest_file.ManifestFile: location(scope_root) -> Path, the file .hscaffold/manifest.json.\n- hscaffold.terminal.consoles.console.TerminalConsole: line(kind: LineKind, text: str), and probe.is_interactive().\n- hscaffold.terminal.prompts.prompt_confirm.ConfirmPrompt(console, question, answer_from, default=True).ask() -> hscaffold.terminal.prompts.enums.ConfirmAnswer, which is YES, NO, or UNATTENDED when no terminal can answer.\n- hscaffold.terminal.themes.enums.LineKind: DONE, INFORMATION, SKIPPED, WAITING.\n\nModule hscaffold.modules.setup.resumes.enums: @unique class ResumeOutcome(StrEnum): DECLINED = \"declined\", NO_SETUP = \"no-setup\", RESUMED = \"resumed\".\n\nPackage hscaffold.modules.setup.resumes.exceptions: grouped file exceptions/setup_resume_errors.py, re-exported in a sorted __all__. The base is SESetupResumeError(hscaffold.exceptions.SEError), first in the file, with constructor (cause: str, action: str) and the inherited EXIT_CODE ExitCode.FAILURE (1). Its subclasses, sorted: SESetupResumeConfigChanged, SESetupResumeFinished, SESetupResumeStateDamaged.\n\nModule hscaffold.modules.setup.resumes.resume: class SetupResume\n- ClassVar CONFIG_FILE: str = \"harness.yaml\". ClassVar CONFIG_OPTION: str = \"--config\". ClassVar QUESTION: str = \"Resume the setup?\".\n- __init__(self, project_root: Path, runner: SetupStepRunner, config_given: bool = False, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None.\n  - Attributes: project_root, runner, config_given, console (TerminalConsole() when None), state_file (SetupStateFile()), manifest_file (ManifestFile()), sequence (SetupSequence(project_root, runner)) and logger. Nothing is built with a logger.\n- find(self) -> Optional[SetupState]: SetupStateFile.read(project_root). Any SESetupStateFileError becomes SESetupResumeStateDamaged, raised from the error. Its cause keeps the state file's path and, for a JSON error, the line. Its action says to remove .hscaffold/setup.json to start the setup over.\n- check_config(self, state: SetupState) -> None: raises SESetupResumeConfigChanged, whose cause names project_root / \"harness.yaml\", when that file is missing or when sequence.config_hash() differs from state.config_hash. Its action says to restore the file or to remove .hscaffold/setup.json to start over. It writes nothing.\n- show(self, state: SetupState) -> None:\n  - First console.line(LineKind.INFORMATION, f\"Resuming a setup that stopped at step {n}.\"), where n is the order of state.first_to_run().\n  - Then one line per step of state.ordered_steps(): a done step gives LineKind.DONE f\"{order} {title}: already done, skipped.\", a skipped step gives LineKind.SKIPPED f\"{order} {title}: skipped.\", and any other step gives LineKind.WAITING f\"{order} {title}: will run.\".\n- confirm(self) -> bool: True, with no question and nothing read, when config_given. Else ConfirmPrompt(console, QUESTION, CONFIG_OPTION, default=True).ask(): YES and UNATTENDED (no terminal) give True, and NO gives False.\n- resume(self) -> ResumeOutcome:\n  - state = find().\n  - With no state, it raises SESetupResumeFinished naming the folder when manifest_file.location(project_root) exists (BR-F1-04). Otherwise it returns NO_SETUP and writes nothing.\n  - With a state, it calls check_config(state), show(state) and confirm(). On a refusal it prints console.line(LineKind.INFORMATION, \"Nothing was changed.\") and returns DECLINED with no file changed. Otherwise it calls sequence.play(state), which removes the state at the end, and returns RESUMED.\n  - SESetupResumeStateDamaged, SESetupResumeConfigChanged and SESetupResumeFinished are raised before any file is written. SESetupSequenceStepFailed passes through. Each refusal is logged at ERROR before it is raised.",
    "wave": 6
  },
  {
    "id": "K13",
    "title": "READMEs and graphs of modules/setup and models/setup (TKT-29)",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K12"
    ],
    "files": [
      "src/hscaffold/modules/setup/README.md",
      "src/hscaffold/modules/setup/.graphify/",
      "src/hscaffold/models/setup/README.md",
      "src/hscaffold/models/setup/.graphify/"
    ],
    "brief": "Write src/hscaffold/modules/setup/README.md, which today is a three-line stub, and the new src/hscaffold/models/setup/README.md, each in the shape of the root README (the readme skill in .claude/skills/readme/): the header, the sections in order, prose on how it works, a Mermaid diagram and the graphify graph drawn by `python3 .claude/scripts/docs/readmes.py graph --folder <folder>` into the folder's .graphify/.\n\n- modules/setup covers what this ticket adds: AtomicWrite (a temporary name, then a rename, and the removal of leftovers), SetupStateFile (.hscaffold/setup.json), SetupStepRunner (the interface the generation implements), SetupSequence (each step recorded running, then done only after its files are written, and the state removed at the end) and SetupResume (find, refuse, show, ask, play).\n- Draw the flowchart of the resume from [UC-F1-09](docs/specs/02-functional/f01-project-setup/use-cases/uc-f1-09-resume-an-interrupted-setup.md), and link [BR-F1-05](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-05-each-step-can-run-again-and-skips-what-is-done.md), [E-F1-02](docs/specs/02-functional/f01-project-setup/data/e-f1-02-setup-step.md), [BR-F1-02](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-02-every-answer-is-saved-in-harness-yaml.md), [BR-F1-03](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-03-a-replay-asks-no-question.md), [BR-F1-04](docs/specs/02-functional/f01-project-setup/business-rules/br-f1-04-init-refuses-a-folder-that-holds-a-project.md) and [Repository layout](docs/specs/03-technical/repository-layout.md).\n- Say that the wizard, summary, generation and replay parts of the folder come with their own tickets.\n- models/setup covers SetupStep, with its kinds, states and lifecycle, SetupState, with config-hash and engine-version, and the kebab keys of setup.json, with an example of the file.\n- Write plain British English with no em dash. Describe only what the code does (TKT-8).\n- Do not touch the container READMEs (src/hscaffold/README.md, src/hscaffold/models/README.md, src/hscaffold/modules/README.md): `ticket_tree.py integrate` redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/modules/setup` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/models/setup` print nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
