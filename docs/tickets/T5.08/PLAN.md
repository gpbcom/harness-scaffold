# 🎫 T5.08: Done check from the language packs

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-05 Verify a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)
- [📌 REQ-T06-03](../../specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md)
- [📏 BR-F5-04 Workers hand off uncommitted patches from their own worktrees](../../specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md)
- [📏 BR-F5-05 One commit per ticket, with only its own files](../../specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md)
- [📏 BR-F5-09 The machine is never saturated](../../specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-03 Run journal](../../specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md)
- [📌 REQ-T02-02 Python pack: uv, ruff, mypy, pytest](../../specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md)
- [📌 REQ-T02-03 TypeScript pack: pnpm, Vite, ESLint, Prettier, Vitest, Playwright](../../specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)
- [⚙️ T2 Language packs](../../specs/03-technical/t02-language-packs/README.md)
- [🔌 I-T02-01](../../specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.08 builds the done check in `src/hscaffold/module/ticket/done/check/`, as a flow `DoneCheck` that T5.07 and T5.09 can call. There are 21 tasks: 10 test tasks first, then 9 code tasks, then 2 READMEs.

How it works: `DoneTree` builds a clean tree beside the checkout, holding only the ticket's own files merged onto `origin/<development branch>`, without a commit. `DoneSelection` lists each pack's checks. `DoneGate`, one AsyncRunnable per gate, runs them as fixed commands under a heavy-work slot. `EvidenceFile` keeps one text file per check, and `ToolOutput` reads the file and line of the first failures. The tree is always removed at the end. The result is a `DoneReport`.

To judge before approving: `PythonPack.checks()` returns nothing today, and its file is held by T5.28. So the done check runs the toolchain's lint, typecheck and test when a pack declares no check for a changed file of its own language. Without this, a Python ticket would pass with nothing run.

`src/hscaffold/module/ticket/README.md` and its graph are also held by T5.28. Both are mergeable files (TKT-16), so they do not lock this ticket, but `prepare` may give it its own worktree.

## 🧐 Assumptions

- The roadmap row delivers the checks, the evidence and the failure report; the fix rounds, the document checks of UC-F5-05 step 5 and the `hscaffold ticket check <ID>` command (marked Proposed) are not in its "Delivers" column, so they are left to later tickets.
- The pack interface (`checks`, `ToolchainCommand`) is marked Proposed in I-T02-01; this ticket uses it as written and, where the language packs are not yet built, takes the commands from a stand-in pack.
- "Three systems" is read as Windows, macOS and Linux, as UC-F5-05 acceptance criterion 7 states.
- No non-functional page gives this ticket a measure, so none is listed.
- `PythonPack.checks()` returns nothing today and `src/hscaffold/extension/pack/python/python.py` is held by T5.28, so this ticket does not change it. When a pack declares no check for a changed file of its own extensions, the done check runs the lint, typecheck and test commands of the pack's toolchain (`commands(toolchain)` of I-T02-01). Without this, a Python ticket would pass with nothing run and acceptance criterion 1 could not be met. The fallback adds nothing once the pack declares its own checks.
- The formatter check that UC-F5-05 step 2 lists for Python is not run: the pack's `format` command rewrites files and the pack declares no check-only form. Acceptance criterion 1 names the linter, the type check and the tests only.
- `checks(changed_paths)` takes no toolchain, so when `harness.yaml` names a toolchain other than the pack's default, a declared check is replaced by the command of the same name of that toolchain (D39).
- The clean tree has no installed dependencies, so the toolchain's `install` command runs first for each pack that has a check, with its own evidence file. When it fails, the other checks of that pack are marked not applicable, naming it.
- The ticket's own files are its folder `docs/tickets/<ID>/` and the files of its plan's tasks (BR-F5-05). A caller, such as T5.07, may give its own list instead, since the run journal also records own files.
- The clean tree is built without any commit: the own files are copied onto the merge base, and their patch is applied with a three-way merge onto `origin/<development branch>`. UC-F5-05 speaks of the work branch's commit, but before the push approval the work is uncommitted.
- The remote is `origin`. As UC-F5-05 alternative flow 2 says, with no remote or no merge base the checks run on the shared branch and the merge check is not applicable, with its reason. When the fetch fails but `origin/<development branch>` is already known, that last known version is used and the verdict says so.
- The development branch is fetched with Git directly: no fetch operation was found in the Git host adapters.
- The project root, where `harness.yaml` is, is the top of the Git checkout.
- The special three-way treatment of mergeable files (`mergeable_files()`, Proposed, BR-F5-08) is T5.11's: here such a file is merged like any other.
- `orchestrator.heavy-slots` is Proposed and `harness.yaml` has no such key yet, so the number of heavy gates at once is the constant 2, shared by every run of the repository through lock files in the Git common directory. A gate with at least one heavy check holds one slot.
- No specification gives the timeout of a check: 1800 seconds each.
- On a timeout, the engine kills the command it started. Stopping its whole process group (REQ-T06-03 criterion 3) needs a change in `FixedCommand` of T5.01, outside this ticket's area, and is left as a follow-up.
- A tool is missing when the program of a check's command line is not found on the machine. Every missing program is named before any command runs, and the existing `SETicketToolMissing` is raised. A tool missing inside the project, such as an uninstalled ESLint, fails through its exit code.
- Credentials are removed from the evidence by masking the values of the environment variables whose names end in `_TOKEN`, `_SECRET`, `_PASSWORD` or `_API_KEY`. The keyring is not read, since it could ask the person for a password.
- Reusing the verdict of unchanged code (UC-F5-05 alternative flow 3) is not among the ticket's deliverables or acceptance criteria, so every call runs every check. The checks of the ticket's documents, the fix rounds, the Playwright tests and the command `hscaffold ticket check <ID>` are left out, as TICKET.md says.
- The done check writes one event in `PROGRESS.md` for each round, as UC-F5-05 lists under "Files written".
- The models of the done check are in `src/hscaffold/model/module/ticket/done/`, outside the folder the roadmap row names, because models live in the `model/` layer (D37).
- `src/hscaffold/module/ticket/README.md` and its `.graphify/` are held by T5.28, yet the plan check requires one task to own them. Both are mergeable files that hold no lock (TKT-16), so K21 owns them and only adds lines. This may give T5.08 its own worktree.
- The test on a real TypeScript project runs only with `HSCAFFOLD_NODE_PROJECTS=1`, as the existing tests of the generated TypeScript projects do.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10) | 8 of 10 |
| 2 | [K11](#k11), [K12](#k12), [K13](#k13), [K16](#k16), [K17](#k17) | 5 of 5 |
| 3 | [K14](#k14), [K15](#k15), [K20](#k20) | 3 of 3 |
| 4 | [K18](#k18) | 1 of 1 |
| 5 | [K19](#k19) | 1 of 1 |
| 6 | [K21](#k21) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Test the models of the done check's outcome | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K02](#k02) Test the model of one step of the done check | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K03](#k03) Test the clean tree of the ticket's own changes | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K04](#k04) Test the selection of each language pack's checks | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K05](#k05) Test the reading of the failures a tool reports | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K06](#k06) Test the evidence files of the checks | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K07](#k07) Test the slots of heavy work | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K08](#k08) Test the gate that runs the checks | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K09](#k09) Test the done check of a ticket with a stand-in pack | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K10](#k10) Test the done check on real Python and TypeScript projects | 🧪 test-writer | none | [K19](#k19) |
| 2 | [K11](#k11) Write the models of the done check's outcome | 🐍 implementer | [K01](#k01) | [K15](#k15), [K20](#k20), [K18](#k18), [K19](#k19) |
| 2 | [K12](#k12) Write the model of one step of the done check | 🐍 implementer | [K02](#k02) | [K14](#k14), [K20](#k20), [K18](#k18) |
| 2 | [K13](#k13) Build the clean tree of the ticket's own changes | 🐍 implementer | [K03](#k03) | [K19](#k19) |
| 2 | [K16](#k16) Keep each check's output as evidence | 🐍 implementer | [K06](#k06) | [K18](#k18), [K19](#k19) |
| 2 | [K17](#k17) Limit the heavy gates that run at once | 🐍 implementer | [K07](#k07) | [K18](#k18), [K19](#k19) |
| 3 | [K14](#k14) Select the checks of each language pack | 🐍 implementer | [K04](#k04), [K12](#k12) | [K19](#k19) |
| 3 | [K15](#k15) Read the failures a tool reports | 🐍 implementer | [K05](#k05), [K11](#k11) | [K18](#k18) |
| 3 | [K20](#k20) Update the README of the ticket models | 📝 doc-writer | [K11](#k11), [K12](#k12) | none |
| 4 | [K18](#k18) Run the checks as fixed commands in one gate | 🐍 implementer | [K08](#k08), [K11](#k11), [K12](#k12), [K15](#k15), [K16](#k16), [K17](#k17) | [K19](#k19) |
| 5 | [K19](#k19) Write the done check of a ticket | 🐍 implementer | [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17), [K18](#k18) | [K21](#k21) |
| 6 | [K21](#k21) Update the README of the ticket module | 📝 doc-writer | [K19](#k19) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Test the models of the done check's outcome"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Test the model of one step of the done check"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Test the clean tree of the ticket's own changes"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Test the selection of each language pack's checks"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Test the reading of the failures a tool reports"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Test the evidence files of the checks"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Test the slots of heavy work"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Test the gate that runs the checks"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Test the done check of a ticket with a stand-in pack"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Test the done check on real Python and TypeScript projects"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Write the models of the done check's outcome"]:::implementer
    K12["K12 · 🐍 implementer<br/>Write the model of one step of the done check"]:::implementer
    K13["K13 · 🐍 implementer<br/>Build the clean tree of the ticket's own changes"]:::implementer
    K16["K16 · 🐍 implementer<br/>Keep each check's output as evidence"]:::implementer
    K17["K17 · 🐍 implementer<br/>Limit the heavy gates that run at once"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Select the checks of each language pack"]:::implementer
    K15["K15 · 🐍 implementer<br/>Read the failures a tool reports"]:::implementer
    K20["K20 · 📝 doc-writer<br/>Update the README of the ticket models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K18["K18 · 🐍 implementer<br/>Run the checks as fixed commands in one gate"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K19["K19 · 🐍 implementer<br/>Write the done check of a ticket"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K21["K21 · 📝 doc-writer<br/>Update the README of the ticket module"]:::doc_writer
  end
  K01 --> K11
  K02 --> K12
  K03 --> K13
  K06 --> K16
  K07 --> K17
  K04 --> K14
  K12 --> K14
  K05 --> K15
  K11 --> K15
  K11 --> K20
  K12 --> K20
  K08 --> K18
  K11 --> K18
  K12 --> K18
  K15 --> K18
  K16 --> K18
  K17 --> K18
  K09 --> K19
  K10 --> K19
  K11 --> K19
  K13 --> K19
  K14 --> K19
  K16 --> K19
  K17 --> K19
  K18 --> K19
  K19 --> K21
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Test the models of the done check's outcome

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/done/test_enums.py`
- `tests/model/module/ticket/done/failure/test_failure.py`
- `tests/model/module/ticket/done/verdict/test_verdict.py`
- `tests/model/module/ticket/done/report/test_report.py`

**Done when:** `uv run ruff check tests/model/module/ticket/done` and `uv run ruff format --check tests/model/module/ticket/done` pass, and `uv run pytest tests/model/module/ticket/done -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of the enum and the three frozen Pydantic models that hold the outcome of a done check, before the code exists. Follow `AGENT.md` (its Harness-Scaffold section wins) and the shape of `tests/model/module/ticket/plan/answer/test_answer.py`.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (a verdict per check, the file and line of a failure, `not applicable` with its reason), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (the exit code decides).

Tests:
- `TestEnums`: the three values of `DoneStatus`.
- For each model, one class (`TestDoneFailure`, `TestDoneVerdict`, `TestDoneReport`) with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip` (dump by alias, then validate again).
- `DoneFailure`: a line without a file is refused, as are an absolute path, line 0 and a boolean line.
- `DoneVerdict`: exit code 0 with `FAILED`, exit code 1 with `PASSED`, and any exit code with `NOT_APPLICABLE` are each refused. `NOT_APPLICABLE` without a reason is refused. `PASSED` with no exit code is accepted (the merge check runs no command).
- `DoneReport`: `passed` is true with `PASSED` and `NOT_APPLICABLE` verdicts only, false with one `FAILED`; `failed` keeps the order; an empty list of verdicts is refused.

Assert the specific exception each time. No `__init__.py` in `tests/`.

Interface (the tests and the code meet on it): Every model is a frozen `pydantic.BaseModel` with `ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. Every exception is built as `Exception(cause, action)`, as `SEInvalidModelException` of `hscaffold.core.exception` is.

Module `hscaffold.model.module.ticket.done.enums`:
- `@unique class DoneStatus(StrEnum)`: `FAILED = "failed"`, `NOT_APPLICABLE = "not-applicable"`, `PASSED = "passed"`.

Module `hscaffold.model.module.ticket.done.failure.failure`:
- `class DoneFailure(BaseModel)`: `LINE_MIN: ClassVar[int] = 1`; `file: Optional[str] = None` (a relative POSIX path, judged by `RelativePath().is_relative(value)` of `hscaffold.model.extension.pack.relative.path.path`); `line: Optional[int] = None` (an integer of at least 1, never a bool); `message: str` (required, stripped, not empty).
- A `@model_validator(mode="after")` refuses a `line` with no `file`.
- Package `hscaffold.model.module.ticket.done.failure.exception` (file `done_failure_exceptions.py`): `SEInvalidDoneFailureException(SEInvalidModelException)`, and its subclasses `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile`.

Module `hscaffold.model.module.ticket.done.verdict.verdict`:
- `class DoneVerdict(BaseModel)`: `name: str` (required, stripped, not empty); `status: DoneStatus` (required, a member or its exact value); `exit_code: Optional[int] = None` (never a bool); `evidence: Optional[str] = None` (the name of the evidence file in `tests-evidences/`, stripped, not empty when given); `reason: str = ""` (stripped); `failures: List[DoneFailure] = []` (each item a `DoneFailure` or a mapping that becomes one).
- `@model_validator(mode="after")`: with an `exit_code`, the status is `PASSED` when it is 0 and `FAILED` otherwise, else `SEDoneVerdictStatusMismatch`; a `NOT_APPLICABLE` verdict with an empty `reason` raises `SEDoneVerdictReasonMissing`. The status mismatch is checked first.
- Package `hscaffold.model.module.ticket.done.verdict.exception` (file `done_verdict_exceptions.py`): `SEInvalidDoneVerdictException(SEInvalidModelException)`, and its subclasses `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch`.

Module `hscaffold.model.module.ticket.done.report.report`:
- `class DoneReport(BaseModel)`: `ticket: str` (required, stripped, not empty); `base: Optional[str] = None` (the reference merged onto, such as `origin/develop`, stripped, not empty when given); `changed: List[str] = []` (the changed relative POSIX paths, non-empty strings); `verdicts: List[DoneVerdict]` (required, not empty, each item a `DoneVerdict` or a mapping that becomes one).
- `@property def passed(self) -> bool`: no verdict is `FAILED`.
- `@property def failed(self) -> List[DoneVerdict]`: the `FAILED` verdicts, in order.
- Package `hscaffold.model.module.ticket.done.report.exception` (file `done_report_exceptions.py`): `SEInvalidDoneReportException(SEInvalidModelException)`, and its subclasses `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`.

### <a id="k02"></a>K02: Test the model of one step of the done check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/done/step/test_step.py`

**Done when:** `uv run ruff check tests/model/module/ticket/done/step` and `uv run ruff format --check tests/model/module/ticket/done/step` pass, and `uv run pytest tests/model/module/ticket/done/step -n 2` fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests of `DoneStep`, the frozen model of one command the done check runs for one language pack, before the code exists. Follow `AGENT.md` and the shape of `tests/model/module/ticket/plan/answer/test_answer.py`.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`ToolchainCommand`: name, command line, working folder, cost class), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (heavy and light).

Tests, in one class `TestDoneStep`: the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), then `name` with the root working folder (`python-lint`) and with `apps/web` (`typescript-lint-apps-web`), `heavy` for both cost classes, and `location` joining the tree, the pack's folder and the command's working folder, with a tree whose path holds spaces.

Interface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name: str, arguments: List[str], working_folder: str = ".", cost_class: CostClass = CostClass.LIGHT)`, frozen; `hscaffold.model.extension.pack.enums.CostClass` with `HEAVY` and `LIGHT`; `hscaffold.model.extension.pack.relative.path.path.RelativePath().is_relative(text, allow_root=True) -> bool`.

Module `hscaffold.model.module.ticket.done.step.step`:
- `class DoneStep(BaseModel)`, with `ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.
- Fields: `pack: str` (required, the id of the language pack, stripped, not empty); `command: ToolchainCommand` (required, a `ToolchainCommand` or a mapping that becomes one); `folder: str = "."` (the folder the pack owns in the tree, a relative POSIX path, `None` gives `.`).
- `@property def name(self) -> str`: `<pack>-<command.name>`, followed by `-` and the command's working folder with each `/` written `-` when that folder is not `.`.
- `@property def heavy(self) -> bool`: the cost class of the command is `CostClass.HEAVY`.
- `def location(self, tree: Path) -> Path`: `tree / folder / command.working_folder`.

Package `hscaffold.model.module.ticket.done.step.exception` (file `done_step_exceptions.py`): `SEInvalidDoneStepException(SEInvalidModelException)`, and its subclasses `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack`, each built as `Exception(cause, action)`.

### <a id="k03"></a>K03: Test the clean tree of the ticket's own changes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/tree/conftest.py`
- `tests/module/ticket/done/check/tree/test_tree.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/tree` and `uv run ruff format --check tests/module/ticket/done/check/tree` pass, and `uv run pytest tests/module/ticket/done/check/tree -n 2` fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests of `DoneTree`, the clean tree beside the main checkout that holds only the ticket's own changes merged onto the development branch, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 1 and 6, alternative flows 1 and 2, error flow 5), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md).

In `conftest.py`, a fixture `repository` builds, with `SampleRepository().create(tmp_path)` of `tests.core.git.sample_repository` (a repository with `README.md`, `src/app.py` and `tests/test_app.py`, in a path with spaces and accents), a checkout whose branch `develop` is pushed to a bare repository `origin` in `tmp_path` and whose current branch is `feature/tickets`.

Tests with real Git:
- An own file changed, one new and untracked, one deleted: the tree shows all three, and `changed` lists exactly their sorted paths.
- Another ticket's modified and untracked files in the checkout are not in the tree.
- A folder entry ending with `/` takes every file below it, ignored files left out.
- `develop` moved on `origin` in another file: the tree holds both, and `base` is `origin/develop`.
- `develop` changed the same line: `conflicts` names that file and no exception is raised. The same for a file `develop` deleted and the ticket changed.
- No remote: `base` is `None`, `reason` is not empty, and the tree holds the own files on `HEAD`.
- The HEAD, the index (`git diff --cached`) and `git status --porcelain` of the main checkout are the same before and after, and `git log --all` gains no commit of the engine.
- `remove()` leaves no folder and `git worktree list` shows only the main checkout; a second `remove()`, and one before any `build`, do nothing.
- A tree left by a killed run is replaced by the next `build`.
- The tree is below the folder of `WorktreeFolder`, beside the checkout, not in the checkout.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder(checkout: Path, ticket: str, logger=None)`: property `path -> Path`, `worktree_path(task: str) -> Path`, `async remove(worktree: Worktree) -> None` (does nothing more when it is already gone).
- `hscaffold.model.engine.orchestrator.worktree.worktree.Worktree(ticket: str, task: str, path: Path, start_commit: str, base_tree: str)`.
- `hscaffold.core.git.process.process.GitProcess()`: `async call(arguments: List[str], cwd: Path) -> str`, `async call_bytes(arguments, cwd) -> bytes`, `async probe(arguments, cwd) -> Tuple[int, str]` (exit code and stderr); the first two raise `SEGitError` of `hscaffold.core.git.exception`.

Module `hscaffold.module.ticket.done.check.tree.tree`:
- `class DoneTree`:
  - `TASK: ClassVar[str] = "done-check"`, `REMOTE: ClassVar[str] = "origin"`.
  - `def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger] = None) -> None` (`branch` is the development branch, such as `develop`).
  - Attributes: `base: Optional[str]` (`origin/<branch>` once merged onto, else `None`), `reason: str` (why the merge check does not apply, or a remark such as a failed fetch, else empty), `conflicts: List[str]` (sorted relative POSIX paths), `changed: List[str]` (sorted relative POSIX paths the ticket changes). All are empty before `build`.
  - `@property def path(self) -> Path`: `WorktreeFolder(checkout, ticket).worktree_path(TASK)`.
  - `async def build(self, own_files: Sequence[str]) -> None`: builds the tree from the own files, relative POSIX paths of files or of folders. Raises `SEGitError` when Git fails, after the partial tree is removed. A conflict raises nothing.
  - `async def remove(self) -> None`: removes the tree, doing nothing when there is none.

### <a id="k04"></a>K04: Test the selection of each language pack's checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/selection/test_selection.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/selection` and `uv run ruff format --check tests/module/ticket/done/check/selection` pass, and `uv run pytest tests/module/ticket/done/check/selection -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of `DoneSelection`, which lists the commands the done check runs for each language pack of `harness.yaml`, before the code exists. Follow `AGENT.md`.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow step 2), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`checks(changed_paths)` and `commands(toolchain)`), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).

Use the installed packs through a real `PackSet()`, and a `HarnessConfig.model_validate` of `{"project": {"name": "demo"}, "languages": [...], "git": {"host": "github"}, "project-management": {"tool": "none"}, "ai-tools": [{"id": "claude-code", "scope": "project"}]}`. For the pack that declares its own checks, use `FakeLanguagePack` of `tests.contract.language.pack.fake.pack` (id `fake`, extension `.fake`, one check `lint`) behind a small `PackSet` subclass written inside a test as a local class.

Tests, in one class:
- A TypeScript project and `src/main.ts`: the steps `typescript-install`, `typescript-lint`, `typescript-typecheck`, `typescript-test`, in that order, with the pnpm command lines.
- The `npm` toolchain (`{"id": "typescript", "toolchain": "npm"}`): the same names with the npm command lines.
- A Python project and `src/demo/a.py`: `python-install` (`uv sync`), `python-lint`, `python-typecheck`, `python-test`; with the `poetry` toolchain, the Poetry command lines. `PythonPack.checks` returns nothing today, which is what the fallback is for.
- A changed `README.md` only: the pack's list is empty, with no install.
- The fake pack's own declared check is used as it is, and the fallback adds nothing to it.
- Two languages: the key order is that of `harness.yaml`, and a pack whose folder (its id) exists in the tree only receives the paths below it, relative to it, its steps carrying that folder; when the folder does not exist, the pack works on the root with every path.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.module.setup.generation.pack.set.PackSet(registry: Optional[Registry] = None, logger=None)`: `packs(config: HarnessConfig) -> List[LanguagePack]`, `toolchain(config, pack) -> str`, `folders(config, pack) -> List[str]` (`["."]` for a single language, else the id of the pack).
- `hscaffold.extension.pack.pack.LanguagePack`: `describe() -> PackDescription` (`id: str`, `extensions: List[str]`, `toolchains: List[str]`, the default first), `commands(toolchain: str) -> List[ToolchainCommand]`, `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`.
- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=".", cost_class=CostClass.LIGHT)`.

Built by another task of this ticket: `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = ".")`, frozen, with the properties `name -> str` (`<pack>-<command.name>`, then `-<working folder>` when it is not `.`) and `heavy -> bool`, and `location(tree: Path) -> Path`.

Module `hscaffold.module.ticket.done.check.selection.selection`:
- `class DoneSelection`:
  - `CHECK_NAMES: ClassVar[Tuple[str, ...]] = ("lint", "typecheck", "test")`, `INSTALL: ClassVar[str] = "install"`.
  - `def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None` (a new `PackSet()` when `None`).
  - `def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`: one key per language pack, in the order of `harness.yaml`, its value empty when no changed path calls for a check of the pack.

Rules of `select`, per pack: (1) its folder is the first of `PackSet.folders` when that folder exists in `tree`, else `.`; (2) it receives the changed paths below its folder, relative to it; (3) its checks are `pack.checks(paths)`; (4) when that is empty and a path ends with one of `describe().extensions`, its checks are the commands of its toolchain named in `CHECK_NAMES`; (5) when the toolchain is not the first one described, a declared check is replaced by the toolchain's command of the same name, when there is one; (6) when it has a check, the toolchain's `install` command comes first.

### <a id="k05"></a>K05: Test the reading of the failures a tool reports

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/output/test_output.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/output` and `uv run ruff format --check tests/module/ticket/done/check/output` pass, and `uv run pytest tests/module/ticket/done/check/output -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of `ToolOutput`, which finds the first failures in the output of a failed check, with the file and line the tool reports, before the code exists. Follow `AGENT.md`.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (error flow 1 and acceptance criterion 2: the file and line the tool reports), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md) and [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md) (the tools).

Each test creates the files named by the output in a temporary tree whose path holds a space, since a location is kept only when its file is in the tree. Parametrise the tools:
- ruff, full form: a line `F401 [*] `os` imported but unused`, then ` --> src/a.py:1:8`. The message is the first line.
- ruff, concise form: `src/a.py:1:8: F401 [*] `os` imported but unused`.
- mypy: `src/a.py:3: error: Incompatible return value type  [return-value]`.
- pytest: `tests/test_a.py:5: AssertionError`, and `FAILED tests/test_a.py::test_x - assert 1 == 2`, which has no line.
- ESLint: a line holding only the absolute path of the file, then `  1:7  error  'x' is assigned a value but never used  no-unused-vars`.
- tsc: `src/a.ts(3,5): error TS2322: Type 'string' is not assignable to type 'number'.` and `src/a.ts:3:5 - error TS2322: ...`.
- Vitest: ` FAIL  src/a.test.ts > adds` and ` ❯ src/a.test.ts:5:17`.

And: ANSI colour codes are ignored; an absolute path and a Windows path with backslashes come back relative to the tree, with `/`; a path relative to a working folder below the tree is prefixed with it; a location outside the tree, in `node_modules`, in `.venv` or in `site-packages` is ignored; a same file and line appears once; at most `FAILURES_MAX` failures, in output order; an output with no location gives one failure with no file, whose message is the last non-empty line; an empty output gives one failure that says the tool printed nothing.

Interface (the tests and the code meet on it): Built by another task of this ticket: `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`, frozen; `file` is a relative POSIX path, `line` is at least 1 and needs a `file`, `message` is not empty.

Module `hscaffold.module.ticket.done.check.output.output`:
- `class ToolOutput`:
  - `FAILURES_MAX: ClassVar[int] = 10`, `NOTHING_PRINTED: ClassVar[str] = "The command failed and printed nothing."`, `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({"node_modules", ".venv", "site-packages"})`. The patterns of the forms are `ClassVar[Pattern[str]]` attributes.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`.
  - `def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]`: the first failures of the output of a command that ran in `folder`, a folder of `tree`. The list is never empty. Each file is relative to `tree`, with `/`.

### <a id="k06"></a>K06: Test the evidence files of the checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/evidence/test_evidence.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/evidence` and `uv run ruff format --check tests/module/ticket/done/check/evidence` pass, and `uv run pytest tests/module/ticket/done/check/evidence -n 2` fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests of `EvidenceFile`, which keeps the output of each check as one text file of the ticket, before the code exists. Follow `AGENT.md`.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) ("Files written": `tests-evidences/*.txt`, one per check; every output is plain text and holds no secret), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (acceptance criteria 1 and 6: the captured output kept, a credential removed).

Tests, in one class, with made-up values only:
- `write` creates the folder and the file `<name>.txt` in UTF-8, with the command, the exit code and the whole output, accents included; it returns the path.
- An exit code of `None` is written as `none`.
- A second `write` of the same name replaces the first; another file of the folder, such as `planner-facts.md`, is untouched.
- A name with capitals, a slash or spaces gives a kebab-case file name inside the folder.
- ANSI colour codes are removed.
- With `monkeypatch.setenv`, the value of `HSCAFFOLD_GITHUB_TOKEN` and of a variable ending in `_API_KEY` are replaced by `***` in the output and in the command line; a value shorter than `SECRET_LENGTH_MIN` is left alone. A secret registered in a given `SecretMask` is masked too.

Interface (the tests and the code meet on it): Existing, to use as they are: `hscaffold.core.terminal.log.mask.SecretMask()` with `register(secret: str) -> None` and `mask(text: str) -> str` (writes `***`); `hscaffold.core.file.text.text.TextFile()` with `write(path: Path, text: str) -> None` (creates the folders, raises `SETextFileUnwritable`).

Module `hscaffold.module.ticket.done.check.evidence.evidence`:
- `class EvidenceFile`:
  - `SUFFIX: ClassVar[str] = ".txt"`, `SECRET_SUFFIXES: ClassVar[Tuple[str, ...]] = ("_TOKEN", "_SECRET", "_PASSWORD", "_API_KEY")`, `SECRET_LENGTH_MIN: ClassVar[int] = 8`.
  - `def __init__(self, folder: Path, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None`: `folder` is the `tests-evidences` folder of the ticket. The mask, a new one when `None`, also receives the value of each environment variable whose name ends with one of `SECRET_SUFFIXES` and whose value has at least `SECRET_LENGTH_MIN` characters.
  - `def path(self, name: str) -> Path`: `folder / "<name>.txt"`, the name in lower case with each run of characters other than `a-z` and `0-9` written as one `-`.
  - `def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`: writes three header lines, `Check: <name>`, `Command: <the arguments joined by spaces, or none>` and `Exit code: <code, or none>`, then an empty line and the output, all masked and without ANSI codes, and returns the path.

### <a id="k07"></a>K07: Test the slots of heavy work

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/slot/test_slot.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/slot` and `uv run ruff format --check tests/module/ticket/done/check/slot` pass, and `uv run pytest tests/module/ticket/done/check/slot -n 2` fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests of `HeavySlot`, which keeps at most two heavy gates running at once across every run of one repository, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test.

Specifications: [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (two tickets running the code checks with `heavy-slots` 2: both run, a third waits), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (non-functional notes).

Tests, in one class:
- Two holders on one folder take a slot, the third `try_take` answers `False`; once one releases, it answers `True`.
- `try_take` on a holder that already holds a slot answers `True` and takes no second one.
- `take` waits, then holds a slot once another holder releases its own (release it from a task of the same event loop, with a short poll interval).
- `release` without a slot does nothing, and can be called twice.
- With `slots=1`, only one holder.
- A slot held by a child process that is killed is free again (start the child with `sys.executable`, wait for its line `held`, kill it), which works on Windows, macOS and Linux.
- The folder may not exist yet, and its path may hold spaces.

Interface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.core.file.lock.lock.FileLock(path: Path, logger=None)`: property `held -> bool`, `try_acquire() -> bool` (creates the folders and the file), `release() -> None`. The system releases it when its holder dies.

Module `hscaffold.module.ticket.done.check.slot.slot`:
- `class HeavySlot`:
  - `SLOTS_DEFAULT: ClassVar[int] = 2`, `FILE_NAME: ClassVar[str] = "heavy-{number}.lock"` (numbers from 1).
  - `def __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None`: `folder` holds one lock file per slot.
  - `@property def held(self) -> bool`.
  - `def try_take(self) -> bool`: takes the first free slot without waiting, `True` when this instance holds one.
  - `def release(self) -> None`: gives the slot back, doing nothing when none is held.
  - `async def take(self) -> None`: tries every `poll_interval_s`, with `asyncio.sleep`, until a slot is held.

### <a id="k08"></a>K08: Test the gate that runs the checks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/gate/helpers.py`
- `tests/module/ticket/done/check/gate/test_gate.py`
- `tests/module/ticket/done/check/gate/factory/test_factory.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check/gate` and `uv run ruff format --check tests/module/ticket/done/check/gate` pass, and `uv run pytest tests/module/ticket/done/check/gate -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of `DoneGate`, the one runnable that runs the checks of a done check as fixed commands, and of its factory, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test, and no `unittest.mock`.

Specifications: [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (criteria 1, 2, 3 and 5), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 3 and 4, error flow 2), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

In `helpers.py`, build a `DoneStep` whose command is `[sys.executable, "-c", <code>]`, so that the tests run the same on the three systems, in a tree whose path holds spaces.

Tests of the gate:
- Exit code 0 gives `PASSED`, and 3 gives `FAILED` with `exit_code` 3; the evidence file holds the printed text and its name is in `verdict.evidence`.
- The verdict follows the exit code only: a command that prints `error` and exits 0 passes, one that prints `all good` and exits 1 fails.
- A step that prints `src/a.py:1:8: F401 unused` (the file exists in the tree) and exits 1 has a failure with that file and line.
- The first step fails and the next ones still run, each with its own verdict, in order.
- A missing program: `SETicketToolMissing` names every missing program, no command runs (no marker file is written) and no evidence is written.
- A step whose folder is not in the tree is `NOT_APPLICABLE` with a reason, even when its program is missing.
- A failed `install` step: the other steps of that pack are `NOT_APPLICABLE` with the reason naming the install, and another pack's steps still run.
- A command past `timeout_s`: `FAILED`, no exit code, the reason gives the time, evidence written.
- With a heavy step, the gate holds a slot while it runs and none after `execute`, even after a missing tool or a failure; with light steps only, it takes none.

Test of the factory: `create()` gives a new `DoneGate` each time, with the given inputs.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.core.runnable.asynchronous.AsyncRunnable`: `async initialize()`, `async run()`, `async close()`, and `async execute()`, which calls the three and always closes. `hscaffold.core.runnable.factory.factory.RunnableFactory[...]` with `create()`.
- `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path).create() -> FixedCommand`; `await command.execute()`, then `command.result: Optional[FixedCommandResult]` with `exit_code: int` and `output: str`; `SEFixedCommandUnstartable` of `hscaffold.engine.orchestrator.run.command.exception`.
- `SETicketToolMissing(cause, action)` of `hscaffold.module.ticket.exception`.
- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=".", cost_class=CostClass.LIGHT)`; `CostClass` of `hscaffold.model.extension.pack.enums`.

Built by other tasks of this ticket:
- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = ".")`: `name -> str` (`<pack>-<command.name>`), `heavy -> bool`, `location(tree: Path) -> Path`.
- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.
- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = "", failures: List[DoneFailure] = [])`.
- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.
- `hscaffold.module.ticket.done.check.output.output.ToolOutput()`: `failures(output: str, folder: Path, tree: Path) -> List[DoneFailure]`.
- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `path(name: str) -> Path`, `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.
- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path, slots: int = 2, poll_interval_s: float = 2.0)`: `held -> bool`, `try_take() -> bool`, `release() -> None`, `async take() -> None`.

Module `hscaffold.module.ticket.done.check.gate.gate`:
- `class DoneGate(AsyncRunnable)`:
  - `TIMEOUT_S: ClassVar[int] = 1800`, `INSTALL: ClassVar[str] = "install"`.
  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`; attribute `verdicts: List[DoneVerdict]`, empty until `run`.
  - `async def initialize(self) -> None`: raises `SETicketToolMissing` naming every program `shutil.which` does not find among the steps whose `location(tree)` is a folder, then takes the slot when one of those steps is heavy.
  - `async def run(self) -> None`: one verdict per step, in order, each verdict named `step.name` and its `evidence` the name of the evidence file. Raises `SETicketToolMissing` from `SEFixedCommandUnstartable`.
  - `async def close(self) -> None`: releases the slot.

Module `hscaffold.module.ticket.done.check.gate.factory.factory`:
- `class DoneGateFactory(RunnableFactory[DoneGate])`: `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`, `def create(self) -> DoneGate`.

### <a id="k09"></a>K09: Test the done check of a ticket with a stand-in pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/helpers.py`
- `tests/module/ticket/done/check/stand_in_pack.py`
- `tests/module/ticket/done/check/fixed_pack_set.py`
- `tests/module/ticket/done/check/test_check.py`
- `tests/module/ticket/done/check/test_refusal.py`

**Done when:** `uv run ruff check tests/module/ticket/done/check` and `uv run ruff format --check tests/module/ticket/done/check` pass for these files, and `uv run pytest tests/module/ticket/done/check/test_check.py tests/module/ticket/done/check/test_refusal.py -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests of `DoneCheck`, the flow that builds the clean tree, runs the packs' checks and reports, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test, and no `unittest.mock`.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).

Support files:
- `stand_in_pack.py`: `StandInPack(LanguagePack)`, id `python`, extension `.py`, whose commands are `[sys.executable, "-c", <code>]`. It may subclass `FakeLanguagePack` of `tests.contract.language.pack.fake.pack`. Its `lint` prints `<path>:<line>:1: X001 planted error` and exits 1 for each `.py` file of the tree that holds the words `planted error`; its `typecheck` and `test` exit 0.
- `fixed_pack_set.py`: `FixedPackSet(PackSet)`, whose `packs(config)` returns the packs it was given.
- `helpers.py`: a repository made with `SampleRepository().create(tmp_path)` of `tests.core.git.sample_repository`, with a `harness.yaml` (tickets module on), `develop` pushed to a bare `origin`, the branch `feature/tickets`, and a ticket `T1.01` whose `PLAN.md` is written with `TicketPlanFile(folder).write(title, tasks)` from tasks of `a_task` of `tests.module.ticket.plan.helpers`.

`test_check.py`, class `TestDoneCheck`:
- A valid ticket: the report passes, with the verdict of the merge first, then `python-install`, `python-lint`, `python-typecheck`, `python-test`; one evidence file for each is in `docs/tickets/T1.01/tests-evidences/`.
- A planted error in an own file: the report fails, and the failure of `python-lint` holds the file and line; the other checks still have their verdicts.
- A planted error in another ticket's uncommitted file: the report passes.
- A conflict with `develop`: only the merge verdict, failed, naming each conflicting file; no pack evidence is written.
- No remote: the merge verdict is not applicable with its reason, and the checks ran.
- A change to a page only: one not-applicable verdict named `python`, and the report passes.
- `own_files` given: used instead of the plan's files.
- `PROGRESS.md` gains one event per check.
- The output printed through a `TerminalConsole` on a text stream names each check, its verdict, and `src/...:<line>` of a failure.
- After a pass, a failure and a conflict, no tree is left and `git worktree list` shows only the main checkout; HEAD and `git diff --cached` did not move.

`test_refusal.py`, class `TestDoneCheckRefusal`: a missing tool raises `SETicketToolMissing` naming it and leaves no tree; a bad ID, no plan, the tickets module off and no `harness.yaml` raise their errors.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.
- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).
- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.
- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.

Built by other tasks of this ticket:
- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.
- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.
- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = "", failures: List[DoneFailure] = [])`.
- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.

Module `hscaffold.module.ticket.done.check.check`:
- `class DoneCheck(TicketFlow)`:
  - `EVIDENCE_FOLDER: ClassVar[str] = "tests-evidences"`, `MERGE_CHECK: ClassVar[str] = "onto-the-development-branch"`, `EVENT: ClassVar[str] = "Done check: {passed} passed, {failed} failed, {skipped} not applicable"`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.
  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.
  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.
  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.

### <a id="k10"></a>K10: Test the done check on real Python and TypeScript projects

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/done/check/project/helpers.py`
- `tests/module/ticket/done/check/project/test_python.py`
- `tests/module/ticket/done/check/project/test_typescript.py`
- `.github/workflows/README.md`
- `.github/workflows/ci.yml`
- `tests/README.md`

**Done when:** `uv run ruff check tests/module/ticket/done/check/project` and `uv run ruff format --check tests/module/ticket/done/check/project` pass, and `uv run pytest tests/module/ticket/done/check/project -n 2` fails only because the modules of the interface do not exist yet.

**Brief:**

Write the tests that run the done check on a generated Python project and a generated TypeScript project, with the real tools of the shipped packs, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (acceptance criteria 1, 2 and 7), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).

Follow `tests/extension/pack/python/test_generated_project.py` and `tests/extension/pack/typescript/generated/project/` for how a project is generated. Use only the packs' public methods (`toolchain_skeleton`, `template_path`, `templates_folder`), since ticket T5.28 moves the templates; reuse `GeneratedProject` of `tests.extension.pack.typescript.generated.project.project` for TypeScript.

`helpers.py` writes the project in a folder of `tmp_path` whose name holds a space, with a `harness.yaml` and a `.gitignore` (`.venv/`, `node_modules/`, caches), runs the pack's `format` command where it needs an installed project, commits it on `develop`, pushes it to a bare `origin`, switches to `feature/tickets`, and writes the plan of ticket `T1.01` with `TicketPlanFile` and `a_task` of `tests.module.ticket.plan.helpers`.

For each language:
- An own source file with its test, valid for the pack's rules (for Python: the future import, typed signatures, docstrings): the report passes, and the evidence of `install`, `lint`, `typecheck` and `test` is in `tests-evidences/`.
- A planted lint error in that file (an unused import for Python, an unused variable for TypeScript): the report fails, and a failure of `<language>-lint` has the file and the line of the error.

Python: skip when `uv` is missing, but fail when the variable `CI` is set. TypeScript: skip unless `HSCAFFOLD_NODE_PROJECTS` is `1`, and then fail when `node` or `pnpm` is missing. Remove `VIRTUAL_ENV`, `PYTHONPATH`, `PYTHONHOME` and the `PYTEST_*` variables with `monkeypatch`, and give each test a `@pytest.mark.timeout`.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.
- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).
- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.
- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.

Built by other tasks of this ticket:
- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.
- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.
- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = "", failures: List[DoneFailure] = [])`.
- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.

Module `hscaffold.module.ticket.done.check.check`:
- `class DoneCheck(TicketFlow)`:
  - `EVIDENCE_FOLDER: ClassVar[str] = "tests-evidences"`, `MERGE_CHECK: ClassVar[str] = "onto-the-development-branch"`, `EVENT: ClassVar[str] = "Done check: {passed} passed, {failed} failed, {skipped} not applicable"`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.
  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.
  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.
  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.

### <a id="k11"></a>K11: Write the models of the done check's outcome

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K15](#k15), [K20](#k20), [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/done/__init__.py`
- `src/hscaffold/model/module/ticket/done/enums.py`
- `src/hscaffold/model/module/ticket/done/failure/__init__.py`
- `src/hscaffold/model/module/ticket/done/failure/failure.py`
- `src/hscaffold/model/module/ticket/done/failure/exception/__init__.py`
- `src/hscaffold/model/module/ticket/done/failure/exception/done_failure_exceptions.py`
- `src/hscaffold/model/module/ticket/done/verdict/__init__.py`
- `src/hscaffold/model/module/ticket/done/verdict/verdict.py`
- `src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py`
- `src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py`
- `src/hscaffold/model/module/ticket/done/report/__init__.py`
- `src/hscaffold/model/module/ticket/done/report/report.py`
- `src/hscaffold/model/module/ticket/done/report/exception/__init__.py`
- `src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/done/test_enums.py tests/model/module/ticket/done/failure tests/model/module/ticket/done/verdict tests/model/module/ticket/done/report -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write the enum and the three frozen Pydantic models that hold the outcome of a done check, as the interface pins them, so that the tests of `tests/model/module/ticket/done/` pass.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (the verdict of each check, the file and line of a failure, not applicable with its reason), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (the verdict is the exit code: the model refuses any other pair), [repository layout](docs/specs/03-technical/repository-layout.md).

Follow `AGENT.md`, its Harness-Scaffold section first: a `Field(description=...)` and a `mode="before"` validator with its own exception for every field, no `@classmethod`, models import only `hscaffold.model` and `hscaffold.core.exception` and never log, `Optional` and `List` from `typing`, every docstring complete. Models of the same shape to copy: `src/hscaffold/model/module/ticket/plan/answer/answer.py` and `src/hscaffold/model/engine/orchestrator/run/command/result/result.py`. The `__init__.py` of a plain package is empty, and that of `exception/` re-exports every exception in a sorted `__all__`. Change no test.

Interface (the tests and the code meet on it): Every model is a frozen `pydantic.BaseModel` with `ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. Every exception is built as `Exception(cause, action)`, as `SEInvalidModelException` of `hscaffold.core.exception` is.

Module `hscaffold.model.module.ticket.done.enums`:
- `@unique class DoneStatus(StrEnum)`: `FAILED = "failed"`, `NOT_APPLICABLE = "not-applicable"`, `PASSED = "passed"`.

Module `hscaffold.model.module.ticket.done.failure.failure`:
- `class DoneFailure(BaseModel)`: `LINE_MIN: ClassVar[int] = 1`; `file: Optional[str] = None` (a relative POSIX path, judged by `RelativePath().is_relative(value)` of `hscaffold.model.extension.pack.relative.path.path`); `line: Optional[int] = None` (an integer of at least 1, never a bool); `message: str` (required, stripped, not empty).
- A `@model_validator(mode="after")` refuses a `line` with no `file`.
- Package `hscaffold.model.module.ticket.done.failure.exception` (file `done_failure_exceptions.py`): `SEInvalidDoneFailureException(SEInvalidModelException)`, and its subclasses `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile`.

Module `hscaffold.model.module.ticket.done.verdict.verdict`:
- `class DoneVerdict(BaseModel)`: `name: str` (required, stripped, not empty); `status: DoneStatus` (required, a member or its exact value); `exit_code: Optional[int] = None` (never a bool); `evidence: Optional[str] = None` (the name of the evidence file in `tests-evidences/`, stripped, not empty when given); `reason: str = ""` (stripped); `failures: List[DoneFailure] = []` (each item a `DoneFailure` or a mapping that becomes one).
- `@model_validator(mode="after")`: with an `exit_code`, the status is `PASSED` when it is 0 and `FAILED` otherwise, else `SEDoneVerdictStatusMismatch`; a `NOT_APPLICABLE` verdict with an empty `reason` raises `SEDoneVerdictReasonMissing`. The status mismatch is checked first.
- Package `hscaffold.model.module.ticket.done.verdict.exception` (file `done_verdict_exceptions.py`): `SEInvalidDoneVerdictException(SEInvalidModelException)`, and its subclasses `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch`.

Module `hscaffold.model.module.ticket.done.report.report`:
- `class DoneReport(BaseModel)`: `ticket: str` (required, stripped, not empty); `base: Optional[str] = None` (the reference merged onto, such as `origin/develop`, stripped, not empty when given); `changed: List[str] = []` (the changed relative POSIX paths, non-empty strings); `verdicts: List[DoneVerdict]` (required, not empty, each item a `DoneVerdict` or a mapping that becomes one).
- `@property def passed(self) -> bool`: no verdict is `FAILED`.
- `@property def failed(self) -> List[DoneVerdict]`: the `FAILED` verdicts, in order.
- Package `hscaffold.model.module.ticket.done.report.exception` (file `done_report_exceptions.py`): `SEInvalidDoneReportException(SEInvalidModelException)`, and its subclasses `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`.

### <a id="k12"></a>K12: Write the model of one step of the done check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K14](#k14), [K20](#k20), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/done/step/__init__.py`
- `src/hscaffold/model/module/ticket/done/step/step.py`
- `src/hscaffold/model/module/ticket/done/step/exception/__init__.py`
- `src/hscaffold/model/module/ticket/done/step/exception/done_step_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/done/step -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `DoneStep`, the frozen model of one command the done check runs for one language pack, as the interface pins it, so that `tests/model/module/ticket/done/step/` passes.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`ToolchainCommand`), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (heavy and light).

Follow `AGENT.md`, its Harness-Scaffold section first: a description and a `mode="before"` validator with its own exception for every field, no `@classmethod`, no logging, complete docstrings. Copy the shape of `src/hscaffold/model/module/ticket/plan/answer/answer.py`, which also validates a nested model and names a refused one. `src/hscaffold/model/module/ticket/done/__init__.py` belongs to another task: do not create it. Change no test.

Interface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name: str, arguments: List[str], working_folder: str = ".", cost_class: CostClass = CostClass.LIGHT)`, frozen; `hscaffold.model.extension.pack.enums.CostClass` with `HEAVY` and `LIGHT`; `hscaffold.model.extension.pack.relative.path.path.RelativePath().is_relative(text, allow_root=True) -> bool`.

Module `hscaffold.model.module.ticket.done.step.step`:
- `class DoneStep(BaseModel)`, with `ConfigDict(extra="forbid", frozen=True, validate_default=True, alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.
- Fields: `pack: str` (required, the id of the language pack, stripped, not empty); `command: ToolchainCommand` (required, a `ToolchainCommand` or a mapping that becomes one); `folder: str = "."` (the folder the pack owns in the tree, a relative POSIX path, `None` gives `.`).
- `@property def name(self) -> str`: `<pack>-<command.name>`, followed by `-` and the command's working folder with each `/` written `-` when that folder is not `.`.
- `@property def heavy(self) -> bool`: the cost class of the command is `CostClass.HEAVY`.
- `def location(self, tree: Path) -> Path`: `tree / folder / command.working_folder`.

Package `hscaffold.model.module.ticket.done.step.exception` (file `done_step_exceptions.py`): `SEInvalidDoneStepException(SEInvalidModelException)`, and its subclasses `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack`, each built as `Exception(cause, action)`.

### <a id="k13"></a>K13: Build the clean tree of the ticket's own changes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/__init__.py`
- `src/hscaffold/module/ticket/done/check/__init__.py`
- `src/hscaffold/module/ticket/done/check/tree/__init__.py`
- `src/hscaffold/module/ticket/done/check/tree/tree.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/tree -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `DoneTree` as the interface pins it, so that `tests/module/ticket/done/check/tree/` passes. The three `__init__.py` are empty.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 1 and 6, alternative flows 1 and 2, error flow 5), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md) (only the ticket's own files).

How `build` works, every Git call through `GitProcess`:
1. Reset the attributes and remove a tree left by a killed run.
2. With a remote `origin`, fetch `+refs/heads/<branch>:refs/remotes/origin/<branch>`. When the fetch fails but the reference exists, go on with it, log a `WARNING` and say it in `reason`. With no remote, no reference or no merge base, `base` stays `None` and `reason` says why.
3. Add a worktree, detached, at the merge base of `HEAD` and the reference, or at `HEAD` when there is no base.
4. Copy the own files from the checkout: list them with `git --literal-pathspecs ls-files --cached --others --exclude-standard -z -- <own files>`, copy those that exist with `shutil.copy2` and `follow_symlinks=False`, and delete from the tree those the starting commit holds (`git --literal-pathspecs ls-tree -r -z --name-only`) and the checkout no longer has.
5. `git add -A` in the tree, then read `changed` from `git diff --cached --no-renames --name-only -z`.
6. With a base, write the patch (`git diff --cached --binary --full-index --no-renames --no-color --no-ext-diff --src-prefix=a/ --dst-prefix=b/`) to a file beside the tree, check out the reference with `--force --detach`, and apply it with `git apply --3way --binary`. Nothing to apply when the patch is empty. Delete the patch file whatever happens.
7. When it does not apply, `conflicts` is what `git diff --name-only --diff-filter=U -z` lists, else the changed files that the `error:` lines of stderr name, else every changed file.

**Never commit, and never move the HEAD or the index of the main checkout.** `remove` uses `WorktreeFolder.remove` with a `Worktree` built from the starting commit and its tree, then removes the folder of the worktrees when it is empty, an `OSError` there being logged and ignored. Never call `remove_all`: it would remove the worktrees of the ticket's workers.

Follow `AGENT.md`, its Harness-Scaffold section first, and the style of `src/hscaffold/engine/orchestrator/worktree/worktree.py`. Keep Windows working (paths with spaces, read-only files). Change no test.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder(checkout: Path, ticket: str, logger=None)`: property `path -> Path`, `worktree_path(task: str) -> Path`, `async remove(worktree: Worktree) -> None` (does nothing more when it is already gone).
- `hscaffold.model.engine.orchestrator.worktree.worktree.Worktree(ticket: str, task: str, path: Path, start_commit: str, base_tree: str)`.
- `hscaffold.core.git.process.process.GitProcess()`: `async call(arguments: List[str], cwd: Path) -> str`, `async call_bytes(arguments, cwd) -> bytes`, `async probe(arguments, cwd) -> Tuple[int, str]` (exit code and stderr); the first two raise `SEGitError` of `hscaffold.core.git.exception`.

Module `hscaffold.module.ticket.done.check.tree.tree`:
- `class DoneTree`:
  - `TASK: ClassVar[str] = "done-check"`, `REMOTE: ClassVar[str] = "origin"`.
  - `def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger] = None) -> None` (`branch` is the development branch, such as `develop`).
  - Attributes: `base: Optional[str]` (`origin/<branch>` once merged onto, else `None`), `reason: str` (why the merge check does not apply, or a remark such as a failed fetch, else empty), `conflicts: List[str]` (sorted relative POSIX paths), `changed: List[str]` (sorted relative POSIX paths the ticket changes). All are empty before `build`.
  - `@property def path(self) -> Path`: `WorktreeFolder(checkout, ticket).worktree_path(TASK)`.
  - `async def build(self, own_files: Sequence[str]) -> None`: builds the tree from the own files, relative POSIX paths of files or of folders. Raises `SEGitError` when Git fails, after the partial tree is removed. A conflict raises nothing.
  - `async def remove(self) -> None`: removes the tree, doing nothing when there is none.

### <a id="k16"></a>K16: Keep each check's output as evidence

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/evidence/__init__.py`
- `src/hscaffold/module/ticket/done/check/evidence/evidence.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/evidence -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `EvidenceFile` as the interface pins it, so that `tests/module/ticket/done/check/evidence/` passes.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) ("Files written" and the non-functional notes: plain text, no secret), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (criteria 1 and 6).

The engine's own token variables are named `HSCAFFOLD_<NAME>_TOKEN`, so `SECRET_SUFFIXES` covers them. Write through `TextFile`. **Never log a secret, a variable's value or the output**, only paths and counts. Never read the keyring here: it could ask the person for a password.

Follow `AGENT.md`, its Harness-Scaffold section first. Change no test.

Interface (the tests and the code meet on it): Existing, to use as they are: `hscaffold.core.terminal.log.mask.SecretMask()` with `register(secret: str) -> None` and `mask(text: str) -> str` (writes `***`); `hscaffold.core.file.text.text.TextFile()` with `write(path: Path, text: str) -> None` (creates the folders, raises `SETextFileUnwritable`).

Module `hscaffold.module.ticket.done.check.evidence.evidence`:
- `class EvidenceFile`:
  - `SUFFIX: ClassVar[str] = ".txt"`, `SECRET_SUFFIXES: ClassVar[Tuple[str, ...]] = ("_TOKEN", "_SECRET", "_PASSWORD", "_API_KEY")`, `SECRET_LENGTH_MIN: ClassVar[int] = 8`.
  - `def __init__(self, folder: Path, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None`: `folder` is the `tests-evidences` folder of the ticket. The mask, a new one when `None`, also receives the value of each environment variable whose name ends with one of `SECRET_SUFFIXES` and whose value has at least `SECRET_LENGTH_MIN` characters.
  - `def path(self, name: str) -> Path`: `folder / "<name>.txt"`, the name in lower case with each run of characters other than `a-z` and `0-9` written as one `-`.
  - `def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`: writes three header lines, `Check: <name>`, `Command: <the arguments joined by spaces, or none>` and `Exit code: <code, or none>`, then an empty line and the output, all masked and without ANSI codes, and returns the path.

### <a id="k17"></a>K17: Limit the heavy gates that run at once

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K18](#k18), [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/slot/__init__.py`
- `src/hscaffold/module/ticket/done/check/slot/slot.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/slot -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `HeavySlot` as the interface pins it, so that `tests/module/ticket/done/check/slot/` passes.

Specifications: [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (two tickets running the code checks both run, a third waits), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (non-functional notes: `orchestrator.heavy-slots`, default 2, Proposed).

One `FileLock` per slot, so that the system frees a slot when its holder dies. `take` never blocks the event loop: it waits with `asyncio.sleep` between two tries, and logs at `INFO` once when it starts to wait and once when it holds a slot. Do not add the `heavy-slots` key to the configuration: it is Proposed and `harness.yaml` has no such key yet, so the default is the constant of the interface.

Follow `AGENT.md`, its Harness-Scaffold section first. Change no test.

Interface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.core.file.lock.lock.FileLock(path: Path, logger=None)`: property `held -> bool`, `try_acquire() -> bool` (creates the folders and the file), `release() -> None`. The system releases it when its holder dies.

Module `hscaffold.module.ticket.done.check.slot.slot`:
- `class HeavySlot`:
  - `SLOTS_DEFAULT: ClassVar[int] = 2`, `FILE_NAME: ClassVar[str] = "heavy-{number}.lock"` (numbers from 1).
  - `def __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None`: `folder` holds one lock file per slot.
  - `@property def held(self) -> bool`.
  - `def try_take(self) -> bool`: takes the first free slot without waiting, `True` when this instance holds one.
  - `def release(self) -> None`: gives the slot back, doing nothing when none is held.
  - `async def take(self) -> None`: tries every `poll_interval_s`, with `asyncio.sleep`, until a slot is held.

### <a id="k14"></a>K14: Select the checks of each language pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K12](#k12) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/selection/__init__.py`
- `src/hscaffold/module/ticket/done/check/selection/selection.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/selection -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `DoneSelection` as the interface pins it, so that `tests/module/ticket/done/check/selection/` passes.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow step 2), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).

Rule 4 of the interface exists because `PythonPack.checks` returns nothing yet and its file is held by ticket T5.28: without it, a Python ticket would pass with no check run. Write that reason in the class's `Notes:`, and say that it adds nothing once a pack declares its own checks. Rule 6 exists because the clean tree has no installed dependencies. `select` runs nothing and names no language: a new pack needs no change here.

Follow `AGENT.md`, its Harness-Scaffold section first. Change no pack (`src/hscaffold/extension/pack/`) and no test; if a test needs one, report it in `blocked_by`.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.module.setup.generation.pack.set.PackSet(registry: Optional[Registry] = None, logger=None)`: `packs(config: HarnessConfig) -> List[LanguagePack]`, `toolchain(config, pack) -> str`, `folders(config, pack) -> List[str]` (`["."]` for a single language, else the id of the pack).
- `hscaffold.extension.pack.pack.LanguagePack`: `describe() -> PackDescription` (`id: str`, `extensions: List[str]`, `toolchains: List[str]`, the default first), `commands(toolchain: str) -> List[ToolchainCommand]`, `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`.
- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=".", cost_class=CostClass.LIGHT)`.

Built by another task of this ticket: `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = ".")`, frozen, with the properties `name -> str` (`<pack>-<command.name>`, then `-<working folder>` when it is not `.`) and `heavy -> bool`, and `location(tree: Path) -> Path`.

Module `hscaffold.module.ticket.done.check.selection.selection`:
- `class DoneSelection`:
  - `CHECK_NAMES: ClassVar[Tuple[str, ...]] = ("lint", "typecheck", "test")`, `INSTALL: ClassVar[str] = "install"`.
  - `def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None` (a new `PackSet()` when `None`).
  - `def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`: one key per language pack, in the order of `harness.yaml`, its value empty when no changed path calls for a check of the pack.

Rules of `select`, per pack: (1) its folder is the first of `PackSet.folders` when that folder exists in `tree`, else `.`; (2) it receives the changed paths below its folder, relative to it; (3) its checks are `pack.checks(paths)`; (4) when that is empty and a path ends with one of `describe().extensions`, its checks are the commands of its toolchain named in `CHECK_NAMES`; (5) when the toolchain is not the first one described, a declared check is replaced by the toolchain's command of the same name, when there is one; (6) when it has a check, the toolchain's `install` command comes first.

### <a id="k15"></a>K15: Read the failures a tool reports

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K05](#k05), [K11](#k11) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/output/__init__.py`
- `src/hscaffold/module/ticket/done/check/output/output.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/output -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `ToolOutput` as the interface pins it, so that `tests/module/ticket/done/check/output/` passes.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (error flow 1: the failure names the file the tool reports it in), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).

Read the forms tools share, never a tool's name: `path:line[:column]` with a message after it or on the line before (` --> path:line:column` takes the line before), `path(line,column): message`, a line holding only a path followed by indented `line:column  message` lines, and `FAILED path::test - message` or `FAIL  path > test`, which have no line. Remove the ANSI codes first. A location counts only when its file exists in the tree, outside `SKIPPED_FOLDERS`: resolve both paths, since the temporary folder of macOS is a link, and accept a Windows drive and backslashes. One failure per file and line, in output order, at most `FAILURES_MAX`. **The result never decides a verdict**: it only explains a failed exit code. Never log the output.

Follow `AGENT.md`, its Harness-Scaffold section first. Change no test.

Interface (the tests and the code meet on it): Built by another task of this ticket: `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`, frozen; `file` is a relative POSIX path, `line` is at least 1 and needs a `file`, `message` is not empty.

Module `hscaffold.module.ticket.done.check.output.output`:
- `class ToolOutput`:
  - `FAILURES_MAX: ClassVar[int] = 10`, `NOTHING_PRINTED: ClassVar[str] = "The command failed and printed nothing."`, `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({"node_modules", ".venv", "site-packages"})`. The patterns of the forms are `ClassVar[Pattern[str]]` attributes.
  - `def __init__(self, logger: Optional[Logger] = None) -> None`.
  - `def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]`: the first failures of the output of a command that ran in `folder`, a folder of `tree`. The list is never empty. Each file is relative to `tree`, with `/`.

### <a id="k20"></a>K20: Update the README of the ticket models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K11](#k11), [K12](#k12) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` prints nothing.

**Brief:**

Add the four models of the done check to the README of the ticket models, in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/ticket`.

Describe, from the code of `src/hscaffold/model/module/ticket/done/`: `DoneStatus`, `DoneStep` (one command of one language pack), `DoneFailure` (file, line, message), `DoneVerdict` (why its status and its exit code can never disagree, and why a not-applicable verdict needs its reason) and `DoneReport` (`passed` and `failed`). Update the folder table, the specifications table, the fields and exceptions tables, the Mermaid diagram, the most connected nodes and the structure tree. Say nothing the code and the specifications do not say.

Specifications to link: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md). British English, no em dash.

### <a id="k18"></a>K18: Run the checks as fixed commands in one gate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K08](#k08), [K11](#k11), [K12](#k12), [K15](#k15), [K16](#k16), [K17](#k17) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/gate/__init__.py`
- `src/hscaffold/module/ticket/done/check/gate/gate.py`
- `src/hscaffold/module/ticket/done/check/gate/factory/__init__.py`
- `src/hscaffold/module/ticket/done/check/gate/factory/factory.py`

**Done when:** `uv run pytest tests/module/ticket/done/check/gate -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `DoneGate` and `DoneGateFactory` as the interface pins them, so that `tests/module/ticket/done/check/gate/` passes.

Specifications: [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (criteria 1, 2, 3 and 5), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 3 and 4, error flow 2), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).

`run`, step by step, one after the other:
- The folder of the step is not in the tree: `NOT_APPLICABLE`, with the reason, and nothing runs.
- The `install` step of the same pack failed: `NOT_APPLICABLE`, with a reason that names it.
- Otherwise, one `FixedCommand` from `FixedCommandFactory`, under `asyncio.wait_for(command.execute(), timeout_s)`, as `src/hscaffold/module/rule/hook/check/check.py` does. Its exit code is the verdict: 0 is `PASSED`, any other `FAILED`, with the failures read by `ToolOutput`. A failure does not stop the next steps.
- Past the timeout: `FAILED`, no exit code, the reason with the seconds, and an evidence file that says so.
- Each step that ran writes its evidence.

No agent is called anywhere. `close` is safe after a failed `initialize`. The action of `SETicketToolMissing` says to install the named tools and run the check again. Never log an output.

Follow `AGENT.md`, its Harness-Scaffold section first; the factory follows `src/hscaffold/engine/orchestrator/run/command/factory/factory.py`. Change no test, and not `src/hscaffold/module/ticket/exception/`: the exception exists.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.core.runnable.asynchronous.AsyncRunnable`: `async initialize()`, `async run()`, `async close()`, and `async execute()`, which calls the three and always closes. `hscaffold.core.runnable.factory.factory.RunnableFactory[...]` with `create()`.
- `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path).create() -> FixedCommand`; `await command.execute()`, then `command.result: Optional[FixedCommandResult]` with `exit_code: int` and `output: str`; `SEFixedCommandUnstartable` of `hscaffold.engine.orchestrator.run.command.exception`.
- `SETicketToolMissing(cause, action)` of `hscaffold.module.ticket.exception`.
- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=".", cost_class=CostClass.LIGHT)`; `CostClass` of `hscaffold.model.extension.pack.enums`.

Built by other tasks of this ticket:
- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = ".")`: `name -> str` (`<pack>-<command.name>`), `heavy -> bool`, `location(tree: Path) -> Path`.
- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.
- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = "", failures: List[DoneFailure] = [])`.
- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.
- `hscaffold.module.ticket.done.check.output.output.ToolOutput()`: `failures(output: str, folder: Path, tree: Path) -> List[DoneFailure]`.
- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `path(name: str) -> Path`, `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.
- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path, slots: int = 2, poll_interval_s: float = 2.0)`: `held -> bool`, `try_take() -> bool`, `release() -> None`, `async take() -> None`.

Module `hscaffold.module.ticket.done.check.gate.gate`:
- `class DoneGate(AsyncRunnable)`:
  - `TIMEOUT_S: ClassVar[int] = 1800`, `INSTALL: ClassVar[str] = "install"`.
  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`; attribute `verdicts: List[DoneVerdict]`, empty until `run`.
  - `async def initialize(self) -> None`: raises `SETicketToolMissing` naming every program `shutil.which` does not find among the steps whose `location(tree)` is a folder, then takes the slot when one of those steps is heavy.
  - `async def run(self) -> None`: one verdict per step, in order, each verdict named `step.name` and its `evidence` the name of the evidence file. Raises `SETicketToolMissing` from `SEFixedCommandUnstartable`.
  - `async def close(self) -> None`: releases the slot.

Module `hscaffold.module.ticket.done.check.gate.factory.factory`:
- `class DoneGateFactory(RunnableFactory[DoneGate])`: `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`, `def create(self) -> DoneGate`.

### <a id="k19"></a>K19: Write the done check of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K09](#k09), [K10](#k10), [K11](#k11), [K13](#k13), [K14](#k14), [K16](#k16), [K17](#k17), [K18](#k18) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/done/check/check.py`

**Done when:** `uv run pytest tests/module/ticket/done -n 2` passes, as does `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/module/ticket/done/check/project/test_typescript.py` where `node` and `pnpm` are installed, and `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.

**Brief:**

Write `DoneCheck`, the flow that joins the parts of `src/hscaffold/module/ticket/done/check/`, as the interface pins it, so that the tests of `tests/module/ticket/done/check/` pass, those on real projects included.

Specifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).

`check`, in order: the ID, the configuration, the own files, then, in a `try` whose `finally` awaits `DoneTree.remove()`:
1. `DoneTree(root, id, config.git.development_branch).build(own files)`.
2. The verdict `MERGE_CHECK`, always first, with its own evidence file (no command, no exit code): `FAILED` with one failure per conflicting file, `NOT_APPLICABLE` with the tree's reason when there is no base, else `PASSED`, its reason the tree's remark if any.
3. On a conflict, nothing else runs. Otherwise `DoneSelection(packs).select(config, tree.changed, tree.path)`: a pack with no step gives one `NOT_APPLICABLE` verdict named after the pack, whose reason says that no changed path calls for its checks; every step goes to one `DoneGate` built by `DoneGateFactory` and run with `execute()`. Skip the gate when there is no step. Keep the verdicts in the order of the packs.

Then one `PROGRESS.md` event from `EVENT`, the report printed by `show`, and the report returned. The evidence folder is `<ticket folder>/tests-evidences`, and the folder of the slots is `<git common dir>/hscaffold/slot`, the common directory read with `GitProcess().call(["rev-parse", "--git-common-dir"], root)`, so that every run of the repository shares them.

`show` uses `console.header("ticket", ...)`, then `console.line(LineKind.DONE | FAILED | SKIPPED, ...)` with the status always written as a word, and `console.text` for each failure and for the evidence folder. `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.

No agent is called, no fix is sent back and no command is added to `src/hscaffold/command/`: these are later tickets. Follow `AGENT.md`, its Harness-Scaffold section first, and the style of `src/hscaffold/module/ticket/plan/planning.py`. Change no test.

Interface (the tests and the code meet on it): Existing, to use as they are:
- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.
- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.
- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).
- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.
- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.

Built by other tasks of this ticket:
- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.
- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.
- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = "", failures: List[DoneFailure] = [])`.
- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.
- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = ".")`.
- `hscaffold.module.ticket.done.check.tree.tree.DoneTree(checkout: Path, ticket: str, branch: str)`: `path -> Path`, `base: Optional[str]`, `reason: str`, `conflicts: List[str]`, `changed: List[str]`, `async build(own_files: Sequence[str]) -> None`, `async remove() -> None`.
- `hscaffold.module.ticket.done.check.selection.selection.DoneSelection(packs: Optional[PackSet] = None)`: `select(config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`.
- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.
- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path)`.
- `hscaffold.module.ticket.done.check.gate.factory.factory.DoneGateFactory(steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800)`: `create() -> DoneGate`, whose `verdicts: List[DoneVerdict]` is read after `await gate.execute()`.

Module `hscaffold.module.ticket.done.check.check`:
- `class DoneCheck(TicketFlow)`:
  - `EVIDENCE_FOLDER: ClassVar[str] = "tests-evidences"`, `MERGE_CHECK: ClassVar[str] = "onto-the-development-branch"`, `EVENT: ClassVar[str] = "Done check: {passed} passed, {failed} failed, {skipped} not applicable"`.
  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.
  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.
  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.
  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.

### <a id="k21"></a>K21: Update the README of the ticket module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/ticket/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Add the done check to the README of the ticket module, in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.

Ticket T5.28 also changes this README: only add lines for the done check, and leave every other line as it is, so that the two changes merge (TKT-16).

Explain, from the code of `src/hscaffold/module/ticket/done/check/`: `DoneCheck` and its steps; the clean tree beside the checkout, that nothing is committed and that the tree is always removed; how the checks of each pack are chosen, with the `install` command first and the fallback on the toolchain's commands; the gate, its exit codes, its timeout, the missing tool and the heavy slots; the evidence files and their masked secrets; and the failures with their file and line. Say also what it does not do yet: the fix rounds (T5.09, T5.24), the checks of the ticket's documents, the reuse of a verdict, and the command `hscaffold ticket check`. Add a Mermaid diagram of the flow. Say nothing the code and the specifications do not say.

Specifications to link: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md). British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Test the models of the done check's outcome",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/done/test_enums.py",
      "tests/model/module/ticket/done/failure/test_failure.py",
      "tests/model/module/ticket/done/verdict/test_verdict.py",
      "tests/model/module/ticket/done/report/test_report.py"
    ],
    "brief": "Write the tests of the enum and the three frozen Pydantic models that hold the outcome of a done check, before the code exists. Follow `AGENT.md` (its Harness-Scaffold section wins) and the shape of `tests/model/module/ticket/plan/answer/test_answer.py`.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (a verdict per check, the file and line of a failure, `not applicable` with its reason), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (the exit code decides).\n\nTests:\n- `TestEnums`: the three values of `DoneStatus`.\n- For each model, one class (`TestDoneFailure`, `TestDoneVerdict`, `TestDoneReport`) with the six tests `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip` (dump by alias, then validate again).\n- `DoneFailure`: a line without a file is refused, as are an absolute path, line 0 and a boolean line.\n- `DoneVerdict`: exit code 0 with `FAILED`, exit code 1 with `PASSED`, and any exit code with `NOT_APPLICABLE` are each refused. `NOT_APPLICABLE` without a reason is refused. `PASSED` with no exit code is accepted (the merge check runs no command).\n- `DoneReport`: `passed` is true with `PASSED` and `NOT_APPLICABLE` verdicts only, false with one `FAILED`; `failed` keeps the order; an empty list of verdicts is refused.\n\nAssert the specific exception each time. No `__init__.py` in `tests/`.\n\nInterface (the tests and the code meet on it): Every model is a frozen `pydantic.BaseModel` with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. Every exception is built as `Exception(cause, action)`, as `SEInvalidModelException` of `hscaffold.core.exception` is.\n\nModule `hscaffold.model.module.ticket.done.enums`:\n- `@unique class DoneStatus(StrEnum)`: `FAILED = \"failed\"`, `NOT_APPLICABLE = \"not-applicable\"`, `PASSED = \"passed\"`.\n\nModule `hscaffold.model.module.ticket.done.failure.failure`:\n- `class DoneFailure(BaseModel)`: `LINE_MIN: ClassVar[int] = 1`; `file: Optional[str] = None` (a relative POSIX path, judged by `RelativePath().is_relative(value)` of `hscaffold.model.extension.pack.relative.path.path`); `line: Optional[int] = None` (an integer of at least 1, never a bool); `message: str` (required, stripped, not empty).\n- A `@model_validator(mode=\"after\")` refuses a `line` with no `file`.\n- Package `hscaffold.model.module.ticket.done.failure.exception` (file `done_failure_exceptions.py`): `SEInvalidDoneFailureException(SEInvalidModelException)`, and its subclasses `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile`.\n\nModule `hscaffold.model.module.ticket.done.verdict.verdict`:\n- `class DoneVerdict(BaseModel)`: `name: str` (required, stripped, not empty); `status: DoneStatus` (required, a member or its exact value); `exit_code: Optional[int] = None` (never a bool); `evidence: Optional[str] = None` (the name of the evidence file in `tests-evidences/`, stripped, not empty when given); `reason: str = \"\"` (stripped); `failures: List[DoneFailure] = []` (each item a `DoneFailure` or a mapping that becomes one).\n- `@model_validator(mode=\"after\")`: with an `exit_code`, the status is `PASSED` when it is 0 and `FAILED` otherwise, else `SEDoneVerdictStatusMismatch`; a `NOT_APPLICABLE` verdict with an empty `reason` raises `SEDoneVerdictReasonMissing`. The status mismatch is checked first.\n- Package `hscaffold.model.module.ticket.done.verdict.exception` (file `done_verdict_exceptions.py`): `SEInvalidDoneVerdictException(SEInvalidModelException)`, and its subclasses `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch`.\n\nModule `hscaffold.model.module.ticket.done.report.report`:\n- `class DoneReport(BaseModel)`: `ticket: str` (required, stripped, not empty); `base: Optional[str] = None` (the reference merged onto, such as `origin/develop`, stripped, not empty when given); `changed: List[str] = []` (the changed relative POSIX paths, non-empty strings); `verdicts: List[DoneVerdict]` (required, not empty, each item a `DoneVerdict` or a mapping that becomes one).\n- `@property def passed(self) -> bool`: no verdict is `FAILED`.\n- `@property def failed(self) -> List[DoneVerdict]`: the `FAILED` verdicts, in order.\n- Package `hscaffold.model.module.ticket.done.report.exception` (file `done_report_exceptions.py`): `SEInvalidDoneReportException(SEInvalidModelException)`, and its subclasses `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`.",
    "done_when": "`uv run ruff check tests/model/module/ticket/done` and `uv run ruff format --check tests/model/module/ticket/done` pass, and `uv run pytest tests/model/module/ticket/done -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Every model is a frozen `pydantic.BaseModel` with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. Every exception is built as `Exception(cause, action)`, as `SEInvalidModelException` of `hscaffold.core.exception` is.\n\nModule `hscaffold.model.module.ticket.done.enums`:\n- `@unique class DoneStatus(StrEnum)`: `FAILED = \"failed\"`, `NOT_APPLICABLE = \"not-applicable\"`, `PASSED = \"passed\"`.\n\nModule `hscaffold.model.module.ticket.done.failure.failure`:\n- `class DoneFailure(BaseModel)`: `LINE_MIN: ClassVar[int] = 1`; `file: Optional[str] = None` (a relative POSIX path, judged by `RelativePath().is_relative(value)` of `hscaffold.model.extension.pack.relative.path.path`); `line: Optional[int] = None` (an integer of at least 1, never a bool); `message: str` (required, stripped, not empty).\n- A `@model_validator(mode=\"after\")` refuses a `line` with no `file`.\n- Package `hscaffold.model.module.ticket.done.failure.exception` (file `done_failure_exceptions.py`): `SEInvalidDoneFailureException(SEInvalidModelException)`, and its subclasses `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile`.\n\nModule `hscaffold.model.module.ticket.done.verdict.verdict`:\n- `class DoneVerdict(BaseModel)`: `name: str` (required, stripped, not empty); `status: DoneStatus` (required, a member or its exact value); `exit_code: Optional[int] = None` (never a bool); `evidence: Optional[str] = None` (the name of the evidence file in `tests-evidences/`, stripped, not empty when given); `reason: str = \"\"` (stripped); `failures: List[DoneFailure] = []` (each item a `DoneFailure` or a mapping that becomes one).\n- `@model_validator(mode=\"after\")`: with an `exit_code`, the status is `PASSED` when it is 0 and `FAILED` otherwise, else `SEDoneVerdictStatusMismatch`; a `NOT_APPLICABLE` verdict with an empty `reason` raises `SEDoneVerdictReasonMissing`. The status mismatch is checked first.\n- Package `hscaffold.model.module.ticket.done.verdict.exception` (file `done_verdict_exceptions.py`): `SEInvalidDoneVerdictException(SEInvalidModelException)`, and its subclasses `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch`.\n\nModule `hscaffold.model.module.ticket.done.report.report`:\n- `class DoneReport(BaseModel)`: `ticket: str` (required, stripped, not empty); `base: Optional[str] = None` (the reference merged onto, such as `origin/develop`, stripped, not empty when given); `changed: List[str] = []` (the changed relative POSIX paths, non-empty strings); `verdicts: List[DoneVerdict]` (required, not empty, each item a `DoneVerdict` or a mapping that becomes one).\n- `@property def passed(self) -> bool`: no verdict is `FAILED`.\n- `@property def failed(self) -> List[DoneVerdict]`: the `FAILED` verdicts, in order.\n- Package `hscaffold.model.module.ticket.done.report.exception` (file `done_report_exceptions.py`): `SEInvalidDoneReportException(SEInvalidModelException)`, and its subclasses `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Test the model of one step of the done check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/done/step/test_step.py"
    ],
    "brief": "Write the tests of `DoneStep`, the frozen model of one command the done check runs for one language pack, before the code exists. Follow `AGENT.md` and the shape of `tests/model/module/ticket/plan/answer/test_answer.py`.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`ToolchainCommand`: name, command line, working folder, cost class), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (heavy and light).\n\nTests, in one class `TestDoneStep`: the six model tests (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), then `name` with the root working folder (`python-lint`) and with `apps/web` (`typescript-lint-apps-web`), `heavy` for both cost classes, and `location` joining the tree, the pack's folder and the command's working folder, with a tree whose path holds spaces.\n\nInterface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)`, frozen; `hscaffold.model.extension.pack.enums.CostClass` with `HEAVY` and `LIGHT`; `hscaffold.model.extension.pack.relative.path.path.RelativePath().is_relative(text, allow_root=True) -> bool`.\n\nModule `hscaffold.model.module.ticket.done.step.step`:\n- `class DoneStep(BaseModel)`, with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- Fields: `pack: str` (required, the id of the language pack, stripped, not empty); `command: ToolchainCommand` (required, a `ToolchainCommand` or a mapping that becomes one); `folder: str = \".\"` (the folder the pack owns in the tree, a relative POSIX path, `None` gives `.`).\n- `@property def name(self) -> str`: `<pack>-<command.name>`, followed by `-` and the command's working folder with each `/` written `-` when that folder is not `.`.\n- `@property def heavy(self) -> bool`: the cost class of the command is `CostClass.HEAVY`.\n- `def location(self, tree: Path) -> Path`: `tree / folder / command.working_folder`.\n\nPackage `hscaffold.model.module.ticket.done.step.exception` (file `done_step_exceptions.py`): `SEInvalidDoneStepException(SEInvalidModelException)`, and its subclasses `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack`, each built as `Exception(cause, action)`.",
    "done_when": "`uv run ruff check tests/model/module/ticket/done/step` and `uv run ruff format --check tests/model/module/ticket/done/step` pass, and `uv run pytest tests/model/module/ticket/done/step -n 2` fails only because the module of the interface does not exist yet.",
    "interface": "Existing, to use as it is: `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)`, frozen; `hscaffold.model.extension.pack.enums.CostClass` with `HEAVY` and `LIGHT`; `hscaffold.model.extension.pack.relative.path.path.RelativePath().is_relative(text, allow_root=True) -> bool`.\n\nModule `hscaffold.model.module.ticket.done.step.step`:\n- `class DoneStep(BaseModel)`, with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- Fields: `pack: str` (required, the id of the language pack, stripped, not empty); `command: ToolchainCommand` (required, a `ToolchainCommand` or a mapping that becomes one); `folder: str = \".\"` (the folder the pack owns in the tree, a relative POSIX path, `None` gives `.`).\n- `@property def name(self) -> str`: `<pack>-<command.name>`, followed by `-` and the command's working folder with each `/` written `-` when that folder is not `.`.\n- `@property def heavy(self) -> bool`: the cost class of the command is `CostClass.HEAVY`.\n- `def location(self, tree: Path) -> Path`: `tree / folder / command.working_folder`.\n\nPackage `hscaffold.model.module.ticket.done.step.exception` (file `done_step_exceptions.py`): `SEInvalidDoneStepException(SEInvalidModelException)`, and its subclasses `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack`, each built as `Exception(cause, action)`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Test the clean tree of the ticket's own changes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/tree/conftest.py",
      "tests/module/ticket/done/check/tree/test_tree.py"
    ],
    "brief": "Write the tests of `DoneTree`, the clean tree beside the main checkout that holds only the ticket's own changes merged onto the development branch, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 1 and 6, alternative flows 1 and 2, error flow 5), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md).\n\nIn `conftest.py`, a fixture `repository` builds, with `SampleRepository().create(tmp_path)` of `tests.core.git.sample_repository` (a repository with `README.md`, `src/app.py` and `tests/test_app.py`, in a path with spaces and accents), a checkout whose branch `develop` is pushed to a bare repository `origin` in `tmp_path` and whose current branch is `feature/tickets`.\n\nTests with real Git:\n- An own file changed, one new and untracked, one deleted: the tree shows all three, and `changed` lists exactly their sorted paths.\n- Another ticket's modified and untracked files in the checkout are not in the tree.\n- A folder entry ending with `/` takes every file below it, ignored files left out.\n- `develop` moved on `origin` in another file: the tree holds both, and `base` is `origin/develop`.\n- `develop` changed the same line: `conflicts` names that file and no exception is raised. The same for a file `develop` deleted and the ticket changed.\n- No remote: `base` is `None`, `reason` is not empty, and the tree holds the own files on `HEAD`.\n- The HEAD, the index (`git diff --cached`) and `git status --porcelain` of the main checkout are the same before and after, and `git log --all` gains no commit of the engine.\n- `remove()` leaves no folder and `git worktree list` shows only the main checkout; a second `remove()`, and one before any `build`, do nothing.\n- A tree left by a killed run is replaced by the next `build`.\n- The tree is below the folder of `WorktreeFolder`, beside the checkout, not in the checkout.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder(checkout: Path, ticket: str, logger=None)`: property `path -> Path`, `worktree_path(task: str) -> Path`, `async remove(worktree: Worktree) -> None` (does nothing more when it is already gone).\n- `hscaffold.model.engine.orchestrator.worktree.worktree.Worktree(ticket: str, task: str, path: Path, start_commit: str, base_tree: str)`.\n- `hscaffold.core.git.process.process.GitProcess()`: `async call(arguments: List[str], cwd: Path) -> str`, `async call_bytes(arguments, cwd) -> bytes`, `async probe(arguments, cwd) -> Tuple[int, str]` (exit code and stderr); the first two raise `SEGitError` of `hscaffold.core.git.exception`.\n\nModule `hscaffold.module.ticket.done.check.tree.tree`:\n- `class DoneTree`:\n  - `TASK: ClassVar[str] = \"done-check\"`, `REMOTE: ClassVar[str] = \"origin\"`.\n  - `def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger] = None) -> None` (`branch` is the development branch, such as `develop`).\n  - Attributes: `base: Optional[str]` (`origin/<branch>` once merged onto, else `None`), `reason: str` (why the merge check does not apply, or a remark such as a failed fetch, else empty), `conflicts: List[str]` (sorted relative POSIX paths), `changed: List[str]` (sorted relative POSIX paths the ticket changes). All are empty before `build`.\n  - `@property def path(self) -> Path`: `WorktreeFolder(checkout, ticket).worktree_path(TASK)`.\n  - `async def build(self, own_files: Sequence[str]) -> None`: builds the tree from the own files, relative POSIX paths of files or of folders. Raises `SEGitError` when Git fails, after the partial tree is removed. A conflict raises nothing.\n  - `async def remove(self) -> None`: removes the tree, doing nothing when there is none.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/tree` and `uv run ruff format --check tests/module/ticket/done/check/tree` pass, and `uv run pytest tests/module/ticket/done/check/tree -n 2` fails only because the module of the interface does not exist yet.",
    "interface": "Existing, to use as they are:\n- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder(checkout: Path, ticket: str, logger=None)`: property `path -> Path`, `worktree_path(task: str) -> Path`, `async remove(worktree: Worktree) -> None` (does nothing more when it is already gone).\n- `hscaffold.model.engine.orchestrator.worktree.worktree.Worktree(ticket: str, task: str, path: Path, start_commit: str, base_tree: str)`.\n- `hscaffold.core.git.process.process.GitProcess()`: `async call(arguments: List[str], cwd: Path) -> str`, `async call_bytes(arguments, cwd) -> bytes`, `async probe(arguments, cwd) -> Tuple[int, str]` (exit code and stderr); the first two raise `SEGitError` of `hscaffold.core.git.exception`.\n\nModule `hscaffold.module.ticket.done.check.tree.tree`:\n- `class DoneTree`:\n  - `TASK: ClassVar[str] = \"done-check\"`, `REMOTE: ClassVar[str] = \"origin\"`.\n  - `def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger] = None) -> None` (`branch` is the development branch, such as `develop`).\n  - Attributes: `base: Optional[str]` (`origin/<branch>` once merged onto, else `None`), `reason: str` (why the merge check does not apply, or a remark such as a failed fetch, else empty), `conflicts: List[str]` (sorted relative POSIX paths), `changed: List[str]` (sorted relative POSIX paths the ticket changes). All are empty before `build`.\n  - `@property def path(self) -> Path`: `WorktreeFolder(checkout, ticket).worktree_path(TASK)`.\n  - `async def build(self, own_files: Sequence[str]) -> None`: builds the tree from the own files, relative POSIX paths of files or of folders. Raises `SEGitError` when Git fails, after the partial tree is removed. A conflict raises nothing.\n  - `async def remove(self) -> None`: removes the tree, doing nothing when there is none.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Test the selection of each language pack's checks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/selection/test_selection.py"
    ],
    "brief": "Write the tests of `DoneSelection`, which lists the commands the done check runs for each language pack of `harness.yaml`, before the code exists. Follow `AGENT.md`.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow step 2), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`checks(changed_paths)` and `commands(toolchain)`), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n\nUse the installed packs through a real `PackSet()`, and a `HarnessConfig.model_validate` of `{\"project\": {\"name\": \"demo\"}, \"languages\": [...], \"git\": {\"host\": \"github\"}, \"project-management\": {\"tool\": \"none\"}, \"ai-tools\": [{\"id\": \"claude-code\", \"scope\": \"project\"}]}`. For the pack that declares its own checks, use `FakeLanguagePack` of `tests.contract.language.pack.fake.pack` (id `fake`, extension `.fake`, one check `lint`) behind a small `PackSet` subclass written inside a test as a local class.\n\nTests, in one class:\n- A TypeScript project and `src/main.ts`: the steps `typescript-install`, `typescript-lint`, `typescript-typecheck`, `typescript-test`, in that order, with the pnpm command lines.\n- The `npm` toolchain (`{\"id\": \"typescript\", \"toolchain\": \"npm\"}`): the same names with the npm command lines.\n- A Python project and `src/demo/a.py`: `python-install` (`uv sync`), `python-lint`, `python-typecheck`, `python-test`; with the `poetry` toolchain, the Poetry command lines. `PythonPack.checks` returns nothing today, which is what the fallback is for.\n- A changed `README.md` only: the pack's list is empty, with no install.\n- The fake pack's own declared check is used as it is, and the fallback adds nothing to it.\n- Two languages: the key order is that of `harness.yaml`, and a pack whose folder (its id) exists in the tree only receives the paths below it, relative to it, its steps carrying that folder; when the folder does not exist, the pack works on the root with every path.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry: Optional[Registry] = None, logger=None)`: `packs(config: HarnessConfig) -> List[LanguagePack]`, `toolchain(config, pack) -> str`, `folders(config, pack) -> List[str]` (`[\".\"]` for a single language, else the id of the pack).\n- `hscaffold.extension.pack.pack.LanguagePack`: `describe() -> PackDescription` (`id: str`, `extensions: List[str]`, `toolchains: List[str]`, the default first), `commands(toolchain: str) -> List[ToolchainCommand]`, `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`.\n\nBuilt by another task of this ticket: `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`, frozen, with the properties `name -> str` (`<pack>-<command.name>`, then `-<working folder>` when it is not `.`) and `heavy -> bool`, and `location(tree: Path) -> Path`.\n\nModule `hscaffold.module.ticket.done.check.selection.selection`:\n- `class DoneSelection`:\n  - `CHECK_NAMES: ClassVar[Tuple[str, ...]] = (\"lint\", \"typecheck\", \"test\")`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None` (a new `PackSet()` when `None`).\n  - `def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`: one key per language pack, in the order of `harness.yaml`, its value empty when no changed path calls for a check of the pack.\n\nRules of `select`, per pack: (1) its folder is the first of `PackSet.folders` when that folder exists in `tree`, else `.`; (2) it receives the changed paths below its folder, relative to it; (3) its checks are `pack.checks(paths)`; (4) when that is empty and a path ends with one of `describe().extensions`, its checks are the commands of its toolchain named in `CHECK_NAMES`; (5) when the toolchain is not the first one described, a declared check is replaced by the toolchain's command of the same name, when there is one; (6) when it has a check, the toolchain's `install` command comes first.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/selection` and `uv run ruff format --check tests/module/ticket/done/check/selection` pass, and `uv run pytest tests/module/ticket/done/check/selection -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Existing, to use as they are:\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry: Optional[Registry] = None, logger=None)`: `packs(config: HarnessConfig) -> List[LanguagePack]`, `toolchain(config, pack) -> str`, `folders(config, pack) -> List[str]` (`[\".\"]` for a single language, else the id of the pack).\n- `hscaffold.extension.pack.pack.LanguagePack`: `describe() -> PackDescription` (`id: str`, `extensions: List[str]`, `toolchains: List[str]`, the default first), `commands(toolchain: str) -> List[ToolchainCommand]`, `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`.\n\nBuilt by another task of this ticket: `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`, frozen, with the properties `name -> str` (`<pack>-<command.name>`, then `-<working folder>` when it is not `.`) and `heavy -> bool`, and `location(tree: Path) -> Path`.\n\nModule `hscaffold.module.ticket.done.check.selection.selection`:\n- `class DoneSelection`:\n  - `CHECK_NAMES: ClassVar[Tuple[str, ...]] = (\"lint\", \"typecheck\", \"test\")`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None` (a new `PackSet()` when `None`).\n  - `def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`: one key per language pack, in the order of `harness.yaml`, its value empty when no changed path calls for a check of the pack.\n\nRules of `select`, per pack: (1) its folder is the first of `PackSet.folders` when that folder exists in `tree`, else `.`; (2) it receives the changed paths below its folder, relative to it; (3) its checks are `pack.checks(paths)`; (4) when that is empty and a path ends with one of `describe().extensions`, its checks are the commands of its toolchain named in `CHECK_NAMES`; (5) when the toolchain is not the first one described, a declared check is replaced by the toolchain's command of the same name, when there is one; (6) when it has a check, the toolchain's `install` command comes first.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Test the reading of the failures a tool reports",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/output/test_output.py"
    ],
    "brief": "Write the tests of `ToolOutput`, which finds the first failures in the output of a failed check, with the file and line the tool reports, before the code exists. Follow `AGENT.md`.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (error flow 1 and acceptance criterion 2: the file and line the tool reports), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md) and [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md) (the tools).\n\nEach test creates the files named by the output in a temporary tree whose path holds a space, since a location is kept only when its file is in the tree. Parametrise the tools:\n- ruff, full form: a line `F401 [*] `os` imported but unused`, then ` --> src/a.py:1:8`. The message is the first line.\n- ruff, concise form: `src/a.py:1:8: F401 [*] `os` imported but unused`.\n- mypy: `src/a.py:3: error: Incompatible return value type  [return-value]`.\n- pytest: `tests/test_a.py:5: AssertionError`, and `FAILED tests/test_a.py::test_x - assert 1 == 2`, which has no line.\n- ESLint: a line holding only the absolute path of the file, then `  1:7  error  'x' is assigned a value but never used  no-unused-vars`.\n- tsc: `src/a.ts(3,5): error TS2322: Type 'string' is not assignable to type 'number'.` and `src/a.ts:3:5 - error TS2322: ...`.\n- Vitest: ` FAIL  src/a.test.ts > adds` and ` ❯ src/a.test.ts:5:17`.\n\nAnd: ANSI colour codes are ignored; an absolute path and a Windows path with backslashes come back relative to the tree, with `/`; a path relative to a working folder below the tree is prefixed with it; a location outside the tree, in `node_modules`, in `.venv` or in `site-packages` is ignored; a same file and line appears once; at most `FAILURES_MAX` failures, in output order; an output with no location gives one failure with no file, whose message is the last non-empty line; an empty output gives one failure that says the tool printed nothing.\n\nInterface (the tests and the code meet on it): Built by another task of this ticket: `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`, frozen; `file` is a relative POSIX path, `line` is at least 1 and needs a `file`, `message` is not empty.\n\nModule `hscaffold.module.ticket.done.check.output.output`:\n- `class ToolOutput`:\n  - `FAILURES_MAX: ClassVar[int] = 10`, `NOTHING_PRINTED: ClassVar[str] = \"The command failed and printed nothing.\"`, `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \".venv\", \"site-packages\"})`. The patterns of the forms are `ClassVar[Pattern[str]]` attributes.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]`: the first failures of the output of a command that ran in `folder`, a folder of `tree`. The list is never empty. Each file is relative to `tree`, with `/`.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/output` and `uv run ruff format --check tests/module/ticket/done/check/output` pass, and `uv run pytest tests/module/ticket/done/check/output -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Built by another task of this ticket: `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`, frozen; `file` is a relative POSIX path, `line` is at least 1 and needs a `file`, `message` is not empty.\n\nModule `hscaffold.module.ticket.done.check.output.output`:\n- `class ToolOutput`:\n  - `FAILURES_MAX: ClassVar[int] = 10`, `NOTHING_PRINTED: ClassVar[str] = \"The command failed and printed nothing.\"`, `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \".venv\", \"site-packages\"})`. The patterns of the forms are `ClassVar[Pattern[str]]` attributes.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]`: the first failures of the output of a command that ran in `folder`, a folder of `tree`. The list is never empty. Each file is relative to `tree`, with `/`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Test the evidence files of the checks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/evidence/test_evidence.py"
    ],
    "brief": "Write the tests of `EvidenceFile`, which keeps the output of each check as one text file of the ticket, before the code exists. Follow `AGENT.md`.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (\"Files written\": `tests-evidences/*.txt`, one per check; every output is plain text and holds no secret), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (acceptance criteria 1 and 6: the captured output kept, a credential removed).\n\nTests, in one class, with made-up values only:\n- `write` creates the folder and the file `<name>.txt` in UTF-8, with the command, the exit code and the whole output, accents included; it returns the path.\n- An exit code of `None` is written as `none`.\n- A second `write` of the same name replaces the first; another file of the folder, such as `planner-facts.md`, is untouched.\n- A name with capitals, a slash or spaces gives a kebab-case file name inside the folder.\n- ANSI colour codes are removed.\n- With `monkeypatch.setenv`, the value of `HSCAFFOLD_GITHUB_TOKEN` and of a variable ending in `_API_KEY` are replaced by `***` in the output and in the command line; a value shorter than `SECRET_LENGTH_MIN` is left alone. A secret registered in a given `SecretMask` is masked too.\n\nInterface (the tests and the code meet on it): Existing, to use as they are: `hscaffold.core.terminal.log.mask.SecretMask()` with `register(secret: str) -> None` and `mask(text: str) -> str` (writes `***`); `hscaffold.core.file.text.text.TextFile()` with `write(path: Path, text: str) -> None` (creates the folders, raises `SETextFileUnwritable`).\n\nModule `hscaffold.module.ticket.done.check.evidence.evidence`:\n- `class EvidenceFile`:\n  - `SUFFIX: ClassVar[str] = \".txt\"`, `SECRET_SUFFIXES: ClassVar[Tuple[str, ...]] = (\"_TOKEN\", \"_SECRET\", \"_PASSWORD\", \"_API_KEY\")`, `SECRET_LENGTH_MIN: ClassVar[int] = 8`.\n  - `def __init__(self, folder: Path, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None`: `folder` is the `tests-evidences` folder of the ticket. The mask, a new one when `None`, also receives the value of each environment variable whose name ends with one of `SECRET_SUFFIXES` and whose value has at least `SECRET_LENGTH_MIN` characters.\n  - `def path(self, name: str) -> Path`: `folder / \"<name>.txt\"`, the name in lower case with each run of characters other than `a-z` and `0-9` written as one `-`.\n  - `def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`: writes three header lines, `Check: <name>`, `Command: <the arguments joined by spaces, or none>` and `Exit code: <code, or none>`, then an empty line and the output, all masked and without ANSI codes, and returns the path.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/evidence` and `uv run ruff format --check tests/module/ticket/done/check/evidence` pass, and `uv run pytest tests/module/ticket/done/check/evidence -n 2` fails only because the module of the interface does not exist yet.",
    "interface": "Existing, to use as they are: `hscaffold.core.terminal.log.mask.SecretMask()` with `register(secret: str) -> None` and `mask(text: str) -> str` (writes `***`); `hscaffold.core.file.text.text.TextFile()` with `write(path: Path, text: str) -> None` (creates the folders, raises `SETextFileUnwritable`).\n\nModule `hscaffold.module.ticket.done.check.evidence.evidence`:\n- `class EvidenceFile`:\n  - `SUFFIX: ClassVar[str] = \".txt\"`, `SECRET_SUFFIXES: ClassVar[Tuple[str, ...]] = (\"_TOKEN\", \"_SECRET\", \"_PASSWORD\", \"_API_KEY\")`, `SECRET_LENGTH_MIN: ClassVar[int] = 8`.\n  - `def __init__(self, folder: Path, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None`: `folder` is the `tests-evidences` folder of the ticket. The mask, a new one when `None`, also receives the value of each environment variable whose name ends with one of `SECRET_SUFFIXES` and whose value has at least `SECRET_LENGTH_MIN` characters.\n  - `def path(self, name: str) -> Path`: `folder / \"<name>.txt\"`, the name in lower case with each run of characters other than `a-z` and `0-9` written as one `-`.\n  - `def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`: writes three header lines, `Check: <name>`, `Command: <the arguments joined by spaces, or none>` and `Exit code: <code, or none>`, then an empty line and the output, all masked and without ANSI codes, and returns the path.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Test the slots of heavy work",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/slot/test_slot.py"
    ],
    "brief": "Write the tests of `HeavySlot`, which keeps at most two heavy gates running at once across every run of one repository, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test.\n\nSpecifications: [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (two tickets running the code checks with `heavy-slots` 2: both run, a third waits), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (non-functional notes).\n\nTests, in one class:\n- Two holders on one folder take a slot, the third `try_take` answers `False`; once one releases, it answers `True`.\n- `try_take` on a holder that already holds a slot answers `True` and takes no second one.\n- `take` waits, then holds a slot once another holder releases its own (release it from a task of the same event loop, with a short poll interval).\n- `release` without a slot does nothing, and can be called twice.\n- With `slots=1`, only one holder.\n- A slot held by a child process that is killed is free again (start the child with `sys.executable`, wait for its line `held`, kill it), which works on Windows, macOS and Linux.\n- The folder may not exist yet, and its path may hold spaces.\n\nInterface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.core.file.lock.lock.FileLock(path: Path, logger=None)`: property `held -> bool`, `try_acquire() -> bool` (creates the folders and the file), `release() -> None`. The system releases it when its holder dies.\n\nModule `hscaffold.module.ticket.done.check.slot.slot`:\n- `class HeavySlot`:\n  - `SLOTS_DEFAULT: ClassVar[int] = 2`, `FILE_NAME: ClassVar[str] = \"heavy-{number}.lock\"` (numbers from 1).\n  - `def __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None`: `folder` holds one lock file per slot.\n  - `@property def held(self) -> bool`.\n  - `def try_take(self) -> bool`: takes the first free slot without waiting, `True` when this instance holds one.\n  - `def release(self) -> None`: gives the slot back, doing nothing when none is held.\n  - `async def take(self) -> None`: tries every `poll_interval_s`, with `asyncio.sleep`, until a slot is held.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/slot` and `uv run ruff format --check tests/module/ticket/done/check/slot` pass, and `uv run pytest tests/module/ticket/done/check/slot -n 2` fails only because the module of the interface does not exist yet.",
    "interface": "Existing, to use as it is: `hscaffold.core.file.lock.lock.FileLock(path: Path, logger=None)`: property `held -> bool`, `try_acquire() -> bool` (creates the folders and the file), `release() -> None`. The system releases it when its holder dies.\n\nModule `hscaffold.module.ticket.done.check.slot.slot`:\n- `class HeavySlot`:\n  - `SLOTS_DEFAULT: ClassVar[int] = 2`, `FILE_NAME: ClassVar[str] = \"heavy-{number}.lock\"` (numbers from 1).\n  - `def __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None`: `folder` holds one lock file per slot.\n  - `@property def held(self) -> bool`.\n  - `def try_take(self) -> bool`: takes the first free slot without waiting, `True` when this instance holds one.\n  - `def release(self) -> None`: gives the slot back, doing nothing when none is held.\n  - `async def take(self) -> None`: tries every `poll_interval_s`, with `asyncio.sleep`, until a slot is held.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Test the gate that runs the checks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/gate/helpers.py",
      "tests/module/ticket/done/check/gate/test_gate.py",
      "tests/module/ticket/done/check/gate/factory/test_factory.py"
    ],
    "brief": "Write the tests of `DoneGate`, the one runnable that runs the checks of a done check as fixed commands, and of its factory, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test, and no `unittest.mock`.\n\nSpecifications: [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (criteria 1, 2, 3 and 5), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 3 and 4, error flow 2), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\nIn `helpers.py`, build a `DoneStep` whose command is `[sys.executable, \"-c\", <code>]`, so that the tests run the same on the three systems, in a tree whose path holds spaces.\n\nTests of the gate:\n- Exit code 0 gives `PASSED`, and 3 gives `FAILED` with `exit_code` 3; the evidence file holds the printed text and its name is in `verdict.evidence`.\n- The verdict follows the exit code only: a command that prints `error` and exits 0 passes, one that prints `all good` and exits 1 fails.\n- A step that prints `src/a.py:1:8: F401 unused` (the file exists in the tree) and exits 1 has a failure with that file and line.\n- The first step fails and the next ones still run, each with its own verdict, in order.\n- A missing program: `SETicketToolMissing` names every missing program, no command runs (no marker file is written) and no evidence is written.\n- A step whose folder is not in the tree is `NOT_APPLICABLE` with a reason, even when its program is missing.\n- A failed `install` step: the other steps of that pack are `NOT_APPLICABLE` with the reason naming the install, and another pack's steps still run.\n- A command past `timeout_s`: `FAILED`, no exit code, the reason gives the time, evidence written.\n- With a heavy step, the gate holds a slot while it runs and none after `execute`, even after a missing tool or a failure; with light steps only, it takes none.\n\nTest of the factory: `create()` gives a new `DoneGate` each time, with the given inputs.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.core.runnable.asynchronous.AsyncRunnable`: `async initialize()`, `async run()`, `async close()`, and `async execute()`, which calls the three and always closes. `hscaffold.core.runnable.factory.factory.RunnableFactory[...]` with `create()`.\n- `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path).create() -> FixedCommand`; `await command.execute()`, then `command.result: Optional[FixedCommandResult]` with `exit_code: int` and `output: str`; `SEFixedCommandUnstartable` of `hscaffold.engine.orchestrator.run.command.exception`.\n- `SETicketToolMissing(cause, action)` of `hscaffold.module.ticket.exception`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`; `CostClass` of `hscaffold.model.extension.pack.enums`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`: `name -> str` (`<pack>-<command.name>`), `heavy -> bool`, `location(tree: Path) -> Path`.\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.module.ticket.done.check.output.output.ToolOutput()`: `failures(output: str, folder: Path, tree: Path) -> List[DoneFailure]`.\n- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `path(name: str) -> Path`, `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.\n- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path, slots: int = 2, poll_interval_s: float = 2.0)`: `held -> bool`, `try_take() -> bool`, `release() -> None`, `async take() -> None`.\n\nModule `hscaffold.module.ticket.done.check.gate.gate`:\n- `class DoneGate(AsyncRunnable)`:\n  - `TIMEOUT_S: ClassVar[int] = 1800`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`; attribute `verdicts: List[DoneVerdict]`, empty until `run`.\n  - `async def initialize(self) -> None`: raises `SETicketToolMissing` naming every program `shutil.which` does not find among the steps whose `location(tree)` is a folder, then takes the slot when one of those steps is heavy.\n  - `async def run(self) -> None`: one verdict per step, in order, each verdict named `step.name` and its `evidence` the name of the evidence file. Raises `SETicketToolMissing` from `SEFixedCommandUnstartable`.\n  - `async def close(self) -> None`: releases the slot.\n\nModule `hscaffold.module.ticket.done.check.gate.factory.factory`:\n- `class DoneGateFactory(RunnableFactory[DoneGate])`: `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`, `def create(self) -> DoneGate`.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/gate` and `uv run ruff format --check tests/module/ticket/done/check/gate` pass, and `uv run pytest tests/module/ticket/done/check/gate -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Existing, to use as they are:\n- `hscaffold.core.runnable.asynchronous.AsyncRunnable`: `async initialize()`, `async run()`, `async close()`, and `async execute()`, which calls the three and always closes. `hscaffold.core.runnable.factory.factory.RunnableFactory[...]` with `create()`.\n- `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path).create() -> FixedCommand`; `await command.execute()`, then `command.result: Optional[FixedCommandResult]` with `exit_code: int` and `output: str`; `SEFixedCommandUnstartable` of `hscaffold.engine.orchestrator.run.command.exception`.\n- `SETicketToolMissing(cause, action)` of `hscaffold.module.ticket.exception`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`; `CostClass` of `hscaffold.model.extension.pack.enums`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`: `name -> str` (`<pack>-<command.name>`), `heavy -> bool`, `location(tree: Path) -> Path`.\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.module.ticket.done.check.output.output.ToolOutput()`: `failures(output: str, folder: Path, tree: Path) -> List[DoneFailure]`.\n- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `path(name: str) -> Path`, `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.\n- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path, slots: int = 2, poll_interval_s: float = 2.0)`: `held -> bool`, `try_take() -> bool`, `release() -> None`, `async take() -> None`.\n\nModule `hscaffold.module.ticket.done.check.gate.gate`:\n- `class DoneGate(AsyncRunnable)`:\n  - `TIMEOUT_S: ClassVar[int] = 1800`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`; attribute `verdicts: List[DoneVerdict]`, empty until `run`.\n  - `async def initialize(self) -> None`: raises `SETicketToolMissing` naming every program `shutil.which` does not find among the steps whose `location(tree)` is a folder, then takes the slot when one of those steps is heavy.\n  - `async def run(self) -> None`: one verdict per step, in order, each verdict named `step.name` and its `evidence` the name of the evidence file. Raises `SETicketToolMissing` from `SEFixedCommandUnstartable`.\n  - `async def close(self) -> None`: releases the slot.\n\nModule `hscaffold.module.ticket.done.check.gate.factory.factory`:\n- `class DoneGateFactory(RunnableFactory[DoneGate])`: `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`, `def create(self) -> DoneGate`.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Test the done check of a ticket with a stand-in pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/helpers.py",
      "tests/module/ticket/done/check/stand_in_pack.py",
      "tests/module/ticket/done/check/fixed_pack_set.py",
      "tests/module/ticket/done/check/test_check.py",
      "tests/module/ticket/done/check/test_refusal.py"
    ],
    "brief": "Write the tests of `DoneCheck`, the flow that builds the clean tree, runs the packs' checks and reports, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`, never an async test, and no `unittest.mock`.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).\n\nSupport files:\n- `stand_in_pack.py`: `StandInPack(LanguagePack)`, id `python`, extension `.py`, whose commands are `[sys.executable, \"-c\", <code>]`. It may subclass `FakeLanguagePack` of `tests.contract.language.pack.fake.pack`. Its `lint` prints `<path>:<line>:1: X001 planted error` and exits 1 for each `.py` file of the tree that holds the words `planted error`; its `typecheck` and `test` exit 0.\n- `fixed_pack_set.py`: `FixedPackSet(PackSet)`, whose `packs(config)` returns the packs it was given.\n- `helpers.py`: a repository made with `SampleRepository().create(tmp_path)` of `tests.core.git.sample_repository`, with a `harness.yaml` (tickets module on), `develop` pushed to a bare `origin`, the branch `feature/tickets`, and a ticket `T1.01` whose `PLAN.md` is written with `TicketPlanFile(folder).write(title, tasks)` from tasks of `a_task` of `tests.module.ticket.plan.helpers`.\n\n`test_check.py`, class `TestDoneCheck`:\n- A valid ticket: the report passes, with the verdict of the merge first, then `python-install`, `python-lint`, `python-typecheck`, `python-test`; one evidence file for each is in `docs/tickets/T1.01/tests-evidences/`.\n- A planted error in an own file: the report fails, and the failure of `python-lint` holds the file and line; the other checks still have their verdicts.\n- A planted error in another ticket's uncommitted file: the report passes.\n- A conflict with `develop`: only the merge verdict, failed, naming each conflicting file; no pack evidence is written.\n- No remote: the merge verdict is not applicable with its reason, and the checks ran.\n- A change to a page only: one not-applicable verdict named `python`, and the report passes.\n- `own_files` given: used instead of the plan's files.\n- `PROGRESS.md` gains one event per check.\n- The output printed through a `TerminalConsole` on a text stream names each check, its verdict, and `src/...:<line>` of a failure.\n- After a pass, a failure and a conflict, no tree is left and `git worktree list` shows only the main checkout; HEAD and `git diff --cached` did not move.\n\n`test_refusal.py`, class `TestDoneCheckRefusal`: a missing tool raises `SETicketToolMissing` naming it and leaves no tree; a bad ID, no plan, the tickets module off and no `harness.yaml` raise their errors.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.\n- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.\n\nModule `hscaffold.module.ticket.done.check.check`:\n- `class DoneCheck(TicketFlow)`:\n  - `EVIDENCE_FOLDER: ClassVar[str] = \"tests-evidences\"`, `MERGE_CHECK: ClassVar[str] = \"onto-the-development-branch\"`, `EVENT: ClassVar[str] = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\"`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.\n  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.\n  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.\n  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check` and `uv run ruff format --check tests/module/ticket/done/check` pass for these files, and `uv run pytest tests/module/ticket/done/check/test_check.py tests/module/ticket/done/check/test_refusal.py -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Existing, to use as they are:\n- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.\n- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.\n\nModule `hscaffold.module.ticket.done.check.check`:\n- `class DoneCheck(TicketFlow)`:\n  - `EVIDENCE_FOLDER: ClassVar[str] = \"tests-evidences\"`, `MERGE_CHECK: ClassVar[str] = \"onto-the-development-branch\"`, `EVENT: ClassVar[str] = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\"`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.\n  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.\n  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.\n  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Test the done check on real Python and TypeScript projects",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/done/check/project/helpers.py",
      "tests/module/ticket/done/check/project/test_python.py",
      "tests/module/ticket/done/check/project/test_typescript.py",
      ".github/workflows/README.md",
      ".github/workflows/ci.yml",
      "tests/README.md"
    ],
    "brief": "Write the tests that run the done check on a generated Python project and a generated TypeScript project, with the real tools of the shipped packs, before the code exists. Follow `AGENT.md`; run coroutines with `asyncio.run`.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (acceptance criteria 1, 2 and 7), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n\nFollow `tests/extension/pack/python/test_generated_project.py` and `tests/extension/pack/typescript/generated/project/` for how a project is generated. Use only the packs' public methods (`toolchain_skeleton`, `template_path`, `templates_folder`), since ticket T5.28 moves the templates; reuse `GeneratedProject` of `tests.extension.pack.typescript.generated.project.project` for TypeScript.\n\n`helpers.py` writes the project in a folder of `tmp_path` whose name holds a space, with a `harness.yaml` and a `.gitignore` (`.venv/`, `node_modules/`, caches), runs the pack's `format` command where it needs an installed project, commits it on `develop`, pushes it to a bare `origin`, switches to `feature/tickets`, and writes the plan of ticket `T1.01` with `TicketPlanFile` and `a_task` of `tests.module.ticket.plan.helpers`.\n\nFor each language:\n- An own source file with its test, valid for the pack's rules (for Python: the future import, typed signatures, docstrings): the report passes, and the evidence of `install`, `lint`, `typecheck` and `test` is in `tests-evidences/`.\n- A planted lint error in that file (an unused import for Python, an unused variable for TypeScript): the report fails, and a failure of `<language>-lint` has the file and the line of the error.\n\nPython: skip when `uv` is missing, but fail when the variable `CI` is set. TypeScript: skip unless `HSCAFFOLD_NODE_PROJECTS` is `1`, and then fail when `node` or `pnpm` is missing. Remove `VIRTUAL_ENV`, `PYTHONPATH`, `PYTHONHOME` and the `PYTEST_*` variables with `monkeypatch`, and give each test a `@pytest.mark.timeout`.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.\n- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.\n\nModule `hscaffold.module.ticket.done.check.check`:\n- `class DoneCheck(TicketFlow)`:\n  - `EVIDENCE_FOLDER: ClassVar[str] = \"tests-evidences\"`, `MERGE_CHECK: ClassVar[str] = \"onto-the-development-branch\"`, `EVENT: ClassVar[str] = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\"`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.\n  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.\n  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.\n  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.",
    "done_when": "`uv run ruff check tests/module/ticket/done/check/project` and `uv run ruff format --check tests/module/ticket/done/check/project` pass, and `uv run pytest tests/module/ticket/done/check/project -n 2` fails only because the modules of the interface do not exist yet.",
    "interface": "Existing, to use as they are:\n- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.\n- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.\n\nModule `hscaffold.module.ticket.done.check.check`:\n- `class DoneCheck(TicketFlow)`:\n  - `EVIDENCE_FOLDER: ClassVar[str] = \"tests-evidences\"`, `MERGE_CHECK: ClassVar[str] = \"onto-the-development-branch\"`, `EVENT: ClassVar[str] = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\"`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.\n  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.\n  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.\n  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Write the models of the done check's outcome",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/done/__init__.py",
      "src/hscaffold/model/module/ticket/done/enums.py",
      "src/hscaffold/model/module/ticket/done/failure/__init__.py",
      "src/hscaffold/model/module/ticket/done/failure/failure.py",
      "src/hscaffold/model/module/ticket/done/failure/exception/__init__.py",
      "src/hscaffold/model/module/ticket/done/failure/exception/done_failure_exceptions.py",
      "src/hscaffold/model/module/ticket/done/verdict/__init__.py",
      "src/hscaffold/model/module/ticket/done/verdict/verdict.py",
      "src/hscaffold/model/module/ticket/done/verdict/exception/__init__.py",
      "src/hscaffold/model/module/ticket/done/verdict/exception/done_verdict_exceptions.py",
      "src/hscaffold/model/module/ticket/done/report/__init__.py",
      "src/hscaffold/model/module/ticket/done/report/report.py",
      "src/hscaffold/model/module/ticket/done/report/exception/__init__.py",
      "src/hscaffold/model/module/ticket/done/report/exception/done_report_exceptions.py"
    ],
    "brief": "Write the enum and the three frozen Pydantic models that hold the outcome of a done check, as the interface pins them, so that the tests of `tests/model/module/ticket/done/` pass.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (the verdict of each check, the file and line of a failure, not applicable with its reason), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (the verdict is the exit code: the model refuses any other pair), [repository layout](docs/specs/03-technical/repository-layout.md).\n\nFollow `AGENT.md`, its Harness-Scaffold section first: a `Field(description=...)` and a `mode=\"before\"` validator with its own exception for every field, no `@classmethod`, models import only `hscaffold.model` and `hscaffold.core.exception` and never log, `Optional` and `List` from `typing`, every docstring complete. Models of the same shape to copy: `src/hscaffold/model/module/ticket/plan/answer/answer.py` and `src/hscaffold/model/engine/orchestrator/run/command/result/result.py`. The `__init__.py` of a plain package is empty, and that of `exception/` re-exports every exception in a sorted `__all__`. Change no test.\n\nInterface (the tests and the code meet on it): Every model is a frozen `pydantic.BaseModel` with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. Every exception is built as `Exception(cause, action)`, as `SEInvalidModelException` of `hscaffold.core.exception` is.\n\nModule `hscaffold.model.module.ticket.done.enums`:\n- `@unique class DoneStatus(StrEnum)`: `FAILED = \"failed\"`, `NOT_APPLICABLE = \"not-applicable\"`, `PASSED = \"passed\"`.\n\nModule `hscaffold.model.module.ticket.done.failure.failure`:\n- `class DoneFailure(BaseModel)`: `LINE_MIN: ClassVar[int] = 1`; `file: Optional[str] = None` (a relative POSIX path, judged by `RelativePath().is_relative(value)` of `hscaffold.model.extension.pack.relative.path.path`); `line: Optional[int] = None` (an integer of at least 1, never a bool); `message: str` (required, stripped, not empty).\n- A `@model_validator(mode=\"after\")` refuses a `line` with no `file`.\n- Package `hscaffold.model.module.ticket.done.failure.exception` (file `done_failure_exceptions.py`): `SEInvalidDoneFailureException(SEInvalidModelException)`, and its subclasses `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile`.\n\nModule `hscaffold.model.module.ticket.done.verdict.verdict`:\n- `class DoneVerdict(BaseModel)`: `name: str` (required, stripped, not empty); `status: DoneStatus` (required, a member or its exact value); `exit_code: Optional[int] = None` (never a bool); `evidence: Optional[str] = None` (the name of the evidence file in `tests-evidences/`, stripped, not empty when given); `reason: str = \"\"` (stripped); `failures: List[DoneFailure] = []` (each item a `DoneFailure` or a mapping that becomes one).\n- `@model_validator(mode=\"after\")`: with an `exit_code`, the status is `PASSED` when it is 0 and `FAILED` otherwise, else `SEDoneVerdictStatusMismatch`; a `NOT_APPLICABLE` verdict with an empty `reason` raises `SEDoneVerdictReasonMissing`. The status mismatch is checked first.\n- Package `hscaffold.model.module.ticket.done.verdict.exception` (file `done_verdict_exceptions.py`): `SEInvalidDoneVerdictException(SEInvalidModelException)`, and its subclasses `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch`.\n\nModule `hscaffold.model.module.ticket.done.report.report`:\n- `class DoneReport(BaseModel)`: `ticket: str` (required, stripped, not empty); `base: Optional[str] = None` (the reference merged onto, such as `origin/develop`, stripped, not empty when given); `changed: List[str] = []` (the changed relative POSIX paths, non-empty strings); `verdicts: List[DoneVerdict]` (required, not empty, each item a `DoneVerdict` or a mapping that becomes one).\n- `@property def passed(self) -> bool`: no verdict is `FAILED`.\n- `@property def failed(self) -> List[DoneVerdict]`: the `FAILED` verdicts, in order.\n- Package `hscaffold.model.module.ticket.done.report.exception` (file `done_report_exceptions.py`): `SEInvalidDoneReportException(SEInvalidModelException)`, and its subclasses `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`.",
    "done_when": "`uv run pytest tests/model/module/ticket/done/test_enums.py tests/model/module/ticket/done/failure tests/model/module/ticket/done/verdict tests/model/module/ticket/done/report -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Every model is a frozen `pydantic.BaseModel` with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`. Every exception is built as `Exception(cause, action)`, as `SEInvalidModelException` of `hscaffold.core.exception` is.\n\nModule `hscaffold.model.module.ticket.done.enums`:\n- `@unique class DoneStatus(StrEnum)`: `FAILED = \"failed\"`, `NOT_APPLICABLE = \"not-applicable\"`, `PASSED = \"passed\"`.\n\nModule `hscaffold.model.module.ticket.done.failure.failure`:\n- `class DoneFailure(BaseModel)`: `LINE_MIN: ClassVar[int] = 1`; `file: Optional[str] = None` (a relative POSIX path, judged by `RelativePath().is_relative(value)` of `hscaffold.model.extension.pack.relative.path.path`); `line: Optional[int] = None` (an integer of at least 1, never a bool); `message: str` (required, stripped, not empty).\n- A `@model_validator(mode=\"after\")` refuses a `line` with no `file`.\n- Package `hscaffold.model.module.ticket.done.failure.exception` (file `done_failure_exceptions.py`): `SEInvalidDoneFailureException(SEInvalidModelException)`, and its subclasses `SEDoneFailureInvalidFile`, `SEDoneFailureInvalidLine`, `SEDoneFailureInvalidMessage`, `SEDoneFailureLineWithoutFile`.\n\nModule `hscaffold.model.module.ticket.done.verdict.verdict`:\n- `class DoneVerdict(BaseModel)`: `name: str` (required, stripped, not empty); `status: DoneStatus` (required, a member or its exact value); `exit_code: Optional[int] = None` (never a bool); `evidence: Optional[str] = None` (the name of the evidence file in `tests-evidences/`, stripped, not empty when given); `reason: str = \"\"` (stripped); `failures: List[DoneFailure] = []` (each item a `DoneFailure` or a mapping that becomes one).\n- `@model_validator(mode=\"after\")`: with an `exit_code`, the status is `PASSED` when it is 0 and `FAILED` otherwise, else `SEDoneVerdictStatusMismatch`; a `NOT_APPLICABLE` verdict with an empty `reason` raises `SEDoneVerdictReasonMissing`. The status mismatch is checked first.\n- Package `hscaffold.model.module.ticket.done.verdict.exception` (file `done_verdict_exceptions.py`): `SEInvalidDoneVerdictException(SEInvalidModelException)`, and its subclasses `SEDoneVerdictInvalidEvidence`, `SEDoneVerdictInvalidExitCode`, `SEDoneVerdictInvalidFailures`, `SEDoneVerdictInvalidName`, `SEDoneVerdictInvalidReason`, `SEDoneVerdictInvalidStatus`, `SEDoneVerdictReasonMissing`, `SEDoneVerdictStatusMismatch`.\n\nModule `hscaffold.model.module.ticket.done.report.report`:\n- `class DoneReport(BaseModel)`: `ticket: str` (required, stripped, not empty); `base: Optional[str] = None` (the reference merged onto, such as `origin/develop`, stripped, not empty when given); `changed: List[str] = []` (the changed relative POSIX paths, non-empty strings); `verdicts: List[DoneVerdict]` (required, not empty, each item a `DoneVerdict` or a mapping that becomes one).\n- `@property def passed(self) -> bool`: no verdict is `FAILED`.\n- `@property def failed(self) -> List[DoneVerdict]`: the `FAILED` verdicts, in order.\n- Package `hscaffold.model.module.ticket.done.report.exception` (file `done_report_exceptions.py`): `SEInvalidDoneReportException(SEInvalidModelException)`, and its subclasses `SEDoneReportInvalidBase`, `SEDoneReportInvalidChanged`, `SEDoneReportInvalidTicket`, `SEDoneReportInvalidVerdicts`.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "Write the model of one step of the done check",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/done/step/__init__.py",
      "src/hscaffold/model/module/ticket/done/step/step.py",
      "src/hscaffold/model/module/ticket/done/step/exception/__init__.py",
      "src/hscaffold/model/module/ticket/done/step/exception/done_step_exceptions.py"
    ],
    "brief": "Write `DoneStep`, the frozen model of one command the done check runs for one language pack, as the interface pins it, so that `tests/model/module/ticket/done/step/` passes.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) (`ToolchainCommand`), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (heavy and light).\n\nFollow `AGENT.md`, its Harness-Scaffold section first: a description and a `mode=\"before\"` validator with its own exception for every field, no `@classmethod`, no logging, complete docstrings. Copy the shape of `src/hscaffold/model/module/ticket/plan/answer/answer.py`, which also validates a nested model and names a refused one. `src/hscaffold/model/module/ticket/done/__init__.py` belongs to another task: do not create it. Change no test.\n\nInterface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)`, frozen; `hscaffold.model.extension.pack.enums.CostClass` with `HEAVY` and `LIGHT`; `hscaffold.model.extension.pack.relative.path.path.RelativePath().is_relative(text, allow_root=True) -> bool`.\n\nModule `hscaffold.model.module.ticket.done.step.step`:\n- `class DoneStep(BaseModel)`, with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- Fields: `pack: str` (required, the id of the language pack, stripped, not empty); `command: ToolchainCommand` (required, a `ToolchainCommand` or a mapping that becomes one); `folder: str = \".\"` (the folder the pack owns in the tree, a relative POSIX path, `None` gives `.`).\n- `@property def name(self) -> str`: `<pack>-<command.name>`, followed by `-` and the command's working folder with each `/` written `-` when that folder is not `.`.\n- `@property def heavy(self) -> bool`: the cost class of the command is `CostClass.HEAVY`.\n- `def location(self, tree: Path) -> Path`: `tree / folder / command.working_folder`.\n\nPackage `hscaffold.model.module.ticket.done.step.exception` (file `done_step_exceptions.py`): `SEInvalidDoneStepException(SEInvalidModelException)`, and its subclasses `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack`, each built as `Exception(cause, action)`.",
    "done_when": "`uv run pytest tests/model/module/ticket/done/step -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Existing, to use as it is: `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name: str, arguments: List[str], working_folder: str = \".\", cost_class: CostClass = CostClass.LIGHT)`, frozen; `hscaffold.model.extension.pack.enums.CostClass` with `HEAVY` and `LIGHT`; `hscaffold.model.extension.pack.relative.path.path.RelativePath().is_relative(text, allow_root=True) -> bool`.\n\nModule `hscaffold.model.module.ticket.done.step.step`:\n- `class DoneStep(BaseModel)`, with `ConfigDict(extra=\"forbid\", frozen=True, validate_default=True, alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True)`.\n- Fields: `pack: str` (required, the id of the language pack, stripped, not empty); `command: ToolchainCommand` (required, a `ToolchainCommand` or a mapping that becomes one); `folder: str = \".\"` (the folder the pack owns in the tree, a relative POSIX path, `None` gives `.`).\n- `@property def name(self) -> str`: `<pack>-<command.name>`, followed by `-` and the command's working folder with each `/` written `-` when that folder is not `.`.\n- `@property def heavy(self) -> bool`: the cost class of the command is `CostClass.HEAVY`.\n- `def location(self, tree: Path) -> Path`: `tree / folder / command.working_folder`.\n\nPackage `hscaffold.model.module.ticket.done.step.exception` (file `done_step_exceptions.py`): `SEInvalidDoneStepException(SEInvalidModelException)`, and its subclasses `SEDoneStepInvalidCommand`, `SEDoneStepInvalidFolder`, `SEDoneStepInvalidPack`, each built as `Exception(cause, action)`.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Build the clean tree of the ticket's own changes",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/__init__.py",
      "src/hscaffold/module/ticket/done/check/__init__.py",
      "src/hscaffold/module/ticket/done/check/tree/__init__.py",
      "src/hscaffold/module/ticket/done/check/tree/tree.py"
    ],
    "brief": "Write `DoneTree` as the interface pins it, so that `tests/module/ticket/done/check/tree/` passes. The three `__init__.py` are empty.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 1 and 6, alternative flows 1 and 2, error flow 5), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md) (only the ticket's own files).\n\nHow `build` works, every Git call through `GitProcess`:\n1. Reset the attributes and remove a tree left by a killed run.\n2. With a remote `origin`, fetch `+refs/heads/<branch>:refs/remotes/origin/<branch>`. When the fetch fails but the reference exists, go on with it, log a `WARNING` and say it in `reason`. With no remote, no reference or no merge base, `base` stays `None` and `reason` says why.\n3. Add a worktree, detached, at the merge base of `HEAD` and the reference, or at `HEAD` when there is no base.\n4. Copy the own files from the checkout: list them with `git --literal-pathspecs ls-files --cached --others --exclude-standard -z -- <own files>`, copy those that exist with `shutil.copy2` and `follow_symlinks=False`, and delete from the tree those the starting commit holds (`git --literal-pathspecs ls-tree -r -z --name-only`) and the checkout no longer has.\n5. `git add -A` in the tree, then read `changed` from `git diff --cached --no-renames --name-only -z`.\n6. With a base, write the patch (`git diff --cached --binary --full-index --no-renames --no-color --no-ext-diff --src-prefix=a/ --dst-prefix=b/`) to a file beside the tree, check out the reference with `--force --detach`, and apply it with `git apply --3way --binary`. Nothing to apply when the patch is empty. Delete the patch file whatever happens.\n7. When it does not apply, `conflicts` is what `git diff --name-only --diff-filter=U -z` lists, else the changed files that the `error:` lines of stderr name, else every changed file.\n\n**Never commit, and never move the HEAD or the index of the main checkout.** `remove` uses `WorktreeFolder.remove` with a `Worktree` built from the starting commit and its tree, then removes the folder of the worktrees when it is empty, an `OSError` there being logged and ignored. Never call `remove_all`: it would remove the worktrees of the ticket's workers.\n\nFollow `AGENT.md`, its Harness-Scaffold section first, and the style of `src/hscaffold/engine/orchestrator/worktree/worktree.py`. Keep Windows working (paths with spaces, read-only files). Change no test.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder(checkout: Path, ticket: str, logger=None)`: property `path -> Path`, `worktree_path(task: str) -> Path`, `async remove(worktree: Worktree) -> None` (does nothing more when it is already gone).\n- `hscaffold.model.engine.orchestrator.worktree.worktree.Worktree(ticket: str, task: str, path: Path, start_commit: str, base_tree: str)`.\n- `hscaffold.core.git.process.process.GitProcess()`: `async call(arguments: List[str], cwd: Path) -> str`, `async call_bytes(arguments, cwd) -> bytes`, `async probe(arguments, cwd) -> Tuple[int, str]` (exit code and stderr); the first two raise `SEGitError` of `hscaffold.core.git.exception`.\n\nModule `hscaffold.module.ticket.done.check.tree.tree`:\n- `class DoneTree`:\n  - `TASK: ClassVar[str] = \"done-check\"`, `REMOTE: ClassVar[str] = \"origin\"`.\n  - `def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger] = None) -> None` (`branch` is the development branch, such as `develop`).\n  - Attributes: `base: Optional[str]` (`origin/<branch>` once merged onto, else `None`), `reason: str` (why the merge check does not apply, or a remark such as a failed fetch, else empty), `conflicts: List[str]` (sorted relative POSIX paths), `changed: List[str]` (sorted relative POSIX paths the ticket changes). All are empty before `build`.\n  - `@property def path(self) -> Path`: `WorktreeFolder(checkout, ticket).worktree_path(TASK)`.\n  - `async def build(self, own_files: Sequence[str]) -> None`: builds the tree from the own files, relative POSIX paths of files or of folders. Raises `SEGitError` when Git fails, after the partial tree is removed. A conflict raises nothing.\n  - `async def remove(self) -> None`: removes the tree, doing nothing when there is none.",
    "done_when": "`uv run pytest tests/module/ticket/done/check/tree -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Existing, to use as they are:\n- `hscaffold.engine.orchestrator.worktree.worktree.WorktreeFolder(checkout: Path, ticket: str, logger=None)`: property `path -> Path`, `worktree_path(task: str) -> Path`, `async remove(worktree: Worktree) -> None` (does nothing more when it is already gone).\n- `hscaffold.model.engine.orchestrator.worktree.worktree.Worktree(ticket: str, task: str, path: Path, start_commit: str, base_tree: str)`.\n- `hscaffold.core.git.process.process.GitProcess()`: `async call(arguments: List[str], cwd: Path) -> str`, `async call_bytes(arguments, cwd) -> bytes`, `async probe(arguments, cwd) -> Tuple[int, str]` (exit code and stderr); the first two raise `SEGitError` of `hscaffold.core.git.exception`.\n\nModule `hscaffold.module.ticket.done.check.tree.tree`:\n- `class DoneTree`:\n  - `TASK: ClassVar[str] = \"done-check\"`, `REMOTE: ClassVar[str] = \"origin\"`.\n  - `def __init__(self, checkout: Path, ticket: str, branch: str, logger: Optional[Logger] = None) -> None` (`branch` is the development branch, such as `develop`).\n  - Attributes: `base: Optional[str]` (`origin/<branch>` once merged onto, else `None`), `reason: str` (why the merge check does not apply, or a remark such as a failed fetch, else empty), `conflicts: List[str]` (sorted relative POSIX paths), `changed: List[str]` (sorted relative POSIX paths the ticket changes). All are empty before `build`.\n  - `@property def path(self) -> Path`: `WorktreeFolder(checkout, ticket).worktree_path(TASK)`.\n  - `async def build(self, own_files: Sequence[str]) -> None`: builds the tree from the own files, relative POSIX paths of files or of folders. Raises `SEGitError` when Git fails, after the partial tree is removed. A conflict raises nothing.\n  - `async def remove(self) -> None`: removes the tree, doing nothing when there is none.",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Keep each check's output as evidence",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/evidence/__init__.py",
      "src/hscaffold/module/ticket/done/check/evidence/evidence.py"
    ],
    "brief": "Write `EvidenceFile` as the interface pins it, so that `tests/module/ticket/done/check/evidence/` passes.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (\"Files written\" and the non-functional notes: plain text, no secret), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (criteria 1 and 6).\n\nThe engine's own token variables are named `HSCAFFOLD_<NAME>_TOKEN`, so `SECRET_SUFFIXES` covers them. Write through `TextFile`. **Never log a secret, a variable's value or the output**, only paths and counts. Never read the keyring here: it could ask the person for a password.\n\nFollow `AGENT.md`, its Harness-Scaffold section first. Change no test.\n\nInterface (the tests and the code meet on it): Existing, to use as they are: `hscaffold.core.terminal.log.mask.SecretMask()` with `register(secret: str) -> None` and `mask(text: str) -> str` (writes `***`); `hscaffold.core.file.text.text.TextFile()` with `write(path: Path, text: str) -> None` (creates the folders, raises `SETextFileUnwritable`).\n\nModule `hscaffold.module.ticket.done.check.evidence.evidence`:\n- `class EvidenceFile`:\n  - `SUFFIX: ClassVar[str] = \".txt\"`, `SECRET_SUFFIXES: ClassVar[Tuple[str, ...]] = (\"_TOKEN\", \"_SECRET\", \"_PASSWORD\", \"_API_KEY\")`, `SECRET_LENGTH_MIN: ClassVar[int] = 8`.\n  - `def __init__(self, folder: Path, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None`: `folder` is the `tests-evidences` folder of the ticket. The mask, a new one when `None`, also receives the value of each environment variable whose name ends with one of `SECRET_SUFFIXES` and whose value has at least `SECRET_LENGTH_MIN` characters.\n  - `def path(self, name: str) -> Path`: `folder / \"<name>.txt\"`, the name in lower case with each run of characters other than `a-z` and `0-9` written as one `-`.\n  - `def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`: writes three header lines, `Check: <name>`, `Command: <the arguments joined by spaces, or none>` and `Exit code: <code, or none>`, then an empty line and the output, all masked and without ANSI codes, and returns the path.",
    "done_when": "`uv run pytest tests/module/ticket/done/check/evidence -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Existing, to use as they are: `hscaffold.core.terminal.log.mask.SecretMask()` with `register(secret: str) -> None` and `mask(text: str) -> str` (writes `***`); `hscaffold.core.file.text.text.TextFile()` with `write(path: Path, text: str) -> None` (creates the folders, raises `SETextFileUnwritable`).\n\nModule `hscaffold.module.ticket.done.check.evidence.evidence`:\n- `class EvidenceFile`:\n  - `SUFFIX: ClassVar[str] = \".txt\"`, `SECRET_SUFFIXES: ClassVar[Tuple[str, ...]] = (\"_TOKEN\", \"_SECRET\", \"_PASSWORD\", \"_API_KEY\")`, `SECRET_LENGTH_MIN: ClassVar[int] = 8`.\n  - `def __init__(self, folder: Path, mask: Optional[SecretMask] = None, logger: Optional[Logger] = None) -> None`: `folder` is the `tests-evidences` folder of the ticket. The mask, a new one when `None`, also receives the value of each environment variable whose name ends with one of `SECRET_SUFFIXES` and whose value has at least `SECRET_LENGTH_MIN` characters.\n  - `def path(self, name: str) -> Path`: `folder / \"<name>.txt\"`, the name in lower case with each run of characters other than `a-z` and `0-9` written as one `-`.\n  - `def write(self, name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`: writes three header lines, `Check: <name>`, `Command: <the arguments joined by spaces, or none>` and `Exit code: <code, or none>`, then an empty line and the output, all masked and without ANSI codes, and returns the path.",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "Limit the heavy gates that run at once",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/slot/__init__.py",
      "src/hscaffold/module/ticket/done/check/slot/slot.py"
    ],
    "brief": "Write `HeavySlot` as the interface pins it, so that `tests/module/ticket/done/check/slot/` passes.\n\nSpecifications: [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md) (two tickets running the code checks both run, a third waits), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (non-functional notes: `orchestrator.heavy-slots`, default 2, Proposed).\n\nOne `FileLock` per slot, so that the system frees a slot when its holder dies. `take` never blocks the event loop: it waits with `asyncio.sleep` between two tries, and logs at `INFO` once when it starts to wait and once when it holds a slot. Do not add the `heavy-slots` key to the configuration: it is Proposed and `harness.yaml` has no such key yet, so the default is the constant of the interface.\n\nFollow `AGENT.md`, its Harness-Scaffold section first. Change no test.\n\nInterface (the tests and the code meet on it): Existing, to use as it is: `hscaffold.core.file.lock.lock.FileLock(path: Path, logger=None)`: property `held -> bool`, `try_acquire() -> bool` (creates the folders and the file), `release() -> None`. The system releases it when its holder dies.\n\nModule `hscaffold.module.ticket.done.check.slot.slot`:\n- `class HeavySlot`:\n  - `SLOTS_DEFAULT: ClassVar[int] = 2`, `FILE_NAME: ClassVar[str] = \"heavy-{number}.lock\"` (numbers from 1).\n  - `def __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None`: `folder` holds one lock file per slot.\n  - `@property def held(self) -> bool`.\n  - `def try_take(self) -> bool`: takes the first free slot without waiting, `True` when this instance holds one.\n  - `def release(self) -> None`: gives the slot back, doing nothing when none is held.\n  - `async def take(self) -> None`: tries every `poll_interval_s`, with `asyncio.sleep`, until a slot is held.",
    "done_when": "`uv run pytest tests/module/ticket/done/check/slot -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Existing, to use as it is: `hscaffold.core.file.lock.lock.FileLock(path: Path, logger=None)`: property `held -> bool`, `try_acquire() -> bool` (creates the folders and the file), `release() -> None`. The system releases it when its holder dies.\n\nModule `hscaffold.module.ticket.done.check.slot.slot`:\n- `class HeavySlot`:\n  - `SLOTS_DEFAULT: ClassVar[int] = 2`, `FILE_NAME: ClassVar[str] = \"heavy-{number}.lock\"` (numbers from 1).\n  - `def __init__(self, folder: Path, slots: int = 2, poll_interval_s: float = 2.0, logger: Optional[Logger] = None) -> None`: `folder` holds one lock file per slot.\n  - `@property def held(self) -> bool`.\n  - `def try_take(self) -> bool`: takes the first free slot without waiting, `True` when this instance holds one.\n  - `def release(self) -> None`: gives the slot back, doing nothing when none is held.\n  - `async def take(self) -> None`: tries every `poll_interval_s`, with `asyncio.sleep`, until a slot is held.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Select the checks of each language pack",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/selection/__init__.py",
      "src/hscaffold/module/ticket/done/check/selection/selection.py"
    ],
    "brief": "Write `DoneSelection` as the interface pins it, so that `tests/module/ticket/done/check/selection/` passes.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow step 2), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n\nRule 4 of the interface exists because `PythonPack.checks` returns nothing yet and its file is held by ticket T5.28: without it, a Python ticket would pass with no check run. Write that reason in the class's `Notes:`, and say that it adds nothing once a pack declares its own checks. Rule 6 exists because the clean tree has no installed dependencies. `select` runs nothing and names no language: a new pack needs no change here.\n\nFollow `AGENT.md`, its Harness-Scaffold section first. Change no pack (`src/hscaffold/extension/pack/`) and no test; if a test needs one, report it in `blocked_by`.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry: Optional[Registry] = None, logger=None)`: `packs(config: HarnessConfig) -> List[LanguagePack]`, `toolchain(config, pack) -> str`, `folders(config, pack) -> List[str]` (`[\".\"]` for a single language, else the id of the pack).\n- `hscaffold.extension.pack.pack.LanguagePack`: `describe() -> PackDescription` (`id: str`, `extensions: List[str]`, `toolchains: List[str]`, the default first), `commands(toolchain: str) -> List[ToolchainCommand]`, `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`.\n\nBuilt by another task of this ticket: `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`, frozen, with the properties `name -> str` (`<pack>-<command.name>`, then `-<working folder>` when it is not `.`) and `heavy -> bool`, and `location(tree: Path) -> Path`.\n\nModule `hscaffold.module.ticket.done.check.selection.selection`:\n- `class DoneSelection`:\n  - `CHECK_NAMES: ClassVar[Tuple[str, ...]] = (\"lint\", \"typecheck\", \"test\")`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None` (a new `PackSet()` when `None`).\n  - `def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`: one key per language pack, in the order of `harness.yaml`, its value empty when no changed path calls for a check of the pack.\n\nRules of `select`, per pack: (1) its folder is the first of `PackSet.folders` when that folder exists in `tree`, else `.`; (2) it receives the changed paths below its folder, relative to it; (3) its checks are `pack.checks(paths)`; (4) when that is empty and a path ends with one of `describe().extensions`, its checks are the commands of its toolchain named in `CHECK_NAMES`; (5) when the toolchain is not the first one described, a declared check is replaced by the toolchain's command of the same name, when there is one; (6) when it has a check, the toolchain's `install` command comes first.",
    "done_when": "`uv run pytest tests/module/ticket/done/check/selection -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Existing, to use as they are:\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry: Optional[Registry] = None, logger=None)`: `packs(config: HarnessConfig) -> List[LanguagePack]`, `toolchain(config, pack) -> str`, `folders(config, pack) -> List[str]` (`[\".\"]` for a single language, else the id of the pack).\n- `hscaffold.extension.pack.pack.LanguagePack`: `describe() -> PackDescription` (`id: str`, `extensions: List[str]`, `toolchains: List[str]`, the default first), `commands(toolchain: str) -> List[ToolchainCommand]`, `checks(changed_paths: Sequence[str]) -> List[ToolchainCommand]`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`.\n\nBuilt by another task of this ticket: `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`, frozen, with the properties `name -> str` (`<pack>-<command.name>`, then `-<working folder>` when it is not `.`) and `heavy -> bool`, and `location(tree: Path) -> Path`.\n\nModule `hscaffold.module.ticket.done.check.selection.selection`:\n- `class DoneSelection`:\n  - `CHECK_NAMES: ClassVar[Tuple[str, ...]] = (\"lint\", \"typecheck\", \"test\")`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None` (a new `PackSet()` when `None`).\n  - `def select(self, config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`: one key per language pack, in the order of `harness.yaml`, its value empty when no changed path calls for a check of the pack.\n\nRules of `select`, per pack: (1) its folder is the first of `PackSet.folders` when that folder exists in `tree`, else `.`; (2) it receives the changed paths below its folder, relative to it; (3) its checks are `pack.checks(paths)`; (4) when that is empty and a path ends with one of `describe().extensions`, its checks are the commands of its toolchain named in `CHECK_NAMES`; (5) when the toolchain is not the first one described, a declared check is replaced by the toolchain's command of the same name, when there is one; (6) when it has a check, the toolchain's `install` command comes first.",
    "wave": 3
  },
  {
    "id": "K15",
    "title": "Read the failures a tool reports",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/output/__init__.py",
      "src/hscaffold/module/ticket/done/check/output/output.py"
    ],
    "brief": "Write `ToolOutput` as the interface pins it, so that `tests/module/ticket/done/check/output/` passes.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (error flow 1: the failure names the file the tool reports it in), [REQ-T02-02](docs/specs/03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](docs/specs/03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md).\n\nRead the forms tools share, never a tool's name: `path:line[:column]` with a message after it or on the line before (` --> path:line:column` takes the line before), `path(line,column): message`, a line holding only a path followed by indented `line:column  message` lines, and `FAILED path::test - message` or `FAIL  path > test`, which have no line. Remove the ANSI codes first. A location counts only when its file exists in the tree, outside `SKIPPED_FOLDERS`: resolve both paths, since the temporary folder of macOS is a link, and accept a Windows drive and backslashes. One failure per file and line, in output order, at most `FAILURES_MAX`. **The result never decides a verdict**: it only explains a failed exit code. Never log the output.\n\nFollow `AGENT.md`, its Harness-Scaffold section first. Change no test.\n\nInterface (the tests and the code meet on it): Built by another task of this ticket: `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`, frozen; `file` is a relative POSIX path, `line` is at least 1 and needs a `file`, `message` is not empty.\n\nModule `hscaffold.module.ticket.done.check.output.output`:\n- `class ToolOutput`:\n  - `FAILURES_MAX: ClassVar[int] = 10`, `NOTHING_PRINTED: ClassVar[str] = \"The command failed and printed nothing.\"`, `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \".venv\", \"site-packages\"})`. The patterns of the forms are `ClassVar[Pattern[str]]` attributes.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]`: the first failures of the output of a command that ran in `folder`, a folder of `tree`. The list is never empty. Each file is relative to `tree`, with `/`.",
    "done_when": "`uv run pytest tests/module/ticket/done/check/output -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Built by another task of this ticket: `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`, frozen; `file` is a relative POSIX path, `line` is at least 1 and needs a `file`, `message` is not empty.\n\nModule `hscaffold.module.ticket.done.check.output.output`:\n- `class ToolOutput`:\n  - `FAILURES_MAX: ClassVar[int] = 10`, `NOTHING_PRINTED: ClassVar[str] = \"The command failed and printed nothing.\"`, `SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({\"node_modules\", \".venv\", \"site-packages\"})`. The patterns of the forms are `ClassVar[Pattern[str]]` attributes.\n  - `def __init__(self, logger: Optional[Logger] = None) -> None`.\n  - `def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]`: the first failures of the output of a command that ran in `folder`, a folder of `tree`. The list is never empty. Each file is relative to `tree`, with `/`.",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Update the README of the ticket models",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/.graphify/"
    ],
    "brief": "Add the four models of the done check to the README of the ticket models, in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/module/ticket`.\n\nDescribe, from the code of `src/hscaffold/model/module/ticket/done/`: `DoneStatus`, `DoneStep` (one command of one language pack), `DoneFailure` (file, line, message), `DoneVerdict` (why its status and its exit code can never disagree, and why a not-applicable verdict needs its reason) and `DoneReport` (`passed` and `failed`). Update the folder table, the specifications table, the fields and exceptions tables, the Mermaid diagram, the most connected nodes and the structure tree. Say nothing the code and the specifications do not say.\n\nSpecifications to link: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "Run the checks as fixed commands in one gate",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K11",
      "K12",
      "K15",
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/gate/__init__.py",
      "src/hscaffold/module/ticket/done/check/gate/gate.py",
      "src/hscaffold/module/ticket/done/check/gate/factory/__init__.py",
      "src/hscaffold/module/ticket/done/check/gate/factory/factory.py"
    ],
    "brief": "Write `DoneGate` and `DoneGateFactory` as the interface pins them, so that `tests/module/ticket/done/check/gate/` passes.\n\nSpecifications: [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md) (criteria 1, 2, 3 and 5), [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md) (main flow steps 3 and 4, error flow 2), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md).\n\n`run`, step by step, one after the other:\n- The folder of the step is not in the tree: `NOT_APPLICABLE`, with the reason, and nothing runs.\n- The `install` step of the same pack failed: `NOT_APPLICABLE`, with a reason that names it.\n- Otherwise, one `FixedCommand` from `FixedCommandFactory`, under `asyncio.wait_for(command.execute(), timeout_s)`, as `src/hscaffold/module/rule/hook/check/check.py` does. Its exit code is the verdict: 0 is `PASSED`, any other `FAILED`, with the failures read by `ToolOutput`. A failure does not stop the next steps.\n- Past the timeout: `FAILED`, no exit code, the reason with the seconds, and an evidence file that says so.\n- Each step that ran writes its evidence.\n\nNo agent is called anywhere. `close` is safe after a failed `initialize`. The action of `SETicketToolMissing` says to install the named tools and run the check again. Never log an output.\n\nFollow `AGENT.md`, its Harness-Scaffold section first; the factory follows `src/hscaffold/engine/orchestrator/run/command/factory/factory.py`. Change no test, and not `src/hscaffold/module/ticket/exception/`: the exception exists.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.core.runnable.asynchronous.AsyncRunnable`: `async initialize()`, `async run()`, `async close()`, and `async execute()`, which calls the three and always closes. `hscaffold.core.runnable.factory.factory.RunnableFactory[...]` with `create()`.\n- `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path).create() -> FixedCommand`; `await command.execute()`, then `command.result: Optional[FixedCommandResult]` with `exit_code: int` and `output: str`; `SEFixedCommandUnstartable` of `hscaffold.engine.orchestrator.run.command.exception`.\n- `SETicketToolMissing(cause, action)` of `hscaffold.module.ticket.exception`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`; `CostClass` of `hscaffold.model.extension.pack.enums`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`: `name -> str` (`<pack>-<command.name>`), `heavy -> bool`, `location(tree: Path) -> Path`.\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.module.ticket.done.check.output.output.ToolOutput()`: `failures(output: str, folder: Path, tree: Path) -> List[DoneFailure]`.\n- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `path(name: str) -> Path`, `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.\n- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path, slots: int = 2, poll_interval_s: float = 2.0)`: `held -> bool`, `try_take() -> bool`, `release() -> None`, `async take() -> None`.\n\nModule `hscaffold.module.ticket.done.check.gate.gate`:\n- `class DoneGate(AsyncRunnable)`:\n  - `TIMEOUT_S: ClassVar[int] = 1800`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`; attribute `verdicts: List[DoneVerdict]`, empty until `run`.\n  - `async def initialize(self) -> None`: raises `SETicketToolMissing` naming every program `shutil.which` does not find among the steps whose `location(tree)` is a folder, then takes the slot when one of those steps is heavy.\n  - `async def run(self) -> None`: one verdict per step, in order, each verdict named `step.name` and its `evidence` the name of the evidence file. Raises `SETicketToolMissing` from `SEFixedCommandUnstartable`.\n  - `async def close(self) -> None`: releases the slot.\n\nModule `hscaffold.module.ticket.done.check.gate.factory.factory`:\n- `class DoneGateFactory(RunnableFactory[DoneGate])`: `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`, `def create(self) -> DoneGate`.",
    "done_when": "`uv run pytest tests/module/ticket/done/check/gate -n 2`, `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Existing, to use as they are:\n- `hscaffold.core.runnable.asynchronous.AsyncRunnable`: `async initialize()`, `async run()`, `async close()`, and `async execute()`, which calls the three and always closes. `hscaffold.core.runnable.factory.factory.RunnableFactory[...]` with `create()`.\n- `hscaffold.engine.orchestrator.run.command.factory.factory.FixedCommandFactory(argv: List[str], cwd: Path).create() -> FixedCommand`; `await command.execute()`, then `command.result: Optional[FixedCommandResult]` with `exit_code: int` and `output: str`; `SEFixedCommandUnstartable` of `hscaffold.engine.orchestrator.run.command.exception`.\n- `SETicketToolMissing(cause, action)` of `hscaffold.module.ticket.exception`.\n- `hscaffold.model.extension.pack.toolchain.command.command.ToolchainCommand(name, arguments, working_folder=\".\", cost_class=CostClass.LIGHT)`; `CostClass` of `hscaffold.model.extension.pack.enums`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`: `name -> str` (`<pack>-<command.name>`), `heavy -> bool`, `location(tree: Path) -> Path`.\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.module.ticket.done.check.output.output.ToolOutput()`: `failures(output: str, folder: Path, tree: Path) -> List[DoneFailure]`.\n- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `path(name: str) -> Path`, `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.\n- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path, slots: int = 2, poll_interval_s: float = 2.0)`: `held -> bool`, `try_take() -> bool`, `release() -> None`, `async take() -> None`.\n\nModule `hscaffold.module.ticket.done.check.gate.gate`:\n- `class DoneGate(AsyncRunnable)`:\n  - `TIMEOUT_S: ClassVar[int] = 1800`, `INSTALL: ClassVar[str] = \"install\"`.\n  - `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`; attribute `verdicts: List[DoneVerdict]`, empty until `run`.\n  - `async def initialize(self) -> None`: raises `SETicketToolMissing` naming every program `shutil.which` does not find among the steps whose `location(tree)` is a folder, then takes the slot when one of those steps is heavy.\n  - `async def run(self) -> None`: one verdict per step, in order, each verdict named `step.name` and its `evidence` the name of the evidence file. Raises `SETicketToolMissing` from `SEFixedCommandUnstartable`.\n  - `async def close(self) -> None`: releases the slot.\n\nModule `hscaffold.module.ticket.done.check.gate.factory.factory`:\n- `class DoneGateFactory(RunnableFactory[DoneGate])`: `def __init__(self, steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800, logger: Optional[Logger] = None) -> None`, `def create(self) -> DoneGate`.",
    "wave": 4
  },
  {
    "id": "K19",
    "title": "Write the done check of a ticket",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K10",
      "K11",
      "K13",
      "K14",
      "K16",
      "K17",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/ticket/done/check/check.py"
    ],
    "brief": "Write `DoneCheck`, the flow that joins the parts of `src/hscaffold/module/ticket/done/check/`, as the interface pins it, so that the tests of `tests/module/ticket/done/check/` pass, those on real projects included.\n\nSpecifications: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-04](docs/specs/02-functional/f05-tickets/business-rules/br-f5-04-workers-hand-off-uncommitted-patches-from-their-own-worktrees.md), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-03](docs/specs/02-functional/f05-tickets/data/e-f5-03-run-journal.md).\n\n`check`, in order: the ID, the configuration, the own files, then, in a `try` whose `finally` awaits `DoneTree.remove()`:\n1. `DoneTree(root, id, config.git.development_branch).build(own files)`.\n2. The verdict `MERGE_CHECK`, always first, with its own evidence file (no command, no exit code): `FAILED` with one failure per conflicting file, `NOT_APPLICABLE` with the tree's reason when there is no base, else `PASSED`, its reason the tree's remark if any.\n3. On a conflict, nothing else runs. Otherwise `DoneSelection(packs).select(config, tree.changed, tree.path)`: a pack with no step gives one `NOT_APPLICABLE` verdict named after the pack, whose reason says that no changed path calls for its checks; every step goes to one `DoneGate` built by `DoneGateFactory` and run with `execute()`. Skip the gate when there is no step. Keep the verdicts in the order of the packs.\n\nThen one `PROGRESS.md` event from `EVENT`, the report printed by `show`, and the report returned. The evidence folder is `<ticket folder>/tests-evidences`, and the folder of the slots is `<git common dir>/hscaffold/slot`, the common directory read with `GitProcess().call([\"rev-parse\", \"--git-common-dir\"], root)`, so that every run of the repository shares them.\n\n`show` uses `console.header(\"ticket\", ...)`, then `console.line(LineKind.DONE | FAILED | SKIPPED, ...)` with the status always written as a word, and `console.text` for each failure and for the evidence folder. `LineKind` is in `hscaffold.core.terminal.output.theme.enums`.\n\nNo agent is called, no fix is sent back and no command is added to `src/hscaffold/command/`: these are later tickets. Follow `AGENT.md`, its Harness-Scaffold section first, and the style of `src/hscaffold/module/ticket/plan/planning.py`. Change no test.\n\nInterface (the tests and the code meet on it): Existing, to use as they are:\n- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.\n- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.\n- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`.\n- `hscaffold.module.ticket.done.check.tree.tree.DoneTree(checkout: Path, ticket: str, branch: str)`: `path -> Path`, `base: Optional[str]`, `reason: str`, `conflicts: List[str]`, `changed: List[str]`, `async build(own_files: Sequence[str]) -> None`, `async remove() -> None`.\n- `hscaffold.module.ticket.done.check.selection.selection.DoneSelection(packs: Optional[PackSet] = None)`: `select(config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`.\n- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.\n- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path)`.\n- `hscaffold.module.ticket.done.check.gate.factory.factory.DoneGateFactory(steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800)`: `create() -> DoneGate`, whose `verdicts: List[DoneVerdict]` is read after `await gate.execute()`.\n\nModule `hscaffold.module.ticket.done.check.check`:\n- `class DoneCheck(TicketFlow)`:\n  - `EVIDENCE_FOLDER: ClassVar[str] = \"tests-evidences\"`, `MERGE_CHECK: ClassVar[str] = \"onto-the-development-branch\"`, `EVENT: ClassVar[str] = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\"`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.\n  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.\n  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.\n  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.",
    "done_when": "`uv run pytest tests/module/ticket/done -n 2` passes, as does `HSCAFFOLD_NODE_PROJECTS=1 uv run pytest tests/module/ticket/done/check/project/test_typescript.py` where `node` and `pnpm` are installed, and `uv run pytest tests/convention -n 2`, `uv run ruff check src tests` and `uv run mypy src` pass.",
    "interface": "Existing, to use as they are:\n- `hscaffold.module.ticket.flow.TicketFlow(root: Path, console: Optional[TerminalConsole] = None, logger=None)`: `folder(ticket_id) -> Path` (`docs/tickets/<ID>`), `harness() -> HarnessConfig` (raises `SETicketConfigRefused`, `SETicketModuleOff`), `ticket_id(text) -> str` (raises `SETicketIdInvalid`), `relative(path) -> str`.\n- `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing` of `hscaffold.module.ticket.exception`.\n- `hscaffold.module.ticket.plan.document.document.TicketPlanFile(folder: Path)`: `exists() -> bool`, `write(title: str, tasks: List[PlanTask]) -> None`, `tasks() -> List[PlanTask]` (each with `files: List[str]`).\n- `hscaffold.module.ticket.progress.progress.TicketProgressFile(folder: Path)`: `add_event(text: str) -> None`, `events() -> List[str]`.\n- `hscaffold.module.setup.generation.pack.set.PackSet(registry=None, logger=None)`: `packs(config) -> List[LanguagePack]`.\n\nBuilt by other tasks of this ticket:\n- `hscaffold.model.module.ticket.done.enums.DoneStatus`: `FAILED`, `NOT_APPLICABLE`, `PASSED`.\n- `hscaffold.model.module.ticket.done.failure.failure.DoneFailure(file: Optional[str] = None, line: Optional[int] = None, message: str)`.\n- `hscaffold.model.module.ticket.done.verdict.verdict.DoneVerdict(name: str, status: DoneStatus, exit_code: Optional[int] = None, evidence: Optional[str] = None, reason: str = \"\", failures: List[DoneFailure] = [])`.\n- `hscaffold.model.module.ticket.done.report.report.DoneReport(ticket: str, base: Optional[str] = None, changed: List[str] = [], verdicts: List[DoneVerdict])`: properties `passed -> bool`, `failed -> List[DoneVerdict]`.\n- `hscaffold.model.module.ticket.done.step.step.DoneStep(pack: str, command: ToolchainCommand, folder: str = \".\")`.\n- `hscaffold.module.ticket.done.check.tree.tree.DoneTree(checkout: Path, ticket: str, branch: str)`: `path -> Path`, `base: Optional[str]`, `reason: str`, `conflicts: List[str]`, `changed: List[str]`, `async build(own_files: Sequence[str]) -> None`, `async remove() -> None`.\n- `hscaffold.module.ticket.done.check.selection.selection.DoneSelection(packs: Optional[PackSet] = None)`: `select(config: HarnessConfig, changed: Sequence[str], tree: Path) -> Dict[str, List[DoneStep]]`.\n- `hscaffold.module.ticket.done.check.evidence.evidence.EvidenceFile(folder: Path)`: `write(name: str, command: Sequence[str], exit_code: Optional[int], output: str) -> Path`.\n- `hscaffold.module.ticket.done.check.slot.slot.HeavySlot(folder: Path)`.\n- `hscaffold.module.ticket.done.check.gate.factory.factory.DoneGateFactory(steps: Sequence[DoneStep], tree: Path, evidence: EvidenceFile, slot: HeavySlot, timeout_s: int = 1800)`: `create() -> DoneGate`, whose `verdicts: List[DoneVerdict]` is read after `await gate.execute()`.\n\nModule `hscaffold.module.ticket.done.check.check`:\n- `class DoneCheck(TicketFlow)`:\n  - `EVIDENCE_FOLDER: ClassVar[str] = \"tests-evidences\"`, `MERGE_CHECK: ClassVar[str] = \"onto-the-development-branch\"`, `EVENT: ClassVar[str] = \"Done check: {passed} passed, {failed} failed, {skipped} not applicable\"`.\n  - `def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[PackSet] = None, logger: Optional[Logger] = None) -> None`: `root` is the project root and the top of the main checkout.\n  - `def own_files(self, ticket_id: str) -> List[str]`: `docs/tickets/<ID>/` first, then the files of the plan's tasks, each once, in plan order. Raises `SETicketPlanMissing` when the ticket has no plan, `SETicketPlanUnreadable` when it cannot be read.\n  - `def show(self, report: DoneReport) -> None`: prints one line per verdict, then each failure as `<file>:<line> <message>`.\n  - `async def check(self, ticket_id: str, own_files: Optional[Sequence[str]] = None) -> DoneReport`: the whole done check, the plan's own files when `None`. Raises `SETicketIdInvalid`, `SETicketConfigRefused`, `SETicketModuleOff`, `SETicketPlanMissing`, `SETicketPlanUnreadable`, `SETicketToolMissing`, `SEGitError`. A failing check raises nothing.",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "Update the README of the ticket module",
    "agent": "doc-writer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/ticket/.graphify/"
    ],
    "brief": "Add the done check to the README of the ticket module, in the shape of the `readme` skill (`.claude/skills/readme/`), and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.\n\nTicket T5.28 also changes this README: only add lines for the done check, and leave every other line as it is, so that the two changes merge (TKT-16).\n\nExplain, from the code of `src/hscaffold/module/ticket/done/check/`: `DoneCheck` and its steps; the clean tree beside the checkout, that nothing is committed and that the tree is always removed; how the checks of each pack are chosen, with the `install` command first and the fallback on the toolchain's commands; the gate, its exit codes, its timeout, the missing tool and the heavy slots; the evidence files and their masked secrets; and the failures with their file and line. Say also what it does not do yet: the fix rounds (T5.09, T5.24), the checks of the ticket's documents, the reuse of a verdict, and the command `hscaffold ticket check`. Add a Mermaid diagram of the flow. Say nothing the code and the specifications do not say.\n\nSpecifications to link: [UC-F5-05](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md), [BR-F5-05](docs/specs/02-functional/f05-tickets/business-rules/br-f5-05-one-commit-per-ticket-with-only-its-own-files.md), [BR-F5-09](docs/specs/02-functional/f05-tickets/business-rules/br-f5-09-the-machine-is-never-saturated.md), [REQ-T06-03](docs/specs/03-technical/t06-orchestrator/requirements/req-t06-03-fixed-commands-run-by-the-engine-their-exit-code-deciding.md), [I-T02-01](docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md). British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 6
  }
]
```

</details>
