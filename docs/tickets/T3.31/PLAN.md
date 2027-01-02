# 🎫 T3.31: The common layer for any AI coding tool: `AGENTS.md` and Agent Skills

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T05-11](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md)
- [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-10](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)
- [📏 BR-F7-02: What every session loads stays under its byte budget](../../specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)
- [📜 D46: The scope of V2 and the head-to-head](../../specs/06-decisions/vision/d46-scope-of-v2-and-the-head-to-head.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [🔌 I-T05-01: AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📌 REQ-T05-12](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)
<!-- /ticket:specs -->

## 📑 Summary

T3.31 adds the common layer: `harness.yaml` may name `agents-md` for any AI coding tool with no adapter. `hscaffold upgrade` then writes `AGENTS.md` (with the same rules block as the full adapters, held under 12,000 bytes) and six Agent Skills that call `hscaffold`, all listed in the manifest. `hscaffold doctor` reports each capability the layer cannot give, with what replaces it. When a full adapter of the project writes the same path, the layer leaves that file to it, so the full adapters' files do not change. The layer is found by the adapter lookup and not registered as an entry point, so the wizard, the registry and their tests stay as they are. Tests come first (K01 to K05), then the id, the templates and the adapter in parallel (K06 to K08), then the lookup (K09), the doctor (K10) and the READMEs (K11, K12). The ticket must wait for T5.28, which creates the `conf/` folder the templates live in.

**Changed on 2026-12-18, approved by the person:** the verifier's first round failed on the guard test `tests/extension/registry/test_name_list.py`: the adapter folder `adapter/ai/agent/` made `agent` an adapter name, which the specified pack kind `PackKind.AGENT` of the registry uses. The person chose the folder the ticket graph names: K13 moves the layer, its templates and its contract tests to `adapter/ai/common/`, `conf/templates/adapter/ai/common/` and `tests/contract/ai/common/`, and K14 brings the READMEs, the graphs and the T3.31 row of the roadmap to the same folder. The guard test and `PackKind` stay unchanged.

## 🧐 Assumptions

- The tool id `agents-md` is Proposed in REQ-T05-11 and the page is still waiting for the owner's confirmation of its "(Proposed)" items: it is used as a Proposed name.
- ~~The roadmap row places the code in `src/hscaffold/extension/adapter/ai/agent/md/`, while the ticket graph names `src/hscaffold/extension/adapter/ai/common/`. The roadmap row is followed.~~ Settled by the person on 2026-12-18: the code goes in `src/hscaffold/extension/adapter/ai/common/`, as the ticket graph names, and K14 corrects the roadmap row.
- The roadmap names no page of `05-non-functional/` for this ticket. The only budget is that of BR-F7-02, taken as a business rule, and its default value is T3.04's to record.
- Prerequisite from the ticket graph: T3.02, which renders the rules for the four adapters.
- The ticket waits for T5.28 to be merged. The templates must go in `src/hscaffold/conf/templates/`, the only place the conventions allow Markdown, and T5.28 both creates that folder and holds `src/hscaffold/conf/templates/adapter/ai/`. It also holds `src/hscaffold/conf/README.md` and the README of the lifecycle module. Placing the templates elsewhere would avoid the lock but break T5.28's layout, so the wait is kept.
- One existing test is extended by one line: `test_ai_tool_id_has_its_members_in_order` lists every member of `AiToolId`, so any new id must be added to it. Every other existing test is planned to pass unchanged (D47, criterion 6).
- The id `agents-md`, Proposed in REQ-T05-11, is the one id that stands for every tool with no adapter. Any other unknown id, such as `vim`, is still refused, as an existing test requires.
- The common layer is not registered under the `hscaffold.ai_tools` entry points. Registering it would add a choice to the wizard of `init`, change the numbering of its answers and break existing tests that count the registered tools. A person therefore chooses the layer by writing it in `harness.yaml`, and the wizard does not offer it.
- When a full adapter of the project writes the same path (`AGENTS.md` for Codex, Cursor and Antigravity, some skills for Codex and Antigravity), that file stays the full adapter's, byte for byte, and the common layer does not write it. Beside Cursor or Antigravity, `AGENTS.md` then holds no rules block, as today, since those tools keep their rules elsewhere.
- A full adapter counts as writing at the project scope only when its entry in `ai-tools` has that scope. With `upgrade --scope project` forced on a tool configured for the home folder only, the two may still write the same file and the last one in the configuration wins. This case is not handled.
- The limit of `AGENTS.md` is 12,000 bytes, the source project's limit for the index in BR-F7-02, the smaller of its two limits. The limits of a new project are T3.04's to set. If T3.04 makes them configurable, reading them here is a follow-up. Beyond the limit, the existing renderer leaves rules out and names each one in the file.
- The skills are the six commands the full adapters render today (hscaffold, board, interview, release, ticket-plan, ticket-run). The engine has no board or release command yet, so those two skills look the command up with `hscaffold --help` and say when it is missing. No full catalogue of the commands of REQ-T13-10 exists yet, and this ticket does not create one.
- The skill `ticket-run` names `hscaffold ticket run`, which T5.07 adds and which was not merged when this plan was written.
- The layer exists at the project scope only: no specification gives a home folder that every tool reads.
- ~~The code goes in `src/hscaffold/extension/adapter/ai/agent/md/`.~~ Superseded by the plan change of 2026-12-18: the code goes in `src/hscaffold/extension/adapter/ai/common/`, the folder of the ticket graph, since `agent` is a pack kind of the registry.
- The replacements of the ten lacks are worded from what the layer really writes, as the specification names only hooks, permissions and headless runs as examples. The doctor prints only a lack's message, so each message holds its replacement.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05) | 5 of 5 |
| 2 | [K06](#k06), [K07](#k07), [K08](#k08) | 3 of 3 |
| 3 | [K09](#k09) | 1 of 1 |
| 4 | [K10](#k10) | 1 of 1 |
| 5 | [K11](#k11), [K12](#k12) | 2 of 2 |
| 6 | [K13](#k13) | 1 of 1 |
| 7 | [K14](#k14) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: harness.yaml may name the common layer agents-md | 🧪 test-writer | none | [K06](#k06) |
| 1 | [K02](#k02) Tests: the common layer adapter, its lacks, its rule layout and its reader | 🧪 test-writer | none | [K08](#k08) |
| 1 | [K03](#k03) Tests: the templates of AGENTS.md and of the Agent Skills | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K04](#k04) Tests: the lookup gives the common layer, and an upgrade writes it beside the full adapters | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K05](#k05) Tests: the doctor reports the common layer and each of its lacks | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K06](#k06) Let harness.yaml name agents-md | 🐍 implementer | [K01](#k01) | [K09](#k09) |
| 2 | [K07](#k07) Write the templates of AGENTS.md and of the six Agent Skills | 🐍 implementer | [K03](#k03) | [K09](#k09) |
| 2 | [K08](#k08) Write the common layer adapter, its rule layout and its reader | 🐍 implementer | [K02](#k02) | [K09](#k09) |
| 3 | [K09](#k09) Give the common layer from the lookup, yielding to the full adapters | 🐍 implementer | [K04](#k04), [K06](#k06), [K07](#k07), [K08](#k08) | [K10](#k10), [K11](#k11), [K12](#k12) |
| 4 | [K10](#k10) Report the common layer in the doctor | 🐍 implementer | [K05](#k05), [K09](#k09) | [K11](#k11), [K12](#k12) |
| 5 | [K11](#k11) README of the common layer, and of the templates and configuration it adds to | 📝 doc-writer | [K09](#k09), [K10](#k10) | [K13](#k13) |
| 5 | [K12](#k12) READMEs of the lifecycle module and of the contract tests | 📝 doc-writer | [K09](#k09), [K10](#k10) | [K13](#k13) |
| 6 | [K13](#k13) Move the common layer from adapter/ai/agent/md to adapter/ai/common | 🐍 implementer | [K11](#k11), [K12](#k12) | [K14](#k14) |
| 7 | [K14](#k14) READMEs, graphs and roadmap row of the moved common layer | 📝 doc-writer | [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: harness.yaml may name the common layer agents-md"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the common layer adapter, its lacks, its rule layout and its reader"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the templates of AGENTS.md and of the Agent Skills"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: the lookup gives the common layer, and an upgrade writes it beside the full adapters"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the doctor reports the common layer and each of its lacks"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K06["K06 · 🐍 implementer<br/>Let harness.yaml name agents-md"]:::implementer
    K07["K07 · 🐍 implementer<br/>Write the templates of AGENTS.md and of the six Agent Skills"]:::implementer
    K08["K08 · 🐍 implementer<br/>Write the common layer adapter, its rule layout and its reader"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Give the common layer from the lookup, yielding to the full adapters"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Report the common layer in the doctor"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K11["K11 · 📝 doc-writer<br/>README of the common layer, and of the templates and configuration it adds to"]:::doc_writer
    K12["K12 · 📝 doc-writer<br/>READMEs of the lifecycle module and of the contract tests"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Move the common layer from adapter/ai/agent/md to adapter/ai/common"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K14["K14 · 📝 doc-writer<br/>READMEs, graphs and roadmap row of the moved common layer"]:::doc_writer
  end
  K01 --> K06
  K03 --> K07
  K02 --> K08
  K04 --> K09
  K06 --> K09
  K07 --> K09
  K08 --> K09
  K05 --> K10
  K09 --> K10
  K09 --> K11
  K10 --> K11
  K09 --> K12
  K10 --> K12
  K11 --> K13
  K12 --> K13
  K13 --> K14
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: harness.yaml may name the common layer agents-md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K06](#k06) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/ai/tool/test_enums.py`
- `tests/model/core/config/ai/tool/test_config.py`

**Done when:** `uv run pytest tests/model/core/config/ai/tool --collect-only -q` loads both files, `uv run ruff check tests/model/core/config/ai/tool` passes, and only the new or extended assertions about `agents-md` fail until K06 is in.

**Brief:**

Write the tests of the new id `agents-md` of the `ai-tools` section, before the code exists.

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1 and 6, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Code rules: AGENT.md, 'Tests'.

What to do:
- In tests/model/core/config/ai/tool/test_enums.py, add the one line `("AGENTS_MD", "agents-md")` at the end of the list of members in `test_ai_tool_id_has_its_members_in_order`. This list names every member, so it is the only existing assertion of the repository this ticket extends. Change no other existing test.
- In the same file, add a test that a whole `HarnessConfig` whose `ai-tools` holds `{"id": "agents-md", "scope": "project"}` validates and gives `AiToolId.AGENTS_MD`.
- In tests/model/core/config/ai/tool/test_config.py, add tests: `agents-md` is accepted, with spaces around it too; `vim` is still refused with `SEAiToolConfigInvalidId`; the action of that refusal names `agents-md`. Leave the existing tests as they are, above all the one that asserts the sentence `Use one of: claude-code, codex, gemini, cursor.`.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.ai.tool.enums`:
- `class AiToolId(StrEnum)`, `@unique`, members in this order: CLAUDE_CODE = "claude-code", CODEX = "codex", GEMINI = "gemini", CURSOR = "cursor", ANTIGRAVITY = "antigravity", AGENTS_MD = "agents-md".
- `class AiToolScope(StrEnum)` unchanged.

Module `hscaffold.model.core.config.ai.tool.config`:
- `class AiToolConfig(HarnessSection)` unchanged: fields `id: AiToolId` and `scope: AiToolScope`.
- `validate_id(cls, value: JsonValue) -> JsonValue` raises `SEAiToolConfigInvalidId` (from `hscaffold.model.core.config.ai.tool.exception`) for an unknown id, with the cause `Invalid ai-tools.id: {value!r}.` and the action `Use one of: claude-code, codex, gemini, cursor. For any other tool, use agents-md.`

### <a id="k02"></a>K02: Tests: the common layer adapter, its lacks, its rule layout and its reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/agent/md/test_md.py`
- `tests/contract/ai/agent/md/test_lack.py`
- `tests/contract/ai/agent/md/rule/test_layout.py`
- `tests/contract/ai/agent/md/output/test_output.py`

**Done when:** `uv run ruff check tests/contract/ai/agent` and `uv run ruff format --check tests/contract/ai/agent` pass, and `uv run pytest tests/contract/ai/agent/md -n 2` fails only because `hscaffold.extension.adapter.ai.agent` does not exist yet.

**Brief:**

Write the tests of the common layer adapter `AgentsMdAdapter`, before the code exists.

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Code rules: AGENT.md, 'Tests': one `Test<Subject>` class per file, no `__init__.py`, no mock, coroutines through `asyncio.run`.

Read first: tests/contract/ai/contract.py (the class `AiAdapterContract`), tests/contract/ai/conftest.py (the fixtures `harness_config`, `an_agent_request`, `project_folder`, `home_folder`) and tests/contract/ai/rule/test_layout.py. The conftest parametrises any argument named `adapter_class` over the registered adapters. The common layer is not registered, so never use that argument name: build `AgentsMdAdapter()` yourself.

What to test:
- test_md.py: every `check_*` method of `AiAdapterContract` passes on the adapter; the exact (kind, path, template) list of `files()` at the project scope; the global scope refused with `SEAdapterScopeUnsupported`; `templates()` gives one template per file, in the same order, with paths under the folder of the interface (compare paths only, K07 writes the files); after `leave(["AGENTS.md"])` the file is gone from `files()` and `rule_layout()` is `None`, while the skills stay; after `leave` with a skill's path only that skill is gone; a second `leave([])` gives every file back.
- test_lack.py: the capabilities of `lacks()` are exactly every `AdapterCapability` but `INSTRUCTIONS` and `SKILLS`, each once; `capability_gaps()` is empty; every lack has a non-empty replacement that is found inside its message (`hscaffold doctor` prints only the message); `headless_command` raises `SEAdapterHeadlessUnavailable`; `model_for_tier` raises `SEAdapterTierUnknown`.
- rule/test_layout.py: `TOOL_ID` is the adapter's `ID`, `PATH` is `AGENTS.md`, `BYTES_MAX` is 12000, placing a block twice equals placing it once, an existing text is kept, a text of 12,000 bytes fits and one of 12,001 does not, counted in UTF-8 bytes.
- output/test_output.py: `read` raises `SEAdapterOutputUnreadable` with exit code 0 and with exit code 1, and the error quotes nothing of the output.

Interface (the tests and the code meet on it): Package `hscaffold.extension.adapter.ai.agent.md` (folder src/hscaffold/extension/adapter/ai/agent/md/).

Module `hscaffold.extension.adapter.ai.agent.md.md`:
`class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])`, on `hscaffold.extension.adapter.ai.tool.AiToolAdapter`:
- `ID = "agents-md"`, `DISPLAY_NAME = "AGENTS.md and Agent Skills"`, `EXECUTABLE = "agents-md"` (no such program exists: the layer starts none), `CAPABILITIES = frozenset({AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS})`, no `CATALOG_PROVIDER`, empty `TIER_MODELS`.
- `GLOBAL_ROOT = None`; `PROJECT_KINDS = (FileKind.INSTRUCTIONS, FileKind.SKILL)`; `TOOL_FOLDERS = {}`; `INSTRUCTIONS_FILE = "AGENTS.md"`; `SKILLS_FOLDER = ".agents/skills"`.
- `SKILL_NAMES: ClassVar[Tuple[str, ...]] = ("hscaffold", "board", "interview", "release", "ticket-plan", "ticket-run")`.
- `INSTRUCTION_PATHS = ("AGENTS.md",)`; `INSTRUCTION_GLOBS = ((".agents/skills", "*/SKILL.md"),)`.
- `FORBIDDEN_ACTIONS = ("git-commit", "git-merge", "git-rebase", "git-stash", "git-reset", "git-push")`.
- `LACKS`: one row (capability, replacement, message) for each of AGENTS, COMMANDS, HOOKS, PERMISSIONS, HEADLESS, TIERS, TOOL_LIMITS, STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT. The replacement text is part of the message.
- `left_paths: FrozenSet[str]`, empty at construction; `output_reader: AgentsMdOutputReader`.
- `def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None`.
- `files(config, AiToolScope.PROJECT)` gives, in order: (INSTRUCTIONS, `AGENTS.md`, template `agents-md-instructions`), then for each name of `SKILL_NAMES` (SKILL, `.agents/skills/<name>/SKILL.md`, template `agents-md-skill-<name>`), template version `"1"`, `repository_only` False, without the paths of `left_paths`.
- `def leave(self, paths: Iterable[str]) -> None`: replaces `left_paths`, the paths a full adapter of the project writes.
- `def rule_layout(self) -> Optional[RuleLayout]`: a new `AgentsMdRuleLayout`, or `None` when `AGENTS.md` is in `left_paths`.
- `def templates(self) -> List[Template]`: one `hscaffold.model.core.file.template.template.Template` per template id, version `"1"`, whatever `left_paths` holds, with the paths `AGENTS.md` and `skills/<name>/SKILL.md` below `src/hscaffold/conf/templates/adapter/ai/agent/md/`.
- Inherited and unchanged: `files(config, AiToolScope.GLOBAL)` raises `SEAdapterScopeUnsupported`, `headless_command` raises `SEAdapterHeadlessUnavailable`, `model_for_tier` raises `SEAdapterTierUnknown`, all from `hscaffold.model.extension.adapter.ai.exception`.

Module `hscaffold.extension.adapter.ai.agent.md.rule.layout`:
`class AgentsMdRuleLayout(RuleLayout)`, on `hscaffold.extension.adapter.ai.layout.RuleLayout`: `TOOL_ID = "agents-md"`, `PATH = "AGENTS.md"`, `BYTES_MAX: ClassVar[Optional[int]] = 12000`, `_frame(block: str) -> str` gives the block unchanged.

Module `hscaffold.extension.adapter.ai.agent.md.output.output`:
`class AgentsMdOutputReader(AgentOutputReader[str])`, on `hscaffold.extension.adapter.ai.output.AgentOutputReader`: `ADAPTER_ID = "agents-md"`, `DISPLAY_NAME = "AGENTS.md and Agent Skills"`; `read(stdout: str, stderr: str, exit_code: int) -> AgentOutput` always raises `SEAdapterOutputUnreadable`.

### <a id="k03"></a>K03: Tests: the templates of AGENTS.md and of the Agent Skills

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/agent/md/test_skill.py`

**Done when:** `uv run pytest tests/contract/ai/agent/md/test_skill.py --collect-only -q` loads, `uv run ruff check tests/contract/ai/agent/md/test_skill.py` passes, and the tests fail only because the template files do not exist yet.

**Brief:**

Write the tests of the template files of the common layer, before they exist.

Specifications: REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), criteria 2 and 3, and REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1 and 4. Code rules: AGENT.md, 'Tests': one class, here `TestAgentSkills`.

Read the files of the folder through `AppConfigFile().templates("adapter", "ai", "agent", "md")` of `hscaffold.core.config.app.file`, never through the adapter, which another task writes.

What to test:
- The folder holds exactly the seven files of the interface and no script or other file.
- Each SKILL.md starts with a front matter that `yaml.safe_load` reads, holding exactly `name`, equal to its folder's name, and a non-empty `description`. Read the text as it is: the placeholder `{{ project.name }}` is inside a quoted or plain string.
- Each SKILL.md has at least one command in backticks that starts with `hscaffold`, and no fenced code block holding a script (no `#!`, no `import `, no `def `).
- The commands named by the interface for `interview`, `ticket-plan` and `ticket-run` are in their files.
- No SKILL.md tells the agent to pass `--yes` by itself.
- No file names a product: none of the words claude, codex, gemini, cursor, antigravity, grok, whatever the case.
- `AGENTS.md` names `{{ project.name }}`, `.agents/skills/` and `hscaffold`, lists the Git actions kept for a person (commit, merge, rebase, stash, reset, push), asks to run the project's format and check commands before the work ends, and does not hold the marker `hscaffold:rules:start`, which the rules renderer adds.

Interface (the tests and the code meet on it): No Python module. Folder src/hscaffold/conf/templates/adapter/ai/agent/md/, with exactly these files:
- `AGENTS.md`: the instructions, template id `agents-md-instructions`.
- `skills/hscaffold/SKILL.md`, id `agents-md-skill-hscaffold`: runs `hscaffold --help`, then the command the work needs.
- `skills/board/SKILL.md`, id `agents-md-skill-board`: finds the board command with `hscaffold --help` and runs it, and says so when this version has none.
- `skills/interview/SKILL.md`, id `agents-md-skill-interview`: runs `hscaffold interview` when `docs/INTERVIEW.md` does not exist, then holds the interview.
- `skills/release/SKILL.md`, id `agents-md-skill-release`: finds the release command with `hscaffold --help` and runs it, and says so when this version has none.
- `skills/ticket-plan/SKILL.md`, id `agents-md-skill-ticket-plan`: runs `hscaffold ticket plan <ID>`.
- `skills/ticket-run/SKILL.md`, id `agents-md-skill-ticket-run`: runs `hscaffold ticket run <ID>`.
The front matter of each SKILL.md holds exactly `name` (its folder's name) and `description`. The only placeholder used is `{{ project.name }}`.

### <a id="k04"></a>K04: Tests: the lookup gives the common layer, and an upgrade writes it beside the full adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/lookup/test_common_layer.py`
- `tests/contract/ai/agent/md/test_upgrade.py`

**Done when:** `uv run ruff check tests/extension/adapter/lookup/test_common_layer.py tests/contract/ai/agent/md/test_upgrade.py` passes, and `uv run pytest tests/extension/adapter/lookup/test_common_layer.py tests/contract/ai/agent/md/test_upgrade.py -n 2` fails only because the common layer does not exist yet.

**Brief:**

Write the tests of the common layer from `harness.yaml` to the manifest, before the code exists.

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1, 2, 5 and 6; BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Code rules: AGENT.md, 'Tests': one class per file, `TestCommonLayerLookup` and `TestCommonLayerUpgrade`.

Read first: tests/extension/adapter/lookup/test_lookup.py, tests/module/lifecycle/fixed_lookup.py, tests/module/lifecycle/upgrade/rule/test_rules.py (rendering with `ScopeRender` and `StepFiles`), tests/module/lifecycle/command/test_upgrade.py (running the command in a temporary project and home) and tests/module/rule/render/test_render.py (a project with its own rules in its index).

test_common_layer.py:
- `ai_tools` gives an `AgentsMdAdapter` for `agents-md`, even with a `Registry(paths=[<empty folder>])` that holds no tool, while `claude-code` with that registry still raises `SERegistryUnknownNameError`.
- `Registry().names(RegistryKind.AI_TOOL)` does not hold `agents-md`.
- The adapters stay in the order of the configuration.
- With `codex` at the project scope, before or after it, the common layer leaves every path Codex writes: no path is in both `files()`.
- With `antigravity` at the global scope only and the common layer at the project scope, the common layer keeps `AGENTS.md`, for `ai_tools(config, PROJECT, None)` and for `ai_tools(config, PROJECT, PROJECT)`.
- A configuration without `agents-md` gives the same adapters as before.

test_upgrade.py:
- `hscaffold upgrade --yes` in a temporary project whose harness.yaml names only `agents-md` exits 0, writes `AGENTS.md` and the six skills, and lists the seven in `.hscaffold/manifest.json` for the tool `agents-md`. A second run changes nothing.
- The lines of the rules block of `AGENTS.md` are those `RuleRender().lines(config, root)` gives, the same lines as in the `AGENTS.md` of a project that uses `codex`.
- With several hundred own rules in the index, `AGENTS.md` stays within 12,000 bytes, and the block says how many rules were left out and names them.
- For each of claude-code, codex, gemini, cursor and antigravity at the project scope: every file rendered for the tool alone has the same bytes and the same manifest tool once `agents-md` is added to `ai-tools`, before it and after it. Check it with `ScopeRender` and with the steps of `init` (`StepFiles.render_harness` for each adapter of the lookup, in order).

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.lookup.lookup`, class `AdapterLookup`, signatures unchanged:
- `def _ai_tool(self, tool_id: str) -> AiToolAdapter`: for `AiToolId.AGENTS_MD.value` (`"agents-md"`) gives a new `AgentsMdAdapter()` without asking the registry. Every other id goes through the registry as before and raises what it raised (`SERegistryUnknownNameError`, `SELookupAdapterInvalidError`).
- `def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`: same adapters, same order. When the list holds an `AgentsMdAdapter`, it calls `leave(paths)` on it with the path of every file the other listed adapters write at `scope`, counting only the adapters whose entry in `ai-tools` has that `scope` and that declare it. Without one, nothing else is computed.

Used from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = "agents-md"`, the project scope only, `left_paths: FrozenSet[str]`, `def leave(self, paths: Iterable[str]) -> None` (replaces `left_paths`), `files()` without the left paths, `rule_layout()` that is `None` when `AGENTS.md` is left, and a rule layout with `BYTES_MAX = 12000`.

Files written at the project scope: `AGENTS.md` (template `agents-md-instructions`) and `.agents/skills/<name>/SKILL.md` (template `agents-md-skill-<name>`) for hscaffold, board, interview, release, ticket-plan and ticket-run.

Unchanged and used: `ScopeRender(scope_root, scope).render(config)` of `hscaffold.module.lifecycle.upgrade.render.render`, `StepFiles(engine_version, lookup).render_harness(config, adapter, scope, scope_root)` of `hscaffold.module.setup.generation.step.file.file`, `RuleRender().lines(config, project_root)` of `hscaffold.module.rule.render.render`. `AiToolId.AGENTS_MD = "agents-md"` is in `hscaffold.model.core.config.ai.tool.enums`.

### <a id="k05"></a>K05: Tests: the doctor reports the common layer and each of its lacks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/doctor/layer/test_layer.py`

**Done when:** `uv run ruff check tests/module/lifecycle/doctor/layer` passes, and `uv run pytest tests/module/lifecycle/doctor/layer -n 2` fails only because the common layer does not exist yet.

**Brief:**

Write the tests of the doctor report for the common layer, before the code exists.

Specifications: REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 3 and 9, and REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criterion 3. Code rules: AGENT.md, 'Tests'. The folder tests/module/lifecycle/doctor/ already holds five Python files, so the test has the sub-folder `layer/`, with one class `TestDoctorCommonLayer`.

Read first: tests/module/lifecycle/doctor/helpers.py (`a_doctor`, `install`, `held_registry`, `HARNESS_YAML`), tests/module/lifecycle/doctor/conftest.py (the fixture `roots`, which the sub-folder inherits) and tests/module/lifecycle/doctor/test_health.py. `install` writes `claude-code` as the tool of each file, so build the manifest of these tests with `Generation` and `ManagedFile` entries whose tool is `agents-md`. Give the doctor a `FixedLookup({"agents-md": AgentsMdAdapter()}, ...)` with `held_registry`, so that no real Git host is called, and change no existing helper.

What to test, with a harness.yaml that names `agents-md` at the project scope:
- One `ok` check with the subject `agents-md` and the detail `common layer, <n> managed files`, n being the number of manifest entries of the tool.
- No check says `not installed on this machine`.
- One `warn` check per lack of the adapter, in the order of `lacks()`, whose detail is the lack's message. Each replacement is in the printed report (compare with the white space collapsed, as the console may wrap lines).
- The exit code is the one a full adapter with the same number of lacks gives.
- With `claude-code` (the `EchoAdapter` of the helpers), the report is as before: `installed 1.0.0, <n> managed files`.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor(LifecycleFlow)`, constructor and public methods unchanged:
- `async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]`: for an adapter that is an `AgentsMdAdapter`, the first check is `DoctorCheck(section=<section of the scope>, status=CheckStatus.OK, subject="agents-md", detail=f"common layer, {count} managed files")`, and `check_available()` is not called, since the layer has no program to find. Then one `CheckStatus.WARN` check per lack with `detail=lack.message`, as for every adapter.
- Every other adapter is reported as before.

Used from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = "agents-md"`, a constructor `(executable: Optional[str] = None, logger: Optional[Logger] = None)`, and `lacks() -> List[Lack]`, ten lacks whose `replacement` is part of their `message`.

### <a id="k06"></a>K06: Let harness.yaml name agents-md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/ai/tool/enums.py`
- `src/hscaffold/model/core/config/ai/tool/config.py`

**Done when:** `uv run pytest tests/model/core/config/ai/tool tests/convention -n 2`, `uv run mypy src/hscaffold/model/core/config/ai/tool` and `uv run ruff check src/hscaffold/model/core/config/ai/tool` pass.

**Brief:**

Add the id `agents-md` to the AI tools `harness.yaml` can name: the common layer for any tool that has no adapter.

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), where the id is Proposed, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that does not name it behaves as today. Code rules: AGENT.md, 'Data and enums' and 'Pydantic models': models never log.

What to do:
- Add the member `AGENTS_MD`, last, to `AiToolId`, with its line under `Attributes:` saying that it is the common layer, `AGENTS.md` and Agent Skills, for any tool with no adapter.
- In `validate_id`, change only the action of the refusal to the text of the interface. An existing test asserts its first sentence, which must stay as it is.
- Change nothing else, and do not edit the tests.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.ai.tool.enums`:
- `class AiToolId(StrEnum)`, `@unique`, members in this order: CLAUDE_CODE = "claude-code", CODEX = "codex", GEMINI = "gemini", CURSOR = "cursor", ANTIGRAVITY = "antigravity", AGENTS_MD = "agents-md".
- `class AiToolScope(StrEnum)` unchanged.

Module `hscaffold.model.core.config.ai.tool.config`:
- `class AiToolConfig(HarnessSection)` unchanged: fields `id: AiToolId` and `scope: AiToolScope`.
- `validate_id(cls, value: JsonValue) -> JsonValue` raises `SEAiToolConfigInvalidId` (from `hscaffold.model.core.config.ai.tool.exception`) for an unknown id, with the cause `Invalid ai-tools.id: {value!r}.` and the action `Use one of: claude-code, codex, gemini, cursor. For any other tool, use agents-md.`

### <a id="k07"></a>K07: Write the templates of AGENTS.md and of the six Agent Skills

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/templates/adapter/ai/agent/md/AGENTS.md`
- `src/hscaffold/conf/templates/adapter/ai/agent/md/skills/hscaffold/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/agent/md/skills/board/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/agent/md/skills/interview/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/agent/md/skills/release/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/agent/md/skills/ticket-plan/SKILL.md`
- `src/hscaffold/conf/templates/adapter/ai/agent/md/skills/ticket-run/SKILL.md`

**Done when:** `uv run pytest tests/contract/ai/agent/md/test_skill.py tests/convention -n 2` passes.

**Brief:**

Write the seven template files of the common layer. They are read by any AI coding tool that reads `AGENTS.md` or Agent Skills, so they name no product.

Specifications: REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): a skill runs the command, passes its arguments through and shows its output, its exit code deciding whether it reports a failure; a confirmation is asked in the chat. REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criterion 4: never a copied script. BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md): `AGENTS.md` is loaded by every session, so keep this template under 1,500 bytes.

Models to follow, read-only: src/hscaffold/conf/templates/adapter/ai/codex/AGENTS.md, src/hscaffold/conf/templates/adapter/ai/codex/skills/interview/SKILL.md, and the skills of src/hscaffold/conf/templates/adapter/ai/antigravity/skills/. The six skills are the commands the full adapters render today.

What to write:
- `AGENTS.md`: the project's name, that the harness manages the file and that a change goes through `.hscaffold/overrides/`, that the skills are in `.agents/skills/` and call `hscaffold`, that commit, merge, rebase, stash, reset and push are kept for a person, and that the session runs the project's format and check commands before it ends its work. The last two points are what the lacks `permissions`, `tool-limits` and `hooks` name as their replacement. Do not write the rules block or its markers: the engine adds it after the text.
- The skills, as in the interface. Each runs the command in the project's folder, shows its output as it is, reports a failure when the exit code is not 0, and asks the person in the chat before anything that asks for a confirmation.
- The interview skill keeps the rules of the model above on how to ask, how to record and what not to do.
- `board` and `release` have no command in this version of the engine: the skill looks it up with `hscaffold --help` and says plainly when it is not there. Never invent a command name.

Plain British English, no em dash.

Interface (the tests and the code meet on it): No Python module. Folder src/hscaffold/conf/templates/adapter/ai/agent/md/, with exactly these files:
- `AGENTS.md`: the instructions, template id `agents-md-instructions`.
- `skills/hscaffold/SKILL.md`, id `agents-md-skill-hscaffold`: runs `hscaffold --help`, then the command the work needs.
- `skills/board/SKILL.md`, id `agents-md-skill-board`: finds the board command with `hscaffold --help` and runs it, and says so when this version has none.
- `skills/interview/SKILL.md`, id `agents-md-skill-interview`: runs `hscaffold interview` when `docs/INTERVIEW.md` does not exist, then holds the interview.
- `skills/release/SKILL.md`, id `agents-md-skill-release`: finds the release command with `hscaffold --help` and runs it, and says so when this version has none.
- `skills/ticket-plan/SKILL.md`, id `agents-md-skill-ticket-plan`: runs `hscaffold ticket plan <ID>`.
- `skills/ticket-run/SKILL.md`, id `agents-md-skill-ticket-run`: runs `hscaffold ticket run <ID>`.
The front matter of each SKILL.md holds exactly `name` (its folder's name) and `description`. The only placeholder used is `{{ project.name }}`.

### <a id="k08"></a>K08: Write the common layer adapter, its rule layout and its reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/agent/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/md.py`
- `src/hscaffold/extension/adapter/ai/agent/md/rule/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/rule/layout.py`
- `src/hscaffold/extension/adapter/ai/agent/md/output/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/output/output.py`

**Done when:** `uv run pytest tests/contract/ai/agent/md/test_md.py tests/contract/ai/agent/md/test_lack.py tests/contract/ai/agent/md/rule tests/contract/ai/agent/md/output tests/convention -n 2`, `uv run mypy src/hscaffold/extension/adapter/ai/agent` and `uv run ruff check src/hscaffold/extension/adapter/ai/agent` pass.

**Brief:**

Write `AgentsMdAdapter`, the common layer for any AI coding tool with no adapter. It says what to write and where, and writes nothing itself.

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), the layout of docs/specs/03-technical/repository-layout.md. Code rules: AGENT.md, its first section above all (a package imports no other adapter, loggers stored by each class, Google docstrings with every attribute listed).

Model to follow: src/hscaffold/extension/adapter/ai/codex/codex.py and src/hscaffold/extension/adapter/ai/codex/rule/layout.py. Read them, never import them.

What to do:
- Build the files from a private list of (kind, name, template id, template file), as `CodexAdapter._entries` does, with `_templates` and `templates()` reading it. `templates()` takes its folder from `_templates_folder()`, so no section of `app.yaml` is needed.
- Override `_files` to call the base and drop the paths of `left_paths`. Override `rule_layout` as in the interface. `leave` replaces the set and logs how many paths were left at DEBUG.
- `_target_path` covers the two kinds and raises `self._unsupported(kind, scope)` for the others.
- `_headless_command` is abstract in the base, which refuses before it is reached: log at ERROR and raise `SEAdapterHeadlessUnavailable` with the id, a cause and an action.
- The reader's `_parse` logs at ERROR and raises `self._unreadable(...)`, saying that the common layer runs no agent. `_text` gives the payload.
- The lacks, each with the message `<what the layer does not give> <replacement>`. Replacements: agents, `The session does the work itself, following the skills in .agents/skills/.`; commands, `Skills in .agents/skills/ replace the commands.`; hooks, `AGENTS.md asks the session to run the project's format and check commands before it ends its work.`; permissions, `AGENTS.md lists the actions kept for a person, and the tool's own approval questions stay in force.`; headless, `The skills are run from the tool's chat, and a ticket run needs a tool with a full adapter.`; tiers, `The model chosen in the tool is used for every tier.`; tool-limits, `AGENTS.md lists what an agent never does.`; structured-output, `No run is started, so no answer is read.`; reasoning-levels, `The tool's own default reasoning is used.`; turn-limit, `No run is started, so there are no turns to limit.`
- Do not register the class in pyproject.toml: the lookup finds it (task K09).

Interface (the tests and the code meet on it): Package `hscaffold.extension.adapter.ai.agent.md` (folder src/hscaffold/extension/adapter/ai/agent/md/).

Module `hscaffold.extension.adapter.ai.agent.md.md`:
`class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])`, on `hscaffold.extension.adapter.ai.tool.AiToolAdapter`:
- `ID = "agents-md"`, `DISPLAY_NAME = "AGENTS.md and Agent Skills"`, `EXECUTABLE = "agents-md"` (no such program exists: the layer starts none), `CAPABILITIES = frozenset({AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS})`, no `CATALOG_PROVIDER`, empty `TIER_MODELS`.
- `GLOBAL_ROOT = None`; `PROJECT_KINDS = (FileKind.INSTRUCTIONS, FileKind.SKILL)`; `TOOL_FOLDERS = {}`; `INSTRUCTIONS_FILE = "AGENTS.md"`; `SKILLS_FOLDER = ".agents/skills"`.
- `SKILL_NAMES: ClassVar[Tuple[str, ...]] = ("hscaffold", "board", "interview", "release", "ticket-plan", "ticket-run")`.
- `INSTRUCTION_PATHS = ("AGENTS.md",)`; `INSTRUCTION_GLOBS = ((".agents/skills", "*/SKILL.md"),)`.
- `FORBIDDEN_ACTIONS = ("git-commit", "git-merge", "git-rebase", "git-stash", "git-reset", "git-push")`.
- `LACKS`: one row (capability, replacement, message) for each of AGENTS, COMMANDS, HOOKS, PERMISSIONS, HEADLESS, TIERS, TOOL_LIMITS, STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT. The replacement text is part of the message.
- `left_paths: FrozenSet[str]`, empty at construction; `output_reader: AgentsMdOutputReader`.
- `def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None`.
- `files(config, AiToolScope.PROJECT)` gives, in order: (INSTRUCTIONS, `AGENTS.md`, template `agents-md-instructions`), then for each name of `SKILL_NAMES` (SKILL, `.agents/skills/<name>/SKILL.md`, template `agents-md-skill-<name>`), template version `"1"`, `repository_only` False, without the paths of `left_paths`.
- `def leave(self, paths: Iterable[str]) -> None`: replaces `left_paths`, the paths a full adapter of the project writes.
- `def rule_layout(self) -> Optional[RuleLayout]`: a new `AgentsMdRuleLayout`, or `None` when `AGENTS.md` is in `left_paths`.
- `def templates(self) -> List[Template]`: one `hscaffold.model.core.file.template.template.Template` per template id, version `"1"`, whatever `left_paths` holds, with the paths `AGENTS.md` and `skills/<name>/SKILL.md` below `src/hscaffold/conf/templates/adapter/ai/agent/md/`.
- Inherited and unchanged: `files(config, AiToolScope.GLOBAL)` raises `SEAdapterScopeUnsupported`, `headless_command` raises `SEAdapterHeadlessUnavailable`, `model_for_tier` raises `SEAdapterTierUnknown`, all from `hscaffold.model.extension.adapter.ai.exception`.

Module `hscaffold.extension.adapter.ai.agent.md.rule.layout`:
`class AgentsMdRuleLayout(RuleLayout)`, on `hscaffold.extension.adapter.ai.layout.RuleLayout`: `TOOL_ID = "agents-md"`, `PATH = "AGENTS.md"`, `BYTES_MAX: ClassVar[Optional[int]] = 12000`, `_frame(block: str) -> str` gives the block unchanged.

Module `hscaffold.extension.adapter.ai.agent.md.output.output`:
`class AgentsMdOutputReader(AgentOutputReader[str])`, on `hscaffold.extension.adapter.ai.output.AgentOutputReader`: `ADAPTER_ID = "agents-md"`, `DISPLAY_NAME = "AGENTS.md and Agent Skills"`; `read(stdout: str, stderr: str, exit_code: int) -> AgentOutput` always raises `SEAdapterOutputUnreadable`.

### <a id="k09"></a>K09: Give the common layer from the lookup, yielding to the full adapters

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K06](#k06), [K07](#k07), [K08](#k08) | [K10](#k10), [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/lookup/lookup.py`

**Done when:** `uv run pytest tests/extension/adapter/lookup tests/contract/ai tests/module/lifecycle/upgrade tests/module/setup/generation tests/module/setup/wizard tests/convention -n 2`, `uv run mypy src/hscaffold/extension/adapter/lookup` and `uv run ruff check src/hscaffold/extension/adapter/lookup` pass.

**Brief:**

Make `AdapterLookup` give the common layer for the id `agents-md`, and make the layer leave to a full adapter the files both would write.

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1, 5 and 6, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Code rules: AGENT.md (a docstring on private methods too, logs at the level that applies).

Why here: `ScopeRender` (src/hscaffold/module/lifecycle/upgrade/render/render.py), `StepFiles` (src/hscaffold/module/setup/generation/step/file/file.py), the summary and the sequence of `init` all take their adapters from `ai_tools`, so one change covers `upgrade` and `init` and none of them changes. The wizard reads the registry, where the layer is not listed, so it shows what it shows today.

What to do:
- In `_ai_tool`, give `AgentsMdAdapter()` for `AiToolId.AGENTS_MD.value`, and leave the rest as it is.
- Add one private helper, called by `ai_tools` only when the list holds an `AgentsMdAdapter`. It collects the paths of `files(config, scope)` of the other adapters and gives them to `leave`. It counts only the tools whose entry has that very `scope`, since `ScopeRender` and `StepFiles` also ask for every tool with `chosen` set, and a tool installed only in the home folder must not take the project's `AGENTS.md`. It skips an adapter that does not declare the scope.
- Keep the order of the configuration: the summary of `init` pairs the adapters with the entries by position.
- Update the `Notes:` of the class, which say that the lookup names no adapter: the common layer is the one exception, as it serves the tools that have none.

Interface (the tests and the code meet on it): Module `hscaffold.extension.adapter.lookup.lookup`, class `AdapterLookup`, signatures unchanged:
- `def _ai_tool(self, tool_id: str) -> AiToolAdapter`: for `AiToolId.AGENTS_MD.value` (`"agents-md"`) gives a new `AgentsMdAdapter()` without asking the registry. Every other id goes through the registry as before and raises what it raised (`SERegistryUnknownNameError`, `SELookupAdapterInvalidError`).
- `def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`: same adapters, same order. When the list holds an `AgentsMdAdapter`, it calls `leave(paths)` on it with the path of every file the other listed adapters write at `scope`, counting only the adapters whose entry in `ai-tools` has that `scope` and that declare it. Without one, nothing else is computed.

Used from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = "agents-md"`, the project scope only, `left_paths: FrozenSet[str]`, `def leave(self, paths: Iterable[str]) -> None` (replaces `left_paths`), `files()` without the left paths, `rule_layout()` that is `None` when `AGENTS.md` is left, and a rule layout with `BYTES_MAX = 12000`.

Files written at the project scope: `AGENTS.md` (template `agents-md-instructions`) and `.agents/skills/<name>/SKILL.md` (template `agents-md-skill-<name>`) for hscaffold, board, interview, release, ticket-plan and ticket-run.

Unchanged and used: `ScopeRender(scope_root, scope).render(config)` of `hscaffold.module.lifecycle.upgrade.render.render`, `StepFiles(engine_version, lookup).render_harness(config, adapter, scope, scope_root)` of `hscaffold.module.setup.generation.step.file.file`, `RuleRender().lines(config, project_root)` of `hscaffold.module.rule.render.render`. `AiToolId.AGENTS_MD = "agents-md"` is in `hscaffold.model.core.config.ai.tool.enums`.

### <a id="k10"></a>K10: Report the common layer in the doctor

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K09](#k09) | [K11](#k11), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/doctor/doctor.py`

**Done when:** `uv run pytest tests/module/lifecycle tests/convention -n 2`, `uv run mypy src/hscaffold/module/lifecycle/doctor` and `uv run ruff check src/hscaffold/module/lifecycle/doctor` pass.

**Brief:**

Make `hscaffold doctor` report the common layer truthfully.

Specifications: REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 3 and 9, REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criterion 3, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the report of every other adapter keeps its words and its exit code. Code rules: AGENT.md.

Today `_tool_checks` asks each adapter for its program. The layer has none, so the doctor would warn that `agents-md` is `not installed on this machine`, which is false and hides the number of its files.

What to do: in `_tool_checks`, give an `AgentsMdAdapter` the check of the interface in place of the availability check. The loop that prints one warning per lack stays as it is: the messages of the layer already say what replaces each capability. Update the docstring. Change no other method.

Interface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor(LifecycleFlow)`, constructor and public methods unchanged:
- `async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]`: for an adapter that is an `AgentsMdAdapter`, the first check is `DoctorCheck(section=<section of the scope>, status=CheckStatus.OK, subject="agents-md", detail=f"common layer, {count} managed files")`, and `check_available()` is not called, since the layer has no program to find. Then one `CheckStatus.WARN` check per lack with `detail=lack.message`, as for every adapter.
- Every other adapter is reported as before.

Used from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = "agents-md"`, a constructor `(executable: Optional[str] = None, logger: Optional[Logger] = None)`, and `lacks() -> List[Lack]`, ten lacks whose `replacement` is part of their `message`.

### <a id="k11"></a>K11: README of the common layer, and of the templates and configuration it adds to

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/agent/md/README.md`
- `src/hscaffold/extension/adapter/ai/agent/md/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/agent/md`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.

**Brief:**

Write the README of the new package and update the READMEs of the two folders the ticket adds to, then redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md, and the `readme` skill in .claude/skills/readme/).

Specifications to link: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).

- src/hscaffold/extension/adapter/ai/agent/md/README.md is new. Follow the shape of src/hscaffold/extension/adapter/ai/codex/README.md. Explain, from the code as it is: how a project names `agents-md` in `ai-tools`, the seven files and their templates, the table of the ten lacks with what replaces each, the limit of 12,000 bytes and how the block names the rules left out, why the layer leaves a path to a full adapter and how `AdapterLookup` tells it which, and why it is not in the registry. A Mermaid diagram shows the way from `harness.yaml` to the manifest.
- src/hscaffold/conf/README.md: add the template folder `templates/adapter/ai/agent/md/` where the other adapters' folders are described.
- src/hscaffold/model/core/config/README.md: add `agents-md` where the ids of the AI tools are listed.

Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. State only what the code does, in plain British English, with no em dash. The README of the container folder src/hscaffold/extension/adapter/ai belongs to no task: if a check asks for a row about the new package there, report it in `blocked_by` and do not edit it.

### <a id="k12"></a>K12: READMEs of the lifecycle module and of the contract tests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K09](#k09), [K10](#k10) | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`
- `src/hscaffold/module/lifecycle/.graphify/`
- `tests/contract/README.md`
- `tests/contract/.graphify/`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` print nothing.

**Brief:**

Update two READMEs to what the ticket changed, then redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md, and the `readme` skill in .claude/skills/readme/).

Specifications to link: REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md).

- src/hscaffold/module/lifecycle/README.md, the part about the doctor: the line `common layer, <n> managed files` for `agents-md` in place of the search for a program, then one warning per lack, whose message says what replaces it. In the part about the upgrade, one sentence: a path that both a full adapter and the common layer would write stays the full adapter's.
- tests/contract/README.md: the new folder tests/contract/ai/agent/md/ in the structure, and what its tests prove: the contract suite on a layer that is not registered, its files and lacks, the skills that call `hscaffold`, the byte limit, and the files of the five full adapters unchanged beside it.

Read the code and the tests first and state only what they do. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.

### <a id="k13"></a>K13: Move the common layer from adapter/ai/agent/md to adapter/ai/common

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K11](#k11), [K12](#k12) | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/agent/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/md.py`
- `src/hscaffold/extension/adapter/ai/agent/md/output/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/output/output.py`
- `src/hscaffold/extension/adapter/ai/agent/md/rule/__init__.py`
- `src/hscaffold/extension/adapter/ai/agent/md/rule/layout.py`
- `src/hscaffold/extension/adapter/ai/common/__init__.py`
- `src/hscaffold/extension/adapter/ai/common/md.py`
- `src/hscaffold/extension/adapter/ai/common/output/__init__.py`
- `src/hscaffold/extension/adapter/ai/common/output/output.py`
- `src/hscaffold/extension/adapter/ai/common/rule/__init__.py`
- `src/hscaffold/extension/adapter/ai/common/rule/layout.py`
- `tests/contract/ai/agent/md/test_md.py`
- `tests/contract/ai/agent/md/test_lack.py`
- `tests/contract/ai/agent/md/test_skill.py`
- `tests/contract/ai/agent/md/test_upgrade.py`
- `tests/contract/ai/agent/md/output/test_output.py`
- `tests/contract/ai/agent/md/rule/test_layout.py`
- `tests/contract/ai/common/test_md.py`
- `tests/contract/ai/common/test_lack.py`
- `tests/contract/ai/common/test_skill.py`
- `tests/contract/ai/common/test_upgrade.py`
- `tests/contract/ai/common/output/test_output.py`
- `tests/contract/ai/common/rule/test_layout.py`
- `src/hscaffold/conf/templates/adapter/ai/agent/`
- `src/hscaffold/conf/templates/adapter/ai/common/`
- `src/hscaffold/extension/adapter/lookup/lookup.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`
- `tests/extension/adapter/lookup/test_common_layer.py`
- `tests/module/lifecycle/doctor/layer/test_layer.py`

**Done when:** `uv run pytest tests/contract/ai tests/extension tests/module/lifecycle tests/convention -n 2` passes, with `tests/extension/registry/test_name_list.py` unchanged. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/extension/adapter tests/contract/ai` pass.

**Brief:**

Move the common layer, its templates and its contract tests to the folder the ticket graph names, as the pinned interface below says. This is a move: no behaviour, class name, message or test assertion changes, but the module paths and the template folder.

Why this task: the approved plan change of 2026-12-18. The verifier's first round failed on the guard test `tests/extension/registry/test_name_list.py::TestNameList::test_the_registry_code_holds_no_name_of_a_pack_or_an_adapter`: the adapter folder `src/hscaffold/extension/adapter/ai/agent/` made `agent` an adapter name, and the specified pack kind `PackKind.AGENT = "agent"` of `src/hscaffold/model/extension/registry/source/enums.py` uses it. The person chose the folder the ticket graph names, `adapter/ai/common/`. **Never edit the guard test, never add an exemption to it, and never change `PackKind`.**

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the layout of docs/specs/03-technical/repository-layout.md. Follow AGENT.md: absolute imports at the top, every import under its group comment.

1. Move the seven source files of src/hscaffold/extension/adapter/ai/agent/ to src/hscaffold/extension/adapter/ai/common/ (md/md.py becomes common/md.py, md/rule/ and md/output/ become common/rule/ and common/output/). Delete src/hscaffold/extension/adapter/ai/agent/ with its __init__.py files and its __pycache__. Leave its README.md and .graphify/ to K14.
2. Move src/hscaffold/conf/templates/adapter/ai/agent/md/ to src/hscaffold/conf/templates/adapter/ai/common/, file by file, and delete the old folder.
3. Move tests/contract/ai/agent/md/ to tests/contract/ai/common/, keeping each file's name and sub-folder, and delete the old folder.
4. Update every import and every path of the old folders in the files this task owns: lookup.py, doctor.py, the two tests outside the moved folder, and the moved tests (their template paths too).
5. Run `grep -rn "adapter.ai.agent\|ai/agent/md\|contract/ai/agent" src tests`: it must print nothing outside README files.
6. Run `uv run pytest tests/extension/registry/test_name_list.py -n 2`: it must pass with no change to it.

Interface (the tests and the code meet on it):
Package hscaffold.extension.adapter.ai.common (moved from hscaffold.extension.adapter.ai.agent.md, which is removed with hscaffold.extension.adapter.ai.agent):
- Module hscaffold.extension.adapter.ai.common.md (was ...ai.agent.md.md): class AgentsMdAdapter, unchanged in name, ID ("agents-md"), constructor and behaviour.
- Module hscaffold.extension.adapter.ai.common.rule.layout (was ...ai.agent.md.rule.layout), unchanged.
- Module hscaffold.extension.adapter.ai.common.output.output (was ...ai.agent.md.output.output): AgentsMdOutputReader, unchanged.
- Its templates move from src/hscaffold/conf/templates/adapter/ai/agent/md/ to src/hscaffold/conf/templates/adapter/ai/common/ (the template folder follows the module path), with the same files: AGENTS.md and skills/&lt;name>/SKILL.md.
- Its contract tests move from tests/contract/ai/agent/md/ to tests/contract/ai/common/, with the same file names below it.
- Every import of the old modules (src/hscaffold/extension/adapter/lookup/lookup.py, src/hscaffold/module/lifecycle/doctor/doctor.py, tests/extension/adapter/lookup/test_common_layer.py, tests/module/lifecycle/doctor/layer/test_layer.py and the moved tests) names the new ones. No name, class or message changes otherwise.

### <a id="k14"></a>K14: READMEs, graphs and roadmap row of the moved common layer

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/agent/md/README.md`
- `src/hscaffold/extension/adapter/ai/agent/md/.graphify/`
- `src/hscaffold/extension/adapter/ai/common/README.md`
- `src/hscaffold/extension/adapter/ai/common/.graphify/`
- `src/hscaffold/conf/README.md`
- `src/hscaffold/conf/.graphify/`
- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/model/core/config/.graphify/`
- `tests/contract/README.md`
- `docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md`
- `src/hscaffold/extension/adapter/ai/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/common`, the same for `src/hscaffold/conf` and `src/hscaffold/model/core/config` print nothing, and `grep -rn "ai/agent/md" src tests docs/specs` prints nothing.

**Brief:**

Bring the documentation up to date with the move of the common layer to src/hscaffold/extension/adapter/ai/common/ (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill.

Why this task: the approved plan change of 2026-12-18. The verifier's first round failed on the guard test `tests/extension/registry/test_name_list.py::TestNameList::test_the_registry_code_holds_no_name_of_a_pack_or_an_adapter`: the adapter folder `src/hscaffold/extension/adapter/ai/agent/` made `agent` an adapter name, and the specified pack kind `PackKind.AGENT = "agent"` of `src/hscaffold/model/extension/registry/source/enums.py` uses it. The person chose the folder the ticket graph names, `adapter/ai/common/`. **Never edit the guard test, never add an exemption to it, and never change `PackKind`.**

Specifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the layout of docs/specs/03-technical/repository-layout.md.

1. Move src/hscaffold/extension/adapter/ai/agent/md/README.md to src/hscaffold/extension/adapter/ai/common/README.md, change every path and module name in it to the new ones, delete the old README and its .graphify/ folder (and the then empty agent/ folders), and redraw the graph of the new folder.
2. In src/hscaffold/conf/README.md, src/hscaffold/model/core/config/README.md and tests/contract/README.md, replace each path of the old folders (`adapter/ai/agent/md`, `contract/ai/agent/md`) by the new one. Redraw the graphs of conf and model/core/config.
3. In docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md, on the row of T3.31 only, replace `src/hscaffold/extension/adapter/ai/agent/md/`, `tests/contract/ai/agent/md/` by `src/hscaffold/extension/adapter/ai/common/`, `tests/contract/ai/common/`, which the ticket graph names. Change nothing else on that page.
Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: harness.yaml may name the common layer agents-md",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/ai/tool/test_enums.py",
      "tests/model/core/config/ai/tool/test_config.py"
    ],
    "brief": "Write the tests of the new id `agents-md` of the `ai-tools` section, before the code exists.\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1 and 6, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Code rules: AGENT.md, 'Tests'.\n\nWhat to do:\n- In tests/model/core/config/ai/tool/test_enums.py, add the one line `(\"AGENTS_MD\", \"agents-md\")` at the end of the list of members in `test_ai_tool_id_has_its_members_in_order`. This list names every member, so it is the only existing assertion of the repository this ticket extends. Change no other existing test.\n- In the same file, add a test that a whole `HarnessConfig` whose `ai-tools` holds `{\"id\": \"agents-md\", \"scope\": \"project\"}` validates and gives `AiToolId.AGENTS_MD`.\n- In tests/model/core/config/ai/tool/test_config.py, add tests: `agents-md` is accepted, with spaces around it too; `vim` is still refused with `SEAiToolConfigInvalidId`; the action of that refusal names `agents-md`. Leave the existing tests as they are, above all the one that asserts the sentence `Use one of: claude-code, codex, gemini, cursor.`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.ai.tool.enums`:\n- `class AiToolId(StrEnum)`, `@unique`, members in this order: CLAUDE_CODE = \"claude-code\", CODEX = \"codex\", GEMINI = \"gemini\", CURSOR = \"cursor\", ANTIGRAVITY = \"antigravity\", AGENTS_MD = \"agents-md\".\n- `class AiToolScope(StrEnum)` unchanged.\n\nModule `hscaffold.model.core.config.ai.tool.config`:\n- `class AiToolConfig(HarnessSection)` unchanged: fields `id: AiToolId` and `scope: AiToolScope`.\n- `validate_id(cls, value: JsonValue) -> JsonValue` raises `SEAiToolConfigInvalidId` (from `hscaffold.model.core.config.ai.tool.exception`) for an unknown id, with the cause `Invalid ai-tools.id: {value!r}.` and the action `Use one of: claude-code, codex, gemini, cursor. For any other tool, use agents-md.`",
    "done_when": "`uv run pytest tests/model/core/config/ai/tool --collect-only -q` loads both files, `uv run ruff check tests/model/core/config/ai/tool` passes, and only the new or extended assertions about `agents-md` fail until K06 is in.",
    "interface": "Module `hscaffold.model.core.config.ai.tool.enums`:\n- `class AiToolId(StrEnum)`, `@unique`, members in this order: CLAUDE_CODE = \"claude-code\", CODEX = \"codex\", GEMINI = \"gemini\", CURSOR = \"cursor\", ANTIGRAVITY = \"antigravity\", AGENTS_MD = \"agents-md\".\n- `class AiToolScope(StrEnum)` unchanged.\n\nModule `hscaffold.model.core.config.ai.tool.config`:\n- `class AiToolConfig(HarnessSection)` unchanged: fields `id: AiToolId` and `scope: AiToolScope`.\n- `validate_id(cls, value: JsonValue) -> JsonValue` raises `SEAiToolConfigInvalidId` (from `hscaffold.model.core.config.ai.tool.exception`) for an unknown id, with the cause `Invalid ai-tools.id: {value!r}.` and the action `Use one of: claude-code, codex, gemini, cursor. For any other tool, use agents-md.`",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the common layer adapter, its lacks, its rule layout and its reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/agent/md/test_md.py",
      "tests/contract/ai/agent/md/test_lack.py",
      "tests/contract/ai/agent/md/rule/test_layout.py",
      "tests/contract/ai/agent/md/output/test_output.py"
    ],
    "brief": "Write the tests of the common layer adapter `AgentsMdAdapter`, before the code exists.\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md). Code rules: AGENT.md, 'Tests': one `Test<Subject>` class per file, no `__init__.py`, no mock, coroutines through `asyncio.run`.\n\nRead first: tests/contract/ai/contract.py (the class `AiAdapterContract`), tests/contract/ai/conftest.py (the fixtures `harness_config`, `an_agent_request`, `project_folder`, `home_folder`) and tests/contract/ai/rule/test_layout.py. The conftest parametrises any argument named `adapter_class` over the registered adapters. The common layer is not registered, so never use that argument name: build `AgentsMdAdapter()` yourself.\n\nWhat to test:\n- test_md.py: every `check_*` method of `AiAdapterContract` passes on the adapter; the exact (kind, path, template) list of `files()` at the project scope; the global scope refused with `SEAdapterScopeUnsupported`; `templates()` gives one template per file, in the same order, with paths under the folder of the interface (compare paths only, K07 writes the files); after `leave([\"AGENTS.md\"])` the file is gone from `files()` and `rule_layout()` is `None`, while the skills stay; after `leave` with a skill's path only that skill is gone; a second `leave([])` gives every file back.\n- test_lack.py: the capabilities of `lacks()` are exactly every `AdapterCapability` but `INSTRUCTIONS` and `SKILLS`, each once; `capability_gaps()` is empty; every lack has a non-empty replacement that is found inside its message (`hscaffold doctor` prints only the message); `headless_command` raises `SEAdapterHeadlessUnavailable`; `model_for_tier` raises `SEAdapterTierUnknown`.\n- rule/test_layout.py: `TOOL_ID` is the adapter's `ID`, `PATH` is `AGENTS.md`, `BYTES_MAX` is 12000, placing a block twice equals placing it once, an existing text is kept, a text of 12,000 bytes fits and one of 12,001 does not, counted in UTF-8 bytes.\n- output/test_output.py: `read` raises `SEAdapterOutputUnreadable` with exit code 0 and with exit code 1, and the error quotes nothing of the output.\n\nInterface (the tests and the code meet on it): Package `hscaffold.extension.adapter.ai.agent.md` (folder src/hscaffold/extension/adapter/ai/agent/md/).\n\nModule `hscaffold.extension.adapter.ai.agent.md.md`:\n`class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])`, on `hscaffold.extension.adapter.ai.tool.AiToolAdapter`:\n- `ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`, `EXECUTABLE = \"agents-md\"` (no such program exists: the layer starts none), `CAPABILITIES = frozenset({AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS})`, no `CATALOG_PROVIDER`, empty `TIER_MODELS`.\n- `GLOBAL_ROOT = None`; `PROJECT_KINDS = (FileKind.INSTRUCTIONS, FileKind.SKILL)`; `TOOL_FOLDERS = {}`; `INSTRUCTIONS_FILE = \"AGENTS.md\"`; `SKILLS_FOLDER = \".agents/skills\"`.\n- `SKILL_NAMES: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"interview\", \"release\", \"ticket-plan\", \"ticket-run\")`.\n- `INSTRUCTION_PATHS = (\"AGENTS.md\",)`; `INSTRUCTION_GLOBS = ((\".agents/skills\", \"*/SKILL.md\"),)`.\n- `FORBIDDEN_ACTIONS = (\"git-commit\", \"git-merge\", \"git-rebase\", \"git-stash\", \"git-reset\", \"git-push\")`.\n- `LACKS`: one row (capability, replacement, message) for each of AGENTS, COMMANDS, HOOKS, PERMISSIONS, HEADLESS, TIERS, TOOL_LIMITS, STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT. The replacement text is part of the message.\n- `left_paths: FrozenSet[str]`, empty at construction; `output_reader: AgentsMdOutputReader`.\n- `def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None`.\n- `files(config, AiToolScope.PROJECT)` gives, in order: (INSTRUCTIONS, `AGENTS.md`, template `agents-md-instructions`), then for each name of `SKILL_NAMES` (SKILL, `.agents/skills/<name>/SKILL.md`, template `agents-md-skill-<name>`), template version `\"1\"`, `repository_only` False, without the paths of `left_paths`.\n- `def leave(self, paths: Iterable[str]) -> None`: replaces `left_paths`, the paths a full adapter of the project writes.\n- `def rule_layout(self) -> Optional[RuleLayout]`: a new `AgentsMdRuleLayout`, or `None` when `AGENTS.md` is in `left_paths`.\n- `def templates(self) -> List[Template]`: one `hscaffold.model.core.file.template.template.Template` per template id, version `\"1\"`, whatever `left_paths` holds, with the paths `AGENTS.md` and `skills/<name>/SKILL.md` below `src/hscaffold/conf/templates/adapter/ai/agent/md/`.\n- Inherited and unchanged: `files(config, AiToolScope.GLOBAL)` raises `SEAdapterScopeUnsupported`, `headless_command` raises `SEAdapterHeadlessUnavailable`, `model_for_tier` raises `SEAdapterTierUnknown`, all from `hscaffold.model.extension.adapter.ai.exception`.\n\nModule `hscaffold.extension.adapter.ai.agent.md.rule.layout`:\n`class AgentsMdRuleLayout(RuleLayout)`, on `hscaffold.extension.adapter.ai.layout.RuleLayout`: `TOOL_ID = \"agents-md\"`, `PATH = \"AGENTS.md\"`, `BYTES_MAX: ClassVar[Optional[int]] = 12000`, `_frame(block: str) -> str` gives the block unchanged.\n\nModule `hscaffold.extension.adapter.ai.agent.md.output.output`:\n`class AgentsMdOutputReader(AgentOutputReader[str])`, on `hscaffold.extension.adapter.ai.output.AgentOutputReader`: `ADAPTER_ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`; `read(stdout: str, stderr: str, exit_code: int) -> AgentOutput` always raises `SEAdapterOutputUnreadable`.",
    "done_when": "`uv run ruff check tests/contract/ai/agent` and `uv run ruff format --check tests/contract/ai/agent` pass, and `uv run pytest tests/contract/ai/agent/md -n 2` fails only because `hscaffold.extension.adapter.ai.agent` does not exist yet.",
    "interface": "Package `hscaffold.extension.adapter.ai.agent.md` (folder src/hscaffold/extension/adapter/ai/agent/md/).\n\nModule `hscaffold.extension.adapter.ai.agent.md.md`:\n`class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])`, on `hscaffold.extension.adapter.ai.tool.AiToolAdapter`:\n- `ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`, `EXECUTABLE = \"agents-md\"` (no such program exists: the layer starts none), `CAPABILITIES = frozenset({AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS})`, no `CATALOG_PROVIDER`, empty `TIER_MODELS`.\n- `GLOBAL_ROOT = None`; `PROJECT_KINDS = (FileKind.INSTRUCTIONS, FileKind.SKILL)`; `TOOL_FOLDERS = {}`; `INSTRUCTIONS_FILE = \"AGENTS.md\"`; `SKILLS_FOLDER = \".agents/skills\"`.\n- `SKILL_NAMES: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"interview\", \"release\", \"ticket-plan\", \"ticket-run\")`.\n- `INSTRUCTION_PATHS = (\"AGENTS.md\",)`; `INSTRUCTION_GLOBS = ((\".agents/skills\", \"*/SKILL.md\"),)`.\n- `FORBIDDEN_ACTIONS = (\"git-commit\", \"git-merge\", \"git-rebase\", \"git-stash\", \"git-reset\", \"git-push\")`.\n- `LACKS`: one row (capability, replacement, message) for each of AGENTS, COMMANDS, HOOKS, PERMISSIONS, HEADLESS, TIERS, TOOL_LIMITS, STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT. The replacement text is part of the message.\n- `left_paths: FrozenSet[str]`, empty at construction; `output_reader: AgentsMdOutputReader`.\n- `def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None`.\n- `files(config, AiToolScope.PROJECT)` gives, in order: (INSTRUCTIONS, `AGENTS.md`, template `agents-md-instructions`), then for each name of `SKILL_NAMES` (SKILL, `.agents/skills/<name>/SKILL.md`, template `agents-md-skill-<name>`), template version `\"1\"`, `repository_only` False, without the paths of `left_paths`.\n- `def leave(self, paths: Iterable[str]) -> None`: replaces `left_paths`, the paths a full adapter of the project writes.\n- `def rule_layout(self) -> Optional[RuleLayout]`: a new `AgentsMdRuleLayout`, or `None` when `AGENTS.md` is in `left_paths`.\n- `def templates(self) -> List[Template]`: one `hscaffold.model.core.file.template.template.Template` per template id, version `\"1\"`, whatever `left_paths` holds, with the paths `AGENTS.md` and `skills/<name>/SKILL.md` below `src/hscaffold/conf/templates/adapter/ai/agent/md/`.\n- Inherited and unchanged: `files(config, AiToolScope.GLOBAL)` raises `SEAdapterScopeUnsupported`, `headless_command` raises `SEAdapterHeadlessUnavailable`, `model_for_tier` raises `SEAdapterTierUnknown`, all from `hscaffold.model.extension.adapter.ai.exception`.\n\nModule `hscaffold.extension.adapter.ai.agent.md.rule.layout`:\n`class AgentsMdRuleLayout(RuleLayout)`, on `hscaffold.extension.adapter.ai.layout.RuleLayout`: `TOOL_ID = \"agents-md\"`, `PATH = \"AGENTS.md\"`, `BYTES_MAX: ClassVar[Optional[int]] = 12000`, `_frame(block: str) -> str` gives the block unchanged.\n\nModule `hscaffold.extension.adapter.ai.agent.md.output.output`:\n`class AgentsMdOutputReader(AgentOutputReader[str])`, on `hscaffold.extension.adapter.ai.output.AgentOutputReader`: `ADAPTER_ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`; `read(stdout: str, stderr: str, exit_code: int) -> AgentOutput` always raises `SEAdapterOutputUnreadable`.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the templates of AGENTS.md and of the Agent Skills",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/agent/md/test_skill.py"
    ],
    "brief": "Write the tests of the template files of the common layer, before they exist.\n\nSpecifications: REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), criteria 2 and 3, and REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1 and 4. Code rules: AGENT.md, 'Tests': one class, here `TestAgentSkills`.\n\nRead the files of the folder through `AppConfigFile().templates(\"adapter\", \"ai\", \"agent\", \"md\")` of `hscaffold.core.config.app.file`, never through the adapter, which another task writes.\n\nWhat to test:\n- The folder holds exactly the seven files of the interface and no script or other file.\n- Each SKILL.md starts with a front matter that `yaml.safe_load` reads, holding exactly `name`, equal to its folder's name, and a non-empty `description`. Read the text as it is: the placeholder `{{ project.name }}` is inside a quoted or plain string.\n- Each SKILL.md has at least one command in backticks that starts with `hscaffold`, and no fenced code block holding a script (no `#!`, no `import `, no `def `).\n- The commands named by the interface for `interview`, `ticket-plan` and `ticket-run` are in their files.\n- No SKILL.md tells the agent to pass `--yes` by itself.\n- No file names a product: none of the words claude, codex, gemini, cursor, antigravity, grok, whatever the case.\n- `AGENTS.md` names `{{ project.name }}`, `.agents/skills/` and `hscaffold`, lists the Git actions kept for a person (commit, merge, rebase, stash, reset, push), asks to run the project's format and check commands before the work ends, and does not hold the marker `hscaffold:rules:start`, which the rules renderer adds.\n\nInterface (the tests and the code meet on it): No Python module. Folder src/hscaffold/conf/templates/adapter/ai/agent/md/, with exactly these files:\n- `AGENTS.md`: the instructions, template id `agents-md-instructions`.\n- `skills/hscaffold/SKILL.md`, id `agents-md-skill-hscaffold`: runs `hscaffold --help`, then the command the work needs.\n- `skills/board/SKILL.md`, id `agents-md-skill-board`: finds the board command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/interview/SKILL.md`, id `agents-md-skill-interview`: runs `hscaffold interview` when `docs/INTERVIEW.md` does not exist, then holds the interview.\n- `skills/release/SKILL.md`, id `agents-md-skill-release`: finds the release command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/ticket-plan/SKILL.md`, id `agents-md-skill-ticket-plan`: runs `hscaffold ticket plan <ID>`.\n- `skills/ticket-run/SKILL.md`, id `agents-md-skill-ticket-run`: runs `hscaffold ticket run <ID>`.\nThe front matter of each SKILL.md holds exactly `name` (its folder's name) and `description`. The only placeholder used is `{{ project.name }}`.",
    "done_when": "`uv run pytest tests/contract/ai/agent/md/test_skill.py --collect-only -q` loads, `uv run ruff check tests/contract/ai/agent/md/test_skill.py` passes, and the tests fail only because the template files do not exist yet.",
    "interface": "No Python module. Folder src/hscaffold/conf/templates/adapter/ai/agent/md/, with exactly these files:\n- `AGENTS.md`: the instructions, template id `agents-md-instructions`.\n- `skills/hscaffold/SKILL.md`, id `agents-md-skill-hscaffold`: runs `hscaffold --help`, then the command the work needs.\n- `skills/board/SKILL.md`, id `agents-md-skill-board`: finds the board command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/interview/SKILL.md`, id `agents-md-skill-interview`: runs `hscaffold interview` when `docs/INTERVIEW.md` does not exist, then holds the interview.\n- `skills/release/SKILL.md`, id `agents-md-skill-release`: finds the release command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/ticket-plan/SKILL.md`, id `agents-md-skill-ticket-plan`: runs `hscaffold ticket plan <ID>`.\n- `skills/ticket-run/SKILL.md`, id `agents-md-skill-ticket-run`: runs `hscaffold ticket run <ID>`.\nThe front matter of each SKILL.md holds exactly `name` (its folder's name) and `description`. The only placeholder used is `{{ project.name }}`.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: the lookup gives the common layer, and an upgrade writes it beside the full adapters",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/lookup/test_common_layer.py",
      "tests/contract/ai/agent/md/test_upgrade.py"
    ],
    "brief": "Write the tests of the common layer from `harness.yaml` to the manifest, before the code exists.\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1, 2, 5 and 6; BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Code rules: AGENT.md, 'Tests': one class per file, `TestCommonLayerLookup` and `TestCommonLayerUpgrade`.\n\nRead first: tests/extension/adapter/lookup/test_lookup.py, tests/module/lifecycle/fixed_lookup.py, tests/module/lifecycle/upgrade/rule/test_rules.py (rendering with `ScopeRender` and `StepFiles`), tests/module/lifecycle/command/test_upgrade.py (running the command in a temporary project and home) and tests/module/rule/render/test_render.py (a project with its own rules in its index).\n\ntest_common_layer.py:\n- `ai_tools` gives an `AgentsMdAdapter` for `agents-md`, even with a `Registry(paths=[<empty folder>])` that holds no tool, while `claude-code` with that registry still raises `SERegistryUnknownNameError`.\n- `Registry().names(RegistryKind.AI_TOOL)` does not hold `agents-md`.\n- The adapters stay in the order of the configuration.\n- With `codex` at the project scope, before or after it, the common layer leaves every path Codex writes: no path is in both `files()`.\n- With `antigravity` at the global scope only and the common layer at the project scope, the common layer keeps `AGENTS.md`, for `ai_tools(config, PROJECT, None)` and for `ai_tools(config, PROJECT, PROJECT)`.\n- A configuration without `agents-md` gives the same adapters as before.\n\ntest_upgrade.py:\n- `hscaffold upgrade --yes` in a temporary project whose harness.yaml names only `agents-md` exits 0, writes `AGENTS.md` and the six skills, and lists the seven in `.hscaffold/manifest.json` for the tool `agents-md`. A second run changes nothing.\n- The lines of the rules block of `AGENTS.md` are those `RuleRender().lines(config, root)` gives, the same lines as in the `AGENTS.md` of a project that uses `codex`.\n- With several hundred own rules in the index, `AGENTS.md` stays within 12,000 bytes, and the block says how many rules were left out and names them.\n- For each of claude-code, codex, gemini, cursor and antigravity at the project scope: every file rendered for the tool alone has the same bytes and the same manifest tool once `agents-md` is added to `ai-tools`, before it and after it. Check it with `ScopeRender` and with the steps of `init` (`StepFiles.render_harness` for each adapter of the lookup, in order).\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.lookup.lookup`, class `AdapterLookup`, signatures unchanged:\n- `def _ai_tool(self, tool_id: str) -> AiToolAdapter`: for `AiToolId.AGENTS_MD.value` (`\"agents-md\"`) gives a new `AgentsMdAdapter()` without asking the registry. Every other id goes through the registry as before and raises what it raised (`SERegistryUnknownNameError`, `SELookupAdapterInvalidError`).\n- `def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`: same adapters, same order. When the list holds an `AgentsMdAdapter`, it calls `leave(paths)` on it with the path of every file the other listed adapters write at `scope`, counting only the adapters whose entry in `ai-tools` has that `scope` and that declare it. Without one, nothing else is computed.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, the project scope only, `left_paths: FrozenSet[str]`, `def leave(self, paths: Iterable[str]) -> None` (replaces `left_paths`), `files()` without the left paths, `rule_layout()` that is `None` when `AGENTS.md` is left, and a rule layout with `BYTES_MAX = 12000`.\n\nFiles written at the project scope: `AGENTS.md` (template `agents-md-instructions`) and `.agents/skills/<name>/SKILL.md` (template `agents-md-skill-<name>`) for hscaffold, board, interview, release, ticket-plan and ticket-run.\n\nUnchanged and used: `ScopeRender(scope_root, scope).render(config)` of `hscaffold.module.lifecycle.upgrade.render.render`, `StepFiles(engine_version, lookup).render_harness(config, adapter, scope, scope_root)` of `hscaffold.module.setup.generation.step.file.file`, `RuleRender().lines(config, project_root)` of `hscaffold.module.rule.render.render`. `AiToolId.AGENTS_MD = \"agents-md\"` is in `hscaffold.model.core.config.ai.tool.enums`.",
    "done_when": "`uv run ruff check tests/extension/adapter/lookup/test_common_layer.py tests/contract/ai/agent/md/test_upgrade.py` passes, and `uv run pytest tests/extension/adapter/lookup/test_common_layer.py tests/contract/ai/agent/md/test_upgrade.py -n 2` fails only because the common layer does not exist yet.",
    "interface": "Module `hscaffold.extension.adapter.lookup.lookup`, class `AdapterLookup`, signatures unchanged:\n- `def _ai_tool(self, tool_id: str) -> AiToolAdapter`: for `AiToolId.AGENTS_MD.value` (`\"agents-md\"`) gives a new `AgentsMdAdapter()` without asking the registry. Every other id goes through the registry as before and raises what it raised (`SERegistryUnknownNameError`, `SELookupAdapterInvalidError`).\n- `def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`: same adapters, same order. When the list holds an `AgentsMdAdapter`, it calls `leave(paths)` on it with the path of every file the other listed adapters write at `scope`, counting only the adapters whose entry in `ai-tools` has that `scope` and that declare it. Without one, nothing else is computed.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, the project scope only, `left_paths: FrozenSet[str]`, `def leave(self, paths: Iterable[str]) -> None` (replaces `left_paths`), `files()` without the left paths, `rule_layout()` that is `None` when `AGENTS.md` is left, and a rule layout with `BYTES_MAX = 12000`.\n\nFiles written at the project scope: `AGENTS.md` (template `agents-md-instructions`) and `.agents/skills/<name>/SKILL.md` (template `agents-md-skill-<name>`) for hscaffold, board, interview, release, ticket-plan and ticket-run.\n\nUnchanged and used: `ScopeRender(scope_root, scope).render(config)` of `hscaffold.module.lifecycle.upgrade.render.render`, `StepFiles(engine_version, lookup).render_harness(config, adapter, scope, scope_root)` of `hscaffold.module.setup.generation.step.file.file`, `RuleRender().lines(config, project_root)` of `hscaffold.module.rule.render.render`. `AiToolId.AGENTS_MD = \"agents-md\"` is in `hscaffold.model.core.config.ai.tool.enums`.",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the doctor reports the common layer and each of its lacks",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/doctor/layer/test_layer.py"
    ],
    "brief": "Write the tests of the doctor report for the common layer, before the code exists.\n\nSpecifications: REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 3 and 9, and REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criterion 3. Code rules: AGENT.md, 'Tests'. The folder tests/module/lifecycle/doctor/ already holds five Python files, so the test has the sub-folder `layer/`, with one class `TestDoctorCommonLayer`.\n\nRead first: tests/module/lifecycle/doctor/helpers.py (`a_doctor`, `install`, `held_registry`, `HARNESS_YAML`), tests/module/lifecycle/doctor/conftest.py (the fixture `roots`, which the sub-folder inherits) and tests/module/lifecycle/doctor/test_health.py. `install` writes `claude-code` as the tool of each file, so build the manifest of these tests with `Generation` and `ManagedFile` entries whose tool is `agents-md`. Give the doctor a `FixedLookup({\"agents-md\": AgentsMdAdapter()}, ...)` with `held_registry`, so that no real Git host is called, and change no existing helper.\n\nWhat to test, with a harness.yaml that names `agents-md` at the project scope:\n- One `ok` check with the subject `agents-md` and the detail `common layer, <n> managed files`, n being the number of manifest entries of the tool.\n- No check says `not installed on this machine`.\n- One `warn` check per lack of the adapter, in the order of `lacks()`, whose detail is the lack's message. Each replacement is in the printed report (compare with the white space collapsed, as the console may wrap lines).\n- The exit code is the one a full adapter with the same number of lacks gives.\n- With `claude-code` (the `EchoAdapter` of the helpers), the report is as before: `installed 1.0.0, <n> managed files`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor(LifecycleFlow)`, constructor and public methods unchanged:\n- `async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]`: for an adapter that is an `AgentsMdAdapter`, the first check is `DoctorCheck(section=<section of the scope>, status=CheckStatus.OK, subject=\"agents-md\", detail=f\"common layer, {count} managed files\")`, and `check_available()` is not called, since the layer has no program to find. Then one `CheckStatus.WARN` check per lack with `detail=lack.message`, as for every adapter.\n- Every other adapter is reported as before.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, a constructor `(executable: Optional[str] = None, logger: Optional[Logger] = None)`, and `lacks() -> List[Lack]`, ten lacks whose `replacement` is part of their `message`.",
    "done_when": "`uv run ruff check tests/module/lifecycle/doctor/layer` passes, and `uv run pytest tests/module/lifecycle/doctor/layer -n 2` fails only because the common layer does not exist yet.",
    "interface": "Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor(LifecycleFlow)`, constructor and public methods unchanged:\n- `async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]`: for an adapter that is an `AgentsMdAdapter`, the first check is `DoctorCheck(section=<section of the scope>, status=CheckStatus.OK, subject=\"agents-md\", detail=f\"common layer, {count} managed files\")`, and `check_available()` is not called, since the layer has no program to find. Then one `CheckStatus.WARN` check per lack with `detail=lack.message`, as for every adapter.\n- Every other adapter is reported as before.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, a constructor `(executable: Optional[str] = None, logger: Optional[Logger] = None)`, and `lacks() -> List[Lack]`, ten lacks whose `replacement` is part of their `message`.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Let harness.yaml name agents-md",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/ai/tool/enums.py",
      "src/hscaffold/model/core/config/ai/tool/config.py"
    ],
    "brief": "Add the id `agents-md` to the AI tools `harness.yaml` can name: the common layer for any tool that has no adapter.\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), where the id is Proposed, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a project that does not name it behaves as today. Code rules: AGENT.md, 'Data and enums' and 'Pydantic models': models never log.\n\nWhat to do:\n- Add the member `AGENTS_MD`, last, to `AiToolId`, with its line under `Attributes:` saying that it is the common layer, `AGENTS.md` and Agent Skills, for any tool with no adapter.\n- In `validate_id`, change only the action of the refusal to the text of the interface. An existing test asserts its first sentence, which must stay as it is.\n- Change nothing else, and do not edit the tests.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.ai.tool.enums`:\n- `class AiToolId(StrEnum)`, `@unique`, members in this order: CLAUDE_CODE = \"claude-code\", CODEX = \"codex\", GEMINI = \"gemini\", CURSOR = \"cursor\", ANTIGRAVITY = \"antigravity\", AGENTS_MD = \"agents-md\".\n- `class AiToolScope(StrEnum)` unchanged.\n\nModule `hscaffold.model.core.config.ai.tool.config`:\n- `class AiToolConfig(HarnessSection)` unchanged: fields `id: AiToolId` and `scope: AiToolScope`.\n- `validate_id(cls, value: JsonValue) -> JsonValue` raises `SEAiToolConfigInvalidId` (from `hscaffold.model.core.config.ai.tool.exception`) for an unknown id, with the cause `Invalid ai-tools.id: {value!r}.` and the action `Use one of: claude-code, codex, gemini, cursor. For any other tool, use agents-md.`",
    "done_when": "`uv run pytest tests/model/core/config/ai/tool tests/convention -n 2`, `uv run mypy src/hscaffold/model/core/config/ai/tool` and `uv run ruff check src/hscaffold/model/core/config/ai/tool` pass.",
    "interface": "Module `hscaffold.model.core.config.ai.tool.enums`:\n- `class AiToolId(StrEnum)`, `@unique`, members in this order: CLAUDE_CODE = \"claude-code\", CODEX = \"codex\", GEMINI = \"gemini\", CURSOR = \"cursor\", ANTIGRAVITY = \"antigravity\", AGENTS_MD = \"agents-md\".\n- `class AiToolScope(StrEnum)` unchanged.\n\nModule `hscaffold.model.core.config.ai.tool.config`:\n- `class AiToolConfig(HarnessSection)` unchanged: fields `id: AiToolId` and `scope: AiToolScope`.\n- `validate_id(cls, value: JsonValue) -> JsonValue` raises `SEAiToolConfigInvalidId` (from `hscaffold.model.core.config.ai.tool.exception`) for an unknown id, with the cause `Invalid ai-tools.id: {value!r}.` and the action `Use one of: claude-code, codex, gemini, cursor. For any other tool, use agents-md.`",
    "wave": 2
  },
  {
    "id": "K07",
    "title": "Write the templates of AGENTS.md and of the six Agent Skills",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/conf/templates/adapter/ai/agent/md/AGENTS.md",
      "src/hscaffold/conf/templates/adapter/ai/agent/md/skills/hscaffold/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/agent/md/skills/board/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/agent/md/skills/interview/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/agent/md/skills/release/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/agent/md/skills/ticket-plan/SKILL.md",
      "src/hscaffold/conf/templates/adapter/ai/agent/md/skills/ticket-run/SKILL.md"
    ],
    "brief": "Write the seven template files of the common layer. They are read by any AI coding tool that reads `AGENTS.md` or Agent Skills, so they name no product.\n\nSpecifications: REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md): a skill runs the command, passes its arguments through and shows its output, its exit code deciding whether it reports a failure; a confirmation is asked in the chat. REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criterion 4: never a copied script. BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md): `AGENTS.md` is loaded by every session, so keep this template under 1,500 bytes.\n\nModels to follow, read-only: src/hscaffold/conf/templates/adapter/ai/codex/AGENTS.md, src/hscaffold/conf/templates/adapter/ai/codex/skills/interview/SKILL.md, and the skills of src/hscaffold/conf/templates/adapter/ai/antigravity/skills/. The six skills are the commands the full adapters render today.\n\nWhat to write:\n- `AGENTS.md`: the project's name, that the harness manages the file and that a change goes through `.hscaffold/overrides/`, that the skills are in `.agents/skills/` and call `hscaffold`, that commit, merge, rebase, stash, reset and push are kept for a person, and that the session runs the project's format and check commands before it ends its work. The last two points are what the lacks `permissions`, `tool-limits` and `hooks` name as their replacement. Do not write the rules block or its markers: the engine adds it after the text.\n- The skills, as in the interface. Each runs the command in the project's folder, shows its output as it is, reports a failure when the exit code is not 0, and asks the person in the chat before anything that asks for a confirmation.\n- The interview skill keeps the rules of the model above on how to ask, how to record and what not to do.\n- `board` and `release` have no command in this version of the engine: the skill looks it up with `hscaffold --help` and says plainly when it is not there. Never invent a command name.\n\nPlain British English, no em dash.\n\nInterface (the tests and the code meet on it): No Python module. Folder src/hscaffold/conf/templates/adapter/ai/agent/md/, with exactly these files:\n- `AGENTS.md`: the instructions, template id `agents-md-instructions`.\n- `skills/hscaffold/SKILL.md`, id `agents-md-skill-hscaffold`: runs `hscaffold --help`, then the command the work needs.\n- `skills/board/SKILL.md`, id `agents-md-skill-board`: finds the board command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/interview/SKILL.md`, id `agents-md-skill-interview`: runs `hscaffold interview` when `docs/INTERVIEW.md` does not exist, then holds the interview.\n- `skills/release/SKILL.md`, id `agents-md-skill-release`: finds the release command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/ticket-plan/SKILL.md`, id `agents-md-skill-ticket-plan`: runs `hscaffold ticket plan <ID>`.\n- `skills/ticket-run/SKILL.md`, id `agents-md-skill-ticket-run`: runs `hscaffold ticket run <ID>`.\nThe front matter of each SKILL.md holds exactly `name` (its folder's name) and `description`. The only placeholder used is `{{ project.name }}`.",
    "done_when": "`uv run pytest tests/contract/ai/agent/md/test_skill.py tests/convention -n 2` passes.",
    "interface": "No Python module. Folder src/hscaffold/conf/templates/adapter/ai/agent/md/, with exactly these files:\n- `AGENTS.md`: the instructions, template id `agents-md-instructions`.\n- `skills/hscaffold/SKILL.md`, id `agents-md-skill-hscaffold`: runs `hscaffold --help`, then the command the work needs.\n- `skills/board/SKILL.md`, id `agents-md-skill-board`: finds the board command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/interview/SKILL.md`, id `agents-md-skill-interview`: runs `hscaffold interview` when `docs/INTERVIEW.md` does not exist, then holds the interview.\n- `skills/release/SKILL.md`, id `agents-md-skill-release`: finds the release command with `hscaffold --help` and runs it, and says so when this version has none.\n- `skills/ticket-plan/SKILL.md`, id `agents-md-skill-ticket-plan`: runs `hscaffold ticket plan <ID>`.\n- `skills/ticket-run/SKILL.md`, id `agents-md-skill-ticket-run`: runs `hscaffold ticket run <ID>`.\nThe front matter of each SKILL.md holds exactly `name` (its folder's name) and `description`. The only placeholder used is `{{ project.name }}`.",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Write the common layer adapter, its rule layout and its reader",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/agent/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/md.py",
      "src/hscaffold/extension/adapter/ai/agent/md/rule/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/rule/layout.py",
      "src/hscaffold/extension/adapter/ai/agent/md/output/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/output/output.py"
    ],
    "brief": "Write `AgentsMdAdapter`, the common layer for any AI coding tool with no adapter. It says what to write and where, and writes nothing itself.\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), the layout of docs/specs/03-technical/repository-layout.md. Code rules: AGENT.md, its first section above all (a package imports no other adapter, loggers stored by each class, Google docstrings with every attribute listed).\n\nModel to follow: src/hscaffold/extension/adapter/ai/codex/codex.py and src/hscaffold/extension/adapter/ai/codex/rule/layout.py. Read them, never import them.\n\nWhat to do:\n- Build the files from a private list of (kind, name, template id, template file), as `CodexAdapter._entries` does, with `_templates` and `templates()` reading it. `templates()` takes its folder from `_templates_folder()`, so no section of `app.yaml` is needed.\n- Override `_files` to call the base and drop the paths of `left_paths`. Override `rule_layout` as in the interface. `leave` replaces the set and logs how many paths were left at DEBUG.\n- `_target_path` covers the two kinds and raises `self._unsupported(kind, scope)` for the others.\n- `_headless_command` is abstract in the base, which refuses before it is reached: log at ERROR and raise `SEAdapterHeadlessUnavailable` with the id, a cause and an action.\n- The reader's `_parse` logs at ERROR and raises `self._unreadable(...)`, saying that the common layer runs no agent. `_text` gives the payload.\n- The lacks, each with the message `<what the layer does not give> <replacement>`. Replacements: agents, `The session does the work itself, following the skills in .agents/skills/.`; commands, `Skills in .agents/skills/ replace the commands.`; hooks, `AGENTS.md asks the session to run the project's format and check commands before it ends its work.`; permissions, `AGENTS.md lists the actions kept for a person, and the tool's own approval questions stay in force.`; headless, `The skills are run from the tool's chat, and a ticket run needs a tool with a full adapter.`; tiers, `The model chosen in the tool is used for every tier.`; tool-limits, `AGENTS.md lists what an agent never does.`; structured-output, `No run is started, so no answer is read.`; reasoning-levels, `The tool's own default reasoning is used.`; turn-limit, `No run is started, so there are no turns to limit.`\n- Do not register the class in pyproject.toml: the lookup finds it (task K09).\n\nInterface (the tests and the code meet on it): Package `hscaffold.extension.adapter.ai.agent.md` (folder src/hscaffold/extension/adapter/ai/agent/md/).\n\nModule `hscaffold.extension.adapter.ai.agent.md.md`:\n`class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])`, on `hscaffold.extension.adapter.ai.tool.AiToolAdapter`:\n- `ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`, `EXECUTABLE = \"agents-md\"` (no such program exists: the layer starts none), `CAPABILITIES = frozenset({AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS})`, no `CATALOG_PROVIDER`, empty `TIER_MODELS`.\n- `GLOBAL_ROOT = None`; `PROJECT_KINDS = (FileKind.INSTRUCTIONS, FileKind.SKILL)`; `TOOL_FOLDERS = {}`; `INSTRUCTIONS_FILE = \"AGENTS.md\"`; `SKILLS_FOLDER = \".agents/skills\"`.\n- `SKILL_NAMES: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"interview\", \"release\", \"ticket-plan\", \"ticket-run\")`.\n- `INSTRUCTION_PATHS = (\"AGENTS.md\",)`; `INSTRUCTION_GLOBS = ((\".agents/skills\", \"*/SKILL.md\"),)`.\n- `FORBIDDEN_ACTIONS = (\"git-commit\", \"git-merge\", \"git-rebase\", \"git-stash\", \"git-reset\", \"git-push\")`.\n- `LACKS`: one row (capability, replacement, message) for each of AGENTS, COMMANDS, HOOKS, PERMISSIONS, HEADLESS, TIERS, TOOL_LIMITS, STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT. The replacement text is part of the message.\n- `left_paths: FrozenSet[str]`, empty at construction; `output_reader: AgentsMdOutputReader`.\n- `def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None`.\n- `files(config, AiToolScope.PROJECT)` gives, in order: (INSTRUCTIONS, `AGENTS.md`, template `agents-md-instructions`), then for each name of `SKILL_NAMES` (SKILL, `.agents/skills/<name>/SKILL.md`, template `agents-md-skill-<name>`), template version `\"1\"`, `repository_only` False, without the paths of `left_paths`.\n- `def leave(self, paths: Iterable[str]) -> None`: replaces `left_paths`, the paths a full adapter of the project writes.\n- `def rule_layout(self) -> Optional[RuleLayout]`: a new `AgentsMdRuleLayout`, or `None` when `AGENTS.md` is in `left_paths`.\n- `def templates(self) -> List[Template]`: one `hscaffold.model.core.file.template.template.Template` per template id, version `\"1\"`, whatever `left_paths` holds, with the paths `AGENTS.md` and `skills/<name>/SKILL.md` below `src/hscaffold/conf/templates/adapter/ai/agent/md/`.\n- Inherited and unchanged: `files(config, AiToolScope.GLOBAL)` raises `SEAdapterScopeUnsupported`, `headless_command` raises `SEAdapterHeadlessUnavailable`, `model_for_tier` raises `SEAdapterTierUnknown`, all from `hscaffold.model.extension.adapter.ai.exception`.\n\nModule `hscaffold.extension.adapter.ai.agent.md.rule.layout`:\n`class AgentsMdRuleLayout(RuleLayout)`, on `hscaffold.extension.adapter.ai.layout.RuleLayout`: `TOOL_ID = \"agents-md\"`, `PATH = \"AGENTS.md\"`, `BYTES_MAX: ClassVar[Optional[int]] = 12000`, `_frame(block: str) -> str` gives the block unchanged.\n\nModule `hscaffold.extension.adapter.ai.agent.md.output.output`:\n`class AgentsMdOutputReader(AgentOutputReader[str])`, on `hscaffold.extension.adapter.ai.output.AgentOutputReader`: `ADAPTER_ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`; `read(stdout: str, stderr: str, exit_code: int) -> AgentOutput` always raises `SEAdapterOutputUnreadable`.",
    "done_when": "`uv run pytest tests/contract/ai/agent/md/test_md.py tests/contract/ai/agent/md/test_lack.py tests/contract/ai/agent/md/rule tests/contract/ai/agent/md/output tests/convention -n 2`, `uv run mypy src/hscaffold/extension/adapter/ai/agent` and `uv run ruff check src/hscaffold/extension/adapter/ai/agent` pass.",
    "interface": "Package `hscaffold.extension.adapter.ai.agent.md` (folder src/hscaffold/extension/adapter/ai/agent/md/).\n\nModule `hscaffold.extension.adapter.ai.agent.md.md`:\n`class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])`, on `hscaffold.extension.adapter.ai.tool.AiToolAdapter`:\n- `ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`, `EXECUTABLE = \"agents-md\"` (no such program exists: the layer starts none), `CAPABILITIES = frozenset({AdapterCapability.INSTRUCTIONS, AdapterCapability.SKILLS})`, no `CATALOG_PROVIDER`, empty `TIER_MODELS`.\n- `GLOBAL_ROOT = None`; `PROJECT_KINDS = (FileKind.INSTRUCTIONS, FileKind.SKILL)`; `TOOL_FOLDERS = {}`; `INSTRUCTIONS_FILE = \"AGENTS.md\"`; `SKILLS_FOLDER = \".agents/skills\"`.\n- `SKILL_NAMES: ClassVar[Tuple[str, ...]] = (\"hscaffold\", \"board\", \"interview\", \"release\", \"ticket-plan\", \"ticket-run\")`.\n- `INSTRUCTION_PATHS = (\"AGENTS.md\",)`; `INSTRUCTION_GLOBS = ((\".agents/skills\", \"*/SKILL.md\"),)`.\n- `FORBIDDEN_ACTIONS = (\"git-commit\", \"git-merge\", \"git-rebase\", \"git-stash\", \"git-reset\", \"git-push\")`.\n- `LACKS`: one row (capability, replacement, message) for each of AGENTS, COMMANDS, HOOKS, PERMISSIONS, HEADLESS, TIERS, TOOL_LIMITS, STRUCTURED_OUTPUT, REASONING_LEVELS, TURN_LIMIT. The replacement text is part of the message.\n- `left_paths: FrozenSet[str]`, empty at construction; `output_reader: AgentsMdOutputReader`.\n- `def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None`.\n- `files(config, AiToolScope.PROJECT)` gives, in order: (INSTRUCTIONS, `AGENTS.md`, template `agents-md-instructions`), then for each name of `SKILL_NAMES` (SKILL, `.agents/skills/<name>/SKILL.md`, template `agents-md-skill-<name>`), template version `\"1\"`, `repository_only` False, without the paths of `left_paths`.\n- `def leave(self, paths: Iterable[str]) -> None`: replaces `left_paths`, the paths a full adapter of the project writes.\n- `def rule_layout(self) -> Optional[RuleLayout]`: a new `AgentsMdRuleLayout`, or `None` when `AGENTS.md` is in `left_paths`.\n- `def templates(self) -> List[Template]`: one `hscaffold.model.core.file.template.template.Template` per template id, version `\"1\"`, whatever `left_paths` holds, with the paths `AGENTS.md` and `skills/<name>/SKILL.md` below `src/hscaffold/conf/templates/adapter/ai/agent/md/`.\n- Inherited and unchanged: `files(config, AiToolScope.GLOBAL)` raises `SEAdapterScopeUnsupported`, `headless_command` raises `SEAdapterHeadlessUnavailable`, `model_for_tier` raises `SEAdapterTierUnknown`, all from `hscaffold.model.extension.adapter.ai.exception`.\n\nModule `hscaffold.extension.adapter.ai.agent.md.rule.layout`:\n`class AgentsMdRuleLayout(RuleLayout)`, on `hscaffold.extension.adapter.ai.layout.RuleLayout`: `TOOL_ID = \"agents-md\"`, `PATH = \"AGENTS.md\"`, `BYTES_MAX: ClassVar[Optional[int]] = 12000`, `_frame(block: str) -> str` gives the block unchanged.\n\nModule `hscaffold.extension.adapter.ai.agent.md.output.output`:\n`class AgentsMdOutputReader(AgentOutputReader[str])`, on `hscaffold.extension.adapter.ai.output.AgentOutputReader`: `ADAPTER_ID = \"agents-md\"`, `DISPLAY_NAME = \"AGENTS.md and Agent Skills\"`; `read(stdout: str, stderr: str, exit_code: int) -> AgentOutput` always raises `SEAdapterOutputUnreadable`.",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "Give the common layer from the lookup, yielding to the full adapters",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K06",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/adapter/lookup/lookup.py"
    ],
    "brief": "Make `AdapterLookup` give the common layer for the id `agents-md`, and make the layer leave to a full adapter the files both would write.\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criteria 1, 5 and 6, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Code rules: AGENT.md (a docstring on private methods too, logs at the level that applies).\n\nWhy here: `ScopeRender` (src/hscaffold/module/lifecycle/upgrade/render/render.py), `StepFiles` (src/hscaffold/module/setup/generation/step/file/file.py), the summary and the sequence of `init` all take their adapters from `ai_tools`, so one change covers `upgrade` and `init` and none of them changes. The wizard reads the registry, where the layer is not listed, so it shows what it shows today.\n\nWhat to do:\n- In `_ai_tool`, give `AgentsMdAdapter()` for `AiToolId.AGENTS_MD.value`, and leave the rest as it is.\n- Add one private helper, called by `ai_tools` only when the list holds an `AgentsMdAdapter`. It collects the paths of `files(config, scope)` of the other adapters and gives them to `leave`. It counts only the tools whose entry has that very `scope`, since `ScopeRender` and `StepFiles` also ask for every tool with `chosen` set, and a tool installed only in the home folder must not take the project's `AGENTS.md`. It skips an adapter that does not declare the scope.\n- Keep the order of the configuration: the summary of `init` pairs the adapters with the entries by position.\n- Update the `Notes:` of the class, which say that the lookup names no adapter: the common layer is the one exception, as it serves the tools that have none.\n\nInterface (the tests and the code meet on it): Module `hscaffold.extension.adapter.lookup.lookup`, class `AdapterLookup`, signatures unchanged:\n- `def _ai_tool(self, tool_id: str) -> AiToolAdapter`: for `AiToolId.AGENTS_MD.value` (`\"agents-md\"`) gives a new `AgentsMdAdapter()` without asking the registry. Every other id goes through the registry as before and raises what it raised (`SERegistryUnknownNameError`, `SELookupAdapterInvalidError`).\n- `def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`: same adapters, same order. When the list holds an `AgentsMdAdapter`, it calls `leave(paths)` on it with the path of every file the other listed adapters write at `scope`, counting only the adapters whose entry in `ai-tools` has that `scope` and that declare it. Without one, nothing else is computed.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, the project scope only, `left_paths: FrozenSet[str]`, `def leave(self, paths: Iterable[str]) -> None` (replaces `left_paths`), `files()` without the left paths, `rule_layout()` that is `None` when `AGENTS.md` is left, and a rule layout with `BYTES_MAX = 12000`.\n\nFiles written at the project scope: `AGENTS.md` (template `agents-md-instructions`) and `.agents/skills/<name>/SKILL.md` (template `agents-md-skill-<name>`) for hscaffold, board, interview, release, ticket-plan and ticket-run.\n\nUnchanged and used: `ScopeRender(scope_root, scope).render(config)` of `hscaffold.module.lifecycle.upgrade.render.render`, `StepFiles(engine_version, lookup).render_harness(config, adapter, scope, scope_root)` of `hscaffold.module.setup.generation.step.file.file`, `RuleRender().lines(config, project_root)` of `hscaffold.module.rule.render.render`. `AiToolId.AGENTS_MD = \"agents-md\"` is in `hscaffold.model.core.config.ai.tool.enums`.",
    "done_when": "`uv run pytest tests/extension/adapter/lookup tests/contract/ai tests/module/lifecycle/upgrade tests/module/setup/generation tests/module/setup/wizard tests/convention -n 2`, `uv run mypy src/hscaffold/extension/adapter/lookup` and `uv run ruff check src/hscaffold/extension/adapter/lookup` pass.",
    "interface": "Module `hscaffold.extension.adapter.lookup.lookup`, class `AdapterLookup`, signatures unchanged:\n- `def _ai_tool(self, tool_id: str) -> AiToolAdapter`: for `AiToolId.AGENTS_MD.value` (`\"agents-md\"`) gives a new `AgentsMdAdapter()` without asking the registry. Every other id goes through the registry as before and raises what it raised (`SERegistryUnknownNameError`, `SELookupAdapterInvalidError`).\n- `def ai_tools(self, config: HarnessConfig, scope: AiToolScope, chosen: Optional[AiToolScope]) -> List[AiToolAdapter]`: same adapters, same order. When the list holds an `AgentsMdAdapter`, it calls `leave(paths)` on it with the path of every file the other listed adapters write at `scope`, counting only the adapters whose entry in `ai-tools` has that `scope` and that declare it. Without one, nothing else is computed.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, the project scope only, `left_paths: FrozenSet[str]`, `def leave(self, paths: Iterable[str]) -> None` (replaces `left_paths`), `files()` without the left paths, `rule_layout()` that is `None` when `AGENTS.md` is left, and a rule layout with `BYTES_MAX = 12000`.\n\nFiles written at the project scope: `AGENTS.md` (template `agents-md-instructions`) and `.agents/skills/<name>/SKILL.md` (template `agents-md-skill-<name>`) for hscaffold, board, interview, release, ticket-plan and ticket-run.\n\nUnchanged and used: `ScopeRender(scope_root, scope).render(config)` of `hscaffold.module.lifecycle.upgrade.render.render`, `StepFiles(engine_version, lookup).render_harness(config, adapter, scope, scope_root)` of `hscaffold.module.setup.generation.step.file.file`, `RuleRender().lines(config, project_root)` of `hscaffold.module.rule.render.render`. `AiToolId.AGENTS_MD = \"agents-md\"` is in `hscaffold.model.core.config.ai.tool.enums`.",
    "wave": 3
  },
  {
    "id": "K10",
    "title": "Report the common layer in the doctor",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/doctor/doctor.py"
    ],
    "brief": "Make `hscaffold doctor` report the common layer truthfully.\n\nSpecifications: REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), criteria 3 and 9, REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), criterion 3, and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): the report of every other adapter keeps its words and its exit code. Code rules: AGENT.md.\n\nToday `_tool_checks` asks each adapter for its program. The layer has none, so the doctor would warn that `agents-md` is `not installed on this machine`, which is false and hides the number of its files.\n\nWhat to do: in `_tool_checks`, give an `AgentsMdAdapter` the check of the interface in place of the availability check. The loop that prints one warning per lack stays as it is: the messages of the layer already say what replaces each capability. Update the docstring. Change no other method.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor(LifecycleFlow)`, constructor and public methods unchanged:\n- `async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]`: for an adapter that is an `AgentsMdAdapter`, the first check is `DoctorCheck(section=<section of the scope>, status=CheckStatus.OK, subject=\"agents-md\", detail=f\"common layer, {count} managed files\")`, and `check_available()` is not called, since the layer has no program to find. Then one `CheckStatus.WARN` check per lack with `detail=lack.message`, as for every adapter.\n- Every other adapter is reported as before.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, a constructor `(executable: Optional[str] = None, logger: Optional[Logger] = None)`, and `lacks() -> List[Lack]`, ten lacks whose `replacement` is part of their `message`.",
    "done_when": "`uv run pytest tests/module/lifecycle tests/convention -n 2`, `uv run mypy src/hscaffold/module/lifecycle/doctor` and `uv run ruff check src/hscaffold/module/lifecycle/doctor` pass.",
    "interface": "Module `hscaffold.module.lifecycle.doctor.doctor`, class `Doctor(LifecycleFlow)`, constructor and public methods unchanged:\n- `async def _tool_checks(self, config: HarnessConfig, scope: AiToolScope, manifest: Manifest) -> List[DoctorCheck]`: for an adapter that is an `AgentsMdAdapter`, the first check is `DoctorCheck(section=<section of the scope>, status=CheckStatus.OK, subject=\"agents-md\", detail=f\"common layer, {count} managed files\")`, and `check_available()` is not called, since the layer has no program to find. Then one `CheckStatus.WARN` check per lack with `detail=lack.message`, as for every adapter.\n- Every other adapter is reported as before.\n\nUsed from `hscaffold.extension.adapter.ai.agent.md.md`: `class AgentsMdAdapter(AiToolAdapter[AgentsMdOutputReader])` with `ID = \"agents-md\"`, a constructor `(executable: Optional[str] = None, logger: Optional[Logger] = None)`, and `lacks() -> List[Lack]`, ten lacks whose `replacement` is part of their `message`.",
    "wave": 4
  },
  {
    "id": "K11",
    "title": "README of the common layer, and of the templates and configuration it adds to",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/agent/md/README.md",
      "src/hscaffold/extension/adapter/ai/agent/md/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/"
    ],
    "brief": "Write the README of the new package and update the READMEs of the two folders the ticket adds to, then redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md, and the `readme` skill in .claude/skills/readme/).\n\nSpecifications to link: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md), REQ-T13-10 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md), BR-F7-02 (docs/specs/02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md).\n\n- src/hscaffold/extension/adapter/ai/agent/md/README.md is new. Follow the shape of src/hscaffold/extension/adapter/ai/codex/README.md. Explain, from the code as it is: how a project names `agents-md` in `ai-tools`, the seven files and their templates, the table of the ten lacks with what replaces each, the limit of 12,000 bytes and how the block names the rules left out, why the layer leaves a path to a full adapter and how `AdapterLookup` tells it which, and why it is not in the registry. A Mermaid diagram shows the way from `harness.yaml` to the manifest.\n- src/hscaffold/conf/README.md: add the template folder `templates/adapter/ai/agent/md/` where the other adapters' folders are described.\n- src/hscaffold/model/core/config/README.md: add `agents-md` where the ids of the AI tools are listed.\n\nDraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. State only what the code does, in plain British English, with no em dash. The README of the container folder src/hscaffold/extension/adapter/ai belongs to no task: if a check asks for a row about the new package there, report it in `blocked_by` and do not edit it.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/agent/md`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "READMEs of the lifecycle module and of the contract tests",
    "agent": "doc-writer",
    "depends_on": [
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md",
      "src/hscaffold/module/lifecycle/.graphify/",
      "tests/contract/README.md",
      "tests/contract/.graphify/"
    ],
    "brief": "Update two READMEs to what the ticket changed, then redraw their graphs (TKT-29, docs/harness/rules/tkt-29.md, and the `readme` skill in .claude/skills/readme/).\n\nSpecifications to link: REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md).\n\n- src/hscaffold/module/lifecycle/README.md, the part about the doctor: the line `common layer, <n> managed files` for `agents-md` in place of the search for a program, then one warning per lack, whose message says what replaces it. In the part about the upgrade, one sentence: a path that both a full adapter and the common layer would write stays the full adapter's.\n- tests/contract/README.md: the new folder tests/contract/ai/agent/md/ in the structure, and what its tests prove: the contract suite on a layer that is not registered, its files and lacks, the skills that call `hscaffold`, the byte limit, and the files of the five full adapters unchanged beside it.\n\nRead the code and the tests first and state only what they do. Draw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` and `python3 .claude/scripts/docs/readmes.py check --folder tests/contract` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K13",
    "title": "Move the common layer from adapter/ai/agent/md to adapter/ai/common",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/agent/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/md.py",
      "src/hscaffold/extension/adapter/ai/agent/md/output/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/output/output.py",
      "src/hscaffold/extension/adapter/ai/agent/md/rule/__init__.py",
      "src/hscaffold/extension/adapter/ai/agent/md/rule/layout.py",
      "src/hscaffold/extension/adapter/ai/common/__init__.py",
      "src/hscaffold/extension/adapter/ai/common/md.py",
      "src/hscaffold/extension/adapter/ai/common/output/__init__.py",
      "src/hscaffold/extension/adapter/ai/common/output/output.py",
      "src/hscaffold/extension/adapter/ai/common/rule/__init__.py",
      "src/hscaffold/extension/adapter/ai/common/rule/layout.py",
      "tests/contract/ai/agent/md/test_md.py",
      "tests/contract/ai/agent/md/test_lack.py",
      "tests/contract/ai/agent/md/test_skill.py",
      "tests/contract/ai/agent/md/test_upgrade.py",
      "tests/contract/ai/agent/md/output/test_output.py",
      "tests/contract/ai/agent/md/rule/test_layout.py",
      "tests/contract/ai/common/test_md.py",
      "tests/contract/ai/common/test_lack.py",
      "tests/contract/ai/common/test_skill.py",
      "tests/contract/ai/common/test_upgrade.py",
      "tests/contract/ai/common/output/test_output.py",
      "tests/contract/ai/common/rule/test_layout.py",
      "src/hscaffold/conf/templates/adapter/ai/agent/",
      "src/hscaffold/conf/templates/adapter/ai/common/",
      "src/hscaffold/extension/adapter/lookup/lookup.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py",
      "tests/extension/adapter/lookup/test_common_layer.py",
      "tests/module/lifecycle/doctor/layer/test_layer.py"
    ],
    "brief": "Move the common layer, its templates and its contract tests to the folder the ticket graph names, as the pinned interface below says. This is a move: no behaviour, class name, message or test assertion changes, but the module paths and the template folder.\n\nWhy this task: the approved plan change of 2026-12-18. The verifier's first round failed on the guard test `tests/extension/registry/test_name_list.py::TestNameList::test_the_registry_code_holds_no_name_of_a_pack_or_an_adapter`: the adapter folder `src/hscaffold/extension/adapter/ai/agent/` made `agent` an adapter name, and the specified pack kind `PackKind.AGENT = \"agent\"` of `src/hscaffold/model/extension/registry/source/enums.py` uses it. The person chose the folder the ticket graph names, `adapter/ai/common/`. **Never edit the guard test, never add an exemption to it, and never change `PackKind`.**\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the layout of docs/specs/03-technical/repository-layout.md. Follow AGENT.md: absolute imports at the top, every import under its group comment.\n\n1. Move the seven source files of src/hscaffold/extension/adapter/ai/agent/ to src/hscaffold/extension/adapter/ai/common/ (md/md.py becomes common/md.py, md/rule/ and md/output/ become common/rule/ and common/output/). Delete src/hscaffold/extension/adapter/ai/agent/ with its __init__.py files and its __pycache__. Leave its README.md and .graphify/ to K14.\n2. Move src/hscaffold/conf/templates/adapter/ai/agent/md/ to src/hscaffold/conf/templates/adapter/ai/common/, file by file, and delete the old folder.\n3. Move tests/contract/ai/agent/md/ to tests/contract/ai/common/, keeping each file's name and sub-folder, and delete the old folder.\n4. Update every import and every path of the old folders in the files this task owns: lookup.py, doctor.py, the two tests outside the moved folder, and the moved tests (their template paths too).\n5. Run `grep -rn \"adapter.ai.agent\\|ai/agent/md\\|contract/ai/agent\" src tests`: it must print nothing outside README files.\n6. Run `uv run pytest tests/extension/registry/test_name_list.py -n 2`: it must pass with no change to it.\n\nInterface (the tests and the code meet on it):\nPackage hscaffold.extension.adapter.ai.common (moved from hscaffold.extension.adapter.ai.agent.md, which is removed with hscaffold.extension.adapter.ai.agent):\n- Module hscaffold.extension.adapter.ai.common.md (was ...ai.agent.md.md): class AgentsMdAdapter, unchanged in name, ID (\"agents-md\"), constructor and behaviour.\n- Module hscaffold.extension.adapter.ai.common.rule.layout (was ...ai.agent.md.rule.layout), unchanged.\n- Module hscaffold.extension.adapter.ai.common.output.output (was ...ai.agent.md.output.output): AgentsMdOutputReader, unchanged.\n- Its templates move from src/hscaffold/conf/templates/adapter/ai/agent/md/ to src/hscaffold/conf/templates/adapter/ai/common/ (the template folder follows the module path), with the same files: AGENTS.md and skills/<name>/SKILL.md.\n- Its contract tests move from tests/contract/ai/agent/md/ to tests/contract/ai/common/, with the same file names below it.\n- Every import of the old modules (src/hscaffold/extension/adapter/lookup/lookup.py, src/hscaffold/module/lifecycle/doctor/doctor.py, tests/extension/adapter/lookup/test_common_layer.py, tests/module/lifecycle/doctor/layer/test_layer.py and the moved tests) names the new ones. No name, class or message changes otherwise.",
    "done_when": "`uv run pytest tests/contract/ai tests/extension tests/module/lifecycle tests/convention -n 2` passes, with `tests/extension/registry/test_name_list.py` unchanged. `uv run mypy src/hscaffold` and `uv run ruff check src/hscaffold/extension/adapter tests/contract/ai` pass.",
    "interface": "Package hscaffold.extension.adapter.ai.common (moved from hscaffold.extension.adapter.ai.agent.md, which is removed with hscaffold.extension.adapter.ai.agent):\n- Module hscaffold.extension.adapter.ai.common.md (was ...ai.agent.md.md): class AgentsMdAdapter, unchanged in name, ID (\"agents-md\"), constructor and behaviour.\n- Module hscaffold.extension.adapter.ai.common.rule.layout (was ...ai.agent.md.rule.layout), unchanged.\n- Module hscaffold.extension.adapter.ai.common.output.output (was ...ai.agent.md.output.output): AgentsMdOutputReader, unchanged.\n- Its templates move from src/hscaffold/conf/templates/adapter/ai/agent/md/ to src/hscaffold/conf/templates/adapter/ai/common/ (the template folder follows the module path), with the same files: AGENTS.md and skills/<name>/SKILL.md.\n- Its contract tests move from tests/contract/ai/agent/md/ to tests/contract/ai/common/, with the same file names below it.\n- Every import of the old modules (src/hscaffold/extension/adapter/lookup/lookup.py, src/hscaffold/module/lifecycle/doctor/doctor.py, tests/extension/adapter/lookup/test_common_layer.py, tests/module/lifecycle/doctor/layer/test_layer.py and the moved tests) names the new ones. No name, class or message changes otherwise.",
    "wave": 6
  },
  {
    "id": "K14",
    "title": "READMEs, graphs and roadmap row of the moved common layer",
    "agent": "doc-writer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/agent/md/README.md",
      "src/hscaffold/extension/adapter/ai/agent/md/.graphify/",
      "src/hscaffold/extension/adapter/ai/common/README.md",
      "src/hscaffold/extension/adapter/ai/common/.graphify/",
      "src/hscaffold/conf/README.md",
      "src/hscaffold/conf/.graphify/",
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/model/core/config/.graphify/",
      "tests/contract/README.md",
      "docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md",
      "src/hscaffold/extension/adapter/ai/README.md"
    ],
    "brief": "Bring the documentation up to date with the move of the common layer to src/hscaffold/extension/adapter/ai/common/ (TKT-29, docs/harness/rules/tkt-29.md). Use the readme skill.\n\nWhy this task: the approved plan change of 2026-12-18. The verifier's first round failed on the guard test `tests/extension/registry/test_name_list.py::TestNameList::test_the_registry_code_holds_no_name_of_a_pack_or_an_adapter`: the adapter folder `src/hscaffold/extension/adapter/ai/agent/` made `agent` an adapter name, and the specified pack kind `PackKind.AGENT = \"agent\"` of `src/hscaffold/model/extension/registry/source/enums.py` uses it. The person chose the folder the ticket graph names, `adapter/ai/common/`. **Never edit the guard test, never add an exemption to it, and never change `PackKind`.**\n\nSpecifications: REQ-T05-11 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), I-T05-01 (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), the layout of docs/specs/03-technical/repository-layout.md.\n\n1. Move src/hscaffold/extension/adapter/ai/agent/md/README.md to src/hscaffold/extension/adapter/ai/common/README.md, change every path and module name in it to the new ones, delete the old README and its .graphify/ folder (and the then empty agent/ folders), and redraw the graph of the new folder.\n2. In src/hscaffold/conf/README.md, src/hscaffold/model/core/config/README.md and tests/contract/README.md, replace each path of the old folders (`adapter/ai/agent/md`, `contract/ai/agent/md`) by the new one. Redraw the graphs of conf and model/core/config.\n3. In docs/specs/00-vision/roadmap/phases/04-p3-rules-and-specifications.md, on the row of T3.31 only, replace `src/hscaffold/extension/adapter/ai/agent/md/`, `tests/contract/ai/agent/md/` by `src/hscaffold/extension/adapter/ai/common/`, `tests/contract/ai/common/`, which the ticket graph names. Change nothing else on that page.\nDraw each graph with `python3 .claude/scripts/docs/readmes.py graph --folder <folder>`. Plain British English, no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/common`, the same for `src/hscaffold/conf` and `src/hscaffold/model/core/config` print nothing, and `grep -rn \"ai/agent/md\" src tests docs/specs` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
