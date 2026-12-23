🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P1: Managed files and AI coding tools

# 🛣️ P1: Managed files and AI coding tools

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

> [!NOTE]
> P1 builds the managed files (templates, manifest, overrides, drift check), the adapters of Claude Code, Codex, Gemini CLI and Cursor with their project and global scopes, and `upgrade`, `uninstall` and `doctor`.
> It leaves the language packs and the wizard that first generate a whole project to P2, and the headless runs of agents to P5: P1 only builds the command line of a headless run.

## <a id="goal"></a>🎯 Goal

At the end of P1, a [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md) can install the harness files of an AI coding tool at project or global scope from a `harness.yaml`, change them through an overrides folder, upgrade them without losing the change, catch a file edited by hand, and remove them cleanly:

- **Every generated file is managed.** Templates rendered with the project's configuration, a manifest with each file's hash, an overrides folder merged at every generation, a drift check ([T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).
- **One interface, four AI coding tools.** The adapters of Claude Code, Codex, Gemini CLI and Cursor ([T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md)), each declaring where each kind of file goes and what it lacks.
- **Project or global scope.** The files of Claude Code and Gemini CLI go to the repository or to the user's own folder, a project file winning over the global one of the same name ([D24](../../../06-decisions/product/d24-project-or-global-scope.md), BR-F3-04 and BR-F3-05 of [F3](../../../02-functional/f03-harness-lifecycle/README.md)).
- **The lifecycle.** `hscaffold upgrade` shows its changes before it writes, `hscaffold doctor` reports what is installed, `hscaffold uninstall` removes exactly the files of the manifest ([F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md)).

## <a id="scope"></a>🧺 Scope

**Capabilities.** [F3 Harness lifecycle](../../../02-functional/f03-harness-lifecycle/README.md), [T5 AI coding tool adapters](../../../03-technical/t05-ai-coding-tool-adapters/README.md), [T7 Templates and managed files](../../../03-technical/t07-templates-and-managed-files/README.md) and the settings of [T13 AI tool settings and hooks](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md), whose items the table lists.

| Item | What P1 builds | Closed in |
| --- | --- | --- |
| UC-F3-01 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Upgrade the engine and the managed files | P1 |
| UC-F3-02 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Customise a managed file through an override | P1 |
| UC-F3-03 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Install the AI coding tool files at project or global scope | P1 |
| UC-F3-04 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Check for hand-edited managed files | P1 |
| UC-F3-05 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Diagnose an installation | P1 |
| UC-F3-06 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Uninstall the harness from a scope | P1 |
| UC-F3-07 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Add or remove an adapter (the languages in P2, the modules as each module lands) | P2, with the language packs |
| FL-F3-01, FL-F3-02 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | Upgrade a project, install at global scope | P1 |
| BR-F3-01 to BR-F3-07 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | A managed file belongs to the tool, an override is never overwritten, a hand-edited file fails the drift check, the project wins over the global, repository-only files stay in the project, uninstall removes only the manifest, an upgrade previews | P1 |
| E-F3-01 to E-F3-03 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)), S-F3-01, S-F3-02 | The manifest, the override, the installation scope, the upgrade preview and the doctor report | P1 |
| REQ-T07-01 to REQ-T07-06, I-T07-01 ([T7](../../../03-technical/t07-templates-and-managed-files/README.md)) | Templates rendered with the configuration, manifest, overrides, drift check, line endings and encodings right on every platform, preview of every change | P1 |
| REQ-T13-03 to REQ-T13-05, REQ-T13-07 to REQ-T13-09 ([T13](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md)) | The settings managed key by key, personal settings kept out, the CI settings, the settings check, the whole tool folder accounted for, every chosen tool configured fully | P1 (T1.11), proved on SimpleERP in P10 |
| REQ-T05-01 to REQ-T05-08, I-T05-01 ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)) | One interface, the four adapters, the two scopes, what a tool lacks degraded and reported | P1 (the headless run itself in P5) |

**Decisions applied:** [D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md), [D24](../../../06-decisions/product/d24-project-or-global-scope.md), [D13](../../../06-decisions/technical/d13-engine-orchestrator.md) (the command line of a headless run). **Questions waiting for the owner:** [Q9](../../../07-questions/q9-cursor-headless-runs.md) (Cursor's headless runs), [Q10](../../../07-questions/q10-hooks-on-windows.md) (the language of hooks on Windows).

**Out of scope:** the first generation of a whole project and the wizard ([F1](../../../02-functional/f01-project-setup/README.md), P2), the rules and hooks content ([F7](../../../02-functional/f07-rules-and-enforcement/README.md), P3), the running of agents ([T6](../../../03-technical/t06-orchestrator/README.md), P5), and upgrading `hscaffold` itself ([T10](../../../03-technical/t10-distribution/README.md), P9).

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E1.1 | Managed files | Template rendering, the manifest, the overrides folder and the drift check | `src/hscaffold/engine/managed/`, `tests/engine/managed/` | 4: T1.01 to T1.04 | Renderer; manifest model and store; override merge; drift comparison |
| E1.2 | AI coding tool adapters | The adapter interface with its two scopes, and the adapters of Claude Code, Codex, Gemini CLI and Cursor | `src/hscaffold/extension/adapter/ai/`, `tests/extension/adapter/ai/`, `tests/contract/` | 7: T1.05 to T1.09, T1.11, T1.12 | The interface and its contract tests first, then one adapter per agent, each with its templates |
| E1.3 | Lifecycle commands | `upgrade`, `uninstall` and `doctor` with their preview and report | `src/hscaffold/command/`, `src/hscaffold/module/lifecycle/`, `tests/` | 1: T1.10 | The three command classes; the preview and report screens |

**Total: 3 epics, 12 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

Sprints are ordering groups with no fixed length or dates: a ticket starts as soon as the start rule and the machine allow, as many at once as possible, under the team's cap ([D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)).

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S04](#s04) | T1.01 Template rendering · T1.02 Manifest of managed files · T1.03 Overrides folder merged at generation · T1.04 Drift check of hand-edited files · T1.05 AI coding tool adapter interface and its two scopes | Managed files and the adapter interface | A template rendered with a `harness.yaml`; a manifest with hashes; an override kept; a hand-edited file caught; a fake adapter passing the contract tests |
| [🗓️ S05](#s05) | T1.06 Claude Code adapter · T1.07 Codex adapter · T1.08 Gemini CLI adapter · T1.09 Cursor adapter · T1.10 `upgrade`, `uninstall` and `doctor` · T1.11 Settings of each AI coding tool, managed key by key, and its whole folder accounted for · T1.12 Antigravity CLI adapter | The adapters, their settings and the lifecycle | The harness installed at project then global scope for each tool, upgraded with a preview, diagnosed, uninstalled |

**Total: 12 tickets** (S04 5, S05 7).

### <a id="s04"></a>S04: managed files and the adapter interface

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T1.01 Template rendering | Templates rendered with the project's configuration (REQ-T07-01, I-T07-01), text files written with the line endings and encoding of REQ-T07-05 | `src/hscaffold/engine/managed/`, `tests/engine/managed/` | The same template and configuration give the same bytes on Windows, macOS and Linux; a variable the configuration does not hold is an error that names it; a file is written as UTF-8 |
| T1.02 Manifest of managed files | The manifest of E-F3-01: for each managed file its path, its template, its scope and its hash, written beside the files of its scope (REQ-T07-02, BR-F3-01) | `src/hscaffold/engine/managed/`, `tests/engine/managed/` | After a generation the manifest lists every file written with its hash; a second generation of the same input writes nothing and leaves the manifest unchanged (REQ-T01-03); a file not in the manifest is never listed as managed |
| T1.03 Overrides folder merged at generation | The override of E-F3-02 and its folder, merged into the render at every generation (REQ-T07-03, BR-F3-02, UC-F3-02) | `src/hscaffold/engine/managed/`, `tests/engine/managed/` | A file added to the overrides folder replaces or extends the generated one; generating again keeps it; a generation never overwrites a file of the overrides folder |
| T1.04 Drift check of hand-edited files | The check that compares each managed file with its hash in the manifest (REQ-T07-04, BR-F3-03, UC-F3-04), as a class the CI and `doctor` call | `src/hscaffold/engine/managed/`, `tests/engine/managed/` | Editing a managed file by hand makes the check list it and exit non-zero; a change in an overrides file does not; a difference only in line endings on another system is not drift (REQ-T07-05) |
| T1.05 AI coding tool adapter interface and its two scopes | The interface of I-T05-01 (REQ-T05-01): where each kind of file goes in each scope, how instructions, agents, skills or commands, hooks and permissions are written, the command line of a headless run; the installation scope of E-F3-03 ([D24](../../../06-decisions/product/d24-project-or-global-scope.md), REQ-T05-06); what a tool lacks reported (REQ-T05-07) | `src/hscaffold/extension/adapter/ai/`, `tests/contract/` | A fake adapter passes the contract tests that every real adapter will run; an adapter that does not support a scope is refused for it with a message that names the scope; a missing feature appears in the report and is never dropped silently |

### <a id="s05"></a>S05: the four adapters and the lifecycle

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T1.06 Claude Code adapter | The adapter for Claude Code (REQ-T05-02): `.claude/` and `CLAUDE.md` at project scope, `~/.claude/` at global scope, the command line of `claude -p` for P5; hooks that call `hscaffold hook <name>` (Proposed, [Q10](../../../07-questions/q10-hooks-on-windows.md)) | `src/hscaffold/extension/adapter/ai/claude/`, `tests/extension/adapter/ai/` | The contract tests pass; at project scope the files are in the repository and at global scope in a temporary home folder; a file that only makes sense in one repository is never written to the global scope (BR-F3-05); the files are listed in the manifest of their scope |
| T1.07 Codex adapter | The adapter for Codex (REQ-T05-03): its instructions, agents, skills, settings and rules, hooks and MCP servers at project scope (REQ-T13-09), the command line of `codex exec` for P5; the scopes it declares are the ones its configuration supports | `src/hscaffold/extension/adapter/ai/codex/`, `tests/extension/adapter/ai/` | The contract tests pass; asking for a scope the adapter does not declare is refused with its name; what Codex lacks of the interface is reported |
| T1.08 Gemini CLI adapter | The adapter for Gemini CLI (REQ-T05-04): `.gemini/` (agents, skills, commands, settings with hooks and MCP servers) and `GEMINI.md` at project scope, `~/.gemini/` at global scope, the command line of `gemini -p` for P5 | `src/hscaffold/extension/adapter/ai/gemini/`, `tests/extension/adapter/ai/gemini/` | The contract tests pass; both scopes are written and listed in their manifest; what Gemini CLI lacks is reported |
| T1.09 Cursor adapter | The adapter for Cursor / Grok Build (REQ-T05-05): `.cursor/` and `.grok/` configured fully at project scope (REQ-T13-09); the command-line agent used when it is installed, its absence reported (Proposed, [Q9](../../../07-questions/q9-cursor-headless-runs.md)) | `src/hscaffold/extension/adapter/ai/cursor/`, `tests/extension/adapter/ai/cursor/` | The contract tests pass; with no Cursor command-line agent installed the report says the runs are not available and the rules are written; no adapter imports another adapter |
| T1.10 `upgrade`, `uninstall` and `doctor` | The three commands of [F3](../../../02-functional/f03-harness-lifecycle/README.md): `upgrade` previews then rewrites the managed files (UC-F3-01, BR-F3-07, S-F3-01), `uninstall` removes the files of one scope's manifest (UC-F3-06, BR-F3-06), `doctor` reports what is installed and healthy, drift included (UC-F3-05, S-F3-02) | `src/hscaffold/command/`, `src/hscaffold/module/lifecycle/`, `tests/module/lifecycle/` | `hscaffold upgrade` prints the files it would change and writes nothing until confirmed, and asks nothing in non-interactive mode (REQ-T09-02); an override survives an upgrade; `hscaffold uninstall` removes exactly the manifest's files and leaves every other file; `hscaffold doctor` exits non-zero on a hand-edited managed file; the three run again with no further change |
| T1.11 Settings of each AI coding tool, managed key by key, and its whole folder accounted for | The harness's keys of each tool's settings (hooks, permissions, environment, worktree base, status line) merged with the team's own (REQ-T13-03), personal settings never written and ignored by Git (REQ-T13-04), the CI settings file (REQ-T13-05), the settings check (REQ-T13-07), the check that every file of the tool's folder is managed or an exception (REQ-T13-08), and every surface of each chosen tool configured fully, what a tool lacks kept by Git hooks, the checks at hand-back or CI (REQ-T13-09), and the registration of the Gemini CLI, Cursor and Antigravity CLI adapters under `hscaffold.ai_tools` ([I-T01-03](../../../03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md)), moved from T1.08, T1.09 and T1.12 so that those three run in parallel (owner, 2026-12-06), on [T13](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md) and [D35](../../../06-decisions/technical/d35-ai-tool-settings-and-hooks-are-managed-files.md) | `src/hscaffold/engine/managed/`, `src/hscaffold/extension/adapter/ai/`, `tests/extension/adapter/ai/` | A team's own allow entry and hook survive two upgrades; a removed deny entry fails the drift check and names the key; `settings.local.json` keeps its hash and is in `.gitignore`; a file planted by hand in `.claude/` fails the check and is named; uninstall leaves only the exceptions and the team's keys; for each of the five tools, a sample project has every surface of the table of REQ-T13-09 the tool has, and a forbidden push by that tool's agent is refused |
| T1.12 Antigravity CLI adapter | The adapter for Antigravity CLI (REQ-T05-08, Proposed until [Q14](../../../07-questions/q14-gemini-cli-and-cursor-changed-in-2026.md) is answered): `AGENTS.md` and `.agents/` at project scope, `~/.gemini/config/` at global scope, the command line of `agy -p` for P5, the lacks reported (no project permissions file, no CI sign-in) | `src/hscaffold/extension/adapter/ai/antigravity/`, `tests/extension/adapter/ai/antigravity/` | The contract tests pass; both scopes written and listed; a rule whose front matter the tool would drop fails the settings check; output lost when piped is reported as a failed run |

## <a id="demo"></a>📽️ Demo

A [U04 Platform engineer](../../../01-users/personas/u04-platform-engineer.md) shows, on a temporary folder, on Windows, macOS and Linux:

1. **A configuration.** A `harness.yaml` that lists Claude Code and Gemini CLI at project scope and Codex and Cursor at project scope.
2. **First generation.** `hscaffold upgrade` on a folder that holds a `harness.yaml` and no manifest writes the files for the first time (Proposed: `init` takes over this step in P2). The manifest lists each file with its hash.
3. **An override.** A file added to the overrides folder changes a generated one. `hscaffold upgrade` again keeps it and changes nothing else.
4. **Drift.** A managed file is edited by hand: `hscaffold doctor` exits non-zero and names the file.
5. **Upgrade with a preview.** A newer template is installed: `hscaffold upgrade` lists its changes, then writes them once confirmed.
6. **Global scope.** The same for Claude Code and Gemini CLI at global scope in a temporary home folder: the repository's rule index and hooks stay in the project ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)).
7. **Uninstall.** `hscaffold uninstall` for one scope removes the files of its manifest and nothing else.
8. **What a tool lacks.** With no Cursor command-line agent, the doctor report says so.

## <a id="exit"></a>🚪 Exit criteria

**Managed files**

- [ ] Templates render to the same bytes on the three systems, and a missing variable is an error that names it.
- [ ] The manifest lists every managed file with its hash, and a second generation changes nothing.
- [ ] An override is never overwritten by a generation or an upgrade.
- [ ] A hand-edited managed file fails the drift check, a line-ending difference does not.

**Adapters**

- [ ] The four adapters pass the same contract tests, and no adapter imports another.
- [ ] Claude Code and Gemini CLI install at project and at global scope, and a project file wins over the global one of the same name.
- [ ] What only makes sense in one repository is never written to the global scope.
- [ ] What a tool lacks is reported and never dropped silently.
- [ ] Every chosen tool is configured fully, what it lacks kept by Git hooks, the checks at hand-back or CI; each tool's settings are merged key by key with the team's, its local settings are never written, and every file of its folder is managed or a listed exception.

**Lifecycle**

- [ ] `hscaffold upgrade` previews before it writes, `hscaffold uninstall` removes only the files of the manifest of the scope it is given, `hscaffold doctor` reports drift and exits non-zero.
- [ ] Each command runs again and does nothing twice, and asks nothing in non-interactive mode.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases:** [P0 Foundations](01-p0-foundations.md): the package and its command, the `harness.yaml` model, the registry, the terminal kit and the convention tests.

**Decisions needed:** [D7](../../../06-decisions/product/d7-ai-coding-tools-of-the-first-release.md), [D13](../../../06-decisions/technical/d13-engine-orchestrator.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md), [D24](../../../06-decisions/product/d24-project-or-global-scope.md). The answers to [Q9](../../../07-questions/q9-cursor-headless-runs.md) and [Q10](../../../07-questions/q10-hooks-on-windows.md) are needed by T1.09 and T1.06.

**What P1 hands to the next phases**

| Phase | Takes from P1 |
| --- | --- |
| [🛣️ P2 Language packs and project setup](03-p2-language-packs-and-init.md) | The renderer, manifest and overrides that `init` generates through, the adapters the wizard asks for, the scopes |
| [🛣️ P3 Rules and specifications](04-p3-rules-and-specifications.md) | The templates and adapters that render the rules for each AI coding tool |
| [🛣️ P5 Orchestrator and tickets](06-p5-orchestrator-and-tickets.md) | The command line of each tool's headless run and its tiers, declared by each adapter |
| [🛣️ P7 Project adoption](08-p7-project-adoption.md) | The manifest and backups of an installation on an existing project |

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The tools change their file layouts or headless flags | An adapter writes files the tool no longer reads | Each adapter owns its templates and its contract tests, and the doctor report names the tool version it was written for (Proposed) |
| Cursor has no usable headless agent ([Q9](../../../07-questions/q9-cursor-headless-runs.md)) | P5 cannot run agents through Cursor | The tool is still configured fully (REQ-T13-09); only its agent runs are reported as not available (REQ-T05-07), and its `grok -p` is tried first |
| Hooks cannot run in PowerShell or cmd ([Q10](../../../07-questions/q10-hooks-on-windows.md)) | The hooks of the generated harness fail on Windows | Hooks call `hscaffold hook <name>`, so the frozen binary runs them (Proposed) |
| A hash differs between systems | The drift check reports false drift | Line endings are normalised before hashing (REQ-T07-05), and the tests run on the three systems |
| A global-scope file overrides a project file by mistake | A user's configuration changes a team's behaviour | The project wins over the global by rule (BR-F3-04), and the contract tests check it for each adapter |
| An upgrade rewrites a file the team changed | A team loses its customisation | Customisation lives in the overrides folder only, and the preview lists every change before the write (BR-F3-07) |

---

⬅️ [P0: Foundations](01-p0-foundations.md) · ⬆️ [Up](README.md) · ➡️ [P2: Language packs and project setup](03-p2-language-packs-and-init.md)
