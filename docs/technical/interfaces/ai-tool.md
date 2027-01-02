# AI coding tool interface

The interface every AI coding tool adapter implements, the `AiToolAdapter` class (I-T05-01). It writes the harness
files of one tool, in the project or in the person's global folder, runs its agents headless and reads their output.
The specification is [I-T05-01](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md),
the class is [`src/hscaffold/extension/adapter/ai/tool.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/src/hscaffold/extension/adapter/ai/tool.py).
The instruction files it extracts the rules from, through `instruction_reader`, are those of [UC-F2-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).

## Operations

The public operations an adapter provides or overrides. The two abstract private hooks, `_target_path` and
`_headless_command`, are each adapter's own and are listed under [Signatures](#signatures).

| Operation | What it does |
| --- | --- |
| `describe` | Returns the description of the adapter: its id, its capabilities and its scopes. |
| `scopes` | Lists the scopes the adapter declares, project and global. |
| `scope` | Returns the declaration of one scope. |
| `target_path` | Returns the path a kind of file takes in one scope, inside that scope's root. |
| `files` | Lists the files the harness writes for one scope, from the configuration, then those of the command skills. |
| `commands` | Returns the catalogue of the harness commands, read once. |
| `rendered_commands` | Lists the person commands the tool gets a skill or command file for, without those that need a scheduler when the desktop profile names none. |
| `command_form` | Returns the form the tool offers for the harness commands, a skill, otherwise a custom command, or nothing. |
| `command_templates` | Lists the templates of the command skills. |
| `command_files` | Lists the files of the command skills at one scope. |
| `command_paths` | Lists the paths of the copies of the skill of one command at one scope. |
| `templates` | Lists the templates of the adapter, the command templates by default. |
| `tool_folders` | Lists the folders the tool reads in one scope. |
| `folder_exceptions` | Lists the folders of one scope that the harness leaves alone. |
| `key_managed_paths` | Lists the JSON or TOML files of one scope whose keys the harness merges with the team's keys. |
| `instruction_files` | Lists the instruction and agent files the tool already holds in a folder, read-only. |
| `rule_layout` | Returns how the tool lays out its rules, or nothing when it has none. |
| `hook_mapping` | Returns how the tool's hook events map to the harness's, or nothing when it has no hooks. |
| `instruction_reader` | Returns the reader of the tool's instruction files, or nothing when the adapter reads none. |
| `catalog` | Returns the model catalogue of the tool's provider, or nothing when it has none. |
| `setting_for_reasoning` | Returns the setting of one reasoning level, or nothing when the tool has none. |
| `desktop_profile` | Says what the desktop side of the tool offers and what it lacks, all five desktop capabilities by default. |
| `desktop_gaps` | Lists the desktop capabilities on which the adapter's capabilities and its desktop profile disagree. |
| `lacks` | Lists the capabilities the tool lacks, each with what replaces it, the desktop ones included. |
| `lacks_for` | Lists the lacks that apply to one agent request. |
| `ci_lacks` | Lists the lacks that apply when the harness runs in the CI. |
| `capability_gaps` | Lists the capabilities the interface names that the adapter neither implements nor lists as lacking. |
| `model_for_tier` | Returns the model the tool runs an agent tier on. |
| `headless_command` | Builds the command that runs one agent request without a person. |
| `read_output` | Reads the output of a headless run into an agent output, and marks its rate-limit field when the output is a rate-limit answer of the tool (see [Lacks](#lacks)). |
| `forbidden_actions` | Lists the actions the tool must never take. |
| `check_available` | Checks, without raising, that the tool's executable is installed and answers its version. |

## Signatures

The class and its compared methods, as the source states them, with bodies left out.

```python
class AiToolAdapter(ABC, Generic[OutputReaderT]):
    def __init__(self, executable: Optional[str] = None, logger: Optional[Logger] = None) -> None: ...

    def _target_path(self, kind: FileKind, name: str, scope: ScopeSpec) -> str: ...

    def _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand: ...

    def describe(self) -> AdapterDescription: ...

    def scopes(self) -> List[ScopeSpec]: ...

    def scope(self, name: AiToolScope) -> ScopeSpec: ...

    def target_path(self, kind: FileKind, name: str, scope: AiToolScope) -> str: ...

    def files(self, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]: ...

    def commands(self) -> HarnessCommandCatalog: ...

    def rendered_commands(self) -> List[HarnessCommand]: ...

    def command_form(self) -> Optional[FileKind]: ...

    def command_templates(self) -> List[Template]: ...

    def command_files(self, scope: AiToolScope) -> List[FileSpec]: ...

    def command_paths(self, command: HarnessCommand, scope: AiToolScope) -> List[str]: ...

    def agent_pack(self) -> AgentPack: ...

    def skill_pack(self) -> List[SkillDefinition]: ...

    def agent_files(self, scope: AiToolScope) -> List[FileSpec]: ...

    def skill_files(self, scope: AiToolScope) -> List[FileSpec]: ...

    def skill_templates(self) -> List[Template]: ...

    def agent_body(self, agent: AgentDefinition) -> str: ...

    def agent_tools(self, agent: AgentDefinition) -> List[str]: ...

    def render_agent(self, agent: AgentDefinition) -> str: ...

    def side_effects(self, spec: FileSpec) -> bool: ...

    def finish_file(self, spec: FileSpec, text: str) -> str: ...

    def templates(self) -> List[Template]: ...

    def tool_folders(self, scope: AiToolScope) -> List[str]: ...

    def folder_exceptions(self, scope: AiToolScope) -> List[str]: ...

    def key_managed_paths(self, scope: AiToolScope) -> List[str]: ...

    def instruction_files(self, root: Path) -> List[Path]: ...

    def rule_layout(self) -> Optional[RuleLayout]: ...

    def hook_mapping(self) -> Optional[HookMapping]: ...

    def instruction_reader(self) -> Optional[InstructionReader]: ...

    def catalog(self) -> Optional[ProviderCatalog]: ...

    def setting_for_reasoning(self, level: ReasoningLevel) -> Optional[ReasoningSetting]: ...

    def desktop_profile(self) -> DesktopProfile: ...

    def desktop_gaps(self) -> List[AdapterCapability]: ...

    def lacks(self) -> List[Lack]: ...

    def lacks_for(self, request: AgentRequest) -> List[Lack]: ...

    def ci_lacks(self) -> List[Lack]: ...

    def capability_gaps(self) -> List[AdapterCapability]: ...

    def model_for_tier(self, tier: AgentTier) -> str: ...

    def headless_command(self, request: AgentRequest) -> HeadlessCommand: ...

    def read_output(self, stdout: str, stderr: str, exit_code: int) -> AgentOutput: ...

    def forbidden_actions(self) -> List[str]: ...

    async def check_available(self) -> ToolAvailability: ...
```

## Instructions and settings

`instruction_reader` gives the reader of a tool's instruction files, the `InstructionReader` of `core/instruction/`, which
extracts the rules of [UC-F2-02](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
Each of the six adapters of the AI coding tools gives one: Antigravity CLI and OpenCode read their `AGENTS.md`, so their
`instruction_reader()` no longer returns nothing.

The reader's `setting_reader()` gives the `SettingReader` of the tool's settings and hook files, or nothing when the tool
has none. Each adapter owns the reading of its settings and hook files through it, so that the denied actions and the hook
commands of one tool are read by that tool's own class
([REQ-T13-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)).
A `SettingReader` declares:

| Attribute | What it names |
| --- | --- |
| `SETTING_PATHS` | The settings and hook files, relative to the project root. |
| `DENY_LISTS` | The key paths of the lists of denied actions. |
| `DENY_MAPS` | The key paths of the tables of denied actions. |
| `HOOK_PATHS` | The key paths of the hook commands. |

The reader's `ENFORCER_INDEX_NAMES` names the files that index the enforcers of the rules, `enforcement.json`, which the
reader reads to link each rule to the files that enforce it.

## Scopes

An adapter declares two scopes, the project and the global one ([REQ-T05-06](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)).

- **The project scope** is the repository, with the root `PROJECT_ROOT`. Its kinds are `PROJECT_KINDS`.
- **The global scope** is the person's home folder, with the root `GLOBAL_ROOT`. A tool without a global scope has
  `GLOBAL_ROOT = None`, and asking for that scope raises `SEAdapterScopeUnsupported`, which writes nothing. No
  repository-only kind is allowed at the global scope.

## Lacks

What a tool lacks is degraded and reported, never silently dropped
([REQ-T05-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).
The class declares each lack in `LACKS` as a capability, what replaces it and a message, and `CI_LACKS` for the lacks
of the CI. `lacks()` returns them, and the report of `hscaffold doctor` prints each one with its replacement. A
capability that the adapter neither implements nor lists as a lack fails the contract suite.

Two constants of the rule layout and one of the hook mapping bound what the tool loads:

- `rule_layout` gives the `SESSION_CAP_BYTES` of the layout, the most UTF-8 bytes the tool loads at a session start. Codex
  sets 32,768 (its `project_doc_max_bytes`, a proposed value until checked against the vendor's page), and its rules are
  never cut to it. `INSTRUCTION_LINES_MAX` is the most lines one instruction file holds: Claude Code sets 200.
- `hook_mapping` declares `FAIL_CLOSED`, the key of a guard entry that makes the tool refuse the action when the hook
  fails or times out: `onFailure` set to `block` for Claude Code, `failClosed` for Cursor and Grok Build. A tool without
  that form has `fail_closed_lack()`, a lack of the hooks capability with its replacement, logged as a warning. It is not
  one of the `hook_lacks()`.

### Rate-limit answers

A run that ends on a rate-limit answer of its tool must be told apart from any other failed run, so that the
orchestrator's credit check holds the new agents of that provider. The adapter reads no delay from the answer, and
the report to the credit check carries none, so the back-off of `CreditPolicy` applies
([REQ-T06-09](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-09-one-credit-check-shared-by-every-session.md),
[REQ-T06-22](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t06-orchestrator/requirements/req-t06-22-one-off-agent-calls-take-a-throttle-slot-write-the-journal-and-record-their-cost.md)).
An adapter does this in `read_output()`, before it checks the exit code:

- `RATE_LIMIT_PATTERNS` is the adapter's list of the texts that its tool prints for a rate-limit answer. A pattern is
  recorded only from an answer seen on a real account, so the list is empty until one has been recorded.
- `tells_rate_limit()` says whether the adapter can tell a rate-limit answer at all, that is whether its
  `RATE_LIMIT_PATTERNS` holds at least one pattern.
- When the output matches a pattern of `RATE_LIMIT_PATTERNS`, `read_output()` sets the `rate_limited` field of the agent
  output to `True`. This check runs before the exit code is read, so a rate-limit answer is marked even when the exit code
  is not zero.
- An adapter whose `tells_rate_limit()` is false lists the lack `RATE_LIMIT_ANSWER` in `LACKS`. Its replacement is that
  the run ends as a failed run, and no hold is reported from the tool.
- The back-off of `CreditPolicy`, which doubles the hold from 30 seconds up to 10 minutes, applies only to a marked
  answer that gives no delay. An unmarked failed run makes no hold and gets no back-off.

No tool has a recorded rate-limit answer yet, so every adapter lists the `RATE_LIMIT_ANSWER` lack today. The contract
suite's `check_rate_limit` fails an adapter that neither tells a rate-limit answer nor lists the lack, the same way
`capability_gaps()` reports an unlisted capability ([REQ-T05-07](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)).

## Desktop capabilities

The desktop side of a tool has five capabilities: a plugin bundle, an MCP client, notifications, scheduled runs and
named conversations
([REQ-T05-13](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)).
`desktop_profile()` describes them. By default it lacks all five, each with a replacement from `DESKTOP_LACKS` and a
message saying that support is not documented: a capability is never assumed. An adapter overrides it to describe what
its tool has. `lacks()` adds the profile's lacks of the capabilities the adapter does not declare, and `desktop_gaps()`
lists the capabilities that the adapter declares and the profile does not have, or the reverse.

## Command skills

Every harness command a person runs is a skill of each tool
([REQ-T13-10](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).
A tool with no skills gets custom commands, and a tool with neither reports a lack of skills through `lacks()`. An
adapter with templates of its own overrides `templates()` and returns them followed by `command_templates()`.

Each skill of a command is rendered from the neutral skill pack by `skill_files()` and `command_files()`, and its
`finish_file()` removes the neutral `side-effects` line of the front matter. A command with side effects then gets the
tool's invocation setting: `disable-model-invocation: true` for Claude Code, and the policy file
`agents/openai.yaml` beside the skill for Codex. A tool with no such setting, such as Gemini CLI, lists the lack
through `lacks()` ([REQ-T13-10](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-10-every-harness-command-is-a-skill-of-each-ai-coding-tool.md)).

## Agents and skills

The agents come from the neutral agent pack, as one file per copy: `agent_files()` lists them, `render_agent()` writes
each one with its model from the tier (`model_for_tier()`) and its tool names from the generic tools (`agent_tools()`).
A tool that reads another format overrides `render_agent()`. The rendering follows each vendor's published practice,
and what a tool lacks is reported ([REQ-T13-13](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-13-the-generated-files-follow-the-vendors-published-practice.md),
[REQ-T05-15](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)).

```mermaid
flowchart LR
    pack[Neutral agent pack] --> agents[agent_files]
    agents --> render[render_agent: tier model and generic tools]
    render --> files[Agent file of the tool]
    skills[Neutral skill pack] --> finish[finish_file: invocation setting]
    finish --> skillfiles[Skill file of the tool]
```

## Models

The models the operations take and return. Each is a Pydantic model of the engine's models layer.

| Model | Module |
| --- | --- |
| `AdapterDescription` | `hscaffold.model.extension.adapter.ai.description.description` |
| `AgentOutput` | `hscaffold.model.extension.adapter.ai.run.output.output` |
| `AgentRequest` | `hscaffold.model.extension.adapter.ai.run.request.request` |
| `DesktopProfile` | `hscaffold.model.extension.adapter.ai.desktop.desktop` |
| `FileSpec` | `hscaffold.model.extension.adapter.ai.file.spec.spec` |
| `HarnessCommand` | `hscaffold.model.core.skill.command.command` |
| `HarnessCommandCatalog` | `hscaffold.model.core.skill.catalog.catalog` |
| `Template` | `hscaffold.model.core.file.template.template` |
| `HeadlessCommand` | `hscaffold.model.extension.adapter.ai.headless.command.command` |
| `Lack` | `hscaffold.model.extension.adapter.ai.lack.lack` |
| `ScopeSpec` | `hscaffold.model.extension.adapter.ai.scope.spec.spec` |
| `ToolAvailability` | `hscaffold.model.extension.adapter.ai.availability.availability` |

## Errors

Every error is an `SEAdapterError`, which names the adapter, the cause and the action, and is logged just before it is
raised.

| Error | Module |
| --- | --- |
| `SEAdapterError` | `hscaffold.model.extension.adapter.ai.exception.adapter_errors` |
| `SEAdapterHeadlessUnavailable` | `hscaffold.model.extension.adapter.ai.exception.adapter_errors` |
| `SEAdapterHookEventUnreadable` | `hscaffold.model.extension.adapter.ai.exception.adapter_errors` |
| `SEAdapterKindUnsupported` | `hscaffold.model.extension.adapter.ai.exception.adapter_errors` |
| `SEAdapterOutputUnreadable` | `hscaffold.model.extension.adapter.ai.exception.adapter_errors` |
| `SEAdapterScopeUnsupported` | `hscaffold.model.extension.adapter.ai.exception.adapter_errors` |
| `SEAdapterTierUnknown` | `hscaffold.model.extension.adapter.ai.exception.adapter_errors` |

## Registration

An adapter is found through the entry-point group `hscaffold.ai_tools` (`RegistryKind.AI_TOOL.group`), as every
registered extension is ([REQ-T01-05](https://github.com/gpbcom/harness-scaffold/blob/develop/docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
A third-party adapter declares itself in its `pyproject.toml`:

```toml
[project.entry-points."hscaffold.ai_tools"]
my-tool = "hscaffold_my_tool.tool:MyToolAdapter"
```

## Contract tests

The contract suite in [`tests/contract/ai/`](https://github.com/gpbcom/harness-scaffold/tree/develop/tests/contract/ai/) runs on every registered adapter. Its
[`test_contract.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/ai/test_contract.py) checks that the scopes and kinds are declared, that
`target_path` stays inside the scope's root, that no repository-only kind is allowed at global scope, that every
capability is implemented or listed in `lacks()`, that `headless_command` is built for each tier and reasoning level, that
`read_output` parses the stand-in output and refuses a malformed one, and that a missing executable gives
`check_available()` false without a crash. [`test_failures.py`](https://github.com/gpbcom/harness-scaffold/blob/develop/tests/contract/ai/test_failures.py) checks the
adapters that must fail.

Run it with `uv run pytest tests/contract/ai -n 2`.
