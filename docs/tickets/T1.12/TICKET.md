# 🎫 T1.12: Antigravity CLI adapter

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T1.12](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05) in [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Phase:** [🛣️ P1: Managed files and AI coding tools](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md)
- **Sprint:** [S05](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), no fixed dates (sprints are ordering groups): The adapters, their settings and the lifecycle
- **Epic:** [E1.2 AI coding tool adapters](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#epics): the adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor

## 🔭 What it delivers

- The adapter for Antigravity CLI in `src/hscaffold/adapters/ai/antigravity/`: `AGENTS.md` and `.agents/` at project scope and the global scope rooted at `~/.gemini/config/` (not `~/.gemini/`), as [REQ-T05-08](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md) states (Proposed until Q14 is answered).
- The command line of `agy -p` for a headless run (used by P5), built through the interface of [I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md).
- The lacks of the tool reported: no project permissions file and no CI sign-in, as [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) states.
- The adapter's own tests in `tests/adapters/ai/antigravity/`, with the contract tests of `tests/contracts/` that every adapter runs.
- Not in this ticket: the registration of the adapter under the entry-point group `hscaffold.ai_tools` is delivered by [T1.11](../T1.11/TICKET.md), with those of the other adapters, so that T1.08, T1.09 and T1.12 run in parallel (owner, 2026-12-06).
- The layout of the sibling-folders convention of `AGENT.md`: every file of one entity or operation sits in one parent folder per layer, no two sibling folders share a first word, each file's name starts with its folder's singular name, and the adapter's tests and their helpers sit in its own test folder, `tests/adapters/ai/antigravity/`.

## 📚 Features, use cases and business rules

- [📌 REQ-T05-08 Antigravity CLI](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md)
- [📌 REQ-T05-06 Project and global scopes](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md)
- [📌 REQ-T05-07 What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [📝 UC-F3-03 Install the AI coding tool files at project or global scope](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md)
- [📏 BR-F3-05 What belongs to one repository never goes to the global scope](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md)
- [🗃️ E-F3-03 Installation scope](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-03-installation-scope.md)
- [📜 D24 Project or global scope for the AI coding tool](../../specs/06-decisions/product/d24-project-or-global-scope.md)

## 🏗️ Technical pages it builds on

- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md): the entry-point group `hscaffold.ai_tools` under which the adapter registers its class, confirmed by the owner on 2026-12-06.
- [⚙️ T5 AI coding tool adapters](../../specs/03-technical/t05-ai-coding-tool-adapters/README.md): the capability whose interface the adapter implements, with the other adapters' contract tests.
- [📌 REQ-T13-09 Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md): its table gives the Antigravity CLI surfaces (instructions in `AGENTS.md` and `.agents/rules/`, hooks in `.agents/hooks.json`, MCP servers in `.agents/mcp_config.json`, permissions only in the user's settings, `agy -p` in CI).

## 🖥️ Screens touched

- ➖ No screen: the ticket builds an adapter of the engine and changes no front end.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure of `docs/specs/05-non-functional/`.

## ☑️ Acceptance criteria

1. **Given** `ai-tools` holds `antigravity` at project scope, **when** `hscaffold upgrade` runs, **then** `AGENTS.md`, the rules in `.agents/rules/` with their `.agents/rules.json`, the agents, the skills, `.agents/hooks.json` and `.agents/mcp_config.json` are written in the repository and listed in the project's manifest. ([📌 REQ-T05-08](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
2. **Given** the global scope, **when** the adapter is installed there, **then** its files are written in `~/.gemini/config/` (a temporary home folder in tests), listed in the global manifest, and a file that only makes sense in one repository is never written there. ([📏 BR-F3-05](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-05-what-belongs-to-one-repository-never-goes-to-the-global-scope.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
3. **Given** a rule file whose front matter Antigravity CLI would drop silently, **when** the settings check runs, **then** it fails and names the file. ([📌 REQ-T05-08](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md), [📝 UC-F3-03](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-03-install-the-ai-coding-tool-files-at-project-or-global-scope.md))
4. **Given** the permissions, which Antigravity CLI reads only from the user's own settings, **when** the harness is installed at project scope, **then** the guards are written as hooks that refuse through their JSON answer, the lack of a project permissions file is reported, and the adapter writes nothing in the user's settings `~/.gemini/antigravity-cli/settings.json`, which sit outside the global root `~/.gemini/config/` and are merged key by key by T1.11's code. ([📌 REQ-T05-08](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md), [📌 REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
5. **Given** a run request, **when** the adapter builds the headless command, **then** the command is `agy -p` with the model mapped to the tier and `--output-format json`; given output lost when it is piped, the run is reported as failed, never as done. ([📌 REQ-T05-08](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md), [🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md))
6. **Given** the contract tests that every adapter runs, **when** they run on this adapter, **then** they pass, and an adapter that does not support a scope is refused for it with a message that names the scope. ([🔌 I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [📌 REQ-T05-06](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-06-project-and-global-scopes.md))
7. Moved to [T1.11](../T1.11/TICKET.md) by the owner on 2026-12-06: **Given** the adapter, **when** the registry lists the adapters of the group `hscaffold.ai_tools`, **then** it is T1.11 that checks that the registry finds it.

## 🚫 Out of scope

- The CI sign-in of Antigravity CLI, which has none documented: the lack is reported and no agent of this tool is started in CI, see [REQ-T05-08](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md).
- The user settings `~/.gemini/antigravity-cli/settings.json` of [REQ-T13-09](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md), outside the global root `~/.gemini/config/`: merged key by key by the code of [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05), never written by this adapter.
- The settings managed key by key and the check that the whole tool folder is accounted for, see [T1.11](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).
- The running of agents through `agy -p`, see [P5](../../specs/00-vision/roadmap/phases/06-p5-orchestrator-and-tickets.md).
- The adapters of Claude Code, Codex, Gemini CLI and Cursor, see [T1.06 to T1.09](../../specs/00-vision/roadmap/phases/02-p1-managed-files-and-ai-tools.md#s05).

## 🧐 Assumptions

- The owner's decisions of 2026-12-06 are applied: the entry-point group `hscaffold.ai_tools`, now confirmed in I-T05-01 and I-T01-03, the layout of the sibling-folders convention, the global scope's root `~/.gemini/config/` (REQ-T05-08), and the user settings of REQ-T13-09 left to T1.11; the plan is made on the code of `develop` with T1.01 to T1.05 merged.
- The adapter is Proposed until [Q14](../../specs/07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is answered, and Q14 is still open: the ticket follows REQ-T05-08 as written and the owner may change it.
- The paths of REQ-T13-09's table are Proposed and "checked again when each adapter's ticket starts": the paths are kept as written until then.
- Criterion 2 (the global scope in `~/.gemini/config/`) is taken from the roadmap row and REQ-T05-08's statement; no business rule beyond BR-F3-05 is given for what Antigravity CLI may hold at global scope, so only files not tied to one repository go there.
- The tier-to-model mapping of `agy -p` is taken from I-T05-01's `model_for_tier`; no model names are given by the specifications, so none are fixed here.
- The `agy plugin validate` check of REQ-T05-08's Tests runs only where the real tool is installed.
