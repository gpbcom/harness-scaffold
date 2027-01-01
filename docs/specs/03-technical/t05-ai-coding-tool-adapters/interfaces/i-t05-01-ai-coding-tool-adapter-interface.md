🏠 [Harness-Scaffold specifications](../../../README.md) › ⚙️ [Technical capabilities](../../README.md) › 🤖 [T5 AI coding tool adapters](../README.md) › 🔌 [Interfaces](README.md) › 🔌 I-T05-01 AI coding tool adapter interface

# 🔌 I-T05-01 AI coding tool adapter interface

**Status:** ✅ specified

**Built:** ⬜ not yet: `ai-tools[].tiers`.

## 🧭 Purpose

The interface lets the engine do four things with an AI coding tool without knowing which one it is: say where each kind of file goes in each scope, say which files the tool's harness holds and from which templates, read the instruction files the tool already has (for adoption), and build the command line of a headless agent run. Every first-party adapter (Claude Code, Codex, Gemini CLI, Cursor) and every third-party one implements it ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## 🕹️ Operations

| Operation | Inputs | Output | Errors |
| --- | --- | --- | --- |
| `describe()` | none | The adapter's `id`, its display name, its supported scopes and the capabilities it implements | none |
| `scopes()` | none | One `ScopeSpec` per supported scope: `name`, `root`, the kinds that may go there ([E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)) | none |
| `target_path(kind, name, scope)` | A kind of file, a file name, a scope | The path relative to the scope's root, with `/` on every system | `SEAdapterScopeUnsupported`, `SEAdapterKindUnsupported` |
| `files(config, scope)` | The validated `harness.yaml` ([I-T01-02](../../../03-technical/t01-engine-core/interfaces/i-t01-02-harness-yaml-schema.md)), a scope | The `FileSpec` list the adapter wants installed: `kind`, `path`, `template` id and version, `repository-only`. The agents' files are rendered from the tool-neutral agent pack ([REQ-T05-09](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-09-packs-and-agent-instructions-are-provider-neutral.md)) | `SEAdapterScopeUnsupported` |
| `instruction_files(root)` | A project or home folder | The paths of the instruction and agent files the tool already holds there (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/`, `.codex/`), read-only, for [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) | none |
| `lacks()` | none | The `Lack` list: capability, what replaces it, message ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) | none |
| `desktop_profile()` (Proposed) | none | The `DesktopProfile`: for each of `plugin-bundle`, `mcp-client`, `notify`, `scheduled-run` and `conversation` the adapter has, the plugin layout, the MCP file and key, the tool event mapped to `hscaffold hook notify`, the scheduler's steps, the conversation commands ([REQ-T05-13](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-13-the-desktop-capabilities-of-the-adapters-each-lack-reported.md)). The default lacks all five | none: a lack is an answer, not an error |
| `check_available()` | none | Whether the tool's executable is installed, its version and whether the headless mode is usable | none: a missing tool is an answer, not an error |
| `model_for_tier(tier)` | `strong`, `mid` or `light` ([BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)) | The model name of the tool's provider, from the catalogue pinned for that provider ([REQ-T05-10](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-10-one-model-catalogue-per-provider.md)), or from `ai-tools[].tiers` | `SEAdapterTierUnknown` |
| `setting_for_reasoning(level)` | `low`, `medium` or `high` ([I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) | The provider's own setting for that level, from the same catalogue: an effort, a reasoning effort or a thinking budget. A tool with none returns no setting, and `lacks()` lists `reasoning-levels` ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) | none: a lack is an answer, not an error |
| `headless_command(request)` | An `AgentRequest` ([I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)) | A `HeadlessCommand`: the argument list, the environment to add, the working folder, the text to send on the standard input | `SEAdapterHeadlessUnavailable` |
| `read_output(stdout, stderr, exit_code)` | What the process printed and its exit code | An `AgentOutput`: the answer text, the structured result when asked, the tokens per model or `not known` | `SEAdapterOutputUnreadable` |
| `forbidden_actions()` | none | The generic actions the generated permissions and guard refuse for every agent: the git writes and the person-only calls ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) | none |

## 🏷️ Data exchanged

- **Scope** and its root: [E-F3-03](../../../02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md). A `ScopeSpec` is never stored: the adapters declare it.
- **FileSpec**: one file to install. Its `kind` is one of `instructions`, `agent`, `skill`, `command`, `hook`, `permissions`, `rule`, `ci`, `skeleton` ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)). Its `template` is rendered by T7 ([I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)), its `path` goes into the manifest.
- **Lack**: `capability`, `replacement`, `message`.
- **AgentRequest**, **AgentOutput**: the run contract of [I-T06-01](../../../03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md). The adapter maps the request's generic tool names (`read`, `search`, `edit`, `write`, `shell`) to the tool's own limits.
- **HeadlessCommand**: no secret. The tool's own sign-in is the person's, and the engine adds no credential to it ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 🚨 Errors

| Error | Raised when | The engine reports it |
| --- | --- | --- |
| `SEAdapterScopeUnsupported` | A scope the adapter does not declare is asked for | Names the scope and the supported ones ([REQ-T05-06](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)), writes nothing |
| `SEAdapterKindUnsupported` | A kind of file the tool has no place for | Names the kind and the tool; the lack is listed |
| `SEAdapterTierUnknown` | A tier with no model and no default | Names the tier and the key `ai-tools[].tiers` |
| `SEAdapterHeadlessUnavailable` | The tool is not installed, or has no headless mode | The run does not start and names the tool and how to install or sign in ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)) |
| `SEAdapterOutputUnreadable` | The output holds no result in the form asked | The task is `failed` with the first lines of the output, never read as a verdict |

Each error is an `SE` exception ([REQ-T01-06](../../../03-technical/t01-engine-core/requirements/req-t01-06-the-engine-s-code-follows-simpleerp-s-agent-md.md)), carries the adapter's `id` and prints no secret.

## 🪛 Implementations

The first version has four, under `src/hscaffold/extension/adapter/ai/`: `claude-code` ([REQ-T05-02](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md)), `codex` ([REQ-T05-03](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-03-codex.md)), `gemini` ([REQ-T05-04](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-04-gemini-cli.md)) and `cursor` ([REQ-T05-05](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md)). Each keeps its templates in `src/hscaffold/conf/templates/<adapter id>/` ([D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)); a third-party adapter keeps them in a `templates/` folder beside its module. A new adapter is a Python package that implements the operations and registers its class under the entry-point group of AI coding tool adapters (`hscaffold.ai_tools`, confirmed by the owner on 2026-12-06 for every adapter, [I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)); the registry then finds it by `id` and `ai-tools` may name it. An adapter imports the engine's interfaces and never another adapter. A tool with no adapter is served by the common layer ([REQ-T05-11](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md)), and a sixth adapter drives an open, multi-provider coding agent ([REQ-T05-12](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)).

## 🔖 Versioning

The interface carries an integer `interface-version`. An adapter declares the version it was written for, and the engine accepts the versions it supports and refuses the others with both numbers named. A new operation is added with a default the engine supplies, so an older adapter keeps working, and its absence is listed by `lacks()`. `setting_for_reasoning` is one of these: an adapter without it has no reasoning setting and lists `reasoning-levels`. Removing or changing an operation raises the major version of `hscaffold` and is announced in the changelog.

## 🧪 Tests

The contract suite in `tests/contract/` runs, for every registered adapter: the scopes and kinds are declared, `target_path` stays inside the scope's root, no repository-only kind is allowed at global scope, every capability is implemented or in `lacks()`, `headless_command` is built for each tier and each reasoning level of the catalogue and for the read-only and the editing agent against a stand-in executable, `read_output` parses the stand-in's output and refuses a malformed one, and a missing executable gives `check_available()` false and no crash. The suite runs on Windows, macOS and Linux.

## ❓ Open questions

[Q9](../../../07-questions/q9-cursor-headless-runs.md): how `headless_command` is built for Cursor. [Q10](../../../07-questions/q10-hooks-on-windows.md): the language of the hooks that `files()` lists.

---

⬆️ [Up](README.md)
