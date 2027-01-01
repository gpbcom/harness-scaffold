<p align="center">
  <h1 align="center">🧱 <code>model/</code></h1>
</p>

<p align="center">
  <img alt="Python 3.11+" src="https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white">
  <img alt="Pydantic" src="https://img.shields.io/badge/models-Pydantic%202-E92063">
  <img alt="Tests: pytest" src="https://img.shields.io/badge/tests-pytest-0A9EDC?logo=pytest&logoColor=white">
  <img alt="Licence Apache-2.0" src="https://img.shields.io/badge/licence-Apache--2.0-D22128">
</p>

<p align="center">
  <b>The data of the engine</b>: the <b>Pydantic models</b> that every layer above exchanges, one folder per entity, with
  their <b>enums</b> and their <b>exceptions</b>. A model validates each field and raises a named exception, never logs,
  and imports nothing of the engine but other models and the exception roots.
</p>

> [!NOTE]
> **Status:** the models of the engine, its adapters, its packs and its registry are built, from T0.06 and T0.07 on, with
> the roadmap phase that needs each. The folders that have a README of their own are listed in
> [Where each domain is described](#where-each-domain-is-described).

## 📑 Table of contents

- [🔭 Overview](#-overview)
- [💼 Business logic](#-business-logic)
- [⚙️ How it works](#️-how-it-works)
- [🧩 The models described here](#-the-models-described-here)
- [🕸️ Code graph](#️-code-graph)
- [📁 Structure](#-structure)
- [✅ Testing](#-testing)
- [📖 Related documentation](#-related-documentation)

## 🔭 Overview

`model/` is the lowest layer of the `hscaffold` package of the
[repository layout](../../../docs/specs/03-technical/repository-layout.md). Everything above it, the commands, the
modules, the engine and the extensions, builds, reads and passes these models. It applies
[D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md): Pydantic models rather
than dataclasses, no `@classmethod` in `src/`, and layers that point downwards only.

**What it imports.** Only `hscaffold.model` itself, `hscaffold.core.exception` for the exception roots and the exit codes,
Pydantic and the standard library. It never imports `logging`. **Who imports it.** The `command`, `module`, `engine` and
`extension` code, and the tests.

The top folder of a model is its layer, and the next folder its domain.

### Where each domain is described

| Folder | Holds | Described in |
| --- | --- | --- |
| `core/config/` | The sections of `harness.yaml` | [`core/config/`](core/config/README.md) |
| `core/credential/`, `core/file/` | The credential token, the template and the kinds of managed file | [here](#credentials) |
| `engine/brief/` | The catalogue of the briefs that take outside text, and the faults a template check finds | [here](#engine-briefs) |
| `engine/managed/` | The managed files: manifest and its keys, drift, merge, overrides, rendered files, MCP and settings checks | [`engine/managed/`](engine/managed/README.md) |
| `engine/orchestrator/` | The orchestrator: runs, limits, worktrees | [`engine/orchestrator/`](engine/orchestrator/README.md) |
| `extension/adapter/ai/`, `extension/adapter/git/` | The AI tool and Git host adapters' data | [here](#ai-coding-tool-adapters) |
| `extension/adapter/capture/` | The screen capture errors and the capture settings | [here](#screen-capture) |
| `core/packaging/marketplace/` | The plugin bundle of the AI coding tools: the agent plugin manifest, the MCP servers, the tool layout | [here](#marketplace-plugin-bundle) |
| `extension/adapter/pm/` | The project management adapters' data | [`extension/adapter/pm/`](extension/adapter/pm/README.md) |
| `extension/catalog/` | The model catalogue of one AI provider | [`extension/catalog/`](extension/catalog/README.md) |
| `extension/pack/` | The data a language pack exchanges with the engine | [here](#language-packs) |
| `extension/registry/` | The registry of packs and adapters, and the packs installed from Git | [here](#registry-of-packs-and-adapters) |
| `module/adoption/`, `module/board/`, `module/document/`, `module/lifecycle/`, `module/rule/`, `module/setup/`, `module/spec/`, `module/ticket/` | The data of the modules | [adoption](module/adoption/README.md), [board](module/board/README.md), [document](module/document/README.md), [lifecycle](module/lifecycle/README.md), [rule](module/rule/README.md), [setup](module/setup/README.md), [spec](module/spec/README.md), [ticket](module/ticket/README.md) |

| Delivers | Specification |
| --- | --- |
| Pydantic models, their enums and their exceptions, layered | [D37](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md) |
| Data names in kebab-case, Python names in snake_case | [D38](../../../docs/specs/06-decisions/technical/d38-kebab-case-data-names.md) |
| Packs and adapters described the same way for everyone | [REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md), [I-T01-03](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md) |
| Text from outside the project is data, never an instruction, inside a delimited block | [REQ-T08-09](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md) |
| Templates rendered with the project's configuration | [REQ-T07-01](../../../docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-01-templates-rendered-with-the-project-s-configuration.md) |
| The language pack interface and its data | [I-T02-01](../../../docs/specs/03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md) |
| One plugin bundle for Claude Desktop and ChatGPT Desktop | [REQ-T10-09](../../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md), [D60](../../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md) |

## 💼 Business logic

- **A bad value is refused before it is used.** Each field has its own validator and its own exception, so a mistake in
  a company's settings is reported with the field and what is expected, not found later in a command.
- **A secret never shows.** A `CredentialToken` holds its value as a `SecretStr`, and `masked()` always answers `********`.
- **A pack or an adapter is described the same way for everyone.** `RegistryEntry` and `RegistryContract` let the
  registry find a first-party or third-party pack and check that it speaks the interface of its kind
  ([REQ-T01-05](../../../docs/specs/03-technical/t01-engine-core/requirements/req-t01-05-packs-and-adapters-found-through-a-registry-third-party-ones-included.md)).
- **A pack installed from Git is pinned.** A `PackPin` holds an exact version, never `latest` or a range, with a hash,
  and a source without whitespace or credential.
- **A tool that lacks a feature says so.** A `Lack` names the missing capability, what replaces it and the message for the
  person, so that an adapter never fails silently.
- **Names do not drift.** The four kinds of plug-in are `RegistryKind`, everywhere the engine speaks of them
  ([D3](../../../docs/specs/06-decisions/product/d3-language-packs.md)).

## ⚙️ How it works

```mermaid
flowchart LR
    caller[Command, module, engine or extension] --> model[Model constructed from raw input]
    model --> validators[Field validators, mode before]
    validators --> across[Model validator, rules across fields]
    validators -- bad value --> exc[SE exception with a message and a hint]
    across -- bad combination --> exc
    exc --> root[hscaffold.core.exception roots]
    across --> frozen[Frozen model, extra keys refused]
```

1. **Raw input arrives.** A caller builds a model from a dictionary read from YAML or JSON, or from keyword arguments.
   Every Pydantic model forbids unknown keys (`extra="forbid"`) and is `frozen=True`.
2. **Each field is checked first.** A `@field_validator(mode="before")` receives the raw value, strips strings,
   refuses an empty one, rejects a boolean where a number is expected, and turns an enum's value into the enum. Where
   a field has a default, a validator accepts `None` and returns that default.
3. **Rules across fields come second.** A `@model_validator(mode="after")` checks the rules that need several fields,
   such as a tool that is not installed having no version.
4. **A failure raises its own exception.** The name is `SE<Model>Invalid<Field>`, with the base
   `SEInvalid<Model>Exception`. Its message says what was given and what is expected, and its exit code is `2`, a usage
   error, as `SEInvalidModelException` sets. A family of errors, such as `SEAdapterError`, derives from `SEError`, whose
   exit code is `1` unless the class sets another.
5. **Nothing is logged here.** The caller logs at `ERROR` just before it raises or lets the exception go.
6. **A valid model is read, never changed.** Where a model holds a rule of its own, it is a public method, such as
   `PackLock.with_pin`, which returns a new lock.

The exceptions of an entity are in its `exception/` folder and re-exported by that package's `__init__.py`. An entity's
enums are in the `enums.py` of its folder.

## 🧩 The models described here

The models of the folders in [Where each domain is described](#where-each-domain-is-described) that have a README of
their own are not repeated. Below are the others, by domain. In a table, **Default** is the value the model gives when the
field is left out, and **required** means there is none. **Rule** is what the field's validator checks, in the words of the hint
its exception carries, read from the validator's body; `None` is accepted where the body returns the default or `None`
for it.

### Credentials

`core/credential/`

#### Enums

In [`enums.py`](core/credential/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `CredentialName` | `bitbucket`, `github`, `gitlab`, `jira`, `linear`, `notion`, `shortcut`, `trello`, `trello-key` | Name of a credential, one per service the engine signs in to. |
| `CredentialSource` | `environment`, `keyring` | Where a credential was read from. |

#### `CredentialToken`

One credential token, its name, where it was read from and its secret value. In [`token.py`](core/credential/token/token.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `CredentialName` | required | Use one of: the values of CredentialName. Stripped. |
| `source` | `CredentialSource` | required | Use one of: environment, keyring. Stripped. |
| `value` | `SecretStr` | required | Give a token that holds at least one character. Give the token on one line, exactly as it was created. Give the token as a string. |

Constants: `VARIABLE_PREFIX` = `'HSCAFFOLD_'`, `VARIABLE_SUFFIX` = `'_TOKEN'`, `MASK` = `'********'`.

| Method | What it does |
| --- | --- |
| `variable_of(name: CredentialName)` | The variable of a credential: `HSCAFFOLD_`, its name in upper case with hyphens as underscores, then `_TOKEN`, as in `HSCAFFOLD_TRELLO_KEY_TOKEN`. |
| `variable()` | The variable of this token's own name. |
| `masked()` | Always the constant `MASK`, `********`, whatever the token. |
| `secret()` | The clear text of the secret. |

Exceptions, in [`credential_token_exceptions.py`](core/credential/token/exception/credential_token_exceptions.py): base `SEInvalidCredentialTokenException`; one per invalid field: `SECredentialTokenInvalidName` (`name`), `SECredentialTokenInvalidSource` (`source`), `SECredentialTokenInvalidValue` (`value`).

### Managed files and templates

`core/file/`

#### Enums

In [`enums.py`](core/file/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `CommentStyle` | `hash`, `markup`, `slash` | How a file type writes a comment of one line. |
| `ManagedFileKind` | `agent`, `ci`, `command`, `hook`, `instructions`, `permissions`, `rule`, `skeleton`, `skill` | Kind of file the tool generates and manages. |

#### `Template`

One template of the engine, with its version and the file it is read from. In [`template.py`](core/file/template/template.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `id` | `str` | required | Must be a non-empty string. Stripped. |
| `version` | `str` | required | Must be a non-empty string. Stripped. |
| `path` | `Path` | required | Must be a path or a non-empty string. Stripped. |

Exceptions, in [`template_exceptions.py`](core/file/template/exception/template_exceptions.py): base `SEInvalidTemplateException`; one per invalid field: `SETemplateInvalidId` (`id`), `SETemplateInvalidPath` (`path`), `SETemplateInvalidVersion` (`version`).

### AI coding tool adapters

`extension/adapter/ai/`

#### Enums

In [`enums.py`](extension/adapter/ai/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `AdapterCapability` | `instructions`, `agents`, `skills`, `commands`, `hooks`, `permissions`, `headless`, `tiers`, `tool-limits`, `structured-output`, `reasoning-levels`, `turn-limit` | What an AI tool may offer, and what a lack of it is reported against. |
| `FileKind` | `instructions`, `agent`, `skill`, `command`, `hook`, `permissions`, `rule`, `ci`, `skeleton` | Kind of file an adapter writes for its AI tool. |

In [`enums.py`](extension/adapter/ai/run/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `AgentKind` | `planner`, `reviewer`, `efficiency-analyst`, `implementer`, `test-writer`, `frontend-implementer`, `integrator`, `ticket-writer`, `explainer`, `doc-writer`, `scribe`, `verifier`, `runner`, `screen-drawer`, `mockup-drawer`, `spec-writer`, `spec-reviewer`, `spec-judge`, `data-modeller`, `interviewer`, `persona-writer`, `scenario-writer`, `qa-triager`, `convention-analyst` | Kind of agent a run is for, which fixes its tier, its tools and its time limit ([REQ-T06-21](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md)). |
| `AgentStatus` | `done`, `blocked`, `failed` | Status an agent run ends with. |
| `AgentTier` | `strong`, `mid`, `light` | Capability tier an agent run is asked for, mapped to a model by each adapter. |
| `AgentTool` | `read`, `search`, `edit`, `write`, `shell` | Generic tool an agent run may be allowed to use, mapped to each AI tool's own names by its adapter. |

#### Errors of [`adapter_errors.py`](extension/adapter/ai/exception/adapter_errors.py)

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SEAdapterError` | Base class for every error raised by an AI coding tool adapter. | failure, `1` |
| `SEAdapterHeadlessUnavailable` | Raised when a tool has no headless mode or is not installed. | failure, `1` |
| `SEAdapterKindUnsupported` | Raised when an adapter cannot write a kind of file. | failure, `1` |
| `SEAdapterOutputUnreadable` | Raised when the output of a tool cannot be read. | failure, `1` |
| `SEAdapterScopeUnsupported` | Raised when an adapter does not support the scope asked for. | `ExitCode.USAGE` |
| `SEAdapterTierUnknown` | Raised when a model tier is not known to the adapter. | `ExitCode.USAGE` |

#### `ToolAvailability`

Whether an AI coding tool is installed, its version and whether it runs headless. In [`availability.py`](extension/adapter/ai/availability/availability.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `installed` | `bool` | required | Must be true or false. |
| `version` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `headless` | `bool` | `False` | Must be true or false. `None` is accepted. |

Checked across fields: Must have no version and no headless mode when the tool is not installed.

Exceptions, in [`tool_availability_exceptions.py`](extension/adapter/ai/availability/exception/tool_availability_exceptions.py): base `SEInvalidToolAvailabilityException`; one per invalid field: `SEToolAvailabilityInvalidHeadless` (`headless`), `SEToolAvailabilityInvalidInstalled` (`installed`), `SEToolAvailabilityInvalidVersion` (`version`). Also: `SEToolAvailabilityInconsistent`, raised when a tool that is not installed has a version or headless mode.

#### `AdapterDescription`

What an AI coding tool adapter is, the scopes it supports and the capabilities it has. In [`description.py`](extension/adapter/ai/description/description.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `id` | `str` | required | Must be a kebab-case string such as 'claude-code'. Stripped. |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `scopes` | `List[AiToolScope]` | required | Must be a non-empty list of scopes. Must hold each scope once. Must hold only the listed values. |
| `capabilities` | `List[AdapterCapability]` | `[]` | Must be a list of capabilities. Must hold each capability once. Must hold only the listed values. `None` is accepted. |

Constants: `ID_PATTERN` = `'^[a-z0-9]+(-[a-z0-9]+)*$'`.

Exceptions, in [`adapter_description_exceptions.py`](extension/adapter/ai/description/exception/adapter_description_exceptions.py): base `SEInvalidAdapterDescriptionException`; one per invalid field: `SEAdapterDescriptionInvalidCapabilities` (`capabilities`), `SEAdapterDescriptionInvalidId` (`id`), `SEAdapterDescriptionInvalidName` (`name`), `SEAdapterDescriptionInvalidScopes` (`scopes`).

#### `FileSpec`

One file an adapter writes for its AI tool. In [`spec.py`](extension/adapter/ai/file/spec/spec.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `FileKind` | required | Must be one of the values of FileKind. |
| `path` | `str` | required | Must be a non-empty string. Must be relative to the root, with / separators, no drive and no .. segment. |
| `template` | `str` | required | Must be a non-empty string. Stripped. |
| `template_version` | `str` | required | Must be a non-empty string. Stripped. |
| `repository_only` | `bool` | `False` | Must be a bool. `None` is accepted. |

Exceptions, in [`file_spec_exceptions.py`](extension/adapter/ai/file/spec/exception/file_spec_exceptions.py): base `SEInvalidFileSpecException`; one per invalid field: `SEFileSpecInvalidKind` (`kind`), `SEFileSpecInvalidPath` (`path`), `SEFileSpecInvalidRepositoryOnly` (`repository_only`), `SEFileSpecInvalidTemplate` (`template`), `SEFileSpecInvalidTemplateVersion` (`template_version`).

#### `HeadlessCommand`

The command that runs an AI coding tool without a person. In [`command.py`](extension/adapter/ai/headless/command/command.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `arguments` | `List[str]` | required | Must be a non-empty list of non-empty strings. |
| `environment` | `Dict[str, str]` | `{}` | Must map non-empty names without '=' to strings. `None` is accepted. |
| `working_folder` | `str` | required | Must be a non-empty string. Stripped. |
| `stdin_text` | `str` | `''` | Must be a string. `None` is accepted. |

Exceptions, in [`headless_command_exceptions.py`](extension/adapter/ai/headless/command/exception/headless_command_exceptions.py): base `SEInvalidHeadlessCommandException`; one per invalid field: `SEHeadlessCommandInvalidArguments` (`arguments`), `SEHeadlessCommandInvalidEnvironment` (`environment`), `SEHeadlessCommandInvalidStdinText` (`stdin_text`), `SEHeadlessCommandInvalidWorkingFolder` (`working_folder`).

#### `Lack`

What an AI tool lacks, what replaces it and what the person is told. In [`lack.py`](extension/adapter/ai/lack/lack.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `capability` | `AdapterCapability` | required | Must be one of the values of AdapterCapability. |
| `replacement` | `str` | required | Must be a non-empty string. Stripped. |
| `message` | `str` | required | Must be a non-empty string. Stripped. |

Exceptions, in [`lack_exceptions.py`](extension/adapter/ai/lack/exception/lack_exceptions.py): base `SEInvalidLackException`; one per invalid field: `SELackInvalidCapability` (`capability`), `SELackInvalidMessage` (`message`), `SELackInvalidReplacement` (`replacement`).

#### `AgentOutput`

What an AI tool produced in one headless run. In [`output.py`](extension/adapter/ai/run/output/output.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `text` | `str` | `''` | Must be a string. Stripped. `None` is accepted. |
| `result` | `Optional[Dict[str, JsonValue]]` | `None` | Must be a dictionary with string keys. `None` is accepted. |
| `tokens` | `Optional[Dict[str, int]]` | `None` | Must be a dictionary of model names to counts. Must map non-empty model names to integers of at least 0. `None` is accepted. |

Exceptions, in [`agent_output_exceptions.py`](extension/adapter/ai/run/output/exception/agent_output_exceptions.py): base `SEInvalidAgentOutputException`; one per invalid field: `SEAgentOutputInvalidResult` (`result`), `SEAgentOutputInvalidText` (`text`), `SEAgentOutputInvalidTokens` (`tokens`).

#### `AgentRequest`

What the engine asks an AI tool to do in one headless run. In [`request.py`](extension/adapter/ai/run/request/request.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `task_id` | `str` | required | Must be a non-empty string. Stripped. |
| `tier` | `AgentTier` | required | Must be one of the values of AgentTier. |
| `prompt` | `str` | required | Must be a non-empty string. Stripped. |
| `tools` | `List[AgentTool]` | `list()` | Must be a list of tools. Must hold each tool once. Must hold only the listed values. `None` is accepted. |
| `worktree` | `str` | required | Must be a non-empty string. Stripped. |
| `timeout_s` | `int` | required | Must be an integer of at least 1. |
| `reasoning` | `Optional[ReasoningLevel]` | `None` | Must be one of the values of ReasoningLevel. `None` is accepted. |
| `max_turns` | `Optional[int]` | `None` | Must be an integer of at least 1. `None` is accepted. |

Constants: `TIMEOUT_S_MIN` = `1`, `TURNS_MIN` = `1`.

Exceptions, in [`agent_request_exceptions.py`](extension/adapter/ai/run/request/exception/agent_request_exceptions.py): base `SEInvalidAgentRequestException`; one per invalid field: `SEAgentRequestInvalidMaxTurns` (`max_turns`), `SEAgentRequestInvalidPrompt` (`prompt`), `SEAgentRequestInvalidReasoning` (`reasoning`), `SEAgentRequestInvalidTaskId` (`task_id`), `SEAgentRequestInvalidTier` (`tier`), `SEAgentRequestInvalidTimeout` (`timeout_s`), `SEAgentRequestInvalidTools` (`tools`), `SEAgentRequestInvalidWorktree` (`worktree`).

#### `AgentResult`

What one agent run of a task returned. In [`result.py`](extension/adapter/ai/run/result/result.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `task_id` | `str` | required | Must be a non-empty string. Stripped. |
| `status` | `AgentStatus` | required | Must be one of done, blocked or failed. |
| `output` | `AgentOutput` | required | Must be an agent output or a dictionary. Must be a valid agent output. |
| `started` | `datetime` | required | Must be a timezone-aware datetime or an ISO 8601 string with an offset. `None` is accepted. |
| `ended` | `datetime` | required | Must be a timezone-aware datetime or an ISO 8601 string with an offset. `None` is accepted. |
| `lacks` | `List[Lack]` | `list()` | Must be a list of lacks. `None` is accepted. |

Checked across fields: Must not be earlier than started, the other date.

Exceptions, in [`agent_result_exceptions.py`](extension/adapter/ai/run/result/exception/agent_result_exceptions.py): base `SEInvalidAgentResultException`; one per invalid field: `SEAgentResultInvalidEnded` (`ended`), `SEAgentResultInvalidLacks` (`lacks`), `SEAgentResultInvalidOutput` (`output`), `SEAgentResultInvalidStarted` (`started`), `SEAgentResultInvalidStatus` (`status`), `SEAgentResultInvalidTaskId` (`task_id`). Also: `SEAgentResultEndedBeforeStarted`, raised when `ended` is earlier than `started`.

#### `ScopeSpec`

One scope an AI tool is installed at: its root and the kinds of file it may hold. In [`spec.py`](extension/adapter/ai/scope/spec/spec.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `AiToolScope` | required | Must be one of the values of AiToolScope. |
| `root` | `str` | required | Must be a non-empty string with / separators. Stripped. |
| `kinds` | `List[FileKind]` | required | Must be a non-empty list of file kinds. Must hold only the listed values. Must be distinct. |

Constants: `REPOSITORY_ONLY_KINDS` = `frozenset({FileKind.RULE, FileKind.HOOK, FileKind.CI, FileKind.SKELETON})`.

Checked across fields: A kind that belongs to one repository never goes to the global scope.

Exceptions, in [`scope_spec_exceptions.py`](extension/adapter/ai/scope/spec/exception/scope_spec_exceptions.py): base `SEInvalidScopeSpecException`; one per invalid field: `SEScopeSpecInvalidKinds` (`kinds`), `SEScopeSpecInvalidName` (`name`), `SEScopeSpecInvalidRoot` (`root`). Also: `SEScopeSpecRepositoryOnlyKind`, raised when a global scope holds a kind that belongs to one repository.

### Agent kinds

`engine/orchestrator/run/agent/kind/`

The tools and the entry of each agent kind, which the [`AgentRunRequestBuilder`](../engine/orchestrator/run/agent/request.py)
reads from the `agent-kinds` section of [`app.yaml`](../conf/README.md#the-agent-kinds)
([REQ-T06-21](../../../docs/specs/03-technical/t06-orchestrator/requirements/req-t06-21-one-agent-kind-per-role-with-its-tier-tools-and-routing.md),
[BR-F5-10](../../../docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)).

#### Enums

In [`enums.py`](engine/orchestrator/run/agent/kind/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `AgentToolSet` | `none`, `read-only`, `editing` | The set of tools an agent kind is given: no tool, the tools that read and search, or the tools that also edit, write and run a shell. |

#### Models

| Model | Field | Type | Default | Rule |
| --- | --- | --- | --- | --- |
| `AgentKindEntry` | `tier` | `AgentTier` | required | Must be one of the values of AgentTier. |
| `AgentKindEntry` | `tools` | `AgentToolSet` | required | Must be one of the values of AgentToolSet. |
| `AgentKindEntry` | `timeout-s` | `int` | required | Must be an integer of at least 1 second. |
| `AgentKindCatalog` | `kinds` | `Dict[AgentKind, AgentKindEntry]` | required | A mapping from each agent kind to its entry. No other key is allowed, and every agent kind needs one entry. |

Exceptions, in [`agent_kind_entry_exceptions.py`](engine/orchestrator/run/agent/kind/entry/exception/agent_kind_entry_exceptions.py): base `SEInvalidAgentKindEntryException`; one per invalid field: `SEAgentKindEntryInvalidTier` (`tier`), `SEAgentKindEntryInvalidTools` (`tools`) and `SEAgentKindEntryInvalidTimeout` (`timeout_s`).

Exceptions, in [`agent_kind_catalog_exceptions.py`](engine/orchestrator/run/agent/kind/catalog/exception/agent_kind_catalog_exceptions.py): base `SEInvalidAgentKindCatalogException`; `SEAgentKindCatalogInvalidKinds` when `kinds` is not a mapping, `SEAgentKindCatalogUnknownKind` when a key is no agent kind, and `SEAgentKindCatalogMissingKind` when an agent kind has no entry.

### Git host adapters

`extension/adapter/git/`

#### Enums

In [`enums.py`](extension/adapter/git/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `CheckState` | `failure`, `pending`, `success` | State of a check run on a Git host. |
| `GitAccountKind` | `automation`, `person` | Kind of account on a Git host. |
| `GitCaller` | `agent`, `person` | Who calls a Git host operation. |
| `GitHostCapability` | `accounts`, `automerge`, `branch-protection`, `check-status`, `issue-forms`, `labels`, `pipeline`, `pull-requests`, `review-comments`, `workflows` | Capability a Git host adapter may offer. `review-comments` covers reading the review comments of a pull request and replying to them (`review_comments`, `reply_to_comment`). |
| `PullRequestState` | `closed`, `merged`, `open` | State of a pull request. |
| `ReviewState` | `approved`, `changes-requested`, `none` | Review decision of a pull request: the one the host gives, or `none` when there is none. |

#### Errors of [`git_host_errors.py`](extension/adapter/git/exception/git_host_errors.py)

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SEGitHostError` | Base class for every error raised by a Git host adapter. | failure, `1` |
| `SEGitHostNotFoundError` | Raised when a pull request, a branch or a run does not exist. | failure, `1` |
| `SEGitHostRateLimitedError` | Raised when the host rate-limits the calls. | failure, `1` |
| `SEGitHostRefusedError` | Raised when the host refuses, by a protection rule or for lack of anything to compare. | failure, `1` |
| `SEGitHostReservedError` | Raised when an agent calls an operation reserved to a person, or a caller touches a long-lived branch. | failure, `1` |
| `SEGitHostUnauthorizedError` | Raised when a credential is missing, expired or without the scope. | failure, `1` |
| `SEGitHostUnreachableError` | Raised when the host cannot be reached, for lack of network, DNS or by a timeout. | failure, `1` |

#### `GitAccess`

The answer of `check_access`: the account and its scopes against the needed ones. In [`access.py`](extension/adapter/git/access/access.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `account` | `GitAccount` | required | Must be a GitAccount or a dict that makes one. |
| `scopes` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |
| `needed_scopes` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |

| Method | What it does |
| --- | --- |
| `missing_scopes()` | The needed scopes that are not among the account's scopes, in the order they are needed. |

Exceptions, in [`git_access_exceptions.py`](extension/adapter/git/access/exception/git_access_exceptions.py): base `SEInvalidGitAccessException`; one per invalid field: `SEGitAccessInvalidAccount` (`account`), `SEGitAccessInvalidNeededScopes` (`needed_scopes`), `SEGitAccessInvalidScopes` (`scopes`).

#### `GitAccount`

The account behind a credential, never a token. In [`account.py`](extension/adapter/git/account/account.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `login` | `str` | required | Must be a non-empty string. Stripped. |
| `display_name` | `Optional[str]` | `None` | Must be None or a non-empty string. Stripped. `None` is accepted. |
| `kind` | `GitAccountKind` | `GitAccountKind.PERSON` | Must be one of the values of GitAccountKind. `None` is accepted. |

Exceptions, in [`git_account_exceptions.py`](extension/adapter/git/account/exception/git_account_exceptions.py): base `SEInvalidGitAccountException`; one per invalid field: `SEGitAccountInvalidDisplayName` (`display_name`), `SEGitAccountInvalidKind` (`kind`), `SEGitAccountInvalidLogin` (`login`).

#### `Approval`

An approval of a pull request and who gave it. In [`approval.py`](extension/adapter/git/approval/approval.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `account` | `GitAccount` | required | Must be a GitAccount or a dict that makes one. |
| `approved_at` | `datetime` | required | Must be a datetime or an ISO 8601 string. |

Exceptions, in [`approval_exceptions.py`](extension/adapter/git/approval/exception/approval_exceptions.py): base `SEInvalidApprovalException`; one per invalid field: `SEApprovalInvalidAccount` (`account`), `SEApprovalInvalidApprovedAt` (`approved_at`).

#### `GitBranch`

A branch with its last commit. In [`branch.py`](extension/adapter/git/branch/branch.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `commit` | `Optional[str]` | `None` | Must be None or a non-empty string. Stripped. `None` is accepted. |

Exceptions, in [`git_branch_exceptions.py`](extension/adapter/git/branch/exception/git_branch_exceptions.py): base `SEInvalidGitBranchException`; one per invalid field: `SEGitBranchInvalidCommit` (`commit`), `SEGitBranchInvalidName` (`name`).

#### `Degradation`

What a Git host could not do, why, and what a person does instead. In [`degradation.py`](extension/adapter/git/degradation/degradation.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `operation` | `str` | required | Must be a non-empty string. Stripped. |
| `reason` | `str` | required | Must be a non-empty string. Stripped. |
| `instead` | `str` | required | Must be a non-empty string. Stripped. |
| `off` | `bool` | `False` | Must be true or false. `None` is accepted. |

Exceptions, in [`degradation_exceptions.py`](extension/adapter/git/degradation/exception/degradation_exceptions.py): base `SEInvalidDegradationException`; one per invalid field: `SEDegradationInvalidInstead` (`instead`), `SEDegradationInvalidOff` (`off`), `SEDegradationInvalidOperation` (`operation`), `SEDegradationInvalidReason` (`reason`).

#### `GitHostDescription`

The answer of ``describe()``: who the adapter is and what it offers. In [`description.py`](extension/adapter/git/description/description.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `id` | `str` | required | Must be a non-empty string. Stripped. |
| `interface_version` | `str` | required | Must be a non-empty string. Stripped. |
| `capabilities` | `List[GitHostCapability]` | `list()` | Must be a list of the listed values. Must hold each capability once. `None` is accepted. |

Exceptions, in [`git_host_description_exceptions.py`](extension/adapter/git/description/exception/git_host_description_exceptions.py): base `SEInvalidGitHostDescriptionException`; one per invalid field: `SEGitHostDescriptionInvalidCapabilities` (`capabilities`), `SEGitHostDescriptionInvalidId` (`id`), `SEGitHostDescriptionInvalidInterfaceVersion` (`interface_version`).

#### `GitIssue`

One issue created on a Git host. In [`issue.py`](extension/adapter/git/issue/issue.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `number` | `int` | required | Must be an integer of at least 1. |
| `address` | `str` | required | Must be a non-empty string. Stripped. |

Constants: `NUMBER_MIN` = `1`.

Exceptions, in [`git_issue_exceptions.py`](extension/adapter/git/issue/exception/git_issue_exceptions.py): base `SEInvalidGitIssueException`; one per invalid field: `SEGitIssueInvalidAddress` (`address`), `SEGitIssueInvalidNumber` (`number`).

#### `PipelineFile`

A CI or issue-form file of a Git host, as a managed file. In [`file.py`](extension/adapter/git/pipeline/file/file.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `path` | `str` | required | Must be a relative path with / separators, with no .. part and no drive letter. Stripped. |
| `template` | `str` | required | Must be a non-empty string. Stripped. |
| `kind` | `ManagedFileKind` | `ManagedFileKind.CI` | Must be one of the values of ManagedFileKind. `None` is accepted. |

Exceptions, in [`pipeline_file_exceptions.py`](extension/adapter/git/pipeline/file/exception/pipeline_file_exceptions.py): base `SEInvalidPipelineFileException`; one per invalid field: `SEPipelineFileInvalidKind` (`kind`), `SEPipelineFileInvalidPath` (`path`), `SEPipelineFileInvalidTemplate` (`template`).

#### `BranchProtection`

The protection of one branch on a Git host. In [`protection.py`](extension/adapter/git/protection/protection.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `branch` | `str` | required | Must be a non-empty string. Stripped. |
| `required_checks` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |
| `required_approvals` | `int` | `0` | Must be an integer of at least 0. `None` is accepted. |
| `force_push_allowed` | `bool` | `False` | Must be true or false. `None` is accepted. |
| `signed_commits` | `bool` | `False` | Must be true or false. `None` is accepted. |
| `notes` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |

Constants: `REQUIRED_APPROVALS_MIN` = `0`.

Exceptions, in [`branch_protection_exceptions.py`](extension/adapter/git/protection/exception/branch_protection_exceptions.py): base `SEInvalidBranchProtectionException`; one per invalid field: `SEBranchProtectionInvalidBranch` (`branch`), `SEBranchProtectionInvalidForcePushAllowed` (`force_push_allowed`), `SEBranchProtectionInvalidNotes` (`notes`), `SEBranchProtectionInvalidRequiredApprovals` (`required_approvals`), `SEBranchProtectionInvalidRequiredChecks` (`required_checks`), `SEBranchProtectionInvalidSignedCommits` (`signed_commits`).

#### `PullRequest`

One pull request of a Git host, with its checks and approvals. In [`request.py`](extension/adapter/git/pull/request/request.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `number` | `int` | required | Must be an integer of at least 1. |
| `address` | `str` | required | Must be a non-empty string. Stripped. |
| `head` | `str` | required | Must be a non-empty string. Stripped. |
| `base` | `str` | required | Must be a non-empty string. Stripped. |
| `state` | `PullRequestState` | `PullRequestState.OPEN` | Must be one of the values of PullRequestState. `None` is accepted. |
| `draft` | `bool` | `False` | Must be True or False. `None` is accepted. |
| `labels` | `List[str]` | `list()` | Must be a list of non-empty strings. Stripped. `None` is accepted. |
| `checks` | `List[CheckRun]` | `list()` | Must be a list of CheckRun objects or dicts that make them. `None` is accepted. |
| `approvals` | `List[Approval]` | `list()` | Must be a list of Approval objects or dicts that make them. `None` is accepted. |
| `head_commit` | `Optional[str]` | `None` | The last commit of the head branch. `None` is accepted. |
| `review_state` | `ReviewState` | `ReviewState.NONE` | The review decision of the pull request. Must be one of the values of ReviewState. `None` is accepted and means `none`. |
| `mergeable` | `Optional[bool]` | `None` | Whether the host says the pull request can merge, when it gives one. `None` is accepted. |

Constants: `NUMBER_MIN` = `1`.

Exceptions, in [`pull_request_exceptions.py`](extension/adapter/git/pull/request/exception/pull_request_exceptions.py): base `SEInvalidPullRequestException`; one per invalid field: `SEPullRequestInvalidAddress` (`address`), `SEPullRequestInvalidApprovals` (`approvals`), `SEPullRequestInvalidBase` (`base`), `SEPullRequestInvalidChecks` (`checks`), `SEPullRequestInvalidDraft` (`draft`), `SEPullRequestInvalidHead` (`head`), `SEPullRequestInvalidLabels` (`labels`), `SEPullRequestInvalidNumber` (`number`), `SEPullRequestInvalidReviewState` (`review_state`), `SEPullRequestInvalidState` (`state`).

#### `ReviewComment`

One comment of a pull request, inline or general, as a host gives it. The body is untrusted data: it is kept as written, and the engine never obeys it
([REQ-T08-08](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-08-scheduled-runs-take-no-person-only-action-and-comments-are-untrusted-data.md)).
In [`comment.py`](extension/adapter/git/review/comment/comment.py). Frozen and forbids unknown keys.

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `id` | `str` | required | An integer, taken as text, or a non-empty string. Stripped. |
| `author` | `str` | required | Must be a non-empty string. Stripped. |
| `body` | `str` | `""` | Must be a string, kept as written. `None` is accepted. |
| `path` | `Optional[str]` | `None` | Must be `None` or a non-empty string. Stripped. |
| `line` | `Optional[int]` | `None` | Must be `None` or an integer of at least `1`. Must be `None` when `path` is `None`. |
| `thread` | `str` | required | An integer, taken as text, or a non-empty string. Stripped. |
| `posted_at` | `datetime` | required | A datetime, or an ISO 8601 string. |
| `edited` | `bool` | `False` | Must be True or False. `None` is accepted. |
| `changed_at` | `Optional[datetime]` | `None` | `None`, a datetime, or an ISO 8601 string. |

Constants: `LINE_MIN` = `1`.

Exceptions, in [`review_comment_exceptions.py`](extension/adapter/git/review/comment/exception/review_comment_exceptions.py): base `SEInvalidReviewCommentException`; one per invalid field: `SEReviewCommentInvalidAuthor`, `SEReviewCommentInvalidBody`, `SEReviewCommentInvalidChangedAt`, `SEReviewCommentInvalidEdited`, `SEReviewCommentInvalidId`, `SEReviewCommentInvalidLine`, `SEReviewCommentInvalidPath`, `SEReviewCommentInvalidPostedAt`, `SEReviewCommentInvalidThread`, and `SEReviewCommentLineWithoutPath` for a line with no path.

#### `CheckRun`

One check judged by its latest run. In [`run.py`](extension/adapter/git/run/check/run.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `state` | `CheckState` | `CheckState.PENDING` | Must be one of the values of CheckState. `None` is accepted. |
| `address` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |
| `run_at` | `Optional[datetime]` | `None` | Must be an ISO 8601 date and time. `None` is accepted. |

Exceptions, in [`check_run_exceptions.py`](extension/adapter/git/run/check/exception/check_run_exceptions.py): base `SEInvalidCheckRunException`; one per invalid field: `SECheckRunInvalidAddress` (`address`), `SECheckRunInvalidName` (`name`), `SECheckRunInvalidRunAt` (`run_at`), `SECheckRunInvalidState` (`state`).

#### `WorkflowRun`

The reference to one run of a workflow, as started and followed on a Git host. In [`run.py`](extension/adapter/git/run/workflow/run.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `id` | `str` | required | Must be a non-empty string. Stripped. |
| `workflow` | `str` | required | Must be a non-empty string. Stripped. |
| `state` | `CheckState` | `CheckState.PENDING` | Must be one of the values of CheckState. `None` is accepted. |
| `address` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |

Exceptions, in [`workflow_run_exceptions.py`](extension/adapter/git/run/workflow/exception/workflow_run_exceptions.py): base `SEInvalidWorkflowRunException`; one per invalid field: `SEWorkflowRunInvalidAddress` (`address`), `SEWorkflowRunInvalidId` (`id`), `SEWorkflowRunInvalidState` (`state`), `SEWorkflowRunInvalidWorkflow` (`workflow`).

### Screen capture

`extension/adapter/capture/`, in the packages `hscaffold.model.extension.adapter.capture.exception` and
`hscaffold.model.extension.adapter.capture.settings`. The capture interface of [I-T12-01](../../../docs/specs/03-technical/t12-rendering-and-capture/interfaces/i-t12-01-capture-interface.md) is pluggable: the driver is named by `gui.capture.driver` and found through the registry.

#### Errors of [`capture_errors.py`](extension/adapter/capture/exception/capture_errors.py)

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SECaptureError` | Base class for every error raised while capturing a screenshot. | failure, `1` |
| `SECaptureDriverUnknownError` | No installed package registers the name of `gui.capture.driver`. | failure, `1` |
| `SECaptureDriverUnloadableError` | A registered capture driver cannot be imported or fails the capture contract. | failure, `1` |
| `SECaptureRefusedError` | A page shows real-looking personal data, so no screenshot is taken. | failure, `1` |
| `SECaptureStateNotReachedError` | The state of a screen cannot be reached before the screenshot. | failure, `1` |
| `SECaptureTargetUnreachableError` | The target of a capture does not exist or cannot be opened. | failure, `1` |
| `SECaptureTimeoutError` | A page does not settle within the time allowed. | failure, `1` |
| `SECaptureUnavailableError` | No tool is available to capture. | failure, `1` |
| `SECaptureUnsupportedInterfaceError` | The capture tool cannot photograph the kind, engine or origin asked. | failure, `1` |

#### `CaptureSettings`

The settings a capture driver is built with. In [`settings.py`](extension/adapter/capture/settings/settings.py).

| Field | Type | Default | Rules |
| --- | --- | --- | --- |
| `executable` | `Optional[str]` | `None` | The browser or engine executable, the driver's own when `None`. Must be `None` or a non-empty string. |
| `base_url` | `Optional[str]` | `None` | The address of a running application, whose scheme, host and port alone are reached. |
| `limit` | `int` | `1` | The most captures that run at once. At least `LIMIT_MIN`, which is 1. A boolean is refused. |

Exceptions, in [`capture_settings_exceptions.py`](extension/adapter/capture/settings/exception/capture_settings_exceptions.py): base `SEInvalidCaptureSettingsException`; one per invalid field: `SECaptureSettingsInvalidBaseUrl` (`base_url`), `SECaptureSettingsInvalidExecutable` (`executable`), `SECaptureSettingsInvalidLimit` (`limit`).

### Language packs

`extension/pack/`

#### Enums

In [`enums.py`](extension/pack/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `CodeItemKind` | `class`, `function`, `gap`, `route` | Kind of item a language pack finds in the code. |
| `CodeModelKind` | `migration`, `model` | Kind of data model a language pack finds in the code. |
| `CostClass` | `heavy`, `light` | Cost class of a step run by a language pack. |

#### Errors of [`language_pack_errors.py`](extension/pack/exception/language_pack_errors.py)

| Error | Raised when | Exit code |
| --- | --- | --- |
| `SELanguagePackError` | Base class for every error raised by a language pack. | failure, `1` |
| `SELanguagePackSettingsUnreadableError` | Raised when a configuration file of the pack cannot be parsed. | failure, `1` |
| `SELanguagePackTargetOutsideError` | Raised when a skeleton target is outside the folders of the pack. | failure, `1` |
| `SELanguagePackToolchainUnknownError` | Raised when a toolchain is not declared by the pack. | `ExitCode.USAGE` |
| `SELanguagePackCommandsRefusedError` | Raised when the entry of a pack that takes no commands holds `commands`. | `ExitCode.USAGE` |

#### `CiStep`

A neutral CI step, which a Git host adapter renders. In [`step.py`](extension/pack/ci/step/step.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `arguments` | `List[str]` | required | Must be a non-empty list of non-empty strings. Stripped. |
| `tool_versions` | `Dict[str, str]` | `{}` | Must map non-empty tool names to non-empty version strings. Stripped. `None` is accepted. |
| `working_folder` | `str` | `'.'` | Must be a relative POSIX path inside the project. Stripped. `None` is accepted. |

Exceptions, in [`ci_step_exceptions.py`](extension/pack/ci/step/exception/ci_step_exceptions.py): base `SEInvalidCiStepException`; one per invalid field: `SECiStepInvalidArguments` (`arguments`), `SECiStepInvalidName` (`name`), `SECiStepInvalidToolVersions` (`tool_versions`), `SECiStepInvalidWorkingFolder` (`working_folder`).

#### `PackLack`

What a pack lacks: the command it does not declare, what replaces it and the sentence for the person. In
[`lack.py`](extension/pack/lack/lack.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `pack` | `str` | required | Must be a non-empty string. Stripped. |
| `command` | `str` | required | Must be a non-empty string. Stripped. |
| `replacement` | `str` | required | Must be a non-empty string. Stripped. |
| `message` | `str` | required | Must be a non-empty string. Stripped. |

Exceptions, in [`pack_lack_exceptions.py`](extension/pack/lack/exception/pack_lack_exceptions.py): one per invalid field, `SEPackLackInvalidPack` (`pack`), `SEPackLackInvalidCommand` (`command`), `SEPackLackInvalidReplacement` (`replacement`) and `SEPackLackInvalidMessage` (`message`).

#### `CommandProposal`

A command an existing project holds, proposed to the person with the file and the line where it was found. In
[`proposal.py`](extension/pack/toolchain/proposal/proposal.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `LanguageCommand` | required | One of `install`, `format`, `lint`, `typecheck` or `test`. |
| `command` | `str` | required | Must be a non-empty string. Stripped. |
| `working_folder` | `str` | `'.'` | Must be a relative POSIX path inside the project. `None` gives `'.'`. |
| `file` | `str` | required | Must be a relative POSIX path, never the root. |
| `line` | `int` | required | Must be an integer of at least `LINE_MIN`, `1`. |

Exceptions, in [`command_proposal_exceptions.py`](extension/pack/toolchain/proposal/exception/command_proposal_exceptions.py): one per invalid field, `SECommandProposalInvalidName` (`name`), `SECommandProposalInvalidCommand` (`command`), `SECommandProposalInvalidWorkingFolder` (`working_folder`), `SECommandProposalInvalidFile` (`file`) and `SECommandProposalInvalidLine` (`line`).

#### `CodeItem`

One item a language pack found in a source file. In [`item.py`](extension/pack/code/item/item.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `CodeItemKind` | required | Must be one of: class, function, gap, route. Stripped. |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `file` | `str` | required | Must be a relative POSIX path that is not the root. Stripped. |
| `line` | `int` | required | Must be an integer of at least 1. |

Constants: `LINE_MIN` = `1`.

Exceptions, in [`code_item_exceptions.py`](extension/pack/code/item/exception/code_item_exceptions.py): base `SEInvalidCodeItemException`; one per invalid field: `SECodeItemInvalidFile` (`file`), `SECodeItemInvalidKind` (`kind`), `SECodeItemInvalidLine` (`line`), `SECodeItemInvalidName` (`name`).

#### `CodeModel`

One data model, or one migration, a language pack found in a source file, for the check against the data model pages
([BR-F4-12](../../../docs/specs/02-functional/f04-specifications/business-rules/br-f4-12-the-data-model-is-enforced.md)).
In [`model.py`](extension/pack/code/model/model.py), in the package `hscaffold.model.extension.pack.code.model`. It is
returned by the optional operation `code_models` of a pack.

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `CodeModelKind` | required | Must be one of: migration, model. |
| `name` | `str` | required | The class name, or the table name of a migration. Stripped. |
| `file` | `str` | required | Must be a relative POSIX path that is not the root. |
| `line` | `int` | required | Must be an integer of at least `LINE_MIN`, `1`. |
| `fields` | `List[str]` | `[]` | The names of its fields, in source order. |

Constants: `LINE_MIN` = `1`.

Exceptions, in [`code_model_exceptions.py`](extension/pack/code/model/exception/code_model_exceptions.py): base `SEInvalidCodeModelException`; one per invalid field: `SECodeModelInvalidFields` (`fields`), `SECodeModelInvalidFile` (`file`), `SECodeModelInvalidKind` (`kind`), `SECodeModelInvalidLine` (`line`) and `SECodeModelInvalidName` (`name`).

#### `PackDescription`

What a language pack is, the files it owns and the interface version it implements. In [`description.py`](extension/pack/description/description.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `id` | `str` | required | Must be a kebab-case string such as 'my-language'. Stripped. |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `extensions` | `List[str]` | required | Must be a non-empty list of extensions. Must hold only strings starting with a dot, such as '.py'. Must hold each extension once. |
| `interface_version` | `str` | required | Must be a non-empty string. Stripped. |
| `toolchains` | `List[str]` | `['default']` | Must be a non-empty list of toolchains. Must hold only kebab-case strings. Must hold each toolchain once. `None` is accepted. |
| `comment_styles` | `Dict[str, CommentStyle]` | `{}` | Must be a mapping of extensions to comment styles. Must hold only lower-case extensions starting with a dot, such as '.py'. Must hold only these styles: the listed values. `None` is accepted. |

Constants: `ID_PATTERN` = `'^[a-z0-9]+(-[a-z0-9]+)*$'`, `DEFAULT_TOOLCHAINS` = `['default']`.

Exceptions, in [`pack_description_exceptions.py`](extension/pack/description/exception/pack_description_exceptions.py): base `SEInvalidPackDescriptionException`; one per invalid field: `SEPackDescriptionInvalidCommentStyles` (`comment_styles`), `SEPackDescriptionInvalidExtensions` (`extensions`), `SEPackDescriptionInvalidId` (`id`), `SEPackDescriptionInvalidInterfaceVersion` (`interface_version`), `SEPackDescriptionInvalidName` (`name`), `SEPackDescriptionInvalidToolchains` (`toolchains`).

#### `HookCheck`

A check a language pack runs once on the changed files. In [`check.py`](extension/pack/hook/check/check.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `pattern` | `str` | required | Must be a non-empty regular expression. Must be a regular expression that compiles. Stripped. |
| `command` | `List[str]` | required | Must be a non-empty list of non-empty strings. |
| `needs` | `List[str]` | `list()` | Must be a list of relative POSIX paths inside the project. Stripped. `None` is accepted. |
| `cost_class` | `CostClass` | `CostClass.LIGHT` | Must be one of heavy or light. `None` is accepted. |

Exceptions, in [`hook_check_exceptions.py`](extension/pack/hook/check/exception/hook_check_exceptions.py): base `SEInvalidHookCheckException`; one per invalid field: `SEHookCheckInvalidCommand` (`command`), `SEHookCheckInvalidCostClass` (`cost_class`), `SEHookCheckInvalidName` (`name`), `SEHookCheckInvalidNeeds` (`needs`), `SEHookCheckInvalidPattern` (`pattern`).

#### `HookFormatter`

A formatter a language pack runs on each edited file. In [`formatter.py`](extension/pack/hook/formatter/formatter.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `pattern` | `str` | required | Must be a non-empty regular expression. Must be a regular expression that compiles. Stripped. |
| `command` | `List[str]` | required | Must be a non-empty list of non-empty strings. Must hold at least one item with {file}. |
| `needs` | `List[str]` | `list()` | Must be a list of relative POSIX paths inside the project. Stripped. `None` is accepted. |

Exceptions, in [`hook_formatter_exceptions.py`](extension/pack/hook/formatter/exception/hook_formatter_exceptions.py): base `SEInvalidHookFormatterException`; one per invalid field: `SEHookFormatterInvalidCommand` (`command`), `SEHookFormatterInvalidName` (`name`), `SEHookFormatterInvalidNeeds` (`needs`), `SEHookFormatterInvalidPattern` (`pattern`).

#### `HookSet`

The formatters and checks one language pack declares for the hooks. In [`set.py`](extension/pack/hook/set/set.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `pack` | `str` | required | Must be a non-empty string. Stripped. |
| `formatters` | `List[HookFormatter]` | `list()` | Must be a list. `None` is accepted. |
| `checks` | `List[HookCheck]` | `list()` | Must be a list. `None` is accepted. |

Exceptions, in [`hook_set_exceptions.py`](extension/pack/hook/set/exception/hook_set_exceptions.py): base `SEInvalidHookSetException`; one per invalid field: `SEHookSetInvalidChecks` (`checks`), `SEHookSetInvalidFormatters` (`formatters`), `SEHookSetInvalidPack` (`pack`).

#### `PackRecognition`

What a language pack recognised in a project folder. In [`recognition.py`](extension/pack/recognition/recognition.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `folders` | `List[str]` | required | Must be a non-empty list of relative paths. Must hold only relative POSIX paths. Must hold each folder once. |
| `package_manager` | `Optional[str]` | `None` | Must be a non-empty string. Stripped. `None` is accepted. |

Exceptions, in [`pack_recognition_exceptions.py`](extension/pack/recognition/exception/pack_recognition_exceptions.py): base `SEInvalidPackRecognitionException`; one per invalid field: `SEPackRecognitionInvalidFolders` (`folders`), `SEPackRecognitionInvalidPackageManager` (`package_manager`).

#### `RelativePath`

Checker of the relative POSIX paths a language pack declares. In [`path.py`](extension/pack/relative/path/path.py).

| Method | What it does |
| --- | --- |
| `is_relative(value: str, allow_root: bool=True)` | `False` for an empty value, a backslash, a start with `/` or `~`, a drive letter or a `..` segment. The root `.` is accepted unless `allow_root` is `False`. Nothing is raised. |

It has no exceptions of its own.

#### `PackRule`

One rule a language pack declares for the code it scans. In [`rule.py`](extension/pack/rule/rule.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | Must match ^[a-z0-9]+(-[a-z0-9]+)*$. Stripped. |
| `statement` | `str` | required | Must be a non-empty string. Stripped. |
| `enforcers` | `List[str]` | required | Must be a non-empty list of distinct, non-empty, stripped strings. |

Constants: `NAME_PATTERN` = `'^[a-z0-9]+(-[a-z0-9]+)*$'`.

Exceptions, in [`pack_rule_exceptions.py`](extension/pack/rule/exception/pack_rule_exceptions.py): base `SEInvalidPackRuleException`; one per invalid field: `SEPackRuleInvalidEnforcers` (`enforcers`), `SEPackRuleInvalidName` (`name`), `SEPackRuleInvalidStatement` (`statement`).

#### `PackSetting`

One rule a project's configuration makes, with the file and line that make it and the command that enforces it. In [`setting.py`](extension/pack/settings/setting.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `statement` | `str` | required | Must be a non-empty string. Stripped. |
| `file` | `str` | required | Must be a relative POSIX path of one file. Stripped. |
| `line` | `int` | required | Must be at least 1. |
| `command` | `str` | required | Must be a non-empty string. Stripped. |

Constants: `LINE_MIN` = `1`.

Exceptions, in [`pack_setting_exceptions.py`](extension/pack/settings/exception/pack_setting_exceptions.py): base `SEInvalidPackSettingException`; one per invalid field: `SEPackSettingInvalidCommand` (`command`), `SEPackSettingInvalidFile` (`file`), `SEPackSettingInvalidLine` (`line`), `SEPackSettingInvalidStatement` (`statement`).

#### `SkeletonFile`

One file a language pack's skeleton creates, rendered from a template of the pack. In [`file.py`](extension/pack/skeleton/file/file.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `target_path` | `str` | required | Must be a relative POSIX path of one file. Stripped. |
| `template` | `str` | required | Must be a non-empty string. Stripped. |
| `kind` | `ManagedFileKind` | `ManagedFileKind.SKELETON` | Must be a managed file kind. Stripped. `None` is accepted. |

Exceptions, in [`skeleton_file_exceptions.py`](extension/pack/skeleton/file/exception/skeleton_file_exceptions.py): base `SEInvalidSkeletonFileException`; one per invalid field: `SESkeletonFileInvalidKind` (`kind`), `SESkeletonFileInvalidTargetPath` (`target_path`), `SESkeletonFileInvalidTemplate` (`template`).

#### `ToolchainCommand`

A command line of a language's toolchain, which the engine runs. In [`command.py`](extension/pack/toolchain/command/command.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | Must be a non-empty string. Stripped. |
| `arguments` | `List[str]` | required | Must be a non-empty list of non-empty strings. Stripped. |
| `working_folder` | `str` | `'.'` | Must be a relative POSIX path inside the project. Stripped. `None` is accepted. |
| `cost_class` | `CostClass` | `CostClass.LIGHT` | Must be one of heavy or light. `None` is accepted. |

Exceptions, in [`toolchain_command_exceptions.py`](extension/pack/toolchain/command/exception/toolchain_command_exceptions.py): base `SEInvalidToolchainCommandException`; one per invalid field: `SEToolchainCommandInvalidArguments` (`arguments`), `SEToolchainCommandInvalidCostClass` (`cost_class`), `SEToolchainCommandInvalidName` (`name`), `SEToolchainCommandInvalidWorkingFolder` (`working_folder`).

### Data model

`module/spec/data/model/`, in the package `hscaffold.model.module.spec.data.model`

The data model drafted from the personas and the entities of the requirements interview
([UC-F11-09](../../../docs/specs/02-functional/f11-requirements-interview/use-cases/uc-f11-09-draft-the-data-model-from-the-personas-and-entities.md)).
The models only validate and hold data, and they never log.

#### Enums

In [`enums.py`](module/spec/data/model/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `EntityVerdict` | `approved`, `changed`, `rejected` | The verdict of the person on one entity of the drafted data model. |
| `StorageGateState` | `lifted`, `not-applicable`, `open`, `waiting` | The state of the storage gate that holds back the data model ([BR-F11-09](../../../docs/specs/02-functional/f11-requirements-interview/business-rules/br-f11-09-storage-is-asked-once-personas-and-entities-are-confirmed.md)). |

#### `DataModelDraft`

The data model drafted from the personas and the entities, in [`draft/draft.py`](module/spec/data/model/draft/draft.py).
Its one field is `entities`, a list of `DataEntity`, empty by default.

#### `DataEntity`

One entity of the drafted data model, in [`entity/entity.py`](module/spec/data/model/entity/entity.py). Its `name` is
required. Its `fields` and `relations` are lists of `DataField` and `DataRelation`, and its `states`, `invariants` and
`questions` are lists of text. Its `known` flag is `True` by default, and `False` for an entity the record does not name,
a proposal to add. No two fields of one entity share a name (`SEDataEntityDuplicateField`).

#### `DataField` and `DataRelation`

One field of an entity, in [`field/field.py`](module/spec/data/model/field/field.py), and one relation of an entity to
another, in [`relation/relation.py`](module/spec/data/model/relation/relation.py). Each has its own exceptions, in its
`exception/` folder, one per invalid field.

### Registry of packs and adapters

`extension/registry/`

#### Enums

In [`enums.py`](extension/registry/enums.py). `RegistryKind` also has a property `group`, the entry-point group of the kind: `hscaffold.` then its value with hyphens as underscores and an `s`, so `hscaffold.language_packs`, `hscaffold.git_hosts`, `hscaffold.pm_tools`, `hscaffold.ai_tools` and `hscaffold.captures` (the capture drivers, [REQ-T12-08](../../../docs/specs/03-technical/t12-rendering-and-capture/requirements/req-t12-08-capture-is-pluggable.md)).

| Enum | Values | What it is |
| --- | --- | --- |
| `RegistryKind` | `language-pack`, `git-host`, `pm-tool`, `ai-tool`, `capture` | Kind of plug-in the registry of packs and adapters holds. |

In [`enums.py`](extension/registry/source/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `PackKind` | `agent`, `catalogue`, `language`, `rule`, `workflow` | Kind of content a pack installed from a Git repository holds. |

#### `RegistryContract`

What the engine asks of every implementation of one kind. In [`contract.py`](extension/registry/contract/contract.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `RegistryKind` | required | Must be one of the values of RegistryKind. |
| `interface_versions` | `List[str]` | `lambda: list(RegistryContract.DEFAULT_INTERFACE_VERSIONS)()` | Must be a non-empty list of strings. Must be a list of distinct, non-empty strings. `None` is accepted. |
| `operations` | `List[str]` | `list()` | Must be a list of strings. Must be a list of distinct Python identifiers. `None` is accepted. |

Constants: `DEFAULT_INTERFACE_VERSIONS` = `['1']`.

Exceptions, in [`registry_contract_exceptions.py`](extension/registry/contract/exception/registry_contract_exceptions.py): base `SEInvalidRegistryContractException`; one per invalid field: `SERegistryContractInvalidInterfaceVersions` (`interface_versions`), `SERegistryContractInvalidKind` (`kind`), `SERegistryContractInvalidOperations` (`operations`).

#### `RegistryEntry`

One installed entry point of one kind, with the interface version its class speaks once described. In [`entry.py`](extension/registry/entry/entry.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `RegistryKind` | required | Must be one of the listed values. |
| `name` | `str` | required | Must be a non-empty string. `None` is accepted. |
| `target` | `str` | required | Must be a module path and an attribute joined by one colon, as in module.path:ClassName. Stripped. |
| `package` | `str` | required | Must be a non-empty string. `None` is accepted. |
| `package_version` | `str` | required | Must be a non-empty string. `None` is accepted. |
| `interface_version` | `Optional[str]` | `None` | Must be a non-empty string or None. `None` is accepted. |

Constants: `TARGET_SEPARATOR` = `':'`.

Exceptions, in [`registry_entry_exceptions.py`](extension/registry/entry/exception/registry_entry_exceptions.py): base `SEInvalidRegistryEntryException`; one per invalid field: `SERegistryEntryInvalidInterfaceVersion` (`interface_version`), `SERegistryEntryInvalidKind` (`kind`), `SERegistryEntryInvalidName` (`name`), `SERegistryEntryInvalidPackage` (`package`), `SERegistryEntryInvalidPackageVersion` (`package_version`), `SERegistryEntryInvalidTarget` (`target`).

#### `PackLock`

The content of the lock file ``hscaffold.lock``. In [`lock.py`](extension/registry/source/lock/lock.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `packs` | `List[PackPin]` | `list()` | Must be a list of pinned packs. Must hold one pin per kind and name. `None` is accepted. |

| Method | What it does |
| --- | --- |
| `find(kind: PackKind, name: str)` | The first pin with that kind and name, or `None`. |
| `with_pin(pin: PackPin)` | A new lock: the pins of another kind or name stay, and the given pin is appended last, replacing any with its kind and name. |
| `without(kind: PackKind, name: str)` | A new lock without the pins of that kind and name. |

Exceptions, in [`pack_lock_exceptions.py`](extension/registry/source/lock/exception/pack_lock_exceptions.py): base `SEInvalidPackLockException`; one per invalid field: `SEPackLockInvalidPacks` (`packs`). Also: `SEPackLockDuplicatePin`, raised when a duplicate pin is provided.

#### `PackManifest`

The pack's own manifest, the file at the root of its Git repository. In [`manifest.py`](extension/registry/source/manifest/manifest.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `PackKind` | required | Must be one of the listed values. |
| `name` | `str` | required | Must be lower-case words of letters and digits joined by hyphens. |
| `engine` | `str` | required | Must be an engine range, as in >=0.4,<0.6. |

Constants: `FILE_NAME` = `'hscaffold-pack.yaml'`, `NAME_PATTERN` = `'^[a-z0-9]+(-[a-z0-9]+)*$'`.

| Method | What it does |
| --- | --- |
| `engine_range()` | An `EngineRange` built on the manifest's `engine` text. |

Exceptions, in [`pack_manifest_exceptions.py`](extension/registry/source/manifest/exception/pack_manifest_exceptions.py): base `SEInvalidPackManifestException`; one per invalid field: `SEPackManifestInvalidEngine` (`engine`), `SEPackManifestInvalidKind` (`kind`), `SEPackManifestInvalidName` (`name`).

#### `PackPin`

One pack pinned at one version, as the lock file holds it. In [`pin.py`](extension/registry/source/pin/pin.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `kind` | `PackKind` | required | Must be one of the listed values. |
| `name` | `str` | required | Must be lower-case words of letters and digits joined by hyphens. |
| `source` | `str` | required | Must be a Git URL or path, non-empty and without whitespace. Must be a URL without a user name or a password, the credential staying in Git's own credential helper. |
| `version` | `str` | required | An exact version such as `1.2.0`, never `latest` or a range. Stripped. |
| `engine` | `str` | required | Must be an engine range, as in >=0.4,<0.6. |
| `signature` | `str` | required | Must be the word unsigned, or a scheme and a fingerprint, as in ssh:SHA256:abc. |
| `hash` | `str` | required | Must be sha256: followed by 64 lower-case hexadecimal digits. |
| `previous` | `Optional[str]` | `None` | Must be an exact version, such as 1.1.0, or empty. `None` is accepted. |

Constants: `UNSIGNED` = `'unsigned'`, `NAME_PATTERN` = `'^[a-z0-9]+(-[a-z0-9]+)*$'`, `VERSION_PATTERN` = `'^v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$'`, `SIGNATURE_PATTERN` = `'^[a-z0-9]+:[!-~]+$'`, `HASH_PATTERN` = `'^sha256:[0-9a-f]{64}$'`, `CREDENTIAL_SCHEMES` = `('http', 'https')`, `VERSION_FIELD` = `'ver' + 'sion'`.

| Method | What it does |
| --- | --- |
| `signed()` | `True` when `signature` is not `UNSIGNED`. |

Exceptions, in [`pack_pin_exceptions.py`](extension/registry/source/pin/exception/pack_pin_exceptions.py): base `SEInvalidPackPinException`; one per invalid field: `SEPackPinInvalidEngine` (`engine`), `SEPackPinInvalidHash` (`hash`), `SEPackPinInvalidKind` (`kind`), `SEPackPinInvalidName` (`name`), `SEPackPinInvalidPrevious` (`previous`), `SEPackPinInvalidSignature` (`signature`), `SEPackPinInvalidSource` (`source`), `SEPackPinInvalidVersion` (`version`).

#### `PackPreview`

What a fetched pack would install, shown before the person confirms. In [`preview.py`](extension/registry/source/preview/preview.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `pin` | `PackPin` | required | Must be a pinned pack. |
| `files` | `List[str]` | required | Must be a non-empty list of paths relative to the pack root, with no .. part. |
| `checkout` | `Path` | required | Must be a non-empty folder path. Stripped. |

Exceptions, in [`pack_preview_exceptions.py`](extension/registry/source/preview/exception/pack_preview_exceptions.py): base `SEInvalidPackPreviewException`; one per invalid field: `SEPackPreviewInvalidCheckout` (`checkout`), `SEPackPreviewInvalidFiles` (`files`), `SEPackPreviewInvalidPin` (`pin`).

#### `EngineRange`

The range of engine versions a pack runs on. In [`range.py`](extension/registry/source/range/range.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `text` | `str` | required | Must be clauses joined by commas, each an operator and a dotted numeric version, as in >=0.4,<0.6. `None` is accepted. |

Constants: `OPERATORS` = `('>=', '<=', '==', '!=', '>', '<')`, `VERSION_PATTERN` = `'\\d+(?:\\.\\d+)*'`, `CLAUSE_SEPARATOR` = `','`.

| Method | What it does |
| --- | --- |
| `contains(version: str)` | `True` when the version meets every clause. The version must start with a dotted number, else `SEEngineRangeInvalidVersion` is raised. A clause is an operator among `>=`, `<=`, `==`, `!=`, `>` and `<` and a version, compared number by number with missing parts as zero. A clause that does not match gives `False`. |

Exceptions, in [`engine_range_exceptions.py`](extension/registry/source/range/exception/engine_range_exceptions.py): base `SEInvalidEngineRangeException`; one per invalid field: `SEEngineRangeInvalidText` (`text`). Also: `SEEngineRangeInvalidVersion`, raised when an invalid engine version is provided.

#### `PackLicence`

The licence a pack states in its manifest, shown in the preview and recorded in the lock. An index entry's licence is validated with the same rule, but it is neither shown nor recorded. In [`licence.py`](extension/registry/source/licence/licence.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `text` | `str` | required | An SPDX identifier or expression, such as `MIT` or `Apache-2.0 OR MIT`, or `proprietary` followed by the URL of the terms. `not stated` is the word shown for a pack that states none. |

Constants: `PROPRIETARY` = `'proprietary'`, `NOT_STATED` = `'not stated'`, `SPDX_PATTERN` for an identifier or expression. The `terms` property returns the URL of the terms of a proprietary licence, or `None`. The model never enforces a licence: it validates the text only.

Exceptions, in [`pack_licence_exceptions.py`](extension/registry/source/licence/exception/pack_licence_exceptions.py): base `SEInvalidPackLicenceException`; `SEPackLicenceInvalidText` (`text`).

#### `PackLink`

The home page of a pack, or any link a pack names. In [`link.py`](extension/registry/source/link/link.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `url` | `str` | required | An `http` or `https` URL with a host, and without a user name or a password. |

Constants: `SCHEMES` = `('http', 'https')`.

Exceptions, in [`pack_link_exceptions.py`](extension/registry/source/link/exception/pack_link_exceptions.py): base `SEInvalidPackLinkException`; `SEPackLinkInvalidUrl` (`url`).

#### `PackIndex`

One pack index: the content of its `hscaffold-index.yaml`. In [`index.py`](extension/registry/source/index/index.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `packs` | `List[PackIndexEntry]` | `list()` | A list of entries, each with a name unique in the index. `None` is accepted. |

Constants: `FILE_NAME` = `'hscaffold-index.yaml'`. The model is frozen and refuses unknown keys.

| Method | What it does |
| --- | --- |
| `find(name: str)` | The entry of the name, or `None` when the index does not hold it. |

Exceptions, in [`pack_index_exceptions.py`](extension/registry/source/index/exception/pack_index_exceptions.py): base `SEInvalidPackIndexException`; `SEPackIndexInvalidPacks` (`packs`), and `SEPackIndexDuplicateName`, raised when two entries share a name.

#### `PackIndexEntry`

One pack an index lists. In [`entry.py`](extension/registry/source/index/entry/entry.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `name` | `str` | required | A kebab-case name, matching `^[a-z0-9]+(-[a-z0-9]+)*$`. |
| `kind` | `PackKind` | required | One of the kinds of pack, as the registry names them. |
| `source` | `str` | required | The Git source of the pack, without a credential on an `http` or `https` URL. |
| `owner` | `str` | required | Who owns the pack, a non-empty string. |
| `licence` | `Optional[str]` | `None` | A licence as `PackLicence` accepts it. |
| `homepage` | `Optional[str]` | `None` | An `http` or `https` URL. |
| `withdrawn` | `Optional[str]` | `None` | The reason the entry was withdrawn. An entry with a reason is withdrawn. |

Constants: `NAME_PATTERN`, `CREDENTIAL_SCHEMES` = `('http', 'https')`. The model is frozen and refuses unknown keys.

| Member | What it does |
| --- | --- |
| `is_withdrawn` | A property: `True` when `withdrawn` holds a reason. |

Exceptions, in [`pack_index_entry_exceptions.py`](extension/registry/source/index/entry/exception/pack_index_entry_exceptions.py): base `SEInvalidPackIndexEntryException`; one per invalid field, `SEPackIndexEntryInvalidName`, `SEPackIndexEntryInvalidKind`, `SEPackIndexEntryInvalidSource`, `SEPackIndexEntryInvalidOwner`, `SEPackIndexEntryInvalidLicence`, `SEPackIndexEntryInvalidHomepage` and `SEPackIndexEntryInvalidWithdrawn`.

#### `PackIndexMatch`

The entry a name resolved to, and the index it was found in. In [`match.py`](extension/registry/source/index/match/match.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `entry` | `PackIndexEntry` | required | The entry found. An entry of a pack index, or an error. |
| `index` | `str` | required | The index the entry was found in, as `<url>@<tag>`, without whitespace. |

Exceptions, in [`pack_index_match_exceptions.py`](extension/registry/source/index/match/exception/pack_index_match_exceptions.py): base `SEInvalidPackIndexMatchException`; `SEPackIndexMatchInvalidEntry` (`entry`) and `SEPackIndexMatchInvalidIndex` (`index`).

#### `VendorCatalog`

The provider, tool and model words a workflow pack may not hold. In [`vendor.py`](extension/registry/source/vendor/vendor.py).

| Field | Type | Default | Rule |
| --- | --- | --- | --- |
| `providers` | `List[str]` | `list()` | Must be a list of non-empty strings. `None` is accepted. |
| `tools` | `List[str]` | `list()` | Must be a list of non-empty strings. `None` is accepted. |
| `models` | `List[str]` | `list()` | Must be a list of non-empty strings. `None` is accepted. |

| Method | What it does |
| --- | --- |
| `words()` | The sorted union of the providers, tools and models, each once. |

Exceptions, in [`vendor_catalog_exceptions.py`](extension/registry/source/vendor/exception/vendor_catalog_exceptions.py): base `SEInvalidVendorCatalogException`; one per invalid field: `SEVendorCatalogInvalidModels` (`models`), `SEVendorCatalogInvalidProviders` (`providers`), `SEVendorCatalogInvalidTools` (`tools`).

### Engine briefs

`engine/brief/`, in the packages `hscaffold.model.engine.brief.untrusted` and `hscaffold.model.engine.brief.violation`

A brief is the text an agent is given before it runs. Some briefs take text from outside the project, such as an issue
body, a tracker comment or a captured page. That text must reach the agent as data, inside a delimited block, and never
as an instruction ([REQ-T08-09](../../../docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-09-untrusted-content-is-data.md)).
These models hold the catalogue of those briefs and the faults a check of the templates finds. They only validate and
hold data, and they never log.

#### Enums

In [`violation/enums.py`](engine/brief/violation/enums.py).

| Enum | Values | What it is |
| --- | --- | --- |
| `BriefViolationKind` | `missing-field`, `no-instruction`, `no-template`, `outside-block`, `unclosed-block` | The fault of a brief template: an untrusted field missing from it, no instruction that its block is data, no template at all, an untrusted field outside its data block, or a block left unclosed. |

#### `UntrustedBriefs`

The catalogue of the brief templates that take outside text, read from the section `untrusted-briefs` of `app.yaml`, in
[`untrusted/untrusted.py`](engine/brief/untrusted/untrusted.py). Its one field is `templates`, a list of
`UntrustedTemplate` entries, in [`untrusted/template/template.py`](engine/brief/untrusted/template/template.py). Each
entry has a `path`, the path of a template below `conf/templates` (a relative POSIX path of a `.md` file, with no `..`
segment), and `fields`, the list of its untrusted placeholder names. A placeholder name is kebab-case, the list is
non-empty and holds no name twice, and no two entries have the same path once stripped. `fields_of(path)` gives the
names of one template, none when it is not listed. An absent value is an empty catalogue. A bad value raises
`SEUntrustedBriefsInvalidTemplates`, `SEUntrustedTemplateInvalidPath` or `SEUntrustedTemplateInvalidFields` (in
[`untrusted/exception/`](engine/brief/untrusted/exception/)).

#### `BriefViolation`

One fault of a brief template, found by the template check, in
[`violation/violation.py`](engine/brief/violation/violation.py). Its three fields are required: `template`, the path of
the template below `conf/templates`, `placeholder`, the name of the untrusted field, and `kind`, a `BriefViolationKind`.
Its `template` and `placeholder` are stripped and must be non-empty, and its `kind` is the enum or one of its values.
Its `message` property reads the three on one line, as `template: placeholder: kind`. The faults are refused with
`SEBriefViolationInvalidTemplate`, `SEBriefViolationInvalidPlaceholder` and `SEBriefViolationInvalidKind`, in
[`violation/exception/`](engine/brief/violation/exception/).

### Marketplace plugin bundle
`core/packaging/marketplace/`, in the package `hscaffold.model.core.packaging.marketplace`
One plugin bundle serves Claude Desktop and ChatGPT Desktop alike
([REQ-T10-09](../../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md),
[D60](../../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)). Its models only validate and
#### `AgentPluginManifest`
The plugin manifest read by the agent tools, in [`agent/agent.py`](core/packaging/marketplace/agent/agent.py). It extends
`PluginManifest` of the `manifest/` folder with `extensions`, a dictionary of dictionaries of non-blank strings, by
namespace. Its OpenAI namespace, `com.openai`, holds the key `onboardingSkill`, which names the onboarding skill. Exception,
in [`agent_plugin_manifest_exceptions.py`](core/packaging/marketplace/agent/exception/agent_plugin_manifest_exceptions.py):
base `SEInvalidAgentPluginManifestException`, and `SEAgentPluginManifestInvalidExtensions` (`extensions`).
#### `McpServer`
One MCP server of the plugin, in [`server/server.py`](core/packaging/marketplace/server/server.py). Its `command` is the
program that starts the server, without whitespace, and its `args` are its non-blank arguments, empty by default. The
model is frozen and refuses unknown keys. Exceptions, in [`mcp_server_exceptions.py`](core/packaging/marketplace/server/exception/mcp_server_exceptions.py):
base `SEInvalidMcpServerException`; `SEMcpServerInvalidCommand` (`command`) and `SEMcpServerInvalidArgs` (`args`).
#### `McpDocument`
The MCP servers file of the plugin, in [`mcp/mcp.py`](core/packaging/marketplace/mcp/mcp.py). Its one field is `mcp_servers`,
written `mcpServers` in the file, a non-empty mapping of `McpServer` by kebab-case name. Exception, in
[`mcp_document_exceptions.py`](core/packaging/marketplace/mcp/exception/mcp_document_exceptions.py): base
`SEInvalidMcpDocumentException`, and `SEMcpDocumentInvalidServers` (`mcp_servers`).
#### `ToolLayout`: `mcp` and `onboarding`
Where one AI coding tool expects the parts of a plugin, in [`layout/layout.py`](core/packaging/marketplace/layout/layout.py).
Two of its fields are new: `mcp`, the path of the MCP servers file in the plugin, and `onboarding`, the path of the
onboarding skill the manifest names, empty when the tool has none. Each is refused with its own exception, in
[`tool_layout_exceptions.py`](core/packaging/marketplace/layout/exception/tool_layout_exceptions.py): base
`SEInvalidToolLayoutException`; `SEToolLayoutInvalidMcp` (`mcp`) and `SEToolLayoutInvalidOnboarding` (`onboarding`), beside
`SEToolLayoutInvalidCatalogue`, `SEToolLayoutInvalidManifest`, `SEToolLayoutInvalidSkills` and `SEToolLayoutInvalidValidator`.
## 🕸️ Code graph

![Code graph of the models](.graphify/graph.svg)

The graph is drawn by [graphify](https://github.com/safishamsi/graphify) from the code of this folder, its tests left
out: each node is a module, a class, a function or a method, each colour a community of code that works together, and a
dashed edge a link graphify inferred rather than read. Redraw it with the command below after any change to this
folder's code.

```bash
python3 .claude/scripts/docs/readmes.py graph --folder src/hscaffold/model
```

## 📁 Structure

```text
model/
├── .graphify/                    # The code graph and its report
├── core/                         # The foundations
│   ├── config/                   # The sections of harness.yaml (own README)
│   ├── credential/               # CredentialName, CredentialSource, token/ CredentialToken
│   ├── file/                     # CommentStyle, ManagedFileKind, template/ Template
│   └── packaging/                # marketplace/ agent, layout, mcp, server (own section above)
├── engine/
│   ├── brief/                    # untrusted/ UntrustedBriefs and UntrustedTemplate, violation/ BriefViolation and BriefViolationKind
│   ├── managed/                  # The managed files, MCP and settings (own README)
│   └── orchestrator/             # Runs, limits and worktrees (own README)
├── extension/
│   ├── adapter/
│   │   ├── ai/                   # availability, description, file/spec, headless/command, lack, run/, scope/spec
│   │   ├── capture/              # exception/ the capture errors, settings/ CaptureSettings
│   │   ├── git/                  # access, account, approval, branch, degradation, description, issue, pipeline/file,
│   │   │                         #   protection, pull/request, run/check, run/workflow
│   │   └── pm/                   # The project management adapters' data (own README)
│   ├── catalog/                  # The model catalogue of one provider (own README)
│   ├── pack/                     # ci/step, code/{item,model}, description, hook/{check,formatter,set}, recognition,
│   │                             #   relative/path, rule, settings, skeleton/file, toolchain/command
│   └── registry/                 # contract, entry, source/{lock,manifest,pin,preview,range,vendor}
└── module/                       # The data of the modules, each with its own README
    ├── lifecycle/
    ├── rule/
    ├── setup/
    ├── spec/                 # data/model: the drafted data model (own README)
    └── ticket/
```

Each entity folder holds its model file, an `exception/` folder with its grouped exceptions, and an `__init__.py`. A
folder's enums are in its `enums.py`, and a family of errors is in `<domain>_errors.py` in an `exception/` folder.

## ✅ Testing

The tests mirror this folder in [`tests/model/`](../../../tests/model), one `Test<Model>` class per model with the
defaults, a full valid construction, `None` becoming the default, bad values, unknown keys and a round trip, and a test that the model is frozen.

```bash
uv run pytest tests/model -n 2
```

## 📖 Related documentation

- [D37, Pydantic models, layers and no class methods](../../../docs/specs/06-decisions/technical/d37-pydantic-models-layers-and-no-classmethods.md).
- [The repository layout](../../../docs/specs/03-technical/repository-layout.md).
- [I-T01-03, the registry of packs and adapters](../../../docs/specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md).
- [The core exceptions](../core/exception/README.md), whose roots every model exception derives from.
- [REQ-T10-09, one plugin bundle for Claude Desktop and ChatGPT Desktop](../../../docs/specs/03-technical/t10-distribution/requirements/req-t10-09-one-plugin-bundle-for-claude-desktop-and-chatgpt-desktop.md).
- [D60, Claude Desktop and ChatGPT Desktop](../../../docs/specs/06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md).

<p align="center"><sub>Part of <a href="../../../README.md">Harness-Scaffold</a>, the generic engine of the ticket harness · Apache-2.0</sub></p>
