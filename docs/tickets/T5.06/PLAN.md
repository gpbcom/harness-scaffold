# 🎫 T5.06: Open and plan a ticket

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md)
- [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [🖥️ S-F5-02](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md)
- [📏 BR-F5-06](../../specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [🔌 I-T01-01 Command line](../../specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T5.06 builds `hscaffold ticket open`, `ticket plan` and the approval gate of `ticket run` as 29 tasks in 7 waves. Wave 1 holds 13 test tasks. The implementers then go from the foundation (errors, base flow, models) to the components (roadmap reader, specification index and ticket check, progress file, agent call, PLAN.md file, facts, plan view, approval gate), then the two flows and the command. The last wave updates the READMEs. The engine writes every file: the agents run read-only and return structured answers. No file of another open ticket is touched, and `pyproject.toml` and `uv.lock` are left alone.

## 🧐 Assumptions

- The roadmap row names UC-F5-01 to UC-F5-03, BR-F5-01, BR-F5-06 and S-F5-02; E-F5-01, E-F5-02, the repository layout and I-T01-01 are linked because those use cases and the layout state what the ticket reads, writes and where it lives.
- The use cases and the plan view are Proposed, so the ticket keeps their wording until the owner confirms them.
- The roadmap row does not name the claim, `ticket approve`, `ticket show`, `--replace` or the plan questions: they belong to T5.23, T5.11 and T5.22 or are Proposed, so they are not criteria here.
- The planner runs through the agent run contract of T5.02 and its plan is validated by T5.01, which this ticket takes as available.
- `ticket plan` is not built to refuse a missing assignee here, since BR-F5-11 is T5.23's.
- The page of S-F5-02 is named `s-f5-02-plan-view.md` and sits in `f05-tickets/screens/`, which the screen-page pattern (`s-f05-MM-*`) does not match, so it is not listed under Screens touched until the page is renamed.
- The ticket builds terminal output with no front end, so TKT-21 does not apply.
- T3.07 is a prerequisite that is not committed yet, so its interface is not known. The ticket check is written in this ticket's own module and does not use the specification checks of T3.07.
- The facts file lists no source module for T5.01 and T5.02. Their interfaces were read from the code on this tree: TaskGraph, PlanTask, AgentRunRequestBuilder, AgentRunFactory and AgentRun.
- The command is in src/hscaffold/command/ticket/ticket.py and not src/hscaffold/command/ticket.py as the roadmap row says, because the command folder already holds five Python files. T3.01 did the same for the rule command.
- Besides opening/ and plan/, the ticket adds module/ticket/flow.py and module/ticket/exception/, which both folders share, and puts its Pydantic models in src/hscaffold/model/ticket/ and src/hscaffold/model/plan/answer/, as D37 requires.
- tickets.folder is Proposed and harness.yaml refuses unknown keys, so the folders of the tickets, the specifications and the roadmap are constants: docs/tickets, docs/specs and docs/specs/00-vision/roadmap/phases with gantt/ticket-graph.json.
- The ticket-writer and the planner both run with read-only tools and return a structured answer, and the engine writes every file. UC-F5-01 allows the ticket-writer to write in the ticket's folder; read-only is the more conservative choice.
- The refusal of a ticket that is done or finished (UC-F5-01, acceptance criterion 3 of that page) is not built: done and finished are defined by the finish of T5.10 and the start rule of T5.11, and the ticket does not list it. A sound TICKET.md and an approved plan are never overwritten.
- A draft that fails the check is kept as TICKET.md.rejected inside the ticket's folder. UC-F5-01 says beside the folder, but the relative links would not resolve from there.
- An existing TICKET.md that fails its check is written again, as the flowchart of UC-F5-01 shows, after its text is kept as TICKET.md.rejected.
- Only items with an ID of their own (use cases, flows, rules, entities, screens, requirements, interfaces, non-functional requirements, decisions and questions) are looked up in a row. Capability names such as F5 or T9 are not, because they cannot be told from ordinary text safely.
- The Screens touched list of UC-F5-01 (Proposed, alternative flow 3) is not added to the ticket template.
- PLAN.md starts with its status line, before its title, as acceptance criterion 4 says literally.
- hscaffold ticket run holds only the approval gate. On an approved plan it says that running a plan is not available yet, exits 1 and builds nothing, until T5.07 builds the run.
- The approval event of PROGRESS.md holds the time and not the approver: who may approve and who did belong to the team capability (BR-F9-02, BR-F9-03). Refusing an approval line written by an agent is left to the guards of T8.
- A plan awaiting approval is shown again and not replaced. --replace, --check, --render, ticket show and ticket approve are Proposed and not built.
- A ticket counts as open, for the facts and the Held by line, when it has a PLAN.md whose push is not approved. This only informs the planner and the person; the start rule is T5.11's.
- The language packs declare no folder limit, so the planner's facts give the number of files of each folder of the ticket's areas without a verdict. The interface of a prerequisite is what its own plan pinned, or not known.
- The first tool of ai-tools runs both agents, and one agent call may take 1800 seconds. No page settles either.
- A plan may use the agents test-writer, implementer, frontend-implementer and doc-writer only; the other agent kinds are steps of the method and not tasks.
- The README texts of the container folders src/hscaffold/module/ and src/hscaffold/model/ belong to no task, as TKT-29 says. The manual page of F5 is written in P9 and is left as it is.
- The relayed user message, "Yes", asks nothing of the planner, and nothing was changed for it.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 8 of 13 |
| 2 | [K14](#k14), [K15](#k15), [K17](#k17), [K18](#k18) | 4 of 4 |
| 3 | [K16](#k16), [K19](#k19), [K21](#k21), [K29](#k29) | 4 of 4 |
| 4 | [K20](#k20), [K22](#k22), [K23](#k23), [K24](#k24) | 4 of 4 |
| 5 | [K25](#k25) | 1 of 1 |
| 6 | [K26](#k26), [K27](#k27) | 2 of 2 |
| 7 | [K28](#k28) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Write the tests of the ticket errors, base flow and placeholder file | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K02](#k02) Write the tests of the ticket row, ticket draft and plan answer models | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K03](#k03) Write the tests of the roadmap reader | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K04](#k04) Write the tests of the specification item index and the ticket check | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K05](#k05) Write the tests of the progress file of a ticket | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K06](#k06) Write the tests of the agent call of a ticket | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K07](#k07) Write the tests of opening a ticket | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K08](#k08) Write the tests of the plan file, its page and its waves | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K09](#k09) Write the tests of the held files and the planner's facts | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K10](#k10) Write the tests of the plan view | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K11](#k11) Write the tests of the approval gate | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K12](#k12) Write the tests of planning a ticket | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K13](#k13) Write the tests of the ticket command | 🧪 test-writer | none | [K26](#k26) |
| 2 | [K14](#k14) Write the ticket errors, base flow and placeholder file | 🐍 implementer | [K01](#k01) | [K16](#k16), [K19](#k19), [K21](#k21), [K20](#k20), [K24](#k24) |
| 2 | [K15](#k15) Write the ticket row, ticket draft and plan answer models | 🐍 implementer | [K02](#k02) | [K16](#k16), [K29](#k29), [K20](#k20), [K22](#k22) |
| 2 | [K17](#k17) Write the specification item index and the ticket check | 🐍 implementer | [K04](#k04) | [K20](#k20) |
| 2 | [K18](#k18) Write the progress file of a ticket | 🐍 implementer | [K05](#k05) | [K20](#k20), [K24](#k24) |
| 3 | [K16](#k16) Write the roadmap reader | 🐍 implementer | [K03](#k03), [K14](#k14), [K15](#k15) | [K20](#k20) |
| 3 | [K19](#k19) Write the agent call of a ticket | 🐍 implementer | [K06](#k06), [K14](#k14) | [K20](#k20) |
| 3 | [K21](#k21) Write the plan file, its page and its waves | 🐍 implementer | [K08](#k08), [K14](#k14) | [K22](#k22), [K23](#k23), [K24](#k24) |
| 3 | [K29](#k29) Write the README of the ticket models | 📝 doc-writer | [K15](#k15) | none |
| 4 | [K20](#k20) Write the opening of a ticket and its template | 🐍 implementer | [K07](#k07), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | [K25](#k25), [K26](#k26) |
| 4 | [K22](#k22) Write the held files and the planner's facts | 🐍 implementer | [K09](#k09), [K15](#k15), [K21](#k21) | [K25](#k25) |
| 4 | [K23](#k23) Write the plan view | 🐍 implementer | [K10](#k10), [K21](#k21) | [K25](#k25) |
| 4 | [K24](#k24) Write the approval gate | 🐍 implementer | [K11](#k11), [K14](#k14), [K18](#k18), [K21](#k21) | [K26](#k26), [K27](#k27) |
| 5 | [K25](#k25) Write the planning of a ticket | 🐍 implementer | [K12](#k12), [K20](#k20), [K22](#k22), [K23](#k23) | [K26](#k26), [K27](#k27) |
| 6 | [K26](#k26) Write the ticket command and register it | 🐍 implementer | [K13](#k13), [K20](#k20), [K24](#k24), [K25](#k25) | [K28](#k28) |
| 6 | [K27](#k27) Write the README of the ticket module | 📝 doc-writer | [K24](#k24), [K25](#k25) | none |
| 7 | [K28](#k28) Update the README of the commands | 📝 doc-writer | [K26](#k26) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Write the tests of the ticket errors, base flow and placeholder file"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Write the tests of the ticket row, ticket draft and plan answer models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Write the tests of the roadmap reader"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Write the tests of the specification item index and the ticket check"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Write the tests of the progress file of a ticket"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Write the tests of the agent call of a ticket"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Write the tests of opening a ticket"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Write the tests of the plan file, its page and its waves"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Write the tests of the held files and the planner's facts"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Write the tests of the plan view"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Write the tests of the approval gate"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Write the tests of planning a ticket"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Write the tests of the ticket command"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Write the ticket errors, base flow and placeholder file"]:::implementer
    K15["K15 · 🐍 implementer<br/>Write the ticket row, ticket draft and plan answer models"]:::implementer
    K17["K17 · 🐍 implementer<br/>Write the specification item index and the ticket check"]:::implementer
    K18["K18 · 🐍 implementer<br/>Write the progress file of a ticket"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Write the roadmap reader"]:::implementer
    K19["K19 · 🐍 implementer<br/>Write the agent call of a ticket"]:::implementer
    K21["K21 · 🐍 implementer<br/>Write the plan file, its page and its waves"]:::implementer
    K29["K29 · 📝 doc-writer<br/>Write the README of the ticket models"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K20["K20 · 🐍 implementer<br/>Write the opening of a ticket and its template"]:::implementer
    K22["K22 · 🐍 implementer<br/>Write the held files and the planner's facts"]:::implementer
    K23["K23 · 🐍 implementer<br/>Write the plan view"]:::implementer
    K24["K24 · 🐍 implementer<br/>Write the approval gate"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K25["K25 · 🐍 implementer<br/>Write the planning of a ticket"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K26["K26 · 🐍 implementer<br/>Write the ticket command and register it"]:::implementer
    K27["K27 · 📝 doc-writer<br/>Write the README of the ticket module"]:::doc_writer
  end
  subgraph W7["Wave 7"]
    direction TB
    K28["K28 · 📝 doc-writer<br/>Update the README of the commands"]:::doc_writer
  end
  K01 --> K14
  K02 --> K15
  K04 --> K17
  K05 --> K18
  K03 --> K16
  K14 --> K16
  K15 --> K16
  K06 --> K19
  K14 --> K19
  K08 --> K21
  K14 --> K21
  K15 --> K29
  K07 --> K20
  K14 --> K20
  K15 --> K20
  K16 --> K20
  K17 --> K20
  K18 --> K20
  K19 --> K20
  K09 --> K22
  K15 --> K22
  K21 --> K22
  K10 --> K23
  K21 --> K23
  K11 --> K24
  K14 --> K24
  K18 --> K24
  K21 --> K24
  K12 --> K25
  K20 --> K25
  K22 --> K25
  K23 --> K25
  K13 --> K26
  K20 --> K26
  K24 --> K26
  K25 --> K26
  K24 --> K27
  K25 --> K27
  K26 --> K28
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Write the tests of the ticket errors, base flow and placeholder file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/exception/test_ticket_errors.py`
- `tests/module/ticket/test_flow.py`
- `tests/module/ticket/opening/placeholder/test_file.py`

**Done when:** `uv run ruff check tests/module/ticket` and `uv run pytest tests/convention -n 2` pass, and the three test files fail only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of the foundation of the ticket module, before its code, against the pinned interface only.

Cover:
- every exception is an `SETicketError`, keeps its cause and action, and has the pinned exit code (parametrise);
- `harness()` returns the configuration of a valid `harness.yaml`, raises `SETicketConfigRefused` when it is missing or invalid, and `SETicketModuleOff` when `modules.tickets` is false;
- `ticket_id()` strips a valid ID and refuses a bad one; `folder()` and `relative()` give the right paths, always with `/`;
- `PlaceholderFile.fill` replaces each placeholder in one pass (a value that itself holds `{{x}}` is not expanded again) and raises `SETicketPlaceholderMissing` naming a placeholder with no value.

A valid `harness.yaml` for the tests is the `HARNESS_YAML` text of `tests/command/rule/test_rule.py`, with `modules: {tickets: true}`. Build projects in `tmp_path`, use no mock.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) (exit codes 1 and 2), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md). Rules: `AGENT.md`, Tests: one `Test<Subject>` class per file, no `__init__.py` in `tests/`.

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/exception/ticket_errors.py, re-exported by hscaffold.module.ticket.exception
# Every exception takes (cause: str, action: str), as SEError does.
class SETicketError(SEError): EXIT_CODE = ExitCode.FAILURE   # base of the family
# The subclasses of SETicketError, sorted by name, with their EXIT_CODE:
# SETicketAgentAnswerInvalid FAILURE, SETicketCheckFailed FAILURE, SETicketConfigRefused USAGE, SETicketIdInvalid USAGE,
# SETicketItemUnknown FAILURE, SETicketModuleOff USAGE, SETicketPlaceholderMissing FAILURE, SETicketPlanApproved FAILURE,
# SETicketPlanInvalid FAILURE, SETicketPlanMissing FAILURE, SETicketPlanNotApproved FAILURE, SETicketPlanStale FAILURE,
# SETicketPlanUnreadable FAILURE, SETicketRoadmapUnreadable FAILURE, SETicketToolMissing USAGE, SETicketUnknown USAGE,
# SETicketUnspecified FAILURE

# src/hscaffold/module/ticket/flow.py
class TicketFlow:
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    SPECS_FOLDER: ClassVar[str] = "docs/specs"
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    root: Path
    console: TerminalConsole
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def harness(self) -> HarnessConfig   # raises SETicketConfigRefused (missing, unreadable or invalid file), SETicketModuleOff (modules.tickets is false)
    def ticket_id(self, text: str) -> str   # the stripped ID; raises SETicketIdInvalid
    def folder(self, ticket_id: str) -> Path   # <root>/docs/tickets/<ID>
    def relative(self, path: Path) -> str   # path relative to root, written with /

# src/hscaffold/module/ticket/opening/placeholder/file.py
class PlaceholderFile:
    PLACEHOLDER: ClassVar[Pattern[str]]   # {{name}}, name in kebab-case, spaces allowed inside the braces
    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def fill(self, path: Path, values: Dict[str, str]) -> str   # one pass; raises SETicketPlaceholderMissing naming the placeholder that has no value
~~~~

### <a id="k02"></a>K02: Write the tests of the ticket row, ticket draft and plan answer models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/ticket/row/test_row.py`
- `tests/model/ticket/draft/test_draft.py`
- `tests/model/plan/answer/test_answer.py`

**Done when:** `uv run ruff check tests/model/ticket tests/model/plan/answer` and `uv run pytest tests/convention -n 2` pass, and the three test files fail only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of three Pydantic models, before their code, against the pinned interface only.

Each model gets one `Test<Model>` class with the six tests of `AGENT.md`: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, each with its specific exception), `test_rejects_unknown_keys` and `test_round_trip`. Add for `PlanAnswer`: a task with an empty `brief`, and one with no file, are refused with `SEPlanAnswerInvalidTasks` whose cause names the task ID and the field (UC-F5-02, acceptance criterion 9). Add for `TicketDraft`: the kebab-case key `out-of-scope` is read and written.

The existing `PlanTask` is in `src/hscaffold/model/plan/task/task.py` and its tests in `tests/model/plan/task/` show the style.

Specifications: [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

Interface (the tests and the code meet on it): # Every model: Pydantic BaseModel, extra="forbid", frozen=True, a Field(description=...) and a mode="before" validator per field.
# Every exception of a model subclasses its base, which subclasses SEInvalidModelException, and takes (cause, action).

# src/hscaffold/model/ticket/row/row.py
class RoadmapTicketRow(BaseModel):
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    id: str            # required, matches ID_PATTERN
    title: str         # required, non-empty
    phase_title: str   # required, non-empty, the title of the phase page without its icon and anchor
    phase_page: str    # required, non-empty, the page relative to the project root, with /
    sprint: str        # required, non-empty, such as "S15"
    epic: Optional[str] = None   # such as "E5.2 Tickets", an empty string is refused
    delivers: str      # required, non-empty, plain text, its Markdown links replaced by their labels
    where: str         # required, non-empty
    done_when: str     # required, non-empty, plain text
    prerequisites: List[str] = []   # distinct ticket IDs; None becomes []
# src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py, re-exported by its package:
# SEInvalidRoadmapTicketRowException, SERoadmapTicketRowInvalidDelivers, ...InvalidDoneWhen, ...InvalidEpic, ...InvalidId,
# ...InvalidPhasePage, ...InvalidPhaseTitle, ...InvalidPrerequisites, ...InvalidSprint, ...InvalidTitle, ...InvalidWhere

# src/hscaffold/model/ticket/draft/draft.py (keys read and written in kebab-case: "out-of-scope"; also accepted by field name)
class TicketDraft(BaseModel):
    delivers: str             # required, non-empty Markdown
    criteria: str             # required, non-empty Markdown
    sections: str = ""        # Markdown list of linked specification sections, each with a quote
    out_of_scope: str = ""    # Markdown
    assumptions: List[str] = []   # non-empty strings; None becomes []
# src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py, re-exported by its package:
# SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, ...InvalidCriteria, ...InvalidDelivers, ...InvalidOutOfScope, ...InvalidSections

# src/hscaffold/model/plan/answer/answer.py
class PlanAnswer(BaseModel):
    tasks: List[PlanTask]         # required, non-empty; each item a PlanTask or a dictionary that is one
    assumptions: List[str] = []   # non-empty strings; None becomes []
# src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py, re-exported by its package:
# SEInvalidPlanAnswerException, SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks (its cause names the task's id, or its position, and the refusal of PlanTask)
~~~~

### <a id="k03"></a>K03: Write the tests of the roadmap reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/roadmap/helpers.py`
- `tests/module/ticket/opening/roadmap/test_roadmap.py`

**Done when:** `uv run ruff check tests/module/ticket/opening/roadmap` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of the reader of the roadmap, before its code, against the pinned interface only.

Build a small roadmap in `tmp_path` (the builder goes in `helpers.py`) with the shape of this repository's [P5 page](docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) and [ticket graph](docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json): an H1, an epic table whose ticket cell reads `13: T1.01 to T1.05, T1.07`, a `### <a id="s01"></a>S01: ...` heading, then a four-column table `| Ticket | Delivers | Where | Done when |`.

Cover: the row of a ticket with every field; the epic found through a range and through a single ID, and `None` when no epic holds the ticket; links replaced by their labels (`[UC-F5-01](../x.md)` gives `UC-F5-01`); the prerequisites from `deps`; an escaped `\|` in a cell; a ticket named only in the sprint overview table is not taken for a row; an unknown ID raises `SETicketUnknown` whose cause is `Unknown ticket <ID>.` and whose action holds the nearest IDs; a missing phases folder, a missing or malformed graph, and a ticket the graph does not hold raise `SETicketRoadmapUnreadable`; the same result with `\r\n` line ends.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (step 2, error flow 1), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/roadmap/roadmap.py
class Roadmap:
    PHASES_FOLDER: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    GRAPH_FILE: ClassVar[str] = "gantt/ticket-graph.json"   # {"tickets": {"T1.01": {"deps": [...], "sprint": "S01", ...}}}
    NEAREST_MAX: ClassVar[int] = 3
    root: Path
    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def ids(self) -> List[str]   # the IDs that have a row in a phase page, sorted
    def find(self, ticket_id: str) -> RoadmapTicketRow   # raises SETicketUnknown, SETicketRoadmapUnreadable
# A row is a table line of exactly four cells whose first cell starts with the ID then a space and the title. Pages are PHASES_FOLDER/*.md, sorted.

# Uses hscaffold.model.ticket.row.row.RoadmapTicketRow with the fields
#   id, title, phase_title, phase_page, sprint, epic: Optional[str] ("E5.2 Tickets"), delivers, where, done_when, prerequisites: List[str]
#   phase_page is relative to the root with /; delivers, where and done_when hold the labels of their Markdown links, never the links.
# Uses hscaffold.module.ticket.exception.SETicketUnknown (cause "Unknown ticket <ID>.") and SETicketRoadmapUnreadable, both (cause, action).
~~~~

### <a id="k04"></a>K04: Write the tests of the specification item index and the ticket check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/item/test_index.py`
- `tests/module/ticket/opening/check/test_check.py`

**Done when:** `uv run ruff check tests/module/ticket/opening/item tests/module/ticket/opening/check` and `uv run pytest tests/convention -n 2` pass, and the two test files fail only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of two classes, before their code, against the pinned interface only: the index that finds the page of each specification ID, and the check of a `TICKET.md`.

Index: every ID shape is found in a text in order of first citation and once; a range `UC-F5-01 to UC-F5-03` gives its three IDs; a ticket ID (`T5.06`), a sprint (`S15`) and an epic (`E5.2`) are no items; each ID resolves to the page whose file name starts with it in lower case, an `NFR-` ID to the page of `05-non-functional/` that holds it; pages of `_templates/` are left out; an ID with no page is in `missing`.

Check: a sound text gives no problem; each of these gives one problem that names what is wrong: a missing section heading, a relative link whose target does not exist, an ID no page holds (`UC-F9-99`), no link to a specification page outside the roadmap. Links to `http`, `https` and `#anchors` are not followed, and the anchor of a relative link is dropped. With `specs=False` only the sections and the links are checked.

Build the small specifications folder in `tmp_path`.

Specifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (steps 3 and 6, error flow 3), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md) (Format and validation).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/item/index.py
class SpecItemIndex:
    ITEM: ClassVar[Pattern[str]]   # UC|FL|BR|E|S|REQ|I-(F<n>|T<nn>)-<nn>, NFR-<WORD>-<nn>, D<n>, Q<n>, as whole words
    TEMPLATES_FOLDER: ClassVar[str] = "_templates"
    NON_FUNCTIONAL_FOLDER: ClassVar[str] = "05-non-functional"
    specs: Path
    def __init__(self, specs: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None   # specs: the specifications folder, which may be absent
    def cited(self, text: str) -> List[str]   # the IDs a text cites, once each, in order, "X to Y" ranges of one prefix and owner expanded
    def page(self, item: str) -> Optional[Path]   # the page of an ID, None when no page holds it
    def missing(self, items: List[str]) -> List[str]   # the IDs with no page, in order

# src/hscaffold/module/ticket/opening/check/check.py
class TicketCheck:
    SECTIONS: ClassVar[Tuple[str, ...]] = ("## Roadmap", "## What it delivers", "## Specifications", "## Acceptance criteria", "## Out of scope")
    ROADMAP_FOLDER: ClassVar[str] = "00-vision/roadmap"   # below the specifications folder
    specs: Path
    index: SpecItemIndex
    def __init__(self, specs: Path, index: Optional[SpecItemIndex] = None, logger: Optional[Logger] = None) -> None
    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]   # one sentence per problem, empty when sound; links are resolved from folder, the ticket's folder; specs=False checks the sections and the links only
~~~~

### <a id="k05"></a>K05: Write the tests of the progress file of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/progress/test_file.py`

**Done when:** `uv run ruff check tests/module/ticket/opening/progress` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the module of the interface does not exist yet.

**Brief:**

Write the tests of the class that reads and writes a ticket's `PROGRESS.md`, before its code, against the pinned interface only.

Cover: `create()` writes only the header line and leaves an existing file byte for byte as it is; `add_assumptions` writes them under `## Assumptions`, keeps the earlier ones, adds none twice, and writes nothing for an empty list; `assumptions()` reads them back; `add_event` writes `- 2026-12-15T10:00:00Z <text>` under `## Events`, the latest last; `events()` gives the texts without their time; `## Assumptions` stays before `## Events` whichever is written first; each writer creates the file when it is missing; text a person added elsewhere in the file is kept; the bytes end with `\n` and hold no `\r`.

Specifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md) (assumptions are recorded in `PROGRESS.md`), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (empty but for its header), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (the event line), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/progress/file.py
class TicketProgressFile:
    FILE_NAME: ClassVar[str] = "PROGRESS.md"
    HEADER: ClassVar[str] = "# Progress of {ticket}"   # ticket is the name of the ticket's folder
    ASSUMPTIONS: ClassVar[str] = "## Assumptions"
    EVENTS: ClassVar[str] = "## Events"
    folder: Path
    path: Path   # folder / FILE_NAME
    def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> None   # writes the header line and nothing else; does nothing when the file exists
    def assumptions(self) -> List[str]   # [] when the file or the section is absent
    def add_assumptions(self, assumptions: List[str]) -> None   # one "- &lt;text>" line each, none twice; a line break inside a text becomes a space
    def events(self) -> List[str]   # the texts, oldest first, without their time
    def add_event(self, text: str, moment: Optional[datetime] = None) -> None   # "- &lt;UTC time as 2026-12-15T10:00:00Z> &lt;text>", now when moment is None

### <a id="k06"></a>K06: Write the tests of the agent call of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/agent/conftest.py`
- `tests/module/ticket/opening/agent/test_agent.py`

**Done when:** `uv run ruff check tests/module/ticket/opening/agent` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of the class that asks one agent for a structured answer, before its code, against the pinned interface only.

Use the real run of T5.02 with the stand-in of `tests/orchestrator/run/agent/stand_in_ai_tool.py`: `StandInAiToolAdapter(script=...)` runs a Python script that gets the prompt on its standard input and whose printed JSON object is the structured answer. Run the coroutine with `asyncio.run`, never an async test.

Cover: the JSON object the agent prints is returned; the prompt it received is the filled template (the script echoes it back in its answer); the planner and the ticket-writer both run with read and search tools only, on the strong and the mid tier (a script or an adapter subclass that records the request); the worktree is the project root; an answer in plain text, and one whose `status` is `blocked` or `failed`, raise `SETicketAgentAnswerInvalid` with no part of the answer quoted; with no adapter given and `ai-tools: []`, `SETicketToolMissing`; with no adapter given, the first tool of `ai-tools` is loaded; a tool that is not installed lets `SEAgentUnavailable` through unchanged.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (AI involvement, error flow 6), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 4 and 5, error flow 6).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/agent/agent.py
class TicketAgent:
    TIMEOUT_S: ClassVar[int] = 1800
    root: Path
    adapter: Optional[AiToolAdapter]
    def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None
    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter   # the given adapter, else the one of the first tool of ai-tools; raises SETicketToolMissing when the list is empty
    async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str]) -> Dict[str, JsonValue]
        # fills the template, runs one agent of the kind in root with AgentTool.READ and AgentTool.SEARCH only and the kind's own tier, and returns its structured answer
        # raises SETicketAgentAnswerInvalid when the run's status is not done or the answer is no JSON object, SETicketPlaceholderMissing, and what AgentRun raises, unchanged

# Uses hscaffold.module.ticket.opening.placeholder.file.PlaceholderFile.fill(path: Path, values: Dict[str, str]) -> str, whose placeholders read {{name}}.
# Uses hscaffold.module.ticket.exception: SETicketAgentAnswerInvalid (exit 1), SETicketToolMissing (exit 2), SETicketPlaceholderMissing (exit 1), all (cause, action).
# Uses hscaffold.module.lifecycle.toolset.toolset.Toolset, hscaffold.orchestrator.run.agent.request.AgentRunRequestBuilder and hscaffold.orchestrator.run.agent.factory.factory.AgentRunFactory.
~~~~

### <a id="k07"></a>K07: Write the tests of opening a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/helpers.py`
- `tests/module/ticket/opening/test_opening.py`
- `tests/module/ticket/opening/test_refusal.py`
- `tests/module/ticket/opening/template/test_template.py`

**Done when:** `uv run ruff check tests/module/ticket/opening` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of `hscaffold ticket open`, at the level of its module, before its code, against the pinned interface only.

`helpers.py` builds a sample project in a folder: a `harness.yaml` (the shape of `HARNESS_YAML` in `tests/command/rule/test_rule.py`, with `modules: {tickets: true, specs: true}`), a phase page `01-p1-sample.md` in `docs/specs/00-vision/roadmap/phases/` with an H1, an epic table and a `### <a id="s01"></a>S01: Sample` table `| Ticket | Delivers | Where | Done when |`, its `gantt/ticket-graph.json` (`{"tickets": {"T1.01": {"deps": [], "sprint": "S01"}}}`), and three specification pages. It also gives the script of a stand-in ticket-writer for `StandInAiToolAdapter(script=...)` of `tests/orchestrator/run/agent/stand_in_ai_tool.py`, which prints a JSON object with `delivers`, `criteria`, `sections`, `out-of-scope` and `assumptions`.

`test_opening.py`: a row that names three items gives a `TICKET.md` that links the three by their IDs, with `/` in the links, and `TicketCheck` finds no problem; `PROGRESS.md` holds only its header when the agent has no assumption; an assumption of the agent is in `PROGRESS.md`; a second run changes no file and starts no agent (compare bytes and times, and give an adapter whose script fails); the output is two lines, the path and `hscaffold ticket plan T1.01`; a row with no item whose agent links a section with a quote is opened; with `modules.specs` false the ticket links the roadmap page only and the assumption is recorded.

`test_refusal.py`: a row that cites `UC-F9-99` raises `SETicketItemUnknown` naming it, and no file is written and no agent started; a row with no item and no section given raises `SETicketUnspecified`; a draft with a broken link raises `SETicketCheckFailed`, leaves `TICKET.md.rejected` and no `TICKET.md`; an answer without `criteria` raises `SETicketAgentAnswerInvalid` and writes nothing; an existing `TICKET.md` that fails the check is kept as `TICKET.md.rejected` before it is replaced; an unknown ID raises `SETicketUnknown`.

`test_template.py`: the sections in order, the links of the items, the prerequisites and `none` when there is none.

Run coroutines with `asyncio.run`. Give the flow a `TerminalConsole(ModeProbe(plain=True, stdout=<StringIO>))`.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md). Covers acceptance criteria 1, 2, 3 and 6 of the ticket.

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/template/template.py, with ticket.md (the page) and ticket-writer.md (the prompt) beside it
class TicketTemplate:
    PAGE_FILE: ClassVar[str] = "ticket.md"
    PROMPT_FILE: ClassVar[str] = "ticket-writer.md"   # its first line is "Agent: ticket-writer"; its placeholders: ticket, title, delivers, where, done-when, items, specs-folder
    def __init__(self, placeholder: Optional[PlaceholderFile] = None, logger: Optional[Logger] = None) -> None
    def prompt_path(self) -> Path
    def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str
        # items: each ID with its link relative to the ticket's folder; the sections of the page, in order:
        # "# <ID>: <title>", "## Roadmap" (phase, sprint, epic, where, prerequisites or none), "## What it delivers", "## Specifications" ("- [<ID>](<link>)" per item, then draft.sections),
        # "## Acceptance criteria" (the done-when of the roadmap, then draft.criteria), "## Out of scope" (draft.out_of_scope, or none)

# src/hscaffold/module/ticket/opening/opening.py
class TicketOpening(TicketFlow):
    FILE_NAME: ClassVar[str] = "TICKET.md"
    REJECTED_NAME: ClassVar[str] = "TICKET.md.rejected"   # in the ticket's folder
    NO_SPECS: ClassVar[str] = "The specs module is off, so the ticket links its roadmap row only."   # the assumption recorded then
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
    async def open(self, ticket_id: str) -> ExitCode
        # ExitCode.SUCCESS, after printing two lines on the console: the path of TICKET.md relative to the root, then "hscaffold ticket plan <ID>"
        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketRoadmapUnreadable, SETicketItemUnknown (names every ID with no page),
        # SETicketUnspecified (no item in the row and no specification link in draft.sections), SETicketAgentAnswerInvalid (the draft is refused), SETicketCheckFailed (its cause lists each problem)

# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).
# RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where, done_when, prerequisites.
# TicketDraft (hscaffold.model.ticket.draft.draft): delivers, criteria, sections = "", out_of_scope = "" (key "out-of-scope"), assumptions = [].
# TicketCheck(specs: Path).problems(text: str, folder: Path, specs: bool = True) -> List[str] (hscaffold.module.ticket.opening.check.check).
# The exceptions are in hscaffold.module.ticket.exception.
~~~~

### <a id="k08"></a>K08: Write the tests of the plan file, its page and its waves

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/helpers.py`
- `tests/module/ticket/plan/test_file.py`
- `tests/module/ticket/plan/arrangement/test_arrangement.py`
- `tests/module/ticket/plan/page/test_page.py`

**Done when:** `uv run ruff check tests/module/ticket/plan` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of the three classes that make `PLAN.md`, before their code, against the pinned interface only. `helpers.py` gives a builder of `PlanTask`, as `tests/orchestrator/graph/helpers.py` does, and a valid three-wave plan (two test-writer tasks, two implementer tasks, one doc-writer task).

Arrangement: two tasks of one wave that own one file end in two waves, the later one in plan order depending on the earlier, and the move is described; three tasks on one file end in three waves; a plan with no shared file comes back unchanged with no move; a cycle, an unknown dependency, an agent no plan may use (`planner`) and a code task with no tests raise the `SEGraphError` subclass of T5.01.

Page: the waves table, the Mermaid graph with one node per task and one edge per dependency, one section per task with its agent, files, brief and done-when; a `|` or a `<` in a text does not break the page; the same tasks give the same text.

File: the first line written is exactly `**Plan:** 🟡 Awaiting approval`; the file holds one json block, which reads back as the same tasks and validates with `TaskGraph`; the keys are kebab-case; `approved()` after the person writes `**Plan:** 🟢 Approved`; `current()` is true after `write`, and after the status line changed, and false once a brief of the json block is edited; `void()` puts the line back to awaiting approval and changes nothing else; `push()` for no line and for both values; a file with no json block, two blocks, or one that does not parse raises `SETicketPlanUnreadable`; a brief that holds three backticks survives the round trip; no `\r` is written.

Specifications: [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 6 and 7, acceptance criteria 1 and 2), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md). Covers acceptance criterion 4 of the ticket.

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/arrangement/arrangement.py
class PlanArrangement:
    AGENT_ROLES: ClassVar[Dict[str, AgentRole]]   # test-writer TESTS; implementer and frontend-implementer CODE; doc-writer OTHER: the only agents a plan may use
    def __init__(self, logger: Optional[Logger] = None) -> None
    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]   # TaskGraph(tasks, AGENT_ROLES).waves(); raises SEGraphError
    def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]
        # the tasks in plan order, a task that shares a file with an earlier one of its wave made to depend on it, and one sentence per move
        # ("K03 moved to a later wave: it shares <file> with K02."); raises every other SEGraphError

# src/hscaffold/module/ticket/plan/page/page.py
class PlanPage:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def render(self, waves: List[List[PlanTask]]) -> str   # "## Waves" (table), "## Dependency graph" (one ```mermaid flowchart), "## Tasks" ("### <ID>: <title>" per task)

# src/hscaffold/module/ticket/plan/file.py
class TicketPlanFile:
    FILE_NAME: ClassVar[str] = "PLAN.md"
    AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    PUSH_PREFIX: ClassVar[str] = "**Push:**"
    VIEW_START: ClassVar[str] = "<!-- plan:view -->"
    VIEW_END: ClassVar[str] = "<!-- /plan:view -->"
    folder: Path
    path: Path   # folder / FILE_NAME
    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, page: Optional[PlanPage] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def exists(self) -> bool
    def write(self, title: str, tasks: List[PlanTask]) -> None   # AWAITING as the very first line, "# Plan of <folder name>: <title>", the view between its markers, then the tasks as one json array in a fenced json block inside <details>; raises SEGraphError and writes nothing then
    def tasks(self) -> List[PlanTask]   # read from the json block; raises SETicketPlanUnreadable (no file, not one json block, not JSON, a task refused, naming the task and the field)
    def waves(self) -> List[List[PlanTask]]   # of tasks(); raises SETicketPlanUnreadable, SEGraphError
    def approved(self) -> bool   # the status line is exactly APPROVED
    def push(self) -> str   # "-" with no push line, "AWAITING CODE REVIEW" or "APPROVED"
    def current(self) -> bool   # the text between the markers is what the json block renders; False when the graph of the block is invalid
    def void(self) -> None   # writes AWAITING in place of the status line

# PlanTask: hscaffold.model.plan.task.task; AgentRole: hscaffold.model.plan.enums; TaskGraph: hscaffold.orchestrator.graph.graph; SEGraphError and its subclasses: hscaffold.orchestrator.exception; SETicketPlanUnreadable: hscaffold.module.ticket.exception.
~~~~

### <a id="k09"></a>K09: Write the tests of the held files and the planner's facts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/holding/test_holding.py`
- `tests/module/ticket/plan/fact/test_facts.py`

**Done when:** `uv run ruff check tests/module/ticket/plan/holding tests/module/ticket/plan/fact` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of two classes, before their code, against the pinned interface only: the files the other open tickets hold, and the facts the engine gives the planner.

Write the plans of the other tickets with `TicketPlanFile(folder).write(title, tasks)` in `tmp_path`, so that the tests read what the engine writes.

Holding: the files of two other plans are given under their tickets; the ticket asked about is left out; a ticket whose push is approved is no longer open; a plan that cannot be read is skipped; `holders` names each ticket with the shared files and gives an empty list when none is shared; no tickets folder gives nothing.

Facts: the file is `tests-evidences/planner-facts.md` in the ticket's folder; it lists each open ticket with its files, the files several open tickets hold, each folder the row's `where` names with its number of files (a folder that does not exist yet is said to be new), and each prerequisite with the interfaces its plan pins, or the words `not known`; paths have `/`; a second write gives the same bytes.

Specifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 3, error flow 5), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/holding/holding.py
class TicketHolding:
    tickets: Path   # the folder of the tickets
    def __init__(self, tickets: Path, logger: Optional[Logger] = None) -> None
    def held(self, ticket_id: str) -> Dict[str, List[str]]   # each other open ticket, sorted, with the sorted files its plan lists; open: it has a PLAN.md whose push() is not "APPROVED"
    def holders(self, ticket_id: str, files: List[str]) -> List[str]   # "T1.02 (<file>, <file>)" per other open ticket that holds one of the files

# src/hscaffold/module/ticket/plan/fact/facts.py
class PlannerFacts:
    FILE_NAME: ClassVar[str] = "tests-evidences/planner-facts.md"
    root: Path
    tickets: Path
    def __init__(self, root: Path, tickets: Path, holding: Optional[TicketHolding] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def write(self, row: RoadmapTicketRow) -> Path   # writes <tickets>/<ID>/tests-evidences/planner-facts.md and gives its path
        # sections: "## Open tickets", "## Shared files", "## Folders", "## Prerequisites"; an empty section says "None."

# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask] (raises SETicketPlanUnreadable), push() -> str ("-", "AWAITING CODE REVIEW" or "APPROVED").
# Uses RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where (paths between backticks, separated by commas), done_when, prerequisites: List[str].
~~~~

### <a id="k10"></a>K10: Write the tests of the plan view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/screen/test_screen.py`

**Done when:** `uv run ruff check tests/module/ticket/plan/screen` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of the plan view of S-F5-02, before its code, against the pinned interface only. Write the plan with `TicketPlanFile.write` in `tmp_path` and print to a `StringIO` through `TerminalConsole(ModeProbe(plain=True, stdout=<StringIO>))`; set `COLUMNS` in the probe's `environment` for a width, and check how `src/hscaffold/terminal/mode/mode.py` reads it.

One test per state of the screen page: awaiting approval; approved, with the push awaiting review and approved; stale (the json block edited after the view) prints `STALE: render again before approving`; no plan prints `No plan yet. Run: hscaffold ticket plan <ID>`; an invalid plan lets `SETicketPlanUnreadable` through. Also: each wave with its tasks in order, the agent, the title, `after K01 K02` and the files; the line of the counts (`5 tasks, 3 waves, up to 2 agents at once.`), the agents at once never above the default `max-agents` of `OrchestratorConfig`; `Held by: nothing.` and the holders; `Assumptions: none.` and the list; the last two lines name the approval line, the path of `PLAN.md` with `/` and `hscaffold ticket run <ID>`; under 80 columns each task takes two lines; the plain output holds no escape code, and the status is a word.

Specifications: [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 8), [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/screen/screen.py
class PlanScreen:
    COMMAND: ClassVar[str] = "ticket"
    NARROW_COLS_MAX: ClassVar[int] = 79   # at this width or less, two lines per task
    EMPTY: ClassVar[str] = "No plan yet. Run: hscaffold ticket plan {ticket}"
    STALE: ClassVar[str] = "STALE: render again before approving"
    console: TerminalConsole
    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def show(self, ticket_id: str, title: str, plan: TicketPlanFile, location: str, held_by: List[str], assumptions: List[str]) -> None
        # location: the path of PLAN.md relative to the project root, with /
        # prints in order: the header "Plan of <ID> <title>", "Plan: AWAITING APPROVAL|APPROVED   Push: <plan.push()>", STALE when plan.current() is false,
        # the waves ("Wave 1", then per task its ID, agent, title, "after <IDs>" when it has dependencies, and its files), "<n> tasks, <m> waves, up to <k> agents at once. Held by: <holders, or nothing>.",
        # "Assumptions: none." or one line per assumption, "To approve: set the line `**Plan:** 🟢 Approved` in <location>", "Then run: hscaffold ticket run <ID>"
        # the two last lines only while the plan awaits approval; raises SETicketPlanUnreadable, SEGraphError

# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, waves() -> List[List[PlanTask]], approved() -> bool, push() -> str ("-", "AWAITING CODE REVIEW" or "APPROVED"), current() -> bool; its first line is "**Plan:** 🟡 Awaiting approval" or "**Plan:** 🟢 Approved".
# Uses OrchestratorConfig().max_agents (hscaffold.model.config.orchestrator.config).
~~~~

### <a id="k11"></a>K11: Write the tests of the approval gate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/approval/test_gate.py`

**Done when:** `uv run ruff check tests/module/ticket/plan/approval` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of the gate that `hscaffold ticket run` meets first, before its code, against the pinned interface only. Build a project in `tmp_path` with a valid `harness.yaml` (the shape of `HARNESS_YAML` in `tests/command/rule/test_rule.py`, with `modules: {tickets: true}`) and write the plan with `TicketPlanFile.write`.

Cover: a plan awaiting approval raises `SETicketPlanNotApproved`, whose message says the plan is not approved and how to approve it, and no file changes; no plan raises `SETicketPlanMissing`; an approved and unchanged plan passes and `PROGRESS.md` holds the event `Plan approved`, once after two checks; an approved plan whose json block changed raises `SETicketPlanStale`, its line goes back to awaiting approval and `PROGRESS.md` holds the event of the void approval; after a new approval of a plan written again, a second `Plan approved` event is added; `answer` on an approved plan returns a failure, says that nothing was built and creates no file but `PROGRESS.md`; an invalid ID raises `SETicketIdInvalid`.

Specifications: [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) (steps 3 to 5, error flows 1 and 2, acceptance criteria 1 to 3), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md). Covers acceptance criterion 5 of the ticket.

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/approval/gate.py
class PlanApprovalGate(TicketFlow):
    APPROVED_EVENT: ClassVar[str] = "Plan approved"
    VOID_EVENT: ClassVar[str] = "Approval void: the plan changed after its view was written"
    NOT_BUILT: ClassVar[str] = "The plan of {ticket} is approved, but running a plan is not available yet: nothing was built."
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def check(self, ticket_id: str) -> None   # passes for an approved and current plan, and records APPROVED_EVENT unless it is the latest of the two events
        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale (after void() and VOID_EVENT), SETicketPlanUnreadable
    def answer(self, ticket_id: str) -> ExitCode   # check(), then prints NOT_BUILT and returns ExitCode.FAILURE; builds nothing

# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).
# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, approved() -> bool, current() -> bool, void() -> None; its first line is "**Plan:** 🟡 Awaiting approval" or "**Plan:** 🟢 Approved".
# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), events() -> List[str], add_event(text: str, moment: Optional[datetime] = None) -> None.
# The exceptions are in hscaffold.module.ticket.exception, all with exit code 1 for a plan that cannot run.
~~~~

### <a id="k12"></a>K12: Write the tests of planning a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/planning/helpers.py`
- `tests/module/ticket/plan/planning/test_plan.py`
- `tests/module/ticket/plan/planning/test_refusal.py`

**Done when:** `uv run ruff check tests/module/ticket/plan/planning` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.

**Brief:**

~~~~text
Write the tests of `hscaffold ticket plan`, at the level of its module, before its code, against the pinned interface only.

`helpers.py` builds a sample project in `tmp_path`: a `harness.yaml` (the shape of `HARNESS_YAML` in `tests/command/rule/test_rule.py`, with `modules: {tickets: true, specs: true}`), a phase page `01-p1-sample.md` in `docs/specs/00-vision/roadmap/phases/` with an H1 and a `### <a id="s01"></a>S01: Sample` table `| Ticket | Delivers | Where | Done when |`, its `gantt/ticket-graph.json` (`{"tickets": {"T1.01": {"deps": [], "sprint": "S01"}}}`), one specification page, and a sound `TICKET.md` with the five sections `## Roadmap`, `## What it delivers`, `## Specifications`, `## Acceptance criteria` and `## Out of scope`. The stand-in planner is `StandInAiToolAdapter(script=...)` of `tests/orchestrator/run/agent/stand_in_ai_tool.py`: its script reads the prompt on its standard input and prints the answer. A counter file lets a script answer differently the second time. The first line of the prompt, `Agent: ticket-writer` or `Agent: planner`, tells which agent is asked.

`test_plan.py`: `PLAN.md` starts with `**Plan:** 🟡 Awaiting approval` and its tasks validate with `TaskGraph`; the command returns after the plan view, nothing of the plan's files being created; `tests-evidences/planner-facts.md` is written before the planner is asked; `PROGRESS.md` holds `Plan written: <n> tasks, <m> waves` and the planner's assumptions; two tasks of a wave on one file end in two waves with the move as an event; a ticket with no `TICKET.md` is opened first; a plan awaiting approval is shown again, unchanged and with no agent started.

`test_refusal.py`: a graph with a cycle returned twice raises `SETicketPlanInvalid` and writes no `PLAN.md`; a cycle, then a valid graph, is accepted, and the second prompt held the first error; an empty `brief` is sent back once; an approved plan raises `SETicketPlanApproved` and its bytes do not change; a `TICKET.md` with a broken link raises `SETicketCheckFailed` and starts no agent; a planner that fails (`SEAgentUnavailable`) writes no `PLAN.md`.

Run coroutines with `asyncio.run`. Give the flow a `TerminalConsole(ModeProbe(plain=True, stdout=<StringIO>))`.

Specifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md). Covers acceptance criteria 4 and 6 of the ticket.

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/planning.py, with template/planner.md (the prompt) in the plan folder
class TicketPlanning(TicketFlow):
    PROMPT_FILE: ClassVar[str] = "template/planner.md"   # its first line is "Agent: planner"; its placeholders: ticket, title, ticket-file, facts-file, agents, problem ("none" the first time)
    ANSWERS_MAX: ClassVar[int] = 2   # an invalid answer is sent back once
    WRITTEN_EVENT: ClassVar[str] = "Plan written: {tasks} tasks, {waves} waves"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
    async def plan(self, ticket_id: str) -> ExitCode
        # ExitCode.SUCCESS once the plan view is printed, for a new plan and for one that already awaits approval (shown, unchanged, no agent started)
        # opens the ticket first when it has no TICKET.md
        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketCheckFailed (TICKET.md fails its check), SETicketPlanApproved (an approved plan is never replaced),
        # SETicketPlanInvalid (the last answer is refused, its cause holding the refusal with the task and the field), and what the agent run raises, unchanged
# The planner answers one JSON object: {"tasks": [{"id", "title", "agent", "depends-on", "files", "brief", "done-when", "covers", "interface"}], "assumptions": [str]}.
# The ticket-writer answers one JSON object: {"delivers", "criteria", "sections", "out-of-scope", "assumptions"}.

# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).
# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask], waves() -> List[List[PlanTask]], approved() -> bool.
# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), assumptions() -> List[str], events() -> List[str].
# The exceptions are in hscaffold.module.ticket.exception.
~~~~

### <a id="k13"></a>K13: Write the tests of the ticket command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/command/ticket/conftest.py`
- `tests/command/ticket/test_ticket.py`
- `tests/command/test_hscaffold.py`

**Done when:** `uv run ruff check tests/command` and `uv run pytest tests/convention -n 2` pass, the earlier tests of `tests/command/test_hscaffold.py` still pass, and the new tests fail only because the ticket group does not exist yet.

**Brief:**

~~~~text
Write the tests of the command group `hscaffold ticket`, before its code, against the pinned interface only, through `HscaffoldCommand().application()` and Typer's `CliRunner`, as `tests/command/rule/test_rule.py` does.

`conftest.py` gives a sample project (a `harness.yaml` with the tool `claude-code` and `modules: {tickets: true, specs: true}`, a phase page `01-p1-sample.md` in `docs/specs/00-vision/roadmap/phases/` with an H1 and a `### <a id="s01"></a>S01: Sample` table `| Ticket | Delivers | Where | Done when |`, its `gantt/ticket-graph.json` as `{"tickets": {"T1.01": {"deps": [], "sprint": "S01"}}}`, three specification pages), the working folder set to it, and a stand-in `claude` executable put first on `PATH`: a launcher script, `.cmd` on Windows and `sh` elsewhere, written as `tests/contract/ai/headless/conftest.py` writes its own. It answers `--version`, reads the prompt on its standard input, and prints Claude Code's envelope, `{"result": "<the answer as a JSON text>", "is_error": false}`, with the ticket-writer's answer when the prompt holds `Agent: ticket-writer` and the planner's when it holds `Agent: planner`.

`test_ticket.py`: `open` writes `TICKET.md` and prints its path and the next command; a second `open` changes no file; `open` on a row that cites an unknown item fails and writes no `TICKET.md`; `plan` writes `PLAN.md` awaiting approval and prints the plan view; `run` on that plan fails and creates nothing; the help of the group lists `open`, `plan` and `run`; the class is a `LifecycleCommand`. An `SE` exception reaches the runner as `result.exception`: check its `exit_code`.

In `tests/command/test_hscaffold.py`, add one test: the `ticket` group is registered with its help and listed by `--help`. Change nothing else there.

Specifications: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md). Covers acceptance criteria 1 to 5 of the ticket end to end.

Interface (the tests and the code meet on it): # src/hscaffold/command/ticket/ticket.py
class TicketCommand(LifecycleCommand):
    NAME: ClassVar[str] = "ticket"
    HELP: ClassVar[str] = "Open a ticket of the roadmap, plan it and run its approved plan."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]   # the bound plan_ticket
    def register(self, app: typer.Typer) -> None   # adds the group "ticket" with the sub-commands "open", "plan" and "run"
    def open_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket open ID
    def plan_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket plan ID
    def run_ticket(self, ctx: typer.Context, ticket_id: str) -> None    # hscaffold ticket run ID
# Each takes the one argument ID, calls its module with the project root (_roots().project) and ends with _leave(ctx, code).
# HscaffoldCommand.application() (src/hscaffold/command/hscaffold.py) registers TicketCommand().

# The modules called:
# hscaffold.module.ticket.opening.opening.TicketOpening(root: Path).open(ticket_id: str) -> ExitCode, a coroutine
# hscaffold.module.ticket.plan.planning.TicketPlanning(root: Path).plan(ticket_id: str) -> ExitCode, a coroutine
# hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate(root: Path).answer(ticket_id: str) -> ExitCode
# Exceptions of hscaffold.module.ticket.exception: SETicketItemUnknown (exit 1), SETicketPlanNotApproved (exit 1), SETicketUnknown (exit 2), SETicketIdInvalid (exit 2).
# The ticket-writer answers {"delivers", "criteria", "sections", "out-of-scope", "assumptions"}; the planner answers {"tasks": [{"id", "title", "agent", "depends-on", "files", "brief", "done-when", "covers", "interface"}], "assumptions"}.
~~~~

### <a id="k14"></a>K14: Write the ticket errors, base flow and placeholder file

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K16](#k16), [K19](#k19), [K21](#k21), [K20](#k20), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/exception/__init__.py`
- `src/hscaffold/module/ticket/exception/ticket_errors.py`
- `src/hscaffold/module/ticket/flow.py`
- `src/hscaffold/module/ticket/opening/__init__.py`
- `src/hscaffold/module/ticket/opening/placeholder/__init__.py`
- `src/hscaffold/module/ticket/opening/placeholder/file.py`

**Done when:** `uv run pytest tests/module/ticket/exception tests/module/ticket/test_flow.py tests/module/ticket/opening/placeholder tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the foundation every class of the ticket module uses, so that the tests of K01 pass.

- The error family, on the model of `src/hscaffold/module/rule/exception/rule_errors.py`: the base first, the others sorted by name, each with its `EXIT_CODE` in its `Attributes:`, re-exported by the package through a sorted `__all__`.
- `TicketFlow`, on the model of `src/hscaffold/module/rule/flow.py`: it loads `harness.yaml` with `HarnessConfigFile`, turns its errors into `SETicketConfigRefused`, and refuses a project whose `modules.tickets` is false.
- `PlaceholderFile`, which fills the `{{name}}` of a shipped text file in one pass, read through `hscaffold.managed.text.file.TextFile`. No value is logged, only names.

The folder of the tickets is a constant: `tickets.folder` is Proposed and no key of `harness.yaml` holds it yet.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) (Errors, exit codes), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: `AGENT.md`, Exceptions, Logging, Messages.

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/exception/ticket_errors.py, re-exported by hscaffold.module.ticket.exception
# Every exception takes (cause: str, action: str), as SEError does.
class SETicketError(SEError): EXIT_CODE = ExitCode.FAILURE   # base of the family
# The subclasses of SETicketError, sorted by name, with their EXIT_CODE:
# SETicketAgentAnswerInvalid FAILURE, SETicketCheckFailed FAILURE, SETicketConfigRefused USAGE, SETicketIdInvalid USAGE,
# SETicketItemUnknown FAILURE, SETicketModuleOff USAGE, SETicketPlaceholderMissing FAILURE, SETicketPlanApproved FAILURE,
# SETicketPlanInvalid FAILURE, SETicketPlanMissing FAILURE, SETicketPlanNotApproved FAILURE, SETicketPlanStale FAILURE,
# SETicketPlanUnreadable FAILURE, SETicketRoadmapUnreadable FAILURE, SETicketToolMissing USAGE, SETicketUnknown USAGE,
# SETicketUnspecified FAILURE

# src/hscaffold/module/ticket/flow.py
class TicketFlow:
    CONFIG_FILE: ClassVar[str] = "harness.yaml"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    SPECS_FOLDER: ClassVar[str] = "docs/specs"
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    root: Path
    console: TerminalConsole
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def harness(self) -> HarnessConfig   # raises SETicketConfigRefused (missing, unreadable or invalid file), SETicketModuleOff (modules.tickets is false)
    def ticket_id(self, text: str) -> str   # the stripped ID; raises SETicketIdInvalid
    def folder(self, ticket_id: str) -> Path   # <root>/docs/tickets/<ID>
    def relative(self, path: Path) -> str   # path relative to root, written with /

# src/hscaffold/module/ticket/opening/placeholder/file.py
class PlaceholderFile:
    PLACEHOLDER: ClassVar[Pattern[str]]   # {{name}}, name in kebab-case, spaces allowed inside the braces
    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def fill(self, path: Path, values: Dict[str, str]) -> str   # one pass; raises SETicketPlaceholderMissing naming the placeholder that has no value
~~~~

### <a id="k15"></a>K15: Write the ticket row, ticket draft and plan answer models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K16](#k16), [K29](#k29), [K20](#k20), [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/ticket/__init__.py`
- `src/hscaffold/model/ticket/row/__init__.py`
- `src/hscaffold/model/ticket/row/row.py`
- `src/hscaffold/model/ticket/row/exception/__init__.py`
- `src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py`
- `src/hscaffold/model/ticket/draft/__init__.py`
- `src/hscaffold/model/ticket/draft/draft.py`
- `src/hscaffold/model/ticket/draft/exception/__init__.py`
- `src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py`
- `src/hscaffold/model/plan/answer/__init__.py`
- `src/hscaffold/model/plan/answer/answer.py`
- `src/hscaffold/model/plan/answer/exception/__init__.py`
- `src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py`

**Done when:** `uv run pytest tests/model/ticket tests/model/plan tests/convention -n 2`, `uv run ruff check src/hscaffold/model/ticket src/hscaffold/model/plan` and `uv run mypy src/hscaffold/model/ticket src/hscaffold/model/plan` pass.

**Brief:**

~~~~text
Write the three Pydantic models of the ticket method, so that the tests of K02 pass: the row of the roadmap, what the ticket-writer answers, and what the planner answers.

Follow `src/hscaffold/model/plan/task/task.py` and its exceptions for the style: one exception per field, `mode="before"` validators without `@classmethod`, `None` turned into the default, strings stripped and empty ones refused. `TicketDraft` reads and writes kebab-case keys as `PlanTask` does. `PlanAnswer.validate_tasks` validates each item as a `PlanTask` and catches `ValidationError` and `SEInvalidModelException`, so that its cause names the task and the field at fault: the planner is sent that text back.

A model imports only `hscaffold.model` and `hscaffold.exception`, and never logs (D37).

Specifications: [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 5), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).

Interface (the tests and the code meet on it): # Every model: Pydantic BaseModel, extra="forbid", frozen=True, a Field(description=...) and a mode="before" validator per field.
# Every exception of a model subclasses its base, which subclasses SEInvalidModelException, and takes (cause, action).

# src/hscaffold/model/ticket/row/row.py
class RoadmapTicketRow(BaseModel):
    ID_PATTERN: ClassVar[str] = r"^T\d+\.\d{2}$"
    id: str            # required, matches ID_PATTERN
    title: str         # required, non-empty
    phase_title: str   # required, non-empty, the title of the phase page without its icon and anchor
    phase_page: str    # required, non-empty, the page relative to the project root, with /
    sprint: str        # required, non-empty, such as "S15"
    epic: Optional[str] = None   # such as "E5.2 Tickets", an empty string is refused
    delivers: str      # required, non-empty, plain text, its Markdown links replaced by their labels
    where: str         # required, non-empty
    done_when: str     # required, non-empty, plain text
    prerequisites: List[str] = []   # distinct ticket IDs; None becomes []
# src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py, re-exported by its package:
# SEInvalidRoadmapTicketRowException, SERoadmapTicketRowInvalidDelivers, ...InvalidDoneWhen, ...InvalidEpic, ...InvalidId,
# ...InvalidPhasePage, ...InvalidPhaseTitle, ...InvalidPrerequisites, ...InvalidSprint, ...InvalidTitle, ...InvalidWhere

# src/hscaffold/model/ticket/draft/draft.py (keys read and written in kebab-case: "out-of-scope"; also accepted by field name)
class TicketDraft(BaseModel):
    delivers: str             # required, non-empty Markdown
    criteria: str             # required, non-empty Markdown
    sections: str = ""        # Markdown list of linked specification sections, each with a quote
    out_of_scope: str = ""    # Markdown
    assumptions: List[str] = []   # non-empty strings; None becomes []
# src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py, re-exported by its package:
# SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, ...InvalidCriteria, ...InvalidDelivers, ...InvalidOutOfScope, ...InvalidSections

# src/hscaffold/model/plan/answer/answer.py
class PlanAnswer(BaseModel):
    tasks: List[PlanTask]         # required, non-empty; each item a PlanTask or a dictionary that is one
    assumptions: List[str] = []   # non-empty strings; None becomes []
# src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py, re-exported by its package:
# SEInvalidPlanAnswerException, SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks (its cause names the task's id, or its position, and the refusal of PlanTask)
~~~~

### <a id="k17"></a>K17: Write the specification item index and the ticket check

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K04](#k04) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/item/__init__.py`
- `src/hscaffold/module/ticket/opening/item/index.py`
- `src/hscaffold/module/ticket/opening/check/__init__.py`
- `src/hscaffold/module/ticket/opening/check/check.py`

**Done when:** `uv run pytest tests/module/ticket/opening/item tests/module/ticket/opening/check tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the two classes that keep a ticket to what the specifications state, so that the tests of K04 pass.

`SpecItemIndex` finds the IDs a text cites and the page of each. A page's file name starts with its ID in lower case (`uc-f5-01-...`, `d41-...`); an `NFR-` ID is written inside a page of `05-non-functional/`. Read the tree once and keep it.

`TicketCheck` gives the problems of a `TICKET.md`: a missing section, a relative link whose target does not exist, an ID no page holds, and no link to a specification page outside the roadmap. It returns the problems and raises nothing: the callers decide. It must not depend on the specification checks of T3.07, whose interface is not known yet.

Specifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (steps 3 and 6), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md) (Format and validation), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/item/index.py
class SpecItemIndex:
    ITEM: ClassVar[Pattern[str]]   # UC|FL|BR|E|S|REQ|I-(F<n>|T<nn>)-<nn>, NFR-<WORD>-<nn>, D<n>, Q<n>, as whole words
    TEMPLATES_FOLDER: ClassVar[str] = "_templates"
    NON_FUNCTIONAL_FOLDER: ClassVar[str] = "05-non-functional"
    specs: Path
    def __init__(self, specs: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None   # specs: the specifications folder, which may be absent
    def cited(self, text: str) -> List[str]   # the IDs a text cites, once each, in order, "X to Y" ranges of one prefix and owner expanded
    def page(self, item: str) -> Optional[Path]   # the page of an ID, None when no page holds it
    def missing(self, items: List[str]) -> List[str]   # the IDs with no page, in order

# src/hscaffold/module/ticket/opening/check/check.py
class TicketCheck:
    SECTIONS: ClassVar[Tuple[str, ...]] = ("## Roadmap", "## What it delivers", "## Specifications", "## Acceptance criteria", "## Out of scope")
    ROADMAP_FOLDER: ClassVar[str] = "00-vision/roadmap"   # below the specifications folder
    specs: Path
    index: SpecItemIndex
    def __init__(self, specs: Path, index: Optional[SpecItemIndex] = None, logger: Optional[Logger] = None) -> None
    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]   # one sentence per problem, empty when sound; links are resolved from folder, the ticket's folder; specs=False checks the sections and the links only
~~~~

### <a id="k18"></a>K18: Write the progress file of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K20](#k20), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/progress/__init__.py`
- `src/hscaffold/module/ticket/opening/progress/file.py`

**Done when:** `uv run pytest tests/module/ticket/opening/progress tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

Write the one class that reads and writes a ticket's `PROGRESS.md`, so that the tests of K05 pass: the header, the assumptions and the events. Read and write through `hscaffold.managed.text.file.TextFile`, so that the bytes are the same on every system, and keep what a person wrote elsewhere in the file.

Its folder is named `progress/`, and it is not the live report of `src/hscaffold/orchestrator/progress/`, which it does not touch.

Specifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (Files written), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (Files written), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/progress/file.py
class TicketProgressFile:
    FILE_NAME: ClassVar[str] = "PROGRESS.md"
    HEADER: ClassVar[str] = "# Progress of {ticket}"   # ticket is the name of the ticket's folder
    ASSUMPTIONS: ClassVar[str] = "## Assumptions"
    EVENTS: ClassVar[str] = "## Events"
    folder: Path
    path: Path   # folder / FILE_NAME
    def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def create(self) -> None   # writes the header line and nothing else; does nothing when the file exists
    def assumptions(self) -> List[str]   # [] when the file or the section is absent
    def add_assumptions(self, assumptions: List[str]) -> None   # one "- &lt;text>" line each, none twice; a line break inside a text becomes a space
    def events(self) -> List[str]   # the texts, oldest first, without their time
    def add_event(self, text: str, moment: Optional[datetime] = None) -> None   # "- &lt;UTC time as 2026-12-15T10:00:00Z> &lt;text>", now when moment is None

### <a id="k16"></a>K16: Write the roadmap reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K14](#k14), [K15](#k15) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/roadmap/__init__.py`
- `src/hscaffold/module/ticket/opening/roadmap/roadmap.py`

**Done when:** `uv run pytest tests/module/ticket/opening/roadmap tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the class that reads a ticket's row from the phase pages of the roadmap and its prerequisites from the ticket graph, so that the tests of K03 pass.

- Read the pages through `TextFile`, so that line ends and the byte order mark do not count. Split a table line on the `|` that are not escaped.
- The sprint is the one of the `### <a id="s<nn>"></a>S<nn>: ...` heading above the row. The phase title is the H1 without its leading icon. The epic is the row of the epic table whose ticket cell holds the ID, its `X to Y` ranges expanded inside one phase.
- Replace each Markdown link by its label: the links are relative to the phase page and would be wrong in the ticket. The IDs stay in the text.
- The nearest IDs of an unknown ticket come from `difflib.get_close_matches`.

The real pages to read as examples are the [P5 page](docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) and the [ticket graph](docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json).

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (step 2, error flow 1), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/roadmap/roadmap.py
class Roadmap:
    PHASES_FOLDER: ClassVar[str] = "docs/specs/00-vision/roadmap/phases"
    GRAPH_FILE: ClassVar[str] = "gantt/ticket-graph.json"   # {"tickets": {"T1.01": {"deps": [...], "sprint": "S01", ...}}}
    NEAREST_MAX: ClassVar[int] = 3
    root: Path
    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def ids(self) -> List[str]   # the IDs that have a row in a phase page, sorted
    def find(self, ticket_id: str) -> RoadmapTicketRow   # raises SETicketUnknown, SETicketRoadmapUnreadable
# A row is a table line of exactly four cells whose first cell starts with the ID then a space and the title. Pages are PHASES_FOLDER/*.md, sorted.

# Uses hscaffold.model.ticket.row.row.RoadmapTicketRow with the fields
#   id, title, phase_title, phase_page, sprint, epic: Optional[str] ("E5.2 Tickets"), delivers, where, done_when, prerequisites: List[str]
#   phase_page is relative to the root with /; delivers, where and done_when hold the labels of their Markdown links, never the links.
# Uses hscaffold.module.ticket.exception.SETicketUnknown (cause "Unknown ticket <ID>.") and SETicketRoadmapUnreadable, both (cause, action).
~~~~

### <a id="k19"></a>K19: Write the agent call of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K14](#k14) | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/agent/__init__.py`
- `src/hscaffold/module/ticket/opening/agent/agent.py`

**Done when:** `uv run pytest tests/module/ticket/opening/agent tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the class through which the ticket module asks one agent, the ticket-writer or the planner, for a structured answer, so that the tests of K06 pass.

- The run is the one of T5.02: build the request with `AgentRunRequestBuilder` (`src/hscaffold/orchestrator/run/agent/request.py`), then `AgentRunFactory(adapter, request).create()` and `await run.execute()`, and read `run.result`. Never call the constructor of `AgentRun`, and start no process here.
- The engine writes the ticket and the plan itself, so both kinds run with the builder's `READ_ONLY_TOOLS`: `build` gives the ticket-writer editing tools, so replace them with `request.model_copy(update={"tools": ...})`.
- With no adapter given, load the adapters with `Toolset.adapters(config, AiToolScope.PROJECT, AiToolScope.PROJECT)` (`src/hscaffold/module/lifecycle/toolset/toolset.py`), which gives every tool in configuration order, and take the first.
- **Never log or quote the prompt or the answer**, only the ticket, the kind and the status.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (Adapters involved, AI involvement), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 4 and 5).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/agent/agent.py
class TicketAgent:
    TIMEOUT_S: ClassVar[int] = 1800
    root: Path
    adapter: Optional[AiToolAdapter]
    def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None
    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter   # the given adapter, else the one of the first tool of ai-tools; raises SETicketToolMissing when the list is empty
    async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str]) -> Dict[str, JsonValue]
        # fills the template, runs one agent of the kind in root with AgentTool.READ and AgentTool.SEARCH only and the kind's own tier, and returns its structured answer
        # raises SETicketAgentAnswerInvalid when the run's status is not done or the answer is no JSON object, SETicketPlaceholderMissing, and what AgentRun raises, unchanged

# Uses hscaffold.module.ticket.opening.placeholder.file.PlaceholderFile.fill(path: Path, values: Dict[str, str]) -> str, whose placeholders read {{name}}.
# Uses hscaffold.module.ticket.exception: SETicketAgentAnswerInvalid (exit 1), SETicketToolMissing (exit 2), SETicketPlaceholderMissing (exit 1), all (cause, action).
# Uses hscaffold.module.lifecycle.toolset.toolset.Toolset, hscaffold.orchestrator.run.agent.request.AgentRunRequestBuilder and hscaffold.orchestrator.run.agent.factory.factory.AgentRunFactory.
~~~~

### <a id="k21"></a>K21: Write the plan file, its page and its waves

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K14](#k14) | [K22](#k22), [K23](#k23), [K24](#k24) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/__init__.py`
- `src/hscaffold/module/ticket/plan/file.py`
- `src/hscaffold/module/ticket/plan/arrangement/__init__.py`
- `src/hscaffold/module/ticket/plan/arrangement/arrangement.py`
- `src/hscaffold/module/ticket/plan/page/__init__.py`
- `src/hscaffold/module/ticket/plan/page/page.py`

**Done when:** `uv run pytest tests/module/ticket/plan/test_file.py tests/module/ticket/plan/arrangement tests/module/ticket/plan/page tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the three classes that make and read `PLAN.md`, so that the tests of K08 pass.

- `PlanArrangement` uses `TaskGraph` (`src/hscaffold/orchestrator/graph/graph.py`), which refuses two tasks of one wave that own one file: catch `SEGraphFileShared`, whose `task_ids` hold the tasks in plan order, make the second depend on the first with `model_copy`, log the move and try again. Two tasks of one wave have no path between them, so that no cycle can appear. Every other refusal goes through.
- `PlanPage` renders the view. `.claude/scripts/bootstrap_harness/plans/rendering/plan_view.py` shows the same view in the bootstrap harness: take its escaping of table cells, Mermaid labels and fences as the example, write it new, and import nothing from it.
- `TicketPlanFile` is the one class that reads and writes the file. The json block is the only source of the graph: one array, the keys in kebab-case as `PlanTask` writes them, indented, non-ASCII letters kept. The status line is the very first line of the file. `current()` compares the text between the two markers with what the block renders now, so that an edited block is found.

Specifications: [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 6 and 7), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) (error flow 1), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/arrangement/arrangement.py
class PlanArrangement:
    AGENT_ROLES: ClassVar[Dict[str, AgentRole]]   # test-writer TESTS; implementer and frontend-implementer CODE; doc-writer OTHER: the only agents a plan may use
    def __init__(self, logger: Optional[Logger] = None) -> None
    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]   # TaskGraph(tasks, AGENT_ROLES).waves(); raises SEGraphError
    def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]
        # the tasks in plan order, a task that shares a file with an earlier one of its wave made to depend on it, and one sentence per move
        # ("K03 moved to a later wave: it shares <file> with K02."); raises every other SEGraphError

# src/hscaffold/module/ticket/plan/page/page.py
class PlanPage:
    def __init__(self, logger: Optional[Logger] = None) -> None
    def render(self, waves: List[List[PlanTask]]) -> str   # "## Waves" (table), "## Dependency graph" (one ```mermaid flowchart), "## Tasks" ("### <ID>: <title>" per task)

# src/hscaffold/module/ticket/plan/file.py
class TicketPlanFile:
    FILE_NAME: ClassVar[str] = "PLAN.md"
    AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    PUSH_PREFIX: ClassVar[str] = "**Push:**"
    VIEW_START: ClassVar[str] = "<!-- plan:view -->"
    VIEW_END: ClassVar[str] = "<!-- /plan:view -->"
    folder: Path
    path: Path   # folder / FILE_NAME
    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, page: Optional[PlanPage] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def exists(self) -> bool
    def write(self, title: str, tasks: List[PlanTask]) -> None   # AWAITING as the very first line, "# Plan of <folder name>: <title>", the view between its markers, then the tasks as one json array in a fenced json block inside <details>; raises SEGraphError and writes nothing then
    def tasks(self) -> List[PlanTask]   # read from the json block; raises SETicketPlanUnreadable (no file, not one json block, not JSON, a task refused, naming the task and the field)
    def waves(self) -> List[List[PlanTask]]   # of tasks(); raises SETicketPlanUnreadable, SEGraphError
    def approved(self) -> bool   # the status line is exactly APPROVED
    def push(self) -> str   # "-" with no push line, "AWAITING CODE REVIEW" or "APPROVED"
    def current(self) -> bool   # the text between the markers is what the json block renders; False when the graph of the block is invalid
    def void(self) -> None   # writes AWAITING in place of the status line

# PlanTask: hscaffold.model.plan.task.task; AgentRole: hscaffold.model.plan.enums; TaskGraph: hscaffold.orchestrator.graph.graph; SEGraphError and its subclasses: hscaffold.orchestrator.exception; SETicketPlanUnreadable: hscaffold.module.ticket.exception.
~~~~

### <a id="k29"></a>K29: Write the README of the ticket models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/ticket/README.md`
- `src/hscaffold/model/ticket/.graphify/graph.svg`
- `src/hscaffold/model/ticket/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/ticket` prints nothing.

**Brief:**

Write the README of the new package of the ticket models, in the shape of the `readme` skill (`.claude/skills/readme/`) and of `src/hscaffold/model/rule/README.md`, and draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/ticket`.

Explain from the code the two models it holds, the row of the roadmap and the draft of the ticket-writer: their fields, their rules, their exceptions, and who reads them, the ticket module. Say that the plan's own models are in `src/hscaffold/model/plan/`. State only what the code does.

Specifications: [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md).

### <a id="k20"></a>K20: Write the opening of a ticket and its template

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K14](#k14), [K15](#k15), [K16](#k16), [K17](#k17), [K18](#k18), [K19](#k19) | [K25](#k25), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/template/__init__.py`
- `src/hscaffold/module/ticket/opening/template/template.py`
- `src/hscaffold/module/ticket/opening/template/ticket.md`
- `src/hscaffold/module/ticket/opening/template/ticket-writer.md`
- `src/hscaffold/module/ticket/opening/opening.py`

**Done when:** `uv run pytest tests/module/ticket/opening tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the flow of `hscaffold ticket open`, its page template and the prompt of the ticket-writer, so that the tests of K07 pass.

The order of `open`: the ID, the configuration, the roadmap row, then an existing `TICKET.md` that passes its check (print the two lines, write nothing, start no agent), then the items the row's `delivers` and `done_when` cite (any with no page raises `SETicketItemUnknown`, before any agent starts and with nothing written), then the agent, the draft (`TicketDraft.model_validate`, whose refusals become `SETicketAgentAnswerInvalid`), the rendered page, its check, and last the files.

- The engine writes the links of the roadmap and of the items itself, relative to the ticket's folder and with `/`: the agent writes only the prose of the sections.
- A text that fails the check is written as `TICKET.md.rejected` in the ticket's folder, so that its links still resolve, and `TICKET.md` is never left half written. An existing `TICKET.md` that fails the check is kept the same way before a sound one replaces it.
- With `modules.specs` false, no item is looked up, the ticket links its roadmap page only, the check runs with `specs=False` and `NO_SPECS` is recorded.
- `PROGRESS.md` is created with its header, then the assumptions are added.

The prompt tells the agent to read the specifications, to state nothing they and the roadmap do not state, to give the most conservative option as an assumption for what they do not answer, to write no file, and to answer with one JSON object and nothing else: `delivers`, `criteria` (the done-when plus the Given, When, Then criteria of the use cases and rules, each linked), `sections` (only when the row names no item: the sections that settle the ticket, each linked with one line quoting it), `out-of-scope`, `assumptions`. Links are relative to `docs/tickets/<ID>/`.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/template/template.py, with ticket.md (the page) and ticket-writer.md (the prompt) beside it
class TicketTemplate:
    PAGE_FILE: ClassVar[str] = "ticket.md"
    PROMPT_FILE: ClassVar[str] = "ticket-writer.md"   # its first line is "Agent: ticket-writer"; its placeholders: ticket, title, delivers, where, done-when, items, specs-folder
    def __init__(self, placeholder: Optional[PlaceholderFile] = None, logger: Optional[Logger] = None) -> None
    def prompt_path(self) -> Path
    def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str
        # items: each ID with its link relative to the ticket's folder; the sections of the page, in order:
        # "# <ID>: <title>", "## Roadmap" (phase, sprint, epic, where, prerequisites or none), "## What it delivers", "## Specifications" ("- [<ID>](<link>)" per item, then draft.sections),
        # "## Acceptance criteria" (the done-when of the roadmap, then draft.criteria), "## Out of scope" (draft.out_of_scope, or none)

# src/hscaffold/module/ticket/opening/opening.py
class TicketOpening(TicketFlow):
    FILE_NAME: ClassVar[str] = "TICKET.md"
    REJECTED_NAME: ClassVar[str] = "TICKET.md.rejected"   # in the ticket's folder
    NO_SPECS: ClassVar[str] = "The specs module is off, so the ticket links its roadmap row only."   # the assumption recorded then
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
    async def open(self, ticket_id: str) -> ExitCode
        # ExitCode.SUCCESS, after printing two lines on the console: the path of TICKET.md relative to the root, then "hscaffold ticket plan <ID>"
        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketRoadmapUnreadable, SETicketItemUnknown (names every ID with no page),
        # SETicketUnspecified (no item in the row and no specification link in draft.sections), SETicketAgentAnswerInvalid (the draft is refused), SETicketCheckFailed (its cause lists each problem)

# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).
# RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where, done_when, prerequisites.
# TicketDraft (hscaffold.model.ticket.draft.draft): delivers, criteria, sections = "", out_of_scope = "" (key "out-of-scope"), assumptions = [].
# TicketCheck(specs: Path).problems(text: str, folder: Path, specs: bool = True) -> List[str] (hscaffold.module.ticket.opening.check.check).
# The exceptions are in hscaffold.module.ticket.exception.
~~~~

### <a id="k22"></a>K22: Write the held files and the planner's facts

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K15](#k15), [K21](#k21) | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/holding/__init__.py`
- `src/hscaffold/module/ticket/plan/holding/holding.py`
- `src/hscaffold/module/ticket/plan/fact/__init__.py`
- `src/hscaffold/module/ticket/plan/fact/facts.py`

**Done when:** `uv run pytest tests/module/ticket/plan/holding tests/module/ticket/plan/fact tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the two classes that gather, by script and never by a model, what the planner must know before it plans, so that the tests of K09 pass.

- `TicketHolding` reads the plans of the other tickets. It only informs: the start rule that holds a run is T5.11's, and nothing is refused here. A plan that cannot be read is logged at `WARNING` and skipped.
- `PlannerFacts` writes `tests-evidences/planner-facts.md` from the holdings, the folders of the row's `where` and the plans of the prerequisites, whose pinned interfaces are copied as they are. The language packs declare no folder limit yet, so the file gives the number of files of each folder and no verdict. The same inputs give the same bytes: no time in the file, everything sorted.

Specifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 3, error flow 5), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/holding/holding.py
class TicketHolding:
    tickets: Path   # the folder of the tickets
    def __init__(self, tickets: Path, logger: Optional[Logger] = None) -> None
    def held(self, ticket_id: str) -> Dict[str, List[str]]   # each other open ticket, sorted, with the sorted files its plan lists; open: it has a PLAN.md whose push() is not "APPROVED"
    def holders(self, ticket_id: str, files: List[str]) -> List[str]   # "T1.02 (<file>, <file>)" per other open ticket that holds one of the files

# src/hscaffold/module/ticket/plan/fact/facts.py
class PlannerFacts:
    FILE_NAME: ClassVar[str] = "tests-evidences/planner-facts.md"
    root: Path
    tickets: Path
    def __init__(self, root: Path, tickets: Path, holding: Optional[TicketHolding] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None
    def write(self, row: RoadmapTicketRow) -> Path   # writes <tickets>/<ID>/tests-evidences/planner-facts.md and gives its path
        # sections: "## Open tickets", "## Shared files", "## Folders", "## Prerequisites"; an empty section says "None."

# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask] (raises SETicketPlanUnreadable), push() -> str ("-", "AWAITING CODE REVIEW" or "APPROVED").
# Uses RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where (paths between backticks, separated by commas), done_when, prerequisites: List[str].
~~~~

### <a id="k23"></a>K23: Write the plan view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K10](#k10), [K21](#k21) | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/screen/__init__.py`
- `src/hscaffold/module/ticket/plan/screen/screen.py`

**Done when:** `uv run pytest tests/module/ticket/plan/screen tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the plan view of S-F5-02, so that the tests of K10 pass. Everything goes through `TerminalConsole`, as `src/hscaffold/module/rule/check/report_screen.py` does: pad the columns of the tasks as lines, since the console's table has two columns only, and take the width from `console.probe.width()`, `None` meaning no limit.

The status is always a word. The header uses the command name `ticket`, which has its icon in the theme. The line that names the approval writes it exactly as the person must type it. The screen asks nothing and changes nothing.

Specifications: [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 8), [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-07](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/screen/screen.py
class PlanScreen:
    COMMAND: ClassVar[str] = "ticket"
    NARROW_COLS_MAX: ClassVar[int] = 79   # at this width or less, two lines per task
    EMPTY: ClassVar[str] = "No plan yet. Run: hscaffold ticket plan {ticket}"
    STALE: ClassVar[str] = "STALE: render again before approving"
    console: TerminalConsole
    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def show(self, ticket_id: str, title: str, plan: TicketPlanFile, location: str, held_by: List[str], assumptions: List[str]) -> None
        # location: the path of PLAN.md relative to the project root, with /
        # prints in order: the header "Plan of <ID> <title>", "Plan: AWAITING APPROVAL|APPROVED   Push: <plan.push()>", STALE when plan.current() is false,
        # the waves ("Wave 1", then per task its ID, agent, title, "after <IDs>" when it has dependencies, and its files), "<n> tasks, <m> waves, up to <k> agents at once. Held by: <holders, or nothing>.",
        # "Assumptions: none." or one line per assumption, "To approve: set the line `**Plan:** 🟢 Approved` in <location>", "Then run: hscaffold ticket run <ID>"
        # the two last lines only while the plan awaits approval; raises SETicketPlanUnreadable, SEGraphError

# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, waves() -> List[List[PlanTask]], approved() -> bool, push() -> str ("-", "AWAITING CODE REVIEW" or "APPROVED"), current() -> bool; its first line is "**Plan:** 🟡 Awaiting approval" or "**Plan:** 🟢 Approved".
# Uses OrchestratorConfig().max_agents (hscaffold.model.config.orchestrator.config).
~~~~

### <a id="k24"></a>K24: Write the approval gate

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K11](#k11), [K14](#k14), [K18](#k18), [K21](#k21) | [K26](#k26), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/approval/__init__.py`
- `src/hscaffold/module/ticket/plan/approval/gate.py`

**Done when:** `uv run pytest tests/module/ticket/plan/approval tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the gate that `hscaffold ticket run` meets first, so that the tests of K11 pass. `check` is what the run of T5.07 will call before it builds anything; `answer` is what the command shows until then: the gate, then a plain refusal, since running a plan is not built by this ticket.

The gate never writes the approval: only a person does. It writes the status line in one case, back to awaiting approval, when the json block of an approved plan no longer matches its view. The approval event holds its time and no name: who may approve and who did belong to the team tickets.

Specifications: [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) (Lifecycle).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/approval/gate.py
class PlanApprovalGate(TicketFlow):
    APPROVED_EVENT: ClassVar[str] = "Plan approved"
    VOID_EVENT: ClassVar[str] = "Approval void: the plan changed after its view was written"
    NOT_BUILT: ClassVar[str] = "The plan of {ticket} is approved, but running a plan is not available yet: nothing was built."
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def check(self, ticket_id: str) -> None   # passes for an approved and current plan, and records APPROVED_EVENT unless it is the latest of the two events
        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale (after void() and VOID_EVENT), SETicketPlanUnreadable
    def answer(self, ticket_id: str) -> ExitCode   # check(), then prints NOT_BUILT and returns ExitCode.FAILURE; builds nothing

# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).
# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, approved() -> bool, current() -> bool, void() -> None; its first line is "**Plan:** 🟡 Awaiting approval" or "**Plan:** 🟢 Approved".
# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), events() -> List[str], add_event(text: str, moment: Optional[datetime] = None) -> None.
# The exceptions are in hscaffold.module.ticket.exception, all with exit code 1 for a plan that cannot run.
~~~~

### <a id="k25"></a>K25: Write the planning of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K12](#k12), [K20](#k20), [K22](#k22), [K23](#k23) | [K26](#k26), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/planning.py`
- `src/hscaffold/module/ticket/plan/template/planner.md`

**Done when:** `uv run pytest tests/module/ticket/plan tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.

**Brief:**

~~~~text
Write the flow of `hscaffold ticket plan` and the prompt of the planner, so that the tests of K12 pass.

The order of `plan`: the ID and the configuration; `TicketOpening.open` when there is no `TICKET.md`; its check with `TicketCheck` (`specs` from `modules.specs`); an existing plan (approved: refuse and say why, awaiting: show it and stop); the facts with `PlannerFacts.write`; the planner with `TicketAgent.ask(config, AgentKind.PLANNER, ...)`; `PlanAnswer.model_validate`, then `PlanArrangement.arrange`; `TicketPlanFile.write`; the events and the assumptions in `PROGRESS.md`; the plan view with `PlanScreen.show`, its holders from `TicketHolding.holders` and its assumptions from `TicketProgressFile.assumptions`. The title comes from `Roadmap.find`.

- An answer that is no structured answer, that `PlanAnswer` refuses or whose graph `SEGraphError` refuses is sent back once, with the refusal in the `problem` placeholder. The second refusal raises `SETicketPlanInvalid` from it. Errors of the AI tool itself are never retried.
- Nothing is written to `PLAN.md` before the graph is valid, and the flow ends after the view: it runs no task of the plan.

The prompt tells the planner to start from the facts file and not to search for them again, then to read `TICKET.md` and the specifications it links; to write no file; small tasks of one concern, tests first with each code task depending on its tests, a file owned by one task per wave, the same interface text pinned for the tests and the code, a brief that links the pages it applies and stands alone; only the agents listed; the most conservative option as an assumption for what the specifications do not answer; and to answer with the one JSON object of the interface and nothing else.

Out of scope here: the claim of the ticket (T5.23), the plan questions (T5.22), groups (T5.11) and `--replace`.

Specifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md).

Interface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/planning.py, with template/planner.md (the prompt) in the plan folder
class TicketPlanning(TicketFlow):
    PROMPT_FILE: ClassVar[str] = "template/planner.md"   # its first line is "Agent: planner"; its placeholders: ticket, title, ticket-file, facts-file, agents, problem ("none" the first time)
    ANSWERS_MAX: ClassVar[int] = 2   # an invalid answer is sent back once
    WRITTEN_EVENT: ClassVar[str] = "Plan written: {tasks} tasks, {waves} waves"
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None
    async def plan(self, ticket_id: str) -> ExitCode
        # ExitCode.SUCCESS once the plan view is printed, for a new plan and for one that already awaits approval (shown, unchanged, no agent started)
        # opens the ticket first when it has no TICKET.md
        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketCheckFailed (TICKET.md fails its check), SETicketPlanApproved (an approved plan is never replaced),
        # SETicketPlanInvalid (the last answer is refused, its cause holding the refusal with the task and the field), and what the agent run raises, unchanged
# The planner answers one JSON object: {"tasks": [{"id", "title", "agent", "depends-on", "files", "brief", "done-when", "covers", "interface"}], "assumptions": [str]}.
# The ticket-writer answers one JSON object: {"delivers", "criteria", "sections", "out-of-scope", "assumptions"}.

# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).
# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask], waves() -> List[List[PlanTask]], approved() -> bool.
# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), assumptions() -> List[str], events() -> List[str].
# The exceptions are in hscaffold.module.ticket.exception.
~~~~

### <a id="k26"></a>K26: Write the ticket command and register it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K13](#k13), [K20](#k20), [K24](#k24), [K25](#k25) | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/ticket/__init__.py`
- `src/hscaffold/command/ticket/ticket.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command tests/module/ticket tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass, and `uv run hscaffold ticket --help` lists `open`, `plan` and `run`.

**Brief:**

~~~~text
Write the command group `hscaffold ticket` with `open`, `plan` and `run`, and register it in `HscaffoldCommand.application()`, so that the tests of K13 pass. Follow `src/hscaffold/command/rule/rule.py`: no logic, one call to a module per method, `asyncio.run` for the two coroutines, then `_leave`.

The command is in a folder of its own, because the `command` folder already holds its five Python files. The methods are named `open_ticket`, `plan_ticket` and `run_ticket`, since a method named `run` belongs to a runnable; the sub-commands keep the names of the specification. Update the `Returns:` of `application()`, and change nothing else in `hscaffold.py`.

Specifications: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [repository layout](docs/specs/03-technical/repository-layout.md).

Interface (the tests and the code meet on it): # src/hscaffold/command/ticket/ticket.py
class TicketCommand(LifecycleCommand):
    NAME: ClassVar[str] = "ticket"
    HELP: ClassVar[str] = "Open a ticket of the roadmap, plan it and run its approved plan."
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]   # the bound plan_ticket
    def register(self, app: typer.Typer) -> None   # adds the group "ticket" with the sub-commands "open", "plan" and "run"
    def open_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket open ID
    def plan_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket plan ID
    def run_ticket(self, ctx: typer.Context, ticket_id: str) -> None    # hscaffold ticket run ID
# Each takes the one argument ID, calls its module with the project root (_roots().project) and ends with _leave(ctx, code).
# HscaffoldCommand.application() (src/hscaffold/command/hscaffold.py) registers TicketCommand().

# The modules called:
# hscaffold.module.ticket.opening.opening.TicketOpening(root: Path).open(ticket_id: str) -> ExitCode, a coroutine
# hscaffold.module.ticket.plan.planning.TicketPlanning(root: Path).plan(ticket_id: str) -> ExitCode, a coroutine
# hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate(root: Path).answer(ticket_id: str) -> ExitCode
# Exceptions of hscaffold.module.ticket.exception: SETicketItemUnknown (exit 1), SETicketPlanNotApproved (exit 1), SETicketUnknown (exit 2), SETicketIdInvalid (exit 2).
# The ticket-writer answers {"delivers", "criteria", "sections", "out-of-scope", "assumptions"}; the planner answers {"tasks": [{"id", "title", "agent", "depends-on", "files", "brief", "done-when", "covers", "interface"}], "assumptions"}.
~~~~

### <a id="k27"></a>K27: Write the README of the ticket module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K24](#k24), [K25](#k25) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/module/ticket/.graphify/graph.svg`
- `src/hscaffold/module/ticket/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Replace the six-line README of the ticket module by a full one, in the shape of the `readme` skill (`.claude/skills/readme/`) and of `src/hscaffold/module/rule/README.md`, then draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.

Explain from the code: how a ticket is opened (the roadmap row, the cited items, the ticket-writer, the check, `TICKET.md` and `PROGRESS.md`), how it is planned (the facts, the planner's structured answer, the one retry, the waves, `PLAN.md`, the view), and the approval gate, with a Mermaid diagram of the two flows, the files each class owns, the exceptions with their exit codes, and what comes in later tickets (the run, the done check, the review, the finish, the groups, the claim, the plan questions). State only what the code does.

Specifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md).

### <a id="k28"></a>K28: Update the README of the commands

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K26](#k26) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`
- `src/hscaffold/command/.graphify/graph.svg`
- `src/hscaffold/command/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Add the `ticket` group to the README of the commands and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.

Change the places that list the commands: the status note (`ticket` is no longer a command of a later phase; `open`, `plan` and the approval gate of `run` are built by T5.06, and the run itself comes with T5.07), the table of what it delivers, the Mermaid diagram, a numbered section on the ticket group with its three sub-commands, the module each calls and its exit codes (`0`, `1` for a failed check or a plan that cannot run, `2` for an unknown ticket or an invalid input), the structure tree, the usage block, the paragraph of the graph and the related pages. Keep the rest as it is.

Specifications: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Write the tests of the ticket errors, base flow and placeholder file",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/exception/test_ticket_errors.py",
      "tests/module/ticket/test_flow.py",
      "tests/module/ticket/opening/placeholder/test_file.py"
    ],
    "brief": "Write the tests of the foundation of the ticket module, before its code, against the pinned interface only.\n\nCover:\n- every exception is an `SETicketError`, keeps its cause and action, and has the pinned exit code (parametrise);\n- `harness()` returns the configuration of a valid `harness.yaml`, raises `SETicketConfigRefused` when it is missing or invalid, and `SETicketModuleOff` when `modules.tickets` is false;\n- `ticket_id()` strips a valid ID and refuses a bad one; `folder()` and `relative()` give the right paths, always with `/`;\n- `PlaceholderFile.fill` replaces each placeholder in one pass (a value that itself holds `{{x}}` is not expanded again) and raises `SETicketPlaceholderMissing` naming a placeholder with no value.\n\nA valid `harness.yaml` for the tests is the `HARNESS_YAML` text of `tests/command/rule/test_rule.py`, with `modules: {tickets: true}`. Build projects in `tmp_path`, use no mock.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) (exit codes 1 and 2), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md). Rules: `AGENT.md`, Tests: one `Test<Subject>` class per file, no `__init__.py` in `tests/`.\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/exception/ticket_errors.py, re-exported by hscaffold.module.ticket.exception\n# Every exception takes (cause: str, action: str), as SEError does.\nclass SETicketError(SEError): EXIT_CODE = ExitCode.FAILURE   # base of the family\n# The subclasses of SETicketError, sorted by name, with their EXIT_CODE:\n# SETicketAgentAnswerInvalid FAILURE, SETicketCheckFailed FAILURE, SETicketConfigRefused USAGE, SETicketIdInvalid USAGE,\n# SETicketItemUnknown FAILURE, SETicketModuleOff USAGE, SETicketPlaceholderMissing FAILURE, SETicketPlanApproved FAILURE,\n# SETicketPlanInvalid FAILURE, SETicketPlanMissing FAILURE, SETicketPlanNotApproved FAILURE, SETicketPlanStale FAILURE,\n# SETicketPlanUnreadable FAILURE, SETicketRoadmapUnreadable FAILURE, SETicketToolMissing USAGE, SETicketUnknown USAGE,\n# SETicketUnspecified FAILURE\n\n# src/hscaffold/module/ticket/flow.py\nclass TicketFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    root: Path\n    console: TerminalConsole\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def harness(self) -> HarnessConfig   # raises SETicketConfigRefused (missing, unreadable or invalid file), SETicketModuleOff (modules.tickets is false)\n    def ticket_id(self, text: str) -> str   # the stripped ID; raises SETicketIdInvalid\n    def folder(self, ticket_id: str) -> Path   # <root>/docs/tickets/<ID>\n    def relative(self, path: Path) -> str   # path relative to root, written with /\n\n# src/hscaffold/module/ticket/opening/placeholder/file.py\nclass PlaceholderFile:\n    PLACEHOLDER: ClassVar[Pattern[str]]   # {{name}}, name in kebab-case, spaces allowed inside the braces\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def fill(self, path: Path, values: Dict[str, str]) -> str   # one pass; raises SETicketPlaceholderMissing naming the placeholder that has no value",
    "done_when": "`uv run ruff check tests/module/ticket` and `uv run pytest tests/convention -n 2` pass, and the three test files fail only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/exception/ticket_errors.py, re-exported by hscaffold.module.ticket.exception\n# Every exception takes (cause: str, action: str), as SEError does.\nclass SETicketError(SEError): EXIT_CODE = ExitCode.FAILURE   # base of the family\n# The subclasses of SETicketError, sorted by name, with their EXIT_CODE:\n# SETicketAgentAnswerInvalid FAILURE, SETicketCheckFailed FAILURE, SETicketConfigRefused USAGE, SETicketIdInvalid USAGE,\n# SETicketItemUnknown FAILURE, SETicketModuleOff USAGE, SETicketPlaceholderMissing FAILURE, SETicketPlanApproved FAILURE,\n# SETicketPlanInvalid FAILURE, SETicketPlanMissing FAILURE, SETicketPlanNotApproved FAILURE, SETicketPlanStale FAILURE,\n# SETicketPlanUnreadable FAILURE, SETicketRoadmapUnreadable FAILURE, SETicketToolMissing USAGE, SETicketUnknown USAGE,\n# SETicketUnspecified FAILURE\n\n# src/hscaffold/module/ticket/flow.py\nclass TicketFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    root: Path\n    console: TerminalConsole\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def harness(self) -> HarnessConfig   # raises SETicketConfigRefused (missing, unreadable or invalid file), SETicketModuleOff (modules.tickets is false)\n    def ticket_id(self, text: str) -> str   # the stripped ID; raises SETicketIdInvalid\n    def folder(self, ticket_id: str) -> Path   # <root>/docs/tickets/<ID>\n    def relative(self, path: Path) -> str   # path relative to root, written with /\n\n# src/hscaffold/module/ticket/opening/placeholder/file.py\nclass PlaceholderFile:\n    PLACEHOLDER: ClassVar[Pattern[str]]   # {{name}}, name in kebab-case, spaces allowed inside the braces\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def fill(self, path: Path, values: Dict[str, str]) -> str   # one pass; raises SETicketPlaceholderMissing naming the placeholder that has no value",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Write the tests of the ticket row, ticket draft and plan answer models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/ticket/row/test_row.py",
      "tests/model/ticket/draft/test_draft.py",
      "tests/model/plan/answer/test_answer.py"
    ],
    "brief": "Write the tests of three Pydantic models, before their code, against the pinned interface only.\n\nEach model gets one `Test<Model>` class with the six tests of `AGENT.md`: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values` (parametrised, each with its specific exception), `test_rejects_unknown_keys` and `test_round_trip`. Add for `PlanAnswer`: a task with an empty `brief`, and one with no file, are refused with `SEPlanAnswerInvalidTasks` whose cause names the task ID and the field (UC-F5-02, acceptance criterion 9). Add for `TicketDraft`: the kebab-case key `out-of-scope` is read and written.\n\nThe existing `PlanTask` is in `src/hscaffold/model/plan/task/task.py` and its tests in `tests/model/plan/task/` show the style.\n\nSpecifications: [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).\n\nInterface (the tests and the code meet on it): # Every model: Pydantic BaseModel, extra=\"forbid\", frozen=True, a Field(description=...) and a mode=\"before\" validator per field.\n# Every exception of a model subclasses its base, which subclasses SEInvalidModelException, and takes (cause, action).\n\n# src/hscaffold/model/ticket/row/row.py\nclass RoadmapTicketRow(BaseModel):\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    id: str            # required, matches ID_PATTERN\n    title: str         # required, non-empty\n    phase_title: str   # required, non-empty, the title of the phase page without its icon and anchor\n    phase_page: str    # required, non-empty, the page relative to the project root, with /\n    sprint: str        # required, non-empty, such as \"S15\"\n    epic: Optional[str] = None   # such as \"E5.2 Tickets\", an empty string is refused\n    delivers: str      # required, non-empty, plain text, its Markdown links replaced by their labels\n    where: str         # required, non-empty\n    done_when: str     # required, non-empty, plain text\n    prerequisites: List[str] = []   # distinct ticket IDs; None becomes []\n# src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py, re-exported by its package:\n# SEInvalidRoadmapTicketRowException, SERoadmapTicketRowInvalidDelivers, ...InvalidDoneWhen, ...InvalidEpic, ...InvalidId,\n# ...InvalidPhasePage, ...InvalidPhaseTitle, ...InvalidPrerequisites, ...InvalidSprint, ...InvalidTitle, ...InvalidWhere\n\n# src/hscaffold/model/ticket/draft/draft.py (keys read and written in kebab-case: \"out-of-scope\"; also accepted by field name)\nclass TicketDraft(BaseModel):\n    delivers: str             # required, non-empty Markdown\n    criteria: str             # required, non-empty Markdown\n    sections: str = \"\"        # Markdown list of linked specification sections, each with a quote\n    out_of_scope: str = \"\"    # Markdown\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py, re-exported by its package:\n# SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, ...InvalidCriteria, ...InvalidDelivers, ...InvalidOutOfScope, ...InvalidSections\n\n# src/hscaffold/model/plan/answer/answer.py\nclass PlanAnswer(BaseModel):\n    tasks: List[PlanTask]         # required, non-empty; each item a PlanTask or a dictionary that is one\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py, re-exported by its package:\n# SEInvalidPlanAnswerException, SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks (its cause names the task's id, or its position, and the refusal of PlanTask)",
    "done_when": "`uv run ruff check tests/model/ticket tests/model/plan/answer` and `uv run pytest tests/convention -n 2` pass, and the three test files fail only because the modules of the interface do not exist yet.",
    "interface": "# Every model: Pydantic BaseModel, extra=\"forbid\", frozen=True, a Field(description=...) and a mode=\"before\" validator per field.\n# Every exception of a model subclasses its base, which subclasses SEInvalidModelException, and takes (cause, action).\n\n# src/hscaffold/model/ticket/row/row.py\nclass RoadmapTicketRow(BaseModel):\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    id: str            # required, matches ID_PATTERN\n    title: str         # required, non-empty\n    phase_title: str   # required, non-empty, the title of the phase page without its icon and anchor\n    phase_page: str    # required, non-empty, the page relative to the project root, with /\n    sprint: str        # required, non-empty, such as \"S15\"\n    epic: Optional[str] = None   # such as \"E5.2 Tickets\", an empty string is refused\n    delivers: str      # required, non-empty, plain text, its Markdown links replaced by their labels\n    where: str         # required, non-empty\n    done_when: str     # required, non-empty, plain text\n    prerequisites: List[str] = []   # distinct ticket IDs; None becomes []\n# src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py, re-exported by its package:\n# SEInvalidRoadmapTicketRowException, SERoadmapTicketRowInvalidDelivers, ...InvalidDoneWhen, ...InvalidEpic, ...InvalidId,\n# ...InvalidPhasePage, ...InvalidPhaseTitle, ...InvalidPrerequisites, ...InvalidSprint, ...InvalidTitle, ...InvalidWhere\n\n# src/hscaffold/model/ticket/draft/draft.py (keys read and written in kebab-case: \"out-of-scope\"; also accepted by field name)\nclass TicketDraft(BaseModel):\n    delivers: str             # required, non-empty Markdown\n    criteria: str             # required, non-empty Markdown\n    sections: str = \"\"        # Markdown list of linked specification sections, each with a quote\n    out_of_scope: str = \"\"    # Markdown\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py, re-exported by its package:\n# SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, ...InvalidCriteria, ...InvalidDelivers, ...InvalidOutOfScope, ...InvalidSections\n\n# src/hscaffold/model/plan/answer/answer.py\nclass PlanAnswer(BaseModel):\n    tasks: List[PlanTask]         # required, non-empty; each item a PlanTask or a dictionary that is one\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py, re-exported by its package:\n# SEInvalidPlanAnswerException, SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks (its cause names the task's id, or its position, and the refusal of PlanTask)",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Write the tests of the roadmap reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/roadmap/helpers.py",
      "tests/module/ticket/opening/roadmap/test_roadmap.py"
    ],
    "brief": "Write the tests of the reader of the roadmap, before its code, against the pinned interface only.\n\nBuild a small roadmap in `tmp_path` (the builder goes in `helpers.py`) with the shape of this repository's [P5 page](docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) and [ticket graph](docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json): an H1, an epic table whose ticket cell reads `13: T1.01 to T1.05, T1.07`, a `### <a id=\"s01\"></a>S01: ...` heading, then a four-column table `| Ticket | Delivers | Where | Done when |`.\n\nCover: the row of a ticket with every field; the epic found through a range and through a single ID, and `None` when no epic holds the ticket; links replaced by their labels (`[UC-F5-01](../x.md)` gives `UC-F5-01`); the prerequisites from `deps`; an escaped `\\|` in a cell; a ticket named only in the sprint overview table is not taken for a row; an unknown ID raises `SETicketUnknown` whose cause is `Unknown ticket <ID>.` and whose action holds the nearest IDs; a missing phases folder, a missing or malformed graph, and a ticket the graph does not hold raise `SETicketRoadmapUnreadable`; the same result with `\\r\\n` line ends.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (step 2, error flow 1), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/roadmap/roadmap.py\nclass Roadmap:\n    PHASES_FOLDER: ClassVar[str] = \"docs/specs/00-vision/roadmap/phases\"\n    GRAPH_FILE: ClassVar[str] = \"gantt/ticket-graph.json\"   # {\"tickets\": {\"T1.01\": {\"deps\": [...], \"sprint\": \"S01\", ...}}}\n    NEAREST_MAX: ClassVar[int] = 3\n    root: Path\n    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def ids(self) -> List[str]   # the IDs that have a row in a phase page, sorted\n    def find(self, ticket_id: str) -> RoadmapTicketRow   # raises SETicketUnknown, SETicketRoadmapUnreadable\n# A row is a table line of exactly four cells whose first cell starts with the ID then a space and the title. Pages are PHASES_FOLDER/*.md, sorted.\n\n# Uses hscaffold.model.ticket.row.row.RoadmapTicketRow with the fields\n#   id, title, phase_title, phase_page, sprint, epic: Optional[str] (\"E5.2 Tickets\"), delivers, where, done_when, prerequisites: List[str]\n#   phase_page is relative to the root with /; delivers, where and done_when hold the labels of their Markdown links, never the links.\n# Uses hscaffold.module.ticket.exception.SETicketUnknown (cause \"Unknown ticket <ID>.\") and SETicketRoadmapUnreadable, both (cause, action).",
    "done_when": "`uv run ruff check tests/module/ticket/opening/roadmap` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/opening/roadmap/roadmap.py\nclass Roadmap:\n    PHASES_FOLDER: ClassVar[str] = \"docs/specs/00-vision/roadmap/phases\"\n    GRAPH_FILE: ClassVar[str] = \"gantt/ticket-graph.json\"   # {\"tickets\": {\"T1.01\": {\"deps\": [...], \"sprint\": \"S01\", ...}}}\n    NEAREST_MAX: ClassVar[int] = 3\n    root: Path\n    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def ids(self) -> List[str]   # the IDs that have a row in a phase page, sorted\n    def find(self, ticket_id: str) -> RoadmapTicketRow   # raises SETicketUnknown, SETicketRoadmapUnreadable\n# A row is a table line of exactly four cells whose first cell starts with the ID then a space and the title. Pages are PHASES_FOLDER/*.md, sorted.\n\n# Uses hscaffold.model.ticket.row.row.RoadmapTicketRow with the fields\n#   id, title, phase_title, phase_page, sprint, epic: Optional[str] (\"E5.2 Tickets\"), delivers, where, done_when, prerequisites: List[str]\n#   phase_page is relative to the root with /; delivers, where and done_when hold the labels of their Markdown links, never the links.\n# Uses hscaffold.module.ticket.exception.SETicketUnknown (cause \"Unknown ticket <ID>.\") and SETicketRoadmapUnreadable, both (cause, action).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Write the tests of the specification item index and the ticket check",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/item/test_index.py",
      "tests/module/ticket/opening/check/test_check.py"
    ],
    "brief": "Write the tests of two classes, before their code, against the pinned interface only: the index that finds the page of each specification ID, and the check of a `TICKET.md`.\n\nIndex: every ID shape is found in a text in order of first citation and once; a range `UC-F5-01 to UC-F5-03` gives its three IDs; a ticket ID (`T5.06`), a sprint (`S15`) and an epic (`E5.2`) are no items; each ID resolves to the page whose file name starts with it in lower case, an `NFR-` ID to the page of `05-non-functional/` that holds it; pages of `_templates/` are left out; an ID with no page is in `missing`.\n\nCheck: a sound text gives no problem; each of these gives one problem that names what is wrong: a missing section heading, a relative link whose target does not exist, an ID no page holds (`UC-F9-99`), no link to a specification page outside the roadmap. Links to `http`, `https` and `#anchors` are not followed, and the anchor of a relative link is dropped. With `specs=False` only the sections and the links are checked.\n\nBuild the small specifications folder in `tmp_path`.\n\nSpecifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (steps 3 and 6, error flow 3), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md) (Format and validation).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/item/index.py\nclass SpecItemIndex:\n    ITEM: ClassVar[Pattern[str]]   # UC|FL|BR|E|S|REQ|I-(F<n>|T<nn>)-<nn>, NFR-<WORD>-<nn>, D<n>, Q<n>, as whole words\n    TEMPLATES_FOLDER: ClassVar[str] = \"_templates\"\n    NON_FUNCTIONAL_FOLDER: ClassVar[str] = \"05-non-functional\"\n    specs: Path\n    def __init__(self, specs: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None   # specs: the specifications folder, which may be absent\n    def cited(self, text: str) -> List[str]   # the IDs a text cites, once each, in order, \"X to Y\" ranges of one prefix and owner expanded\n    def page(self, item: str) -> Optional[Path]   # the page of an ID, None when no page holds it\n    def missing(self, items: List[str]) -> List[str]   # the IDs with no page, in order\n\n# src/hscaffold/module/ticket/opening/check/check.py\nclass TicketCheck:\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Roadmap\", \"## What it delivers\", \"## Specifications\", \"## Acceptance criteria\", \"## Out of scope\")\n    ROADMAP_FOLDER: ClassVar[str] = \"00-vision/roadmap\"   # below the specifications folder\n    specs: Path\n    index: SpecItemIndex\n    def __init__(self, specs: Path, index: Optional[SpecItemIndex] = None, logger: Optional[Logger] = None) -> None\n    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]   # one sentence per problem, empty when sound; links are resolved from folder, the ticket's folder; specs=False checks the sections and the links only",
    "done_when": "`uv run ruff check tests/module/ticket/opening/item tests/module/ticket/opening/check` and `uv run pytest tests/convention -n 2` pass, and the two test files fail only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/opening/item/index.py\nclass SpecItemIndex:\n    ITEM: ClassVar[Pattern[str]]   # UC|FL|BR|E|S|REQ|I-(F<n>|T<nn>)-<nn>, NFR-<WORD>-<nn>, D<n>, Q<n>, as whole words\n    TEMPLATES_FOLDER: ClassVar[str] = \"_templates\"\n    NON_FUNCTIONAL_FOLDER: ClassVar[str] = \"05-non-functional\"\n    specs: Path\n    def __init__(self, specs: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None   # specs: the specifications folder, which may be absent\n    def cited(self, text: str) -> List[str]   # the IDs a text cites, once each, in order, \"X to Y\" ranges of one prefix and owner expanded\n    def page(self, item: str) -> Optional[Path]   # the page of an ID, None when no page holds it\n    def missing(self, items: List[str]) -> List[str]   # the IDs with no page, in order\n\n# src/hscaffold/module/ticket/opening/check/check.py\nclass TicketCheck:\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Roadmap\", \"## What it delivers\", \"## Specifications\", \"## Acceptance criteria\", \"## Out of scope\")\n    ROADMAP_FOLDER: ClassVar[str] = \"00-vision/roadmap\"   # below the specifications folder\n    specs: Path\n    index: SpecItemIndex\n    def __init__(self, specs: Path, index: Optional[SpecItemIndex] = None, logger: Optional[Logger] = None) -> None\n    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]   # one sentence per problem, empty when sound; links are resolved from folder, the ticket's folder; specs=False checks the sections and the links only",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Write the tests of the progress file of a ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/progress/test_file.py"
    ],
    "brief": "Write the tests of the class that reads and writes a ticket's `PROGRESS.md`, before its code, against the pinned interface only.\n\nCover: `create()` writes only the header line and leaves an existing file byte for byte as it is; `add_assumptions` writes them under `## Assumptions`, keeps the earlier ones, adds none twice, and writes nothing for an empty list; `assumptions()` reads them back; `add_event` writes `- 2026-12-15T10:00:00Z <text>` under `## Events`, the latest last; `events()` gives the texts without their time; `## Assumptions` stays before `## Events` whichever is written first; each writer creates the file when it is missing; text a person added elsewhere in the file is kept; the bytes end with `\\n` and hold no `\\r`.\n\nSpecifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md) (assumptions are recorded in `PROGRESS.md`), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (empty but for its header), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (the event line), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/progress/file.py\nclass TicketProgressFile:\n    FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n    HEADER: ClassVar[str] = \"# Progress of {ticket}\"   # ticket is the name of the ticket's folder\n    ASSUMPTIONS: ClassVar[str] = \"## Assumptions\"\n    EVENTS: ClassVar[str] = \"## Events\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> None   # writes the header line and nothing else; does nothing when the file exists\n    def assumptions(self) -> List[str]   # [] when the file or the section is absent\n    def add_assumptions(self, assumptions: List[str]) -> None   # one \"- <text>\" line each, none twice; a line break inside a text becomes a space\n    def events(self) -> List[str]   # the texts, oldest first, without their time\n    def add_event(self, text: str, moment: Optional[datetime] = None) -> None   # \"- <UTC time as 2026-12-15T10:00:00Z> <text>\", now when moment is None",
    "done_when": "`uv run ruff check tests/module/ticket/opening/progress` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the module of the interface does not exist yet.",
    "interface": "# src/hscaffold/module/ticket/opening/progress/file.py\nclass TicketProgressFile:\n    FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n    HEADER: ClassVar[str] = \"# Progress of {ticket}\"   # ticket is the name of the ticket's folder\n    ASSUMPTIONS: ClassVar[str] = \"## Assumptions\"\n    EVENTS: ClassVar[str] = \"## Events\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> None   # writes the header line and nothing else; does nothing when the file exists\n    def assumptions(self) -> List[str]   # [] when the file or the section is absent\n    def add_assumptions(self, assumptions: List[str]) -> None   # one \"- <text>\" line each, none twice; a line break inside a text becomes a space\n    def events(self) -> List[str]   # the texts, oldest first, without their time\n    def add_event(self, text: str, moment: Optional[datetime] = None) -> None   # \"- <UTC time as 2026-12-15T10:00:00Z> <text>\", now when moment is None",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Write the tests of the agent call of a ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/agent/conftest.py",
      "tests/module/ticket/opening/agent/test_agent.py"
    ],
    "brief": "Write the tests of the class that asks one agent for a structured answer, before its code, against the pinned interface only.\n\nUse the real run of T5.02 with the stand-in of `tests/orchestrator/run/agent/stand_in_ai_tool.py`: `StandInAiToolAdapter(script=...)` runs a Python script that gets the prompt on its standard input and whose printed JSON object is the structured answer. Run the coroutine with `asyncio.run`, never an async test.\n\nCover: the JSON object the agent prints is returned; the prompt it received is the filled template (the script echoes it back in its answer); the planner and the ticket-writer both run with read and search tools only, on the strong and the mid tier (a script or an adapter subclass that records the request); the worktree is the project root; an answer in plain text, and one whose `status` is `blocked` or `failed`, raise `SETicketAgentAnswerInvalid` with no part of the answer quoted; with no adapter given and `ai-tools: []`, `SETicketToolMissing`; with no adapter given, the first tool of `ai-tools` is loaded; a tool that is not installed lets `SEAgentUnavailable` through unchanged.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (AI involvement, error flow 6), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 4 and 5, error flow 6).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/agent/agent.py\nclass TicketAgent:\n    TIMEOUT_S: ClassVar[int] = 1800\n    root: Path\n    adapter: Optional[AiToolAdapter]\n    def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None\n    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter   # the given adapter, else the one of the first tool of ai-tools; raises SETicketToolMissing when the list is empty\n    async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str]) -> Dict[str, JsonValue]\n        # fills the template, runs one agent of the kind in root with AgentTool.READ and AgentTool.SEARCH only and the kind's own tier, and returns its structured answer\n        # raises SETicketAgentAnswerInvalid when the run's status is not done or the answer is no JSON object, SETicketPlaceholderMissing, and what AgentRun raises, unchanged\n\n# Uses hscaffold.module.ticket.opening.placeholder.file.PlaceholderFile.fill(path: Path, values: Dict[str, str]) -> str, whose placeholders read {{name}}.\n# Uses hscaffold.module.ticket.exception: SETicketAgentAnswerInvalid (exit 1), SETicketToolMissing (exit 2), SETicketPlaceholderMissing (exit 1), all (cause, action).\n# Uses hscaffold.module.lifecycle.toolset.toolset.Toolset, hscaffold.orchestrator.run.agent.request.AgentRunRequestBuilder and hscaffold.orchestrator.run.agent.factory.factory.AgentRunFactory.",
    "done_when": "`uv run ruff check tests/module/ticket/opening/agent` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/opening/agent/agent.py\nclass TicketAgent:\n    TIMEOUT_S: ClassVar[int] = 1800\n    root: Path\n    adapter: Optional[AiToolAdapter]\n    def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None\n    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter   # the given adapter, else the one of the first tool of ai-tools; raises SETicketToolMissing when the list is empty\n    async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str]) -> Dict[str, JsonValue]\n        # fills the template, runs one agent of the kind in root with AgentTool.READ and AgentTool.SEARCH only and the kind's own tier, and returns its structured answer\n        # raises SETicketAgentAnswerInvalid when the run's status is not done or the answer is no JSON object, SETicketPlaceholderMissing, and what AgentRun raises, unchanged\n\n# Uses hscaffold.module.ticket.opening.placeholder.file.PlaceholderFile.fill(path: Path, values: Dict[str, str]) -> str, whose placeholders read {{name}}.\n# Uses hscaffold.module.ticket.exception: SETicketAgentAnswerInvalid (exit 1), SETicketToolMissing (exit 2), SETicketPlaceholderMissing (exit 1), all (cause, action).\n# Uses hscaffold.module.lifecycle.toolset.toolset.Toolset, hscaffold.orchestrator.run.agent.request.AgentRunRequestBuilder and hscaffold.orchestrator.run.agent.factory.factory.AgentRunFactory.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Write the tests of opening a ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/helpers.py",
      "tests/module/ticket/opening/test_opening.py",
      "tests/module/ticket/opening/test_refusal.py",
      "tests/module/ticket/opening/template/test_template.py"
    ],
    "brief": "Write the tests of `hscaffold ticket open`, at the level of its module, before its code, against the pinned interface only.\n\n`helpers.py` builds a sample project in a folder: a `harness.yaml` (the shape of `HARNESS_YAML` in `tests/command/rule/test_rule.py`, with `modules: {tickets: true, specs: true}`), a phase page `01-p1-sample.md` in `docs/specs/00-vision/roadmap/phases/` with an H1, an epic table and a `### <a id=\"s01\"></a>S01: Sample` table `| Ticket | Delivers | Where | Done when |`, its `gantt/ticket-graph.json` (`{\"tickets\": {\"T1.01\": {\"deps\": [], \"sprint\": \"S01\"}}}`), and three specification pages. It also gives the script of a stand-in ticket-writer for `StandInAiToolAdapter(script=...)` of `tests/orchestrator/run/agent/stand_in_ai_tool.py`, which prints a JSON object with `delivers`, `criteria`, `sections`, `out-of-scope` and `assumptions`.\n\n`test_opening.py`: a row that names three items gives a `TICKET.md` that links the three by their IDs, with `/` in the links, and `TicketCheck` finds no problem; `PROGRESS.md` holds only its header when the agent has no assumption; an assumption of the agent is in `PROGRESS.md`; a second run changes no file and starts no agent (compare bytes and times, and give an adapter whose script fails); the output is two lines, the path and `hscaffold ticket plan T1.01`; a row with no item whose agent links a section with a quote is opened; with `modules.specs` false the ticket links the roadmap page only and the assumption is recorded.\n\n`test_refusal.py`: a row that cites `UC-F9-99` raises `SETicketItemUnknown` naming it, and no file is written and no agent started; a row with no item and no section given raises `SETicketUnspecified`; a draft with a broken link raises `SETicketCheckFailed`, leaves `TICKET.md.rejected` and no `TICKET.md`; an answer without `criteria` raises `SETicketAgentAnswerInvalid` and writes nothing; an existing `TICKET.md` that fails the check is kept as `TICKET.md.rejected` before it is replaced; an unknown ID raises `SETicketUnknown`.\n\n`test_template.py`: the sections in order, the links of the items, the prerequisites and `none` when there is none.\n\nRun coroutines with `asyncio.run`. Give the flow a `TerminalConsole(ModeProbe(plain=True, stdout=<StringIO>))`.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md). Covers acceptance criteria 1, 2, 3 and 6 of the ticket.\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/template/template.py, with ticket.md (the page) and ticket-writer.md (the prompt) beside it\nclass TicketTemplate:\n    PAGE_FILE: ClassVar[str] = \"ticket.md\"\n    PROMPT_FILE: ClassVar[str] = \"ticket-writer.md\"   # its first line is \"Agent: ticket-writer\"; its placeholders: ticket, title, delivers, where, done-when, items, specs-folder\n    def __init__(self, placeholder: Optional[PlaceholderFile] = None, logger: Optional[Logger] = None) -> None\n    def prompt_path(self) -> Path\n    def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str\n        # items: each ID with its link relative to the ticket's folder; the sections of the page, in order:\n        # \"# <ID>: <title>\", \"## Roadmap\" (phase, sprint, epic, where, prerequisites or none), \"## What it delivers\", \"## Specifications\" (\"- [<ID>](<link>)\" per item, then draft.sections),\n        # \"## Acceptance criteria\" (the done-when of the roadmap, then draft.criteria), \"## Out of scope\" (draft.out_of_scope, or none)\n\n# src/hscaffold/module/ticket/opening/opening.py\nclass TicketOpening(TicketFlow):\n    FILE_NAME: ClassVar[str] = \"TICKET.md\"\n    REJECTED_NAME: ClassVar[str] = \"TICKET.md.rejected\"   # in the ticket's folder\n    NO_SPECS: ClassVar[str] = \"The specs module is off, so the ticket links its roadmap row only.\"   # the assumption recorded then\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def open(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS, after printing two lines on the console: the path of TICKET.md relative to the root, then \"hscaffold ticket plan <ID>\"\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketRoadmapUnreadable, SETicketItemUnknown (names every ID with no page),\n        # SETicketUnspecified (no item in the row and no specification link in draft.sections), SETicketAgentAnswerInvalid (the draft is refused), SETicketCheckFailed (its cause lists each problem)\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where, done_when, prerequisites.\n# TicketDraft (hscaffold.model.ticket.draft.draft): delivers, criteria, sections = \"\", out_of_scope = \"\" (key \"out-of-scope\"), assumptions = [].\n# TicketCheck(specs: Path).problems(text: str, folder: Path, specs: bool = True) -> List[str] (hscaffold.module.ticket.opening.check.check).\n# The exceptions are in hscaffold.module.ticket.exception.",
    "done_when": "`uv run ruff check tests/module/ticket/opening` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/opening/template/template.py, with ticket.md (the page) and ticket-writer.md (the prompt) beside it\nclass TicketTemplate:\n    PAGE_FILE: ClassVar[str] = \"ticket.md\"\n    PROMPT_FILE: ClassVar[str] = \"ticket-writer.md\"   # its first line is \"Agent: ticket-writer\"; its placeholders: ticket, title, delivers, where, done-when, items, specs-folder\n    def __init__(self, placeholder: Optional[PlaceholderFile] = None, logger: Optional[Logger] = None) -> None\n    def prompt_path(self) -> Path\n    def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str\n        # items: each ID with its link relative to the ticket's folder; the sections of the page, in order:\n        # \"# <ID>: <title>\", \"## Roadmap\" (phase, sprint, epic, where, prerequisites or none), \"## What it delivers\", \"## Specifications\" (\"- [<ID>](<link>)\" per item, then draft.sections),\n        # \"## Acceptance criteria\" (the done-when of the roadmap, then draft.criteria), \"## Out of scope\" (draft.out_of_scope, or none)\n\n# src/hscaffold/module/ticket/opening/opening.py\nclass TicketOpening(TicketFlow):\n    FILE_NAME: ClassVar[str] = \"TICKET.md\"\n    REJECTED_NAME: ClassVar[str] = \"TICKET.md.rejected\"   # in the ticket's folder\n    NO_SPECS: ClassVar[str] = \"The specs module is off, so the ticket links its roadmap row only.\"   # the assumption recorded then\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def open(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS, after printing two lines on the console: the path of TICKET.md relative to the root, then \"hscaffold ticket plan <ID>\"\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketRoadmapUnreadable, SETicketItemUnknown (names every ID with no page),\n        # SETicketUnspecified (no item in the row and no specification link in draft.sections), SETicketAgentAnswerInvalid (the draft is refused), SETicketCheckFailed (its cause lists each problem)\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where, done_when, prerequisites.\n# TicketDraft (hscaffold.model.ticket.draft.draft): delivers, criteria, sections = \"\", out_of_scope = \"\" (key \"out-of-scope\"), assumptions = [].\n# TicketCheck(specs: Path).problems(text: str, folder: Path, specs: bool = True) -> List[str] (hscaffold.module.ticket.opening.check.check).\n# The exceptions are in hscaffold.module.ticket.exception.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Write the tests of the plan file, its page and its waves",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/helpers.py",
      "tests/module/ticket/plan/test_file.py",
      "tests/module/ticket/plan/arrangement/test_arrangement.py",
      "tests/module/ticket/plan/page/test_page.py"
    ],
    "brief": "Write the tests of the three classes that make `PLAN.md`, before their code, against the pinned interface only. `helpers.py` gives a builder of `PlanTask`, as `tests/orchestrator/graph/helpers.py` does, and a valid three-wave plan (two test-writer tasks, two implementer tasks, one doc-writer task).\n\nArrangement: two tasks of one wave that own one file end in two waves, the later one in plan order depending on the earlier, and the move is described; three tasks on one file end in three waves; a plan with no shared file comes back unchanged with no move; a cycle, an unknown dependency, an agent no plan may use (`planner`) and a code task with no tests raise the `SEGraphError` subclass of T5.01.\n\nPage: the waves table, the Mermaid graph with one node per task and one edge per dependency, one section per task with its agent, files, brief and done-when; a `|` or a `<` in a text does not break the page; the same tasks give the same text.\n\nFile: the first line written is exactly `**Plan:** 🟡 Awaiting approval`; the file holds one json block, which reads back as the same tasks and validates with `TaskGraph`; the keys are kebab-case; `approved()` after the person writes `**Plan:** 🟢 Approved`; `current()` is true after `write`, and after the status line changed, and false once a brief of the json block is edited; `void()` puts the line back to awaiting approval and changes nothing else; `push()` for no line and for both values; a file with no json block, two blocks, or one that does not parse raises `SETicketPlanUnreadable`; a brief that holds three backticks survives the round trip; no `\\r` is written.\n\nSpecifications: [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 6 and 7, acceptance criteria 1 and 2), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md). Covers acceptance criterion 4 of the ticket.\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/arrangement/arrangement.py\nclass PlanArrangement:\n    AGENT_ROLES: ClassVar[Dict[str, AgentRole]]   # test-writer TESTS; implementer and frontend-implementer CODE; doc-writer OTHER: the only agents a plan may use\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]   # TaskGraph(tasks, AGENT_ROLES).waves(); raises SEGraphError\n    def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]\n        # the tasks in plan order, a task that shares a file with an earlier one of its wave made to depend on it, and one sentence per move\n        # (\"K03 moved to a later wave: it shares <file> with K02.\"); raises every other SEGraphError\n\n# src/hscaffold/module/ticket/plan/page/page.py\nclass PlanPage:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def render(self, waves: List[List[PlanTask]]) -> str   # \"## Waves\" (table), \"## Dependency graph\" (one ```mermaid flowchart), \"## Tasks\" (\"### <ID>: <title>\" per task)\n\n# src/hscaffold/module/ticket/plan/file.py\nclass TicketPlanFile:\n    FILE_NAME: ClassVar[str] = \"PLAN.md\"\n    AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    PUSH_PREFIX: ClassVar[str] = \"**Push:**\"\n    VIEW_START: ClassVar[str] = \"<!-- plan:view -->\"\n    VIEW_END: ClassVar[str] = \"<!-- /plan:view -->\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, page: Optional[PlanPage] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def exists(self) -> bool\n    def write(self, title: str, tasks: List[PlanTask]) -> None   # AWAITING as the very first line, \"# Plan of <folder name>: <title>\", the view between its markers, then the tasks as one json array in a fenced json block inside <details>; raises SEGraphError and writes nothing then\n    def tasks(self) -> List[PlanTask]   # read from the json block; raises SETicketPlanUnreadable (no file, not one json block, not JSON, a task refused, naming the task and the field)\n    def waves(self) -> List[List[PlanTask]]   # of tasks(); raises SETicketPlanUnreadable, SEGraphError\n    def approved(self) -> bool   # the status line is exactly APPROVED\n    def push(self) -> str   # \"-\" with no push line, \"AWAITING CODE REVIEW\" or \"APPROVED\"\n    def current(self) -> bool   # the text between the markers is what the json block renders; False when the graph of the block is invalid\n    def void(self) -> None   # writes AWAITING in place of the status line\n\n# PlanTask: hscaffold.model.plan.task.task; AgentRole: hscaffold.model.plan.enums; TaskGraph: hscaffold.orchestrator.graph.graph; SEGraphError and its subclasses: hscaffold.orchestrator.exception; SETicketPlanUnreadable: hscaffold.module.ticket.exception.",
    "done_when": "`uv run ruff check tests/module/ticket/plan` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/plan/arrangement/arrangement.py\nclass PlanArrangement:\n    AGENT_ROLES: ClassVar[Dict[str, AgentRole]]   # test-writer TESTS; implementer and frontend-implementer CODE; doc-writer OTHER: the only agents a plan may use\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]   # TaskGraph(tasks, AGENT_ROLES).waves(); raises SEGraphError\n    def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]\n        # the tasks in plan order, a task that shares a file with an earlier one of its wave made to depend on it, and one sentence per move\n        # (\"K03 moved to a later wave: it shares <file> with K02.\"); raises every other SEGraphError\n\n# src/hscaffold/module/ticket/plan/page/page.py\nclass PlanPage:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def render(self, waves: List[List[PlanTask]]) -> str   # \"## Waves\" (table), \"## Dependency graph\" (one ```mermaid flowchart), \"## Tasks\" (\"### <ID>: <title>\" per task)\n\n# src/hscaffold/module/ticket/plan/file.py\nclass TicketPlanFile:\n    FILE_NAME: ClassVar[str] = \"PLAN.md\"\n    AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    PUSH_PREFIX: ClassVar[str] = \"**Push:**\"\n    VIEW_START: ClassVar[str] = \"<!-- plan:view -->\"\n    VIEW_END: ClassVar[str] = \"<!-- /plan:view -->\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, page: Optional[PlanPage] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def exists(self) -> bool\n    def write(self, title: str, tasks: List[PlanTask]) -> None   # AWAITING as the very first line, \"# Plan of <folder name>: <title>\", the view between its markers, then the tasks as one json array in a fenced json block inside <details>; raises SEGraphError and writes nothing then\n    def tasks(self) -> List[PlanTask]   # read from the json block; raises SETicketPlanUnreadable (no file, not one json block, not JSON, a task refused, naming the task and the field)\n    def waves(self) -> List[List[PlanTask]]   # of tasks(); raises SETicketPlanUnreadable, SEGraphError\n    def approved(self) -> bool   # the status line is exactly APPROVED\n    def push(self) -> str   # \"-\" with no push line, \"AWAITING CODE REVIEW\" or \"APPROVED\"\n    def current(self) -> bool   # the text between the markers is what the json block renders; False when the graph of the block is invalid\n    def void(self) -> None   # writes AWAITING in place of the status line\n\n# PlanTask: hscaffold.model.plan.task.task; AgentRole: hscaffold.model.plan.enums; TaskGraph: hscaffold.orchestrator.graph.graph; SEGraphError and its subclasses: hscaffold.orchestrator.exception; SETicketPlanUnreadable: hscaffold.module.ticket.exception.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Write the tests of the held files and the planner's facts",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/holding/test_holding.py",
      "tests/module/ticket/plan/fact/test_facts.py"
    ],
    "brief": "Write the tests of two classes, before their code, against the pinned interface only: the files the other open tickets hold, and the facts the engine gives the planner.\n\nWrite the plans of the other tickets with `TicketPlanFile(folder).write(title, tasks)` in `tmp_path`, so that the tests read what the engine writes.\n\nHolding: the files of two other plans are given under their tickets; the ticket asked about is left out; a ticket whose push is approved is no longer open; a plan that cannot be read is skipped; `holders` names each ticket with the shared files and gives an empty list when none is shared; no tickets folder gives nothing.\n\nFacts: the file is `tests-evidences/planner-facts.md` in the ticket's folder; it lists each open ticket with its files, the files several open tickets hold, each folder the row's `where` names with its number of files (a folder that does not exist yet is said to be new), and each prerequisite with the interfaces its plan pins, or the words `not known`; paths have `/`; a second write gives the same bytes.\n\nSpecifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 3, error flow 5), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/holding/holding.py\nclass TicketHolding:\n    tickets: Path   # the folder of the tickets\n    def __init__(self, tickets: Path, logger: Optional[Logger] = None) -> None\n    def held(self, ticket_id: str) -> Dict[str, List[str]]   # each other open ticket, sorted, with the sorted files its plan lists; open: it has a PLAN.md whose push() is not \"APPROVED\"\n    def holders(self, ticket_id: str, files: List[str]) -> List[str]   # \"T1.02 (<file>, <file>)\" per other open ticket that holds one of the files\n\n# src/hscaffold/module/ticket/plan/fact/facts.py\nclass PlannerFacts:\n    FILE_NAME: ClassVar[str] = \"tests-evidences/planner-facts.md\"\n    root: Path\n    tickets: Path\n    def __init__(self, root: Path, tickets: Path, holding: Optional[TicketHolding] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path   # writes <tickets>/<ID>/tests-evidences/planner-facts.md and gives its path\n        # sections: \"## Open tickets\", \"## Shared files\", \"## Folders\", \"## Prerequisites\"; an empty section says \"None.\"\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask] (raises SETicketPlanUnreadable), push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\").\n# Uses RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where (paths between backticks, separated by commas), done_when, prerequisites: List[str].",
    "done_when": "`uv run ruff check tests/module/ticket/plan/holding tests/module/ticket/plan/fact` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/plan/holding/holding.py\nclass TicketHolding:\n    tickets: Path   # the folder of the tickets\n    def __init__(self, tickets: Path, logger: Optional[Logger] = None) -> None\n    def held(self, ticket_id: str) -> Dict[str, List[str]]   # each other open ticket, sorted, with the sorted files its plan lists; open: it has a PLAN.md whose push() is not \"APPROVED\"\n    def holders(self, ticket_id: str, files: List[str]) -> List[str]   # \"T1.02 (<file>, <file>)\" per other open ticket that holds one of the files\n\n# src/hscaffold/module/ticket/plan/fact/facts.py\nclass PlannerFacts:\n    FILE_NAME: ClassVar[str] = \"tests-evidences/planner-facts.md\"\n    root: Path\n    tickets: Path\n    def __init__(self, root: Path, tickets: Path, holding: Optional[TicketHolding] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path   # writes <tickets>/<ID>/tests-evidences/planner-facts.md and gives its path\n        # sections: \"## Open tickets\", \"## Shared files\", \"## Folders\", \"## Prerequisites\"; an empty section says \"None.\"\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask] (raises SETicketPlanUnreadable), push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\").\n# Uses RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where (paths between backticks, separated by commas), done_when, prerequisites: List[str].",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Write the tests of the plan view",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/screen/test_screen.py"
    ],
    "brief": "Write the tests of the plan view of S-F5-02, before its code, against the pinned interface only. Write the plan with `TicketPlanFile.write` in `tmp_path` and print to a `StringIO` through `TerminalConsole(ModeProbe(plain=True, stdout=<StringIO>))`; set `COLUMNS` in the probe's `environment` for a width, and check how `src/hscaffold/terminal/mode/mode.py` reads it.\n\nOne test per state of the screen page: awaiting approval; approved, with the push awaiting review and approved; stale (the json block edited after the view) prints `STALE: render again before approving`; no plan prints `No plan yet. Run: hscaffold ticket plan <ID>`; an invalid plan lets `SETicketPlanUnreadable` through. Also: each wave with its tasks in order, the agent, the title, `after K01 K02` and the files; the line of the counts (`5 tasks, 3 waves, up to 2 agents at once.`), the agents at once never above the default `max-agents` of `OrchestratorConfig`; `Held by: nothing.` and the holders; `Assumptions: none.` and the list; the last two lines name the approval line, the path of `PLAN.md` with `/` and `hscaffold ticket run <ID>`; under 80 columns each task takes two lines; the plain output holds no escape code, and the status is a word.\n\nSpecifications: [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 8), [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/screen/screen.py\nclass PlanScreen:\n    COMMAND: ClassVar[str] = \"ticket\"\n    NARROW_COLS_MAX: ClassVar[int] = 79   # at this width or less, two lines per task\n    EMPTY: ClassVar[str] = \"No plan yet. Run: hscaffold ticket plan {ticket}\"\n    STALE: ClassVar[str] = \"STALE: render again before approving\"\n    console: TerminalConsole\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def show(self, ticket_id: str, title: str, plan: TicketPlanFile, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # location: the path of PLAN.md relative to the project root, with /\n        # prints in order: the header \"Plan of <ID> <title>\", \"Plan: AWAITING APPROVAL|APPROVED   Push: <plan.push()>\", STALE when plan.current() is false,\n        # the waves (\"Wave 1\", then per task its ID, agent, title, \"after <IDs>\" when it has dependencies, and its files), \"<n> tasks, <m> waves, up to <k> agents at once. Held by: <holders, or nothing>.\",\n        # \"Assumptions: none.\" or one line per assumption, \"To approve: set the line `**Plan:** 🟢 Approved` in <location>\", \"Then run: hscaffold ticket run <ID>\"\n        # the two last lines only while the plan awaits approval; raises SETicketPlanUnreadable, SEGraphError\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, waves() -> List[List[PlanTask]], approved() -> bool, push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\"), current() -> bool; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses OrchestratorConfig().max_agents (hscaffold.model.config.orchestrator.config).",
    "done_when": "`uv run ruff check tests/module/ticket/plan/screen` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/plan/screen/screen.py\nclass PlanScreen:\n    COMMAND: ClassVar[str] = \"ticket\"\n    NARROW_COLS_MAX: ClassVar[int] = 79   # at this width or less, two lines per task\n    EMPTY: ClassVar[str] = \"No plan yet. Run: hscaffold ticket plan {ticket}\"\n    STALE: ClassVar[str] = \"STALE: render again before approving\"\n    console: TerminalConsole\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def show(self, ticket_id: str, title: str, plan: TicketPlanFile, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # location: the path of PLAN.md relative to the project root, with /\n        # prints in order: the header \"Plan of <ID> <title>\", \"Plan: AWAITING APPROVAL|APPROVED   Push: <plan.push()>\", STALE when plan.current() is false,\n        # the waves (\"Wave 1\", then per task its ID, agent, title, \"after <IDs>\" when it has dependencies, and its files), \"<n> tasks, <m> waves, up to <k> agents at once. Held by: <holders, or nothing>.\",\n        # \"Assumptions: none.\" or one line per assumption, \"To approve: set the line `**Plan:** 🟢 Approved` in <location>\", \"Then run: hscaffold ticket run <ID>\"\n        # the two last lines only while the plan awaits approval; raises SETicketPlanUnreadable, SEGraphError\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, waves() -> List[List[PlanTask]], approved() -> bool, push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\"), current() -> bool; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses OrchestratorConfig().max_agents (hscaffold.model.config.orchestrator.config).",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Write the tests of the approval gate",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/approval/test_gate.py"
    ],
    "brief": "Write the tests of the gate that `hscaffold ticket run` meets first, before its code, against the pinned interface only. Build a project in `tmp_path` with a valid `harness.yaml` (the shape of `HARNESS_YAML` in `tests/command/rule/test_rule.py`, with `modules: {tickets: true}`) and write the plan with `TicketPlanFile.write`.\n\nCover: a plan awaiting approval raises `SETicketPlanNotApproved`, whose message says the plan is not approved and how to approve it, and no file changes; no plan raises `SETicketPlanMissing`; an approved and unchanged plan passes and `PROGRESS.md` holds the event `Plan approved`, once after two checks; an approved plan whose json block changed raises `SETicketPlanStale`, its line goes back to awaiting approval and `PROGRESS.md` holds the event of the void approval; after a new approval of a plan written again, a second `Plan approved` event is added; `answer` on an approved plan returns a failure, says that nothing was built and creates no file but `PROGRESS.md`; an invalid ID raises `SETicketIdInvalid`.\n\nSpecifications: [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) (steps 3 to 5, error flows 1 and 2, acceptance criteria 1 to 3), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md). Covers acceptance criterion 5 of the ticket.\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/approval/gate.py\nclass PlanApprovalGate(TicketFlow):\n    APPROVED_EVENT: ClassVar[str] = \"Plan approved\"\n    VOID_EVENT: ClassVar[str] = \"Approval void: the plan changed after its view was written\"\n    NOT_BUILT: ClassVar[str] = \"The plan of {ticket} is approved, but running a plan is not available yet: nothing was built.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def check(self, ticket_id: str) -> None   # passes for an approved and current plan, and records APPROVED_EVENT unless it is the latest of the two events\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale (after void() and VOID_EVENT), SETicketPlanUnreadable\n    def answer(self, ticket_id: str) -> ExitCode   # check(), then prints NOT_BUILT and returns ExitCode.FAILURE; builds nothing\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, approved() -> bool, current() -> bool, void() -> None; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), events() -> List[str], add_event(text: str, moment: Optional[datetime] = None) -> None.\n# The exceptions are in hscaffold.module.ticket.exception, all with exit code 1 for a plan that cannot run.",
    "done_when": "`uv run ruff check tests/module/ticket/plan/approval` and `uv run pytest tests/convention -n 2` pass, and the test file fails only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/plan/approval/gate.py\nclass PlanApprovalGate(TicketFlow):\n    APPROVED_EVENT: ClassVar[str] = \"Plan approved\"\n    VOID_EVENT: ClassVar[str] = \"Approval void: the plan changed after its view was written\"\n    NOT_BUILT: ClassVar[str] = \"The plan of {ticket} is approved, but running a plan is not available yet: nothing was built.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def check(self, ticket_id: str) -> None   # passes for an approved and current plan, and records APPROVED_EVENT unless it is the latest of the two events\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale (after void() and VOID_EVENT), SETicketPlanUnreadable\n    def answer(self, ticket_id: str) -> ExitCode   # check(), then prints NOT_BUILT and returns ExitCode.FAILURE; builds nothing\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, approved() -> bool, current() -> bool, void() -> None; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), events() -> List[str], add_event(text: str, moment: Optional[datetime] = None) -> None.\n# The exceptions are in hscaffold.module.ticket.exception, all with exit code 1 for a plan that cannot run.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Write the tests of planning a ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/planning/helpers.py",
      "tests/module/ticket/plan/planning/test_plan.py",
      "tests/module/ticket/plan/planning/test_refusal.py"
    ],
    "brief": "Write the tests of `hscaffold ticket plan`, at the level of its module, before its code, against the pinned interface only.\n\n`helpers.py` builds a sample project in `tmp_path`: a `harness.yaml` (the shape of `HARNESS_YAML` in `tests/command/rule/test_rule.py`, with `modules: {tickets: true, specs: true}`), a phase page `01-p1-sample.md` in `docs/specs/00-vision/roadmap/phases/` with an H1 and a `### <a id=\"s01\"></a>S01: Sample` table `| Ticket | Delivers | Where | Done when |`, its `gantt/ticket-graph.json` (`{\"tickets\": {\"T1.01\": {\"deps\": [], \"sprint\": \"S01\"}}}`), one specification page, and a sound `TICKET.md` with the five sections `## Roadmap`, `## What it delivers`, `## Specifications`, `## Acceptance criteria` and `## Out of scope`. The stand-in planner is `StandInAiToolAdapter(script=...)` of `tests/orchestrator/run/agent/stand_in_ai_tool.py`: its script reads the prompt on its standard input and prints the answer. A counter file lets a script answer differently the second time. The first line of the prompt, `Agent: ticket-writer` or `Agent: planner`, tells which agent is asked.\n\n`test_plan.py`: `PLAN.md` starts with `**Plan:** 🟡 Awaiting approval` and its tasks validate with `TaskGraph`; the command returns after the plan view, nothing of the plan's files being created; `tests-evidences/planner-facts.md` is written before the planner is asked; `PROGRESS.md` holds `Plan written: <n> tasks, <m> waves` and the planner's assumptions; two tasks of a wave on one file end in two waves with the move as an event; a ticket with no `TICKET.md` is opened first; a plan awaiting approval is shown again, unchanged and with no agent started.\n\n`test_refusal.py`: a graph with a cycle returned twice raises `SETicketPlanInvalid` and writes no `PLAN.md`; a cycle, then a valid graph, is accepted, and the second prompt held the first error; an empty `brief` is sent back once; an approved plan raises `SETicketPlanApproved` and its bytes do not change; a `TICKET.md` with a broken link raises `SETicketCheckFailed` and starts no agent; a planner that fails (`SEAgentUnavailable`) writes no `PLAN.md`.\n\nRun coroutines with `asyncio.run`. Give the flow a `TerminalConsole(ModeProbe(plain=True, stdout=<StringIO>))`.\n\nSpecifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md). Covers acceptance criteria 4 and 6 of the ticket.\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/planning.py, with template/planner.md (the prompt) in the plan folder\nclass TicketPlanning(TicketFlow):\n    PROMPT_FILE: ClassVar[str] = \"template/planner.md\"   # its first line is \"Agent: planner\"; its placeholders: ticket, title, ticket-file, facts-file, agents, problem (\"none\" the first time)\n    ANSWERS_MAX: ClassVar[int] = 2   # an invalid answer is sent back once\n    WRITTEN_EVENT: ClassVar[str] = \"Plan written: {tasks} tasks, {waves} waves\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS once the plan view is printed, for a new plan and for one that already awaits approval (shown, unchanged, no agent started)\n        # opens the ticket first when it has no TICKET.md\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketCheckFailed (TICKET.md fails its check), SETicketPlanApproved (an approved plan is never replaced),\n        # SETicketPlanInvalid (the last answer is refused, its cause holding the refusal with the task and the field), and what the agent run raises, unchanged\n# The planner answers one JSON object: {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\": [str]}.\n# The ticket-writer answers one JSON object: {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}.\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask], waves() -> List[List[PlanTask]], approved() -> bool.\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), assumptions() -> List[str], events() -> List[str].\n# The exceptions are in hscaffold.module.ticket.exception.",
    "done_when": "`uv run ruff check tests/module/ticket/plan/planning` and `uv run pytest tests/convention -n 2` pass, and the test files fail only because the modules of the interface do not exist yet.",
    "interface": "# src/hscaffold/module/ticket/plan/planning.py, with template/planner.md (the prompt) in the plan folder\nclass TicketPlanning(TicketFlow):\n    PROMPT_FILE: ClassVar[str] = \"template/planner.md\"   # its first line is \"Agent: planner\"; its placeholders: ticket, title, ticket-file, facts-file, agents, problem (\"none\" the first time)\n    ANSWERS_MAX: ClassVar[int] = 2   # an invalid answer is sent back once\n    WRITTEN_EVENT: ClassVar[str] = \"Plan written: {tasks} tasks, {waves} waves\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS once the plan view is printed, for a new plan and for one that already awaits approval (shown, unchanged, no agent started)\n        # opens the ticket first when it has no TICKET.md\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketCheckFailed (TICKET.md fails its check), SETicketPlanApproved (an approved plan is never replaced),\n        # SETicketPlanInvalid (the last answer is refused, its cause holding the refusal with the task and the field), and what the agent run raises, unchanged\n# The planner answers one JSON object: {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\": [str]}.\n# The ticket-writer answers one JSON object: {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}.\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask], waves() -> List[List[PlanTask]], approved() -> bool.\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), assumptions() -> List[str], events() -> List[str].\n# The exceptions are in hscaffold.module.ticket.exception.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Write the tests of the ticket command",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/ticket/conftest.py",
      "tests/command/ticket/test_ticket.py",
      "tests/command/test_hscaffold.py"
    ],
    "brief": "Write the tests of the command group `hscaffold ticket`, before its code, against the pinned interface only, through `HscaffoldCommand().application()` and Typer's `CliRunner`, as `tests/command/rule/test_rule.py` does.\n\n`conftest.py` gives a sample project (a `harness.yaml` with the tool `claude-code` and `modules: {tickets: true, specs: true}`, a phase page `01-p1-sample.md` in `docs/specs/00-vision/roadmap/phases/` with an H1 and a `### <a id=\"s01\"></a>S01: Sample` table `| Ticket | Delivers | Where | Done when |`, its `gantt/ticket-graph.json` as `{\"tickets\": {\"T1.01\": {\"deps\": [], \"sprint\": \"S01\"}}}`, three specification pages), the working folder set to it, and a stand-in `claude` executable put first on `PATH`: a launcher script, `.cmd` on Windows and `sh` elsewhere, written as `tests/contract/ai/headless/conftest.py` writes its own. It answers `--version`, reads the prompt on its standard input, and prints Claude Code's envelope, `{\"result\": \"<the answer as a JSON text>\", \"is_error\": false}`, with the ticket-writer's answer when the prompt holds `Agent: ticket-writer` and the planner's when it holds `Agent: planner`.\n\n`test_ticket.py`: `open` writes `TICKET.md` and prints its path and the next command; a second `open` changes no file; `open` on a row that cites an unknown item fails and writes no `TICKET.md`; `plan` writes `PLAN.md` awaiting approval and prints the plan view; `run` on that plan fails and creates nothing; the help of the group lists `open`, `plan` and `run`; the class is a `LifecycleCommand`. An `SE` exception reaches the runner as `result.exception`: check its `exit_code`.\n\nIn `tests/command/test_hscaffold.py`, add one test: the `ticket` group is registered with its help and listed by `--help`. Change nothing else there.\n\nSpecifications: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md). Covers acceptance criteria 1 to 5 of the ticket end to end.\n\nInterface (the tests and the code meet on it): # src/hscaffold/command/ticket/ticket.py\nclass TicketCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"ticket\"\n    HELP: ClassVar[str] = \"Open a ticket of the roadmap, plan it and run its approved plan.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]   # the bound plan_ticket\n    def register(self, app: typer.Typer) -> None   # adds the group \"ticket\" with the sub-commands \"open\", \"plan\" and \"run\"\n    def open_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket open ID\n    def plan_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket plan ID\n    def run_ticket(self, ctx: typer.Context, ticket_id: str) -> None    # hscaffold ticket run ID\n# Each takes the one argument ID, calls its module with the project root (_roots().project) and ends with _leave(ctx, code).\n# HscaffoldCommand.application() (src/hscaffold/command/hscaffold.py) registers TicketCommand().\n\n# The modules called:\n# hscaffold.module.ticket.opening.opening.TicketOpening(root: Path).open(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.planning.TicketPlanning(root: Path).plan(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate(root: Path).answer(ticket_id: str) -> ExitCode\n# Exceptions of hscaffold.module.ticket.exception: SETicketItemUnknown (exit 1), SETicketPlanNotApproved (exit 1), SETicketUnknown (exit 2), SETicketIdInvalid (exit 2).\n# The ticket-writer answers {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}; the planner answers {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\"}.",
    "done_when": "`uv run ruff check tests/command` and `uv run pytest tests/convention -n 2` pass, the earlier tests of `tests/command/test_hscaffold.py` still pass, and the new tests fail only because the ticket group does not exist yet.",
    "interface": "# src/hscaffold/command/ticket/ticket.py\nclass TicketCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"ticket\"\n    HELP: ClassVar[str] = \"Open a ticket of the roadmap, plan it and run its approved plan.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]   # the bound plan_ticket\n    def register(self, app: typer.Typer) -> None   # adds the group \"ticket\" with the sub-commands \"open\", \"plan\" and \"run\"\n    def open_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket open ID\n    def plan_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket plan ID\n    def run_ticket(self, ctx: typer.Context, ticket_id: str) -> None    # hscaffold ticket run ID\n# Each takes the one argument ID, calls its module with the project root (_roots().project) and ends with _leave(ctx, code).\n# HscaffoldCommand.application() (src/hscaffold/command/hscaffold.py) registers TicketCommand().\n\n# The modules called:\n# hscaffold.module.ticket.opening.opening.TicketOpening(root: Path).open(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.planning.TicketPlanning(root: Path).plan(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate(root: Path).answer(ticket_id: str) -> ExitCode\n# Exceptions of hscaffold.module.ticket.exception: SETicketItemUnknown (exit 1), SETicketPlanNotApproved (exit 1), SETicketUnknown (exit 2), SETicketIdInvalid (exit 2).\n# The ticket-writer answers {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}; the planner answers {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\"}.",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Write the ticket errors, base flow and placeholder file",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/module/ticket/exception/__init__.py",
      "src/hscaffold/module/ticket/exception/ticket_errors.py",
      "src/hscaffold/module/ticket/flow.py",
      "src/hscaffold/module/ticket/opening/__init__.py",
      "src/hscaffold/module/ticket/opening/placeholder/__init__.py",
      "src/hscaffold/module/ticket/opening/placeholder/file.py"
    ],
    "brief": "Write the foundation every class of the ticket module uses, so that the tests of K01 pass.\n\n- The error family, on the model of `src/hscaffold/module/rule/exception/rule_errors.py`: the base first, the others sorted by name, each with its `EXIT_CODE` in its `Attributes:`, re-exported by the package through a sorted `__all__`.\n- `TicketFlow`, on the model of `src/hscaffold/module/rule/flow.py`: it loads `harness.yaml` with `HarnessConfigFile`, turns its errors into `SETicketConfigRefused`, and refuses a project whose `modules.tickets` is false.\n- `PlaceholderFile`, which fills the `{{name}}` of a shipped text file in one pass, read through `hscaffold.managed.text.file.TextFile`. No value is logged, only names.\n\nThe folder of the tickets is a constant: `tickets.folder` is Proposed and no key of `harness.yaml` holds it yet.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md) (Errors, exit codes), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [repository layout](docs/specs/03-technical/repository-layout.md). Rules: `AGENT.md`, Exceptions, Logging, Messages.\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/exception/ticket_errors.py, re-exported by hscaffold.module.ticket.exception\n# Every exception takes (cause: str, action: str), as SEError does.\nclass SETicketError(SEError): EXIT_CODE = ExitCode.FAILURE   # base of the family\n# The subclasses of SETicketError, sorted by name, with their EXIT_CODE:\n# SETicketAgentAnswerInvalid FAILURE, SETicketCheckFailed FAILURE, SETicketConfigRefused USAGE, SETicketIdInvalid USAGE,\n# SETicketItemUnknown FAILURE, SETicketModuleOff USAGE, SETicketPlaceholderMissing FAILURE, SETicketPlanApproved FAILURE,\n# SETicketPlanInvalid FAILURE, SETicketPlanMissing FAILURE, SETicketPlanNotApproved FAILURE, SETicketPlanStale FAILURE,\n# SETicketPlanUnreadable FAILURE, SETicketRoadmapUnreadable FAILURE, SETicketToolMissing USAGE, SETicketUnknown USAGE,\n# SETicketUnspecified FAILURE\n\n# src/hscaffold/module/ticket/flow.py\nclass TicketFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    root: Path\n    console: TerminalConsole\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def harness(self) -> HarnessConfig   # raises SETicketConfigRefused (missing, unreadable or invalid file), SETicketModuleOff (modules.tickets is false)\n    def ticket_id(self, text: str) -> str   # the stripped ID; raises SETicketIdInvalid\n    def folder(self, ticket_id: str) -> Path   # <root>/docs/tickets/<ID>\n    def relative(self, path: Path) -> str   # path relative to root, written with /\n\n# src/hscaffold/module/ticket/opening/placeholder/file.py\nclass PlaceholderFile:\n    PLACEHOLDER: ClassVar[Pattern[str]]   # {{name}}, name in kebab-case, spaces allowed inside the braces\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def fill(self, path: Path, values: Dict[str, str]) -> str   # one pass; raises SETicketPlaceholderMissing naming the placeholder that has no value",
    "done_when": "`uv run pytest tests/module/ticket/exception tests/module/ticket/test_flow.py tests/module/ticket/opening/placeholder tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/exception/ticket_errors.py, re-exported by hscaffold.module.ticket.exception\n# Every exception takes (cause: str, action: str), as SEError does.\nclass SETicketError(SEError): EXIT_CODE = ExitCode.FAILURE   # base of the family\n# The subclasses of SETicketError, sorted by name, with their EXIT_CODE:\n# SETicketAgentAnswerInvalid FAILURE, SETicketCheckFailed FAILURE, SETicketConfigRefused USAGE, SETicketIdInvalid USAGE,\n# SETicketItemUnknown FAILURE, SETicketModuleOff USAGE, SETicketPlaceholderMissing FAILURE, SETicketPlanApproved FAILURE,\n# SETicketPlanInvalid FAILURE, SETicketPlanMissing FAILURE, SETicketPlanNotApproved FAILURE, SETicketPlanStale FAILURE,\n# SETicketPlanUnreadable FAILURE, SETicketRoadmapUnreadable FAILURE, SETicketToolMissing USAGE, SETicketUnknown USAGE,\n# SETicketUnspecified FAILURE\n\n# src/hscaffold/module/ticket/flow.py\nclass TicketFlow:\n    CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n    TICKETS_FOLDER: ClassVar[str] = \"docs/tickets\"\n    SPECS_FOLDER: ClassVar[str] = \"docs/specs\"\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    root: Path\n    console: TerminalConsole\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def harness(self) -> HarnessConfig   # raises SETicketConfigRefused (missing, unreadable or invalid file), SETicketModuleOff (modules.tickets is false)\n    def ticket_id(self, text: str) -> str   # the stripped ID; raises SETicketIdInvalid\n    def folder(self, ticket_id: str) -> Path   # <root>/docs/tickets/<ID>\n    def relative(self, path: Path) -> str   # path relative to root, written with /\n\n# src/hscaffold/module/ticket/opening/placeholder/file.py\nclass PlaceholderFile:\n    PLACEHOLDER: ClassVar[Pattern[str]]   # {{name}}, name in kebab-case, spaces allowed inside the braces\n    def __init__(self, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def fill(self, path: Path, values: Dict[str, str]) -> str   # one pass; raises SETicketPlaceholderMissing naming the placeholder that has no value",
    "wave": 2
  },
  {
    "id": "K15",
    "title": "Write the ticket row, ticket draft and plan answer models",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/ticket/__init__.py",
      "src/hscaffold/model/ticket/row/__init__.py",
      "src/hscaffold/model/ticket/row/row.py",
      "src/hscaffold/model/ticket/row/exception/__init__.py",
      "src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py",
      "src/hscaffold/model/ticket/draft/__init__.py",
      "src/hscaffold/model/ticket/draft/draft.py",
      "src/hscaffold/model/ticket/draft/exception/__init__.py",
      "src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py",
      "src/hscaffold/model/plan/answer/__init__.py",
      "src/hscaffold/model/plan/answer/answer.py",
      "src/hscaffold/model/plan/answer/exception/__init__.py",
      "src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py"
    ],
    "brief": "Write the three Pydantic models of the ticket method, so that the tests of K02 pass: the row of the roadmap, what the ticket-writer answers, and what the planner answers.\n\nFollow `src/hscaffold/model/plan/task/task.py` and its exceptions for the style: one exception per field, `mode=\"before\"` validators without `@classmethod`, `None` turned into the default, strings stripped and empty ones refused. `TicketDraft` reads and writes kebab-case keys as `PlanTask` does. `PlanAnswer.validate_tasks` validates each item as a `PlanTask` and catches `ValidationError` and `SEInvalidModelException`, so that its cause names the task and the field at fault: the planner is sent that text back.\n\nA model imports only `hscaffold.model` and `hscaffold.exception`, and never logs (D37).\n\nSpecifications: [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 5), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).\n\nInterface (the tests and the code meet on it): # Every model: Pydantic BaseModel, extra=\"forbid\", frozen=True, a Field(description=...) and a mode=\"before\" validator per field.\n# Every exception of a model subclasses its base, which subclasses SEInvalidModelException, and takes (cause, action).\n\n# src/hscaffold/model/ticket/row/row.py\nclass RoadmapTicketRow(BaseModel):\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    id: str            # required, matches ID_PATTERN\n    title: str         # required, non-empty\n    phase_title: str   # required, non-empty, the title of the phase page without its icon and anchor\n    phase_page: str    # required, non-empty, the page relative to the project root, with /\n    sprint: str        # required, non-empty, such as \"S15\"\n    epic: Optional[str] = None   # such as \"E5.2 Tickets\", an empty string is refused\n    delivers: str      # required, non-empty, plain text, its Markdown links replaced by their labels\n    where: str         # required, non-empty\n    done_when: str     # required, non-empty, plain text\n    prerequisites: List[str] = []   # distinct ticket IDs; None becomes []\n# src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py, re-exported by its package:\n# SEInvalidRoadmapTicketRowException, SERoadmapTicketRowInvalidDelivers, ...InvalidDoneWhen, ...InvalidEpic, ...InvalidId,\n# ...InvalidPhasePage, ...InvalidPhaseTitle, ...InvalidPrerequisites, ...InvalidSprint, ...InvalidTitle, ...InvalidWhere\n\n# src/hscaffold/model/ticket/draft/draft.py (keys read and written in kebab-case: \"out-of-scope\"; also accepted by field name)\nclass TicketDraft(BaseModel):\n    delivers: str             # required, non-empty Markdown\n    criteria: str             # required, non-empty Markdown\n    sections: str = \"\"        # Markdown list of linked specification sections, each with a quote\n    out_of_scope: str = \"\"    # Markdown\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py, re-exported by its package:\n# SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, ...InvalidCriteria, ...InvalidDelivers, ...InvalidOutOfScope, ...InvalidSections\n\n# src/hscaffold/model/plan/answer/answer.py\nclass PlanAnswer(BaseModel):\n    tasks: List[PlanTask]         # required, non-empty; each item a PlanTask or a dictionary that is one\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py, re-exported by its package:\n# SEInvalidPlanAnswerException, SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks (its cause names the task's id, or its position, and the refusal of PlanTask)",
    "done_when": "`uv run pytest tests/model/ticket tests/model/plan tests/convention -n 2`, `uv run ruff check src/hscaffold/model/ticket src/hscaffold/model/plan` and `uv run mypy src/hscaffold/model/ticket src/hscaffold/model/plan` pass.",
    "interface": "# Every model: Pydantic BaseModel, extra=\"forbid\", frozen=True, a Field(description=...) and a mode=\"before\" validator per field.\n# Every exception of a model subclasses its base, which subclasses SEInvalidModelException, and takes (cause, action).\n\n# src/hscaffold/model/ticket/row/row.py\nclass RoadmapTicketRow(BaseModel):\n    ID_PATTERN: ClassVar[str] = r\"^T\\d+\\.\\d{2}$\"\n    id: str            # required, matches ID_PATTERN\n    title: str         # required, non-empty\n    phase_title: str   # required, non-empty, the title of the phase page without its icon and anchor\n    phase_page: str    # required, non-empty, the page relative to the project root, with /\n    sprint: str        # required, non-empty, such as \"S15\"\n    epic: Optional[str] = None   # such as \"E5.2 Tickets\", an empty string is refused\n    delivers: str      # required, non-empty, plain text, its Markdown links replaced by their labels\n    where: str         # required, non-empty\n    done_when: str     # required, non-empty, plain text\n    prerequisites: List[str] = []   # distinct ticket IDs; None becomes []\n# src/hscaffold/model/ticket/row/exception/roadmap_ticket_row_exceptions.py, re-exported by its package:\n# SEInvalidRoadmapTicketRowException, SERoadmapTicketRowInvalidDelivers, ...InvalidDoneWhen, ...InvalidEpic, ...InvalidId,\n# ...InvalidPhasePage, ...InvalidPhaseTitle, ...InvalidPrerequisites, ...InvalidSprint, ...InvalidTitle, ...InvalidWhere\n\n# src/hscaffold/model/ticket/draft/draft.py (keys read and written in kebab-case: \"out-of-scope\"; also accepted by field name)\nclass TicketDraft(BaseModel):\n    delivers: str             # required, non-empty Markdown\n    criteria: str             # required, non-empty Markdown\n    sections: str = \"\"        # Markdown list of linked specification sections, each with a quote\n    out_of_scope: str = \"\"    # Markdown\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/ticket/draft/exception/ticket_draft_exceptions.py, re-exported by its package:\n# SEInvalidTicketDraftException, SETicketDraftInvalidAssumptions, ...InvalidCriteria, ...InvalidDelivers, ...InvalidOutOfScope, ...InvalidSections\n\n# src/hscaffold/model/plan/answer/answer.py\nclass PlanAnswer(BaseModel):\n    tasks: List[PlanTask]         # required, non-empty; each item a PlanTask or a dictionary that is one\n    assumptions: List[str] = []   # non-empty strings; None becomes []\n# src/hscaffold/model/plan/answer/exception/plan_answer_exceptions.py, re-exported by its package:\n# SEInvalidPlanAnswerException, SEPlanAnswerInvalidAssumptions, SEPlanAnswerInvalidTasks (its cause names the task's id, or its position, and the refusal of PlanTask)",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "Write the specification item index and the ticket check",
    "agent": "implementer",
    "depends_on": [
      "K04"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/item/__init__.py",
      "src/hscaffold/module/ticket/opening/item/index.py",
      "src/hscaffold/module/ticket/opening/check/__init__.py",
      "src/hscaffold/module/ticket/opening/check/check.py"
    ],
    "brief": "Write the two classes that keep a ticket to what the specifications state, so that the tests of K04 pass.\n\n`SpecItemIndex` finds the IDs a text cites and the page of each. A page's file name starts with its ID in lower case (`uc-f5-01-...`, `d41-...`); an `NFR-` ID is written inside a page of `05-non-functional/`. Read the tree once and keep it.\n\n`TicketCheck` gives the problems of a `TICKET.md`: a missing section, a relative link whose target does not exist, an ID no page holds, and no link to a specification page outside the roadmap. It returns the problems and raises nothing: the callers decide. It must not depend on the specification checks of T3.07, whose interface is not known yet.\n\nSpecifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (steps 3 and 6), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md) (Format and validation), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/item/index.py\nclass SpecItemIndex:\n    ITEM: ClassVar[Pattern[str]]   # UC|FL|BR|E|S|REQ|I-(F<n>|T<nn>)-<nn>, NFR-<WORD>-<nn>, D<n>, Q<n>, as whole words\n    TEMPLATES_FOLDER: ClassVar[str] = \"_templates\"\n    NON_FUNCTIONAL_FOLDER: ClassVar[str] = \"05-non-functional\"\n    specs: Path\n    def __init__(self, specs: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None   # specs: the specifications folder, which may be absent\n    def cited(self, text: str) -> List[str]   # the IDs a text cites, once each, in order, \"X to Y\" ranges of one prefix and owner expanded\n    def page(self, item: str) -> Optional[Path]   # the page of an ID, None when no page holds it\n    def missing(self, items: List[str]) -> List[str]   # the IDs with no page, in order\n\n# src/hscaffold/module/ticket/opening/check/check.py\nclass TicketCheck:\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Roadmap\", \"## What it delivers\", \"## Specifications\", \"## Acceptance criteria\", \"## Out of scope\")\n    ROADMAP_FOLDER: ClassVar[str] = \"00-vision/roadmap\"   # below the specifications folder\n    specs: Path\n    index: SpecItemIndex\n    def __init__(self, specs: Path, index: Optional[SpecItemIndex] = None, logger: Optional[Logger] = None) -> None\n    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]   # one sentence per problem, empty when sound; links are resolved from folder, the ticket's folder; specs=False checks the sections and the links only",
    "done_when": "`uv run pytest tests/module/ticket/opening/item tests/module/ticket/opening/check tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/opening/item/index.py\nclass SpecItemIndex:\n    ITEM: ClassVar[Pattern[str]]   # UC|FL|BR|E|S|REQ|I-(F<n>|T<nn>)-<nn>, NFR-<WORD>-<nn>, D<n>, Q<n>, as whole words\n    TEMPLATES_FOLDER: ClassVar[str] = \"_templates\"\n    NON_FUNCTIONAL_FOLDER: ClassVar[str] = \"05-non-functional\"\n    specs: Path\n    def __init__(self, specs: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None   # specs: the specifications folder, which may be absent\n    def cited(self, text: str) -> List[str]   # the IDs a text cites, once each, in order, \"X to Y\" ranges of one prefix and owner expanded\n    def page(self, item: str) -> Optional[Path]   # the page of an ID, None when no page holds it\n    def missing(self, items: List[str]) -> List[str]   # the IDs with no page, in order\n\n# src/hscaffold/module/ticket/opening/check/check.py\nclass TicketCheck:\n    SECTIONS: ClassVar[Tuple[str, ...]] = (\"## Roadmap\", \"## What it delivers\", \"## Specifications\", \"## Acceptance criteria\", \"## Out of scope\")\n    ROADMAP_FOLDER: ClassVar[str] = \"00-vision/roadmap\"   # below the specifications folder\n    specs: Path\n    index: SpecItemIndex\n    def __init__(self, specs: Path, index: Optional[SpecItemIndex] = None, logger: Optional[Logger] = None) -> None\n    def problems(self, text: str, folder: Path, specs: bool = True) -> List[str]   # one sentence per problem, empty when sound; links are resolved from folder, the ticket's folder; specs=False checks the sections and the links only",
    "wave": 2
  },
  {
    "id": "K18",
    "title": "Write the progress file of a ticket",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/progress/__init__.py",
      "src/hscaffold/module/ticket/opening/progress/file.py"
    ],
    "brief": "Write the one class that reads and writes a ticket's `PROGRESS.md`, so that the tests of K05 pass: the header, the assumptions and the events. Read and write through `hscaffold.managed.text.file.TextFile`, so that the bytes are the same on every system, and keep what a person wrote elsewhere in the file.\n\nIts folder is named `progress/`, and it is not the live report of `src/hscaffold/orchestrator/progress/`, which it does not touch.\n\nSpecifications: [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (Files written), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (Files written), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/progress/file.py\nclass TicketProgressFile:\n    FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n    HEADER: ClassVar[str] = \"# Progress of {ticket}\"   # ticket is the name of the ticket's folder\n    ASSUMPTIONS: ClassVar[str] = \"## Assumptions\"\n    EVENTS: ClassVar[str] = \"## Events\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> None   # writes the header line and nothing else; does nothing when the file exists\n    def assumptions(self) -> List[str]   # [] when the file or the section is absent\n    def add_assumptions(self, assumptions: List[str]) -> None   # one \"- <text>\" line each, none twice; a line break inside a text becomes a space\n    def events(self) -> List[str]   # the texts, oldest first, without their time\n    def add_event(self, text: str, moment: Optional[datetime] = None) -> None   # \"- <UTC time as 2026-12-15T10:00:00Z> <text>\", now when moment is None",
    "done_when": "`uv run pytest tests/module/ticket/opening/progress tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/opening/progress/file.py\nclass TicketProgressFile:\n    FILE_NAME: ClassVar[str] = \"PROGRESS.md\"\n    HEADER: ClassVar[str] = \"# Progress of {ticket}\"   # ticket is the name of the ticket's folder\n    ASSUMPTIONS: ClassVar[str] = \"## Assumptions\"\n    EVENTS: ClassVar[str] = \"## Events\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def create(self) -> None   # writes the header line and nothing else; does nothing when the file exists\n    def assumptions(self) -> List[str]   # [] when the file or the section is absent\n    def add_assumptions(self, assumptions: List[str]) -> None   # one \"- <text>\" line each, none twice; a line break inside a text becomes a space\n    def events(self) -> List[str]   # the texts, oldest first, without their time\n    def add_event(self, text: str, moment: Optional[datetime] = None) -> None   # \"- <UTC time as 2026-12-15T10:00:00Z> <text>\", now when moment is None",
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Write the roadmap reader",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/roadmap/__init__.py",
      "src/hscaffold/module/ticket/opening/roadmap/roadmap.py"
    ],
    "brief": "Write the class that reads a ticket's row from the phase pages of the roadmap and its prerequisites from the ticket graph, so that the tests of K03 pass.\n\n- Read the pages through `TextFile`, so that line ends and the byte order mark do not count. Split a table line on the `|` that are not escaped.\n- The sprint is the one of the `### <a id=\"s<nn>\"></a>S<nn>: ...` heading above the row. The phase title is the H1 without its leading icon. The epic is the row of the epic table whose ticket cell holds the ID, its `X to Y` ranges expanded inside one phase.\n- Replace each Markdown link by its label: the links are relative to the phase page and would be wrong in the ticket. The IDs stay in the text.\n- The nearest IDs of an unknown ticket come from `difflib.get_close_matches`.\n\nThe real pages to read as examples are the [P5 page](docs/specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md) and the [ticket graph](docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json).\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (step 2, error flow 1), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/roadmap/roadmap.py\nclass Roadmap:\n    PHASES_FOLDER: ClassVar[str] = \"docs/specs/00-vision/roadmap/phases\"\n    GRAPH_FILE: ClassVar[str] = \"gantt/ticket-graph.json\"   # {\"tickets\": {\"T1.01\": {\"deps\": [...], \"sprint\": \"S01\", ...}}}\n    NEAREST_MAX: ClassVar[int] = 3\n    root: Path\n    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def ids(self) -> List[str]   # the IDs that have a row in a phase page, sorted\n    def find(self, ticket_id: str) -> RoadmapTicketRow   # raises SETicketUnknown, SETicketRoadmapUnreadable\n# A row is a table line of exactly four cells whose first cell starts with the ID then a space and the title. Pages are PHASES_FOLDER/*.md, sorted.\n\n# Uses hscaffold.model.ticket.row.row.RoadmapTicketRow with the fields\n#   id, title, phase_title, phase_page, sprint, epic: Optional[str] (\"E5.2 Tickets\"), delivers, where, done_when, prerequisites: List[str]\n#   phase_page is relative to the root with /; delivers, where and done_when hold the labels of their Markdown links, never the links.\n# Uses hscaffold.module.ticket.exception.SETicketUnknown (cause \"Unknown ticket <ID>.\") and SETicketRoadmapUnreadable, both (cause, action).",
    "done_when": "`uv run pytest tests/module/ticket/opening/roadmap tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/opening/roadmap/roadmap.py\nclass Roadmap:\n    PHASES_FOLDER: ClassVar[str] = \"docs/specs/00-vision/roadmap/phases\"\n    GRAPH_FILE: ClassVar[str] = \"gantt/ticket-graph.json\"   # {\"tickets\": {\"T1.01\": {\"deps\": [...], \"sprint\": \"S01\", ...}}}\n    NEAREST_MAX: ClassVar[int] = 3\n    root: Path\n    def __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def ids(self) -> List[str]   # the IDs that have a row in a phase page, sorted\n    def find(self, ticket_id: str) -> RoadmapTicketRow   # raises SETicketUnknown, SETicketRoadmapUnreadable\n# A row is a table line of exactly four cells whose first cell starts with the ID then a space and the title. Pages are PHASES_FOLDER/*.md, sorted.\n\n# Uses hscaffold.model.ticket.row.row.RoadmapTicketRow with the fields\n#   id, title, phase_title, phase_page, sprint, epic: Optional[str] (\"E5.2 Tickets\"), delivers, where, done_when, prerequisites: List[str]\n#   phase_page is relative to the root with /; delivers, where and done_when hold the labels of their Markdown links, never the links.\n# Uses hscaffold.module.ticket.exception.SETicketUnknown (cause \"Unknown ticket <ID>.\") and SETicketRoadmapUnreadable, both (cause, action).",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "Write the agent call of a ticket",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/agent/__init__.py",
      "src/hscaffold/module/ticket/opening/agent/agent.py"
    ],
    "brief": "Write the class through which the ticket module asks one agent, the ticket-writer or the planner, for a structured answer, so that the tests of K06 pass.\n\n- The run is the one of T5.02: build the request with `AgentRunRequestBuilder` (`src/hscaffold/orchestrator/run/agent/request.py`), then `AgentRunFactory(adapter, request).create()` and `await run.execute()`, and read `run.result`. Never call the constructor of `AgentRun`, and start no process here.\n- The engine writes the ticket and the plan itself, so both kinds run with the builder's `READ_ONLY_TOOLS`: `build` gives the ticket-writer editing tools, so replace them with `request.model_copy(update={\"tools\": ...})`.\n- With no adapter given, load the adapters with `Toolset.adapters(config, AiToolScope.PROJECT, AiToolScope.PROJECT)` (`src/hscaffold/module/lifecycle/toolset/toolset.py`), which gives every tool in configuration order, and take the first.\n- **Never log or quote the prompt or the answer**, only the ticket, the kind and the status.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md) (Adapters involved, AI involvement), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 4 and 5).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/agent/agent.py\nclass TicketAgent:\n    TIMEOUT_S: ClassVar[int] = 1800\n    root: Path\n    adapter: Optional[AiToolAdapter]\n    def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None\n    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter   # the given adapter, else the one of the first tool of ai-tools; raises SETicketToolMissing when the list is empty\n    async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str]) -> Dict[str, JsonValue]\n        # fills the template, runs one agent of the kind in root with AgentTool.READ and AgentTool.SEARCH only and the kind's own tier, and returns its structured answer\n        # raises SETicketAgentAnswerInvalid when the run's status is not done or the answer is no JSON object, SETicketPlaceholderMissing, and what AgentRun raises, unchanged\n\n# Uses hscaffold.module.ticket.opening.placeholder.file.PlaceholderFile.fill(path: Path, values: Dict[str, str]) -> str, whose placeholders read {{name}}.\n# Uses hscaffold.module.ticket.exception: SETicketAgentAnswerInvalid (exit 1), SETicketToolMissing (exit 2), SETicketPlaceholderMissing (exit 1), all (cause, action).\n# Uses hscaffold.module.lifecycle.toolset.toolset.Toolset, hscaffold.orchestrator.run.agent.request.AgentRunRequestBuilder and hscaffold.orchestrator.run.agent.factory.factory.AgentRunFactory.",
    "done_when": "`uv run pytest tests/module/ticket/opening/agent tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/opening/agent/agent.py\nclass TicketAgent:\n    TIMEOUT_S: ClassVar[int] = 1800\n    root: Path\n    adapter: Optional[AiToolAdapter]\n    def __init__(self, root: Path, adapter: Optional[AiToolAdapter] = None, toolset: Optional[Toolset] = None, logger: Optional[Logger] = None) -> None\n    def adapter_for(self, config: HarnessConfig) -> AiToolAdapter   # the given adapter, else the one of the first tool of ai-tools; raises SETicketToolMissing when the list is empty\n    async def ask(self, config: HarnessConfig, kind: AgentKind, ticket_id: str, template: Path, values: Dict[str, str]) -> Dict[str, JsonValue]\n        # fills the template, runs one agent of the kind in root with AgentTool.READ and AgentTool.SEARCH only and the kind's own tier, and returns its structured answer\n        # raises SETicketAgentAnswerInvalid when the run's status is not done or the answer is no JSON object, SETicketPlaceholderMissing, and what AgentRun raises, unchanged\n\n# Uses hscaffold.module.ticket.opening.placeholder.file.PlaceholderFile.fill(path: Path, values: Dict[str, str]) -> str, whose placeholders read {{name}}.\n# Uses hscaffold.module.ticket.exception: SETicketAgentAnswerInvalid (exit 1), SETicketToolMissing (exit 2), SETicketPlaceholderMissing (exit 1), all (cause, action).\n# Uses hscaffold.module.lifecycle.toolset.toolset.Toolset, hscaffold.orchestrator.run.agent.request.AgentRunRequestBuilder and hscaffold.orchestrator.run.agent.factory.factory.AgentRunFactory.",
    "wave": 3
  },
  {
    "id": "K21",
    "title": "Write the plan file, its page and its waves",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/__init__.py",
      "src/hscaffold/module/ticket/plan/file.py",
      "src/hscaffold/module/ticket/plan/arrangement/__init__.py",
      "src/hscaffold/module/ticket/plan/arrangement/arrangement.py",
      "src/hscaffold/module/ticket/plan/page/__init__.py",
      "src/hscaffold/module/ticket/plan/page/page.py"
    ],
    "brief": "Write the three classes that make and read `PLAN.md`, so that the tests of K08 pass.\n\n- `PlanArrangement` uses `TaskGraph` (`src/hscaffold/orchestrator/graph/graph.py`), which refuses two tasks of one wave that own one file: catch `SEGraphFileShared`, whose `task_ids` hold the tasks in plan order, make the second depend on the first with `model_copy`, log the move and try again. Two tasks of one wave have no path between them, so that no cycle can appear. Every other refusal goes through.\n- `PlanPage` renders the view. `.claude/scripts/bootstrap_harness/plans/rendering/plan_view.py` shows the same view in the bootstrap harness: take its escaping of table cells, Mermaid labels and fences as the example, write it new, and import nothing from it.\n- `TicketPlanFile` is the one class that reads and writes the file. The json block is the only source of the graph: one array, the keys in kebab-case as `PlanTask` writes them, indented, non-ASCII letters kept. The status line is the very first line of the file. `current()` compares the text between the two markers with what the block renders now, so that an edited block is found.\n\nSpecifications: [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (steps 6 and 7), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md) (error flow 1), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/arrangement/arrangement.py\nclass PlanArrangement:\n    AGENT_ROLES: ClassVar[Dict[str, AgentRole]]   # test-writer TESTS; implementer and frontend-implementer CODE; doc-writer OTHER: the only agents a plan may use\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]   # TaskGraph(tasks, AGENT_ROLES).waves(); raises SEGraphError\n    def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]\n        # the tasks in plan order, a task that shares a file with an earlier one of its wave made to depend on it, and one sentence per move\n        # (\"K03 moved to a later wave: it shares <file> with K02.\"); raises every other SEGraphError\n\n# src/hscaffold/module/ticket/plan/page/page.py\nclass PlanPage:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def render(self, waves: List[List[PlanTask]]) -> str   # \"## Waves\" (table), \"## Dependency graph\" (one ```mermaid flowchart), \"## Tasks\" (\"### <ID>: <title>\" per task)\n\n# src/hscaffold/module/ticket/plan/file.py\nclass TicketPlanFile:\n    FILE_NAME: ClassVar[str] = \"PLAN.md\"\n    AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    PUSH_PREFIX: ClassVar[str] = \"**Push:**\"\n    VIEW_START: ClassVar[str] = \"<!-- plan:view -->\"\n    VIEW_END: ClassVar[str] = \"<!-- /plan:view -->\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, page: Optional[PlanPage] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def exists(self) -> bool\n    def write(self, title: str, tasks: List[PlanTask]) -> None   # AWAITING as the very first line, \"# Plan of <folder name>: <title>\", the view between its markers, then the tasks as one json array in a fenced json block inside <details>; raises SEGraphError and writes nothing then\n    def tasks(self) -> List[PlanTask]   # read from the json block; raises SETicketPlanUnreadable (no file, not one json block, not JSON, a task refused, naming the task and the field)\n    def waves(self) -> List[List[PlanTask]]   # of tasks(); raises SETicketPlanUnreadable, SEGraphError\n    def approved(self) -> bool   # the status line is exactly APPROVED\n    def push(self) -> str   # \"-\" with no push line, \"AWAITING CODE REVIEW\" or \"APPROVED\"\n    def current(self) -> bool   # the text between the markers is what the json block renders; False when the graph of the block is invalid\n    def void(self) -> None   # writes AWAITING in place of the status line\n\n# PlanTask: hscaffold.model.plan.task.task; AgentRole: hscaffold.model.plan.enums; TaskGraph: hscaffold.orchestrator.graph.graph; SEGraphError and its subclasses: hscaffold.orchestrator.exception; SETicketPlanUnreadable: hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/plan/test_file.py tests/module/ticket/plan/arrangement tests/module/ticket/plan/page tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/plan/arrangement/arrangement.py\nclass PlanArrangement:\n    AGENT_ROLES: ClassVar[Dict[str, AgentRole]]   # test-writer TESTS; implementer and frontend-implementer CODE; doc-writer OTHER: the only agents a plan may use\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def waves(self, tasks: List[PlanTask]) -> List[List[PlanTask]]   # TaskGraph(tasks, AGENT_ROLES).waves(); raises SEGraphError\n    def arrange(self, tasks: List[PlanTask]) -> Tuple[List[PlanTask], List[str]]\n        # the tasks in plan order, a task that shares a file with an earlier one of its wave made to depend on it, and one sentence per move\n        # (\"K03 moved to a later wave: it shares <file> with K02.\"); raises every other SEGraphError\n\n# src/hscaffold/module/ticket/plan/page/page.py\nclass PlanPage:\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def render(self, waves: List[List[PlanTask]]) -> str   # \"## Waves\" (table), \"## Dependency graph\" (one ```mermaid flowchart), \"## Tasks\" (\"### <ID>: <title>\" per task)\n\n# src/hscaffold/module/ticket/plan/file.py\nclass TicketPlanFile:\n    FILE_NAME: ClassVar[str] = \"PLAN.md\"\n    AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n    APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n    PUSH_PREFIX: ClassVar[str] = \"**Push:**\"\n    VIEW_START: ClassVar[str] = \"<!-- plan:view -->\"\n    VIEW_END: ClassVar[str] = \"<!-- /plan:view -->\"\n    folder: Path\n    path: Path   # folder / FILE_NAME\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, page: Optional[PlanPage] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def exists(self) -> bool\n    def write(self, title: str, tasks: List[PlanTask]) -> None   # AWAITING as the very first line, \"# Plan of <folder name>: <title>\", the view between its markers, then the tasks as one json array in a fenced json block inside <details>; raises SEGraphError and writes nothing then\n    def tasks(self) -> List[PlanTask]   # read from the json block; raises SETicketPlanUnreadable (no file, not one json block, not JSON, a task refused, naming the task and the field)\n    def waves(self) -> List[List[PlanTask]]   # of tasks(); raises SETicketPlanUnreadable, SEGraphError\n    def approved(self) -> bool   # the status line is exactly APPROVED\n    def push(self) -> str   # \"-\" with no push line, \"AWAITING CODE REVIEW\" or \"APPROVED\"\n    def current(self) -> bool   # the text between the markers is what the json block renders; False when the graph of the block is invalid\n    def void(self) -> None   # writes AWAITING in place of the status line\n\n# PlanTask: hscaffold.model.plan.task.task; AgentRole: hscaffold.model.plan.enums; TaskGraph: hscaffold.orchestrator.graph.graph; SEGraphError and its subclasses: hscaffold.orchestrator.exception; SETicketPlanUnreadable: hscaffold.module.ticket.exception.",
    "wave": 3
  },
  {
    "id": "K29",
    "title": "Write the README of the ticket models",
    "agent": "doc-writer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "src/hscaffold/model/ticket/README.md",
      "src/hscaffold/model/ticket/.graphify/graph.svg",
      "src/hscaffold/model/ticket/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Write the README of the new package of the ticket models, in the shape of the `readme` skill (`.claude/skills/readme/`) and of `src/hscaffold/model/rule/README.md`, and draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model/ticket`.\n\nExplain from the code the two models it holds, the row of the roadmap and the draft of the ticket-writer: their fields, their rules, their exceptions, and who reads them, the ticket module. Say that the plan's own models are in `src/hscaffold/model/plan/`. State only what the code does.\n\nSpecifications: [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [D37](docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/ticket` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Write the opening of a ticket and its template",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14",
      "K15",
      "K16",
      "K17",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/template/__init__.py",
      "src/hscaffold/module/ticket/opening/template/template.py",
      "src/hscaffold/module/ticket/opening/template/ticket.md",
      "src/hscaffold/module/ticket/opening/template/ticket-writer.md",
      "src/hscaffold/module/ticket/opening/opening.py"
    ],
    "brief": "Write the flow of `hscaffold ticket open`, its page template and the prompt of the ticket-writer, so that the tests of K07 pass.\n\nThe order of `open`: the ID, the configuration, the roadmap row, then an existing `TICKET.md` that passes its check (print the two lines, write nothing, start no agent), then the items the row's `delivers` and `done_when` cite (any with no page raises `SETicketItemUnknown`, before any agent starts and with nothing written), then the agent, the draft (`TicketDraft.model_validate`, whose refusals become `SETicketAgentAnswerInvalid`), the rendered page, its check, and last the files.\n\n- The engine writes the links of the roadmap and of the items itself, relative to the ticket's folder and with `/`: the agent writes only the prose of the sections.\n- A text that fails the check is written as `TICKET.md.rejected` in the ticket's folder, so that its links still resolve, and `TICKET.md` is never left half written. An existing `TICKET.md` that fails the check is kept the same way before a sound one replaces it.\n- With `modules.specs` false, no item is looked up, the ticket links its roadmap page only, the check runs with `specs=False` and `NO_SPECS` is recorded.\n- `PROGRESS.md` is created with its header, then the assumptions are added.\n\nThe prompt tells the agent to read the specifications, to state nothing they and the roadmap do not state, to give the most conservative option as an assumption for what they do not answer, to write no file, and to answer with one JSON object and nothing else: `delivers`, `criteria` (the done-when plus the Given, When, Then criteria of the use cases and rules, each linked), `sections` (only when the row names no item: the sections that settle the ticket, each linked with one line quoting it), `out-of-scope`, `assumptions`. Links are relative to `docs/tickets/<ID>/`.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-01](docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/opening/template/template.py, with ticket.md (the page) and ticket-writer.md (the prompt) beside it\nclass TicketTemplate:\n    PAGE_FILE: ClassVar[str] = \"ticket.md\"\n    PROMPT_FILE: ClassVar[str] = \"ticket-writer.md\"   # its first line is \"Agent: ticket-writer\"; its placeholders: ticket, title, delivers, where, done-when, items, specs-folder\n    def __init__(self, placeholder: Optional[PlaceholderFile] = None, logger: Optional[Logger] = None) -> None\n    def prompt_path(self) -> Path\n    def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str\n        # items: each ID with its link relative to the ticket's folder; the sections of the page, in order:\n        # \"# <ID>: <title>\", \"## Roadmap\" (phase, sprint, epic, where, prerequisites or none), \"## What it delivers\", \"## Specifications\" (\"- [<ID>](<link>)\" per item, then draft.sections),\n        # \"## Acceptance criteria\" (the done-when of the roadmap, then draft.criteria), \"## Out of scope\" (draft.out_of_scope, or none)\n\n# src/hscaffold/module/ticket/opening/opening.py\nclass TicketOpening(TicketFlow):\n    FILE_NAME: ClassVar[str] = \"TICKET.md\"\n    REJECTED_NAME: ClassVar[str] = \"TICKET.md.rejected\"   # in the ticket's folder\n    NO_SPECS: ClassVar[str] = \"The specs module is off, so the ticket links its roadmap row only.\"   # the assumption recorded then\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def open(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS, after printing two lines on the console: the path of TICKET.md relative to the root, then \"hscaffold ticket plan <ID>\"\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketRoadmapUnreadable, SETicketItemUnknown (names every ID with no page),\n        # SETicketUnspecified (no item in the row and no specification link in draft.sections), SETicketAgentAnswerInvalid (the draft is refused), SETicketCheckFailed (its cause lists each problem)\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where, done_when, prerequisites.\n# TicketDraft (hscaffold.model.ticket.draft.draft): delivers, criteria, sections = \"\", out_of_scope = \"\" (key \"out-of-scope\"), assumptions = [].\n# TicketCheck(specs: Path).problems(text: str, folder: Path, specs: bool = True) -> List[str] (hscaffold.module.ticket.opening.check.check).\n# The exceptions are in hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/opening tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/opening/template/template.py, with ticket.md (the page) and ticket-writer.md (the prompt) beside it\nclass TicketTemplate:\n    PAGE_FILE: ClassVar[str] = \"ticket.md\"\n    PROMPT_FILE: ClassVar[str] = \"ticket-writer.md\"   # its first line is \"Agent: ticket-writer\"; its placeholders: ticket, title, delivers, where, done-when, items, specs-folder\n    def __init__(self, placeholder: Optional[PlaceholderFile] = None, logger: Optional[Logger] = None) -> None\n    def prompt_path(self) -> Path\n    def render(self, row: RoadmapTicketRow, roadmap_link: str, items: Dict[str, str], draft: TicketDraft) -> str\n        # items: each ID with its link relative to the ticket's folder; the sections of the page, in order:\n        # \"# <ID>: <title>\", \"## Roadmap\" (phase, sprint, epic, where, prerequisites or none), \"## What it delivers\", \"## Specifications\" (\"- [<ID>](<link>)\" per item, then draft.sections),\n        # \"## Acceptance criteria\" (the done-when of the roadmap, then draft.criteria), \"## Out of scope\" (draft.out_of_scope, or none)\n\n# src/hscaffold/module/ticket/opening/opening.py\nclass TicketOpening(TicketFlow):\n    FILE_NAME: ClassVar[str] = \"TICKET.md\"\n    REJECTED_NAME: ClassVar[str] = \"TICKET.md.rejected\"   # in the ticket's folder\n    NO_SPECS: ClassVar[str] = \"The specs module is off, so the ticket links its roadmap row only.\"   # the assumption recorded then\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def open(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS, after printing two lines on the console: the path of TICKET.md relative to the root, then \"hscaffold ticket plan <ID>\"\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketRoadmapUnreadable, SETicketItemUnknown (names every ID with no page),\n        # SETicketUnspecified (no item in the row and no specification link in draft.sections), SETicketAgentAnswerInvalid (the draft is refused), SETicketCheckFailed (its cause lists each problem)\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where, done_when, prerequisites.\n# TicketDraft (hscaffold.model.ticket.draft.draft): delivers, criteria, sections = \"\", out_of_scope = \"\" (key \"out-of-scope\"), assumptions = [].\n# TicketCheck(specs: Path).problems(text: str, folder: Path, specs: bool = True) -> List[str] (hscaffold.module.ticket.opening.check.check).\n# The exceptions are in hscaffold.module.ticket.exception.",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "Write the held files and the planner's facts",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K15",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/holding/__init__.py",
      "src/hscaffold/module/ticket/plan/holding/holding.py",
      "src/hscaffold/module/ticket/plan/fact/__init__.py",
      "src/hscaffold/module/ticket/plan/fact/facts.py"
    ],
    "brief": "Write the two classes that gather, by script and never by a model, what the planner must know before it plans, so that the tests of K09 pass.\n\n- `TicketHolding` reads the plans of the other tickets. It only informs: the start rule that holds a run is T5.11's, and nothing is refused here. A plan that cannot be read is logged at `WARNING` and skipped.\n- `PlannerFacts` writes `tests-evidences/planner-facts.md` from the holdings, the folders of the row's `where` and the plans of the prerequisites, whose pinned interfaces are copied as they are. The language packs declare no folder limit yet, so the file gives the number of files of each folder and no verdict. The same inputs give the same bytes: no time in the file, everything sorted.\n\nSpecifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 3, error flow 5), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [NFR-PLAT-01](docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/holding/holding.py\nclass TicketHolding:\n    tickets: Path   # the folder of the tickets\n    def __init__(self, tickets: Path, logger: Optional[Logger] = None) -> None\n    def held(self, ticket_id: str) -> Dict[str, List[str]]   # each other open ticket, sorted, with the sorted files its plan lists; open: it has a PLAN.md whose push() is not \"APPROVED\"\n    def holders(self, ticket_id: str, files: List[str]) -> List[str]   # \"T1.02 (<file>, <file>)\" per other open ticket that holds one of the files\n\n# src/hscaffold/module/ticket/plan/fact/facts.py\nclass PlannerFacts:\n    FILE_NAME: ClassVar[str] = \"tests-evidences/planner-facts.md\"\n    root: Path\n    tickets: Path\n    def __init__(self, root: Path, tickets: Path, holding: Optional[TicketHolding] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path   # writes <tickets>/<ID>/tests-evidences/planner-facts.md and gives its path\n        # sections: \"## Open tickets\", \"## Shared files\", \"## Folders\", \"## Prerequisites\"; an empty section says \"None.\"\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask] (raises SETicketPlanUnreadable), push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\").\n# Uses RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where (paths between backticks, separated by commas), done_when, prerequisites: List[str].",
    "done_when": "`uv run pytest tests/module/ticket/plan/holding tests/module/ticket/plan/fact tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/plan/holding/holding.py\nclass TicketHolding:\n    tickets: Path   # the folder of the tickets\n    def __init__(self, tickets: Path, logger: Optional[Logger] = None) -> None\n    def held(self, ticket_id: str) -> Dict[str, List[str]]   # each other open ticket, sorted, with the sorted files its plan lists; open: it has a PLAN.md whose push() is not \"APPROVED\"\n    def holders(self, ticket_id: str, files: List[str]) -> List[str]   # \"T1.02 (<file>, <file>)\" per other open ticket that holds one of the files\n\n# src/hscaffold/module/ticket/plan/fact/facts.py\nclass PlannerFacts:\n    FILE_NAME: ClassVar[str] = \"tests-evidences/planner-facts.md\"\n    root: Path\n    tickets: Path\n    def __init__(self, root: Path, tickets: Path, holding: Optional[TicketHolding] = None, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) -> None\n    def write(self, row: RoadmapTicketRow) -> Path   # writes <tickets>/<ID>/tests-evidences/planner-facts.md and gives its path\n        # sections: \"## Open tickets\", \"## Shared files\", \"## Folders\", \"## Prerequisites\"; an empty section says \"None.\"\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask] (raises SETicketPlanUnreadable), push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\").\n# Uses RoadmapTicketRow (hscaffold.model.ticket.row.row): id, title, phase_title, phase_page, sprint, epic, delivers, where (paths between backticks, separated by commas), done_when, prerequisites: List[str].",
    "wave": 4
  },
  {
    "id": "K23",
    "title": "Write the plan view",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/screen/__init__.py",
      "src/hscaffold/module/ticket/plan/screen/screen.py"
    ],
    "brief": "Write the plan view of S-F5-02, so that the tests of K10 pass. Everything goes through `TerminalConsole`, as `src/hscaffold/module/rule/check/report_screen.py` does: pad the columns of the tasks as lines, since the console's table has two columns only, and take the width from `console.probe.width()`, `None` meaning no limit.\n\nThe status is always a word. The header uses the command name `ticket`, which has its icon in the theme. The line that names the approval writes it exactly as the person must type it. The screen asks nothing and changes nothing.\n\nSpecifications: [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md) (step 8), [REQ-T09-03](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-03-plain-output-without-a-tty-or-with-no-color.md), [REQ-T09-07](docs/specs/03-technical/t09-terminal-experience/requirements/req-t09-07-colours-and-icons-in-every-output.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/screen/screen.py\nclass PlanScreen:\n    COMMAND: ClassVar[str] = \"ticket\"\n    NARROW_COLS_MAX: ClassVar[int] = 79   # at this width or less, two lines per task\n    EMPTY: ClassVar[str] = \"No plan yet. Run: hscaffold ticket plan {ticket}\"\n    STALE: ClassVar[str] = \"STALE: render again before approving\"\n    console: TerminalConsole\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def show(self, ticket_id: str, title: str, plan: TicketPlanFile, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # location: the path of PLAN.md relative to the project root, with /\n        # prints in order: the header \"Plan of <ID> <title>\", \"Plan: AWAITING APPROVAL|APPROVED   Push: <plan.push()>\", STALE when plan.current() is false,\n        # the waves (\"Wave 1\", then per task its ID, agent, title, \"after <IDs>\" when it has dependencies, and its files), \"<n> tasks, <m> waves, up to <k> agents at once. Held by: <holders, or nothing>.\",\n        # \"Assumptions: none.\" or one line per assumption, \"To approve: set the line `**Plan:** 🟢 Approved` in <location>\", \"Then run: hscaffold ticket run <ID>\"\n        # the two last lines only while the plan awaits approval; raises SETicketPlanUnreadable, SEGraphError\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, waves() -> List[List[PlanTask]], approved() -> bool, push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\"), current() -> bool; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses OrchestratorConfig().max_agents (hscaffold.model.config.orchestrator.config).",
    "done_when": "`uv run pytest tests/module/ticket/plan/screen tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/plan/screen/screen.py\nclass PlanScreen:\n    COMMAND: ClassVar[str] = \"ticket\"\n    NARROW_COLS_MAX: ClassVar[int] = 79   # at this width or less, two lines per task\n    EMPTY: ClassVar[str] = \"No plan yet. Run: hscaffold ticket plan {ticket}\"\n    STALE: ClassVar[str] = \"STALE: render again before approving\"\n    console: TerminalConsole\n    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def show(self, ticket_id: str, title: str, plan: TicketPlanFile, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # location: the path of PLAN.md relative to the project root, with /\n        # prints in order: the header \"Plan of <ID> <title>\", \"Plan: AWAITING APPROVAL|APPROVED   Push: <plan.push()>\", STALE when plan.current() is false,\n        # the waves (\"Wave 1\", then per task its ID, agent, title, \"after <IDs>\" when it has dependencies, and its files), \"<n> tasks, <m> waves, up to <k> agents at once. Held by: <holders, or nothing>.\",\n        # \"Assumptions: none.\" or one line per assumption, \"To approve: set the line `**Plan:** 🟢 Approved` in <location>\", \"Then run: hscaffold ticket run <ID>\"\n        # the two last lines only while the plan awaits approval; raises SETicketPlanUnreadable, SEGraphError\n\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, waves() -> List[List[PlanTask]], approved() -> bool, push() -> str (\"-\", \"AWAITING CODE REVIEW\" or \"APPROVED\"), current() -> bool; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses OrchestratorConfig().max_agents (hscaffold.model.config.orchestrator.config).",
    "wave": 4
  },
  {
    "id": "K24",
    "title": "Write the approval gate",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K14",
      "K18",
      "K21"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/approval/__init__.py",
      "src/hscaffold/module/ticket/plan/approval/gate.py"
    ],
    "brief": "Write the gate that `hscaffold ticket run` meets first, so that the tests of K11 pass. `check` is what the run of T5.07 will call before it builds anything; `answer` is what the command shows until then: the gate, then a plain refusal, since running a plan is not built by this ticket.\n\nThe gate never writes the approval: only a person does. It writes the status line in one case, back to awaiting approval, when the json block of an approved plan no longer matches its view. The approval event holds its time and no name: who may approve and who did belong to the team tickets.\n\nSpecifications: [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) (Lifecycle).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/approval/gate.py\nclass PlanApprovalGate(TicketFlow):\n    APPROVED_EVENT: ClassVar[str] = \"Plan approved\"\n    VOID_EVENT: ClassVar[str] = \"Approval void: the plan changed after its view was written\"\n    NOT_BUILT: ClassVar[str] = \"The plan of {ticket} is approved, but running a plan is not available yet: nothing was built.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def check(self, ticket_id: str) -> None   # passes for an approved and current plan, and records APPROVED_EVENT unless it is the latest of the two events\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale (after void() and VOID_EVENT), SETicketPlanUnreadable\n    def answer(self, ticket_id: str) -> ExitCode   # check(), then prints NOT_BUILT and returns ExitCode.FAILURE; builds nothing\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, approved() -> bool, current() -> bool, void() -> None; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), events() -> List[str], add_event(text: str, moment: Optional[datetime] = None) -> None.\n# The exceptions are in hscaffold.module.ticket.exception, all with exit code 1 for a plan that cannot run.",
    "done_when": "`uv run pytest tests/module/ticket/plan/approval tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/plan/approval/gate.py\nclass PlanApprovalGate(TicketFlow):\n    APPROVED_EVENT: ClassVar[str] = \"Plan approved\"\n    VOID_EVENT: ClassVar[str] = \"Approval void: the plan changed after its view was written\"\n    NOT_BUILT: ClassVar[str] = \"The plan of {ticket} is approved, but running a plan is not available yet: nothing was built.\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def check(self, ticket_id: str) -> None   # passes for an approved and current plan, and records APPROVED_EVENT unless it is the latest of the two events\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketPlanMissing, SETicketPlanNotApproved, SETicketPlanStale (after void() and VOID_EVENT), SETicketPlanUnreadable\n    def answer(self, ticket_id: str) -> ExitCode   # check(), then prints NOT_BUILT and returns ExitCode.FAILURE; builds nothing\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, approved() -> bool, current() -> bool, void() -> None; its first line is \"**Plan:** 🟡 Awaiting approval\" or \"**Plan:** 🟢 Approved\".\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), events() -> List[str], add_event(text: str, moment: Optional[datetime] = None) -> None.\n# The exceptions are in hscaffold.module.ticket.exception, all with exit code 1 for a plan that cannot run.",
    "wave": 4
  },
  {
    "id": "K25",
    "title": "Write the planning of a ticket",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K20",
      "K22",
      "K23"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/planning.py",
      "src/hscaffold/module/ticket/plan/template/planner.md"
    ],
    "brief": "Write the flow of `hscaffold ticket plan` and the prompt of the planner, so that the tests of K12 pass.\n\nThe order of `plan`: the ID and the configuration; `TicketOpening.open` when there is no `TICKET.md`; its check with `TicketCheck` (`specs` from `modules.specs`); an existing plan (approved: refuse and say why, awaiting: show it and stop); the facts with `PlannerFacts.write`; the planner with `TicketAgent.ask(config, AgentKind.PLANNER, ...)`; `PlanAnswer.model_validate`, then `PlanArrangement.arrange`; `TicketPlanFile.write`; the events and the assumptions in `PROGRESS.md`; the plan view with `PlanScreen.show`, its holders from `TicketHolding.holders` and its assumptions from `TicketProgressFile.assumptions`. The title comes from `Roadmap.find`.\n\n- An answer that is no structured answer, that `PlanAnswer` refuses or whose graph `SEGraphError` refuses is sent back once, with the refusal in the `problem` placeholder. The second refusal raises `SETicketPlanInvalid` from it. Errors of the AI tool itself are never retried.\n- Nothing is written to `PLAN.md` before the graph is valid, and the flow ends after the view: it runs no task of the plan.\n\nThe prompt tells the planner to start from the facts file and not to search for them again, then to read `TICKET.md` and the specifications it links; to write no file; small tasks of one concern, tests first with each code task depending on its tests, a file owned by one task per wave, the same interface text pinned for the tests and the code, a brief that links the pages it applies and stands alone; only the agents listed; the most conservative option as an assumption for what the specifications do not answer; and to answer with the one JSON object of the interface and nothing else.\n\nOut of scope here: the claim of the ticket (T5.23), the plan questions (T5.22), groups (T5.11) and `--replace`.\n\nSpecifications: [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [E-F5-02](docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/module/ticket/plan/planning.py, with template/planner.md (the prompt) in the plan folder\nclass TicketPlanning(TicketFlow):\n    PROMPT_FILE: ClassVar[str] = \"template/planner.md\"   # its first line is \"Agent: planner\"; its placeholders: ticket, title, ticket-file, facts-file, agents, problem (\"none\" the first time)\n    ANSWERS_MAX: ClassVar[int] = 2   # an invalid answer is sent back once\n    WRITTEN_EVENT: ClassVar[str] = \"Plan written: {tasks} tasks, {waves} waves\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS once the plan view is printed, for a new plan and for one that already awaits approval (shown, unchanged, no agent started)\n        # opens the ticket first when it has no TICKET.md\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketCheckFailed (TICKET.md fails its check), SETicketPlanApproved (an approved plan is never replaced),\n        # SETicketPlanInvalid (the last answer is refused, its cause holding the refusal with the task and the field), and what the agent run raises, unchanged\n# The planner answers one JSON object: {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\": [str]}.\n# The ticket-writer answers one JSON object: {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}.\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask], waves() -> List[List[PlanTask]], approved() -> bool.\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), assumptions() -> List[str], events() -> List[str].\n# The exceptions are in hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/plan tests/convention -n 2`, `uv run ruff check src/hscaffold/module/ticket` and `uv run mypy src/hscaffold/module/ticket` pass.",
    "interface": "# src/hscaffold/module/ticket/plan/planning.py, with template/planner.md (the prompt) in the plan folder\nclass TicketPlanning(TicketFlow):\n    PROMPT_FILE: ClassVar[str] = \"template/planner.md\"   # its first line is \"Agent: planner\"; its placeholders: ticket, title, ticket-file, facts-file, agents, problem (\"none\" the first time)\n    ANSWERS_MAX: ClassVar[int] = 2   # an invalid answer is sent back once\n    WRITTEN_EVENT: ClassVar[str] = \"Plan written: {tasks} tasks, {waves} waves\"\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, logger: Optional[Logger] = None) -> None\n    async def plan(self, ticket_id: str) -> ExitCode\n        # ExitCode.SUCCESS once the plan view is printed, for a new plan and for one that already awaits approval (shown, unchanged, no agent started)\n        # opens the ticket first when it has no TICKET.md\n        # raises SETicketIdInvalid, SETicketConfigRefused, SETicketModuleOff, SETicketUnknown, SETicketCheckFailed (TICKET.md fails its check), SETicketPlanApproved (an approved plan is never replaced),\n        # SETicketPlanInvalid (the last answer is refused, its cause holding the refusal with the task and the field), and what the agent run raises, unchanged\n# The planner answers one JSON object: {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\": [str]}.\n# The ticket-writer answers one JSON object: {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}.\n\n# TicketFlow (hscaffold.module.ticket.flow) gives root, console, harness(), ticket_id(text), folder(ticket_id) (<root>/docs/tickets/<ID>) and relative(path).\n# Uses TicketPlanFile (hscaffold.module.ticket.plan.file): TicketPlanFile(folder: Path), exists() -> bool, write(title: str, tasks: List[PlanTask]) -> None, tasks() -> List[PlanTask], waves() -> List[List[PlanTask]], approved() -> bool.\n# Uses TicketProgressFile (hscaffold.module.ticket.opening.progress.file): TicketProgressFile(folder: Path), assumptions() -> List[str], events() -> List[str].\n# The exceptions are in hscaffold.module.ticket.exception.",
    "wave": 5
  },
  {
    "id": "K26",
    "title": "Write the ticket command and register it",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K20",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/command/ticket/__init__.py",
      "src/hscaffold/command/ticket/ticket.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Write the command group `hscaffold ticket` with `open`, `plan` and `run`, and register it in `HscaffoldCommand.application()`, so that the tests of K13 pass. Follow `src/hscaffold/command/rule/rule.py`: no logic, one call to a module per method, `asyncio.run` for the two coroutines, then `_leave`.\n\nThe command is in a folder of its own, because the `command` folder already holds its five Python files. The methods are named `open_ticket`, `plan_ticket` and `run_ticket`, since a method named `run` belongs to a runnable; the sub-commands keep the names of the specification. Update the `Returns:` of `application()`, and change nothing else in `hscaffold.py`.\n\nSpecifications: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [repository layout](docs/specs/03-technical/repository-layout.md).\n\nInterface (the tests and the code meet on it): # src/hscaffold/command/ticket/ticket.py\nclass TicketCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"ticket\"\n    HELP: ClassVar[str] = \"Open a ticket of the roadmap, plan it and run its approved plan.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]   # the bound plan_ticket\n    def register(self, app: typer.Typer) -> None   # adds the group \"ticket\" with the sub-commands \"open\", \"plan\" and \"run\"\n    def open_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket open ID\n    def plan_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket plan ID\n    def run_ticket(self, ctx: typer.Context, ticket_id: str) -> None    # hscaffold ticket run ID\n# Each takes the one argument ID, calls its module with the project root (_roots().project) and ends with _leave(ctx, code).\n# HscaffoldCommand.application() (src/hscaffold/command/hscaffold.py) registers TicketCommand().\n\n# The modules called:\n# hscaffold.module.ticket.opening.opening.TicketOpening(root: Path).open(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.planning.TicketPlanning(root: Path).plan(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate(root: Path).answer(ticket_id: str) -> ExitCode\n# Exceptions of hscaffold.module.ticket.exception: SETicketItemUnknown (exit 1), SETicketPlanNotApproved (exit 1), SETicketUnknown (exit 2), SETicketIdInvalid (exit 2).\n# The ticket-writer answers {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}; the planner answers {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\"}.",
    "done_when": "`uv run pytest tests/command tests/module/ticket tests/convention -n 2`, `uv run ruff check src/hscaffold/command` and `uv run mypy src/hscaffold/command` pass, and `uv run hscaffold ticket --help` lists `open`, `plan` and `run`.",
    "interface": "# src/hscaffold/command/ticket/ticket.py\nclass TicketCommand(LifecycleCommand):\n    NAME: ClassVar[str] = \"ticket\"\n    HELP: ClassVar[str] = \"Open a ticket of the roadmap, plan it and run its approved plan.\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]   # the bound plan_ticket\n    def register(self, app: typer.Typer) -> None   # adds the group \"ticket\" with the sub-commands \"open\", \"plan\" and \"run\"\n    def open_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket open ID\n    def plan_ticket(self, ctx: typer.Context, ticket_id: str) -> None   # hscaffold ticket plan ID\n    def run_ticket(self, ctx: typer.Context, ticket_id: str) -> None    # hscaffold ticket run ID\n# Each takes the one argument ID, calls its module with the project root (_roots().project) and ends with _leave(ctx, code).\n# HscaffoldCommand.application() (src/hscaffold/command/hscaffold.py) registers TicketCommand().\n\n# The modules called:\n# hscaffold.module.ticket.opening.opening.TicketOpening(root: Path).open(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.planning.TicketPlanning(root: Path).plan(ticket_id: str) -> ExitCode, a coroutine\n# hscaffold.module.ticket.plan.approval.gate.PlanApprovalGate(root: Path).answer(ticket_id: str) -> ExitCode\n# Exceptions of hscaffold.module.ticket.exception: SETicketItemUnknown (exit 1), SETicketPlanNotApproved (exit 1), SETicketUnknown (exit 2), SETicketIdInvalid (exit 2).\n# The ticket-writer answers {\"delivers\", \"criteria\", \"sections\", \"out-of-scope\", \"assumptions\"}; the planner answers {\"tasks\": [{\"id\", \"title\", \"agent\", \"depends-on\", \"files\", \"brief\", \"done-when\", \"covers\", \"interface\"}], \"assumptions\"}.",
    "wave": 6
  },
  {
    "id": "K27",
    "title": "Write the README of the ticket module",
    "agent": "doc-writer",
    "depends_on": [
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/module/ticket/.graphify/graph.svg",
      "src/hscaffold/module/ticket/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Replace the six-line README of the ticket module by a full one, in the shape of the `readme` skill (`.claude/skills/readme/`) and of `src/hscaffold/module/rule/README.md`, then draw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/module/ticket`.\n\nExplain from the code: how a ticket is opened (the roadmap row, the cited items, the ticket-writer, the check, `TICKET.md` and `PROGRESS.md`), how it is planned (the facts, the planner's structured answer, the one retry, the waves, `PLAN.md`, the view), and the approval gate, with a Mermaid diagram of the two flows, the files each class owns, the exceptions with their exit codes, and what comes in later tickets (the run, the done check, the review, the finish, the groups, the claim, the plan questions). State only what the code does.\n\nSpecifications: [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md), [BR-F5-01](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md), [BR-F5-06](docs/specs/02-functional/f05-tickets/business-rules/br-f5-06-a-ticket-states-nothing-the-specifications-and-the-roadmap-do-not-state.md), [S-F5-02](docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 6
  },
  {
    "id": "K28",
    "title": "Update the README of the commands",
    "agent": "doc-writer",
    "depends_on": [
      "K26"
    ],
    "files": [
      "src/hscaffold/command/README.md",
      "src/hscaffold/command/.graphify/graph.svg",
      "src/hscaffold/command/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Add the `ticket` group to the README of the commands and redraw its graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/command`.\n\nChange the places that list the commands: the status note (`ticket` is no longer a command of a later phase; `open`, `plan` and the approval gate of `run` are built by T5.06, and the run itself comes with T5.07), the table of what it delivers, the Mermaid diagram, a numbered section on the ticket group with its three sub-commands, the module each calls and its exit codes (`0`, `1` for a failed check or a plan that cannot run, `2` for an unknown ticket or an invalid input), the structure tree, the usage block, the paragraph of the graph and the related pages. Keep the rest as it is.\n\nSpecifications: [I-T01-01](docs/specs/03-technical/t01-engine-core/interfaces/i-t01-01-command-line.md), [UC-F5-01](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md), [UC-F5-02](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md), [UC-F5-03](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md). Rule: [TKT-29](docs/harness/rules/tkt-29.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
