# 🎫 T5.02: Plan

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-02](../../specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md)
- [🔌 I-T06-01](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [📌 REQ-T05-02](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md)
- [📌 REQ-T05-03](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md)
- [📌 REQ-T05-04](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md)
- [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📏 BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [📌 REQ-T05-05](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md)
- [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📝 UC-F5-04 Run a ticket in waves](../../specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T5.02 is planned as 12 tasks in 5 waves. Most of the adapter side already exists: AiToolAdapter.headless_command, model_for_tier, check_available and read_output, and the `claude -p`, `codex exec` and `gemini -p` command lines with their tool limits. The ticket adds the orchestrator's half of the agent run contract. That is a tool-neutral AgentRunRequestBuilder (agent kind to tier per BR-F5-10; read-only kinds get read and search only) and an AgentRunner.run_agent, which checks availability, reports the run's lacks, asks the adapter for the command, runs it in its own process group with the timeout and reads the output back. It raises SEAgentUnavailable, SEAgentTimeout or SEAgentOutputUnreadable, each naming the tool and the fix. Under D37 the models side gets the AgentKind and AgentStatus enums and an AgentResult model. The Cursor adapter now builds `grok -p`, still Proposed under Q9. Wave 1 is five test-writer tasks: the models, the request builder with a tool-neutrality scan of the orchestrator, the runner against a stand-in adapter, the Cursor command, and a headless contract suite in tests/contracts/ai_adapters/headless/. That suite runs real stand-in executables for Claude Code, Codex, Gemini CLI and Cursor on the three systems. Wave 2 is the models and Cursor implementers, wave 3 the builder, wave 4 the runner and its errors. Wave 5 is three doc-writer tasks for the READMEs that are not containers: src/hscaffold/orchestrator, src/hscaffold/adapters/ai/cursor and tests/contracts. No shared file is changed: pyproject.toml, uv.lock and the container READMEs are left alone, and no other ticket is open.

## 🧐 Assumptions

- The roadmap row names I-T06-01, REQ-T06-02, REQ-T05-07 and Q9 but no business rule or use case; BR-F5-10 and UC-F5-04 are linked because REQ-T06-02 cites BR-F5-10 and the run of a ticket in waves is the use case agent runs serve.
- REQ-T05-02 to REQ-T05-05 and I-T05-01 are linked because they state each tool's command line, tier mapping and headless_command.
- Cursor's grok -p command line is Proposed until Q9 is answered and REQ-T05-05 states no arguments; the stand-in follows the contract only.
- The real Claude Code run is Proposed in the roadmap and kept out of default CI; it is not an acceptance criterion.
- REQ-T06-02 criteria 5 and 6 (retry once, orchestrator.agent-timeout-s) are Proposed and the retry belongs to T5.24, so they are not criteria here.
- Tier models are left to the adapters' contract (T5.16 makes them a catalogue); no model is named.
- Specifications are Proposed, so their wording is kept as it stands.
- I did not run check_ticket.py; I had no shell tool. I added an empty tests-evidences/.gitkeep to create the folder.
- Which agent kinds are read-only is not listed by any specification. The planner and the reviewer are taken as read-only: they get only read and search (Read, Grep and Glob in Claude Code, which also list). This matches Gemini's planner template, which has only read, list and search tools. Every other kind gets read, search, edit, write and shell. The reviewer checks this.
- The command line of Cursor's agent is Proposed until Q9 is answered, and REQ-T05-05 states no arguments for it. The adapter builds `grok -p` with the prompt on stdin, as Claude Code does, and writes no model and no tool option. Its lacks stay: structured-output, tiers and tool-limits.
- Whether a tool is signed in cannot be checked before the start: no specification names a way to probe it. A missing executable, or a tool with no headless mode, is refused before the start with SEAgentUnavailable, whose fix says to install the tool and sign in. A tool that starts but fails, for example because it is not signed in, ends as SEAgentOutputUnreadable with its exit code, never as a pass.
- AgentRequest keeps the subset that I-T05-01 pins: task_id, tier, prompt, tools, worktree, timeout_s. The other I-T06-01 fields come with their tickets: agent_kind, files, reasoning, max_turns and the result shape (T5.03, T5.16). The kind is an input of AgentRunRequestBuilder.build, which sets the tier and the tools from it.
- AgentResult is built with the subset this ticket can fill: task_id, status, output, started, ended and lacks. blocked-by, assumptions, handoff, turns and the raw log path come with T5.03, T5.05 and T5.24. The status is read from the structured result's `status` key when it is done, blocked or failed, and is done otherwise.
- The kind-to-tier table of BR-F5-10 is a ClassVar of AgentRunRequestBuilder, as CodexAdapter.AGENT_TIERS already is. The per-provider catalogues that may replace it belong to T5.16.
- The AgentKind and AgentStatus enums and the AgentResult model go in src/hscaffold/models/agent_runs/, as D37 places every Pydantic model. That folder is outside the folders TICKET.md names, but no open ticket holds it. The run's errors (SEAgentRunError and its three subclasses) go beside their user in src/hscaffold/orchestrator/agent_runs/exceptions/, as src/hscaffold/registry/exceptions/ does.
- No retry and no `orchestrator.agent-timeout-s` setting: both are Proposed and the retry belongs to T5.24. The timeout is the request's timeout_s, and on expiry the process group is killed: os.killpg on POSIX, process.kill on Windows. The child's environment is os.environ plus the command's environment; removing the engine's tokens from it (REQ-T08-03) belongs to the credentials tickets.
- The headless contract suite covers the four tools TICKET.md names (Claude Code, Codex, Gemini CLI and Cursor). Antigravity is left out, and the registry-wide checks of tests/contracts/ai_adapters/ are unchanged.
- The stand-in executable is a launcher file written in tmp_path by the fixture: a sh script on POSIX, a .cmd on Windows. It runs the StandInTool class with the current Python. This keeps every .py file under the module-level-code and sys-argv rules.
- README ownership follows the facts file. src/hscaffold/README.md, src/hscaffold/adapters/README.md, src/hscaffold/adapters/ai/README.md, src/hscaffold/models/README.md and tests/README.md are container READMEs that `ticket_tree.py integrate` redraws, so no task owns them. Doc-writer tasks own the non-container READMEs: orchestrator, cursor and tests/contracts.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K07](#k07) | 2 of 2 |
| 3 | [K08](#k08), [K11](#k11) | 2 of 2 |
| 4 | [K09](#k09) | 1 of 1 |
| 5 | [K10](#k10), [K12](#k12) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: AgentKind, AgentStatus and the AgentResult model | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests: the agent run request builder and the orchestrator's tool neutrality | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests: AgentRunner.run_agent and its errors against a stand-in adapter | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K04](#k04) Tests: the headless contract suite with a stand-in executable per tool | 🧪 test-writer | none | [K09](#k09), [K12](#k12) |
| 1 | [K05](#k05) Tests: Cursor's headless command is `grok -p` | 🧪 test-writer | none | [K07](#k07) |
| 2 | [K06](#k06) Models: AgentKind, AgentStatus and AgentResult | 🐍 implementer | [K01](#k01) | [K08](#k08), [K09](#k09) |
| 2 | [K07](#k07) Cursor adapter: run agents through `grok -p` | 🐍 implementer | [K05](#k05) | [K11](#k11), [K09](#k09) |
| 3 | [K08](#k08) Orchestrator: AgentRunRequestBuilder (tier and tool limits per agent kind) | 🐍 implementer | [K02](#k02), [K06](#k06) | [K09](#k09), [K10](#k10) |
| 3 | [K11](#k11) README of the Cursor adapter: agent runs through `grok -p` | 📝 doc-writer | [K07](#k07) | none |
| 4 | [K09](#k09) Orchestrator: AgentRunner.run_agent and the agent run errors | 🐍 implementer | [K03](#k03), [K04](#k04), [K06](#k06), [K07](#k07), [K08](#k08) | [K10](#k10), [K12](#k12) |
| 5 | [K10](#k10) README of src/hscaffold/orchestrator/ with its graph | 📝 doc-writer | [K08](#k08), [K09](#k09) | none |
| 5 | [K12](#k12) README of tests/contracts/: the headless contract suite | 📝 doc-writer | [K04](#k04), [K09](#k09) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: AgentKind, AgentStatus and the AgentResult model"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the agent run request builder and the orchestrator's tool neutrality"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: AgentRunner.run_agent and its errors against a stand-in adapter"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the headless contract suite with a stand-in executable per tool"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: Cursor's headless command is grok -p"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>Models: AgentKind, AgentStatus and AgentResult"]:::implementer
    K07["K07 · 🐍 implementer<br/>Cursor adapter: run agents through grok -p"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Orchestrator: AgentRunRequestBuilder (tier and tool limits per agent kind)"]:::implementer
    K11["K11 · 📝 doc-writer<br/>README of the Cursor adapter: agent runs through grok -p"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Orchestrator: AgentRunner.run_agent and the agent run errors"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K10["K10 · 📝 doc-writer<br/>README of src/hscaffold/orchestrator/ with its graph"]:::doc_writer
    K12["K12 · 📝 doc-writer<br/>README of tests/contracts/: the headless contract suite"]:::doc_writer
  end
  K01 --> K06
  K05 --> K07
  K02 --> K08
  K06 --> K08
  K07 --> K11
  K03 --> K09
  K04 --> K09
  K06 --> K09
  K07 --> K09
  K08 --> K09
  K08 --> K10
  K09 --> K10
  K04 --> K12
  K09 --> K12
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: AgentKind, AgentStatus and the AgentResult model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/models/agent_runs/test_enums.py`
- `tests/models/agent_runs/results/test_result.py`

**Done when:** `uv run ruff check tests/models/agent_runs` and `uv run ruff format --check tests/models/agent_runs/test_enums.py tests/models/agent_runs/results/test_result.py` pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/models/agent_runs -n 2` fails only because AgentKind, AgentStatus and hscaffold.models.agent_runs.results do not exist yet.

**Brief:**

Write the tests, first, of the models that the agent run of T5.02 returns. They go in the models layer under D37, which allows Pydantic models only, no logging and no @classmethod.

Specifications applied:
- BR-F5-10, the agent kinds and their tiers: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- I-T06-01, AgentResult and its status `done`, `blocked`, `failed`: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- REQ-T05-07, the lacks reported with a run: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md

What to do:
1. Extend tests/models/agent_runs/test_enums.py, which has one TestEnums class, to cover AgentKind and AgentStatus as the interface pins them: the values, the exact members in order, kebab-case values, one member per value, a member built from its value, a member equal to its value string, and an unknown value refused. Add both enums to the existing parametrised tests and keep the AgentTier and AgentTool tests.
2. Create tests/models/agent_runs/results/test_result.py with one TestAgentResult class and the six model tests of AGENT.md: test_defaults (lacks is []), test_full_valid_construction, test_none_becomes_the_default (lacks=None gives []), test_rejects_bad_values (parametrised: an empty or non-string task_id, an unknown status, a bad output, a naive datetime, a bool or a number for started or ended, a lacks that is not a list of lacks, and ended before started, each with its own SE exception of the interface), test_rejects_unknown_keys, and test_round_trip (model_dump(mode="json") then model_validate gives an equal model). Build an AgentOutput and a Lack from their real models.

The rules are AGENT.md's Tests section: no __init__.py, tests named as sentences, pytest.raises with the specific exception, no unittest.mock. Run `uv run ruff format` on the two files only.

Interface (the tests and the code meet on it): Module hscaffold.models.agent_runs.enums (src/hscaffold/models/agent_runs/enums.py). Its enums are @unique StrEnums, sorted by class name in the file: AgentKind, AgentStatus, AgentTier, AgentTool.
- AgentKind(StrEnum), members in this order: PLANNER = "planner", REVIEWER = "reviewer", EFFICIENCY_ANALYST = "efficiency-analyst", IMPLEMENTER = "implementer", TEST_WRITER = "test-writer", FRONTEND_IMPLEMENTER = "frontend-implementer", INTEGRATOR = "integrator", TICKET_WRITER = "ticket-writer", EXPLAINER = "explainer", DOC_WRITER = "doc-writer", SCRIBE = "scribe", VERIFIER = "verifier", RUNNER = "runner".
- AgentStatus(StrEnum), members in this order: DONE = "done", BLOCKED = "blocked", FAILED = "failed".
- AgentTier (STRONG = "strong", MID = "mid", LIGHT = "light") and AgentTool (READ = "read", SEARCH = "search", EDIT = "edit", WRITE = "write", SHELL = "shell") are unchanged.

Module hscaffold.models.agent_runs.results.result (src/hscaffold/models/agent_runs/results/result.py), with an empty results/__init__.py:
class AgentResult(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Each field has Field(description=...) and its own @field_validator(mode="before") named validate_&lt;field>.
- task_id: str, required. A non-empty string, stripped. Otherwise SEAgentResultInvalidTaskId.
- status: AgentStatus, required. An AgentStatus or its string value. Otherwise SEAgentResultInvalidStatus.
- output: AgentOutput (hscaffold.models.agent_runs.outputs.output.AgentOutput), required. An AgentOutput, or a dict validated with AgentOutput.model_validate. Any other value, or a dict AgentOutput refuses, raises SEAgentResultInvalidOutput.
- started: datetime, required. A timezone-aware datetime, or an ISO 8601 string with an offset. A naive datetime, a string without an offset, a bool, a number or any other value raises SEAgentResultInvalidStarted.
- ended: datetime, required. Same rule as started, raising SEAgentResultInvalidEnded.
- lacks: List[Lack] (hscaffold.models.ai_adapters.lacks.lack.Lack), default an empty list, None becomes []. A list whose items are each a Lack or a dict validated as one. Otherwise SEAgentResultInvalidLacks.
- @model_validator(mode="after") validate_times: ended earlier than started raises SEAgentResultEndedBeforeStarted.

Exceptions, in package hscaffold.models.agent_runs.results.exceptions. They are defined in results/exceptions/agent_result_exceptions.py and re-exported by results/exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:
- SEInvalidAgentResultException(SEInvalidModelException), with SEInvalidModelException from hscaffold.exceptions
- SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, each subclassing SEInvalidAgentResultException and built with (cause: str, action: str) like the other model exceptions, for example ("Invalid task_id: ''.", "Must be a non-empty string.").

### <a id="k02"></a>K02: Tests: the agent run request builder and the orchestrator's tool neutrality

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/orchestrator/agent_runs/test_agent_run_request.py`
- `tests/orchestrator/test_tool_neutrality.py`

**Done when:** `uv run ruff check tests/orchestrator` and `uv run ruff format --check tests/orchestrator/agent_runs/test_agent_run_request.py tests/orchestrator/test_tool_neutrality.py` pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/orchestrator/agent_runs/test_agent_run_request.py -n 2` fails only because hscaffold.orchestrator.agent_runs.agent_run_request and AgentKind do not exist yet.

**Brief:**

Write the tests, first, of the class that turns a task of a plan into an AgentRequest. It gives the agent kind its tier and the task its tool limits, and it never names an AI coding tool.

Specifications applied:
- REQ-T06-02, criteria 1 to 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- BR-F5-10, the tier of each agent kind: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- I-T06-01, AgentRequest: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
- Repository layout: docs/specs/03-technical/repository-layout.md

What to do:
1. Create tests/orchestrator/agent_runs/test_agent_run_request.py with one TestAgentRunRequestBuilder class. It covers:
   - tier_for for every AgentKind, parametrised over the BR-F5-10 table: planner, reviewer and efficiency-analyst get strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer get mid; doc-writer, scribe, verifier and runner get light. A test checks that every AgentKind member has a tier.
   - tools_for: the read-only kinds (planner, reviewer) get exactly [read, search], with no edit, write or shell; every other kind gets [read, search, edit, write, shell]; each call returns a new list.
   - build: it returns an AgentRequest with the task id, the kind's tier and tools, the prompt, the worktree and timeout_s. An implementer request is mid and editing, a planner request is strong and read-only.
   - build lets the model's own errors through: an empty prompt raises SEAgentRequestInvalidPrompt, timeout_s 0 raises SEAgentRequestInvalidTimeout, an empty task id raises SEAgentRequestInvalidTaskId (from hscaffold.models.agent_runs.requests.exceptions).
2. Create tests/orchestrator/test_tool_neutrality.py with one TestToolNeutrality class. It reads every .py file under src/hscaffold/orchestrator/, found from the repository root through Path(__file__), and asserts that none contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, and that none imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool. This is acceptance criterion 1: no orchestrator code names a tool. A failure names the file and the word.

The rules are AGENT.md's Tests section: no __init__.py and no unittest.mock. Run `uv run ruff format` on these files only.

Interface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs (src/hscaffold/orchestrator/agent_runs/__init__.py, empty).
Module hscaffold.orchestrator.agent_runs.agent_run_request (src/hscaffold/orchestrator/agent_runs/agent_run_request.py):
class AgentRunRequestBuilder, with no base class:
- KIND_TIERS: ClassVar[Dict[AgentKind, AgentTier]]: PLANNER, REVIEWER and EFFICIENCY_ANALYST map to AgentTier.STRONG; IMPLEMENTER, TEST_WRITER, FRONTEND_IMPLEMENTER, INTEGRATOR, TICKET_WRITER and EXPLAINER to AgentTier.MID; DOC_WRITER, SCRIBE, VERIFIER and RUNNER to AgentTier.LIGHT.
- READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})
- READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)
- EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL)
- def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__)
- def tier_for(self, kind: AgentKind) -> AgentTier: returns KIND_TIERS[kind].
- def tools_for(self, kind: AgentKind) -> List[AgentTool]: returns a new list, READ_ONLY_TOOLS for a kind of READ_ONLY_KINDS and EDITING_TOOLS otherwise, in that order.
- def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest: returns AgentRequest(task_id=task_id, tier=self.tier_for(kind), prompt=prompt, tools=self.tools_for(kind), worktree=worktree, timeout_s=timeout_s). It does not catch the model's errors, so SEAgentRequestInvalidTaskId, SEAgentRequestInvalidPrompt, SEAgentRequestInvalidWorktree and SEAgentRequestInvalidTimeout (hscaffold.models.agent_runs.requests.exceptions) propagate unchanged.

Imports used: AgentKind, AgentTier and AgentTool from hscaffold.models.agent_runs.enums, where AgentKind has the members PLANNER "planner", REVIEWER "reviewer", EFFICIENCY_ANALYST "efficiency-analyst", IMPLEMENTER "implementer", TEST_WRITER "test-writer", FRONTEND_IMPLEMENTER "frontend-implementer", INTEGRATOR "integrator", TICKET_WRITER "ticket-writer", EXPLAINER "explainer", DOC_WRITER "doc-writer", SCRIBE "scribe", VERIFIER "verifier", RUNNER "runner". AgentRequest from hscaffold.models.agent_runs.requests.request, with fields task_id, tier, prompt, tools, worktree, timeout_s.

Tool neutrality: no Python file under src/hscaffold/orchestrator/ contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, in code, docstrings or comments. None imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool.

### <a id="k03"></a>K03: Tests: AgentRunner.run_agent and its errors against a stand-in adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/orchestrator/agent_runs/conftest.py`
- `tests/orchestrator/agent_runs/stand_in_ai_tool.py`
- `tests/orchestrator/agent_runs/stand_in_output.py`
- `tests/orchestrator/agent_runs/test_agent_run.py`
- `tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py`

**Done when:** `uv run ruff check tests/orchestrator/agent_runs` and `uv run ruff format --check` on the five files pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/orchestrator/agent_runs -n 2` fails only because hscaffold.orchestrator.agent_runs.agent_run, its exceptions and the new models do not exist yet.

**Brief:**

Write the tests, first, of the orchestrator's agent run: run_agent(request) starts one agent through the adapter's headless command, in its own process group, with the request's timeout, and reads the answer back. The tests use a stand-in adapter, never a real AI tool.

Specifications applied:
- REQ-T06-02, criteria 1 and 4: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- I-T06-01, run_agent and its errors SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- I-T05-01, check_available, headless_command and read_output: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T05-07, lacks reported at the start of a run: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
- Platforms (Windows, macOS, Linux): docs/specs/05-non-functional/platforms.md

What to do:
1. tests/orchestrator/agent_runs/stand_in_ai_tool.py: one class StandInAiToolAdapter(AiToolAdapter[StandInOutputReader]) with a non-tool ID ("stand-in") and DISPLAY_NAME ("Stand-in Tool"). Its executable defaults to sys.executable. Its _headless_command returns [executable, "-c", &lt;a script given to its constructor>] through self._headless, with the prompt on stdin. Its constructor parameters set the CAPABILITIES (with or without HEADLESS), the LACKS (one per run capability: tiers, tool-limits, structured-output, plus one that is not a run capability, such as hooks) and the TIER_MODELS (one tier missing, for SEAdapterTierUnknown). See src/hscaffold/adapters/ai/ai_tool.py and tests/adapters/ai/stub_ai_tool.py for how a test adapter is built.
2. tests/orchestrator/agent_runs/stand_in_output.py: one class StandInOutputReader(AgentOutputReader[str]) that reads plain text and parses it as JSON when it can (src/hscaffold/adapters/ai/agent_output.py).
3. tests/orchestrator/agent_runs/conftest.py: the fixtures, such as a request built in tmp_path and the scripts: answer {"status": "done"}, answer {"status": "blocked"}, plain text, exit 1, print nothing, sleep longer than timeout_s=1.
4. tests/orchestrator/agent_runs/test_agent_run.py, one TestAgentRunner class. It covers:
   - a run returns an AgentResult with the task id, the output text, status done, and started &lt;= ended, both UTC-aware;
   - {"status": "blocked"} gives AgentStatus.BLOCKED, and a result without a status gives DONE;
   - the lacks of the run capabilities, and only those, are in result.lacks and logged at WARNING;
   - a missing executable raises SEAgentUnavailable whose str names the tool and "sign in", logged at ERROR, with no process started;
   - an adapter without HEADLESS raises SEAgentUnavailable;
   - an unknown tier raises SEAgentUnavailable;
   - a non-zero exit or an empty output raises SEAgentOutputUnreadable;
   - a run past timeout_s raises SEAgentTimeout well before the script's sleep would end;
   - the prompt and the standard output never appear in caplog.
5. tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py, one TestAgentRunErrors class: the hierarchy (each error is an SEAgentRunError and an SEError), task_id and tool stripped and kept, and str(error) holding the cause and the action.

Conventions apply to tests/ too: one class per file, nothing at module level but imports and classes, no sys.argv, typing from typing, encoding="utf-8". No unittest.mock. Run `uv run ruff format` on these files only.

Interface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:
- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.
- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.
- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.
- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.

Module hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):
class AgentRunner, with no base class:
- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})
- STATUS_KEY: ClassVar[str] = "status"
- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).
- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:
  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause "The &lt;DISPLAY_NAME> executable &lt;executable> was not found." and the action "Install &lt;DISPLAY_NAME> and sign in.". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.
  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.
  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.
  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding="utf-8", in a new process group (start_new_session=True when sys.platform != "win32", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.
  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.
  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.
  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=&lt;datetime.now(timezone.utc) before the start>, ended=&lt;datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.
  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.

Models used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE "done", BLOCKED "blocked", FAILED "failed"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.

Collaborators the contract suite uses as they are:
- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.
- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [&lt;resolved grok executable>, "-p"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.

### <a id="k04"></a>K04: Tests: the headless contract suite with a stand-in executable per tool

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/contracts/ai_adapters/headless/conftest.py`
- `tests/contracts/ai_adapters/headless/stand_in_tool.py`
- `tests/contracts/ai_adapters/headless/test_headless_contract.py`
- `tests/contracts/ai_adapters/headless/test_headless_unavailable.py`

**Done when:** `uv run ruff check tests/contracts/ai_adapters/headless` and `uv run ruff format --check` on the four files pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/contracts/ai_adapters/headless -n 2` fails only because the orchestrator's agent_runs package, the new models and Cursor's `-p` do not exist yet.

**Brief:**

Write, first, the contract suite of acceptance criteria 3 to 7 of T5.02. Each of Claude Code, Codex, Gemini CLI and Cursor is run end to end through AgentRunner.run_agent against a stand-in executable. The stand-in records its arguments and prints a canned answer in that tool's own output format. The suite passes on Windows, macOS and Linux.

Specifications applied:
- REQ-T06-02, Tests section and criteria 1 to 4: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- I-T05-01, Tests section: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T05-02 Claude Code: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md
- REQ-T05-03 Codex: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md
- REQ-T05-04 Gemini CLI: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md
- REQ-T05-05 Cursor: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md, with Q9 docs/specs/07-questions/q9-cursor-headless-runs.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
- Platforms, NFR-PLAT-01 and NFR-PLAT-09: docs/specs/05-non-functional/platforms.md

What to do:
1. stand_in_tool.py: one class StandInTool with a public method main(arguments: List[str]) -> None. It appends the arguments and the stdin text, as JSON, to the file named by an environment variable the fixture sets. It then prints the canned answer its mode asks for: answer in the tool's format, malformed, or nothing. Read each tool's reader to craft the canned answers: src/hscaffold/adapters/ai/claude_code/outputs/output.py, codex/outputs/output.py, gemini/outputs/output.py (the JSON envelope of src/hscaffold/adapters/ai/json_envelope.py) and cursor/outputs/output.py. Nothing sits at module level (module-level-code rule), and no .py file reads sys.argv (sys-argv rule). The launcher text, which is not a .py file, passes the arguments: for example `"<sys.executable>" -c "import sys; from tests.contracts.ai_adapters.headless.stand_in_tool import StandInTool; StandInTool().main(sys.argv[1:])"`.
2. conftest.py: a fixture that writes, in tmp_path, a launcher named after the tool's executable (claude, codex, gemini, grok). On POSIX it is a `#!/bin/sh` script made executable; on Windows it is a `<name>.cmd`. The fixture sets PYTHONPATH to the repository root and the record and mode variables with monkeypatch, and returns the executable path given to the adapter's constructor (executable=...). Parametrise over the four tools with an explicit table of cases: adapter class, executable, expected first arguments, whether the model is written, read-only limit, editing limit. Do NOT name a fixture adapter_class: the parent conftest's pytest_generate_tests parametrises that name over the registry.
3. test_headless_contract.py, one TestHeadlessContract class, parametrised by tool, built through AgentRunRequestBuilder and run with AgentRunner(adapter).run_agent. It checks:
   - the command line: claude starts with `-p`, codex with `exec`, gemini with `-p` and the prompt, grok with `-p`;
   - the model of each tier: a planner request (strong) and an implementer request (mid) carry adapter.model_for_tier of their tier after `--model` for Claude Code, Codex and Gemini CLI. Cursor writes no model and reports the tiers lack;
   - the tool limits of a read-only kind: Claude Code `--allowedTools Read,Grep,Glob` with no Edit, Write or Bash; Codex `--sandbox read-only`; Gemini `--allowed-tools` holding only the read, list and search tools. An editing kind gets the writing tools or `workspace-write`;
   - the output read back: result.output.text equals the canned answer and result.status is done;
   - result.lacks holds each adapter's run lacks: Codex and Cursor tool-limits, Cursor tiers;
   - a malformed answer raises SEAgentOutputUnreadable.
4. test_headless_unavailable.py, one TestHeadlessUnavailable class, parametrised over the four tools. A missing executable (a path under tmp_path that does not exist) makes run_agent raise SEAgentUnavailable whose str names the tool's display name (Claude Code, Codex, Gemini CLI, Cursor) and the fix ("Install ... and sign in."), with no crash and no record file written. For Cursor without its agent, CursorAdapter(executable=&lt;missing>).files(&lt;HarnessConfig>, AiToolScope.PROJECT) still lists its 15 files, so its configuration stays full. Build HarnessConfig as tests/contracts/ai_adapters/conftest.py does.

No unittest.mock. Run `uv run ruff format` on these files only.

Interface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:
- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.
- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.
- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.
- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.

Module hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):
class AgentRunner, with no base class:
- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})
- STATUS_KEY: ClassVar[str] = "status"
- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).
- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:
  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause "The &lt;DISPLAY_NAME> executable &lt;executable> was not found." and the action "Install &lt;DISPLAY_NAME> and sign in.". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.
  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.
  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.
  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding="utf-8", in a new process group (start_new_session=True when sys.platform != "win32", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.
  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.
  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.
  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=&lt;datetime.now(timezone.utc) before the start>, ended=&lt;datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.
  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.

Models used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE "done", BLOCKED "blocked", FAILED "failed"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.

Collaborators the contract suite uses as they are:
- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.
- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [&lt;resolved grok executable>, "-p"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.

### <a id="k05"></a>K05: Tests: Cursor's headless command is `grok -p`

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/adapters/ai/cursor/cursor/test_cursor_headless.py`

**Done when:** `uv run ruff check tests/adapters/ai/cursor/cursor/test_cursor_headless.py` and `uv run ruff format --check` on it pass, and `uv run pytest tests/adapters/ai/cursor/cursor/test_cursor_headless.py -n 2` fails only on the new `-p` assertion until CursorAdapter is changed.

**Brief:**

Update the Cursor adapter's headless tests, first, for the command line T5.02 gives Cursor (Grok Build): `grok -p`, with the prompt on its standard input. This is Proposed until Q9 is answered. The test that pins "the executable alone" must now pin `-p`.

Specifications applied:
- REQ-T05-05 Cursor, criteria 3 and 4: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md
- Q9, where `grok -p` runs headless: docs/specs/07-questions/q9-cursor-headless-runs.md
- I-T05-01, headless_command: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T05-07, the lacks kept: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-10, a tool that cannot choose a model: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md

What to do, in tests/adapters/ai/cursor/cursor/test_cursor_headless.py (one TestCursorAdapterHeadless class):
- Replace test_the_command_is_the_executable_alone_with_the_prompt_on_stdin with a test, parametrised as now over every tier and over read-only and editing tools, that asserts: command.arguments == [shutil.which(stand_in_executable), "-p"], environment {}, working_folder == request.worktree, stdin_text == request.prompt, "default" (the tier model) not in the arguments, and no tool option written.
- Keep the other tests: the missing executable is reported and raises nothing from check_available; headless_command raises SEAdapterHeadlessUnavailable naming Cursor and logging at ERROR; the 15 files are still listed; the prompt is never logged.
- Add a test that CursorAdapter().lacks() still lists structured-output, tiers and tool-limits.
The fixtures stand_in_executable, missing_executable, agent_request and harness_config are in tests/adapters/ai/conftest.py. Run `uv run ruff format` on this file only.

Interface (the tests and the code meet on it): Module hscaffold.adapters.ai.cursor.cursor, class CursorAdapter(AiToolAdapter[CursorOutputReader]):
- New: PROMPT_OPTION: ClassVar[str] = "-p", documented under Attributes.
- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand returns self._headless([executable, self.PROMPT_OPTION], request, request.prompt), that is HeadlessCommand(arguments=[executable, "-p"], environment={}, working_folder=request.worktree, stdin_text=request.prompt). The model ("default") and the tools are not written. A Notes bullet says the command line is Proposed until Q9 is answered.
- Unchanged: ID "cursor", DISPLAY_NAME "Cursor", EXECUTABLE "grok", CAPABILITIES (HEADLESS included), TIER_MODELS (every tier "default"), LACKS (structured-output, tiers, tool-limits), _version returning None so check_available() gives ToolAvailability(installed=True, version=None, headless=True) for an installed executable and installed=False for a missing one. The public headless_command(request) of AiToolAdapter raises SEAdapterHeadlessUnavailable(adapter_id "cursor", cause naming "Cursor", action "Install Cursor and sign in.") when the executable is missing. files(config, AiToolScope.PROJECT) lists the same 15 files whether or not the executable is installed.

### <a id="k06"></a>K06: Models: AgentKind, AgentStatus and AgentResult

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/models/agent_runs/enums.py`
- `src/hscaffold/models/agent_runs/results/__init__.py`
- `src/hscaffold/models/agent_runs/results/result.py`
- `src/hscaffold/models/agent_runs/results/exceptions/__init__.py`
- `src/hscaffold/models/agent_runs/results/exceptions/agent_result_exceptions.py`

**Done when:** `uv run pytest tests/models/agent_runs -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/agent_runs` and `uv run mypy src` pass.

**Brief:**

Implement the models that the orchestrator's agent run builds and returns, in the models layer (D37). Pydantic only. The layer imports only hscaffold.models and hscaffold.exceptions, never logs, and has no @classmethod. K01's tests in tests/models/agent_runs/ are written against the interface below; make them pass without changing them.

Specifications applied:
- BR-F5-10, the agent kinds: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- I-T06-01, AgentResult and its status: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- REQ-T05-07, the lacks of a run: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md

What to do:
- In src/hscaffold/models/agent_runs/enums.py, add AgentKind and AgentStatus. Keep the enums sorted by class name (enum-order): AgentKind, AgentStatus, AgentTier, AgentTool. Each enum gets @unique and an Attributes: docstring listing its members.
- Create the results/ entity folder: results/__init__.py (empty) and results/result.py with AgentResult, following src/hscaffold/models/agent_runs/outputs/output.py and requests/request.py. Each field gets a description and its own validator raising its own exception, with messages written as AGENT.md's Messages section says (`Invalid <field>: {value!r}.` then `Must be ...`).
- Create results/exceptions/agent_result_exceptions.py, base first then sorted, and results/exceptions/__init__.py re-exporting them in a sorted __all__, as requests/exceptions/ does.
Run `uv run ruff format` on the edited files only.

Interface (the tests and the code meet on it): Module hscaffold.models.agent_runs.enums (src/hscaffold/models/agent_runs/enums.py). Its enums are @unique StrEnums, sorted by class name in the file: AgentKind, AgentStatus, AgentTier, AgentTool.
- AgentKind(StrEnum), members in this order: PLANNER = "planner", REVIEWER = "reviewer", EFFICIENCY_ANALYST = "efficiency-analyst", IMPLEMENTER = "implementer", TEST_WRITER = "test-writer", FRONTEND_IMPLEMENTER = "frontend-implementer", INTEGRATOR = "integrator", TICKET_WRITER = "ticket-writer", EXPLAINER = "explainer", DOC_WRITER = "doc-writer", SCRIBE = "scribe", VERIFIER = "verifier", RUNNER = "runner".
- AgentStatus(StrEnum), members in this order: DONE = "done", BLOCKED = "blocked", FAILED = "failed".
- AgentTier (STRONG = "strong", MID = "mid", LIGHT = "light") and AgentTool (READ = "read", SEARCH = "search", EDIT = "edit", WRITE = "write", SHELL = "shell") are unchanged.

Module hscaffold.models.agent_runs.results.result (src/hscaffold/models/agent_runs/results/result.py), with an empty results/__init__.py:
class AgentResult(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). Each field has Field(description=...) and its own @field_validator(mode="before") named validate_&lt;field>.
- task_id: str, required. A non-empty string, stripped. Otherwise SEAgentResultInvalidTaskId.
- status: AgentStatus, required. An AgentStatus or its string value. Otherwise SEAgentResultInvalidStatus.
- output: AgentOutput (hscaffold.models.agent_runs.outputs.output.AgentOutput), required. An AgentOutput, or a dict validated with AgentOutput.model_validate. Any other value, or a dict AgentOutput refuses, raises SEAgentResultInvalidOutput.
- started: datetime, required. A timezone-aware datetime, or an ISO 8601 string with an offset. A naive datetime, a string without an offset, a bool, a number or any other value raises SEAgentResultInvalidStarted.
- ended: datetime, required. Same rule as started, raising SEAgentResultInvalidEnded.
- lacks: List[Lack] (hscaffold.models.ai_adapters.lacks.lack.Lack), default an empty list, None becomes []. A list whose items are each a Lack or a dict validated as one. Otherwise SEAgentResultInvalidLacks.
- @model_validator(mode="after") validate_times: ended earlier than started raises SEAgentResultEndedBeforeStarted.

Exceptions, in package hscaffold.models.agent_runs.results.exceptions. They are defined in results/exceptions/agent_result_exceptions.py and re-exported by results/exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:
- SEInvalidAgentResultException(SEInvalidModelException), with SEInvalidModelException from hscaffold.exceptions
- SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, each subclassing SEInvalidAgentResultException and built with (cause: str, action: str) like the other model exceptions, for example ("Invalid task_id: ''.", "Must be a non-empty string.").

### <a id="k07"></a>K07: Cursor adapter: run agents through `grok -p`

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K11](#k11), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/cursor/cursor.py`

**Done when:** `uv run pytest tests/adapters/ai/cursor tests/contracts/ai_adapters/test_ai_adapter_contract.py -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/adapters/ai/cursor` and `uv run mypy src` pass.

**Brief:**

Make the Cursor (Grok Build) adapter build its command-line agent's headless command, `grok -p` with the prompt on stdin, so the orchestrator can run agents through it when it is installed. Its configuration stays full either way, and its lacks are kept. The command line is Proposed until Q9 is answered: say so in a Notes bullet of the class docstring and of _headless_command. K05's tests in tests/adapters/ai/cursor/cursor/test_cursor_headless.py are written against the interface below; make them pass without changing them.

Specifications applied:
- REQ-T05-05 Cursor: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md
- Q9: docs/specs/07-questions/q9-cursor-headless-runs.md
- I-T05-01, headless_command: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md

What to do, in src/hscaffold/adapters/ai/cursor/cursor.py only:
- add PROMPT_OPTION, listed under Attributes;
- change _headless_command and its docstring and debug log; it never logs the prompt;
- change nothing else.
The adapter imports only the engine's interfaces, never another adapter. Run `uv run ruff format` on this file only.

Interface (the tests and the code meet on it): Module hscaffold.adapters.ai.cursor.cursor, class CursorAdapter(AiToolAdapter[CursorOutputReader]):
- New: PROMPT_OPTION: ClassVar[str] = "-p", documented under Attributes.
- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand returns self._headless([executable, self.PROMPT_OPTION], request, request.prompt), that is HeadlessCommand(arguments=[executable, "-p"], environment={}, working_folder=request.worktree, stdin_text=request.prompt). The model ("default") and the tools are not written. A Notes bullet says the command line is Proposed until Q9 is answered.
- Unchanged: ID "cursor", DISPLAY_NAME "Cursor", EXECUTABLE "grok", CAPABILITIES (HEADLESS included), TIER_MODELS (every tier "default"), LACKS (structured-output, tiers, tool-limits), _version returning None so check_available() gives ToolAvailability(installed=True, version=None, headless=True) for an installed executable and installed=False for a missing one. The public headless_command(request) of AiToolAdapter raises SEAdapterHeadlessUnavailable(adapter_id "cursor", cause naming "Cursor", action "Install Cursor and sign in.") when the executable is missing. files(config, AiToolScope.PROJECT) lists the same 15 files whether or not the executable is installed.

### <a id="k08"></a>K08: Orchestrator: AgentRunRequestBuilder (tier and tool limits per agent kind)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K06](#k06) | [K09](#k09), [K10](#k10) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/orchestrator/agent_runs/__init__.py`
- `src/hscaffold/orchestrator/agent_runs/agent_run_request.py`

**Done when:** `uv run pytest tests/orchestrator/agent_runs/test_agent_run_request.py tests/orchestrator/test_tool_neutrality.py -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/orchestrator` and `uv run mypy src` pass.

**Brief:**

Create the orchestrator's agent_runs package and the class that turns a task into an AgentRequest. It maps the agent kind to its tier under BR-F5-10 and gives a read-only kind only the read and search tools. It never names an AI coding tool: no tool name in code, docstrings or comments, and no import of a concrete adapter. K02's tests (tests/orchestrator/agent_runs/test_agent_run_request.py and tests/orchestrator/test_tool_neutrality.py) are written against the interface below; make them pass without changing them.

Specifications applied:
- REQ-T06-02, criteria 1 to 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- I-T06-01, AgentRequest: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
- Repository layout, orchestrator/: docs/specs/03-technical/repository-layout.md

Rules (AGENT.md):
- One class per file. Every file under orchestrator/agent_runs/ starts with `agent_run` (entity-folders).
- Constants are ClassVar in UPPER_CASE, documented under Attributes.
- Google docstrings, the banners, a logger stored as self.logger.
- tier_for and tools_for log their decision at DEBUG; build logs at INFO the task id, the kind and the tier, never the prompt.
Run `uv run ruff format` on the edited files only.

Interface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs (src/hscaffold/orchestrator/agent_runs/__init__.py, empty).
Module hscaffold.orchestrator.agent_runs.agent_run_request (src/hscaffold/orchestrator/agent_runs/agent_run_request.py):
class AgentRunRequestBuilder, with no base class:
- KIND_TIERS: ClassVar[Dict[AgentKind, AgentTier]]: PLANNER, REVIEWER and EFFICIENCY_ANALYST map to AgentTier.STRONG; IMPLEMENTER, TEST_WRITER, FRONTEND_IMPLEMENTER, INTEGRATOR, TICKET_WRITER and EXPLAINER to AgentTier.MID; DOC_WRITER, SCRIBE, VERIFIER and RUNNER to AgentTier.LIGHT.
- READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})
- READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)
- EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL)
- def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__)
- def tier_for(self, kind: AgentKind) -> AgentTier: returns KIND_TIERS[kind].
- def tools_for(self, kind: AgentKind) -> List[AgentTool]: returns a new list, READ_ONLY_TOOLS for a kind of READ_ONLY_KINDS and EDITING_TOOLS otherwise, in that order.
- def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest: returns AgentRequest(task_id=task_id, tier=self.tier_for(kind), prompt=prompt, tools=self.tools_for(kind), worktree=worktree, timeout_s=timeout_s). It does not catch the model's errors, so SEAgentRequestInvalidTaskId, SEAgentRequestInvalidPrompt, SEAgentRequestInvalidWorktree and SEAgentRequestInvalidTimeout (hscaffold.models.agent_runs.requests.exceptions) propagate unchanged.

Imports used: AgentKind, AgentTier and AgentTool from hscaffold.models.agent_runs.enums, where AgentKind has the members PLANNER "planner", REVIEWER "reviewer", EFFICIENCY_ANALYST "efficiency-analyst", IMPLEMENTER "implementer", TEST_WRITER "test-writer", FRONTEND_IMPLEMENTER "frontend-implementer", INTEGRATOR "integrator", TICKET_WRITER "ticket-writer", EXPLAINER "explainer", DOC_WRITER "doc-writer", SCRIBE "scribe", VERIFIER "verifier", RUNNER "runner". AgentRequest from hscaffold.models.agent_runs.requests.request, with fields task_id, tier, prompt, tools, worktree, timeout_s.

Tool neutrality: no Python file under src/hscaffold/orchestrator/ contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, in code, docstrings or comments. None imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool.

### <a id="k11"></a>K11: README of the Cursor adapter: agent runs through `grok -p`

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K07](#k07) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/adapters/ai/cursor/README.md`
- `src/hscaffold/adapters/ai/cursor/.graphify/graph.svg`
- `src/hscaffold/adapters/ai/cursor/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai/cursor` prints nothing.

**Brief:**

Update src/hscaffold/adapters/ai/cursor/README.md for T5.02. The adapter now builds its command-line agent's headless command, `grok -p` with the prompt on stdin and no model or tool option, Proposed until Q9 is answered. The orchestrator runs agents through it when the `grok` executable is installed. When it is not, a run naming Cursor refuses to start and says why, while every file of the tool stays configured. The lacks (structured-output, tiers, tool-limits) are still reported. Keep the shape of the `readme` skill (.claude/skills/readme/, TKT-29) and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapters/ai/cursor`.

Specifications to link:
- REQ-T05-05: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md
- Q9: docs/specs/07-questions/q9-cursor-headless-runs.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
Write in plain British English, with no em dash. Do not touch src/hscaffold/adapters/ai/README.md, src/hscaffold/adapters/README.md or src/hscaffold/README.md: they are container READMEs that integrate redraws.

### <a id="k09"></a>K09: Orchestrator: AgentRunner.run_agent and the agent run errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K03](#k03), [K04](#k04), [K06](#k06), [K07](#k07), [K08](#k08) | [K10](#k10), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/orchestrator/agent_runs/agent_run.py`
- `src/hscaffold/orchestrator/agent_runs/exceptions/__init__.py`
- `src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py`

**Done when:** `uv run pytest tests/orchestrator tests/contracts/ai_adapters tests/adapters/ai -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/orchestrator` and `uv run mypy src` pass.

**Brief:**

Implement the orchestrator's run_agent of the agent run contract, through the adapter of whatever AI coding tool it is given. It:
- checks the tool is there;
- reports the run's lacks before the start;
- asks the adapter for the headless command;
- runs it in its own process group within the request's timeout;
- reads the answer back with the adapter.
When the tool is missing, has no headless mode or cannot map the tier, the run does not start, and the error names the tool and the fix, with no crash. A timeout stops the whole process group. An unreadable answer is never read as a pass; its retry belongs to T5.24, not here.

The code names no tool (tests/orchestrator/test_tool_neutrality.py): import only hscaffold.adapters.ai.ai_tool.AiToolAdapter, and write no tool name, even in docstrings. Tests written first are K03's (tests/orchestrator/agent_runs/) and K04's contract suite (tests/contracts/ai_adapters/headless/). Make them pass without changing them; a test you think wrong is reported in blocked_by (TKT-19).

Specifications applied:
- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- I-T06-01, run_agent and its errors: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T05-02: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md
- REQ-T05-03: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md
- REQ-T05-04: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md
- REQ-T05-05: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
- Platforms: docs/specs/05-non-functional/platforms.md

Rules (AGENT.md):
- Errors are grouped in exceptions/agent_run_errors.py, base first then sorted, and re-exported by exceptions/__init__.py with a sorted __all__, as src/hscaffold/registry/exceptions/ does.
- Every raise comes after an ERROR log and keeps its cause (`from error`). Messages follow the exception-and-log-messages skill. Lazy log arguments.
- Never log a secret, the prompt, stdout or stderr: log type(error).__name__ and lengths.
- Branch on the platform with sys.platform == "win32", so mypy narrows os.killpg.
- Never call the method run (runnable-lifecycle).
- Async methods, if any, go after the sync ones.
Run `uv run ruff format` on the edited files only.

Interface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:
- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.
- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.
- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.
- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.

Module hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):
class AgentRunner, with no base class:
- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})
- STATUS_KEY: ClassVar[str] = "status"
- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).
- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:
  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause "The &lt;DISPLAY_NAME> executable &lt;executable> was not found." and the action "Install &lt;DISPLAY_NAME> and sign in.". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.
  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.
  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.
  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding="utf-8", in a new process group (start_new_session=True when sys.platform != "win32", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.
  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.
  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.
  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=&lt;datetime.now(timezone.utc) before the start>, ended=&lt;datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.
  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.

Models used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE "done", BLOCKED "blocked", FAILED "failed"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.

Collaborators the contract suite uses as they are:
- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.
- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [&lt;resolved grok executable>, "-p"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.

### <a id="k10"></a>K10: README of src/hscaffold/orchestrator/ with its graph

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K08](#k08), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/orchestrator/README.md`
- `src/hscaffold/orchestrator/.graphify/graph.svg`
- `src/hscaffold/orchestrator/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/orchestrator` prints nothing.

**Brief:**

Rewrite src/hscaffold/orchestrator/README.md, today a three-line placeholder, in the shape of the root README, following the `readme` skill (.claude/skills/readme/), TKT-29. It needs the header, the sections in order, the prose of how it works, a Mermaid diagram and the graphify graph drawn by `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/orchestrator`.

What the README describes, built by T5.02:
- agent_runs/: AgentRunRequestBuilder maps an agent kind to its tier and tool limits, with planner and reviewer read-only.
- AgentRunner.run_agent: availability, lacks, the adapter's headless command, the process group and timeout, the output read back into an AgentResult.
- The errors SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable, each naming the tool and the fix.
- The rule that no orchestrator code names a tool.
Say what is still to come: the task graph and waves (T5.01), worktrees and hand-offs (T5.03), the journal (T5.04) and the retry (T5.24). Name no tool in any Python file. The README may name the four adapters only as the tools the contract suite covers.

Specifications to link:
- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
- Repository layout: docs/specs/03-technical/repository-layout.md
Write in plain British English, with no em dash. Do not touch the container READMEs (src/hscaffold/README.md): integrate redraws them.

### <a id="k12"></a>K12: README of tests/contracts/: the headless contract suite

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K04](#k04), [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `tests/contracts/README.md`
- `tests/contracts/.graphify/graph.svg`
- `tests/contracts/.graphify/GRAPH_REPORT.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder tests/contracts` prints nothing.

**Brief:**

Update tests/contracts/README.md for the headless contract suite T5.02 adds in tests/contracts/ai_adapters/headless/.
- Status note: name T5.02.
- Business logic:
  - each of Claude Code, Codex, Gemini CLI and Cursor is run end to end through AgentRunner.run_agent against a stand-in executable;
  - the command line is checked: `claude -p`, `codex exec`, `gemini -p`, `grok -p`;
  - so are the model of each tier and the read-only and editing tool limits;
  - the output is read back, and a malformed answer is refused;
  - a missing tool is refused before the start, naming the tool and the fix, while Cursor's configuration stays full;
  - it runs on Windows, macOS and Linux.
- How it works and the Mermaid diagram: the stand-in (StandInTool), the launcher each fixture writes (a sh script, or a .cmd on Windows), and the two test classes TestHeadlessContract and TestHeadlessUnavailable.
- Structure tree, Usage and Testing.
Read the four new files before writing, and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contracts`. Keep the shape of the `readme` skill (.claude/skills/readme/, TKT-29).

Specifications to link:
- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md
- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md
- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md
- REQ-T05-02: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md
- REQ-T05-03: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md
- REQ-T05-04: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md
- REQ-T05-05: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md
- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md
- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md
- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md
- Platforms: docs/specs/05-non-functional/platforms.md
Write in plain British English, with no em dash. Do not touch tests/README.md, a container README that integrate redraws.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: AgentKind, AgentStatus and the AgentResult model",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/models/agent_runs/test_enums.py",
      "tests/models/agent_runs/results/test_result.py"
    ],
    "brief": "Write the tests, first, of the models that the agent run of T5.02 returns. They go in the models layer under D37, which allows Pydantic models only, no logging and no @classmethod.\n\nSpecifications applied:\n- BR-F5-10, the agent kinds and their tiers: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- I-T06-01, AgentResult and its status `done`, `blocked`, `failed`: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- REQ-T05-07, the lacks reported with a run: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n\nWhat to do:\n1. Extend tests/models/agent_runs/test_enums.py, which has one TestEnums class, to cover AgentKind and AgentStatus as the interface pins them: the values, the exact members in order, kebab-case values, one member per value, a member built from its value, a member equal to its value string, and an unknown value refused. Add both enums to the existing parametrised tests and keep the AgentTier and AgentTool tests.\n2. Create tests/models/agent_runs/results/test_result.py with one TestAgentResult class and the six model tests of AGENT.md: test_defaults (lacks is []), test_full_valid_construction, test_none_becomes_the_default (lacks=None gives []), test_rejects_bad_values (parametrised: an empty or non-string task_id, an unknown status, a bad output, a naive datetime, a bool or a number for started or ended, a lacks that is not a list of lacks, and ended before started, each with its own SE exception of the interface), test_rejects_unknown_keys, and test_round_trip (model_dump(mode=\"json\") then model_validate gives an equal model). Build an AgentOutput and a Lack from their real models.\n\nThe rules are AGENT.md's Tests section: no __init__.py, tests named as sentences, pytest.raises with the specific exception, no unittest.mock. Run `uv run ruff format` on the two files only.\n\nInterface (the tests and the code meet on it): Module hscaffold.models.agent_runs.enums (src/hscaffold/models/agent_runs/enums.py). Its enums are @unique StrEnums, sorted by class name in the file: AgentKind, AgentStatus, AgentTier, AgentTool.\n- AgentKind(StrEnum), members in this order: PLANNER = \"planner\", REVIEWER = \"reviewer\", EFFICIENCY_ANALYST = \"efficiency-analyst\", IMPLEMENTER = \"implementer\", TEST_WRITER = \"test-writer\", FRONTEND_IMPLEMENTER = \"frontend-implementer\", INTEGRATOR = \"integrator\", TICKET_WRITER = \"ticket-writer\", EXPLAINER = \"explainer\", DOC_WRITER = \"doc-writer\", SCRIBE = \"scribe\", VERIFIER = \"verifier\", RUNNER = \"runner\".\n- AgentStatus(StrEnum), members in this order: DONE = \"done\", BLOCKED = \"blocked\", FAILED = \"failed\".\n- AgentTier (STRONG = \"strong\", MID = \"mid\", LIGHT = \"light\") and AgentTool (READ = \"read\", SEARCH = \"search\", EDIT = \"edit\", WRITE = \"write\", SHELL = \"shell\") are unchanged.\n\nModule hscaffold.models.agent_runs.results.result (src/hscaffold/models/agent_runs/results/result.py), with an empty results/__init__.py:\nclass AgentResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Each field has Field(description=...) and its own @field_validator(mode=\"before\") named validate_<field>.\n- task_id: str, required. A non-empty string, stripped. Otherwise SEAgentResultInvalidTaskId.\n- status: AgentStatus, required. An AgentStatus or its string value. Otherwise SEAgentResultInvalidStatus.\n- output: AgentOutput (hscaffold.models.agent_runs.outputs.output.AgentOutput), required. An AgentOutput, or a dict validated with AgentOutput.model_validate. Any other value, or a dict AgentOutput refuses, raises SEAgentResultInvalidOutput.\n- started: datetime, required. A timezone-aware datetime, or an ISO 8601 string with an offset. A naive datetime, a string without an offset, a bool, a number or any other value raises SEAgentResultInvalidStarted.\n- ended: datetime, required. Same rule as started, raising SEAgentResultInvalidEnded.\n- lacks: List[Lack] (hscaffold.models.ai_adapters.lacks.lack.Lack), default an empty list, None becomes []. A list whose items are each a Lack or a dict validated as one. Otherwise SEAgentResultInvalidLacks.\n- @model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentResultEndedBeforeStarted.\n\nExceptions, in package hscaffold.models.agent_runs.results.exceptions. They are defined in results/exceptions/agent_result_exceptions.py and re-exported by results/exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- SEInvalidAgentResultException(SEInvalidModelException), with SEInvalidModelException from hscaffold.exceptions\n- SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, each subclassing SEInvalidAgentResultException and built with (cause: str, action: str) like the other model exceptions, for example (\"Invalid task_id: ''.\", \"Must be a non-empty string.\").",
    "done_when": "`uv run ruff check tests/models/agent_runs` and `uv run ruff format --check tests/models/agent_runs/test_enums.py tests/models/agent_runs/results/test_result.py` pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/models/agent_runs -n 2` fails only because AgentKind, AgentStatus and hscaffold.models.agent_runs.results do not exist yet.",
    "interface": "Module hscaffold.models.agent_runs.enums (src/hscaffold/models/agent_runs/enums.py). Its enums are @unique StrEnums, sorted by class name in the file: AgentKind, AgentStatus, AgentTier, AgentTool.\n- AgentKind(StrEnum), members in this order: PLANNER = \"planner\", REVIEWER = \"reviewer\", EFFICIENCY_ANALYST = \"efficiency-analyst\", IMPLEMENTER = \"implementer\", TEST_WRITER = \"test-writer\", FRONTEND_IMPLEMENTER = \"frontend-implementer\", INTEGRATOR = \"integrator\", TICKET_WRITER = \"ticket-writer\", EXPLAINER = \"explainer\", DOC_WRITER = \"doc-writer\", SCRIBE = \"scribe\", VERIFIER = \"verifier\", RUNNER = \"runner\".\n- AgentStatus(StrEnum), members in this order: DONE = \"done\", BLOCKED = \"blocked\", FAILED = \"failed\".\n- AgentTier (STRONG = \"strong\", MID = \"mid\", LIGHT = \"light\") and AgentTool (READ = \"read\", SEARCH = \"search\", EDIT = \"edit\", WRITE = \"write\", SHELL = \"shell\") are unchanged.\n\nModule hscaffold.models.agent_runs.results.result (src/hscaffold/models/agent_runs/results/result.py), with an empty results/__init__.py:\nclass AgentResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Each field has Field(description=...) and its own @field_validator(mode=\"before\") named validate_<field>.\n- task_id: str, required. A non-empty string, stripped. Otherwise SEAgentResultInvalidTaskId.\n- status: AgentStatus, required. An AgentStatus or its string value. Otherwise SEAgentResultInvalidStatus.\n- output: AgentOutput (hscaffold.models.agent_runs.outputs.output.AgentOutput), required. An AgentOutput, or a dict validated with AgentOutput.model_validate. Any other value, or a dict AgentOutput refuses, raises SEAgentResultInvalidOutput.\n- started: datetime, required. A timezone-aware datetime, or an ISO 8601 string with an offset. A naive datetime, a string without an offset, a bool, a number or any other value raises SEAgentResultInvalidStarted.\n- ended: datetime, required. Same rule as started, raising SEAgentResultInvalidEnded.\n- lacks: List[Lack] (hscaffold.models.ai_adapters.lacks.lack.Lack), default an empty list, None becomes []. A list whose items are each a Lack or a dict validated as one. Otherwise SEAgentResultInvalidLacks.\n- @model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentResultEndedBeforeStarted.\n\nExceptions, in package hscaffold.models.agent_runs.results.exceptions. They are defined in results/exceptions/agent_result_exceptions.py and re-exported by results/exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- SEInvalidAgentResultException(SEInvalidModelException), with SEInvalidModelException from hscaffold.exceptions\n- SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, each subclassing SEInvalidAgentResultException and built with (cause: str, action: str) like the other model exceptions, for example (\"Invalid task_id: ''.\", \"Must be a non-empty string.\").",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the agent run request builder and the orchestrator's tool neutrality",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/orchestrator/agent_runs/test_agent_run_request.py",
      "tests/orchestrator/test_tool_neutrality.py"
    ],
    "brief": "Write the tests, first, of the class that turns a task of a plan into an AgentRequest. It gives the agent kind its tier and the task its tool limits, and it never names an AI coding tool.\n\nSpecifications applied:\n- REQ-T06-02, criteria 1 to 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- BR-F5-10, the tier of each agent kind: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- I-T06-01, AgentRequest: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\n\nWhat to do:\n1. Create tests/orchestrator/agent_runs/test_agent_run_request.py with one TestAgentRunRequestBuilder class. It covers:\n   - tier_for for every AgentKind, parametrised over the BR-F5-10 table: planner, reviewer and efficiency-analyst get strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer get mid; doc-writer, scribe, verifier and runner get light. A test checks that every AgentKind member has a tier.\n   - tools_for: the read-only kinds (planner, reviewer) get exactly [read, search], with no edit, write or shell; every other kind gets [read, search, edit, write, shell]; each call returns a new list.\n   - build: it returns an AgentRequest with the task id, the kind's tier and tools, the prompt, the worktree and timeout_s. An implementer request is mid and editing, a planner request is strong and read-only.\n   - build lets the model's own errors through: an empty prompt raises SEAgentRequestInvalidPrompt, timeout_s 0 raises SEAgentRequestInvalidTimeout, an empty task id raises SEAgentRequestInvalidTaskId (from hscaffold.models.agent_runs.requests.exceptions).\n2. Create tests/orchestrator/test_tool_neutrality.py with one TestToolNeutrality class. It reads every .py file under src/hscaffold/orchestrator/, found from the repository root through Path(__file__), and asserts that none contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, and that none imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool. This is acceptance criterion 1: no orchestrator code names a tool. A failure names the file and the word.\n\nThe rules are AGENT.md's Tests section: no __init__.py and no unittest.mock. Run `uv run ruff format` on these files only.\n\nInterface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs (src/hscaffold/orchestrator/agent_runs/__init__.py, empty).\nModule hscaffold.orchestrator.agent_runs.agent_run_request (src/hscaffold/orchestrator/agent_runs/agent_run_request.py):\nclass AgentRunRequestBuilder, with no base class:\n- KIND_TIERS: ClassVar[Dict[AgentKind, AgentTier]]: PLANNER, REVIEWER and EFFICIENCY_ANALYST map to AgentTier.STRONG; IMPLEMENTER, TEST_WRITER, FRONTEND_IMPLEMENTER, INTEGRATOR, TICKET_WRITER and EXPLAINER to AgentTier.MID; DOC_WRITER, SCRIBE, VERIFIER and RUNNER to AgentTier.LIGHT.\n- READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})\n- READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)\n- EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL)\n- def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__)\n- def tier_for(self, kind: AgentKind) -> AgentTier: returns KIND_TIERS[kind].\n- def tools_for(self, kind: AgentKind) -> List[AgentTool]: returns a new list, READ_ONLY_TOOLS for a kind of READ_ONLY_KINDS and EDITING_TOOLS otherwise, in that order.\n- def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest: returns AgentRequest(task_id=task_id, tier=self.tier_for(kind), prompt=prompt, tools=self.tools_for(kind), worktree=worktree, timeout_s=timeout_s). It does not catch the model's errors, so SEAgentRequestInvalidTaskId, SEAgentRequestInvalidPrompt, SEAgentRequestInvalidWorktree and SEAgentRequestInvalidTimeout (hscaffold.models.agent_runs.requests.exceptions) propagate unchanged.\n\nImports used: AgentKind, AgentTier and AgentTool from hscaffold.models.agent_runs.enums, where AgentKind has the members PLANNER \"planner\", REVIEWER \"reviewer\", EFFICIENCY_ANALYST \"efficiency-analyst\", IMPLEMENTER \"implementer\", TEST_WRITER \"test-writer\", FRONTEND_IMPLEMENTER \"frontend-implementer\", INTEGRATOR \"integrator\", TICKET_WRITER \"ticket-writer\", EXPLAINER \"explainer\", DOC_WRITER \"doc-writer\", SCRIBE \"scribe\", VERIFIER \"verifier\", RUNNER \"runner\". AgentRequest from hscaffold.models.agent_runs.requests.request, with fields task_id, tier, prompt, tools, worktree, timeout_s.\n\nTool neutrality: no Python file under src/hscaffold/orchestrator/ contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, in code, docstrings or comments. None imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool.",
    "done_when": "`uv run ruff check tests/orchestrator` and `uv run ruff format --check tests/orchestrator/agent_runs/test_agent_run_request.py tests/orchestrator/test_tool_neutrality.py` pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/orchestrator/agent_runs/test_agent_run_request.py -n 2` fails only because hscaffold.orchestrator.agent_runs.agent_run_request and AgentKind do not exist yet.",
    "interface": "Package hscaffold.orchestrator.agent_runs (src/hscaffold/orchestrator/agent_runs/__init__.py, empty).\nModule hscaffold.orchestrator.agent_runs.agent_run_request (src/hscaffold/orchestrator/agent_runs/agent_run_request.py):\nclass AgentRunRequestBuilder, with no base class:\n- KIND_TIERS: ClassVar[Dict[AgentKind, AgentTier]]: PLANNER, REVIEWER and EFFICIENCY_ANALYST map to AgentTier.STRONG; IMPLEMENTER, TEST_WRITER, FRONTEND_IMPLEMENTER, INTEGRATOR, TICKET_WRITER and EXPLAINER to AgentTier.MID; DOC_WRITER, SCRIBE, VERIFIER and RUNNER to AgentTier.LIGHT.\n- READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})\n- READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)\n- EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL)\n- def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__)\n- def tier_for(self, kind: AgentKind) -> AgentTier: returns KIND_TIERS[kind].\n- def tools_for(self, kind: AgentKind) -> List[AgentTool]: returns a new list, READ_ONLY_TOOLS for a kind of READ_ONLY_KINDS and EDITING_TOOLS otherwise, in that order.\n- def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest: returns AgentRequest(task_id=task_id, tier=self.tier_for(kind), prompt=prompt, tools=self.tools_for(kind), worktree=worktree, timeout_s=timeout_s). It does not catch the model's errors, so SEAgentRequestInvalidTaskId, SEAgentRequestInvalidPrompt, SEAgentRequestInvalidWorktree and SEAgentRequestInvalidTimeout (hscaffold.models.agent_runs.requests.exceptions) propagate unchanged.\n\nImports used: AgentKind, AgentTier and AgentTool from hscaffold.models.agent_runs.enums, where AgentKind has the members PLANNER \"planner\", REVIEWER \"reviewer\", EFFICIENCY_ANALYST \"efficiency-analyst\", IMPLEMENTER \"implementer\", TEST_WRITER \"test-writer\", FRONTEND_IMPLEMENTER \"frontend-implementer\", INTEGRATOR \"integrator\", TICKET_WRITER \"ticket-writer\", EXPLAINER \"explainer\", DOC_WRITER \"doc-writer\", SCRIBE \"scribe\", VERIFIER \"verifier\", RUNNER \"runner\". AgentRequest from hscaffold.models.agent_runs.requests.request, with fields task_id, tier, prompt, tools, worktree, timeout_s.\n\nTool neutrality: no Python file under src/hscaffold/orchestrator/ contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, in code, docstrings or comments. None imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: AgentRunner.run_agent and its errors against a stand-in adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/orchestrator/agent_runs/conftest.py",
      "tests/orchestrator/agent_runs/stand_in_ai_tool.py",
      "tests/orchestrator/agent_runs/stand_in_output.py",
      "tests/orchestrator/agent_runs/test_agent_run.py",
      "tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py"
    ],
    "brief": "Write the tests, first, of the orchestrator's agent run: run_agent(request) starts one agent through the adapter's headless command, in its own process group, with the request's timeout, and reads the answer back. The tests use a stand-in adapter, never a real AI tool.\n\nSpecifications applied:\n- REQ-T06-02, criteria 1 and 4: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- I-T06-01, run_agent and its errors SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- I-T05-01, check_available, headless_command and read_output: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T05-07, lacks reported at the start of a run: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n- Platforms (Windows, macOS, Linux): docs/specs/05-non-functional/platforms.md\n\nWhat to do:\n1. tests/orchestrator/agent_runs/stand_in_ai_tool.py: one class StandInAiToolAdapter(AiToolAdapter[StandInOutputReader]) with a non-tool ID (\"stand-in\") and DISPLAY_NAME (\"Stand-in Tool\"). Its executable defaults to sys.executable. Its _headless_command returns [executable, \"-c\", <a script given to its constructor>] through self._headless, with the prompt on stdin. Its constructor parameters set the CAPABILITIES (with or without HEADLESS), the LACKS (one per run capability: tiers, tool-limits, structured-output, plus one that is not a run capability, such as hooks) and the TIER_MODELS (one tier missing, for SEAdapterTierUnknown). See src/hscaffold/adapters/ai/ai_tool.py and tests/adapters/ai/stub_ai_tool.py for how a test adapter is built.\n2. tests/orchestrator/agent_runs/stand_in_output.py: one class StandInOutputReader(AgentOutputReader[str]) that reads plain text and parses it as JSON when it can (src/hscaffold/adapters/ai/agent_output.py).\n3. tests/orchestrator/agent_runs/conftest.py: the fixtures, such as a request built in tmp_path and the scripts: answer {\"status\": \"done\"}, answer {\"status\": \"blocked\"}, plain text, exit 1, print nothing, sleep longer than timeout_s=1.\n4. tests/orchestrator/agent_runs/test_agent_run.py, one TestAgentRunner class. It covers:\n   - a run returns an AgentResult with the task id, the output text, status done, and started <= ended, both UTC-aware;\n   - {\"status\": \"blocked\"} gives AgentStatus.BLOCKED, and a result without a status gives DONE;\n   - the lacks of the run capabilities, and only those, are in result.lacks and logged at WARNING;\n   - a missing executable raises SEAgentUnavailable whose str names the tool and \"sign in\", logged at ERROR, with no process started;\n   - an adapter without HEADLESS raises SEAgentUnavailable;\n   - an unknown tier raises SEAgentUnavailable;\n   - a non-zero exit or an empty output raises SEAgentOutputUnreadable;\n   - a run past timeout_s raises SEAgentTimeout well before the script's sleep would end;\n   - the prompt and the standard output never appear in caplog.\n5. tests/orchestrator/agent_runs/exceptions/test_agent_run_errors.py, one TestAgentRunErrors class: the hierarchy (each error is an SEAgentRunError and an SEError), task_id and tool stripped and kept, and str(error) holding the cause and the action.\n\nConventions apply to tests/ too: one class per file, nothing at module level but imports and classes, no sys.argv, typing from typing, encoding=\"utf-8\". No unittest.mock. Run `uv run ruff format` on these files only.\n\nInterface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.\n- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.\n- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.\n- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.\n\nModule hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):\nclass AgentRunner, with no base class:\n- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})\n- STATUS_KEY: ClassVar[str] = \"status\"\n- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).\n- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:\n  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause \"The <DISPLAY_NAME> executable <executable> was not found.\" and the action \"Install <DISPLAY_NAME> and sign in.\". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.\n  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.\n  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.\n  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding=\"utf-8\", in a new process group (start_new_session=True when sys.platform != \"win32\", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.\n  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.\n  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.\n  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=<datetime.now(timezone.utc) before the start>, ended=<datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.\n  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.\n\nModels used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE \"done\", BLOCKED \"blocked\", FAILED \"failed\"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.\n\nCollaborators the contract suite uses as they are:\n- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.\n- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [<resolved grok executable>, \"-p\"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.",
    "done_when": "`uv run ruff check tests/orchestrator/agent_runs` and `uv run ruff format --check` on the five files pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/orchestrator/agent_runs -n 2` fails only because hscaffold.orchestrator.agent_runs.agent_run, its exceptions and the new models do not exist yet.",
    "interface": "Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.\n- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.\n- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.\n- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.\n\nModule hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):\nclass AgentRunner, with no base class:\n- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})\n- STATUS_KEY: ClassVar[str] = \"status\"\n- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).\n- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:\n  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause \"The <DISPLAY_NAME> executable <executable> was not found.\" and the action \"Install <DISPLAY_NAME> and sign in.\". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.\n  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.\n  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.\n  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding=\"utf-8\", in a new process group (start_new_session=True when sys.platform != \"win32\", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.\n  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.\n  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.\n  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=<datetime.now(timezone.utc) before the start>, ended=<datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.\n  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.\n\nModels used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE \"done\", BLOCKED \"blocked\", FAILED \"failed\"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.\n\nCollaborators the contract suite uses as they are:\n- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.\n- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [<resolved grok executable>, \"-p\"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the headless contract suite with a stand-in executable per tool",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contracts/ai_adapters/headless/conftest.py",
      "tests/contracts/ai_adapters/headless/stand_in_tool.py",
      "tests/contracts/ai_adapters/headless/test_headless_contract.py",
      "tests/contracts/ai_adapters/headless/test_headless_unavailable.py"
    ],
    "brief": "Write, first, the contract suite of acceptance criteria 3 to 7 of T5.02. Each of Claude Code, Codex, Gemini CLI and Cursor is run end to end through AgentRunner.run_agent against a stand-in executable. The stand-in records its arguments and prints a canned answer in that tool's own output format. The suite passes on Windows, macOS and Linux.\n\nSpecifications applied:\n- REQ-T06-02, Tests section and criteria 1 to 4: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- I-T05-01, Tests section: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T05-02 Claude Code: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md\n- REQ-T05-03 Codex: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md\n- REQ-T05-04 Gemini CLI: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md\n- REQ-T05-05 Cursor: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md, with Q9 docs/specs/07-questions/q9-cursor-headless-runs.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n- Platforms, NFR-PLAT-01 and NFR-PLAT-09: docs/specs/05-non-functional/platforms.md\n\nWhat to do:\n1. stand_in_tool.py: one class StandInTool with a public method main(arguments: List[str]) -> None. It appends the arguments and the stdin text, as JSON, to the file named by an environment variable the fixture sets. It then prints the canned answer its mode asks for: answer in the tool's format, malformed, or nothing. Read each tool's reader to craft the canned answers: src/hscaffold/adapters/ai/claude_code/outputs/output.py, codex/outputs/output.py, gemini/outputs/output.py (the JSON envelope of src/hscaffold/adapters/ai/json_envelope.py) and cursor/outputs/output.py. Nothing sits at module level (module-level-code rule), and no .py file reads sys.argv (sys-argv rule). The launcher text, which is not a .py file, passes the arguments: for example `\"<sys.executable>\" -c \"import sys; from tests.contracts.ai_adapters.headless.stand_in_tool import StandInTool; StandInTool().main(sys.argv[1:])\"`.\n2. conftest.py: a fixture that writes, in tmp_path, a launcher named after the tool's executable (claude, codex, gemini, grok). On POSIX it is a `#!/bin/sh` script made executable; on Windows it is a `<name>.cmd`. The fixture sets PYTHONPATH to the repository root and the record and mode variables with monkeypatch, and returns the executable path given to the adapter's constructor (executable=...). Parametrise over the four tools with an explicit table of cases: adapter class, executable, expected first arguments, whether the model is written, read-only limit, editing limit. Do NOT name a fixture adapter_class: the parent conftest's pytest_generate_tests parametrises that name over the registry.\n3. test_headless_contract.py, one TestHeadlessContract class, parametrised by tool, built through AgentRunRequestBuilder and run with AgentRunner(adapter).run_agent. It checks:\n   - the command line: claude starts with `-p`, codex with `exec`, gemini with `-p` and the prompt, grok with `-p`;\n   - the model of each tier: a planner request (strong) and an implementer request (mid) carry adapter.model_for_tier of their tier after `--model` for Claude Code, Codex and Gemini CLI. Cursor writes no model and reports the tiers lack;\n   - the tool limits of a read-only kind: Claude Code `--allowedTools Read,Grep,Glob` with no Edit, Write or Bash; Codex `--sandbox read-only`; Gemini `--allowed-tools` holding only the read, list and search tools. An editing kind gets the writing tools or `workspace-write`;\n   - the output read back: result.output.text equals the canned answer and result.status is done;\n   - result.lacks holds each adapter's run lacks: Codex and Cursor tool-limits, Cursor tiers;\n   - a malformed answer raises SEAgentOutputUnreadable.\n4. test_headless_unavailable.py, one TestHeadlessUnavailable class, parametrised over the four tools. A missing executable (a path under tmp_path that does not exist) makes run_agent raise SEAgentUnavailable whose str names the tool's display name (Claude Code, Codex, Gemini CLI, Cursor) and the fix (\"Install ... and sign in.\"), with no crash and no record file written. For Cursor without its agent, CursorAdapter(executable=<missing>).files(<HarnessConfig>, AiToolScope.PROJECT) still lists its 15 files, so its configuration stays full. Build HarnessConfig as tests/contracts/ai_adapters/conftest.py does.\n\nNo unittest.mock. Run `uv run ruff format` on these files only.\n\nInterface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.\n- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.\n- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.\n- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.\n\nModule hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):\nclass AgentRunner, with no base class:\n- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})\n- STATUS_KEY: ClassVar[str] = \"status\"\n- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).\n- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:\n  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause \"The <DISPLAY_NAME> executable <executable> was not found.\" and the action \"Install <DISPLAY_NAME> and sign in.\". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.\n  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.\n  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.\n  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding=\"utf-8\", in a new process group (start_new_session=True when sys.platform != \"win32\", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.\n  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.\n  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.\n  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=<datetime.now(timezone.utc) before the start>, ended=<datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.\n  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.\n\nModels used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE \"done\", BLOCKED \"blocked\", FAILED \"failed\"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.\n\nCollaborators the contract suite uses as they are:\n- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.\n- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [<resolved grok executable>, \"-p\"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.",
    "done_when": "`uv run ruff check tests/contracts/ai_adapters/headless` and `uv run ruff format --check` on the four files pass, `uv run pytest tests/conventions -n 2` passes, and `uv run pytest tests/contracts/ai_adapters/headless -n 2` fails only because the orchestrator's agent_runs package, the new models and Cursor's `-p` do not exist yet.",
    "interface": "Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.\n- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.\n- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.\n- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.\n\nModule hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):\nclass AgentRunner, with no base class:\n- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})\n- STATUS_KEY: ClassVar[str] = \"status\"\n- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).\n- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:\n  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause \"The <DISPLAY_NAME> executable <executable> was not found.\" and the action \"Install <DISPLAY_NAME> and sign in.\". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.\n  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.\n  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.\n  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding=\"utf-8\", in a new process group (start_new_session=True when sys.platform != \"win32\", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.\n  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.\n  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.\n  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=<datetime.now(timezone.utc) before the start>, ended=<datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.\n  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.\n\nModels used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE \"done\", BLOCKED \"blocked\", FAILED \"failed\"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.\n\nCollaborators the contract suite uses as they are:\n- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.\n- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [<resolved grok executable>, \"-p\"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: Cursor's headless command is `grok -p`",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/adapters/ai/cursor/cursor/test_cursor_headless.py"
    ],
    "brief": "Update the Cursor adapter's headless tests, first, for the command line T5.02 gives Cursor (Grok Build): `grok -p`, with the prompt on its standard input. This is Proposed until Q9 is answered. The test that pins \"the executable alone\" must now pin `-p`.\n\nSpecifications applied:\n- REQ-T05-05 Cursor, criteria 3 and 4: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md\n- Q9, where `grok -p` runs headless: docs/specs/07-questions/q9-cursor-headless-runs.md\n- I-T05-01, headless_command: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T05-07, the lacks kept: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-10, a tool that cannot choose a model: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n\nWhat to do, in tests/adapters/ai/cursor/cursor/test_cursor_headless.py (one TestCursorAdapterHeadless class):\n- Replace test_the_command_is_the_executable_alone_with_the_prompt_on_stdin with a test, parametrised as now over every tier and over read-only and editing tools, that asserts: command.arguments == [shutil.which(stand_in_executable), \"-p\"], environment {}, working_folder == request.worktree, stdin_text == request.prompt, \"default\" (the tier model) not in the arguments, and no tool option written.\n- Keep the other tests: the missing executable is reported and raises nothing from check_available; headless_command raises SEAdapterHeadlessUnavailable naming Cursor and logging at ERROR; the 15 files are still listed; the prompt is never logged.\n- Add a test that CursorAdapter().lacks() still lists structured-output, tiers and tool-limits.\nThe fixtures stand_in_executable, missing_executable, agent_request and harness_config are in tests/adapters/ai/conftest.py. Run `uv run ruff format` on this file only.\n\nInterface (the tests and the code meet on it): Module hscaffold.adapters.ai.cursor.cursor, class CursorAdapter(AiToolAdapter[CursorOutputReader]):\n- New: PROMPT_OPTION: ClassVar[str] = \"-p\", documented under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand returns self._headless([executable, self.PROMPT_OPTION], request, request.prompt), that is HeadlessCommand(arguments=[executable, \"-p\"], environment={}, working_folder=request.worktree, stdin_text=request.prompt). The model (\"default\") and the tools are not written. A Notes bullet says the command line is Proposed until Q9 is answered.\n- Unchanged: ID \"cursor\", DISPLAY_NAME \"Cursor\", EXECUTABLE \"grok\", CAPABILITIES (HEADLESS included), TIER_MODELS (every tier \"default\"), LACKS (structured-output, tiers, tool-limits), _version returning None so check_available() gives ToolAvailability(installed=True, version=None, headless=True) for an installed executable and installed=False for a missing one. The public headless_command(request) of AiToolAdapter raises SEAdapterHeadlessUnavailable(adapter_id \"cursor\", cause naming \"Cursor\", action \"Install Cursor and sign in.\") when the executable is missing. files(config, AiToolScope.PROJECT) lists the same 15 files whether or not the executable is installed.",
    "done_when": "`uv run ruff check tests/adapters/ai/cursor/cursor/test_cursor_headless.py` and `uv run ruff format --check` on it pass, and `uv run pytest tests/adapters/ai/cursor/cursor/test_cursor_headless.py -n 2` fails only on the new `-p` assertion until CursorAdapter is changed.",
    "interface": "Module hscaffold.adapters.ai.cursor.cursor, class CursorAdapter(AiToolAdapter[CursorOutputReader]):\n- New: PROMPT_OPTION: ClassVar[str] = \"-p\", documented under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand returns self._headless([executable, self.PROMPT_OPTION], request, request.prompt), that is HeadlessCommand(arguments=[executable, \"-p\"], environment={}, working_folder=request.worktree, stdin_text=request.prompt). The model (\"default\") and the tools are not written. A Notes bullet says the command line is Proposed until Q9 is answered.\n- Unchanged: ID \"cursor\", DISPLAY_NAME \"Cursor\", EXECUTABLE \"grok\", CAPABILITIES (HEADLESS included), TIER_MODELS (every tier \"default\"), LACKS (structured-output, tiers, tool-limits), _version returning None so check_available() gives ToolAvailability(installed=True, version=None, headless=True) for an installed executable and installed=False for a missing one. The public headless_command(request) of AiToolAdapter raises SEAdapterHeadlessUnavailable(adapter_id \"cursor\", cause naming \"Cursor\", action \"Install Cursor and sign in.\") when the executable is missing. files(config, AiToolScope.PROJECT) lists the same 15 files whether or not the executable is installed.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Models: AgentKind, AgentStatus and AgentResult",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/models/agent_runs/enums.py",
      "src/hscaffold/models/agent_runs/results/__init__.py",
      "src/hscaffold/models/agent_runs/results/result.py",
      "src/hscaffold/models/agent_runs/results/exceptions/__init__.py",
      "src/hscaffold/models/agent_runs/results/exceptions/agent_result_exceptions.py"
    ],
    "brief": "Implement the models that the orchestrator's agent run builds and returns, in the models layer (D37). Pydantic only. The layer imports only hscaffold.models and hscaffold.exceptions, never logs, and has no @classmethod. K01's tests in tests/models/agent_runs/ are written against the interface below; make them pass without changing them.\n\nSpecifications applied:\n- BR-F5-10, the agent kinds: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- I-T06-01, AgentResult and its status: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- REQ-T05-07, the lacks of a run: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n\nWhat to do:\n- In src/hscaffold/models/agent_runs/enums.py, add AgentKind and AgentStatus. Keep the enums sorted by class name (enum-order): AgentKind, AgentStatus, AgentTier, AgentTool. Each enum gets @unique and an Attributes: docstring listing its members.\n- Create the results/ entity folder: results/__init__.py (empty) and results/result.py with AgentResult, following src/hscaffold/models/agent_runs/outputs/output.py and requests/request.py. Each field gets a description and its own validator raising its own exception, with messages written as AGENT.md's Messages section says (`Invalid <field>: {value!r}.` then `Must be ...`).\n- Create results/exceptions/agent_result_exceptions.py, base first then sorted, and results/exceptions/__init__.py re-exporting them in a sorted __all__, as requests/exceptions/ does.\nRun `uv run ruff format` on the edited files only.\n\nInterface (the tests and the code meet on it): Module hscaffold.models.agent_runs.enums (src/hscaffold/models/agent_runs/enums.py). Its enums are @unique StrEnums, sorted by class name in the file: AgentKind, AgentStatus, AgentTier, AgentTool.\n- AgentKind(StrEnum), members in this order: PLANNER = \"planner\", REVIEWER = \"reviewer\", EFFICIENCY_ANALYST = \"efficiency-analyst\", IMPLEMENTER = \"implementer\", TEST_WRITER = \"test-writer\", FRONTEND_IMPLEMENTER = \"frontend-implementer\", INTEGRATOR = \"integrator\", TICKET_WRITER = \"ticket-writer\", EXPLAINER = \"explainer\", DOC_WRITER = \"doc-writer\", SCRIBE = \"scribe\", VERIFIER = \"verifier\", RUNNER = \"runner\".\n- AgentStatus(StrEnum), members in this order: DONE = \"done\", BLOCKED = \"blocked\", FAILED = \"failed\".\n- AgentTier (STRONG = \"strong\", MID = \"mid\", LIGHT = \"light\") and AgentTool (READ = \"read\", SEARCH = \"search\", EDIT = \"edit\", WRITE = \"write\", SHELL = \"shell\") are unchanged.\n\nModule hscaffold.models.agent_runs.results.result (src/hscaffold/models/agent_runs/results/result.py), with an empty results/__init__.py:\nclass AgentResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Each field has Field(description=...) and its own @field_validator(mode=\"before\") named validate_<field>.\n- task_id: str, required. A non-empty string, stripped. Otherwise SEAgentResultInvalidTaskId.\n- status: AgentStatus, required. An AgentStatus or its string value. Otherwise SEAgentResultInvalidStatus.\n- output: AgentOutput (hscaffold.models.agent_runs.outputs.output.AgentOutput), required. An AgentOutput, or a dict validated with AgentOutput.model_validate. Any other value, or a dict AgentOutput refuses, raises SEAgentResultInvalidOutput.\n- started: datetime, required. A timezone-aware datetime, or an ISO 8601 string with an offset. A naive datetime, a string without an offset, a bool, a number or any other value raises SEAgentResultInvalidStarted.\n- ended: datetime, required. Same rule as started, raising SEAgentResultInvalidEnded.\n- lacks: List[Lack] (hscaffold.models.ai_adapters.lacks.lack.Lack), default an empty list, None becomes []. A list whose items are each a Lack or a dict validated as one. Otherwise SEAgentResultInvalidLacks.\n- @model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentResultEndedBeforeStarted.\n\nExceptions, in package hscaffold.models.agent_runs.results.exceptions. They are defined in results/exceptions/agent_result_exceptions.py and re-exported by results/exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- SEInvalidAgentResultException(SEInvalidModelException), with SEInvalidModelException from hscaffold.exceptions\n- SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, each subclassing SEInvalidAgentResultException and built with (cause: str, action: str) like the other model exceptions, for example (\"Invalid task_id: ''.\", \"Must be a non-empty string.\").",
    "done_when": "`uv run pytest tests/models/agent_runs -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/models/agent_runs` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.models.agent_runs.enums (src/hscaffold/models/agent_runs/enums.py). Its enums are @unique StrEnums, sorted by class name in the file: AgentKind, AgentStatus, AgentTier, AgentTool.\n- AgentKind(StrEnum), members in this order: PLANNER = \"planner\", REVIEWER = \"reviewer\", EFFICIENCY_ANALYST = \"efficiency-analyst\", IMPLEMENTER = \"implementer\", TEST_WRITER = \"test-writer\", FRONTEND_IMPLEMENTER = \"frontend-implementer\", INTEGRATOR = \"integrator\", TICKET_WRITER = \"ticket-writer\", EXPLAINER = \"explainer\", DOC_WRITER = \"doc-writer\", SCRIBE = \"scribe\", VERIFIER = \"verifier\", RUNNER = \"runner\".\n- AgentStatus(StrEnum), members in this order: DONE = \"done\", BLOCKED = \"blocked\", FAILED = \"failed\".\n- AgentTier (STRONG = \"strong\", MID = \"mid\", LIGHT = \"light\") and AgentTool (READ = \"read\", SEARCH = \"search\", EDIT = \"edit\", WRITE = \"write\", SHELL = \"shell\") are unchanged.\n\nModule hscaffold.models.agent_runs.results.result (src/hscaffold/models/agent_runs/results/result.py), with an empty results/__init__.py:\nclass AgentResult(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). Each field has Field(description=...) and its own @field_validator(mode=\"before\") named validate_<field>.\n- task_id: str, required. A non-empty string, stripped. Otherwise SEAgentResultInvalidTaskId.\n- status: AgentStatus, required. An AgentStatus or its string value. Otherwise SEAgentResultInvalidStatus.\n- output: AgentOutput (hscaffold.models.agent_runs.outputs.output.AgentOutput), required. An AgentOutput, or a dict validated with AgentOutput.model_validate. Any other value, or a dict AgentOutput refuses, raises SEAgentResultInvalidOutput.\n- started: datetime, required. A timezone-aware datetime, or an ISO 8601 string with an offset. A naive datetime, a string without an offset, a bool, a number or any other value raises SEAgentResultInvalidStarted.\n- ended: datetime, required. Same rule as started, raising SEAgentResultInvalidEnded.\n- lacks: List[Lack] (hscaffold.models.ai_adapters.lacks.lack.Lack), default an empty list, None becomes []. A list whose items are each a Lack or a dict validated as one. Otherwise SEAgentResultInvalidLacks.\n- @model_validator(mode=\"after\") validate_times: ended earlier than started raises SEAgentResultEndedBeforeStarted.\n\nExceptions, in package hscaffold.models.agent_runs.results.exceptions. They are defined in results/exceptions/agent_result_exceptions.py and re-exported by results/exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- SEInvalidAgentResultException(SEInvalidModelException), with SEInvalidModelException from hscaffold.exceptions\n- SEAgentResultEndedBeforeStarted, SEAgentResultInvalidEnded, SEAgentResultInvalidLacks, SEAgentResultInvalidOutput, SEAgentResultInvalidStarted, SEAgentResultInvalidStatus, SEAgentResultInvalidTaskId, each subclassing SEInvalidAgentResultException and built with (cause: str, action: str) like the other model exceptions, for example (\"Invalid task_id: ''.\", \"Must be a non-empty string.\").",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "Cursor adapter: run agents through `grok -p`",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/adapters/ai/cursor/cursor.py"
    ],
    "brief": "Make the Cursor (Grok Build) adapter build its command-line agent's headless command, `grok -p` with the prompt on stdin, so the orchestrator can run agents through it when it is installed. Its configuration stays full either way, and its lacks are kept. The command line is Proposed until Q9 is answered: say so in a Notes bullet of the class docstring and of _headless_command. K05's tests in tests/adapters/ai/cursor/cursor/test_cursor_headless.py are written against the interface below; make them pass without changing them.\n\nSpecifications applied:\n- REQ-T05-05 Cursor: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md\n- Q9: docs/specs/07-questions/q9-cursor-headless-runs.md\n- I-T05-01, headless_command: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n\nWhat to do, in src/hscaffold/adapters/ai/cursor/cursor.py only:\n- add PROMPT_OPTION, listed under Attributes;\n- change _headless_command and its docstring and debug log; it never logs the prompt;\n- change nothing else.\nThe adapter imports only the engine's interfaces, never another adapter. Run `uv run ruff format` on this file only.\n\nInterface (the tests and the code meet on it): Module hscaffold.adapters.ai.cursor.cursor, class CursorAdapter(AiToolAdapter[CursorOutputReader]):\n- New: PROMPT_OPTION: ClassVar[str] = \"-p\", documented under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand returns self._headless([executable, self.PROMPT_OPTION], request, request.prompt), that is HeadlessCommand(arguments=[executable, \"-p\"], environment={}, working_folder=request.worktree, stdin_text=request.prompt). The model (\"default\") and the tools are not written. A Notes bullet says the command line is Proposed until Q9 is answered.\n- Unchanged: ID \"cursor\", DISPLAY_NAME \"Cursor\", EXECUTABLE \"grok\", CAPABILITIES (HEADLESS included), TIER_MODELS (every tier \"default\"), LACKS (structured-output, tiers, tool-limits), _version returning None so check_available() gives ToolAvailability(installed=True, version=None, headless=True) for an installed executable and installed=False for a missing one. The public headless_command(request) of AiToolAdapter raises SEAdapterHeadlessUnavailable(adapter_id \"cursor\", cause naming \"Cursor\", action \"Install Cursor and sign in.\") when the executable is missing. files(config, AiToolScope.PROJECT) lists the same 15 files whether or not the executable is installed.",
    "done_when": "`uv run pytest tests/adapters/ai/cursor tests/contracts/ai_adapters/test_ai_adapter_contract.py -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/adapters/ai/cursor` and `uv run mypy src` pass.",
    "interface": "Module hscaffold.adapters.ai.cursor.cursor, class CursorAdapter(AiToolAdapter[CursorOutputReader]):\n- New: PROMPT_OPTION: ClassVar[str] = \"-p\", documented under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand returns self._headless([executable, self.PROMPT_OPTION], request, request.prompt), that is HeadlessCommand(arguments=[executable, \"-p\"], environment={}, working_folder=request.worktree, stdin_text=request.prompt). The model (\"default\") and the tools are not written. A Notes bullet says the command line is Proposed until Q9 is answered.\n- Unchanged: ID \"cursor\", DISPLAY_NAME \"Cursor\", EXECUTABLE \"grok\", CAPABILITIES (HEADLESS included), TIER_MODELS (every tier \"default\"), LACKS (structured-output, tiers, tool-limits), _version returning None so check_available() gives ToolAvailability(installed=True, version=None, headless=True) for an installed executable and installed=False for a missing one. The public headless_command(request) of AiToolAdapter raises SEAdapterHeadlessUnavailable(adapter_id \"cursor\", cause naming \"Cursor\", action \"Install Cursor and sign in.\") when the executable is missing. files(config, AiToolScope.PROJECT) lists the same 15 files whether or not the executable is installed.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Orchestrator: AgentRunRequestBuilder (tier and tool limits per agent kind)",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K06"
    ],
    "files": [
      "src/hscaffold/orchestrator/agent_runs/__init__.py",
      "src/hscaffold/orchestrator/agent_runs/agent_run_request.py"
    ],
    "brief": "Create the orchestrator's agent_runs package and the class that turns a task into an AgentRequest. It maps the agent kind to its tier under BR-F5-10 and gives a read-only kind only the read and search tools. It never names an AI coding tool: no tool name in code, docstrings or comments, and no import of a concrete adapter. K02's tests (tests/orchestrator/agent_runs/test_agent_run_request.py and tests/orchestrator/test_tool_neutrality.py) are written against the interface below; make them pass without changing them.\n\nSpecifications applied:\n- REQ-T06-02, criteria 1 to 3: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- I-T06-01, AgentRequest: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n- Repository layout, orchestrator/: docs/specs/03-technical/repository-layout.md\n\nRules (AGENT.md):\n- One class per file. Every file under orchestrator/agent_runs/ starts with `agent_run` (entity-folders).\n- Constants are ClassVar in UPPER_CASE, documented under Attributes.\n- Google docstrings, the banners, a logger stored as self.logger.\n- tier_for and tools_for log their decision at DEBUG; build logs at INFO the task id, the kind and the tier, never the prompt.\nRun `uv run ruff format` on the edited files only.\n\nInterface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs (src/hscaffold/orchestrator/agent_runs/__init__.py, empty).\nModule hscaffold.orchestrator.agent_runs.agent_run_request (src/hscaffold/orchestrator/agent_runs/agent_run_request.py):\nclass AgentRunRequestBuilder, with no base class:\n- KIND_TIERS: ClassVar[Dict[AgentKind, AgentTier]]: PLANNER, REVIEWER and EFFICIENCY_ANALYST map to AgentTier.STRONG; IMPLEMENTER, TEST_WRITER, FRONTEND_IMPLEMENTER, INTEGRATOR, TICKET_WRITER and EXPLAINER to AgentTier.MID; DOC_WRITER, SCRIBE, VERIFIER and RUNNER to AgentTier.LIGHT.\n- READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})\n- READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)\n- EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL)\n- def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__)\n- def tier_for(self, kind: AgentKind) -> AgentTier: returns KIND_TIERS[kind].\n- def tools_for(self, kind: AgentKind) -> List[AgentTool]: returns a new list, READ_ONLY_TOOLS for a kind of READ_ONLY_KINDS and EDITING_TOOLS otherwise, in that order.\n- def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest: returns AgentRequest(task_id=task_id, tier=self.tier_for(kind), prompt=prompt, tools=self.tools_for(kind), worktree=worktree, timeout_s=timeout_s). It does not catch the model's errors, so SEAgentRequestInvalidTaskId, SEAgentRequestInvalidPrompt, SEAgentRequestInvalidWorktree and SEAgentRequestInvalidTimeout (hscaffold.models.agent_runs.requests.exceptions) propagate unchanged.\n\nImports used: AgentKind, AgentTier and AgentTool from hscaffold.models.agent_runs.enums, where AgentKind has the members PLANNER \"planner\", REVIEWER \"reviewer\", EFFICIENCY_ANALYST \"efficiency-analyst\", IMPLEMENTER \"implementer\", TEST_WRITER \"test-writer\", FRONTEND_IMPLEMENTER \"frontend-implementer\", INTEGRATOR \"integrator\", TICKET_WRITER \"ticket-writer\", EXPLAINER \"explainer\", DOC_WRITER \"doc-writer\", SCRIBE \"scribe\", VERIFIER \"verifier\", RUNNER \"runner\". AgentRequest from hscaffold.models.agent_runs.requests.request, with fields task_id, tier, prompt, tools, worktree, timeout_s.\n\nTool neutrality: no Python file under src/hscaffold/orchestrator/ contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, in code, docstrings or comments. None imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool.",
    "done_when": "`uv run pytest tests/orchestrator/agent_runs/test_agent_run_request.py tests/orchestrator/test_tool_neutrality.py -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/orchestrator` and `uv run mypy src` pass.",
    "interface": "Package hscaffold.orchestrator.agent_runs (src/hscaffold/orchestrator/agent_runs/__init__.py, empty).\nModule hscaffold.orchestrator.agent_runs.agent_run_request (src/hscaffold/orchestrator/agent_runs/agent_run_request.py):\nclass AgentRunRequestBuilder, with no base class:\n- KIND_TIERS: ClassVar[Dict[AgentKind, AgentTier]]: PLANNER, REVIEWER and EFFICIENCY_ANALYST map to AgentTier.STRONG; IMPLEMENTER, TEST_WRITER, FRONTEND_IMPLEMENTER, INTEGRATOR, TICKET_WRITER and EXPLAINER to AgentTier.MID; DOC_WRITER, SCRIBE, VERIFIER and RUNNER to AgentTier.LIGHT.\n- READ_ONLY_KINDS: ClassVar[FrozenSet[AgentKind]] = frozenset({AgentKind.PLANNER, AgentKind.REVIEWER})\n- READ_ONLY_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH)\n- EDITING_TOOLS: ClassVar[Tuple[AgentTool, ...]] = (AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL)\n- def __init__(self, logger: Optional[Logger] = None) -> None, which sets self.logger = logger if logger else getLogger(__name__)\n- def tier_for(self, kind: AgentKind) -> AgentTier: returns KIND_TIERS[kind].\n- def tools_for(self, kind: AgentKind) -> List[AgentTool]: returns a new list, READ_ONLY_TOOLS for a kind of READ_ONLY_KINDS and EDITING_TOOLS otherwise, in that order.\n- def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest: returns AgentRequest(task_id=task_id, tier=self.tier_for(kind), prompt=prompt, tools=self.tools_for(kind), worktree=worktree, timeout_s=timeout_s). It does not catch the model's errors, so SEAgentRequestInvalidTaskId, SEAgentRequestInvalidPrompt, SEAgentRequestInvalidWorktree and SEAgentRequestInvalidTimeout (hscaffold.models.agent_runs.requests.exceptions) propagate unchanged.\n\nImports used: AgentKind, AgentTier and AgentTool from hscaffold.models.agent_runs.enums, where AgentKind has the members PLANNER \"planner\", REVIEWER \"reviewer\", EFFICIENCY_ANALYST \"efficiency-analyst\", IMPLEMENTER \"implementer\", TEST_WRITER \"test-writer\", FRONTEND_IMPLEMENTER \"frontend-implementer\", INTEGRATOR \"integrator\", TICKET_WRITER \"ticket-writer\", EXPLAINER \"explainer\", DOC_WRITER \"doc-writer\", SCRIBE \"scribe\", VERIFIER \"verifier\", RUNNER \"runner\". AgentRequest from hscaffold.models.agent_runs.requests.request, with fields task_id, tier, prompt, tools, worktree, timeout_s.\n\nTool neutrality: no Python file under src/hscaffold/orchestrator/ contains, case-insensitively, claude, codex, gemini, cursor, grok or antigravity, in code, docstrings or comments. None imports a module of hscaffold.adapters.ai other than hscaffold.adapters.ai.ai_tool.",
    "wave": 3
  },
  {
    "id": "K11",
    "title": "README of the Cursor adapter: agent runs through `grok -p`",
    "agent": "doc-writer",
    "depends_on": [
      "K07"
    ],
    "files": [
      "src/hscaffold/adapters/ai/cursor/README.md",
      "src/hscaffold/adapters/ai/cursor/.graphify/graph.svg",
      "src/hscaffold/adapters/ai/cursor/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update src/hscaffold/adapters/ai/cursor/README.md for T5.02. The adapter now builds its command-line agent's headless command, `grok -p` with the prompt on stdin and no model or tool option, Proposed until Q9 is answered. The orchestrator runs agents through it when the `grok` executable is installed. When it is not, a run naming Cursor refuses to start and says why, while every file of the tool stays configured. The lacks (structured-output, tiers, tool-limits) are still reported. Keep the shape of the `readme` skill (.claude/skills/readme/, TKT-29) and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/adapters/ai/cursor`.\n\nSpecifications to link:\n- REQ-T05-05: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md\n- Q9: docs/specs/07-questions/q9-cursor-headless-runs.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\nWrite in plain British English, with no em dash. Do not touch src/hscaffold/adapters/ai/README.md, src/hscaffold/adapters/README.md or src/hscaffold/README.md: they are container READMEs that integrate redraws.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/adapters/ai/cursor` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K09",
    "title": "Orchestrator: AgentRunner.run_agent and the agent run errors",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K06",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/orchestrator/agent_runs/agent_run.py",
      "src/hscaffold/orchestrator/agent_runs/exceptions/__init__.py",
      "src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py"
    ],
    "brief": "Implement the orchestrator's run_agent of the agent run contract, through the adapter of whatever AI coding tool it is given. It:\n- checks the tool is there;\n- reports the run's lacks before the start;\n- asks the adapter for the headless command;\n- runs it in its own process group within the request's timeout;\n- reads the answer back with the adapter.\nWhen the tool is missing, has no headless mode or cannot map the tier, the run does not start, and the error names the tool and the fix, with no crash. A timeout stops the whole process group. An unreadable answer is never read as a pass; its retry belongs to T5.24, not here.\n\nThe code names no tool (tests/orchestrator/test_tool_neutrality.py): import only hscaffold.adapters.ai.ai_tool.AiToolAdapter, and write no tool name, even in docstrings. Tests written first are K03's (tests/orchestrator/agent_runs/) and K04's contract suite (tests/contracts/ai_adapters/headless/). Make them pass without changing them; a test you think wrong is reported in blocked_by (TKT-19).\n\nSpecifications applied:\n- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- I-T06-01, run_agent and its errors: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T05-02: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md\n- REQ-T05-03: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md\n- REQ-T05-04: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md\n- REQ-T05-05: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n- Platforms: docs/specs/05-non-functional/platforms.md\n\nRules (AGENT.md):\n- Errors are grouped in exceptions/agent_run_errors.py, base first then sorted, and re-exported by exceptions/__init__.py with a sorted __all__, as src/hscaffold/registry/exceptions/ does.\n- Every raise comes after an ERROR log and keeps its cause (`from error`). Messages follow the exception-and-log-messages skill. Lazy log arguments.\n- Never log a secret, the prompt, stdout or stderr: log type(error).__name__ and lengths.\n- Branch on the platform with sys.platform == \"win32\", so mypy narrows os.killpg.\n- Never call the method run (runnable-lifecycle).\n- Async methods, if any, go after the sync ones.\nRun `uv run ruff format` on the edited files only.\n\nInterface (the tests and the code meet on it): Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.\n- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.\n- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.\n- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.\n\nModule hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):\nclass AgentRunner, with no base class:\n- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})\n- STATUS_KEY: ClassVar[str] = \"status\"\n- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).\n- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:\n  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause \"The <DISPLAY_NAME> executable <executable> was not found.\" and the action \"Install <DISPLAY_NAME> and sign in.\". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.\n  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.\n  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.\n  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding=\"utf-8\", in a new process group (start_new_session=True when sys.platform != \"win32\", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.\n  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.\n  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.\n  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=<datetime.now(timezone.utc) before the start>, ended=<datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.\n  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.\n\nModels used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE \"done\", BLOCKED \"blocked\", FAILED \"failed\"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.\n\nCollaborators the contract suite uses as they are:\n- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.\n- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [<resolved grok executable>, \"-p\"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.",
    "done_when": "`uv run pytest tests/orchestrator tests/contracts/ai_adapters tests/adapters/ai -n 2`, `uv run pytest tests/conventions -n 2`, `uv run ruff check src/hscaffold/orchestrator` and `uv run mypy src` pass.",
    "interface": "Package hscaffold.orchestrator.agent_runs.exceptions. The errors are defined in src/hscaffold/orchestrator/agent_runs/exceptions/agent_run_errors.py and re-exported by exceptions/__init__.py with a sorted __all__. The base comes first, then the others sorted by name:\n- class SEAgentRunError(SEError), with SEError from hscaffold.exceptions: def __init__(self, task_id: str, tool: str, cause: str, action: str) -> None sets self.task_id = task_id.strip() and self.tool = tool.strip(), then calls super().__init__(cause, action). tool is the adapter's DISPLAY_NAME. str(error) holds the cause, which names the tool, and the action, which is the fix.\n- class SEAgentOutputUnreadable(SEAgentRunError): the answer cannot be read.\n- class SEAgentTimeout(SEAgentRunError): the agent ran past timeout_s.\n- class SEAgentUnavailable(SEAgentRunError): the tool is missing, has no headless mode, or cannot map the tier.\n\nModule hscaffold.orchestrator.agent_runs.agent_run (src/hscaffold/orchestrator/agent_runs/agent_run.py):\nclass AgentRunner, with no base class:\n- RUN_CAPABILITIES: ClassVar[FrozenSet[AdapterCapability]] = frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS, AdapterCapability.STRUCTURED_OUTPUT})\n- STATUS_KEY: ClassVar[str] = \"status\"\n- def __init__(self, adapter: AiToolAdapter, logger: Optional[Logger] = None) -> None: sets self.adapter and self.logger = logger if logger else getLogger(__name__).\n- def run_agent(self, request: AgentRequest) -> AgentResult does these steps in order:\n  1. availability = self.adapter.check_available(). Not installed: raise SEAgentUnavailable with the cause \"The <DISPLAY_NAME> executable <executable> was not found.\" and the action \"Install <DISPLAY_NAME> and sign in.\". Installed but availability.headless False: raise SEAgentUnavailable whose cause names DISPLAY_NAME and its lack of a headless mode.\n  2. lacks = [lack for lack in self.adapter.lacks() if lack.capability in RUN_CAPABILITIES]. Each is logged at WARNING, with its capability value and the adapter ID, before the start.\n  3. command = self.adapter.headless_command(request). SEAdapterHeadlessUnavailable or SEAdapterTierUnknown (hscaffold.models.ai_adapters.exceptions) is raised again as SEAgentUnavailable from error, keeping the adapter error's action.\n  4. command.arguments is started with subprocess.Popen: cwd=command.working_folder, env = a copy of os.environ updated with command.environment, stdin, stdout and stderr as pipes, text=True, encoding=\"utf-8\", in a new process group (start_new_session=True when sys.platform != \"win32\", creationflags=subprocess.CREATE_NEW_PROCESS_GROUP on win32). Then communicate(input=command.stdin_text, timeout=request.timeout_s). An OSError at the start raises SEAgentUnavailable. On subprocess.TimeoutExpired, the process group is killed (os.killpg(process.pid, signal.SIGKILL) on POSIX, process.kill() on win32), the process is reaped with communicate(), and SEAgentTimeout is raised naming the tool and timeout_s.\n  5. output = self.adapter.read_output(stdout, stderr, process.returncode). SEAdapterOutputUnreadable is raised again as SEAgentOutputUnreadable from error.\n  6. status = AgentStatus(output.result[STATUS_KEY]) when output.result holds STATUS_KEY with a value of AgentStatus, else AgentStatus.DONE.\n  7. It returns AgentResult(task_id=request.task_id, status=status, output=output, started=<datetime.now(timezone.utc) before the start>, ended=<datetime.now(timezone.utc) after reading>, lacks=lacks) and logs at INFO.\n  It never logs the prompt, the standard output or the error output, and it logs at ERROR just before each raise. Its docstring lists SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable under Raises.\n\nModels used, from hscaffold.models: AgentRequest (agent_runs.requests.request; task_id, tier, prompt, tools, worktree, timeout_s). AgentOutput (agent_runs.outputs.output; text, result: Optional[Dict[str, JsonValue]], tokens). AgentResult (agent_runs.results.result; task_id: str, status: AgentStatus, output: AgentOutput, started: datetime, ended: datetime, lacks: List[Lack] = []). AgentStatus (agent_runs.enums; DONE \"done\", BLOCKED \"blocked\", FAILED \"failed\"). AdapterCapability (ai_adapters.enums). Lack (ai_adapters.lacks.lack). The adapter base is hscaffold.adapters.ai.ai_tool.AiToolAdapter, with ID, DISPLAY_NAME, executable, check_available() -> ToolAvailability(installed, version, headless), lacks() -> List[Lack], headless_command(request) -> HeadlessCommand(arguments, environment, working_folder, stdin_text), and read_output(stdout, stderr, exit_code) -> AgentOutput.\n\nCollaborators the contract suite uses as they are:\n- hscaffold.orchestrator.agent_runs.agent_run_request.AgentRunRequestBuilder: tier_for(kind: AgentKind) -> AgentTier (planner, reviewer and efficiency-analyst strong; implementer, test-writer, frontend-implementer, integrator, ticket-writer and explainer mid; doc-writer, scribe, verifier and runner light). tools_for(kind: AgentKind) -> List[AgentTool] ([read, search] for planner and reviewer, [read, search, edit, write, shell] otherwise). build(task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int) -> AgentRequest.\n- CursorAdapter (hscaffold.adapters.ai.cursor.cursor) builds the arguments [<resolved grok executable>, \"-p\"] with the prompt on stdin, no model and no tool option. It keeps its lacks: structured-output, tiers and tool-limits.",
    "wave": 4
  },
  {
    "id": "K10",
    "title": "README of src/hscaffold/orchestrator/ with its graph",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09"
    ],
    "files": [
      "src/hscaffold/orchestrator/README.md",
      "src/hscaffold/orchestrator/.graphify/graph.svg",
      "src/hscaffold/orchestrator/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Rewrite src/hscaffold/orchestrator/README.md, today a three-line placeholder, in the shape of the root README, following the `readme` skill (.claude/skills/readme/), TKT-29. It needs the header, the sections in order, the prose of how it works, a Mermaid diagram and the graphify graph drawn by `python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/orchestrator`.\n\nWhat the README describes, built by T5.02:\n- agent_runs/: AgentRunRequestBuilder maps an agent kind to its tier and tool limits, with planner and reviewer read-only.\n- AgentRunner.run_agent: availability, lacks, the adapter's headless command, the process group and timeout, the output read back into an AgentResult.\n- The errors SEAgentUnavailable, SEAgentTimeout and SEAgentOutputUnreadable, each naming the tool and the fix.\n- The rule that no orchestrator code names a tool.\nSay what is still to come: the task graph and waves (T5.01), worktrees and hand-offs (T5.03), the journal (T5.04) and the retry (T5.24). Name no tool in any Python file. The README may name the four adapters only as the tools the contract suite covers.\n\nSpecifications to link:\n- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n- Repository layout: docs/specs/03-technical/repository-layout.md\nWrite in plain British English, with no em dash. Do not touch the container READMEs (src/hscaffold/README.md): integrate redraws them.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/orchestrator` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "README of tests/contracts/: the headless contract suite",
    "agent": "doc-writer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "tests/contracts/README.md",
      "tests/contracts/.graphify/graph.svg",
      "tests/contracts/.graphify/GRAPH_REPORT.md"
    ],
    "brief": "Update tests/contracts/README.md for the headless contract suite T5.02 adds in tests/contracts/ai_adapters/headless/.\n- Status note: name T5.02.\n- Business logic:\n  - each of Claude Code, Codex, Gemini CLI and Cursor is run end to end through AgentRunner.run_agent against a stand-in executable;\n  - the command line is checked: `claude -p`, `codex exec`, `gemini -p`, `grok -p`;\n  - so are the model of each tier and the read-only and editing tool limits;\n  - the output is read back, and a malformed answer is refused;\n  - a missing tool is refused before the start, naming the tool and the fix, while Cursor's configuration stays full;\n  - it runs on Windows, macOS and Linux.\n- How it works and the Mermaid diagram: the stand-in (StandInTool), the launcher each fixture writes (a sh script, or a .cmd on Windows), and the two test classes TestHeadlessContract and TestHeadlessUnavailable.\n- Structure tree, Usage and Testing.\nRead the four new files before writing, and redraw the graph with `python3 .claude/scripts/docs/readmes.py graph --folder tests/contracts`. Keep the shape of the `readme` skill (.claude/skills/readme/, TKT-29).\n\nSpecifications to link:\n- REQ-T06-02: docs/specs/03-technical/t06-orchestrator/requirements/req-t06-02-agents-started-through-the-ai-coding-tool-adapter.md\n- I-T06-01: docs/specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md\n- I-T05-01: docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md\n- REQ-T05-02: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md\n- REQ-T05-03: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md\n- REQ-T05-04: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md\n- REQ-T05-05: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md\n- REQ-T05-07: docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md\n- BR-F5-10: docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md\n- UC-F5-04: docs/specs/02-functional/f05-tickets/use-cases/uc-f5-04-run-a-ticket-in-waves.md\n- Platforms: docs/specs/05-non-functional/platforms.md\nWrite in plain British English, with no em dash. Do not touch tests/README.md, a container README that integrate redraws.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder tests/contracts` prints nothing.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
