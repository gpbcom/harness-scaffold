# 🎫 T3.18: The plan written from the planner's answer, and approvals never silent

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📝 UC-F5-02](../../specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)
- [📝 UC-F5-03](../../specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)
- [📜 D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F5-01 Nothing is built before a person approves the plan](../../specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)
- [📜 D34 Bootstrap harness copied from the source project](../../specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T13-10 Every harness command is a skill of each AI coding tool](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.18 changes the bootstrap harness in four ways:

- The engine writes PLAN.md from the planner's structured answer, never an agent. A new `plan.py write` sub-command reads the answer from the workflow journal, checks it against `PlannerAnswer.SCHEMA` and computes the waves in Python with `AnswerWaves`, a port of the JS `computeWaves`. `PlanWriter` then writes the same page layout the scribe wrote, rendered by `PlanPage`. `ticket-plan.js` keeps a mirror of the schema in which an empty field is refused, and calls `plan.py write` in place of the scribe.
- `tickets-approve` is never silent. `PlanApprovals.approve_group` prints one line per ticket and exits 1 when a plan is missing, failing or being written.
- `tickets-approve` approves the changed plan of a stopped ticket, so the next run resumes with it.
- A new `ApprovalGuard`, wired into the `guard_git.py` and `guard_ownership.py` hooks, refuses `tickets.py approve` when a subagent runs it. It also refuses any Edit, Write or MultiEdit that adds the line `**Plan:** 🟢 Approved` to a PLAN.md.

Tests come first, in new sub-folders of `tests/harness/check_plan/`, which already holds 5 of 5 files. The rule pages, the skill and `enforcement.json` are updated last.

## 🧐 Assumptions

- The roadmap row names UC-F5-02 and UC-F5-03 and no business rule: BR-F5-01 is linked because both use cases list it and it states the approval gate the criteria verify.
- The specifications describe `hscaffold ticket approve` (Proposed), which this bootstrap harness names `tickets-approve` (D40, TKT-34); the ticket changes the latter only.
- Sprints are ordering groups with no fixed dates; T3.18 waits for T3.17 because both edit `.claude/workflows/ticket-plan.js`.
- UC-F5-02 and UC-F5-03 are Proposed pages waiting for the owner's confirmation.
- The names REQ-T08-04 and REQ-T13-10 are linked as technical pages for the agent-never-approves rule and the tickets-approve skill; the roadmap row does not name them.
- The engine reads the planner's answer from the Claude Code workflow journal (`<config>/projects/<slug>/<session>/subagents/workflows/<run>/journal.jsonl`): the last `result` of the agent labelled `planner <ID>` or `planner fix <ID>`. It assumes a `result` event holds the agent's whole structured output, as the `plan_run` fixture of `tests/harness/tickets/helpers.py` lays it out. K03 and K10 check this read-only against a real journal and report it. `plan.py write --answer <file>` is the way in for tests and manual use.
- An 'empty field' is a required string that is empty or blank (summary, title, brief, done_when, every file, every assumption), or an empty `tasks` or `files` list. `interface` may stay empty, because planner.md leaves it empty for a task that creates no module. `depends_on` may be empty for a first-wave task.
- The PLAN.md written by the engine uses the layout the scribe was told to write: `# <ID>: <title>`, the status line, `## Summary`, `## Assumptions`, `## Task graph` and the json block, rendered by `PlanPage`. The title and the ticket's assumptions are read from TICKET.md, not from the ticket-writer's answer. An empty assumptions list is written `None.`. 'The same PLAN.md as before' is checked against that layout and against the waves of committed plans.
- Rerunning /ticket-plan on an approved plan keeps today's behaviour (D47): the plan is written again, awaiting approval. The --replace refusal of UC-F5-02 alternative flow 1 is the engine's (P5) and out of scope here.
- A stopped ticket whose plan changed is an open ticket of the ledger (`.git/erp/<ID>/state.json`) whose PLAN.md awaits approval and that has no live ticket-run journal. Approving it leaves its state untouched, so that the next /ticket-run skips the integrated tasks (TKT-11). The card is not moved for it. A ticket whose ticket-run is still live is not approved and is named with exit 1.
- In `tickets-approve`, a plan being written (a live ticket-plan) counts as missing and exits 1, the conservative reading of 'exits 1 when a plan is missing'. Already approved, running, in review and merged tickets get a line and do not fail. An empty group prints one 🏁 line and exits 0.
- The `HS_CHECK_PLAN` stand-in command now gets the ticket ID appended as its last argument, so that a test can fail one plan of a group. `true` and `false`, used by the existing tests, behave as before.
- An agent session is a tool call whose PreToolUse payload carries `agent_id` or `agent_type` (a subagent). The main session's `tickets.py approve` keeps today's `ask` to the person. The approval line is refused from every Claude session when an Edit, Write or MultiEdit adds it to a `docs/tickets/<ID>/PLAN.md`. Shell writes of the line are not judged, because the Bash guard cannot tell the gate's `grep` of that line from a write.
- The roadmap row lists `plans/commands/`, `plans/rendering/`, `tickets/group/`, `ticket-plan.js` and `planner.md`. Criteria 1, 4 and 6 also need `plans/answers/` (new), `tickets/commands/tickets_command.py`, the two hook command classes and a new `hooks/approval_guard/` package, all inside the ticket's `.claude` area. The tests go in new sub-folders of `tests/harness/check_plan/` (answers, pages, approvals), because that folder holds 5 of 5 Python files.
- The `.claude/` folders this ticket changes have no README (only the readme skill's template), so no README or graphify task applies (TKT-29). The rule pages, the skill and enforcement.json are updated by one doc-writer task (TKT-22).
- The relayed request asked nothing of the planner beyond planning T3.18; nothing was done for it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10), [K13](#k13), [K14](#k14) | 5 of 5 |
| 3 | [K11](#k11) | 1 of 1 |
| 4 | [K12](#k12) | 1 of 1 |
| 5 | [K15](#k15) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the planner answer schema refuses an empty field, and the workflow schema mirrors the engine's | 🧪 test-writer | none | [K08](#k08), [K12](#k12) |
| 1 | [K02](#k02) Tests: AnswerWaves computes the waves and folds the interface into the brief, as the workflow did | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K03](#k03) Tests: AnswerJournal reads the planner's latest answer from the workflow journals | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests: PlanWriter and plan.py write write PLAN.md from the answer, the same page as before | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests: ticket-plan.js writes the plan through plan.py write, and the planner knows it | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K06](#k06) Tests: tickets-approve prints one line per ticket, exits 1 on a missing or failing plan, and takes a stopped ticket's changed plan | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K07](#k07) Tests: an agent's approval is refused by the hooks | 🧪 test-writer | none | [K14](#k14) |
| 2 | [K08](#k08) Build PlannerAnswer, the engine's check of the planner's answer | 🐍 implementer | [K01](#k01) | [K11](#k11) |
| 2 | [K09](#k09) Build AnswerWaves, the waves computed by the engine | 🐍 implementer | [K02](#k02) | [K11](#k11) |
| 2 | [K10](#k10) Build AnswerJournal, the planner's answer read from the workflow journals | 🐍 implementer | [K03](#k03) | [K11](#k11) |
| 2 | [K13](#k13) Build the group approval that is never silent and takes a stopped ticket's changed plan | 🐍 implementer | [K06](#k06) | [K15](#k15) |
| 2 | [K14](#k14) Build ApprovalGuard and wire it into the git and ownership hooks | 🐍 implementer | [K07](#k07) | [K15](#k15) |
| 3 | [K11](#k11) Build PlanWriter and plan.py write: the engine writes PLAN.md from the planner's answer | 🐍 implementer | [K04](#k04), [K08](#k08), [K09](#k09), [K10](#k10) | [K12](#k12), [K15](#k15) |
| 4 | [K12](#k12) ticket-plan.js and the planner: the answer's schema refuses an empty field and plan.py write writes PLAN.md | 🐍 implementer | [K01](#k01), [K05](#k05), [K11](#k11) | [K15](#k15) |
| 5 | [K15](#k15) Document the plan written by the engine and the approval that is never silent | 📝 doc-writer | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the planner answer schema refuses an empty field, and the workflow schema mirrors the engine's"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: AnswerWaves computes the waves and folds the interface into the brief, as the workflow did"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: AnswerJournal reads the planner's latest answer from the workflow journals"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: PlanWriter and plan.py write write PLAN.md from the answer, the same page as before"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: ticket-plan.js writes the plan through plan.py write, and the planner knows it"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: tickets-approve prints one line per ticket, exits 1 on a missing or failing plan, and takes a stopped ticket's changed plan"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: an agent's approval is refused by the hooks"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Build PlannerAnswer, the engine's check of the planner's answer"]:::implementer
    K09["K09 · 🐍 implementer<br/>Build AnswerWaves, the waves computed by the engine"]:::implementer
    K10["K10 · 🐍 implementer<br/>Build AnswerJournal, the planner's answer read from the workflow journals"]:::implementer
    K13["K13 · 🐍 implementer<br/>Build the group approval that is never silent and takes a stopped ticket's changed plan"]:::implementer
    K14["K14 · 🐍 implementer<br/>Build ApprovalGuard and wire it into the git and ownership hooks"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>Build PlanWriter and plan.py write: the engine writes PLAN.md from the planner's answer"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K12["K12 · 🐍 implementer<br/>ticket-plan.js and the planner: the answer's schema refuses an empty field and plan.py write writes PLAN.md"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>Document the plan written by the engine and the approval that is never silent"]:::doc_writer
  end
  K01 --> K08
  K02 --> K09
  K03 --> K10
  K06 --> K13
  K07 --> K14
  K04 --> K11
  K08 --> K11
  K09 --> K11
  K10 --> K11
  K01 --> K12
  K05 --> K12
  K11 --> K12
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the planner answer schema refuses an empty field, and the workflow schema mirrors the engine's

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_plan/answers/test_answer_schema.py`
- `tests/harness/workflows/events/test_scripted_event_rows.py`
- `tests/harness/workflows/plan_fixes/test_plan_fix_round.py`
- `tests/harness/workflows/test_plan_facts_and_interfaces.py`
- `tests/harness/workflows/unreported/test_unreported_runner_steps.py`

**Done when:** `uv run pytest --collect-only -q tests/harness/check_plan/answers/test_answer_schema.py` loads; the only error allowed is the import of `bootstrap_harness.plans.answers.planner_answer` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of the planner answer check, in one class `TestAnswerSchema` in `tests/harness/check_plan/answers/test_answer_schema.py`. This is a new sub-folder: `tests/harness/check_plan/` already holds 5 of 5 Python files, so add nothing at its top. No `__init__.py`, no helpers.py: keep helpers as methods of the class.

Specifications: UC-F5-02 step 5, acceptance criterion 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) and D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)). Ticket criterion 1: given a planner answer with an empty field, its schema refuses it.

Tests to write (import `PlannerAnswer` from `bootstrap_harness.plans.answers.planner_answer`; `.claude/scripts` is on pytest's pythonpath):
- A well-formed answer (two tasks, a test-writer K01 and an implementer K02 depending on it, one with an empty `interface`) has no problems: `problems(answer) == []`.
- Parametrised over `summary`, `tasks[0].title`, `tasks[0].brief`, `tasks[0].done_when`, `tasks[0].files[0]` and `assumptions[0]`: each one set to `""` and to `"   "` is refused, with a problem that starts with that path followed by `: `.
- `tasks` set to `[]` and a task with `files: []` are refused (`tasks: ` and `tasks[0].files: `).
- A missing required key (`brief`, `interface`, `summary`) is refused, naming its path.
- A bad `id` (`T01`, `K1`), an unknown `agent` and a `depends_on` entry that is not `K\d{2}` are refused.
- An empty `interface` and an empty `depends_on` are accepted.
- A non-object answer (a list, a string) is refused with at least one problem.
- `test_the_workflow_schema_is_the_engine_schema`: read `.claude/workflows/ticket-plan.js`. Extract the one-line definitions `const WORKERS = ...`, `const TASK_ID_PATTERN = ...` and `const NOT_BLANK = ...`, and the block matched by `re.search(r"^const PLAN_SCHEMA = \{\n.*?^\}", text, re.MULTILINE | re.DOTALL)`. Run them with `node -e` plus `process.stdout.write(JSON.stringify(PLAN_SCHEMA))`, as `tests/harness/wiring/test_ticket_workflows.py` does for `namesAFile`. Assert that `json.loads` of the output equals `PlannerAnswer.SCHEMA`. This test fails until the workflow is changed; that is expected.

Write to AGENT.md's test rules: test names as sentences, `pytest.mark.parametrize` for cases of one behaviour, no mocks.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py` (import `bootstrap_harness.plans.answers.planner_answer`), in a new package `bootstrap_harness.plans.answers` (`.claude/scripts/bootstrap_harness/plans/answers/__init__.py`, empty).

class PlannerAnswer (no base):
- TASK_ID_PATTERN: ClassVar[str] = "^K\\d{2}$"  (the regex ^K\d{2}$)
- WORKERS: ClassVar[Tuple[str, ...]] = ("test-writer", "implementer", "frontend-implementer", "doc-writer")
- NOT_BLANK: ClassVar[str] = "\\S"  (the regex \S)
- SCHEMA: ClassVar[JsonTypes.Object], built of dicts and lists only (never tuples), exactly:
  {"type": "object", "properties": {
    "summary": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
    "tasks": {"type": "array", "minItems": 1, "items": {"type": "object", "properties": {
      "id": {"type": "string", "pattern": TASK_ID_PATTERN},
      "title": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
      "agent": {"type": "string", "enum": ["test-writer", "implementer", "frontend-implementer", "doc-writer"]},
      "depends_on": {"type": "array", "items": {"type": "string", "pattern": TASK_ID_PATTERN}},
      "files": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 1, "pattern": NOT_BLANK}},
      "brief": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
      "done_when": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
      "interface": {"type": "string"}},
      "required": ["id", "title", "agent", "depends_on", "files", "brief", "done_when", "interface"]}},
    "assumptions": {"type": "array", "items": {"type": "string", "minLength": 1, "pattern": NOT_BLANK}}},
   "required": ["summary", "tasks", "assumptions"]}
- __init__(self, logger: Optional[Logger] = None) -> None
- problems(self, answer: JsonTypes.Value) -> List[str]: checks the answer against SCHEMA (type, required, properties, items, minLength, minItems, pattern with re.search semantics, enum). It returns one problem per fault, each `<path>: <why>`, where path is `summary`, `tasks`, `tasks[1].brief`, `tasks[0].files[2]`, `assumptions[0]` and so on, and `<why>` is a full sentence ending with a full stop. A non-object answer gives a problem with the path `answer`. It returns [] for a valid answer and never raises.

JsonTypes is `bootstrap_harness.models.json_types.JsonTypes` (`Value`, `Object`).

In `.claude/workflows/ticket-plan.js`, `const WORKERS = [...]`, `const TASK_ID_PATTERN = '^K\\d{2}$'` and `const NOT_BLANK = '\\S'` are each one line at column 0. `const PLAN_SCHEMA = {` ... `}` is a block closed by `}` at column 0 that refers to no other name, and it evaluates with node to a value equal to PlannerAnswer.SCHEMA.

### <a id="k02"></a>K02: Tests: AnswerWaves computes the waves and folds the interface into the brief, as the workflow did

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_plan/answers/test_answer_waves.py`

**Done when:** `uv run pytest --collect-only -q tests/harness/check_plan/answers/test_answer_waves.py` loads; the only error allowed is the import of `bootstrap_harness.plans.answers.answer_waves` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of `AnswerWaves`, the Python port of the `computeWaves` and `shapeOf` functions of `.claude/workflows/ticket-plan.js`. Put them in one class `TestAnswerWaves` in `tests/harness/check_plan/answers/test_answer_waves.py`. This is a new sub-folder (the parent is at 5 of 5 files); no `__init__.py`, no helpers.py.

Specifications: UC-F5-02 steps 6 and 7 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) and D47, "today's behaviour is unchanged" ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criterion 2: a well-formed answer renders the same PLAN.md as before.

The JS functions still exist while you write. Run them with node (extract `function computeWaves` and the interface-folding lines of `shapeOf`) to get the expected outputs, then write those outputs into the tests as literal data. The tests must not call node, because the functions leave the workflow in this ticket.

Tests:
- Tasks with no dependency are in wave 1, and a task is one wave after its latest dependency.
- Unknown and self dependencies are dropped from `depends_on`.
- Two tasks of one wave sharing a file: the one later in (wave, id) order moves to the next wave, and its dependants follow.
- A cycle raises `SEPlanError` (from `bootstrap_harness.plans.models.exceptions`) naming a task of the cycle.
- A non-empty interface not already in the brief is appended as `\n\nInterface (the tests and the code meet on it): <interface>`. One already in the brief is not appended twice. The interface is stripped, and a missing one becomes "".
- The output is sorted by (wave, id). Each task keeps its keys in input order with `wave` last, and the input list and dicts are not mutated.
- `widths(graph)` returns (number of waves, widest wave), and (0, 0) for [].
- Golden: for the committed plans `docs/tickets/T2.12/PLAN.md` and `docs/tickets/T2.13/PLAN.md`, read the graph with `PlanReader().read_graph(text)[1]` (`bootstrap_harness.plans.rendering.plan_reader`). Drop each task's `wave` and check that `AnswerWaves().graph(tasks)` returns the same graph, same order and same waves. Check first, with node, that both round-trip through the JS `computeWaves`. If one does not, pick another committed plan that does and say which in the hand-off.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py` (import `bootstrap_harness.plans.answers.answer_waves`).

class AnswerWaves (no base):
- INTERFACE_LEAD: ClassVar[str] = "\n\nInterface (the tests and the code meet on it): "
- __init__(self, logger: Optional[Logger] = None) -> None
- graph(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]: works on copies and never mutates its input.
  1. For each task, `interface` = str(task.get("interface") or "").strip(). When it is non-empty and not a substring of `brief`, `brief` += INTERFACE_LEAD + interface.
  2. Unknown or self dependencies are dropped from `depends_on`, logged at WARNING as `<id>: unknown dependencies dropped`.
  3. wave = 1 + max(waves of its dependencies, 0). A cycle raises SEPlanError("Dependency cycle through &lt;id>.").
  4. Exactly as the JS computeWaves: repeat until nothing changes. Each round starts with an empty owner map and walks the tasks sorted by (wave, id). A task whose wave is not above a dependency's moves to that dependency's wave + 1, which counts as a change, and the walk goes on. If one of its files is already owned in its wave by another task, it logs at INFO `<id> shares <file> with <other>: moved to wave <n+1>`, moves one wave on and restarts the round. Otherwise it claims its files in its wave.
  5. It returns the tasks, each with its original keys in their order and `wave` (int) added last, sorted by (wave, id).
- widths(self, graph: List[JsonTypes.Object]) -> Tuple[int, int]: (number of waves = the highest wave, the number of tasks of the widest wave); (0, 0) for an empty graph.

Raises: SEPlanError from `bootstrap_harness.plans.models.exceptions` (one-argument message). JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.

### <a id="k03"></a>K03: Tests: AnswerJournal reads the planner's latest answer from the workflow journals

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_plan/answers/test_answer_journal.py`

**Done when:** `uv run pytest --collect-only -q tests/harness/check_plan/answers/test_answer_journal.py` loads; the only error allowed is the import of `bootstrap_harness.plans.answers.answer_journal` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of `AnswerJournal`, which reads the planner's structured answer for a ticket from the journals Claude Code keeps for workflow runs. This is what lets the engine write PLAN.md from the planner's answer, never through an agent (UC-F5-02 steps 5 and 7, [docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md); D34, [docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)). Put them in one class `TestAnswerJournal` in `tests/harness/check_plan/answers/test_answer_journal.py`, a new sub-folder; no `__init__.py`, no helpers.py.

Build the journals as `tests/harness/tickets/helpers.py::plan_run` does: `<config>/projects/<slug of main>/<session>/subagents/workflows/<run>/journal.jsonl`, with one JSON event per line. A `started` event carries `key` and `label`; a `result` event carries `key` and `result`. Point `CLAUDE_CONFIG_DIR` at the temporary config folder with `monkeypatch.setenv`. Before writing the fixtures, look read-only at one real journal under `~/.claude/projects/*/*/subagents/workflows/*/journal.jsonl` (or `$CLAUDE_CONFIG_DIR`). Check that a `result` event holds the agent's whole structured output, and match the fixtures to the real shape. Report in the hand-off what you found.

Tests:
- The result of the agent labelled `planner T9.01` is returned.
- When the journal also holds `planner fix T9.01`, the later result (in file order) is returned.
- Results of `planner T9.02`, of `ticket-writer T9.01` and of `planner T9.011` are ignored.
- Of two journals holding a planner answer for the ticket, the most recently modified one wins (set the times with `os.utime`).
- A non-JSON line is skipped. A `result` that is not an object is skipped.
- No journal, or no planner answer for the ticket, raises `SEPlanError`.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py` (import `bootstrap_harness.plans.answers.answer_journal`).

class AnswerJournal (no base):
- LABELS: ClassVar[Tuple[str, ...]] = ("planner {ticket}", "planner fix {ticket}")  (formatted with the ticket ID and compared for equality with a `started` event's `label`)
- __init__(self, workflows: Optional[LiveWorkflows] = None, logger: Optional[Logger] = None) -> None, where LiveWorkflows is `bootstrap_harness.tickets.start.live_workflows.LiveWorkflows`. It defaults to a new one and uses `claude_projects(main) -> List[Path]`, which honours `CLAUDE_CONFIG_DIR`.
- latest(self, main: Path, ticket: str) -> JsonTypes.Object: for each folder of `self.workflows.claude_projects(main)`, globs `*/subagents/workflows/*/journal.jsonl`, takes the journals newest modification time first, and returns, from the first journal that holds one, the last `result` event (in file order) whose `key` is the key of a `started` event labelled `planner <ticket>` or `planner fix <ticket>` and whose `result` is a JSON object. Lines that are not JSON are skipped with a WARNING log.
  Raises SEPlanError(f"No planner answer for {ticket} in the workflow journals.") when none is found.

SEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.

### <a id="k04"></a>K04: Tests: PlanWriter and plan.py write write PLAN.md from the answer, the same page as before

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_plan/pages/test_page_writer.py`

**Done when:** `uv run pytest --collect-only -q tests/harness/check_plan/pages/test_page_writer.py` loads; the only errors allowed are the imports of `bootstrap_harness.plans.rendering.plan_writer` and `bootstrap_harness.plans.answers.*` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of `PlanWriter` and of the new `plan.py write` sub-command, in one class `TestPageWriter` in `tests/harness/check_plan/pages/test_page_writer.py`. This is a new sub-folder (the parent is at 5 of 5 files); no `__init__.py`, no helpers.py.

Specifications: UC-F5-02 steps 5 to 7, postconditions and acceptance criteria 1, 3 and 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criteria 1 and 2: the engine writes PLAN.md, never the agent, the same as before, and an answer with an empty field is refused.

Build a temporary root with `docs/tickets/T9.01/TICKET.md`, starting `# T9.01: A title` and holding a `## Assumptions` section of two bullets, then another `## ` section. Use a well-formed answer of 2 or 3 tasks, one with a non-empty interface.

Tests:
- `PlanWriter().text(...)` equals `PlanPage().render(...)` of the page built by hand in the layout the scribe was told to write: `# T9.01: A title`, the status line `**Plan:** 🟡 Awaiting approval`, `## Summary` with the summary, `## Assumptions` with one `- ` bullet per assumption (the ticket's then the answer's, or `None.` when there are none), then `## Task graph` and the &#96;&#96;&#96;json block of `AnswerWaves().graph(tasks)` dumped with `indent=2, ensure_ascii=False`.
- `write(root, ticket, answer)` writes `docs/tickets/T9.01/PLAN.md` with that text and returns the graph. Then `PlanCommand(root=root).main(["check", "--ticket", "T9.01"]) == 0`, and `render` leaves the file byte-identical.
- A missing TICKET.md, or one without its `# T9.01: ` title, raises `SEPlanError` and writes no PLAN.md.
- `PlanCommand(root=root).main(["write", "--ticket", "T9.01", "--answer", str(answer_file)])` returns 0 and prints, on its last stdout line, `json.dumps({"tasks": n, "waves": m, "widest": w})` (use `capsys`).
- The same command with an answer whose `tasks[0].brief` is `""` returns 1, prints a line starting with `tasks[0].brief: `, and writes no PLAN.md. An existing PLAN.md is left byte-identical.
- Without `--answer`, the command reads the answer from the workflow journal. Write one under a temporary `CLAUDE_CONFIG_DIR`, as `tests/harness/tickets/helpers.py::plan_run` lays it out (a `started` event labelled `planner T9.01`, then its `result` holding the answer), and expect 0 and the PLAN.md written. With no journal it returns 1 and writes nothing.
- A ticket ID like `T9` makes `main` exit 2 (argparse), as the other sub-commands do.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` (import `bootstrap_harness.plans.rendering.plan_writer`).

class PlanWriter (no base):
- PLAN_AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
- TITLE: ClassVar[re.Pattern[str]] = re.compile(r"^# T\d+\.\d{2}: (.+)$", re.MULTILINE)
- ASSUMPTIONS: ClassVar[re.Pattern[str]] = re.compile(r"^## Assumptions\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
- __init__(self, page: Optional[PlanPage] = None, waves: Optional[AnswerWaves] = None, logger: Optional[Logger] = None) -> None  (PlanPage from `bootstrap_harness.plans.rendering.plan_page`, AnswerWaves from `bootstrap_harness.plans.answers.answer_waves`)
- text(self, ticket: str, title: str, answer: JsonTypes.Object, ticket_assumptions: List[str]) -> str: graph = self.waves.graph(answer["tasks"]). The page is exactly
  f"# {ticket}: {title}\n\n**Plan:** 🟡 Awaiting approval\n\n## Summary\n\n{summary}\n\n## Assumptions\n\n{bullets}\n\n## Task graph\n\n&#96;&#96;&#96;json\n{json.dumps(graph, indent=2, ensure_ascii=False)}\n&#96;&#96;&#96;\n"
  where bullets = "\n".join(f"- {a}" for a in ticket_assumptions + answer["assumptions"]), or "None." when both are empty. It returns self.page.render(page). Raises SEPlanError (a cycle, or rendering that would change the graph).
- write(self, root: Path, ticket: str, answer: JsonTypes.Object) -> List[JsonTypes.Object]: reads `root/docs/tickets/<ticket>/TICKET.md`. The title is TITLE's group 1. The ticket assumptions are the `- ` bullets of the ASSUMPTIONS section without their `- `, an indented continuation line joining its bullet with one space. It writes `root/docs/tickets/<ticket>/PLAN.md` (utf-8) with text(...) and returns the graph (the tasks with their waves). Raises SEPlanError when TICKET.md is missing or has no title, and writes nothing then.

Module `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`, class PlanCommand(HarnessCommand), constructor unchanged `PlanCommand(root: Optional[Path] = None, logger: Optional[Logger] = None)`:
- COMMANDS: ("render", "check", "outline", "task", "write")
- new attributes: answers (PlannerAnswer, `bootstrap_harness.plans.answers.planner_answer`), journal (AnswerJournal, `bootstrap_harness.plans.answers.answer_journal`), writer (PlanWriter on self.page)
- `write --ticket <ID> [--answer <path to a JSON file>]`: the answer is read from the file, or else from `self.journal.latest(self.root, ticket)`. When it cannot be read (OSError, json.JSONDecodeError, SEPlanError), it prints the problem and returns 1. When `self.answers.problems(answer)` is not empty, it prints each problem on its own line, writes nothing and returns 1. Otherwise it calls `self.writer.write(self.root, ticket, answer)`; an SEPlanError prints and returns 1. On success it prints `json.dumps({"tasks": n, "waves": m, "widest": w})` (from `AnswerWaves.widths`) as its last line and returns 0. A ticket ID that is not `T\d{1,2}\.\d{2}` exits 2 through parser.error, as for the other sub-commands.

Supporting interfaces:
- PlannerAnswer.problems(answer: JsonTypes.Value) -> List[str], each `<path>: <why>`, for example `tasks[0].brief: ...`.
- AnswerWaves.graph(tasks) -> List[JsonTypes.Object] and AnswerWaves.widths(graph) -> Tuple[int, int].
- AnswerJournal.latest(main: Path, ticket: str) -> JsonTypes.Object reads `<CLAUDE_CONFIG_DIR>/projects/<slug>/<session>/subagents/workflows/<run>/journal.jsonl`: the last result of the agent labelled `planner <ID>` or `planner fix <ID>`. It raises SEPlanError when there is none.

SEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.

### <a id="k05"></a>K05: Tests: ticket-plan.js writes the plan through plan.py write, and the planner knows it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_plan/pages/test_page_workflow.py`

**Done when:** `uv run pytest --collect-only -q tests/harness/check_plan/pages/test_page_workflow.py` loads with no error.

**Brief:**

Write the wiring tests of the plan written from the planner's answer, in one class `TestPageWorkflow` in `tests/harness/check_plan/pages/test_page_workflow.py`, a new sub-folder; no `__init__.py`. Read the files with `tests.harness.wiring.helpers.repo_text` and `phase_titles`, as `tests/harness/wiring/test_ticket_workflows.py` does.

Specifications: UC-F5-02 step 5 and "AI involvement" (the planner reads and never writes; the engine writes PLAN.md) ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criterion 2.

Tests (they fail until the workflow changes, which is expected):
- `.claude/workflows/ticket-plan.js` contains `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}`.
- It no longer contains `Write docs/tickets/${ID}/PLAN.md` nor `function computeWaves(`: no agent writes the plan, and the waves are computed by the engine.
- Its phases are still `["Ticket", "Check", "Plan", "Write"]`, and it still contains `python3 .claude/skills/ticket/scripts/check_plan.py ${ID}` and `board.py move --ticket ${ID} --status planned`.
- The block `const PLAN_SCHEMA = {` ... `}` (column 0) contains `minLength: 1` and `minItems: 1`. It still contains `id: { type: 'string', pattern: TASK_ID_PATTERN },`.
- `.claude/agents/planner.md` contains the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`, and still names TKT-21.

Interface (the tests and the code meet on it): In `.claude/workflows/ticket-plan.js`:
- `const NOT_BLANK = '\\S'` is one line at column 0, beside `const WORKERS = [...]` and `const TASK_ID_PATTERN = '^K\\d{2}$'`.
- `const PLAN_SCHEMA = {` ... `}` (closed at column 0) refers only to WORKERS, TASK_ID_PATTERN and NOT_BLANK. It is `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, every item of files and every item of assumptions; `minItems: 1` on tasks and files; `id: { type: 'string', pattern: TASK_ID_PATTERN },` and `depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },` unchanged; `interface: { type: 'string' }` with no minimum. It equals PlannerAnswer.SCHEMA of `bootstrap_harness.plans.answers.planner_answer`.
- The Write phase runs `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through runExactly (a runner step, exit 0 expected). It parses its last output line `{"tasks": n, "waves": m, "widest": w}`, and no agent is asked to `Write docs/tickets/${ID}/PLAN.md`. `function computeWaves(` and `shapeOf` are gone.
- The phases stay `Ticket`, `Check`, `Plan`, `Write`.

In `.claude/agents/planner.md`: the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`.

### <a id="k06"></a>K06: Tests: tickets-approve prints one line per ticket, exits 1 on a missing or failing plan, and takes a stopped ticket's changed plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_plan/approvals/test_approval_group.py`

**Done when:** `uv run pytest --collect-only -q tests/harness/check_plan/approvals/test_approval_group.py` loads with no error (the module it imports exists; `approve_group` is called at run time).

**Brief:**

Write the tests of the group approval, in one class `TestApprovalGroup` in `tests/harness/check_plan/approvals/test_approval_group.py`, a new sub-folder (the parent is at 5 of 5 files); no `__init__.py`, no helpers.py. Reuse the fixtures of `tests/harness/tickets/helpers.py` (`make_repo`, `write_plan`, `open_ticket`, `plan_run`, `environment`, `repo_root`, `AWAITING`, `APPROVED`, `NEXT`, `OTHER_AREA`, `SAME_AREA`, `EPIC`, `PHASE`) without changing that file. Run `.claude/scripts/tickets/tickets.py approve <refs>` as a child process with `environment(...)` plus `CLAUDE_CONFIG_DIR` set to an empty temporary folder, so that no live run of this machine is read.

Specifications: UC-F5-03 alternative flows 1 and 3 and acceptance criteria 5 and 6 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T13-10, the skill's exit code decides ([docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)), and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criteria 3, 4 and 5.

Tests:
- Criterion 3: three awaiting plans of P9 (NEXT, OTHER_AREA, SAME_AREA), with `HS_CHECK_PLAN` set to a command that fails only for OTHER_AREA, for instance `python3 -c "import sys; sys.exit(sys.argv[1] == 'T9.03')"`; the check command gets the ticket ID appended. The other two plans are approved, OTHER_AREA is left awaiting, and stdout holds exactly one line per resolved ticket. One line is `❌ T9.03: PLAN.md fails check_plan.py, left awaiting approval.`, the two others start with `🟢`. The exit code is 1.
- Criterion 4: EPIC with NEXT awaiting and OTHER_AREA without PLAN.md. NEXT is approved, a line `❌ T9.03: no PLAN.md, nothing to approve.` is printed, one line per ticket, and the exit code is 1.
- An already approved plan prints `✅ <ID>: plan already approved.` and is unchanged; the exit code is 0 when nothing else fails.
- A group whose every ticket is done prints one line starting with `🏁` and exits 0 (never silent).
- Criterion 5: NEXT is opened with `open_ticket` (its `.git/erp/T9.01/state.json`, `integrated` set to ["K01"] by rewriting the file) and its PLAN.md awaits approval again, so it is a stopped run whose plan changed. Approve prints `🟢 T9.01: changed plan approved, the next run resumes with it` and exits 0. PLAN.md holds `**Plan:** 🟢 Approved`, PROGRESS.md holds `Changed plan approved by the person (group approval)`, and state.json is byte-identical, so the next run skips K01 (TKT-11).
- The same ticket with a live `ticket-run` journal (`plan_run(config, main, NEXT, returned=False, age_s=0, workflow="ticket-run")`, plus `a_session` if the liveness needs it) is not approved: a `❌ T9.01: ` line, the plan still awaiting, exit 1.
- Unit level: `PlanApprovals(TicketGroups()).approve_group(main, [])` returns (one 🏁 line, 0).

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`, class PlanApprovals (no base). Unchanged: REPOSITORY, CHECK_PLAN_ENV = "HS_CHECK_PLAN", PLAN_AWAITING, PLAN_APPROVED, EVENTS_HEADER, `__init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None)`, `awaiting(self, main: Path, group: List[str]) -> List[str]`.
- check_plan_passes(self, main: Path, ticket: str) -> bool: the command of HS_CHECK_PLAN is `shlex.split(command) + [ticket]` (the ticket ID appended as the last argument). The default is still `check_plan.py <ticket> --root <main>`. True when the check exits 0 and prints nothing.
- approve(self, main: Path, ticket: str, resumed: bool = False) -> str:
  - resumed False: unchanged. Returns `🟢 <ID>: plan approved`, or `❌ <ID>: PLAN.md fails check_plan.py, left awaiting approval.`; on success it adds the PROGRESS.md event `Plan approved by the person (group approval)` and moves the card on this repository.
  - resumed True: the same check. On success it returns `🟢 <ID>: changed plan approved, the next run resumes with it`, adds the PROGRESS.md event row `Changed plan approved by the person (group approval), the next run resumes with it`, does not move the card and never touches `.git/erp/<ID>/`.
- approve_group(self, main: Path, group: List[str]) -> Tuple[List[str], int]: returns one line per ticket of `group`, in order, and the exit code (1 when any line starts with `❌`, else 0). An empty group gives ["🏁 No ticket of the group is left to approve."], 0. Per ticket, from `self.groups.rows(main, group)` (GroupRow.state):
  - `planned`: self.approve(main, ticket).
  - `running` with `self.groups.rule.plans.plan_state(main, ticket) == "planned"`: when the ticket is not in `self.groups.workflows.live_tickets(main, LiveWorkflows.RUN_WORKFLOW)`, self.approve(main, ticket, resumed=True); otherwise `❌ <ID>: its run is live, its changed plan is approved once the run stops.`
  - `no_plan`: `❌ <ID>: no PLAN.md, nothing to approve.`
  - `planning`: `❌ <ID>: PLAN.md is being written, nothing to approve yet.`
  - `approved`: `✅ <ID>: plan already approved.`
  - any other state (merged, review, code_review, running with an approved plan): `➖ <ID>: <GroupReport.LABEL[state]>, nothing to approve.` (GroupReport from `bootstrap_harness.tickets.group.group_report`).

Module `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`, TicketsCommand._approve(main, refs) -> int: `lines, code = self.approvals.approve_group(main, self.groups.resolve(main, refs))`. It prints each line on stdout, flushes the notes on stderr and returns code. An unknown reference still prints why on stderr and exits 1.

### <a id="k07"></a>K07: Tests: an agent's approval is refused by the hooks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/harness/check_plan/approvals/test_approval_guard.py`

**Done when:** `uv run pytest --collect-only -q tests/harness/check_plan/approvals/test_approval_guard.py` loads; the only error allowed is the import of `bootstrap_harness.hooks.approval_guard.approval_guard` (not written yet), which the hand-off reports.

**Brief:**

Write the tests of `ApprovalGuard` and its wiring into the two PreToolUse hooks, in one class `TestApprovalGuard` in `tests/harness/check_plan/approvals/test_approval_guard.py`, a new sub-folder; no `__init__.py`, no helpers.py.

Specifications: UC-F5-03 error flow 3, "AI involvement" and acceptance criterion 4 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T08-04 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criterion 6: given an agent session, when it runs tickets-approve or writes the approval line, the approval is refused.

Unit tests on `ApprovalGuard().decide(payload)`:
- A Bash `python3 .claude/scripts/tickets/tickets.py approve E9.1` with `agent_id` or `agent_type` in the payload gives decision `deny`, and the reason starts with `An agent never approves a plan`.
- The same command without them (the main session) returns None. The git guard still asks the person, which is today's behaviour.
- An Edit of `<tmp>/docs/tickets/T9.01/PLAN.md` whose new_string holds `**Plan:** 🟢 Approved` and whose old_string does not gives `deny`, in a subagent and in the main session alike, with a reason starting `Only the person writes the approval line`.
- An Edit whose old_string already holds the line (the Push line added below it) returns None.
- A Write of a PLAN.md holding the approved line is denied when the file on disk lacks it or does not exist, and allowed when the file on disk already holds it.
- A MultiEdit with one edit adding the line is denied.
- The same writes to `TICKET.md`, or a Write of a PLAN.md awaiting approval, return None.
- A Bash command that only reads the line (`grep -qx '\*\*Plan:\*\* 🟢 Approved' docs/tickets/T9.01/PLAN.md`) returns None.

End to end: run `.claude/hooks/guard_git.py` and `.claude/hooks/guard_ownership.py` as child processes (cwd a temporary git repository with no worker marker), the payload as JSON on stdin. The subagent approve prints a `deny` hookSpecificOutput from guard_git.py. The main-session approve still prints an `ask` from guard_git.py. The Edit adding the approval line prints a `deny` from guard_ownership.py. Both exit 0.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py` (import `bootstrap_harness.hooks.approval_guard.approval_guard`), with an empty `.claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py`.

class ApprovalGuard(PreToolUseGuard)  (PreToolUseGuard from `bootstrap_harness.hooks.pre_tool_use_guard`):
- APPROVE: ClassVar[re.Pattern[str]] = re.compile(r"\btickets\.py\s+approve\b")
- PLAN_FILE: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)docs/tickets/T\d+\.\d{2}/PLAN\.md$")
- PLAN_APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
- WRITE_TOOLS: ClassVar[Tuple[str, ...]] = ("Edit", "Write", "MultiEdit")
- AGENT_APPROVE_REASON: ClassVar[str], starting "An agent never approves a plan" (it names TKT-3, TKT-20 and REQ-T08-04)
- APPROVAL_LINE_REASON: ClassVar[str], starting "Only the person writes the approval line" (it names TKT-3 and REQ-T08-04 and points to the tickets-approve skill)
- __init__(self, logger: Optional[Logger] = None) -> None
- decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
  - tool_name "Bash", tool_input.command matching APPROVE, and payload `agent_id` or `agent_type` a non-empty string (a subagent): PreToolUseDecision("deny", AGENT_APPROVE_REASON).
  - tool_name in WRITE_TOOLS and tool_input.file_path matching PLAN_FILE, where the write adds PLAN_APPROVED: Edit, new_string holds it and old_string does not; MultiEdit, any edit does so; Write, content holds it and the file on disk does not exist or lacks it. Then PreToolUseDecision("deny", APPROVAL_LINE_REASON), whatever the session.
  - Otherwise None. It never raises on a malformed payload: missing keys give None.

PreToolUseDecision is `bootstrap_harness.hooks.models.pre_tool_use_decision.PreToolUseDecision(decision: str, reason: str)` with `.output()`.

Wiring:
- `bootstrap_harness.hooks.commands.guard_git_command.GuardGitCommand.__init__(self, guard: Optional[GitGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. handle() prints `self.approvals.decide(payload)` when it is not None, else GitGuard's decision as before.
- `bootstrap_harness.hooks.commands.guard_ownership_command.GuardOwnershipCommand.__init__(self, guard: Optional[OwnershipGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. Inside its existing try, `decision = self.approvals.decide(payload) or self.guard.decide(payload)`.

Both commands still exit 0 and print the decision JSON on stdout.

### <a id="k08"></a>K08: Build PlannerAnswer, the engine's check of the planner's answer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/plans/answers/__init__.py`
- `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py`

**Done when:** `uv run pytest tests/harness/check_plan/answers/test_answer_schema.py -n 2 -k "not test_the_workflow_schema_is_the_engine_schema"` passes, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create the package `bootstrap_harness.plans.answers` (empty `__init__.py`) and `PlannerAnswer` in `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py`: the schema of the planner's structured answer, in which an empty field is refused, and its check. Standard library only; no jsonschema package.

Specifications: UC-F5-02 step 5 and acceptance criterion 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). The empty `interface` stays allowed, because a task that creates no module pins none (planner.md).

Follow AGENT.md's "Harness code" rules (TKT-33): no module docstring, a Google docstring on every class and method, private ones included; the two banners; the logger stored by the class itself; lazy logs; British English; `List`/`Dict`/`Optional` from typing; no `|` union, no `Any`/`object`; `JsonTypes.Value`/`JsonTypes.Object` from `bootstrap_harness.models.json_types`. The test `test_the_workflow_schema_is_the_engine_schema` passes only once the workflow changes in a later task: leave it failing.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py` (import `bootstrap_harness.plans.answers.planner_answer`), in a new package `bootstrap_harness.plans.answers` (`.claude/scripts/bootstrap_harness/plans/answers/__init__.py`, empty).

class PlannerAnswer (no base):
- TASK_ID_PATTERN: ClassVar[str] = "^K\\d{2}$"  (the regex ^K\d{2}$)
- WORKERS: ClassVar[Tuple[str, ...]] = ("test-writer", "implementer", "frontend-implementer", "doc-writer")
- NOT_BLANK: ClassVar[str] = "\\S"  (the regex \S)
- SCHEMA: ClassVar[JsonTypes.Object], built of dicts and lists only (never tuples), exactly:
  {"type": "object", "properties": {
    "summary": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
    "tasks": {"type": "array", "minItems": 1, "items": {"type": "object", "properties": {
      "id": {"type": "string", "pattern": TASK_ID_PATTERN},
      "title": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
      "agent": {"type": "string", "enum": ["test-writer", "implementer", "frontend-implementer", "doc-writer"]},
      "depends_on": {"type": "array", "items": {"type": "string", "pattern": TASK_ID_PATTERN}},
      "files": {"type": "array", "minItems": 1, "items": {"type": "string", "minLength": 1, "pattern": NOT_BLANK}},
      "brief": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
      "done_when": {"type": "string", "minLength": 1, "pattern": NOT_BLANK},
      "interface": {"type": "string"}},
      "required": ["id", "title", "agent", "depends_on", "files", "brief", "done_when", "interface"]}},
    "assumptions": {"type": "array", "items": {"type": "string", "minLength": 1, "pattern": NOT_BLANK}}},
   "required": ["summary", "tasks", "assumptions"]}
- __init__(self, logger: Optional[Logger] = None) -> None
- problems(self, answer: JsonTypes.Value) -> List[str]: checks the answer against SCHEMA (type, required, properties, items, minLength, minItems, pattern with re.search semantics, enum). It returns one problem per fault, each `<path>: <why>`, where path is `summary`, `tasks`, `tasks[1].brief`, `tasks[0].files[2]`, `assumptions[0]` and so on, and `<why>` is a full sentence ending with a full stop. A non-object answer gives a problem with the path `answer`. It returns [] for a valid answer and never raises.

JsonTypes is `bootstrap_harness.models.json_types.JsonTypes` (`Value`, `Object`).

In `.claude/workflows/ticket-plan.js`, `const WORKERS = [...]`, `const TASK_ID_PATTERN = '^K\\d{2}$'` and `const NOT_BLANK = '\\S'` are each one line at column 0. `const PLAN_SCHEMA = {` ... `}` is a block closed by `}` at column 0 that refers to no other name, and it evaluates with node to a value equal to PlannerAnswer.SCHEMA.

### <a id="k09"></a>K09: Build AnswerWaves, the waves computed by the engine

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py`

**Done when:** `uv run pytest tests/harness/check_plan/answers/test_answer_waves.py -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create `AnswerWaves` in `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py`. It is a faithful Python port of `computeWaves` and of the interface folding of `shapeOf` in `.claude/workflows/ticket-plan.js` (read them there before they are removed), so that a well-formed answer renders the same PLAN.md as before. The package `__init__.py` is another task's; a namespace import works without it in your worktree.

Specifications: UC-F5-02 steps 6 and 7 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-4, a file owned by one task per wave.

Follow AGENT.md's "Harness code" rules (TKT-33): standard library only, Google docstrings everywhere, banners, own logger, lazy logs, ERROR log before the raise, `message-lines` for multi-sentence messages, British English, typing from `typing`, `JsonTypes` from `bootstrap_harness.models.json_types`.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py` (import `bootstrap_harness.plans.answers.answer_waves`).

class AnswerWaves (no base):
- INTERFACE_LEAD: ClassVar[str] = "\n\nInterface (the tests and the code meet on it): "
- __init__(self, logger: Optional[Logger] = None) -> None
- graph(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]: works on copies and never mutates its input.
  1. For each task, `interface` = str(task.get("interface") or "").strip(). When it is non-empty and not a substring of `brief`, `brief` += INTERFACE_LEAD + interface.
  2. Unknown or self dependencies are dropped from `depends_on`, logged at WARNING as `<id>: unknown dependencies dropped`.
  3. wave = 1 + max(waves of its dependencies, 0). A cycle raises SEPlanError("Dependency cycle through &lt;id>.").
  4. Exactly as the JS computeWaves: repeat until nothing changes. Each round starts with an empty owner map and walks the tasks sorted by (wave, id). A task whose wave is not above a dependency's moves to that dependency's wave + 1, which counts as a change, and the walk goes on. If one of its files is already owned in its wave by another task, it logs at INFO `<id> shares <file> with <other>: moved to wave <n+1>`, moves one wave on and restarts the round. Otherwise it claims its files in its wave.
  5. It returns the tasks, each with its original keys in their order and `wave` (int) added last, sorted by (wave, id).
- widths(self, graph: List[JsonTypes.Object]) -> Tuple[int, int]: (number of waves = the highest wave, the number of tasks of the widest wave); (0, 0) for an empty graph.

Raises: SEPlanError from `bootstrap_harness.plans.models.exceptions` (one-argument message). JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.

### <a id="k10"></a>K10: Build AnswerJournal, the planner's answer read from the workflow journals

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py`

**Done when:** `uv run pytest tests/harness/check_plan/answers/test_answer_journal.py -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create `AnswerJournal` in `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py`. It reads the planner's structured answer for a ticket from Claude Code's workflow journals, so that the engine, not an agent, writes PLAN.md from it. It reuses `LiveWorkflows.claude_projects` of `bootstrap_harness.tickets.start.live_workflows`, which honours `CLAUDE_CONFIG_DIR` (TKT-24). The package `__init__.py` is another task's; a namespace import works without it in your worktree. Before writing, look read-only at one real journal on this machine (`~/.claude/projects/*/*/subagents/workflows/*/journal.jsonl`) and check that a `result` event holds the agent's whole structured output. If it does not, say so in the hand-off.

Specifications: UC-F5-02 steps 5 and 7 and "AI involvement" ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) and D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).

Follow AGENT.md's "Harness code" rules (TKT-33): standard library only, Google docstrings everywhere, banners, own logger, lazy logs, ERROR log before the raise, `encoding="utf-8"`, British English.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py` (import `bootstrap_harness.plans.answers.answer_journal`).

class AnswerJournal (no base):
- LABELS: ClassVar[Tuple[str, ...]] = ("planner {ticket}", "planner fix {ticket}")  (formatted with the ticket ID and compared for equality with a `started` event's `label`)
- __init__(self, workflows: Optional[LiveWorkflows] = None, logger: Optional[Logger] = None) -> None, where LiveWorkflows is `bootstrap_harness.tickets.start.live_workflows.LiveWorkflows`. It defaults to a new one and uses `claude_projects(main) -> List[Path]`, which honours `CLAUDE_CONFIG_DIR`.
- latest(self, main: Path, ticket: str) -> JsonTypes.Object: for each folder of `self.workflows.claude_projects(main)`, globs `*/subagents/workflows/*/journal.jsonl`, takes the journals newest modification time first, and returns, from the first journal that holds one, the last `result` event (in file order) whose `key` is the key of a `started` event labelled `planner <ticket>` or `planner fix <ticket>` and whose `result` is a JSON object. Lines that are not JSON are skipped with a WARNING log.
  Raises SEPlanError(f"No planner answer for {ticket} in the workflow journals.") when none is found.

SEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.

### <a id="k13"></a>K13: Build the group approval that is never silent and takes a stopped ticket's changed plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`
- `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`

**Done when:** `uv run pytest tests/harness/check_plan/approvals/test_approval_group.py tests/harness/tickets -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Add `approve_group` and the `resumed` approval to `PlanApprovals` (`.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`). Append the ticket ID to the `HS_CHECK_PLAN` command, and make `TicketsCommand._approve` (`.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`) print what `approve_group` returns and exit with its code. Update the docstrings: the class Notes and TicketsCommand's usage notes on `approve`, which now prints one line per ticket, exits 1 on a missing, failing or being-written plan, and takes a stopped ticket's changed plan.

Specifications: UC-F5-03 alternative flows 1 and 3 and acceptance criteria 5 and 6 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T13-10 ([docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-11, TKT-20.

Follow AGENT.md's "Harness code" rules (TKT-33): banners with sync methods before async ones, Google docstrings, own logger, lazy logs (INFO for what was done), match/case on the state where it reads best, British English. The existing tests of `tests/harness/tickets/` must pass unchanged (D47), for example `test_plans_already_approved_or_of_finished_tickets_are_left_alone` and `test_approve_leaves_a_plan_that_fails_its_check`.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`, class PlanApprovals (no base). Unchanged: REPOSITORY, CHECK_PLAN_ENV = "HS_CHECK_PLAN", PLAN_AWAITING, PLAN_APPROVED, EVENTS_HEADER, `__init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None)`, `awaiting(self, main: Path, group: List[str]) -> List[str]`.
- check_plan_passes(self, main: Path, ticket: str) -> bool: the command of HS_CHECK_PLAN is `shlex.split(command) + [ticket]` (the ticket ID appended as the last argument). The default is still `check_plan.py <ticket> --root <main>`. True when the check exits 0 and prints nothing.
- approve(self, main: Path, ticket: str, resumed: bool = False) -> str:
  - resumed False: unchanged. Returns `🟢 <ID>: plan approved`, or `❌ <ID>: PLAN.md fails check_plan.py, left awaiting approval.`; on success it adds the PROGRESS.md event `Plan approved by the person (group approval)` and moves the card on this repository.
  - resumed True: the same check. On success it returns `🟢 <ID>: changed plan approved, the next run resumes with it`, adds the PROGRESS.md event row `Changed plan approved by the person (group approval), the next run resumes with it`, does not move the card and never touches `.git/erp/<ID>/`.
- approve_group(self, main: Path, group: List[str]) -> Tuple[List[str], int]: returns one line per ticket of `group`, in order, and the exit code (1 when any line starts with `❌`, else 0). An empty group gives ["🏁 No ticket of the group is left to approve."], 0. Per ticket, from `self.groups.rows(main, group)` (GroupRow.state):
  - `planned`: self.approve(main, ticket).
  - `running` with `self.groups.rule.plans.plan_state(main, ticket) == "planned"`: when the ticket is not in `self.groups.workflows.live_tickets(main, LiveWorkflows.RUN_WORKFLOW)`, self.approve(main, ticket, resumed=True); otherwise `❌ <ID>: its run is live, its changed plan is approved once the run stops.`
  - `no_plan`: `❌ <ID>: no PLAN.md, nothing to approve.`
  - `planning`: `❌ <ID>: PLAN.md is being written, nothing to approve yet.`
  - `approved`: `✅ <ID>: plan already approved.`
  - any other state (merged, review, code_review, running with an approved plan): `➖ <ID>: <GroupReport.LABEL[state]>, nothing to approve.` (GroupReport from `bootstrap_harness.tickets.group.group_report`).

Module `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`, TicketsCommand._approve(main, refs) -> int: `lines, code = self.approvals.approve_group(main, self.groups.resolve(main, refs))`. It prints each line on stdout, flushes the notes on stderr and returns code. An unknown reference still prints why on stderr and exits 1.

### <a id="k14"></a>K14: Build ApprovalGuard and wire it into the git and ownership hooks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K07](#k07) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py`
- `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py`
- `.claude/scripts/bootstrap_harness/hooks/commands/guard_git_command.py`
- `.claude/scripts/bootstrap_harness/hooks/commands/guard_ownership_command.py`

**Done when:** `uv run pytest tests/harness/check_plan/approvals/test_approval_guard.py tests/harness/gitflow tests/harness/guard_role -n 2` passes, the ownership hook's existing tests pass, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create the package `bootstrap_harness.hooks.approval_guard` with `ApprovalGuard(PreToolUseGuard)`, and wire it in front of the existing guards of `GuardGitCommand` (Bash, `.claude/hooks/guard_git.py`) and `GuardOwnershipCommand` (Edit, Write and MultiEdit, `.claude/hooks/guard_ownership.py`). The hook command files and `.claude/settings.json` are unchanged.
- A subagent never runs `tickets.py approve`.
- No session writes the approval line `**Plan:** 🟢 Approved` into a PLAN.md through the write tools. The person writes it in their editor or confirms `/tickets-approve`.
- The main session's `tickets.py approve` still gets GitGuard's `ask`, which is today's behaviour.

Update the Notes of both command docstrings.

Specifications: UC-F5-03 error flow 3, "AI involvement" and acceptance criterion 4 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T08-04 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-3, TKT-20.

Follow AGENT.md's "Harness code" rules (TKT-33): standard library only, Google docstrings, banners, own logger (never passed to a class it creates), lazy logs, British English. The guard must never raise on a malformed payload. The existing hook tests must pass unchanged (D47): `tests/harness/gitflow/` and the ownership hook's tests.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py` (import `bootstrap_harness.hooks.approval_guard.approval_guard`), with an empty `.claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py`.

class ApprovalGuard(PreToolUseGuard)  (PreToolUseGuard from `bootstrap_harness.hooks.pre_tool_use_guard`):
- APPROVE: ClassVar[re.Pattern[str]] = re.compile(r"\btickets\.py\s+approve\b")
- PLAN_FILE: ClassVar[re.Pattern[str]] = re.compile(r"(^|/)docs/tickets/T\d+\.\d{2}/PLAN\.md$")
- PLAN_APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
- WRITE_TOOLS: ClassVar[Tuple[str, ...]] = ("Edit", "Write", "MultiEdit")
- AGENT_APPROVE_REASON: ClassVar[str], starting "An agent never approves a plan" (it names TKT-3, TKT-20 and REQ-T08-04)
- APPROVAL_LINE_REASON: ClassVar[str], starting "Only the person writes the approval line" (it names TKT-3 and REQ-T08-04 and points to the tickets-approve skill)
- __init__(self, logger: Optional[Logger] = None) -> None
- decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:
  - tool_name "Bash", tool_input.command matching APPROVE, and payload `agent_id` or `agent_type` a non-empty string (a subagent): PreToolUseDecision("deny", AGENT_APPROVE_REASON).
  - tool_name in WRITE_TOOLS and tool_input.file_path matching PLAN_FILE, where the write adds PLAN_APPROVED: Edit, new_string holds it and old_string does not; MultiEdit, any edit does so; Write, content holds it and the file on disk does not exist or lacks it. Then PreToolUseDecision("deny", APPROVAL_LINE_REASON), whatever the session.
  - Otherwise None. It never raises on a malformed payload: missing keys give None.

PreToolUseDecision is `bootstrap_harness.hooks.models.pre_tool_use_decision.PreToolUseDecision(decision: str, reason: str)` with `.output()`.

Wiring:
- `bootstrap_harness.hooks.commands.guard_git_command.GuardGitCommand.__init__(self, guard: Optional[GitGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. handle() prints `self.approvals.decide(payload)` when it is not None, else GitGuard's decision as before.
- `bootstrap_harness.hooks.commands.guard_ownership_command.GuardOwnershipCommand.__init__(self, guard: Optional[OwnershipGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. Inside its existing try, `decision = self.approvals.decide(payload) or self.guard.decide(payload)`.

Both commands still exit 0 and print the decision JSON on stdout.

### <a id="k11"></a>K11: Build PlanWriter and plan.py write: the engine writes PLAN.md from the planner's answer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K08](#k08), [K09](#k09), [K10](#k10) | [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py`
- `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`

**Done when:** `uv run pytest tests/harness/check_plan/pages/test_page_writer.py tests/harness/plan tests/harness/check_plan/test_check_plan.py -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.

**Brief:**

Create `PlanWriter` in `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` and add the `write` sub-command to `PlanCommand` in `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`. The command file `.claude/scripts/tickets/plan.py` is unchanged. The page layout reproduces what the scribe was told to write (`# <ID>: <title>`, the status line, `## Summary`, `## Assumptions`, `## Task graph` and the json block), then `PlanPage.render` adds the view and folds the block. A well-formed answer therefore renders the same PLAN.md as before, and `ticket_refs.py sync` still adds the specifications block after it. Update the `Notes:` of PlanCommand's docstring (usage of `write`) and its DESCRIPTION if needed. Do not change `render`, `check`, `outline` or `task`.

Specifications: UC-F5-02 steps 5 to 7, postconditions (on failure no PLAN.md is written) and criteria 1, 3 and 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-3.

Follow AGENT.md's "Harness code" rules (TKT-33). Existing tests must pass unchanged (D47): `tests/harness/plan/`, `tests/harness/check_plan/` and `tests/harness/ticket_tree/fixer_files/`.

Interface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` (import `bootstrap_harness.plans.rendering.plan_writer`).

class PlanWriter (no base):
- PLAN_AWAITING: ClassVar[str] = "**Plan:** 🟡 Awaiting approval"
- TITLE: ClassVar[re.Pattern[str]] = re.compile(r"^# T\d+\.\d{2}: (.+)$", re.MULTILINE)
- ASSUMPTIONS: ClassVar[re.Pattern[str]] = re.compile(r"^## Assumptions\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL)
- __init__(self, page: Optional[PlanPage] = None, waves: Optional[AnswerWaves] = None, logger: Optional[Logger] = None) -> None  (PlanPage from `bootstrap_harness.plans.rendering.plan_page`, AnswerWaves from `bootstrap_harness.plans.answers.answer_waves`)
- text(self, ticket: str, title: str, answer: JsonTypes.Object, ticket_assumptions: List[str]) -> str: graph = self.waves.graph(answer["tasks"]). The page is exactly
  f"# {ticket}: {title}\n\n**Plan:** 🟡 Awaiting approval\n\n## Summary\n\n{summary}\n\n## Assumptions\n\n{bullets}\n\n## Task graph\n\n&#96;&#96;&#96;json\n{json.dumps(graph, indent=2, ensure_ascii=False)}\n&#96;&#96;&#96;\n"
  where bullets = "\n".join(f"- {a}" for a in ticket_assumptions + answer["assumptions"]), or "None." when both are empty. It returns self.page.render(page). Raises SEPlanError (a cycle, or rendering that would change the graph).
- write(self, root: Path, ticket: str, answer: JsonTypes.Object) -> List[JsonTypes.Object]: reads `root/docs/tickets/<ticket>/TICKET.md`. The title is TITLE's group 1. The ticket assumptions are the `- ` bullets of the ASSUMPTIONS section without their `- `, an indented continuation line joining its bullet with one space. It writes `root/docs/tickets/<ticket>/PLAN.md` (utf-8) with text(...) and returns the graph (the tasks with their waves). Raises SEPlanError when TICKET.md is missing or has no title, and writes nothing then.

Module `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`, class PlanCommand(HarnessCommand), constructor unchanged `PlanCommand(root: Optional[Path] = None, logger: Optional[Logger] = None)`:
- COMMANDS: ("render", "check", "outline", "task", "write")
- new attributes: answers (PlannerAnswer, `bootstrap_harness.plans.answers.planner_answer`), journal (AnswerJournal, `bootstrap_harness.plans.answers.answer_journal`), writer (PlanWriter on self.page)
- `write --ticket <ID> [--answer <path to a JSON file>]`: the answer is read from the file, or else from `self.journal.latest(self.root, ticket)`. When it cannot be read (OSError, json.JSONDecodeError, SEPlanError), it prints the problem and returns 1. When `self.answers.problems(answer)` is not empty, it prints each problem on its own line, writes nothing and returns 1. Otherwise it calls `self.writer.write(self.root, ticket, answer)`; an SEPlanError prints and returns 1. On success it prints `json.dumps({"tasks": n, "waves": m, "widest": w})` (from `AnswerWaves.widths`) as its last line and returns 0. A ticket ID that is not `T\d{1,2}\.\d{2}` exits 2 through parser.error, as for the other sub-commands.

Supporting interfaces:
- PlannerAnswer.problems(answer: JsonTypes.Value) -> List[str], each `<path>: <why>`, for example `tasks[0].brief: ...`.
- AnswerWaves.graph(tasks) -> List[JsonTypes.Object] and AnswerWaves.widths(graph) -> Tuple[int, int].
- AnswerJournal.latest(main: Path, ticket: str) -> JsonTypes.Object reads `<CLAUDE_CONFIG_DIR>/projects/<slug>/<session>/subagents/workflows/<run>/journal.jsonl`: the last result of the agent labelled `planner <ID>` or `planner fix <ID>`. It raises SEPlanError when there is none.

SEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.

### <a id="k12"></a>K12: ticket-plan.js and the planner: the answer's schema refuses an empty field and plan.py write writes PLAN.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K01](#k01), [K05](#k05), [K11](#k11) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `.claude/workflows/ticket-plan.js`
- `.claude/agents/planner.md`

**Done when:** `uv run pytest tests/harness/check_plan tests/harness/wiring -n 2` passes (including `test_the_workflow_schema_is_the_engine_schema` and `TestPageWorkflow`), and `node --check .claude/workflows/ticket-plan.js` exits 0 or, if the top-level await and return refuse a plain check, the wiring tests that run node on its functions pass.

**Brief:**

Change `.claude/workflows/ticket-plan.js` so that the engine writes the plan from the planner's structured answer, never an agent. Change `.claude/agents/planner.md` to say so.

In ticket-plan.js:
1. Add `const NOT_BLANK = '\\S'` (one line, column 0). Make PLAN_SCHEMA refuse an empty field: `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, the items of files and the items of assumptions; `minItems: 1` on tasks and files. Keep `id` and `depends_on` exactly as they are, keep `interface: { type: 'string' }` with no minimum, and keep WORKERS. The block must evaluate with node to PlannerAnswer.SCHEMA.
2. Remove `computeWaves` and `shapeOf`; the engine computes the waves and folds the interface into the brief (`plan.py write`).
3. In the Write phase, replace the scribe's `writePlan` with a runner step `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through `runExactly('', ..., { exit: 0, quiet: false }, { label })`. Read tasks, waves and widest from its last output line, which is JSON, and log `<n> tasks in <m> waves, widest wave <w> (at most 8 agents run at once)` as before.
4. When `plan.py write` refuses the answer (exit 1: its lines are the problems), send it back to the planner once, with those problems, the same summary, assumptions and graph, and PLAN_RULES, as the L-72 fix does, then write again. If it is refused again, return `{ ticket, stopped: 'The planner answer is refused by plan.py write: no PLAN.md written', problems }`.
5. Keep `checkWritten` (event, sync, timings, check_plan, board when plan passes, refs, view), the row `Plan written: <n> tasks, <m> waves`, the L-72 check_plan fix loop (planner fix, then `plan.py write` again, then `checkWritten(rowOf('fixed', ...))`), the `writeRow` scribe fallback for the Events row (TKT-11) and the result object. The `tasks`, `waves` and `widestWave` fields now come from the write step.
6. Update the `Write` phase detail to say that plan.py write writes PLAN.md from the planner's answer. The phases stay Ticket, Check, Plan, Write.

In planner.md, add a short paragraph: `The engine writes `PLAN.md` from your structured answer, never an agent: a field left empty is refused (title, brief, done_when, files, summary), and an empty `interface` is only for a task that creates no module.` Keep the TKT-21 bullet and everything else.

Specifications: UC-F5-02 steps 5 to 7, error flow 3 and "AI involvement" ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-3, TKT-7 (LV-P0-04: fixed commands go to the runner).

Interface (the tests and the code meet on it): In `.claude/workflows/ticket-plan.js`:
- `const NOT_BLANK = '\\S'` is one line at column 0, beside `const WORKERS = [...]` and `const TASK_ID_PATTERN = '^K\\d{2}$'`.
- `const PLAN_SCHEMA = {` ... `}` (closed at column 0) refers only to WORKERS, TASK_ID_PATTERN and NOT_BLANK. It is `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, every item of files and every item of assumptions; `minItems: 1` on tasks and files; `id: { type: 'string', pattern: TASK_ID_PATTERN },` and `depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },` unchanged; `interface: { type: 'string' }` with no minimum. It equals PlannerAnswer.SCHEMA of `bootstrap_harness.plans.answers.planner_answer`.
- The Write phase runs `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through runExactly (a runner step, exit 0 expected). It parses its last output line `{"tasks": n, "waves": m, "widest": w}`, and no agent is asked to `Write docs/tickets/${ID}/PLAN.md`. `function computeWaves(` and `shapeOf` are gone.
- The phases stay `Ticket`, `Check`, `Plan`, `Write`.

In `.claude/agents/planner.md`: the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`.

### <a id="k15"></a>K15: Document the plan written by the engine and the approval that is never silent

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `.claude/skills/tickets-approve/SKILL.md`
- `docs/harness/rules/tkt-3.md`
- `docs/harness/rules/tkt-20.md`
- `.claude/rules/enforcement.json`

**Done when:** `python3 -c "import json; json.load(open('.claude/rules/enforcement.json', encoding='utf-8'))"` exits 0, and `uv run pytest tests/harness/wiring tests/harness/command_skills -n 2` passes.

**Brief:**

Update the documents of the two rules this ticket changes, the skill the person calls and the rules' enforcers (TKT-22).
- `docs/harness/rules/tkt-3.md` (Rule, Why, Check): PLAN.md is written by the engine (`plan.py write`) from the planner's structured answer, whose schema refuses an empty field, and never by an agent. Only the person writes `**Plan:** 🟢 Approved`: the hooks refuse it from an agent (ApprovalGuard).
- `docs/harness/rules/tkt-20.md`: `tickets-approve` prints one line per ticket and exits 1 naming a missing, failing or being-written plan. It takes the changed plan of a stopped ticket so that the next run resumes with it, and a subagent cannot run it.
- `.claude/skills/tickets-approve/SKILL.md`: keep the command line `python3 .claude/scripts/tickets/tickets.py approve <refs>` and the hook confirmation. Say that it prints one line per ticket, that exit 1 means a plan was missing or failing (named in its line), and that it takes a stopped ticket's changed plan.
- `.claude/rules/enforcement.json`: under `TKT-3`, add the script `.claude/scripts/tickets/plan.py` (`write: the plan written from the planner's answer`) and the hooks `.claude/hooks/guard_ownership.py` and `.claude/hooks/guard_git.py` (`an agent's approval is refused`). Under `TKT-20`, update `.claude/scripts/tickets/tickets.py` to `resolve, approve (one line per ticket, exit 1 on a missing or failing plan), next and watch`. Keep the file's shape, kinds and indentation.

Keep the `.claude/rules/tickets.md` index line of each rule as it is, unless its statement no longer holds. Plain British English, no em dash.

Specifications: UC-F5-02 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), UC-F5-03 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T08-04 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)), REQ-T13-10 ([docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)), D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the planner answer schema refuses an empty field, and the workflow schema mirrors the engine's",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_plan/answers/test_answer_schema.py",
      "tests/harness/workflows/events/test_scripted_event_rows.py",
      "tests/harness/workflows/plan_fixes/test_plan_fix_round.py",
      "tests/harness/workflows/test_plan_facts_and_interfaces.py",
      "tests/harness/workflows/unreported/test_unreported_runner_steps.py"
    ],
    "brief": "Write the tests of the planner answer check, in one class `TestAnswerSchema` in `tests/harness/check_plan/answers/test_answer_schema.py`. This is a new sub-folder: `tests/harness/check_plan/` already holds 5 of 5 Python files, so add nothing at its top. No `__init__.py`, no helpers.py: keep helpers as methods of the class.\n\nSpecifications: UC-F5-02 step 5, acceptance criterion 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) and D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)). Ticket criterion 1: given a planner answer with an empty field, its schema refuses it.\n\nTests to write (import `PlannerAnswer` from `bootstrap_harness.plans.answers.planner_answer`; `.claude/scripts` is on pytest's pythonpath):\n- A well-formed answer (two tasks, a test-writer K01 and an implementer K02 depending on it, one with an empty `interface`) has no problems: `problems(answer) == []`.\n- Parametrised over `summary`, `tasks[0].title`, `tasks[0].brief`, `tasks[0].done_when`, `tasks[0].files[0]` and `assumptions[0]`: each one set to `\"\"` and to `\"   \"` is refused, with a problem that starts with that path followed by `: `.\n- `tasks` set to `[]` and a task with `files: []` are refused (`tasks: ` and `tasks[0].files: `).\n- A missing required key (`brief`, `interface`, `summary`) is refused, naming its path.\n- A bad `id` (`T01`, `K1`), an unknown `agent` and a `depends_on` entry that is not `K\\d{2}` are refused.\n- An empty `interface` and an empty `depends_on` are accepted.\n- A non-object answer (a list, a string) is refused with at least one problem.\n- `test_the_workflow_schema_is_the_engine_schema`: read `.claude/workflows/ticket-plan.js`. Extract the one-line definitions `const WORKERS = ...`, `const TASK_ID_PATTERN = ...` and `const NOT_BLANK = ...`, and the block matched by `re.search(r\"^const PLAN_SCHEMA = \\{\\n.*?^\\}\", text, re.MULTILINE | re.DOTALL)`. Run them with `node -e` plus `process.stdout.write(JSON.stringify(PLAN_SCHEMA))`, as `tests/harness/wiring/test_ticket_workflows.py` does for `namesAFile`. Assert that `json.loads` of the output equals `PlannerAnswer.SCHEMA`. This test fails until the workflow is changed; that is expected.\n\nWrite to AGENT.md's test rules: test names as sentences, `pytest.mark.parametrize` for cases of one behaviour, no mocks.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py` (import `bootstrap_harness.plans.answers.planner_answer`), in a new package `bootstrap_harness.plans.answers` (`.claude/scripts/bootstrap_harness/plans/answers/__init__.py`, empty).\n\nclass PlannerAnswer (no base):\n- TASK_ID_PATTERN: ClassVar[str] = \"^K\\\\d{2}$\"  (the regex ^K\\d{2}$)\n- WORKERS: ClassVar[Tuple[str, ...]] = (\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\")\n- NOT_BLANK: ClassVar[str] = \"\\\\S\"  (the regex \\S)\n- SCHEMA: ClassVar[JsonTypes.Object], built of dicts and lists only (never tuples), exactly:\n  {\"type\": \"object\", \"properties\": {\n    \"summary\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n    \"tasks\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"object\", \"properties\": {\n      \"id\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN},\n      \"title\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"agent\": {\"type\": \"string\", \"enum\": [\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\"]},\n      \"depends_on\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN}},\n      \"files\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}},\n      \"brief\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"done_when\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"interface\": {\"type\": \"string\"}},\n      \"required\": [\"id\", \"title\", \"agent\", \"depends_on\", \"files\", \"brief\", \"done_when\", \"interface\"]}},\n    \"assumptions\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}}},\n   \"required\": [\"summary\", \"tasks\", \"assumptions\"]}\n- __init__(self, logger: Optional[Logger] = None) -> None\n- problems(self, answer: JsonTypes.Value) -> List[str]: checks the answer against SCHEMA (type, required, properties, items, minLength, minItems, pattern with re.search semantics, enum). It returns one problem per fault, each `<path>: <why>`, where path is `summary`, `tasks`, `tasks[1].brief`, `tasks[0].files[2]`, `assumptions[0]` and so on, and `<why>` is a full sentence ending with a full stop. A non-object answer gives a problem with the path `answer`. It returns [] for a valid answer and never raises.\n\nJsonTypes is `bootstrap_harness.models.json_types.JsonTypes` (`Value`, `Object`).\n\nIn `.claude/workflows/ticket-plan.js`, `const WORKERS = [...]`, `const TASK_ID_PATTERN = '^K\\\\d{2}$'` and `const NOT_BLANK = '\\\\S'` are each one line at column 0. `const PLAN_SCHEMA = {` ... `}` is a block closed by `}` at column 0 that refers to no other name, and it evaluates with node to a value equal to PlannerAnswer.SCHEMA.",
    "done_when": "`uv run pytest --collect-only -q tests/harness/check_plan/answers/test_answer_schema.py` loads; the only error allowed is the import of `bootstrap_harness.plans.answers.planner_answer` (not written yet), which the hand-off reports.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py` (import `bootstrap_harness.plans.answers.planner_answer`), in a new package `bootstrap_harness.plans.answers` (`.claude/scripts/bootstrap_harness/plans/answers/__init__.py`, empty).\n\nclass PlannerAnswer (no base):\n- TASK_ID_PATTERN: ClassVar[str] = \"^K\\\\d{2}$\"  (the regex ^K\\d{2}$)\n- WORKERS: ClassVar[Tuple[str, ...]] = (\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\")\n- NOT_BLANK: ClassVar[str] = \"\\\\S\"  (the regex \\S)\n- SCHEMA: ClassVar[JsonTypes.Object], built of dicts and lists only (never tuples), exactly:\n  {\"type\": \"object\", \"properties\": {\n    \"summary\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n    \"tasks\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"object\", \"properties\": {\n      \"id\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN},\n      \"title\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"agent\": {\"type\": \"string\", \"enum\": [\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\"]},\n      \"depends_on\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN}},\n      \"files\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}},\n      \"brief\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"done_when\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"interface\": {\"type\": \"string\"}},\n      \"required\": [\"id\", \"title\", \"agent\", \"depends_on\", \"files\", \"brief\", \"done_when\", \"interface\"]}},\n    \"assumptions\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}}},\n   \"required\": [\"summary\", \"tasks\", \"assumptions\"]}\n- __init__(self, logger: Optional[Logger] = None) -> None\n- problems(self, answer: JsonTypes.Value) -> List[str]: checks the answer against SCHEMA (type, required, properties, items, minLength, minItems, pattern with re.search semantics, enum). It returns one problem per fault, each `<path>: <why>`, where path is `summary`, `tasks`, `tasks[1].brief`, `tasks[0].files[2]`, `assumptions[0]` and so on, and `<why>` is a full sentence ending with a full stop. A non-object answer gives a problem with the path `answer`. It returns [] for a valid answer and never raises.\n\nJsonTypes is `bootstrap_harness.models.json_types.JsonTypes` (`Value`, `Object`).\n\nIn `.claude/workflows/ticket-plan.js`, `const WORKERS = [...]`, `const TASK_ID_PATTERN = '^K\\\\d{2}$'` and `const NOT_BLANK = '\\\\S'` are each one line at column 0. `const PLAN_SCHEMA = {` ... `}` is a block closed by `}` at column 0 that refers to no other name, and it evaluates with node to a value equal to PlannerAnswer.SCHEMA.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: AnswerWaves computes the waves and folds the interface into the brief, as the workflow did",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_plan/answers/test_answer_waves.py"
    ],
    "brief": "Write the tests of `AnswerWaves`, the Python port of the `computeWaves` and `shapeOf` functions of `.claude/workflows/ticket-plan.js`. Put them in one class `TestAnswerWaves` in `tests/harness/check_plan/answers/test_answer_waves.py`. This is a new sub-folder (the parent is at 5 of 5 files); no `__init__.py`, no helpers.py.\n\nSpecifications: UC-F5-02 steps 6 and 7 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) and D47, \"today's behaviour is unchanged\" ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criterion 2: a well-formed answer renders the same PLAN.md as before.\n\nThe JS functions still exist while you write. Run them with node (extract `function computeWaves` and the interface-folding lines of `shapeOf`) to get the expected outputs, then write those outputs into the tests as literal data. The tests must not call node, because the functions leave the workflow in this ticket.\n\nTests:\n- Tasks with no dependency are in wave 1, and a task is one wave after its latest dependency.\n- Unknown and self dependencies are dropped from `depends_on`.\n- Two tasks of one wave sharing a file: the one later in (wave, id) order moves to the next wave, and its dependants follow.\n- A cycle raises `SEPlanError` (from `bootstrap_harness.plans.models.exceptions`) naming a task of the cycle.\n- A non-empty interface not already in the brief is appended as `\\n\\nInterface (the tests and the code meet on it): <interface>`. One already in the brief is not appended twice. The interface is stripped, and a missing one becomes \"\".\n- The output is sorted by (wave, id). Each task keeps its keys in input order with `wave` last, and the input list and dicts are not mutated.\n- `widths(graph)` returns (number of waves, widest wave), and (0, 0) for [].\n- Golden: for the committed plans `docs/tickets/T2.12/PLAN.md` and `docs/tickets/T2.13/PLAN.md`, read the graph with `PlanReader().read_graph(text)[1]` (`bootstrap_harness.plans.rendering.plan_reader`). Drop each task's `wave` and check that `AnswerWaves().graph(tasks)` returns the same graph, same order and same waves. Check first, with node, that both round-trip through the JS `computeWaves`. If one does not, pick another committed plan that does and say which in the hand-off.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py` (import `bootstrap_harness.plans.answers.answer_waves`).\n\nclass AnswerWaves (no base):\n- INTERFACE_LEAD: ClassVar[str] = \"\\n\\nInterface (the tests and the code meet on it): \"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- graph(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]: works on copies and never mutates its input.\n  1. For each task, `interface` = str(task.get(\"interface\") or \"\").strip(). When it is non-empty and not a substring of `brief`, `brief` += INTERFACE_LEAD + interface.\n  2. Unknown or self dependencies are dropped from `depends_on`, logged at WARNING as `<id>: unknown dependencies dropped`.\n  3. wave = 1 + max(waves of its dependencies, 0). A cycle raises SEPlanError(\"Dependency cycle through <id>.\").\n  4. Exactly as the JS computeWaves: repeat until nothing changes. Each round starts with an empty owner map and walks the tasks sorted by (wave, id). A task whose wave is not above a dependency's moves to that dependency's wave + 1, which counts as a change, and the walk goes on. If one of its files is already owned in its wave by another task, it logs at INFO `<id> shares <file> with <other>: moved to wave <n+1>`, moves one wave on and restarts the round. Otherwise it claims its files in its wave.\n  5. It returns the tasks, each with its original keys in their order and `wave` (int) added last, sorted by (wave, id).\n- widths(self, graph: List[JsonTypes.Object]) -> Tuple[int, int]: (number of waves = the highest wave, the number of tasks of the widest wave); (0, 0) for an empty graph.\n\nRaises: SEPlanError from `bootstrap_harness.plans.models.exceptions` (one-argument message). JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "done_when": "`uv run pytest --collect-only -q tests/harness/check_plan/answers/test_answer_waves.py` loads; the only error allowed is the import of `bootstrap_harness.plans.answers.answer_waves` (not written yet), which the hand-off reports.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py` (import `bootstrap_harness.plans.answers.answer_waves`).\n\nclass AnswerWaves (no base):\n- INTERFACE_LEAD: ClassVar[str] = \"\\n\\nInterface (the tests and the code meet on it): \"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- graph(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]: works on copies and never mutates its input.\n  1. For each task, `interface` = str(task.get(\"interface\") or \"\").strip(). When it is non-empty and not a substring of `brief`, `brief` += INTERFACE_LEAD + interface.\n  2. Unknown or self dependencies are dropped from `depends_on`, logged at WARNING as `<id>: unknown dependencies dropped`.\n  3. wave = 1 + max(waves of its dependencies, 0). A cycle raises SEPlanError(\"Dependency cycle through <id>.\").\n  4. Exactly as the JS computeWaves: repeat until nothing changes. Each round starts with an empty owner map and walks the tasks sorted by (wave, id). A task whose wave is not above a dependency's moves to that dependency's wave + 1, which counts as a change, and the walk goes on. If one of its files is already owned in its wave by another task, it logs at INFO `<id> shares <file> with <other>: moved to wave <n+1>`, moves one wave on and restarts the round. Otherwise it claims its files in its wave.\n  5. It returns the tasks, each with its original keys in their order and `wave` (int) added last, sorted by (wave, id).\n- widths(self, graph: List[JsonTypes.Object]) -> Tuple[int, int]: (number of waves = the highest wave, the number of tasks of the widest wave); (0, 0) for an empty graph.\n\nRaises: SEPlanError from `bootstrap_harness.plans.models.exceptions` (one-argument message). JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: AnswerJournal reads the planner's latest answer from the workflow journals",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_plan/answers/test_answer_journal.py"
    ],
    "brief": "Write the tests of `AnswerJournal`, which reads the planner's structured answer for a ticket from the journals Claude Code keeps for workflow runs. This is what lets the engine write PLAN.md from the planner's answer, never through an agent (UC-F5-02 steps 5 and 7, [docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md); D34, [docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)). Put them in one class `TestAnswerJournal` in `tests/harness/check_plan/answers/test_answer_journal.py`, a new sub-folder; no `__init__.py`, no helpers.py.\n\nBuild the journals as `tests/harness/tickets/helpers.py::plan_run` does: `<config>/projects/<slug of main>/<session>/subagents/workflows/<run>/journal.jsonl`, with one JSON event per line. A `started` event carries `key` and `label`; a `result` event carries `key` and `result`. Point `CLAUDE_CONFIG_DIR` at the temporary config folder with `monkeypatch.setenv`. Before writing the fixtures, look read-only at one real journal under `~/.claude/projects/*/*/subagents/workflows/*/journal.jsonl` (or `$CLAUDE_CONFIG_DIR`). Check that a `result` event holds the agent's whole structured output, and match the fixtures to the real shape. Report in the hand-off what you found.\n\nTests:\n- The result of the agent labelled `planner T9.01` is returned.\n- When the journal also holds `planner fix T9.01`, the later result (in file order) is returned.\n- Results of `planner T9.02`, of `ticket-writer T9.01` and of `planner T9.011` are ignored.\n- Of two journals holding a planner answer for the ticket, the most recently modified one wins (set the times with `os.utime`).\n- A non-JSON line is skipped. A `result` that is not an object is skipped.\n- No journal, or no planner answer for the ticket, raises `SEPlanError`.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py` (import `bootstrap_harness.plans.answers.answer_journal`).\n\nclass AnswerJournal (no base):\n- LABELS: ClassVar[Tuple[str, ...]] = (\"planner {ticket}\", \"planner fix {ticket}\")  (formatted with the ticket ID and compared for equality with a `started` event's `label`)\n- __init__(self, workflows: Optional[LiveWorkflows] = None, logger: Optional[Logger] = None) -> None, where LiveWorkflows is `bootstrap_harness.tickets.start.live_workflows.LiveWorkflows`. It defaults to a new one and uses `claude_projects(main) -> List[Path]`, which honours `CLAUDE_CONFIG_DIR`.\n- latest(self, main: Path, ticket: str) -> JsonTypes.Object: for each folder of `self.workflows.claude_projects(main)`, globs `*/subagents/workflows/*/journal.jsonl`, takes the journals newest modification time first, and returns, from the first journal that holds one, the last `result` event (in file order) whose `key` is the key of a `started` event labelled `planner <ticket>` or `planner fix <ticket>` and whose `result` is a JSON object. Lines that are not JSON are skipped with a WARNING log.\n  Raises SEPlanError(f\"No planner answer for {ticket} in the workflow journals.\") when none is found.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "done_when": "`uv run pytest --collect-only -q tests/harness/check_plan/answers/test_answer_journal.py` loads; the only error allowed is the import of `bootstrap_harness.plans.answers.answer_journal` (not written yet), which the hand-off reports.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py` (import `bootstrap_harness.plans.answers.answer_journal`).\n\nclass AnswerJournal (no base):\n- LABELS: ClassVar[Tuple[str, ...]] = (\"planner {ticket}\", \"planner fix {ticket}\")  (formatted with the ticket ID and compared for equality with a `started` event's `label`)\n- __init__(self, workflows: Optional[LiveWorkflows] = None, logger: Optional[Logger] = None) -> None, where LiveWorkflows is `bootstrap_harness.tickets.start.live_workflows.LiveWorkflows`. It defaults to a new one and uses `claude_projects(main) -> List[Path]`, which honours `CLAUDE_CONFIG_DIR`.\n- latest(self, main: Path, ticket: str) -> JsonTypes.Object: for each folder of `self.workflows.claude_projects(main)`, globs `*/subagents/workflows/*/journal.jsonl`, takes the journals newest modification time first, and returns, from the first journal that holds one, the last `result` event (in file order) whose `key` is the key of a `started` event labelled `planner <ticket>` or `planner fix <ticket>` and whose `result` is a JSON object. Lines that are not JSON are skipped with a WARNING log.\n  Raises SEPlanError(f\"No planner answer for {ticket} in the workflow journals.\") when none is found.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: PlanWriter and plan.py write write PLAN.md from the answer, the same page as before",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_plan/pages/test_page_writer.py"
    ],
    "brief": "Write the tests of `PlanWriter` and of the new `plan.py write` sub-command, in one class `TestPageWriter` in `tests/harness/check_plan/pages/test_page_writer.py`. This is a new sub-folder (the parent is at 5 of 5 files); no `__init__.py`, no helpers.py.\n\nSpecifications: UC-F5-02 steps 5 to 7, postconditions and acceptance criteria 1, 3 and 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criteria 1 and 2: the engine writes PLAN.md, never the agent, the same as before, and an answer with an empty field is refused.\n\nBuild a temporary root with `docs/tickets/T9.01/TICKET.md`, starting `# T9.01: A title` and holding a `## Assumptions` section of two bullets, then another `## ` section. Use a well-formed answer of 2 or 3 tasks, one with a non-empty interface.\n\nTests:\n- `PlanWriter().text(...)` equals `PlanPage().render(...)` of the page built by hand in the layout the scribe was told to write: `# T9.01: A title`, the status line `**Plan:** 🟡 Awaiting approval`, `## Summary` with the summary, `## Assumptions` with one `- ` bullet per assumption (the ticket's then the answer's, or `None.` when there are none), then `## Task graph` and the ```json block of `AnswerWaves().graph(tasks)` dumped with `indent=2, ensure_ascii=False`.\n- `write(root, ticket, answer)` writes `docs/tickets/T9.01/PLAN.md` with that text and returns the graph. Then `PlanCommand(root=root).main([\"check\", \"--ticket\", \"T9.01\"]) == 0`, and `render` leaves the file byte-identical.\n- A missing TICKET.md, or one without its `# T9.01: ` title, raises `SEPlanError` and writes no PLAN.md.\n- `PlanCommand(root=root).main([\"write\", \"--ticket\", \"T9.01\", \"--answer\", str(answer_file)])` returns 0 and prints, on its last stdout line, `json.dumps({\"tasks\": n, \"waves\": m, \"widest\": w})` (use `capsys`).\n- The same command with an answer whose `tasks[0].brief` is `\"\"` returns 1, prints a line starting with `tasks[0].brief: `, and writes no PLAN.md. An existing PLAN.md is left byte-identical.\n- Without `--answer`, the command reads the answer from the workflow journal. Write one under a temporary `CLAUDE_CONFIG_DIR`, as `tests/harness/tickets/helpers.py::plan_run` lays it out (a `started` event labelled `planner T9.01`, then its `result` holding the answer), and expect 0 and the PLAN.md written. With no journal it returns 1 and writes nothing.\n- A ticket ID like `T9` makes `main` exit 2 (argparse), as the other sub-commands do.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` (import `bootstrap_harness.plans.rendering.plan_writer`).\n\nclass PlanWriter (no base):\n- PLAN_AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n- TITLE: ClassVar[re.Pattern[str]] = re.compile(r\"^# T\\d+\\.\\d{2}: (.+)$\", re.MULTILINE)\n- ASSUMPTIONS: ClassVar[re.Pattern[str]] = re.compile(r\"^## Assumptions\\n(.*?)(?=^## |\\Z)\", re.MULTILINE | re.DOTALL)\n- __init__(self, page: Optional[PlanPage] = None, waves: Optional[AnswerWaves] = None, logger: Optional[Logger] = None) -> None  (PlanPage from `bootstrap_harness.plans.rendering.plan_page`, AnswerWaves from `bootstrap_harness.plans.answers.answer_waves`)\n- text(self, ticket: str, title: str, answer: JsonTypes.Object, ticket_assumptions: List[str]) -> str: graph = self.waves.graph(answer[\"tasks\"]). The page is exactly\n  f\"# {ticket}: {title}\\n\\n**Plan:** 🟡 Awaiting approval\\n\\n## Summary\\n\\n{summary}\\n\\n## Assumptions\\n\\n{bullets}\\n\\n## Task graph\\n\\n```json\\n{json.dumps(graph, indent=2, ensure_ascii=False)}\\n```\\n\"\n  where bullets = \"\\n\".join(f\"- {a}\" for a in ticket_assumptions + answer[\"assumptions\"]), or \"None.\" when both are empty. It returns self.page.render(page). Raises SEPlanError (a cycle, or rendering that would change the graph).\n- write(self, root: Path, ticket: str, answer: JsonTypes.Object) -> List[JsonTypes.Object]: reads `root/docs/tickets/<ticket>/TICKET.md`. The title is TITLE's group 1. The ticket assumptions are the `- ` bullets of the ASSUMPTIONS section without their `- `, an indented continuation line joining its bullet with one space. It writes `root/docs/tickets/<ticket>/PLAN.md` (utf-8) with text(...) and returns the graph (the tasks with their waves). Raises SEPlanError when TICKET.md is missing or has no title, and writes nothing then.\n\nModule `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`, class PlanCommand(HarnessCommand), constructor unchanged `PlanCommand(root: Optional[Path] = None, logger: Optional[Logger] = None)`:\n- COMMANDS: (\"render\", \"check\", \"outline\", \"task\", \"write\")\n- new attributes: answers (PlannerAnswer, `bootstrap_harness.plans.answers.planner_answer`), journal (AnswerJournal, `bootstrap_harness.plans.answers.answer_journal`), writer (PlanWriter on self.page)\n- `write --ticket <ID> [--answer <path to a JSON file>]`: the answer is read from the file, or else from `self.journal.latest(self.root, ticket)`. When it cannot be read (OSError, json.JSONDecodeError, SEPlanError), it prints the problem and returns 1. When `self.answers.problems(answer)` is not empty, it prints each problem on its own line, writes nothing and returns 1. Otherwise it calls `self.writer.write(self.root, ticket, answer)`; an SEPlanError prints and returns 1. On success it prints `json.dumps({\"tasks\": n, \"waves\": m, \"widest\": w})` (from `AnswerWaves.widths`) as its last line and returns 0. A ticket ID that is not `T\\d{1,2}\\.\\d{2}` exits 2 through parser.error, as for the other sub-commands.\n\nSupporting interfaces:\n- PlannerAnswer.problems(answer: JsonTypes.Value) -> List[str], each `<path>: <why>`, for example `tasks[0].brief: ...`.\n- AnswerWaves.graph(tasks) -> List[JsonTypes.Object] and AnswerWaves.widths(graph) -> Tuple[int, int].\n- AnswerJournal.latest(main: Path, ticket: str) -> JsonTypes.Object reads `<CLAUDE_CONFIG_DIR>/projects/<slug>/<session>/subagents/workflows/<run>/journal.jsonl`: the last result of the agent labelled `planner <ID>` or `planner fix <ID>`. It raises SEPlanError when there is none.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "done_when": "`uv run pytest --collect-only -q tests/harness/check_plan/pages/test_page_writer.py` loads; the only errors allowed are the imports of `bootstrap_harness.plans.rendering.plan_writer` and `bootstrap_harness.plans.answers.*` (not written yet), which the hand-off reports.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` (import `bootstrap_harness.plans.rendering.plan_writer`).\n\nclass PlanWriter (no base):\n- PLAN_AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n- TITLE: ClassVar[re.Pattern[str]] = re.compile(r\"^# T\\d+\\.\\d{2}: (.+)$\", re.MULTILINE)\n- ASSUMPTIONS: ClassVar[re.Pattern[str]] = re.compile(r\"^## Assumptions\\n(.*?)(?=^## |\\Z)\", re.MULTILINE | re.DOTALL)\n- __init__(self, page: Optional[PlanPage] = None, waves: Optional[AnswerWaves] = None, logger: Optional[Logger] = None) -> None  (PlanPage from `bootstrap_harness.plans.rendering.plan_page`, AnswerWaves from `bootstrap_harness.plans.answers.answer_waves`)\n- text(self, ticket: str, title: str, answer: JsonTypes.Object, ticket_assumptions: List[str]) -> str: graph = self.waves.graph(answer[\"tasks\"]). The page is exactly\n  f\"# {ticket}: {title}\\n\\n**Plan:** 🟡 Awaiting approval\\n\\n## Summary\\n\\n{summary}\\n\\n## Assumptions\\n\\n{bullets}\\n\\n## Task graph\\n\\n```json\\n{json.dumps(graph, indent=2, ensure_ascii=False)}\\n```\\n\"\n  where bullets = \"\\n\".join(f\"- {a}\" for a in ticket_assumptions + answer[\"assumptions\"]), or \"None.\" when both are empty. It returns self.page.render(page). Raises SEPlanError (a cycle, or rendering that would change the graph).\n- write(self, root: Path, ticket: str, answer: JsonTypes.Object) -> List[JsonTypes.Object]: reads `root/docs/tickets/<ticket>/TICKET.md`. The title is TITLE's group 1. The ticket assumptions are the `- ` bullets of the ASSUMPTIONS section without their `- `, an indented continuation line joining its bullet with one space. It writes `root/docs/tickets/<ticket>/PLAN.md` (utf-8) with text(...) and returns the graph (the tasks with their waves). Raises SEPlanError when TICKET.md is missing or has no title, and writes nothing then.\n\nModule `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`, class PlanCommand(HarnessCommand), constructor unchanged `PlanCommand(root: Optional[Path] = None, logger: Optional[Logger] = None)`:\n- COMMANDS: (\"render\", \"check\", \"outline\", \"task\", \"write\")\n- new attributes: answers (PlannerAnswer, `bootstrap_harness.plans.answers.planner_answer`), journal (AnswerJournal, `bootstrap_harness.plans.answers.answer_journal`), writer (PlanWriter on self.page)\n- `write --ticket <ID> [--answer <path to a JSON file>]`: the answer is read from the file, or else from `self.journal.latest(self.root, ticket)`. When it cannot be read (OSError, json.JSONDecodeError, SEPlanError), it prints the problem and returns 1. When `self.answers.problems(answer)` is not empty, it prints each problem on its own line, writes nothing and returns 1. Otherwise it calls `self.writer.write(self.root, ticket, answer)`; an SEPlanError prints and returns 1. On success it prints `json.dumps({\"tasks\": n, \"waves\": m, \"widest\": w})` (from `AnswerWaves.widths`) as its last line and returns 0. A ticket ID that is not `T\\d{1,2}\\.\\d{2}` exits 2 through parser.error, as for the other sub-commands.\n\nSupporting interfaces:\n- PlannerAnswer.problems(answer: JsonTypes.Value) -> List[str], each `<path>: <why>`, for example `tasks[0].brief: ...`.\n- AnswerWaves.graph(tasks) -> List[JsonTypes.Object] and AnswerWaves.widths(graph) -> Tuple[int, int].\n- AnswerJournal.latest(main: Path, ticket: str) -> JsonTypes.Object reads `<CLAUDE_CONFIG_DIR>/projects/<slug>/<session>/subagents/workflows/<run>/journal.jsonl`: the last result of the agent labelled `planner <ID>` or `planner fix <ID>`. It raises SEPlanError when there is none.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: ticket-plan.js writes the plan through plan.py write, and the planner knows it",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_plan/pages/test_page_workflow.py"
    ],
    "brief": "Write the wiring tests of the plan written from the planner's answer, in one class `TestPageWorkflow` in `tests/harness/check_plan/pages/test_page_workflow.py`, a new sub-folder; no `__init__.py`. Read the files with `tests.harness.wiring.helpers.repo_text` and `phase_titles`, as `tests/harness/wiring/test_ticket_workflows.py` does.\n\nSpecifications: UC-F5-02 step 5 and \"AI involvement\" (the planner reads and never writes; the engine writes PLAN.md) ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criterion 2.\n\nTests (they fail until the workflow changes, which is expected):\n- `.claude/workflows/ticket-plan.js` contains `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}`.\n- It no longer contains `Write docs/tickets/${ID}/PLAN.md` nor `function computeWaves(`: no agent writes the plan, and the waves are computed by the engine.\n- Its phases are still `[\"Ticket\", \"Check\", \"Plan\", \"Write\"]`, and it still contains `python3 .claude/skills/ticket/scripts/check_plan.py ${ID}` and `board.py move --ticket ${ID} --status planned`.\n- The block `const PLAN_SCHEMA = {` ... `}` (column 0) contains `minLength: 1` and `minItems: 1`. It still contains `id: { type: 'string', pattern: TASK_ID_PATTERN },`.\n- `.claude/agents/planner.md` contains the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`, and still names TKT-21.\n\nInterface (the tests and the code meet on it): In `.claude/workflows/ticket-plan.js`:\n- `const NOT_BLANK = '\\\\S'` is one line at column 0, beside `const WORKERS = [...]` and `const TASK_ID_PATTERN = '^K\\\\d{2}$'`.\n- `const PLAN_SCHEMA = {` ... `}` (closed at column 0) refers only to WORKERS, TASK_ID_PATTERN and NOT_BLANK. It is `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, every item of files and every item of assumptions; `minItems: 1` on tasks and files; `id: { type: 'string', pattern: TASK_ID_PATTERN },` and `depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },` unchanged; `interface: { type: 'string' }` with no minimum. It equals PlannerAnswer.SCHEMA of `bootstrap_harness.plans.answers.planner_answer`.\n- The Write phase runs `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through runExactly (a runner step, exit 0 expected). It parses its last output line `{\"tasks\": n, \"waves\": m, \"widest\": w}`, and no agent is asked to `Write docs/tickets/${ID}/PLAN.md`. `function computeWaves(` and `shapeOf` are gone.\n- The phases stay `Ticket`, `Check`, `Plan`, `Write`.\n\nIn `.claude/agents/planner.md`: the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`.",
    "done_when": "`uv run pytest --collect-only -q tests/harness/check_plan/pages/test_page_workflow.py` loads with no error.",
    "interface": "In `.claude/workflows/ticket-plan.js`:\n- `const NOT_BLANK = '\\\\S'` is one line at column 0, beside `const WORKERS = [...]` and `const TASK_ID_PATTERN = '^K\\\\d{2}$'`.\n- `const PLAN_SCHEMA = {` ... `}` (closed at column 0) refers only to WORKERS, TASK_ID_PATTERN and NOT_BLANK. It is `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, every item of files and every item of assumptions; `minItems: 1` on tasks and files; `id: { type: 'string', pattern: TASK_ID_PATTERN },` and `depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },` unchanged; `interface: { type: 'string' }` with no minimum. It equals PlannerAnswer.SCHEMA of `bootstrap_harness.plans.answers.planner_answer`.\n- The Write phase runs `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through runExactly (a runner step, exit 0 expected). It parses its last output line `{\"tasks\": n, \"waves\": m, \"widest\": w}`, and no agent is asked to `Write docs/tickets/${ID}/PLAN.md`. `function computeWaves(` and `shapeOf` are gone.\n- The phases stay `Ticket`, `Check`, `Plan`, `Write`.\n\nIn `.claude/agents/planner.md`: the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: tickets-approve prints one line per ticket, exits 1 on a missing or failing plan, and takes a stopped ticket's changed plan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_plan/approvals/test_approval_group.py"
    ],
    "brief": "Write the tests of the group approval, in one class `TestApprovalGroup` in `tests/harness/check_plan/approvals/test_approval_group.py`, a new sub-folder (the parent is at 5 of 5 files); no `__init__.py`, no helpers.py. Reuse the fixtures of `tests/harness/tickets/helpers.py` (`make_repo`, `write_plan`, `open_ticket`, `plan_run`, `environment`, `repo_root`, `AWAITING`, `APPROVED`, `NEXT`, `OTHER_AREA`, `SAME_AREA`, `EPIC`, `PHASE`) without changing that file. Run `.claude/scripts/tickets/tickets.py approve <refs>` as a child process with `environment(...)` plus `CLAUDE_CONFIG_DIR` set to an empty temporary folder, so that no live run of this machine is read.\n\nSpecifications: UC-F5-03 alternative flows 1 and 3 and acceptance criteria 5 and 6 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T13-10, the skill's exit code decides ([docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)), and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criteria 3, 4 and 5.\n\nTests:\n- Criterion 3: three awaiting plans of P9 (NEXT, OTHER_AREA, SAME_AREA), with `HS_CHECK_PLAN` set to a command that fails only for OTHER_AREA, for instance `python3 -c \"import sys; sys.exit(sys.argv[1] == 'T9.03')\"`; the check command gets the ticket ID appended. The other two plans are approved, OTHER_AREA is left awaiting, and stdout holds exactly one line per resolved ticket. One line is `❌ T9.03: PLAN.md fails check_plan.py, left awaiting approval.`, the two others start with `🟢`. The exit code is 1.\n- Criterion 4: EPIC with NEXT awaiting and OTHER_AREA without PLAN.md. NEXT is approved, a line `❌ T9.03: no PLAN.md, nothing to approve.` is printed, one line per ticket, and the exit code is 1.\n- An already approved plan prints `✅ <ID>: plan already approved.` and is unchanged; the exit code is 0 when nothing else fails.\n- A group whose every ticket is done prints one line starting with `🏁` and exits 0 (never silent).\n- Criterion 5: NEXT is opened with `open_ticket` (its `.git/erp/T9.01/state.json`, `integrated` set to [\"K01\"] by rewriting the file) and its PLAN.md awaits approval again, so it is a stopped run whose plan changed. Approve prints `🟢 T9.01: changed plan approved, the next run resumes with it` and exits 0. PLAN.md holds `**Plan:** 🟢 Approved`, PROGRESS.md holds `Changed plan approved by the person (group approval)`, and state.json is byte-identical, so the next run skips K01 (TKT-11).\n- The same ticket with a live `ticket-run` journal (`plan_run(config, main, NEXT, returned=False, age_s=0, workflow=\"ticket-run\")`, plus `a_session` if the liveness needs it) is not approved: a `❌ T9.01: ` line, the plan still awaiting, exit 1.\n- Unit level: `PlanApprovals(TicketGroups()).approve_group(main, [])` returns (one 🏁 line, 0).\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`, class PlanApprovals (no base). Unchanged: REPOSITORY, CHECK_PLAN_ENV = \"HS_CHECK_PLAN\", PLAN_AWAITING, PLAN_APPROVED, EVENTS_HEADER, `__init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None)`, `awaiting(self, main: Path, group: List[str]) -> List[str]`.\n- check_plan_passes(self, main: Path, ticket: str) -> bool: the command of HS_CHECK_PLAN is `shlex.split(command) + [ticket]` (the ticket ID appended as the last argument). The default is still `check_plan.py <ticket> --root <main>`. True when the check exits 0 and prints nothing.\n- approve(self, main: Path, ticket: str, resumed: bool = False) -> str:\n  - resumed False: unchanged. Returns `🟢 <ID>: plan approved`, or `❌ <ID>: PLAN.md fails check_plan.py, left awaiting approval.`; on success it adds the PROGRESS.md event `Plan approved by the person (group approval)` and moves the card on this repository.\n  - resumed True: the same check. On success it returns `🟢 <ID>: changed plan approved, the next run resumes with it`, adds the PROGRESS.md event row `Changed plan approved by the person (group approval), the next run resumes with it`, does not move the card and never touches `.git/erp/<ID>/`.\n- approve_group(self, main: Path, group: List[str]) -> Tuple[List[str], int]: returns one line per ticket of `group`, in order, and the exit code (1 when any line starts with `❌`, else 0). An empty group gives [\"🏁 No ticket of the group is left to approve.\"], 0. Per ticket, from `self.groups.rows(main, group)` (GroupRow.state):\n  - `planned`: self.approve(main, ticket).\n  - `running` with `self.groups.rule.plans.plan_state(main, ticket) == \"planned\"`: when the ticket is not in `self.groups.workflows.live_tickets(main, LiveWorkflows.RUN_WORKFLOW)`, self.approve(main, ticket, resumed=True); otherwise `❌ <ID>: its run is live, its changed plan is approved once the run stops.`\n  - `no_plan`: `❌ <ID>: no PLAN.md, nothing to approve.`\n  - `planning`: `❌ <ID>: PLAN.md is being written, nothing to approve yet.`\n  - `approved`: `✅ <ID>: plan already approved.`\n  - any other state (merged, review, code_review, running with an approved plan): `➖ <ID>: <GroupReport.LABEL[state]>, nothing to approve.` (GroupReport from `bootstrap_harness.tickets.group.group_report`).\n\nModule `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`, TicketsCommand._approve(main, refs) -> int: `lines, code = self.approvals.approve_group(main, self.groups.resolve(main, refs))`. It prints each line on stdout, flushes the notes on stderr and returns code. An unknown reference still prints why on stderr and exits 1.",
    "done_when": "`uv run pytest --collect-only -q tests/harness/check_plan/approvals/test_approval_group.py` loads with no error (the module it imports exists; `approve_group` is called at run time).",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`, class PlanApprovals (no base). Unchanged: REPOSITORY, CHECK_PLAN_ENV = \"HS_CHECK_PLAN\", PLAN_AWAITING, PLAN_APPROVED, EVENTS_HEADER, `__init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None)`, `awaiting(self, main: Path, group: List[str]) -> List[str]`.\n- check_plan_passes(self, main: Path, ticket: str) -> bool: the command of HS_CHECK_PLAN is `shlex.split(command) + [ticket]` (the ticket ID appended as the last argument). The default is still `check_plan.py <ticket> --root <main>`. True when the check exits 0 and prints nothing.\n- approve(self, main: Path, ticket: str, resumed: bool = False) -> str:\n  - resumed False: unchanged. Returns `🟢 <ID>: plan approved`, or `❌ <ID>: PLAN.md fails check_plan.py, left awaiting approval.`; on success it adds the PROGRESS.md event `Plan approved by the person (group approval)` and moves the card on this repository.\n  - resumed True: the same check. On success it returns `🟢 <ID>: changed plan approved, the next run resumes with it`, adds the PROGRESS.md event row `Changed plan approved by the person (group approval), the next run resumes with it`, does not move the card and never touches `.git/erp/<ID>/`.\n- approve_group(self, main: Path, group: List[str]) -> Tuple[List[str], int]: returns one line per ticket of `group`, in order, and the exit code (1 when any line starts with `❌`, else 0). An empty group gives [\"🏁 No ticket of the group is left to approve.\"], 0. Per ticket, from `self.groups.rows(main, group)` (GroupRow.state):\n  - `planned`: self.approve(main, ticket).\n  - `running` with `self.groups.rule.plans.plan_state(main, ticket) == \"planned\"`: when the ticket is not in `self.groups.workflows.live_tickets(main, LiveWorkflows.RUN_WORKFLOW)`, self.approve(main, ticket, resumed=True); otherwise `❌ <ID>: its run is live, its changed plan is approved once the run stops.`\n  - `no_plan`: `❌ <ID>: no PLAN.md, nothing to approve.`\n  - `planning`: `❌ <ID>: PLAN.md is being written, nothing to approve yet.`\n  - `approved`: `✅ <ID>: plan already approved.`\n  - any other state (merged, review, code_review, running with an approved plan): `➖ <ID>: <GroupReport.LABEL[state]>, nothing to approve.` (GroupReport from `bootstrap_harness.tickets.group.group_report`).\n\nModule `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`, TicketsCommand._approve(main, refs) -> int: `lines, code = self.approvals.approve_group(main, self.groups.resolve(main, refs))`. It prints each line on stdout, flushes the notes on stderr and returns code. An unknown reference still prints why on stderr and exits 1.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: an agent's approval is refused by the hooks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/harness/check_plan/approvals/test_approval_guard.py"
    ],
    "brief": "Write the tests of `ApprovalGuard` and its wiring into the two PreToolUse hooks, in one class `TestApprovalGuard` in `tests/harness/check_plan/approvals/test_approval_guard.py`, a new sub-folder; no `__init__.py`, no helpers.py.\n\nSpecifications: UC-F5-03 error flow 3, \"AI involvement\" and acceptance criterion 4 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T08-04 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). Ticket criterion 6: given an agent session, when it runs tickets-approve or writes the approval line, the approval is refused.\n\nUnit tests on `ApprovalGuard().decide(payload)`:\n- A Bash `python3 .claude/scripts/tickets/tickets.py approve E9.1` with `agent_id` or `agent_type` in the payload gives decision `deny`, and the reason starts with `An agent never approves a plan`.\n- The same command without them (the main session) returns None. The git guard still asks the person, which is today's behaviour.\n- An Edit of `<tmp>/docs/tickets/T9.01/PLAN.md` whose new_string holds `**Plan:** 🟢 Approved` and whose old_string does not gives `deny`, in a subagent and in the main session alike, with a reason starting `Only the person writes the approval line`.\n- An Edit whose old_string already holds the line (the Push line added below it) returns None.\n- A Write of a PLAN.md holding the approved line is denied when the file on disk lacks it or does not exist, and allowed when the file on disk already holds it.\n- A MultiEdit with one edit adding the line is denied.\n- The same writes to `TICKET.md`, or a Write of a PLAN.md awaiting approval, return None.\n- A Bash command that only reads the line (`grep -qx '\\*\\*Plan:\\*\\* 🟢 Approved' docs/tickets/T9.01/PLAN.md`) returns None.\n\nEnd to end: run `.claude/hooks/guard_git.py` and `.claude/hooks/guard_ownership.py` as child processes (cwd a temporary git repository with no worker marker), the payload as JSON on stdin. The subagent approve prints a `deny` hookSpecificOutput from guard_git.py. The main-session approve still prints an `ask` from guard_git.py. The Edit adding the approval line prints a `deny` from guard_ownership.py. Both exit 0.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py` (import `bootstrap_harness.hooks.approval_guard.approval_guard`), with an empty `.claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py`.\n\nclass ApprovalGuard(PreToolUseGuard)  (PreToolUseGuard from `bootstrap_harness.hooks.pre_tool_use_guard`):\n- APPROVE: ClassVar[re.Pattern[str]] = re.compile(r\"\\btickets\\.py\\s+approve\\b\")\n- PLAN_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"(^|/)docs/tickets/T\\d+\\.\\d{2}/PLAN\\.md$\")\n- PLAN_APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n- WRITE_TOOLS: ClassVar[Tuple[str, ...]] = (\"Edit\", \"Write\", \"MultiEdit\")\n- AGENT_APPROVE_REASON: ClassVar[str], starting \"An agent never approves a plan\" (it names TKT-3, TKT-20 and REQ-T08-04)\n- APPROVAL_LINE_REASON: ClassVar[str], starting \"Only the person writes the approval line\" (it names TKT-3 and REQ-T08-04 and points to the tickets-approve skill)\n- __init__(self, logger: Optional[Logger] = None) -> None\n- decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:\n  - tool_name \"Bash\", tool_input.command matching APPROVE, and payload `agent_id` or `agent_type` a non-empty string (a subagent): PreToolUseDecision(\"deny\", AGENT_APPROVE_REASON).\n  - tool_name in WRITE_TOOLS and tool_input.file_path matching PLAN_FILE, where the write adds PLAN_APPROVED: Edit, new_string holds it and old_string does not; MultiEdit, any edit does so; Write, content holds it and the file on disk does not exist or lacks it. Then PreToolUseDecision(\"deny\", APPROVAL_LINE_REASON), whatever the session.\n  - Otherwise None. It never raises on a malformed payload: missing keys give None.\n\nPreToolUseDecision is `bootstrap_harness.hooks.models.pre_tool_use_decision.PreToolUseDecision(decision: str, reason: str)` with `.output()`.\n\nWiring:\n- `bootstrap_harness.hooks.commands.guard_git_command.GuardGitCommand.__init__(self, guard: Optional[GitGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. handle() prints `self.approvals.decide(payload)` when it is not None, else GitGuard's decision as before.\n- `bootstrap_harness.hooks.commands.guard_ownership_command.GuardOwnershipCommand.__init__(self, guard: Optional[OwnershipGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. Inside its existing try, `decision = self.approvals.decide(payload) or self.guard.decide(payload)`.\n\nBoth commands still exit 0 and print the decision JSON on stdout.",
    "done_when": "`uv run pytest --collect-only -q tests/harness/check_plan/approvals/test_approval_guard.py` loads; the only error allowed is the import of `bootstrap_harness.hooks.approval_guard.approval_guard` (not written yet), which the hand-off reports.",
    "interface": "Module `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py` (import `bootstrap_harness.hooks.approval_guard.approval_guard`), with an empty `.claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py`.\n\nclass ApprovalGuard(PreToolUseGuard)  (PreToolUseGuard from `bootstrap_harness.hooks.pre_tool_use_guard`):\n- APPROVE: ClassVar[re.Pattern[str]] = re.compile(r\"\\btickets\\.py\\s+approve\\b\")\n- PLAN_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"(^|/)docs/tickets/T\\d+\\.\\d{2}/PLAN\\.md$\")\n- PLAN_APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n- WRITE_TOOLS: ClassVar[Tuple[str, ...]] = (\"Edit\", \"Write\", \"MultiEdit\")\n- AGENT_APPROVE_REASON: ClassVar[str], starting \"An agent never approves a plan\" (it names TKT-3, TKT-20 and REQ-T08-04)\n- APPROVAL_LINE_REASON: ClassVar[str], starting \"Only the person writes the approval line\" (it names TKT-3 and REQ-T08-04 and points to the tickets-approve skill)\n- __init__(self, logger: Optional[Logger] = None) -> None\n- decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:\n  - tool_name \"Bash\", tool_input.command matching APPROVE, and payload `agent_id` or `agent_type` a non-empty string (a subagent): PreToolUseDecision(\"deny\", AGENT_APPROVE_REASON).\n  - tool_name in WRITE_TOOLS and tool_input.file_path matching PLAN_FILE, where the write adds PLAN_APPROVED: Edit, new_string holds it and old_string does not; MultiEdit, any edit does so; Write, content holds it and the file on disk does not exist or lacks it. Then PreToolUseDecision(\"deny\", APPROVAL_LINE_REASON), whatever the session.\n  - Otherwise None. It never raises on a malformed payload: missing keys give None.\n\nPreToolUseDecision is `bootstrap_harness.hooks.models.pre_tool_use_decision.PreToolUseDecision(decision: str, reason: str)` with `.output()`.\n\nWiring:\n- `bootstrap_harness.hooks.commands.guard_git_command.GuardGitCommand.__init__(self, guard: Optional[GitGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. handle() prints `self.approvals.decide(payload)` when it is not None, else GitGuard's decision as before.\n- `bootstrap_harness.hooks.commands.guard_ownership_command.GuardOwnershipCommand.__init__(self, guard: Optional[OwnershipGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. Inside its existing try, `decision = self.approvals.decide(payload) or self.guard.decide(payload)`.\n\nBoth commands still exit 0 and print the decision JSON on stdout.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Build PlannerAnswer, the engine's check of the planner's answer",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/plans/answers/__init__.py",
      ".claude/scripts/bootstrap_harness/plans/answers/planner_answer.py"
    ],
    "brief": "Create the package `bootstrap_harness.plans.answers` (empty `__init__.py`) and `PlannerAnswer` in `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py`: the schema of the planner's structured answer, in which an empty field is refused, and its check. Standard library only; no jsonschema package.\n\nSpecifications: UC-F5-02 step 5 and acceptance criterion 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)). The empty `interface` stays allowed, because a task that creates no module pins none (planner.md).\n\nFollow AGENT.md's \"Harness code\" rules (TKT-33): no module docstring, a Google docstring on every class and method, private ones included; the two banners; the logger stored by the class itself; lazy logs; British English; `List`/`Dict`/`Optional` from typing; no `|` union, no `Any`/`object`; `JsonTypes.Value`/`JsonTypes.Object` from `bootstrap_harness.models.json_types`. The test `test_the_workflow_schema_is_the_engine_schema` passes only once the workflow changes in a later task: leave it failing.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py` (import `bootstrap_harness.plans.answers.planner_answer`), in a new package `bootstrap_harness.plans.answers` (`.claude/scripts/bootstrap_harness/plans/answers/__init__.py`, empty).\n\nclass PlannerAnswer (no base):\n- TASK_ID_PATTERN: ClassVar[str] = \"^K\\\\d{2}$\"  (the regex ^K\\d{2}$)\n- WORKERS: ClassVar[Tuple[str, ...]] = (\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\")\n- NOT_BLANK: ClassVar[str] = \"\\\\S\"  (the regex \\S)\n- SCHEMA: ClassVar[JsonTypes.Object], built of dicts and lists only (never tuples), exactly:\n  {\"type\": \"object\", \"properties\": {\n    \"summary\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n    \"tasks\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"object\", \"properties\": {\n      \"id\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN},\n      \"title\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"agent\": {\"type\": \"string\", \"enum\": [\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\"]},\n      \"depends_on\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN}},\n      \"files\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}},\n      \"brief\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"done_when\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"interface\": {\"type\": \"string\"}},\n      \"required\": [\"id\", \"title\", \"agent\", \"depends_on\", \"files\", \"brief\", \"done_when\", \"interface\"]}},\n    \"assumptions\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}}},\n   \"required\": [\"summary\", \"tasks\", \"assumptions\"]}\n- __init__(self, logger: Optional[Logger] = None) -> None\n- problems(self, answer: JsonTypes.Value) -> List[str]: checks the answer against SCHEMA (type, required, properties, items, minLength, minItems, pattern with re.search semantics, enum). It returns one problem per fault, each `<path>: <why>`, where path is `summary`, `tasks`, `tasks[1].brief`, `tasks[0].files[2]`, `assumptions[0]` and so on, and `<why>` is a full sentence ending with a full stop. A non-object answer gives a problem with the path `answer`. It returns [] for a valid answer and never raises.\n\nJsonTypes is `bootstrap_harness.models.json_types.JsonTypes` (`Value`, `Object`).\n\nIn `.claude/workflows/ticket-plan.js`, `const WORKERS = [...]`, `const TASK_ID_PATTERN = '^K\\\\d{2}$'` and `const NOT_BLANK = '\\\\S'` are each one line at column 0. `const PLAN_SCHEMA = {` ... `}` is a block closed by `}` at column 0 that refers to no other name, and it evaluates with node to a value equal to PlannerAnswer.SCHEMA.",
    "done_when": "`uv run pytest tests/harness/check_plan/answers/test_answer_schema.py -n 2 -k \"not test_the_workflow_schema_is_the_engine_schema\"` passes, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/answers/planner_answer.py` (import `bootstrap_harness.plans.answers.planner_answer`), in a new package `bootstrap_harness.plans.answers` (`.claude/scripts/bootstrap_harness/plans/answers/__init__.py`, empty).\n\nclass PlannerAnswer (no base):\n- TASK_ID_PATTERN: ClassVar[str] = \"^K\\\\d{2}$\"  (the regex ^K\\d{2}$)\n- WORKERS: ClassVar[Tuple[str, ...]] = (\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\")\n- NOT_BLANK: ClassVar[str] = \"\\\\S\"  (the regex \\S)\n- SCHEMA: ClassVar[JsonTypes.Object], built of dicts and lists only (never tuples), exactly:\n  {\"type\": \"object\", \"properties\": {\n    \"summary\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n    \"tasks\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"object\", \"properties\": {\n      \"id\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN},\n      \"title\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"agent\": {\"type\": \"string\", \"enum\": [\"test-writer\", \"implementer\", \"frontend-implementer\", \"doc-writer\"]},\n      \"depends_on\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"pattern\": TASK_ID_PATTERN}},\n      \"files\": {\"type\": \"array\", \"minItems\": 1, \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}},\n      \"brief\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"done_when\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK},\n      \"interface\": {\"type\": \"string\"}},\n      \"required\": [\"id\", \"title\", \"agent\", \"depends_on\", \"files\", \"brief\", \"done_when\", \"interface\"]}},\n    \"assumptions\": {\"type\": \"array\", \"items\": {\"type\": \"string\", \"minLength\": 1, \"pattern\": NOT_BLANK}}},\n   \"required\": [\"summary\", \"tasks\", \"assumptions\"]}\n- __init__(self, logger: Optional[Logger] = None) -> None\n- problems(self, answer: JsonTypes.Value) -> List[str]: checks the answer against SCHEMA (type, required, properties, items, minLength, minItems, pattern with re.search semantics, enum). It returns one problem per fault, each `<path>: <why>`, where path is `summary`, `tasks`, `tasks[1].brief`, `tasks[0].files[2]`, `assumptions[0]` and so on, and `<why>` is a full sentence ending with a full stop. A non-object answer gives a problem with the path `answer`. It returns [] for a valid answer and never raises.\n\nJsonTypes is `bootstrap_harness.models.json_types.JsonTypes` (`Value`, `Object`).\n\nIn `.claude/workflows/ticket-plan.js`, `const WORKERS = [...]`, `const TASK_ID_PATTERN = '^K\\\\d{2}$'` and `const NOT_BLANK = '\\\\S'` are each one line at column 0. `const PLAN_SCHEMA = {` ... `}` is a block closed by `}` at column 0 that refers to no other name, and it evaluates with node to a value equal to PlannerAnswer.SCHEMA.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Build AnswerWaves, the waves computed by the engine",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/plans/answers/answer_waves.py"
    ],
    "brief": "Create `AnswerWaves` in `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py`. It is a faithful Python port of `computeWaves` and of the interface folding of `shapeOf` in `.claude/workflows/ticket-plan.js` (read them there before they are removed), so that a well-formed answer renders the same PLAN.md as before. The package `__init__.py` is another task's; a namespace import works without it in your worktree.\n\nSpecifications: UC-F5-02 steps 6 and 7 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-4, a file owned by one task per wave.\n\nFollow AGENT.md's \"Harness code\" rules (TKT-33): standard library only, Google docstrings everywhere, banners, own logger, lazy logs, ERROR log before the raise, `message-lines` for multi-sentence messages, British English, typing from `typing`, `JsonTypes` from `bootstrap_harness.models.json_types`.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py` (import `bootstrap_harness.plans.answers.answer_waves`).\n\nclass AnswerWaves (no base):\n- INTERFACE_LEAD: ClassVar[str] = \"\\n\\nInterface (the tests and the code meet on it): \"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- graph(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]: works on copies and never mutates its input.\n  1. For each task, `interface` = str(task.get(\"interface\") or \"\").strip(). When it is non-empty and not a substring of `brief`, `brief` += INTERFACE_LEAD + interface.\n  2. Unknown or self dependencies are dropped from `depends_on`, logged at WARNING as `<id>: unknown dependencies dropped`.\n  3. wave = 1 + max(waves of its dependencies, 0). A cycle raises SEPlanError(\"Dependency cycle through <id>.\").\n  4. Exactly as the JS computeWaves: repeat until nothing changes. Each round starts with an empty owner map and walks the tasks sorted by (wave, id). A task whose wave is not above a dependency's moves to that dependency's wave + 1, which counts as a change, and the walk goes on. If one of its files is already owned in its wave by another task, it logs at INFO `<id> shares <file> with <other>: moved to wave <n+1>`, moves one wave on and restarts the round. Otherwise it claims its files in its wave.\n  5. It returns the tasks, each with its original keys in their order and `wave` (int) added last, sorted by (wave, id).\n- widths(self, graph: List[JsonTypes.Object]) -> Tuple[int, int]: (number of waves = the highest wave, the number of tasks of the widest wave); (0, 0) for an empty graph.\n\nRaises: SEPlanError from `bootstrap_harness.plans.models.exceptions` (one-argument message). JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "done_when": "`uv run pytest tests/harness/check_plan/answers/test_answer_waves.py -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/answers/answer_waves.py` (import `bootstrap_harness.plans.answers.answer_waves`).\n\nclass AnswerWaves (no base):\n- INTERFACE_LEAD: ClassVar[str] = \"\\n\\nInterface (the tests and the code meet on it): \"\n- __init__(self, logger: Optional[Logger] = None) -> None\n- graph(self, tasks: List[JsonTypes.Object]) -> List[JsonTypes.Object]: works on copies and never mutates its input.\n  1. For each task, `interface` = str(task.get(\"interface\") or \"\").strip(). When it is non-empty and not a substring of `brief`, `brief` += INTERFACE_LEAD + interface.\n  2. Unknown or self dependencies are dropped from `depends_on`, logged at WARNING as `<id>: unknown dependencies dropped`.\n  3. wave = 1 + max(waves of its dependencies, 0). A cycle raises SEPlanError(\"Dependency cycle through <id>.\").\n  4. Exactly as the JS computeWaves: repeat until nothing changes. Each round starts with an empty owner map and walks the tasks sorted by (wave, id). A task whose wave is not above a dependency's moves to that dependency's wave + 1, which counts as a change, and the walk goes on. If one of its files is already owned in its wave by another task, it logs at INFO `<id> shares <file> with <other>: moved to wave <n+1>`, moves one wave on and restarts the round. Otherwise it claims its files in its wave.\n  5. It returns the tasks, each with its original keys in their order and `wave` (int) added last, sorted by (wave, id).\n- widths(self, graph: List[JsonTypes.Object]) -> Tuple[int, int]: (number of waves = the highest wave, the number of tasks of the widest wave); (0, 0) for an empty graph.\n\nRaises: SEPlanError from `bootstrap_harness.plans.models.exceptions` (one-argument message). JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Build AnswerJournal, the planner's answer read from the workflow journals",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/plans/answers/answer_journal.py"
    ],
    "brief": "Create `AnswerJournal` in `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py`. It reads the planner's structured answer for a ticket from Claude Code's workflow journals, so that the engine, not an agent, writes PLAN.md from it. It reuses `LiveWorkflows.claude_projects` of `bootstrap_harness.tickets.start.live_workflows`, which honours `CLAUDE_CONFIG_DIR` (TKT-24). The package `__init__.py` is another task's; a namespace import works without it in your worktree. Before writing, look read-only at one real journal on this machine (`~/.claude/projects/*/*/subagents/workflows/*/journal.jsonl`) and check that a `result` event holds the agent's whole structured output. If it does not, say so in the hand-off.\n\nSpecifications: UC-F5-02 steps 5 and 7 and \"AI involvement\" ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)) and D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)).\n\nFollow AGENT.md's \"Harness code\" rules (TKT-33): standard library only, Google docstrings everywhere, banners, own logger, lazy logs, ERROR log before the raise, `encoding=\"utf-8\"`, British English.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py` (import `bootstrap_harness.plans.answers.answer_journal`).\n\nclass AnswerJournal (no base):\n- LABELS: ClassVar[Tuple[str, ...]] = (\"planner {ticket}\", \"planner fix {ticket}\")  (formatted with the ticket ID and compared for equality with a `started` event's `label`)\n- __init__(self, workflows: Optional[LiveWorkflows] = None, logger: Optional[Logger] = None) -> None, where LiveWorkflows is `bootstrap_harness.tickets.start.live_workflows.LiveWorkflows`. It defaults to a new one and uses `claude_projects(main) -> List[Path]`, which honours `CLAUDE_CONFIG_DIR`.\n- latest(self, main: Path, ticket: str) -> JsonTypes.Object: for each folder of `self.workflows.claude_projects(main)`, globs `*/subagents/workflows/*/journal.jsonl`, takes the journals newest modification time first, and returns, from the first journal that holds one, the last `result` event (in file order) whose `key` is the key of a `started` event labelled `planner <ticket>` or `planner fix <ticket>` and whose `result` is a JSON object. Lines that are not JSON are skipped with a WARNING log.\n  Raises SEPlanError(f\"No planner answer for {ticket} in the workflow journals.\") when none is found.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "done_when": "`uv run pytest tests/harness/check_plan/answers/test_answer_journal.py -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/answers/answer_journal.py` (import `bootstrap_harness.plans.answers.answer_journal`).\n\nclass AnswerJournal (no base):\n- LABELS: ClassVar[Tuple[str, ...]] = (\"planner {ticket}\", \"planner fix {ticket}\")  (formatted with the ticket ID and compared for equality with a `started` event's `label`)\n- __init__(self, workflows: Optional[LiveWorkflows] = None, logger: Optional[Logger] = None) -> None, where LiveWorkflows is `bootstrap_harness.tickets.start.live_workflows.LiveWorkflows`. It defaults to a new one and uses `claude_projects(main) -> List[Path]`, which honours `CLAUDE_CONFIG_DIR`.\n- latest(self, main: Path, ticket: str) -> JsonTypes.Object: for each folder of `self.workflows.claude_projects(main)`, globs `*/subagents/workflows/*/journal.jsonl`, takes the journals newest modification time first, and returns, from the first journal that holds one, the last `result` event (in file order) whose `key` is the key of a `started` event labelled `planner <ticket>` or `planner fix <ticket>` and whose `result` is a JSON object. Lines that are not JSON are skipped with a WARNING log.\n  Raises SEPlanError(f\"No planner answer for {ticket} in the workflow journals.\") when none is found.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "wave": 2
  },
  {
    "id": "K13",
    "title": "Build the group approval that is never silent and takes a stopped ticket's changed plan",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py",
      ".claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py"
    ],
    "brief": "Add `approve_group` and the `resumed` approval to `PlanApprovals` (`.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`). Append the ticket ID to the `HS_CHECK_PLAN` command, and make `TicketsCommand._approve` (`.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`) print what `approve_group` returns and exit with its code. Update the docstrings: the class Notes and TicketsCommand's usage notes on `approve`, which now prints one line per ticket, exits 1 on a missing, failing or being-written plan, and takes a stopped ticket's changed plan.\n\nSpecifications: UC-F5-03 alternative flows 1 and 3 and acceptance criteria 5 and 6 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T13-10 ([docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-11, TKT-20.\n\nFollow AGENT.md's \"Harness code\" rules (TKT-33): banners with sync methods before async ones, Google docstrings, own logger, lazy logs (INFO for what was done), match/case on the state where it reads best, British English. The existing tests of `tests/harness/tickets/` must pass unchanged (D47), for example `test_plans_already_approved_or_of_finished_tickets_are_left_alone` and `test_approve_leaves_a_plan_that_fails_its_check`.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`, class PlanApprovals (no base). Unchanged: REPOSITORY, CHECK_PLAN_ENV = \"HS_CHECK_PLAN\", PLAN_AWAITING, PLAN_APPROVED, EVENTS_HEADER, `__init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None)`, `awaiting(self, main: Path, group: List[str]) -> List[str]`.\n- check_plan_passes(self, main: Path, ticket: str) -> bool: the command of HS_CHECK_PLAN is `shlex.split(command) + [ticket]` (the ticket ID appended as the last argument). The default is still `check_plan.py <ticket> --root <main>`. True when the check exits 0 and prints nothing.\n- approve(self, main: Path, ticket: str, resumed: bool = False) -> str:\n  - resumed False: unchanged. Returns `🟢 <ID>: plan approved`, or `❌ <ID>: PLAN.md fails check_plan.py, left awaiting approval.`; on success it adds the PROGRESS.md event `Plan approved by the person (group approval)` and moves the card on this repository.\n  - resumed True: the same check. On success it returns `🟢 <ID>: changed plan approved, the next run resumes with it`, adds the PROGRESS.md event row `Changed plan approved by the person (group approval), the next run resumes with it`, does not move the card and never touches `.git/erp/<ID>/`.\n- approve_group(self, main: Path, group: List[str]) -> Tuple[List[str], int]: returns one line per ticket of `group`, in order, and the exit code (1 when any line starts with `❌`, else 0). An empty group gives [\"🏁 No ticket of the group is left to approve.\"], 0. Per ticket, from `self.groups.rows(main, group)` (GroupRow.state):\n  - `planned`: self.approve(main, ticket).\n  - `running` with `self.groups.rule.plans.plan_state(main, ticket) == \"planned\"`: when the ticket is not in `self.groups.workflows.live_tickets(main, LiveWorkflows.RUN_WORKFLOW)`, self.approve(main, ticket, resumed=True); otherwise `❌ <ID>: its run is live, its changed plan is approved once the run stops.`\n  - `no_plan`: `❌ <ID>: no PLAN.md, nothing to approve.`\n  - `planning`: `❌ <ID>: PLAN.md is being written, nothing to approve yet.`\n  - `approved`: `✅ <ID>: plan already approved.`\n  - any other state (merged, review, code_review, running with an approved plan): `➖ <ID>: <GroupReport.LABEL[state]>, nothing to approve.` (GroupReport from `bootstrap_harness.tickets.group.group_report`).\n\nModule `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`, TicketsCommand._approve(main, refs) -> int: `lines, code = self.approvals.approve_group(main, self.groups.resolve(main, refs))`. It prints each line on stdout, flushes the notes on stderr and returns code. An unknown reference still prints why on stderr and exits 1.",
    "done_when": "`uv run pytest tests/harness/check_plan/approvals/test_approval_group.py tests/harness/tickets -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/tickets/group/plan_approvals.py`, class PlanApprovals (no base). Unchanged: REPOSITORY, CHECK_PLAN_ENV = \"HS_CHECK_PLAN\", PLAN_AWAITING, PLAN_APPROVED, EVENTS_HEADER, `__init__(self, groups: Optional[TicketGroups] = None, logger: Optional[Logger] = None)`, `awaiting(self, main: Path, group: List[str]) -> List[str]`.\n- check_plan_passes(self, main: Path, ticket: str) -> bool: the command of HS_CHECK_PLAN is `shlex.split(command) + [ticket]` (the ticket ID appended as the last argument). The default is still `check_plan.py <ticket> --root <main>`. True when the check exits 0 and prints nothing.\n- approve(self, main: Path, ticket: str, resumed: bool = False) -> str:\n  - resumed False: unchanged. Returns `🟢 <ID>: plan approved`, or `❌ <ID>: PLAN.md fails check_plan.py, left awaiting approval.`; on success it adds the PROGRESS.md event `Plan approved by the person (group approval)` and moves the card on this repository.\n  - resumed True: the same check. On success it returns `🟢 <ID>: changed plan approved, the next run resumes with it`, adds the PROGRESS.md event row `Changed plan approved by the person (group approval), the next run resumes with it`, does not move the card and never touches `.git/erp/<ID>/`.\n- approve_group(self, main: Path, group: List[str]) -> Tuple[List[str], int]: returns one line per ticket of `group`, in order, and the exit code (1 when any line starts with `❌`, else 0). An empty group gives [\"🏁 No ticket of the group is left to approve.\"], 0. Per ticket, from `self.groups.rows(main, group)` (GroupRow.state):\n  - `planned`: self.approve(main, ticket).\n  - `running` with `self.groups.rule.plans.plan_state(main, ticket) == \"planned\"`: when the ticket is not in `self.groups.workflows.live_tickets(main, LiveWorkflows.RUN_WORKFLOW)`, self.approve(main, ticket, resumed=True); otherwise `❌ <ID>: its run is live, its changed plan is approved once the run stops.`\n  - `no_plan`: `❌ <ID>: no PLAN.md, nothing to approve.`\n  - `planning`: `❌ <ID>: PLAN.md is being written, nothing to approve yet.`\n  - `approved`: `✅ <ID>: plan already approved.`\n  - any other state (merged, review, code_review, running with an approved plan): `➖ <ID>: <GroupReport.LABEL[state]>, nothing to approve.` (GroupReport from `bootstrap_harness.tickets.group.group_report`).\n\nModule `.claude/scripts/bootstrap_harness/tickets/commands/tickets_command.py`, TicketsCommand._approve(main, refs) -> int: `lines, code = self.approvals.approve_group(main, self.groups.resolve(main, refs))`. It prints each line on stdout, flushes the notes on stderr and returns code. An unknown reference still prints why on stderr and exits 1.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "Build ApprovalGuard and wire it into the git and ownership hooks",
    "agent": "implementer",
    "depends_on": [
      "K07"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py",
      ".claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py",
      ".claude/scripts/bootstrap_harness/hooks/commands/guard_git_command.py",
      ".claude/scripts/bootstrap_harness/hooks/commands/guard_ownership_command.py"
    ],
    "brief": "Create the package `bootstrap_harness.hooks.approval_guard` with `ApprovalGuard(PreToolUseGuard)`, and wire it in front of the existing guards of `GuardGitCommand` (Bash, `.claude/hooks/guard_git.py`) and `GuardOwnershipCommand` (Edit, Write and MultiEdit, `.claude/hooks/guard_ownership.py`). The hook command files and `.claude/settings.json` are unchanged.\n- A subagent never runs `tickets.py approve`.\n- No session writes the approval line `**Plan:** 🟢 Approved` into a PLAN.md through the write tools. The person writes it in their editor or confirms `/tickets-approve`.\n- The main session's `tickets.py approve` still gets GitGuard's `ask`, which is today's behaviour.\n\nUpdate the Notes of both command docstrings.\n\nSpecifications: UC-F5-03 error flow 3, \"AI involvement\" and acceptance criterion 4 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T08-04 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-3, TKT-20.\n\nFollow AGENT.md's \"Harness code\" rules (TKT-33): standard library only, Google docstrings, banners, own logger (never passed to a class it creates), lazy logs, British English. The guard must never raise on a malformed payload. The existing hook tests must pass unchanged (D47): `tests/harness/gitflow/` and the ownership hook's tests.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py` (import `bootstrap_harness.hooks.approval_guard.approval_guard`), with an empty `.claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py`.\n\nclass ApprovalGuard(PreToolUseGuard)  (PreToolUseGuard from `bootstrap_harness.hooks.pre_tool_use_guard`):\n- APPROVE: ClassVar[re.Pattern[str]] = re.compile(r\"\\btickets\\.py\\s+approve\\b\")\n- PLAN_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"(^|/)docs/tickets/T\\d+\\.\\d{2}/PLAN\\.md$\")\n- PLAN_APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n- WRITE_TOOLS: ClassVar[Tuple[str, ...]] = (\"Edit\", \"Write\", \"MultiEdit\")\n- AGENT_APPROVE_REASON: ClassVar[str], starting \"An agent never approves a plan\" (it names TKT-3, TKT-20 and REQ-T08-04)\n- APPROVAL_LINE_REASON: ClassVar[str], starting \"Only the person writes the approval line\" (it names TKT-3 and REQ-T08-04 and points to the tickets-approve skill)\n- __init__(self, logger: Optional[Logger] = None) -> None\n- decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:\n  - tool_name \"Bash\", tool_input.command matching APPROVE, and payload `agent_id` or `agent_type` a non-empty string (a subagent): PreToolUseDecision(\"deny\", AGENT_APPROVE_REASON).\n  - tool_name in WRITE_TOOLS and tool_input.file_path matching PLAN_FILE, where the write adds PLAN_APPROVED: Edit, new_string holds it and old_string does not; MultiEdit, any edit does so; Write, content holds it and the file on disk does not exist or lacks it. Then PreToolUseDecision(\"deny\", APPROVAL_LINE_REASON), whatever the session.\n  - Otherwise None. It never raises on a malformed payload: missing keys give None.\n\nPreToolUseDecision is `bootstrap_harness.hooks.models.pre_tool_use_decision.PreToolUseDecision(decision: str, reason: str)` with `.output()`.\n\nWiring:\n- `bootstrap_harness.hooks.commands.guard_git_command.GuardGitCommand.__init__(self, guard: Optional[GitGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. handle() prints `self.approvals.decide(payload)` when it is not None, else GitGuard's decision as before.\n- `bootstrap_harness.hooks.commands.guard_ownership_command.GuardOwnershipCommand.__init__(self, guard: Optional[OwnershipGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. Inside its existing try, `decision = self.approvals.decide(payload) or self.guard.decide(payload)`.\n\nBoth commands still exit 0 and print the decision JSON on stdout.",
    "done_when": "`uv run pytest tests/harness/check_plan/approvals/test_approval_guard.py tests/harness/gitflow tests/harness/guard_role -n 2` passes, the ownership hook's existing tests pass, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/hooks/approval_guard/approval_guard.py` (import `bootstrap_harness.hooks.approval_guard.approval_guard`), with an empty `.claude/scripts/bootstrap_harness/hooks/approval_guard/__init__.py`.\n\nclass ApprovalGuard(PreToolUseGuard)  (PreToolUseGuard from `bootstrap_harness.hooks.pre_tool_use_guard`):\n- APPROVE: ClassVar[re.Pattern[str]] = re.compile(r\"\\btickets\\.py\\s+approve\\b\")\n- PLAN_FILE: ClassVar[re.Pattern[str]] = re.compile(r\"(^|/)docs/tickets/T\\d+\\.\\d{2}/PLAN\\.md$\")\n- PLAN_APPROVED: ClassVar[str] = \"**Plan:** 🟢 Approved\"\n- WRITE_TOOLS: ClassVar[Tuple[str, ...]] = (\"Edit\", \"Write\", \"MultiEdit\")\n- AGENT_APPROVE_REASON: ClassVar[str], starting \"An agent never approves a plan\" (it names TKT-3, TKT-20 and REQ-T08-04)\n- APPROVAL_LINE_REASON: ClassVar[str], starting \"Only the person writes the approval line\" (it names TKT-3 and REQ-T08-04 and points to the tickets-approve skill)\n- __init__(self, logger: Optional[Logger] = None) -> None\n- decide(self, payload: JsonTypes.Object) -> Optional[PreToolUseDecision]:\n  - tool_name \"Bash\", tool_input.command matching APPROVE, and payload `agent_id` or `agent_type` a non-empty string (a subagent): PreToolUseDecision(\"deny\", AGENT_APPROVE_REASON).\n  - tool_name in WRITE_TOOLS and tool_input.file_path matching PLAN_FILE, where the write adds PLAN_APPROVED: Edit, new_string holds it and old_string does not; MultiEdit, any edit does so; Write, content holds it and the file on disk does not exist or lacks it. Then PreToolUseDecision(\"deny\", APPROVAL_LINE_REASON), whatever the session.\n  - Otherwise None. It never raises on a malformed payload: missing keys give None.\n\nPreToolUseDecision is `bootstrap_harness.hooks.models.pre_tool_use_decision.PreToolUseDecision(decision: str, reason: str)` with `.output()`.\n\nWiring:\n- `bootstrap_harness.hooks.commands.guard_git_command.GuardGitCommand.__init__(self, guard: Optional[GitGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. handle() prints `self.approvals.decide(payload)` when it is not None, else GitGuard's decision as before.\n- `bootstrap_harness.hooks.commands.guard_ownership_command.GuardOwnershipCommand.__init__(self, guard: Optional[OwnershipGuard] = None, approvals: Optional[ApprovalGuard] = None, logger: Optional[Logger] = None)`. Inside its existing try, `decision = self.approvals.decide(payload) or self.guard.decide(payload)`.\n\nBoth commands still exit 0 and print the decision JSON on stdout.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Build PlanWriter and plan.py write: the engine writes PLAN.md from the planner's answer",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K09",
      "K10"
    ],
    "files": [
      ".claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py",
      ".claude/scripts/bootstrap_harness/plans/commands/plan_command.py"
    ],
    "brief": "Create `PlanWriter` in `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` and add the `write` sub-command to `PlanCommand` in `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`. The command file `.claude/scripts/tickets/plan.py` is unchanged. The page layout reproduces what the scribe was told to write (`# <ID>: <title>`, the status line, `## Summary`, `## Assumptions`, `## Task graph` and the json block), then `PlanPage.render` adds the view and folds the block. A well-formed answer therefore renders the same PLAN.md as before, and `ticket_refs.py sync` still adds the specifications block after it. Update the `Notes:` of PlanCommand's docstring (usage of `write`) and its DESCRIPTION if needed. Do not change `render`, `check`, `outline` or `task`.\n\nSpecifications: UC-F5-02 steps 5 to 7, postconditions (on failure no PLAN.md is written) and criteria 1, 3 and 9 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-3.\n\nFollow AGENT.md's \"Harness code\" rules (TKT-33). Existing tests must pass unchanged (D47): `tests/harness/plan/`, `tests/harness/check_plan/` and `tests/harness/ticket_tree/fixer_files/`.\n\nInterface (the tests and the code meet on it): Module `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` (import `bootstrap_harness.plans.rendering.plan_writer`).\n\nclass PlanWriter (no base):\n- PLAN_AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n- TITLE: ClassVar[re.Pattern[str]] = re.compile(r\"^# T\\d+\\.\\d{2}: (.+)$\", re.MULTILINE)\n- ASSUMPTIONS: ClassVar[re.Pattern[str]] = re.compile(r\"^## Assumptions\\n(.*?)(?=^## |\\Z)\", re.MULTILINE | re.DOTALL)\n- __init__(self, page: Optional[PlanPage] = None, waves: Optional[AnswerWaves] = None, logger: Optional[Logger] = None) -> None  (PlanPage from `bootstrap_harness.plans.rendering.plan_page`, AnswerWaves from `bootstrap_harness.plans.answers.answer_waves`)\n- text(self, ticket: str, title: str, answer: JsonTypes.Object, ticket_assumptions: List[str]) -> str: graph = self.waves.graph(answer[\"tasks\"]). The page is exactly\n  f\"# {ticket}: {title}\\n\\n**Plan:** 🟡 Awaiting approval\\n\\n## Summary\\n\\n{summary}\\n\\n## Assumptions\\n\\n{bullets}\\n\\n## Task graph\\n\\n```json\\n{json.dumps(graph, indent=2, ensure_ascii=False)}\\n```\\n\"\n  where bullets = \"\\n\".join(f\"- {a}\" for a in ticket_assumptions + answer[\"assumptions\"]), or \"None.\" when both are empty. It returns self.page.render(page). Raises SEPlanError (a cycle, or rendering that would change the graph).\n- write(self, root: Path, ticket: str, answer: JsonTypes.Object) -> List[JsonTypes.Object]: reads `root/docs/tickets/<ticket>/TICKET.md`. The title is TITLE's group 1. The ticket assumptions are the `- ` bullets of the ASSUMPTIONS section without their `- `, an indented continuation line joining its bullet with one space. It writes `root/docs/tickets/<ticket>/PLAN.md` (utf-8) with text(...) and returns the graph (the tasks with their waves). Raises SEPlanError when TICKET.md is missing or has no title, and writes nothing then.\n\nModule `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`, class PlanCommand(HarnessCommand), constructor unchanged `PlanCommand(root: Optional[Path] = None, logger: Optional[Logger] = None)`:\n- COMMANDS: (\"render\", \"check\", \"outline\", \"task\", \"write\")\n- new attributes: answers (PlannerAnswer, `bootstrap_harness.plans.answers.planner_answer`), journal (AnswerJournal, `bootstrap_harness.plans.answers.answer_journal`), writer (PlanWriter on self.page)\n- `write --ticket <ID> [--answer <path to a JSON file>]`: the answer is read from the file, or else from `self.journal.latest(self.root, ticket)`. When it cannot be read (OSError, json.JSONDecodeError, SEPlanError), it prints the problem and returns 1. When `self.answers.problems(answer)` is not empty, it prints each problem on its own line, writes nothing and returns 1. Otherwise it calls `self.writer.write(self.root, ticket, answer)`; an SEPlanError prints and returns 1. On success it prints `json.dumps({\"tasks\": n, \"waves\": m, \"widest\": w})` (from `AnswerWaves.widths`) as its last line and returns 0. A ticket ID that is not `T\\d{1,2}\\.\\d{2}` exits 2 through parser.error, as for the other sub-commands.\n\nSupporting interfaces:\n- PlannerAnswer.problems(answer: JsonTypes.Value) -> List[str], each `<path>: <why>`, for example `tasks[0].brief: ...`.\n- AnswerWaves.graph(tasks) -> List[JsonTypes.Object] and AnswerWaves.widths(graph) -> Tuple[int, int].\n- AnswerJournal.latest(main: Path, ticket: str) -> JsonTypes.Object reads `<CLAUDE_CONFIG_DIR>/projects/<slug>/<session>/subagents/workflows/<run>/journal.jsonl`: the last result of the agent labelled `planner <ID>` or `planner fix <ID>`. It raises SEPlanError when there is none.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "done_when": "`uv run pytest tests/harness/check_plan/pages/test_page_writer.py tests/harness/plan tests/harness/check_plan/test_check_plan.py -n 2` passes, and `uv run pytest tests/conventions -n 2` passes.",
    "interface": "Module `.claude/scripts/bootstrap_harness/plans/rendering/plan_writer.py` (import `bootstrap_harness.plans.rendering.plan_writer`).\n\nclass PlanWriter (no base):\n- PLAN_AWAITING: ClassVar[str] = \"**Plan:** 🟡 Awaiting approval\"\n- TITLE: ClassVar[re.Pattern[str]] = re.compile(r\"^# T\\d+\\.\\d{2}: (.+)$\", re.MULTILINE)\n- ASSUMPTIONS: ClassVar[re.Pattern[str]] = re.compile(r\"^## Assumptions\\n(.*?)(?=^## |\\Z)\", re.MULTILINE | re.DOTALL)\n- __init__(self, page: Optional[PlanPage] = None, waves: Optional[AnswerWaves] = None, logger: Optional[Logger] = None) -> None  (PlanPage from `bootstrap_harness.plans.rendering.plan_page`, AnswerWaves from `bootstrap_harness.plans.answers.answer_waves`)\n- text(self, ticket: str, title: str, answer: JsonTypes.Object, ticket_assumptions: List[str]) -> str: graph = self.waves.graph(answer[\"tasks\"]). The page is exactly\n  f\"# {ticket}: {title}\\n\\n**Plan:** 🟡 Awaiting approval\\n\\n## Summary\\n\\n{summary}\\n\\n## Assumptions\\n\\n{bullets}\\n\\n## Task graph\\n\\n```json\\n{json.dumps(graph, indent=2, ensure_ascii=False)}\\n```\\n\"\n  where bullets = \"\\n\".join(f\"- {a}\" for a in ticket_assumptions + answer[\"assumptions\"]), or \"None.\" when both are empty. It returns self.page.render(page). Raises SEPlanError (a cycle, or rendering that would change the graph).\n- write(self, root: Path, ticket: str, answer: JsonTypes.Object) -> List[JsonTypes.Object]: reads `root/docs/tickets/<ticket>/TICKET.md`. The title is TITLE's group 1. The ticket assumptions are the `- ` bullets of the ASSUMPTIONS section without their `- `, an indented continuation line joining its bullet with one space. It writes `root/docs/tickets/<ticket>/PLAN.md` (utf-8) with text(...) and returns the graph (the tasks with their waves). Raises SEPlanError when TICKET.md is missing or has no title, and writes nothing then.\n\nModule `.claude/scripts/bootstrap_harness/plans/commands/plan_command.py`, class PlanCommand(HarnessCommand), constructor unchanged `PlanCommand(root: Optional[Path] = None, logger: Optional[Logger] = None)`:\n- COMMANDS: (\"render\", \"check\", \"outline\", \"task\", \"write\")\n- new attributes: answers (PlannerAnswer, `bootstrap_harness.plans.answers.planner_answer`), journal (AnswerJournal, `bootstrap_harness.plans.answers.answer_journal`), writer (PlanWriter on self.page)\n- `write --ticket <ID> [--answer <path to a JSON file>]`: the answer is read from the file, or else from `self.journal.latest(self.root, ticket)`. When it cannot be read (OSError, json.JSONDecodeError, SEPlanError), it prints the problem and returns 1. When `self.answers.problems(answer)` is not empty, it prints each problem on its own line, writes nothing and returns 1. Otherwise it calls `self.writer.write(self.root, ticket, answer)`; an SEPlanError prints and returns 1. On success it prints `json.dumps({\"tasks\": n, \"waves\": m, \"widest\": w})` (from `AnswerWaves.widths`) as its last line and returns 0. A ticket ID that is not `T\\d{1,2}\\.\\d{2}` exits 2 through parser.error, as for the other sub-commands.\n\nSupporting interfaces:\n- PlannerAnswer.problems(answer: JsonTypes.Value) -> List[str], each `<path>: <why>`, for example `tasks[0].brief: ...`.\n- AnswerWaves.graph(tasks) -> List[JsonTypes.Object] and AnswerWaves.widths(graph) -> Tuple[int, int].\n- AnswerJournal.latest(main: Path, ticket: str) -> JsonTypes.Object reads `<CLAUDE_CONFIG_DIR>/projects/<slug>/<session>/subagents/workflows/<run>/journal.jsonl`: the last result of the agent labelled `planner <ID>` or `planner fix <ID>`. It raises SEPlanError when there is none.\n\nSEPlanError is from `bootstrap_harness.plans.models.exceptions`. JsonTypes is `bootstrap_harness.models.json_types.JsonTypes`.",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "ticket-plan.js and the planner: the answer's schema refuses an empty field and plan.py write writes PLAN.md",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K05",
      "K11"
    ],
    "files": [
      ".claude/workflows/ticket-plan.js",
      ".claude/agents/planner.md"
    ],
    "brief": "Change `.claude/workflows/ticket-plan.js` so that the engine writes the plan from the planner's structured answer, never an agent. Change `.claude/agents/planner.md` to say so.\n\nIn ticket-plan.js:\n1. Add `const NOT_BLANK = '\\\\S'` (one line, column 0). Make PLAN_SCHEMA refuse an empty field: `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, the items of files and the items of assumptions; `minItems: 1` on tasks and files. Keep `id` and `depends_on` exactly as they are, keep `interface: { type: 'string' }` with no minimum, and keep WORKERS. The block must evaluate with node to PlannerAnswer.SCHEMA.\n2. Remove `computeWaves` and `shapeOf`; the engine computes the waves and folds the interface into the brief (`plan.py write`).\n3. In the Write phase, replace the scribe's `writePlan` with a runner step `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through `runExactly('', ..., { exit: 0, quiet: false }, { label })`. Read tasks, waves and widest from its last output line, which is JSON, and log `<n> tasks in <m> waves, widest wave <w> (at most 8 agents run at once)` as before.\n4. When `plan.py write` refuses the answer (exit 1: its lines are the problems), send it back to the planner once, with those problems, the same summary, assumptions and graph, and PLAN_RULES, as the L-72 fix does, then write again. If it is refused again, return `{ ticket, stopped: 'The planner answer is refused by plan.py write: no PLAN.md written', problems }`.\n5. Keep `checkWritten` (event, sync, timings, check_plan, board when plan passes, refs, view), the row `Plan written: <n> tasks, <m> waves`, the L-72 check_plan fix loop (planner fix, then `plan.py write` again, then `checkWritten(rowOf('fixed', ...))`), the `writeRow` scribe fallback for the Events row (TKT-11) and the result object. The `tasks`, `waves` and `widestWave` fields now come from the write step.\n6. Update the `Write` phase detail to say that plan.py write writes PLAN.md from the planner's answer. The phases stay Ticket, Check, Plan, Write.\n\nIn planner.md, add a short paragraph: `The engine writes `PLAN.md` from your structured answer, never an agent: a field left empty is refused (title, brief, done_when, files, summary), and an empty `interface` is only for a task that creates no module.` Keep the TKT-21 bullet and everything else.\n\nSpecifications: UC-F5-02 steps 5 to 7, error flow 3 and \"AI involvement\" ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)); TKT-3, TKT-7 (LV-P0-04: fixed commands go to the runner).\n\nInterface (the tests and the code meet on it): In `.claude/workflows/ticket-plan.js`:\n- `const NOT_BLANK = '\\\\S'` is one line at column 0, beside `const WORKERS = [...]` and `const TASK_ID_PATTERN = '^K\\\\d{2}$'`.\n- `const PLAN_SCHEMA = {` ... `}` (closed at column 0) refers only to WORKERS, TASK_ID_PATTERN and NOT_BLANK. It is `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, every item of files and every item of assumptions; `minItems: 1` on tasks and files; `id: { type: 'string', pattern: TASK_ID_PATTERN },` and `depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },` unchanged; `interface: { type: 'string' }` with no minimum. It equals PlannerAnswer.SCHEMA of `bootstrap_harness.plans.answers.planner_answer`.\n- The Write phase runs `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through runExactly (a runner step, exit 0 expected). It parses its last output line `{\"tasks\": n, \"waves\": m, \"widest\": w}`, and no agent is asked to `Write docs/tickets/${ID}/PLAN.md`. `function computeWaves(` and `shapeOf` are gone.\n- The phases stay `Ticket`, `Check`, `Plan`, `Write`.\n\nIn `.claude/agents/planner.md`: the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`.",
    "done_when": "`uv run pytest tests/harness/check_plan tests/harness/wiring -n 2` passes (including `test_the_workflow_schema_is_the_engine_schema` and `TestPageWorkflow`), and `node --check .claude/workflows/ticket-plan.js` exits 0 or, if the top-level await and return refuse a plain check, the wiring tests that run node on its functions pass.",
    "interface": "In `.claude/workflows/ticket-plan.js`:\n- `const NOT_BLANK = '\\\\S'` is one line at column 0, beside `const WORKERS = [...]` and `const TASK_ID_PATTERN = '^K\\\\d{2}$'`.\n- `const PLAN_SCHEMA = {` ... `}` (closed at column 0) refers only to WORKERS, TASK_ID_PATTERN and NOT_BLANK. It is `minLength: 1, pattern: NOT_BLANK` on summary, title, brief, done_when, every item of files and every item of assumptions; `minItems: 1` on tasks and files; `id: { type: 'string', pattern: TASK_ID_PATTERN },` and `depends_on: { type: 'array', items: { type: 'string', pattern: TASK_ID_PATTERN } },` unchanged; `interface: { type: 'string' }` with no minimum. It equals PlannerAnswer.SCHEMA of `bootstrap_harness.plans.answers.planner_answer`.\n- The Write phase runs `python3 .claude/scripts/tickets/plan.py write --ticket ${ID}` through runExactly (a runner step, exit 0 expected). It parses its last output line `{\"tasks\": n, \"waves\": m, \"widest\": w}`, and no agent is asked to `Write docs/tickets/${ID}/PLAN.md`. `function computeWaves(` and `shapeOf` are gone.\n- The phases stay `Ticket`, `Check`, `Plan`, `Write`.\n\nIn `.claude/agents/planner.md`: the sentence `The engine writes `PLAN.md` from your structured answer, never an agent` and the words `a field left empty is refused`.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "Document the plan written by the engine and the approval that is never silent",
    "agent": "doc-writer",
    "depends_on": [
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      ".claude/skills/tickets-approve/SKILL.md",
      "docs/harness/rules/tkt-3.md",
      "docs/harness/rules/tkt-20.md",
      ".claude/rules/enforcement.json"
    ],
    "brief": "Update the documents of the two rules this ticket changes, the skill the person calls and the rules' enforcers (TKT-22).\n- `docs/harness/rules/tkt-3.md` (Rule, Why, Check): PLAN.md is written by the engine (`plan.py write`) from the planner's structured answer, whose schema refuses an empty field, and never by an agent. Only the person writes `**Plan:** 🟢 Approved`: the hooks refuse it from an agent (ApprovalGuard).\n- `docs/harness/rules/tkt-20.md`: `tickets-approve` prints one line per ticket and exits 1 naming a missing, failing or being-written plan. It takes the changed plan of a stopped ticket so that the next run resumes with it, and a subagent cannot run it.\n- `.claude/skills/tickets-approve/SKILL.md`: keep the command line `python3 .claude/scripts/tickets/tickets.py approve <refs>` and the hook confirmation. Say that it prints one line per ticket, that exit 1 means a plan was missing or failing (named in its line), and that it takes a stopped ticket's changed plan.\n- `.claude/rules/enforcement.json`: under `TKT-3`, add the script `.claude/scripts/tickets/plan.py` (`write: the plan written from the planner's answer`) and the hooks `.claude/hooks/guard_ownership.py` and `.claude/hooks/guard_git.py` (`an agent's approval is refused`). Under `TKT-20`, update `.claude/scripts/tickets/tickets.py` to `resolve, approve (one line per ticket, exit 1 on a missing or failing plan), next and watch`. Keep the file's shape, kinds and indentation.\n\nKeep the `.claude/rules/tickets.md` index line of each rule as it is, unless its statement no longer holds. Plain British English, no em dash.\n\nSpecifications: UC-F5-02 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-02-plan-a-ticket-as-a-task-graph.md)), UC-F5-03 ([docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md](docs/specs/02-functional/f05-tickets/use-cases/uc-f5-03-approve-a-plan.md)), BR-F5-01 ([docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md](docs/specs/02-functional/f05-tickets/business-rules/br-f5-01-nothing-is-built-before-a-person-approves-the-plan.md)), REQ-T08-04 ([docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md](docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)), REQ-T13-10 ([docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md](docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)), D34 ([docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md](docs/specs/06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md)) and D47 ([docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md](docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).",
    "done_when": "`python3 -c \"import json; json.load(open('.claude/rules/enforcement.json', encoding='utf-8'))\"` exits 0, and `uv run pytest tests/harness/wiring tests/harness/command_skills -n 2` passes.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
