# 🎫 T9.47: Pack kinds for skills, hooks and MCP servers

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.47](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S30](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s30), no fixed dates (sprints are ordering groups): the rate-limit answers of the AI tools, the skills of the apps' scheduled tasks, pack kinds for skills, hooks and MCP servers, and the personal level
- **Epic:** [E9.6 Extensible at every level](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the engine extensible at every level, pack kinds among its pieces

## 🔭 What it delivers

- Three more kinds of data pack, `skill`, `hook` and `mcp-server` (Proposed names), each versioned, signed, pinned in `harness.yaml` under `packs` and in the lock, as [REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) criterion 1 states.
- Skill, hook and MCP-server packs read as tool-neutral data, and a pack with a script, a binary or a file outside the layout of its kind refused, as [REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) criteria 2 to 4 and 6 state.
- Each pack rendered by every chosen AI coding tool adapter into its tool's files, as [REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) criteria 2 to 4 state.
- Every skill, hook and server scanned before it is written, the findings shown in the preview and asked about, as [REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) criterion 5 states.
- The refusal of a pack that clashes with the harness's guards or names, or that names a provider, a tool or a model, as [REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) criteria 7 and 8 state.

## 📚 Features, use cases and business rules

- [📌 REQ-T01-12: Pack kinds for skills, hooks and MCP servers](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md): "The engine must install three more kinds of data pack".
- [📌 REQ-T01-07: Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md): the mechanism the three kinds are installed through (REQ-T01-12, statement).
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md): "Skills, hooks and MCP servers are pack kinds, data only, scanned and rendered by each adapter".
- [📜 D43: Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md): the packs are tool-neutral data, and step kinds stay code (REQ-T01-12).
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md): the lock's `kind` holds `skill`, `hook` and `mcp-server`.
- [📝 UC-F3-09: Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md): the flow a pack is installed by.
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md): the preview and confirmation before a pack's files are written.
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): a hook that would replace, disable or run before a harness guard is refused (REQ-T01-12 criterion 7).
- [📏 BR-F5-13: A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md): a skill, hook or server pack that names one is refused the same way (REQ-T01-12 criterion 8).
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md): the skills folder each adapter writes a skill into (REQ-T01-12 criterion 2).
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md): a tool with no surface for a hook's event is a reported lack.
- [📌 REQ-T07-11: Every MCP file is merged key by key, TOML included](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md): how each adapter merges a server into its tool's MCP file.
- [📌 REQ-T13-14: MCP servers are checked before they are written](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md): the check every server of a pack goes through.
- [📌 REQ-T08-06: Skills and hooks scanned before they are written](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md): the scan "for the commands it runs, the network access it makes and the secrets it holds".

## 🏗️ Technical pages it builds on

- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations): `kinds()` lists "the pack kinds that come as data, `workflow`, `agent`, `rule`, `skill`, `hook` and `mcp-server`".
- [🏗️ AI tool adapter: command skills](../../technical/interfaces/ai-tool.md#command-skills): how an adapter renders skill files, and reports what its tool lacks.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes the pack sources, the adapters and the scan, and no front end, and the roadmap row names no screen page.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): commands with a test that ran on all three systems, all.
- [🔒 Security](../../specs/05-non-functional/security.md#measure): secrets found in the output, the logs and the files of a DEBUG run of every command, 0.

## ☑️ Acceptance criteria

1. **Given** the pack kinds, **when** they are listed, **then** they hold `skill`, `hook` and `mcp-server` beside `workflow`, `agent`, `rule`, `language` and `catalogue`, each versioned, signed, pinned in `harness.yaml` under `packs` and in the lock. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [E-F3-04](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), [UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))
2. **Given** a skill pack whose skills are folders in the Agent Skills layout (`SKILL.md` with `name` and `description`, Markdown only), **when** it is read and installed, **then** each chosen adapter writes each skill into its tool's skills folder as a managed file of the manifest, with the pack's version and hash. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [REQ-T13-09](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md))
3. **Given** a hook pack whose hooks each name a generic event, a matcher of generic tools, a command already installed on the machine and a time-out, **when** it is installed, **then** each adapter writes each hook into its tool's hook surface after the harness's own guards, and a tool with no surface for the event is a reported lack. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [REQ-T05-07](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md))
4. **Given** an MCP server pack whose servers each have a name, either a command with its arguments and a pinned version or a remote URL, the names of the environment variables it reads (never their values) and optionally the tools it enables, **when** it is installed, **then** each adapter merges each server into its tool's MCP file key by key, with its tool list where the tool has one, and the server is checked before it is written. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [REQ-T07-11](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md), [REQ-T13-14](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md))
5. **Given** a skill, hook or server pack, **when** it is installed or updated, **then** every skill, hook and server is scanned for the commands it runs, the network it reaches and the secrets it holds, the findings are shown in the preview and asked about, and nothing is written until the person confirms. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [REQ-T08-06](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md), [BR-F3-08](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md))
6. **Given** a pack that carries a script, a binary or a file outside the layout of its kind, **when** it is read, **then** it is refused and the file named, and no code of a pack is imported or run by the engine. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [REQ-T01-07](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md))
7. **Given** a hook that would replace, disable or run before one of the harness's guards, or a skill or server named like one of the harness's, **when** the pack is read, **then** it is refused and names the clash. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md))
8. **Given** a skill, hook or server pack that names a provider, a tool or a model, **when** `workflow check` or `pack add` reads it, **then** it is refused as a workflow pack is. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md))
9. **Given** a local Git repository per kind with a signed tag, **when** the tests run on Windows, macOS and Linux, **then** they pass for each kind on every adapter: a skill rendered, a hook written after the guards and reported where the tool lacks the event, a server merged into every MCP file, a pack with a script refused, a hook that replaces a guard refused, and a hook that reaches the network asked about in the preview. ([REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), [UC-F3-09](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md))

## 🚫 Out of scope

- The pack index and pack licences, delivered by [T9.41](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- Layered packs that extend another, see [T9.45](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s28).
- A company level, by source, see [T9.48](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s29).
- A pack kind that adds a step, and a pack marketplace run by the engine, ruled out by [D61](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

## 🧐 Assumptions

- REQ-T01-12 is proposed, waiting for the owner: the kind names, the Agent Skills layout, the hook event list and the rule that packs are data are marked Proposed. The ticket takes them as written.
- REQ-T01-12 lists the hook events as before a tool, after an edit, at the end of an agent and at session start. It names no identifiers for them or for the generic tools of a matcher. The plan proposes them, and the person approves them.
- The specifications give no file layout or format for a hook pack or an MCP server pack. The plan proposes one with kebab-case keys, and the person approves it.
- REQ-T01-12 criterion 5 writes nothing until the person confirms, while REQ-T08-06 criterion 3 makes a finding a warning when there is no terminal. The specifications do not settle a pack install with no terminal. The ticket takes the most conservative option: without the person's confirmation, nothing of the pack is written.
- I-T01-03 `fetch` names only `workflow`, `agent`, `rule` and `language` as pack kinds, while `kinds()` and REQ-T01-12 add the three new ones. The ticket takes it that `fetch` serves them too.
- The roadmap row's paths name no `command/`, `module/` or `conf/` folder, and no `tests/contract/ai/`, which REQ-T01-12 names for its tests. The plan lists any file it changes outside those paths.
- The roadmap row lists the adapters `claude`, `codex`, `gemini`, `cursor`, `antigravity` and `opencode`. The ticket takes "every adapter" as these, and any other tool they serve through shared code as covered by what they render.
