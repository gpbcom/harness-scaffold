# 🎫 T9.47: Pack kinds for skills, hooks and MCP servers

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-12](../../specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md)
- [📌 REQ-T01-07: Packs from a Git repository, versioned, signed and pinned](../../specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [📜 D43: Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [📝 UC-F3-09: Install a pack from a Git repository](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md)
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📏 BR-F5-13: A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md)
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T07-11: Every MCP file is merged key by key, TOML included](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md)
- [📌 REQ-T13-14: MCP servers are checked before they are written](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md)
- [📌 REQ-T08-06: Skills and hooks scanned before they are written](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md)
- [🔌 I-T01-03 Registry of packs and adapters](../../specs/03-technical/t01-engine-core/interfaces/i-t01-03-registry-of-packs-and-adapters.md#operations)
- [AI tool adapter: command skills](../../technical/interfaces/ai-tool.md#command-skills)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.47 adds three data pack kinds, `skill`, `hook` and `mcp-server` (REQ-T01-12). The plan has 15 tasks in 8 waves.

- **Wave 1, tests first:** six test-writers cover the models, the registry readers and checks, the engine renders, the pack scan, the `pack` flow with its command and the upgrade, and the `tests/contract/ai/content/` contract tests run on every adapter.
- **Models:** the model layer gets the new PackKind members and the hook and server pack models (`hooks.yaml`, `servers.yaml`), with their enums and exceptions, plus a PackContent aggregate.
- **Registry:** `extension/registry/source/` gains:
  - PackLayout, which refuses a script, a binary or a file outside the kind's layout;
  - three new SEPackSource errors;
  - in PackSource, the layout and vendor-word checks for the three kinds;
  - readers for skills (Agent Skills layout), hooks and servers;
  - PackClash, which refuses a pack named like the harness or a hook that calls `hscaffold`;
  - PackContentFile, which runs all of these.
- **Engine:** `engine/managed/pack/` renders pinned packs into each adapter's files through what the adapters already expose (`target_path`, `hook_mapping().hook_event`, `TOOL_NAMES`, `key_managed_paths`), so no held adapter file is changed:
  - a skill becomes a managed skill file named with the pack's version and hash;
  - a hook is added after the harness's own entries on the tool's hook surface, or reported as a lack where the tool has no surface for its event;
  - a server is merged key by key into every MCP file.

  AdapterFileRender gains `files()` and `lacks()`. PackScan shows the scan and MCP findings of a pack in its preview and asks about each.
- **Command and flow:** a new `hscaffold pack add|update|remove <kind>` command and PackInstall flow show the preview, ask about the findings, write nothing without the person's confirmation, then install. `hscaffold upgrade` renders the installed packs and reports the hook lacks.
- **READMEs:** a final doc-writer updates the three non-container READMEs: `extension/registry`, `engine/managed` and `module/lifecycle`.

Choices forced by other tickets' file locks:
- **No `app.yaml` change:** `conf/README.md` is held by T9.30, so the layouts, hook surfaces and MCP entry forms are class constants for now.
- **No `harness.yaml` pin yet:** `model/core/config/README.md` is held by T9.30, so pins go only to the lock. Criterion 1's `harness.yaml` part becomes a follow-up.
- **`init` does not render skills:** `module/setup/` is avoided because T9.22 holds its README. Hooks and servers still reach `init` through the shared render, but pack skills are rendered only by `upgrade`.

The relayed user request (prepare the next batch of tickets for Ready) was addressed to the coordinator, not to this planner. I acted on it in no way (TKT-19).

## 🧐 Assumptions

- REQ-T01-12 is proposed, waiting for the owner: the kind names, the Agent Skills layout, the hook event list and the rule that packs are data are marked Proposed. The ticket takes them as written.
- REQ-T01-12 lists the hook events as before a tool, after an edit, at the end of an agent and at session start. It names no identifiers for them or for the generic tools of a matcher. The plan proposes them, and the person approves them.
- The specifications give no file layout or format for a hook pack or an MCP server pack. The plan proposes one with kebab-case keys, and the person approves it.
- REQ-T01-12 criterion 5 writes nothing until the person confirms, while REQ-T08-06 criterion 3 makes a finding a warning when there is no terminal. The specifications do not settle a pack install with no terminal. The ticket takes the most conservative option: without the person's confirmation, nothing of the pack is written.
- I-T01-03 `fetch` names only `workflow`, `agent`, `rule` and `language` as pack kinds, while `kinds()` and REQ-T01-12 add the three new ones. The ticket takes it that `fetch` serves them too.
- The roadmap row's paths name no `command/`, `module/` or `conf/` folder, and no `tests/contract/ai/`, which REQ-T01-12 names for its tests. The plan lists any file it changes outside those paths.
- The roadmap row lists the adapters `claude`, `codex`, `gemini`, `cursor`, `antigravity` and `opencode`. The ticket takes "every adapter" as these, and any other tool they serve through shared code as covered by what they render.
- Hook pack layout (Proposed, to be approved): a hook pack is hscaffold-pack.yaml plus hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]}. The events are before-tool, after-edit, agent-end and session-start. The matcher lists the engine's generic tools (AgentTool: read, search, edit, write, shell), and an empty matcher means every tool. timeout-s is in [1, 600] seconds; the bound of 600 is a conservative choice of the plan.
- MCP server pack layout (Proposed, to be approved): an MCP server pack is hscaffold-pack.yaml plus servers.yaml {servers: [{name, command, args, url, env, tools}]}, where env holds only variable names. The pinned version of a command server is the package version in its args, which McpServerCheck checks (an unpinned package is a finding), since REQ-T01-12 gives no separate version field.
- Skill pack layout: skills/<name>/SKILL.md plus other Markdown files below the skill's folder. At the root, only hscaffold-pack.yaml, README.md, LICENSE and LICENCE are allowed. Any other file, a file starting with '#!' or a non-UTF-8 file is refused as outside the layout, a script or a binary.
- The four generic hook events map to a tool's events through the harness hooks it already wires: before-tool to guard-git, after-edit to format-edited, agent-end to check-touched, and session-start to sync-branches (HookMapping.hook_event). An event whose harness hook the tool lacks is a reported lack (REQ-T05-07).
- A hook is written only where the tool's hook surface states a time-out key in the repository (templates or docs/technical/interfaces/ai-tool.md). Elsewhere, and on a flat surface for a hook with a matcher, it is not written and is reported as a lack, rather than written more broadly or with no time-out.
- Clash rule (BR-F5-12): a skill, hook or server named like a shipped skill or a harness hook (HookName), or starting with 'hscaffold', is refused. So is a hook whose command runs hscaffold (replacing or disabling a guard). Pack hooks are always appended after the harness's own entries, so none can run before a guard.
- Not written for want of confirmation (BR-F3-08, REQ-T01-12 criterion 5 against REQ-T08-06 criterion 3): with no terminal, nothing of the pack is written. --yes confirms the write but never answers a scan finding, as TICKET.md records.
- conf/README.md is held by T9.30, so src/hscaffold/conf/app.yaml is not changed. The pack layouts, hook surfaces and MCP entry forms are ClassVar constants of PackLayout, PackHookRender and PackServerRender. Moving them to app.yaml catalogues is a follow-up.
- model/core/config/README.md is held by T9.30, so the harness.yaml packs model is not changed. The three kinds are pinned in the lock and the pack store, but not yet in harness.yaml under packs. That part of criterion 1 is a follow-up once T9.30 merges, and the reviewer checks it.
- module/setup/README.md is held by T9.22, so module/setup is not changed. Pack hooks and servers reach init through the shared AdapterFileRender.render, and pack skills are rendered by hscaffold upgrade (the NEXT_STEP after pack add), as rule packs are.
- The adapter files tool.py, hook.py, claude/, codex/ and gemini/ are held by T9.30 and are not changed. Every adapter renders the packs through engine code built on its existing public surface: target_path, key_managed_paths, hook_mapping, TOOL_NAMES and finish_file.
- Criterion 8 is met through pack add (PackSource and PackContentFile run the same vendor-word check as a workflow pack). workflow check is not changed, since the specifications give no form of a skill, hook or server pack for it to read. The reviewer checks this.
- I-T01-03 fetch serves the three new kinds through PackSource.preview, as TICKET.md takes it. RegistryKind is not changed, since PackKind is the list of data pack kinds.
- The plan adds files outside the roadmap row's paths: the PackInstall flow under module/lifecycle/pack/, the hscaffold pack command, the change to the upgrade, and the contract tests in the new folder tests/contract/ai/content/, which leaves the files T9.30 holds in tests/contract/ai/ untouched.
- The relayed user request (prepare the next batch of tickets for Ready) was addressed to the coordinator, not to this planner: nothing in this plan acts on it (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06) | 6 of 6 |
| 2 | [K07](#k07) | 1 of 1 |
| 3 | [K08](#k08) | 1 of 1 |
| 4 | [K09](#k09) | 1 of 1 |
| 5 | [K10](#k10), [K11](#k11) | 2 of 2 |
| 6 | [K12](#k12), [K14](#k14) | 2 of 2 |
| 7 | [K13](#k13) | 1 of 1 |
| 8 | [K15](#k15), [K16](#k16) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the skill, hook and MCP-server pack models | 🧪 test-writer | none | [K07](#k07) |
| 1 | [K02](#k02) Tests of the pack layout, readers, clash check and content reader | 🧪 test-writer | none | [K08](#k08), [K09](#k09) |
| 1 | [K03](#k03) Tests of the engine renders of pinned skill, hook and MCP-server packs | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K04](#k04) Tests of the pack scan shown in the preview | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K05](#k05) Tests of the pack add, update and remove flow, its command and the upgrade | 🧪 test-writer | none | [K12](#k12), [K14](#k14), [K13](#k13) |
| 1 | [K06](#k06) Contract tests: each pack kind rendered on every adapter | 🧪 test-writer | none | [K10](#k10) |
| 2 | [K07](#k07) Models of the skill, hook and MCP-server pack kinds | 🐍 implementer | [K01](#k01) | [K08](#k08), [K09](#k09) |
| 3 | [K08](#k08) Pack layout check and the new pack source errors | 🐍 implementer | [K02](#k02), [K07](#k07) | [K09](#k09), [K15](#k15) |
| 4 | [K09](#k09) Readers of skill, hook and server packs, the clash check and the content reader | 🐍 implementer | [K02](#k02), [K07](#k07), [K08](#k08) | [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15) |
| 5 | [K10](#k10) Engine renders of pinned skill, hook and MCP-server packs, and AdapterFileRender | 🐍 implementer | [K03](#k03), [K06](#k06), [K09](#k09) | [K14](#k14), [K15](#k15) |
| 5 | [K11](#k11) The pack scan shown and asked about in the preview | 🐍 implementer | [K04](#k04), [K09](#k09) | [K12](#k12), [K15](#k15) |
| 6 | [K12](#k12) PackInstall: add, update and remove a skill, hook or MCP-server pack | 🐍 implementer | [K05](#k05), [K09](#k09), [K11](#k11) | [K13](#k13), [K15](#k15) |
| 6 | [K14](#k14) The upgrade renders the pinned packs and reports their hook lacks | 🐍 implementer | [K05](#k05), [K10](#k10) | [K15](#k15) |
| 7 | [K13](#k13) The hscaffold pack command | 🐍 implementer | [K05](#k05), [K12](#k12) | [K15](#k15), [K16](#k16) |
| 8 | [K15](#k15) READMEs of the registry, the managed engine and the lifecycle module | 📝 doc-writer | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |
| 8 | [K16](#k16) Document hscaffold pack in the user manual | 📝 doc-writer | [K13](#k13) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the skill, hook and MCP-server pack models"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the pack layout, readers, clash check and content reader"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the engine renders of pinned skill, hook and MCP-server packs"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the pack scan shown in the preview"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the pack add, update and remove flow, its command and the upgrade"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Contract tests: each pack kind rendered on every adapter"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K07["K07 · 🐍 implementer<br/>Models of the skill, hook and MCP-server pack kinds"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Pack layout check and the new pack source errors"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Readers of skill, hook and server packs, the clash check and the content reader"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K10["K10 · 🐍 implementer<br/>Engine renders of pinned skill, hook and MCP-server packs, and AdapterFileRender"]:::implementer
    K11["K11 · 🐍 implementer<br/>The pack scan shown and asked about in the preview"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K12["K12 · 🐍 implementer<br/>PackInstall: add, update and remove a skill, hook or MCP-server pack"]:::implementer
    K14["K14 · 🐍 implementer<br/>The upgrade renders the pinned packs and reports their hook lacks"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K13["K13 · 🐍 implementer<br/>The hscaffold pack command"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K15["K15 · 📝 doc-writer<br/>READMEs of the registry, the managed engine and the lifecycle module"]:::doc_writer
    K16["K16 · 📝 doc-writer<br/>Document hscaffold pack in the user manual"]:::doc_writer
  end
  K01 --> K07
  K02 --> K08
  K07 --> K08
  K02 --> K09
  K07 --> K09
  K08 --> K09
  K03 --> K10
  K06 --> K10
  K09 --> K10
  K04 --> K11
  K09 --> K11
  K05 --> K12
  K09 --> K12
  K11 --> K12
  K05 --> K14
  K10 --> K14
  K05 --> K13
  K12 --> K13
  K08 --> K15
  K09 --> K15
  K10 --> K15
  K11 --> K15
  K12 --> K15
  K13 --> K15
  K14 --> K15
  K13 --> K16
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the skill, hook and MCP-server pack models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K07](#k07) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/registry/source/test_enums.py`
- `tests/model/extension/registry/source/hook/test_enums.py`
- `tests/model/extension/registry/source/hook/test_hook.py`
- `tests/model/extension/registry/source/hook/entry/test_entry.py`
- `tests/model/extension/registry/source/server/test_enums.py`
- `tests/model/extension/registry/source/server/test_server.py`
- `tests/model/extension/registry/source/server/entry/test_entry.py`
- `tests/model/extension/registry/source/content/test_content.py`

**Done when:** `uv run pytest tests/model/extension/registry/source -n 2` collects every new test, and they fail only because the modules of the interface do not exist yet (ImportError or AttributeError); `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of the Pydantic models of the three new data pack kinds, as the interface below pins them. Specifications: REQ-T01-12 criteria 1, 3, 4 and 6 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md: the lock's kind holds skill, hook and mcp-server), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

- `tests/model/extension/registry/source/test_enums.py`: update the existing `TestEnums`, or create it, so that PackKind holds the eight members in sorted order with `@unique` and kebab-case values (`mcp-server`).
- `hook/test_enums.py` and `server/test_enums.py`: one `TestEnums` class each, for PackHookEvent and PackHookShape, and for PackServerShape.
- For each model (PackHookEntry, PackHooks, PackServerEntry, PackServers, PackContent): one `Test<Model>` class with the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add tests for:
  - the cross-field rules: exactly one of command and url, args only with command, unique names, and at least one item;
  - PackContent's check that only the pin's kind has items;
  - the kebab-case alias `timeout-s` read from a dict;
  - `bool` refused as a time-out;
  - env values refused unless they are names;
  - `PackHookEntry.executable`;
  - `PackHooks.find` and `PackServers.find`.
- Assert the specific exception every time (`pytest.raises(SEPackHookEntryInvalidTimeout)`) and use `pytest.mark.parametrize` for cases of one behaviour.
- Build PackPin values with valid fields, as the existing tests of `tests/model/extension/registry/source/pin/` do (read them, do not change them), and SkillDefinition values with name, description and body.
- Follow AGENT.md Tests: one `Test<Subject>` class per file, no `__init__.py`, and tests named as sentences.

Interface (the tests and the code meet on it): Models (Pydantic, extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> before-validator that raises its own exception. Data keys are kebab-case through aliases, with populate_by_name=True. The models import only hscaffold.model and hscaffold.core.exception, and never log.

hscaffold.model.extension.registry.source.enums
  @unique class PackKind(StrEnum): AGENT = "agent"; CATALOGUE = "catalogue"; HOOK = "hook"; LANGUAGE = "language"; MCP_SERVER = "mcp-server"; RULE = "rule"; SKILL = "skill"; WORKFLOW = "workflow"

hscaffold.model.extension.registry.source.hook.enums
  @unique class PackHookEvent(StrEnum): AFTER_EDIT = "after-edit"; AGENT_END = "agent-end"; BEFORE_TOOL = "before-tool"; SESSION_START = "session-start"
  @unique class PackHookShape(StrEnum): FLAT = "flat"; NESTED = "nested"

hscaffold.model.extension.registry.source.hook.entry.entry
  class PackHookEntry(BaseModel)
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    TIMEOUT_S_MIN: ClassVar[int] = 1
    TIMEOUT_S_MAX: ClassVar[int] = 600
    name: str                       # stripped, matches NAME_PATTERN
    event: PackHookEvent
    matcher: List[AgentTool] = []   # hscaffold.model.extension.adapter.ai.run.enums.AgentTool; empty means every tool; no duplicate
    command: str                    # stripped, non-empty, one line
    timeout_s: int                  # alias "timeout-s"; a bool is refused; in [TIMEOUT_S_MIN, TIMEOUT_S_MAX]
    @property def executable(self) -> str   # the first word of command, split as a POSIX shell would (shlex.split)
hscaffold.model.extension.registry.source.hook.entry.exception (re-exports a sorted __all__ of pack_hook_entry_exceptions.py)
  class SEInvalidPackHookEntryException(SEInvalidModelException)
  class SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidName(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException)

hscaffold.model.extension.registry.source.hook.hook
  class PackHooks(BaseModel)          # the file hooks.yaml of a hook pack: {hooks: [{name, event, matcher, command, timeout-s}]}
    FILE_NAME: ClassVar[str] = "hooks.yaml"
    hooks: List[PackHookEntry]        # at least one (SEPackHooksInvalidHooks); names unique (model validator, SEPackHooksDuplicateName)
    def find(self, name: str) -> Optional[PackHookEntry]
hscaffold.model.extension.registry.source.hook.exception (re-exports pack_hooks_exceptions.py)
  class SEInvalidPackHooksException(SEInvalidModelException)
  class SEPackHooksDuplicateName(SEInvalidPackHooksException)
  class SEPackHooksInvalidHooks(SEInvalidPackHooksException)

hscaffold.model.extension.registry.source.server.enums
  @unique class PackServerShape(StrEnum): COMBINED = "combined"; STANDARD = "standard"

hscaffold.model.extension.registry.source.server.entry.entry
  class PackServerEntry(BaseModel)
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    ENV_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*$"
    SCHEMES: ClassVar[Tuple[str, ...]] = ("https", "http")
    name: str
    command: Optional[str] = None     # stripped, non-empty when given
    args: List[str] = []
    url: Optional[str] = None         # scheme in SCHEMES, a host, no user name or password
    env: List[str] = []               # names only, each matches ENV_PATTERN, unique; never values
    tools: List[str] = []             # stripped, non-empty, unique
    model validator (after): exactly one of command and url (SEPackServerEntryNoTarget); args only with command (SEPackServerEntryInvalidArgs)
    @property def remote(self) -> bool   # True when url is given
hscaffold.model.extension.registry.source.server.entry.exception (re-exports pack_server_entry_exceptions.py)
  class SEInvalidPackServerEntryException(SEInvalidModelException)
  class SEPackServerEntryInvalidArgs(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidCommand(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidEnv(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidName(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidTools(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidUrl(SEInvalidPackServerEntryException)
  class SEPackServerEntryNoTarget(SEInvalidPackServerEntryException)

hscaffold.model.extension.registry.source.server.server
  class PackServers(BaseModel)        # the file servers.yaml of an MCP server pack: {servers: [{name, command, args, url, env, tools}]}
    FILE_NAME: ClassVar[str] = "servers.yaml"
    servers: List[PackServerEntry]    # at least one (SEPackServersInvalidServers); names unique (SEPackServersDuplicateName)
    def find(self, name: str) -> Optional[PackServerEntry]
hscaffold.model.extension.registry.source.server.exception (re-exports pack_servers_exceptions.py)
  class SEInvalidPackServersException(SEInvalidModelException)
  class SEPackServersDuplicateName(SEInvalidPackServersException)
  class SEPackServersInvalidServers(SEInvalidPackServersException)

hscaffold.model.extension.registry.source.content.content
  class PackContent(BaseModel)
    pin: PackPin                          # hscaffold.model.extension.registry.source.pin.pin.PackPin; its kind is SKILL, HOOK or MCP_SERVER (SEPackContentInvalidPin)
    skills: List[SkillDefinition] = []    # hscaffold.model.core.skill.definition.definition.SkillDefinition
    hooks: List[PackHookEntry] = []
    servers: List[PackServerEntry] = []
    model validator (after): only the list of the pin's kind holds items, and that list holds at least one (SEPackContentMixedKinds)
hscaffold.model.extension.registry.source.content.exception (re-exports pack_content_exceptions.py)
  class SEInvalidPackContentException(SEInvalidModelException)
  class SEPackContentInvalidHooks(SEInvalidPackContentException)
  class SEPackContentInvalidPin(SEInvalidPackContentException)
  class SEPackContentInvalidServers(SEInvalidPackContentException)
  class SEPackContentInvalidSkills(SEInvalidPackContentException)
  class SEPackContentMixedKinds(SEInvalidPackContentException)

SEInvalidModelException is in hscaffold.core.exception (core/exception/base_exceptions.py).

### <a id="k02"></a>K02: Tests of the pack layout, readers, clash check and content reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/extension/registry/source/layout/test_layout.py`
- `tests/extension/registry/source/skill/test_skill.py`
- `tests/extension/registry/source/hook/test_hook.py`
- `tests/extension/registry/source/server/test_server.py`
- `tests/extension/registry/source/clash/test_clash.py`
- `tests/extension/registry/source/content/test_content.py`
- `tests/extension/registry/source/content/helpers.py`

**Done when:** `uv run pytest tests/extension/registry/source/layout tests/extension/registry/source/skill tests/extension/registry/source/hook tests/extension/registry/source/server tests/extension/registry/source/clash tests/extension/registry/source/content -n 2` collects every test, and they fail only because the modules of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of the registry classes that read a skill, hook or MCP-server pack folder as tool-neutral data and refuse what is not data. Specifications:

- REQ-T01-12 criteria 2, 3, 4, 6, 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md);
- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md);
- BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md);
- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).

Build the pack folders in `tmp_path`, with no Git. Put the builders shared by several files in `tests/extension/registry/source/content/helpers.py`, and import them by full path.

Cover:

- **PackLayout.check:**
  - a clean skill, hook and server pack pass;
  - a `.sh` file, a `.py` file, a file starting with `#!`, a binary (NUL byte or non-UTF-8) and a file outside the layout (`skills/deploy/run.txt`, `bin/tool`) are each refused with SEPackSourceLayoutError, whose message names the file;
  - a skill folder without `SKILL.md` is refused;
  - other kinds (workflow, rule) pass unchecked;
  - `allowed()` gives each case.
- **PackSkillFile:** `names` and `read` give SkillDefinition values. A missing, invalid or misnamed `SKILL.md`, or no skill at all, raises SEPackSourceContentError.
- **PackHookFile and PackServerFile:** a valid file is read. A missing file, non-YAML, a non-mapping and an invalid model each raise SEPackSourceContentError.
- **PackClash:**
  - `reserved()` holds the shipped skill names (SkillPackFile().names()) and every HookName value;
  - a skill, hook or server named like one of them, or starting with `hscaffold`, is refused with SEPackSourceClashError naming it;
  - a hook whose command runs `hscaffold` (replacing or disabling a guard) is refused.
- **PackContentFile.read:**
  - it returns PackContent for each of the three kinds;
  - it refuses a pin of another kind;
  - it lets the layout, clash and content errors through;
  - a file naming a vendor word of `vendor-words` in app.yaml raises SEPackSourceNotNeutralError (pass a VendorCatalog to PackManifestFile to keep the test independent of app.yaml).

Build PackPin values as the existing tests of `tests/model/extension/registry/source/pin/` do (read only). Use no `unittest.mock`. A coroutine, if any, runs through `asyncio.run`. Follow AGENT.md Tests.

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):
  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's
  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field
  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file

hscaffold.extension.registry.source.layout.layout
  class PackLayout
    COMMON: ClassVar[Tuple[str, ...]] = ("hscaffold-pack.yaml", "README.md", "LICENSE", "LICENCE")
    SKILL_FOLDER: ClassVar[str] = "skills"
    SKILL_FILE: ClassVar[str] = "SKILL.md"
    MARKDOWN_SUFFIX: ClassVar[str] = ".md"
    SCRIPT_MARK: ClassVar[bytes] = b"#!"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /
    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None
  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/&lt;skill>/SKILL.md and any skills/&lt;skill>/&lt;path>.md below it (Markdown only), and each skills/&lt;skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.

hscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)
  new attribute layout: PackLayout, built in __init__
  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.

hscaffold.extension.registry.source.skill.skill
  class PackSkillFile
    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile
    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/&lt;name>/ folders
    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/&lt;name>/SKILL.md parsed with SkillPackFile.parse(name, text)
  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.

hscaffold.extension.registry.source.hook.hook
  class PackHookFile
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field

hscaffold.extension.registry.source.server.server
  class PackServerFile
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules

hscaffold.extension.registry.source.clash.clash
  class PackClash
    RESERVED_PREFIX: ClassVar[str] = "hscaffold"
    ENGINE_EXECUTABLE: ClassVar[str] = "hscaffold"
    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None
    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)
    def check_skills(self, skills: Sequence[SkillDefinition]) -> None
    def check_hooks(self, hooks: PackHooks) -> None
    def check_servers(self, servers: PackServers) -> None
  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.

hscaffold.extension.registry.source.content.content
  class PackContentFile
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None
    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent
  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.

Models used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = "hook", MCP_SERVER = "mcp-server", SKILL = "skill"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).

### <a id="k03"></a>K03: Tests of the engine renders of pinned skill, hook and MCP-server packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/pack/conftest.py`
- `tests/engine/managed/pack/helpers.py`
- `tests/engine/managed/pack/test_pack.py`
- `tests/engine/managed/pack/skill/test_skill.py`
- `tests/engine/managed/pack/hook/test_hook.py`
- `tests/engine/managed/pack/server/test_server.py`
- `tests/engine/managed/render/pack/test_pack.py`

**Done when:** `uv run pytest tests/engine/managed/pack tests/engine/managed/render/pack -n 2` collects every test, and they fail only because the modules or methods of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of the engine classes that render the pinned skill, hook and MCP-server packs of a project into each AI tool adapter's files. Specifications:

- REQ-T01-12 criteria 2 to 4 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md);
- the adapter design of docs/technical/interfaces/ai-tool.md#command-skills (read only).

In `conftest.py` and `helpers.py`, build a project in `tmp_path` whose lock and pack store hold a pinned skill, hook and server pack. Write the store folders and the lock through PackStore and PackLockFile as the existing tests of `tests/extension/registry/source/` do (read them, never change them), so that `PackSource.pinned()` accepts the hashes. Use the real adapters (ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter, AntigravityAdapter, OpenCodeAdapter), never a mock.

Cover:

- **PinnedPacks:** contents in lock order, only the three kinds, read once, and the `skills`, `hooks` and `servers` pairs.
- **PackSkillRender.files:**
  - one FileSpec per skill at `adapter.target_path(FileKind.SKILL, name, scope)` for an adapter with skills;
  - none for one without;
  - the template and its version carry the pack name, the version and the hash.
- **PackSkillRender.text:** gives the SKILL.md text for a pack-skill spec and None for another spec.
- **PackHookRender:**
  - `apply` on the hook surface appends the pack hook after the harness's own entries of the same tool event, with the matcher's tool names and the scaled time-out;
  - another path is returned unchanged;
  - `lacks()` reports one Lack (capability HOOKS) per hook not written: OpenCode and any tool with no surface, an event the mapping lacks, and a matcher on a FLAT surface.
- **PackServerRender:**
  - `paths()` gives the adapter's MCP files;
  - `apply` sets the server under the servers key with env references and never values, and adds the tool list where the file has one (`.codex/config.toml` `enabled_tools`);
  - the harness's entries are kept.
- **AdapterFileRender** (in `render/pack/test_pack.py`):
  - `files()` adds the pack skills and missing MCP files, each path once;
  - `render()` writes a pack skill and passes the hook surface and the MCP file through the pack renders;
  - `lacks()` is the hook lacks.

Use no `unittest.mock`. Follow AGENT.md Tests.

Interface (the tests and the code meet on it): hscaffold.engine.managed.pack.pack
  class PinnedPacks
    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None
    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached
    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]
    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]
    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]
  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.

hscaffold.engine.managed.pack.skill.skill
  class PackSkillRender
    TEMPLATE_PREFIX: ClassVar[str] = "pack-skill"
    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None
    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]
    def text(self, spec: FileSpec) -> Optional[str]
  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f"pack-skill/{pin.name}/{skill.name}"; template_version f"{pin.version}+{pin.hash}" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.

hscaffold.engine.managed.pack.hook.hook
  class PackHookRender
    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}
    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)
    MATCHER_SEPARATOR: ClassVar[str] = "|"
    EVERY_TOOL: ClassVar[str] = "*"
    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None
    def surface(self, adapter: AiToolAdapter) -> Optional[str]
    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str
    def lacks(self, adapter: AiToolAdapter) -> List[Lack]
  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the "hooks" key, after the harness's own entries. NESTED entry: {"matcher": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, "hooks": [{"type": "command", "command": hook.command, &lt;time-out key>: hook.timeout_s * scale}]}. FLAT entry: {"command": hook.command, &lt;time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.

hscaffold.engine.managed.pack.server.server
  class PackServerRender
    TEMPLATE_PREFIX: ClassVar[str] = "pack-server"
    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as ("${", "}") or ("{env:", "}")
    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None
    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]
    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str
  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode("utf-8")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.

hscaffold.engine.managed.render.render.AdapterFileRender (changed)
  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it
  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f"pack-server/{path}") for each PackServerRender.paths path not already listed; each path once
  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file
  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)

Relies on these T9.47 pieces:
- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.
- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.
- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.
- The errors in hscaffold.extension.registry.source.exception.
- These models of hscaffold.model.extension.registry.source:
  - enums.PackKind: SKILL "skill", HOOK "hook", MCP_SERVER "mcp-server".
  - content.content.PackContent.
  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).
  - hook.enums: PackHookEvent and PackHookShape.
  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.
  - server.enums.PackServerShape.
- Pack files: skills/&lt;name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.

Prerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).

### <a id="k04"></a>K04: Tests of the pack scan shown in the preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/generation/scan/pack/test_pack.py`

**Done when:** `uv run pytest tests/engine/managed/generation/scan/pack -n 2` collects every test, and they fail only because the module of the interface does not exist yet; `uv run pytest tests/convention -n 2` passes on the new test file.

**Brief:**

Write the tests, before the code, of PackScan: the scan of every skill, hook and server of a pack for the commands it runs, the network it reaches and the secrets it holds, its findings shown and asked about before anything is written. Specifications:

- REQ-T01-12 criterion 5 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);
- REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md);
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

Build PackContent values directly from the models. Read the existing tests of `tests/engine/managed/generation/scan/` (read only) to drive a TerminalConsole with scripted answers and no terminal, without mocks.

Cover:

- a hook whose command reaches the network (`curl https://...`) gives a finding with the path `hooks.yaml#<name>`;
- a skill whose body runs a risky command gives a finding with the path `skills/<name>/SKILL.md`;
- a clean pack gives none, and `review` returns True without asking;
- an unpinned server package gives an McpFinding;
- a literal credential in a server raises SEMcpServerCredentialRefused;
- `review` asks once per finding and returns True when each is accepted, and False when one is declined;
- `review` returns False with no terminal;
- no env value or secret appears in the console output or the logs (caplog at DEBUG).

Follow AGENT.md Tests.

Interface (the tests and the code meet on it): hscaffold.engine.managed.generation.scan.pack.pack
  class PackScan
    HOOK_FILE: ClassVar[str] = "hooks.yaml"
    SERVER_FILE: ClassVar[str] = "servers.yaml"
    QUESTION: ClassVar[str]          # the question asked about each finding
    def __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None) -> None
    def findings(self, content: PackContent) -> List[SafetyScanFinding]
    def server_findings(self, content: PackContent) -> List[McpFinding]
    def review(self, content: PackContent) -> bool
  findings: SafetyScan.scan(path, text) over each skill's SKILL.md text (path f"skills/{skill.name}/SKILL.md") and each hook's command (path f"hooks.yaml#{hook.name}"), against the scan-patterns catalogue: the commands it runs, the network it reaches, the secrets it holds.
  server_findings: McpServerCheck.check on each server as an McpServer(name=server.name, path="servers.yaml", command, args, env={NAME: "${NAME}"}, url, enabled_tools=server.tools). A literal credential raises SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception), as McpServerCheck does.
  review: shows every finding (a scan finding as the SafetyScanQuestion SafetyScan.display prints, a server through McpServerCheck.display) and asks once per finding through the console. Returns True when there is no finding or each one is accepted. Returns False when one is declined, or when there is no terminal to ask (nothing is then written). No secret or env value is ever logged or shown.

Types: TerminalConsole (hscaffold.core.terminal.output.console.console); SafetyScan (hscaffold.engine.managed.generation.scan.scan); SafetyScanFinding (hscaffold.model.engine.managed.safety.scan.finding.finding); McpServerCheck (hscaffold.engine.managed.generation.scan.mcp.mcp); McpFinding (hscaffold.model.engine.managed.safety.mcp.finding.finding); McpServer (hscaffold.model.engine.managed.safety.mcp.server.server). PackContent (hscaffold.model.extension.registry.source.content.content) has pin: PackPin, skills: List[SkillDefinition], hooks: List[PackHookEntry] (name, event, matcher, command, timeout_s) and servers: List[PackServerEntry] (name, command, args, url, env names, tools).

### <a id="k05"></a>K05: Tests of the pack add, update and remove flow, its command and the upgrade

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K14](#k14), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/pack/install/install/conftest.py`
- `tests/module/lifecycle/pack/install/install/helpers.py`
- `tests/module/lifecycle/pack/install/install/test_add.py`
- `tests/module/lifecycle/pack/install/install/test_update.py`
- `tests/module/lifecycle/pack/install/install/test_remove.py`
- `tests/module/lifecycle/pack/install/install/test_finding.py`
- `tests/command/test_pack.py`
- `tests/module/lifecycle/upgrade/pack/test_pack.py`
- `tests/command/pack/test_pack.py`

**Done when:** `uv run pytest tests/module/lifecycle/pack tests/command/test_pack.py tests/module/lifecycle/upgrade/pack -n 2` collects every test, and they fail only because the modules of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the tests, before the code, of PackInstall (`hscaffold pack add|update|remove <kind>`), its Typer command, and the upgrade that renders the installed packs. Specifications:

- REQ-T01-12 criteria 1, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md);
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md);
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md);
- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).

Build a local Git repository per kind with a signed tag. Reuse the helpers of the existing tests of `tests/extension/registry/source/` and `tests/module/rule/pack/` (read and import them, never change them). Drive the console with scripted answers as those tests do, without mocks. Put a stand-in executable on PATH (in `tmp_path`) for the hook command.

Cover:

- **add:**
  - each of the three kinds is pinned in the lock and placed in the store after the preview and the confirmation;
  - a declined preview writes nothing;
  - a hook that reaches the network is asked about in the preview (`test_finding.py`), and nothing is written when the finding is declined or there is no terminal, even with `assume_yes`;
  - a hook whose command is not installed is refused, FAILURE, nothing written;
  - a kind outside the three (rule) is refused;
  - a pack with a script, or a hook calling `hscaffold`, propagates its SEPackSource error, and no checkout is left in `.hscaffold/`;
  - the NEXT_STEP line names `hscaffold upgrade`.
- **update:** moves the pin to the new tag after a new scan.
- **remove:** drops the pin and the folder after the confirmation.
- **The command** (`tests/command/test_pack.py`): `hscaffold pack add skill <source> --yes` through Typer's CliRunner on the application of `hscaffold.command.hscaffold`, as the existing command tests do; the `pack` group lists add, update and remove.
- **The upgrade** (`tests/module/lifecycle/upgrade/pack/test_pack.py`): after a pinned skill, hook and server pack, the upgrade of a project with two adapters chosen writes:
  - the skill into each tool's skills folder as a managed file of the manifest;
  - the hook after the guards in the hook surface;
  - the server into each MCP file;

  and it reports the hook lack of a tool with no surface.

A coroutine runs through `asyncio.run`. Follow AGENT.md Tests.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install
  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs
    COMMAND: ClassVar[str] = "pack"
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode
    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
  add and update:
  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);
  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;
  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);
  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;
  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);
  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;
  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;
  - print a DONE line, then NEXT_STEP "Run hscaffold upgrade to render the pack for each AI tool.";
  - always discard the checkout.
  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.
  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.
  ExitCode: hscaffold.core.exception.enums.ExitCode.

hscaffold.command.pack
  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic
    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]           # the bound add
    def register(self, app: typer.Typer) -> None        # the group "pack" with add, update and remove
    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)
    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None
    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None
  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.

hscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)
  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.

Relies on:
- PackSource (T9.41).
- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).
- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).
- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).
- PackKind.HOOK ("hook"), MCP_SERVER ("mcp-server") and SKILL ("skill") (hscaffold.model.extension.registry.source.enums).
- Pack files: skills/&lt;name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.

### <a id="k06"></a>K06: Contract tests: each pack kind rendered on every adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/contract/ai/content/conftest.py`
- `tests/contract/ai/content/helpers.py`
- `tests/contract/ai/content/test_skill.py`
- `tests/contract/ai/content/test_hook.py`
- `tests/contract/ai/content/test_server.py`
- `tests/contract/ai/content/test_refusal.py`

**Done when:** `uv run pytest tests/contract/ai/content -n 2` collects every test, and they fail only because the T9.47 modules or methods of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.

**Brief:**

Write the contract tests REQ-T01-12 names: `tests/contract/ai/` renders each kind on every adapter, from a local Git repository per kind with a signed tag, on Windows, macOS and Linux. Specifications:

- REQ-T01-12, its Tests section and criteria 2, 3, 4, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md);
- REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md);
- the platforms budget (docs/specs/05-non-functional/platforms.md#measure).

In `conftest.py` and `helpers.py`, create the signed local repositories and install the packs with PackSource.preview and install. Reuse, by import, the Git and signing helpers of `tests/extension/registry/source/`, read only. Do not touch the other folders of `tests/contract/ai/`, which other tickets hold.

Parametrise over the adapters `claude`, `codex`, `gemini`, `cursor`, `antigravity` and `opencode`, using the real adapter classes. Cover:

- **test_skill:** the skill is rendered by AdapterFileRender.files and render into each tool's skills folder, for every adapter that has skills.
- **test_hook:** the hook is written after the guards on every surface, and is a reported Lack where the tool lacks the event or a surface (opencode).
- **test_server:** the server is merged into every MCP file of every adapter, the harness's entries kept, with the tool list where the file has one.
- **test_refusal:**
  - a pack carrying a script is refused by PackSource.preview with SEPackSourceLayoutError naming the file;
  - a hook calling `hscaffold` (replacing a guard) is refused by PackContentFile.read with SEPackSourceClashError;
  - a pack naming a vendor word is refused with SEPackSourceNotNeutralError.

No test may depend on the operating system's path separator. A coroutine runs through `asyncio.run`. Use no `unittest.mock`. Follow AGENT.md Tests.

Interface (the tests and the code meet on it): hscaffold.engine.managed.pack.pack
  class PinnedPacks
    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None
    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached
    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]
    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]
    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]
  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.

hscaffold.engine.managed.pack.skill.skill
  class PackSkillRender
    TEMPLATE_PREFIX: ClassVar[str] = "pack-skill"
    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None
    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]
    def text(self, spec: FileSpec) -> Optional[str]
  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f"pack-skill/{pin.name}/{skill.name}"; template_version f"{pin.version}+{pin.hash}" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.

hscaffold.engine.managed.pack.hook.hook
  class PackHookRender
    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}
    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)
    MATCHER_SEPARATOR: ClassVar[str] = "|"
    EVERY_TOOL: ClassVar[str] = "*"
    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None
    def surface(self, adapter: AiToolAdapter) -> Optional[str]
    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str
    def lacks(self, adapter: AiToolAdapter) -> List[Lack]
  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the "hooks" key, after the harness's own entries. NESTED entry: {"matcher": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, "hooks": [{"type": "command", "command": hook.command, &lt;time-out key>: hook.timeout_s * scale}]}. FLAT entry: {"command": hook.command, &lt;time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.

hscaffold.engine.managed.pack.server.server
  class PackServerRender
    TEMPLATE_PREFIX: ClassVar[str] = "pack-server"
    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as ("${", "}") or ("{env:", "}")
    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None
    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]
    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str
  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode("utf-8")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.

hscaffold.engine.managed.render.render.AdapterFileRender (changed)
  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it
  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f"pack-server/{path}") for each PackServerRender.paths path not already listed; each path once
  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file
  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)

Relies on these T9.47 pieces:
- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.
- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.
- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.
- The errors in hscaffold.extension.registry.source.exception.
- These models of hscaffold.model.extension.registry.source:
  - enums.PackKind: SKILL "skill", HOOK "hook", MCP_SERVER "mcp-server".
  - content.content.PackContent.
  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).
  - hook.enums: PackHookEvent and PackHookShape.
  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.
  - server.enums.PackServerShape.
- Pack files: skills/&lt;name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.

Prerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).

### <a id="k07"></a>K07: Models of the skill, hook and MCP-server pack kinds

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K08](#k08), [K09](#k09) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/registry/source/enums.py`
- `src/hscaffold/model/extension/registry/source/hook/__init__.py`
- `src/hscaffold/model/extension/registry/source/hook/enums.py`
- `src/hscaffold/model/extension/registry/source/hook/hook.py`
- `src/hscaffold/model/extension/registry/source/hook/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/hook/exception/pack_hooks_exceptions.py`
- `src/hscaffold/model/extension/registry/source/hook/entry/__init__.py`
- `src/hscaffold/model/extension/registry/source/hook/entry/entry.py`
- `src/hscaffold/model/extension/registry/source/hook/entry/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/hook/entry/exception/pack_hook_entry_exceptions.py`
- `src/hscaffold/model/extension/registry/source/server/__init__.py`
- `src/hscaffold/model/extension/registry/source/server/enums.py`
- `src/hscaffold/model/extension/registry/source/server/server.py`
- `src/hscaffold/model/extension/registry/source/server/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/server/exception/pack_servers_exceptions.py`
- `src/hscaffold/model/extension/registry/source/server/entry/__init__.py`
- `src/hscaffold/model/extension/registry/source/server/entry/entry.py`
- `src/hscaffold/model/extension/registry/source/server/entry/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/server/entry/exception/pack_server_entry_exceptions.py`
- `src/hscaffold/model/extension/registry/source/content/__init__.py`
- `src/hscaffold/model/extension/registry/source/content/content.py`
- `src/hscaffold/model/extension/registry/source/content/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/content/exception/pack_content_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/registry/source -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/model/extension/registry/source` and `uv run mypy src` report no error in the files of this task.

**Brief:**

Implement the models of the interface so that the tests of K01 pass. This adds `skill`, `hook` and `mcp-server` to PackKind (REQ-T01-12 criterion 1, docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md; E-F3-04, docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). It also adds the tool-neutral data of a hook pack (`hooks.yaml`) and an MCP server pack (`servers.yaml`) (REQ-T01-12 criteria 3 and 4; D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), and PackContent, which groups what one pack holds.

Follow AGENT.md, Pydantic models and Exceptions:

- every field has a description and its own `validate_<field>` (mode="before") raising its own exception;
- `None` becomes the default; `bool` is refused for a number; strings are stripped and an empty one refused;
- cross-field rules go in `@model_validator(mode="after")`;
- `extra="forbid"` and `frozen=True`;
- each exception package's `__init__.py` re-exports a sorted `__all__`;
- the enums are `@unique` and sorted by name, with their members under `Attributes:`;
- Google docstrings in British English; no `@classmethod`; no logging; imports only of `hscaffold.model` and `hscaffold.core.exception`.

Keep PackKind's existing members and docstring style, and add the three. If adding them makes mypy or a test fail on a `match` over PackKind outside your files (`src/hscaffold/module/lifecycle/workflow/difference/difference.py`, `src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py`), report it in `blocked_by` rather than editing those files.

Interface (the tests and the code meet on it): Models (Pydantic, extra="forbid", frozen=True). Every field has Field(description=...) and a validate_&lt;field> before-validator that raises its own exception. Data keys are kebab-case through aliases, with populate_by_name=True. The models import only hscaffold.model and hscaffold.core.exception, and never log.

hscaffold.model.extension.registry.source.enums
  @unique class PackKind(StrEnum): AGENT = "agent"; CATALOGUE = "catalogue"; HOOK = "hook"; LANGUAGE = "language"; MCP_SERVER = "mcp-server"; RULE = "rule"; SKILL = "skill"; WORKFLOW = "workflow"

hscaffold.model.extension.registry.source.hook.enums
  @unique class PackHookEvent(StrEnum): AFTER_EDIT = "after-edit"; AGENT_END = "agent-end"; BEFORE_TOOL = "before-tool"; SESSION_START = "session-start"
  @unique class PackHookShape(StrEnum): FLAT = "flat"; NESTED = "nested"

hscaffold.model.extension.registry.source.hook.entry.entry
  class PackHookEntry(BaseModel)
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    TIMEOUT_S_MIN: ClassVar[int] = 1
    TIMEOUT_S_MAX: ClassVar[int] = 600
    name: str                       # stripped, matches NAME_PATTERN
    event: PackHookEvent
    matcher: List[AgentTool] = []   # hscaffold.model.extension.adapter.ai.run.enums.AgentTool; empty means every tool; no duplicate
    command: str                    # stripped, non-empty, one line
    timeout_s: int                  # alias "timeout-s"; a bool is refused; in [TIMEOUT_S_MIN, TIMEOUT_S_MAX]
    @property def executable(self) -> str   # the first word of command, split as a POSIX shell would (shlex.split)
hscaffold.model.extension.registry.source.hook.entry.exception (re-exports a sorted __all__ of pack_hook_entry_exceptions.py)
  class SEInvalidPackHookEntryException(SEInvalidModelException)
  class SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidName(SEInvalidPackHookEntryException)
  class SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException)

hscaffold.model.extension.registry.source.hook.hook
  class PackHooks(BaseModel)          # the file hooks.yaml of a hook pack: {hooks: [{name, event, matcher, command, timeout-s}]}
    FILE_NAME: ClassVar[str] = "hooks.yaml"
    hooks: List[PackHookEntry]        # at least one (SEPackHooksInvalidHooks); names unique (model validator, SEPackHooksDuplicateName)
    def find(self, name: str) -> Optional[PackHookEntry]
hscaffold.model.extension.registry.source.hook.exception (re-exports pack_hooks_exceptions.py)
  class SEInvalidPackHooksException(SEInvalidModelException)
  class SEPackHooksDuplicateName(SEInvalidPackHooksException)
  class SEPackHooksInvalidHooks(SEInvalidPackHooksException)

hscaffold.model.extension.registry.source.server.enums
  @unique class PackServerShape(StrEnum): COMBINED = "combined"; STANDARD = "standard"

hscaffold.model.extension.registry.source.server.entry.entry
  class PackServerEntry(BaseModel)
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
    ENV_PATTERN: ClassVar[str] = r"^[A-Za-z_][A-Za-z0-9_]*$"
    SCHEMES: ClassVar[Tuple[str, ...]] = ("https", "http")
    name: str
    command: Optional[str] = None     # stripped, non-empty when given
    args: List[str] = []
    url: Optional[str] = None         # scheme in SCHEMES, a host, no user name or password
    env: List[str] = []               # names only, each matches ENV_PATTERN, unique; never values
    tools: List[str] = []             # stripped, non-empty, unique
    model validator (after): exactly one of command and url (SEPackServerEntryNoTarget); args only with command (SEPackServerEntryInvalidArgs)
    @property def remote(self) -> bool   # True when url is given
hscaffold.model.extension.registry.source.server.entry.exception (re-exports pack_server_entry_exceptions.py)
  class SEInvalidPackServerEntryException(SEInvalidModelException)
  class SEPackServerEntryInvalidArgs(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidCommand(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidEnv(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidName(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidTools(SEInvalidPackServerEntryException)
  class SEPackServerEntryInvalidUrl(SEInvalidPackServerEntryException)
  class SEPackServerEntryNoTarget(SEInvalidPackServerEntryException)

hscaffold.model.extension.registry.source.server.server
  class PackServers(BaseModel)        # the file servers.yaml of an MCP server pack: {servers: [{name, command, args, url, env, tools}]}
    FILE_NAME: ClassVar[str] = "servers.yaml"
    servers: List[PackServerEntry]    # at least one (SEPackServersInvalidServers); names unique (SEPackServersDuplicateName)
    def find(self, name: str) -> Optional[PackServerEntry]
hscaffold.model.extension.registry.source.server.exception (re-exports pack_servers_exceptions.py)
  class SEInvalidPackServersException(SEInvalidModelException)
  class SEPackServersDuplicateName(SEInvalidPackServersException)
  class SEPackServersInvalidServers(SEInvalidPackServersException)

hscaffold.model.extension.registry.source.content.content
  class PackContent(BaseModel)
    pin: PackPin                          # hscaffold.model.extension.registry.source.pin.pin.PackPin; its kind is SKILL, HOOK or MCP_SERVER (SEPackContentInvalidPin)
    skills: List[SkillDefinition] = []    # hscaffold.model.core.skill.definition.definition.SkillDefinition
    hooks: List[PackHookEntry] = []
    servers: List[PackServerEntry] = []
    model validator (after): only the list of the pin's kind holds items, and that list holds at least one (SEPackContentMixedKinds)
hscaffold.model.extension.registry.source.content.exception (re-exports pack_content_exceptions.py)
  class SEInvalidPackContentException(SEInvalidModelException)
  class SEPackContentInvalidHooks(SEInvalidPackContentException)
  class SEPackContentInvalidPin(SEInvalidPackContentException)
  class SEPackContentInvalidServers(SEInvalidPackContentException)
  class SEPackContentInvalidSkills(SEInvalidPackContentException)
  class SEPackContentMixedKinds(SEInvalidPackContentException)

SEInvalidModelException is in hscaffold.core.exception (core/exception/base_exceptions.py).

### <a id="k08"></a>K08: Pack layout check and the new pack source errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K07](#k07) | [K09](#k09), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/source/exception/__init__.py`
- `src/hscaffold/extension/registry/source/exception/pack_source_errors.py`
- `src/hscaffold/extension/registry/source/layout/__init__.py`
- `src/hscaffold/extension/registry/source/layout/layout.py`
- `src/hscaffold/extension/registry/source/source.py`
- `tests/extension/registry/source/exception/test_pack_source_errors.py`

**Done when:** `uv run pytest tests/extension/registry/source/layout -n 2` passes, the existing `uv run pytest tests/extension/registry -n 2` still passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/extension/registry` and `uv run mypy src` report no error in this task's files.

**Brief:**

Implement the part of the interface that this task's files hold, so that the tests of `tests/extension/registry/source/layout/` (K02) pass:

- the three errors SEPackSourceClashError, SEPackSourceContentError and SEPackSourceLayoutError, appended to `pack_source_errors.py` after their base, sorted, and re-exported in the sorted `__all__` of `exception/__init__.py`;
- PackLayout;
- in PackSource, a `layout` attribute, and in `_fetch` the layout and neutral checks for the three new kinds, before the preview is described.

The three kinds are data: a script, a binary or a file outside the layout of its kind is refused and named, and no code of a pack is imported or run (REQ-T01-12 criterion 6, docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md; REQ-T01-07, docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). A pack naming a provider, a tool or a model is refused as a workflow pack is (REQ-T01-12 criterion 8; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).

The layout is a set of ClassVar constants of PackLayout. `conf/README.md` is held by another ticket, so `app.yaml` is not changed (recorded assumption).

Follow AGENT.md:

- log at ERROR before each raise, with lazy arguments, and never a file's content;
- messages are one sentence per line, the first ending with `# noqa: E501`;
- Google docstrings with `Raises:`;
- the PackSource preview still removes its checkout on any SEException.

The classes of the other half of the interface (PackSkillFile, PackHookFile, PackServerFile, PackClash, PackContentFile) are K09's: do not create them.

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):
  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's
  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field
  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file

hscaffold.extension.registry.source.layout.layout
  class PackLayout
    COMMON: ClassVar[Tuple[str, ...]] = ("hscaffold-pack.yaml", "README.md", "LICENSE", "LICENCE")
    SKILL_FOLDER: ClassVar[str] = "skills"
    SKILL_FILE: ClassVar[str] = "SKILL.md"
    MARKDOWN_SUFFIX: ClassVar[str] = ".md"
    SCRIPT_MARK: ClassVar[bytes] = b"#!"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /
    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None
  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/&lt;skill>/SKILL.md and any skills/&lt;skill>/&lt;path>.md below it (Markdown only), and each skills/&lt;skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.

hscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)
  new attribute layout: PackLayout, built in __init__
  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.

hscaffold.extension.registry.source.skill.skill
  class PackSkillFile
    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile
    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/&lt;name>/ folders
    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/&lt;name>/SKILL.md parsed with SkillPackFile.parse(name, text)
  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.

hscaffold.extension.registry.source.hook.hook
  class PackHookFile
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field

hscaffold.extension.registry.source.server.server
  class PackServerFile
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules

hscaffold.extension.registry.source.clash.clash
  class PackClash
    RESERVED_PREFIX: ClassVar[str] = "hscaffold"
    ENGINE_EXECUTABLE: ClassVar[str] = "hscaffold"
    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None
    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)
    def check_skills(self, skills: Sequence[SkillDefinition]) -> None
    def check_hooks(self, hooks: PackHooks) -> None
    def check_servers(self, servers: PackServers) -> None
  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.

hscaffold.extension.registry.source.content.content
  class PackContentFile
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None
    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent
  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.

Models used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = "hook", MCP_SERVER = "mcp-server", SKILL = "skill"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).

### <a id="k09"></a>K09: Readers of skill, hook and server packs, the clash check and the content reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K02](#k02), [K07](#k07), [K08](#k08) | [K10](#k10), [K11](#k11), [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/source/skill/__init__.py`
- `src/hscaffold/extension/registry/source/skill/skill.py`
- `src/hscaffold/extension/registry/source/hook/__init__.py`
- `src/hscaffold/extension/registry/source/hook/hook.py`
- `src/hscaffold/extension/registry/source/server/__init__.py`
- `src/hscaffold/extension/registry/source/server/server.py`
- `src/hscaffold/extension/registry/source/clash/__init__.py`
- `src/hscaffold/extension/registry/source/clash/clash.py`
- `src/hscaffold/extension/registry/source/content/__init__.py`
- `src/hscaffold/extension/registry/source/content/content.py`
- `src/hscaffold/extension/registry/source/content/document/__init__.py`
- `src/hscaffold/extension/registry/source/content/document/document.py`

**Done when:** `uv run pytest tests/extension/registry/source -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/extension/registry` and `uv run mypy src` report no error in this task's files.

**Brief:**

Implement PackSkillFile, PackHookFile, PackServerFile, PackClash and PackContentFile of the interface, so that the tests of `tests/extension/registry/source/{skill,hook,server,clash,content}/` (K02) pass. Specifications:

- **Skills:** a skill is a folder in the Agent Skills layout (`SKILL.md` with `name` and `description`, Markdown only). Parse it with SkillPackFile.parse of `hscaffold.core.skill.pack.pack` (REQ-T01-12 criterion 2, docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md).
- **Hooks and servers:** read from `hooks.yaml` and `servers.yaml` (criteria 3 and 4) with `yaml.safe_load`, as PackManifestFile.load does, and turn a ValidationError or model exception into SEPackSourceContentError naming the file and the field.
- **Clashes:** a hook that would replace, disable or run before one of the harness's guards, or a skill, hook or server named like one of the harness's, is refused and names the clash (criterion 7; BR-F5-12, docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).
- **Neutral and data only:** PackContentFile chains the layout check (PackLayout of K08), the neutral check (PackManifestFile.ensure_neutral; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), the reader and the clash check, and runs no code of a pack (criterion 6; D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).

Follow AGENT.md:

- one class per file;
- each class takes its logger last and stores it itself;
- every function of several statements logs, and logs at ERROR before each raise;
- never log a file's content or an env value;
- open files with `encoding="utf-8"`;
- Google docstrings with Args, Returns and Raises;
- no module-level code;
- `src/` never passes a logger when it creates a class.

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):
  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's
  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field
  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file

hscaffold.extension.registry.source.layout.layout
  class PackLayout
    COMMON: ClassVar[Tuple[str, ...]] = ("hscaffold-pack.yaml", "README.md", "LICENSE", "LICENCE")
    SKILL_FOLDER: ClassVar[str] = "skills"
    SKILL_FILE: ClassVar[str] = "SKILL.md"
    MARKDOWN_SUFFIX: ClassVar[str] = ".md"
    SCRIPT_MARK: ClassVar[bytes] = b"#!"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /
    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None
  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/&lt;skill>/SKILL.md and any skills/&lt;skill>/&lt;path>.md below it (Markdown only), and each skills/&lt;skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.

hscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)
  new attribute layout: PackLayout, built in __init__
  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.

hscaffold.extension.registry.source.skill.skill
  class PackSkillFile
    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile
    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/&lt;name>/ folders
    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/&lt;name>/SKILL.md parsed with SkillPackFile.parse(name, text)
  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.

hscaffold.extension.registry.source.hook.hook
  class PackHookFile
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field

hscaffold.extension.registry.source.server.server
  class PackServerFile
    def __init__(self, logger: Optional[Logger] = None) -> None
    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules

hscaffold.extension.registry.source.clash.clash
  class PackClash
    RESERVED_PREFIX: ClassVar[str] = "hscaffold"
    ENGINE_EXECUTABLE: ClassVar[str] = "hscaffold"
    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None
    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)
    def check_skills(self, skills: Sequence[SkillDefinition]) -> None
    def check_hooks(self, hooks: PackHooks) -> None
    def check_servers(self, servers: PackServers) -> None
  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.

hscaffold.extension.registry.source.content.content
  class PackContentFile
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None
    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent
  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.

Models used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = "hook", MCP_SERVER = "mcp-server", SKILL = "skill"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).

### <a id="k10"></a>K10: Engine renders of pinned skill, hook and MCP-server packs, and AdapterFileRender

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K03](#k03), [K06](#k06), [K09](#k09) | [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/pack/__init__.py`
- `src/hscaffold/engine/managed/pack/pack.py`
- `src/hscaffold/engine/managed/pack/skill/__init__.py`
- `src/hscaffold/engine/managed/pack/skill/skill.py`
- `src/hscaffold/engine/managed/pack/hook/__init__.py`
- `src/hscaffold/engine/managed/pack/hook/hook.py`
- `src/hscaffold/engine/managed/pack/server/__init__.py`
- `src/hscaffold/engine/managed/pack/server/server.py`
- `src/hscaffold/engine/managed/render/render.py`

**Done when:** `uv run pytest tests/engine/managed -n 2` and `uv run pytest tests/contract/ai/content -n 2` pass, the existing `uv run pytest tests/module/lifecycle/upgrade tests/module/setup -n 2` still pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/engine/managed` and `uv run mypy src` report no error in this task's files.

**Brief:**

Implement PinnedPacks, PackSkillRender, PackHookRender and PackServerRender, and extend AdapterFileRender with `packs`, `files()` and `lacks()`, as the interface pins them. The tests of `tests/engine/managed/pack/`, `tests/engine/managed/render/pack/` (K03) and `tests/contract/ai/content/` (K06) must pass. Specifications:

- REQ-T01-12 criteria 2 to 4: each chosen adapter writes the pack into its tool's files (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md).
- The skills folder (REQ-T13-09, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).
- A missing hook event is a reported lack (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).
- MCP files are merged key by key (REQ-T07-11, docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md).
- MCP servers are checked before they are written (REQ-T13-14, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md).
- The adapter design: docs/technical/interfaces/ai-tool.md#command-skills (read only, held by another ticket).

**Do not change any adapter file**: `extension/adapter/ai/tool.py`, `hook.py`, `claude/`, `codex/` and `gemini/` stay as develop has them. Render only through what the adapters expose: `target_path`, `key_managed_paths`, `hook_mapping().hook_event`, `TOOL_NAMES`, `CAPABILITIES`, `scope(...)` and `finish_file`.

Fill the two SURFACES tables from the repository, and invent no fact (TKT-8):

- **PackHookRender.SURFACES:** take each tool's hook file path and its shape from the hook templates of `src/hscaffold/conf/templates/adapter/ai/*/` and the template entries of `src/hscaffold/conf/app.yaml`. Antigravity, Claude and Gemini are nested; the Codex `hooks.json` is flat. Take the time-out key and its unit only where docs/technical/interfaces/ai-tool.md or a template of the repository states them. Otherwise leave the key None, so the hook is a reported lack, and record it as an assumption in your report.
- **PackServerRender.SURFACES:** cover every path of `key-managed-files` that has a servers key. Take the environment reference form from the `environment-reference` pattern of `mcp-check` (`${NAME}`, and `{env:NAME}` for opencode.json). `opencode.json` is COMBINED, as its template shows.

All of these are ClassVar constants, since this task changes neither `conf/README.md` nor `app.yaml`.

Keep AdapterFileRender's existing behaviour for every non-pack file. Its `__init__` keeps the logger as the last argument. Follow AGENT.md:

- one class per file, and logs at each level that applies;
- never log a file's content or an env value;
- Google docstrings with Raises;
- `match` on the enums;
- similar logic written once.

Interface (the tests and the code meet on it): hscaffold.engine.managed.pack.pack
  class PinnedPacks
    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None
    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached
    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]
    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]
    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]
  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.

hscaffold.engine.managed.pack.skill.skill
  class PackSkillRender
    TEMPLATE_PREFIX: ClassVar[str] = "pack-skill"
    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None
    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]
    def text(self, spec: FileSpec) -> Optional[str]
  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f"pack-skill/{pin.name}/{skill.name}"; template_version f"{pin.version}+{pin.hash}" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.

hscaffold.engine.managed.pack.hook.hook
  class PackHookRender
    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}
    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)
    MATCHER_SEPARATOR: ClassVar[str] = "|"
    EVERY_TOOL: ClassVar[str] = "*"
    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None
    def surface(self, adapter: AiToolAdapter) -> Optional[str]
    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str
    def lacks(self, adapter: AiToolAdapter) -> List[Lack]
  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the "hooks" key, after the harness's own entries. NESTED entry: {"matcher": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, "hooks": [{"type": "command", "command": hook.command, &lt;time-out key>: hook.timeout_s * scale}]}. FLAT entry: {"command": hook.command, &lt;time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.

hscaffold.engine.managed.pack.server.server
  class PackServerRender
    TEMPLATE_PREFIX: ClassVar[str] = "pack-server"
    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as ("${", "}") or ("{env:", "}")
    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None
    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]
    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str
  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode("utf-8")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.

hscaffold.engine.managed.render.render.AdapterFileRender (changed)
  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it
  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f"pack-server/{path}") for each PackServerRender.paths path not already listed; each path once
  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file
  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)

Relies on these T9.47 pieces:
- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.
- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.
- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.
- The errors in hscaffold.extension.registry.source.exception.
- These models of hscaffold.model.extension.registry.source:
  - enums.PackKind: SKILL "skill", HOOK "hook", MCP_SERVER "mcp-server".
  - content.content.PackContent.
  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).
  - hook.enums: PackHookEvent and PackHookShape.
  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.
  - server.enums.PackServerShape.
- Pack files: skills/&lt;name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.

Prerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).

### <a id="k11"></a>K11: The pack scan shown and asked about in the preview

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K04](#k04), [K09](#k09) | [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/generation/scan/pack/__init__.py`
- `src/hscaffold/engine/managed/generation/scan/pack/pack.py`

**Done when:** `uv run pytest tests/engine/managed/generation/scan -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/engine/managed/generation/scan/pack` and `uv run mypy src` report no error in this task's files.

**Brief:**

Implement PackScan as the interface pins it, so that `tests/engine/managed/generation/scan/pack/` (K04) passes. Every skill, hook and server of a pack is scanned for the commands it runs, the network it reaches and the secrets it holds. The findings are shown in the preview and asked about, and nothing is written until the person confirms. Specifications:

- REQ-T01-12 criterion 5 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);
- REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md);
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md);
- the security budget (docs/specs/05-non-functional/security.md#measure: no secret in output, logs or files).

Reuse SafetyScan (`scan`, `display` and its question model) and McpServerCheck (`check`, `display`) of `src/hscaffold/engine/managed/generation/scan/` as they are: do not change `scan.py` or `mcp/`. Ask through the console's prompts as SafetyScan.review does. With no terminal, `review` returns False and nothing is written: the conservative option, recorded in TICKET.md. Follow AGENT.md logging, docstrings, file shape and messages, and never log or print an env value or a secret.

Interface (the tests and the code meet on it): hscaffold.engine.managed.generation.scan.pack.pack
  class PackScan
    HOOK_FILE: ClassVar[str] = "hooks.yaml"
    SERVER_FILE: ClassVar[str] = "servers.yaml"
    QUESTION: ClassVar[str]          # the question asked about each finding
    def __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None) -> None
    def findings(self, content: PackContent) -> List[SafetyScanFinding]
    def server_findings(self, content: PackContent) -> List[McpFinding]
    def review(self, content: PackContent) -> bool
  findings: SafetyScan.scan(path, text) over each skill's SKILL.md text (path f"skills/{skill.name}/SKILL.md") and each hook's command (path f"hooks.yaml#{hook.name}"), against the scan-patterns catalogue: the commands it runs, the network it reaches, the secrets it holds.
  server_findings: McpServerCheck.check on each server as an McpServer(name=server.name, path="servers.yaml", command, args, env={NAME: "${NAME}"}, url, enabled_tools=server.tools). A literal credential raises SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception), as McpServerCheck does.
  review: shows every finding (a scan finding as the SafetyScanQuestion SafetyScan.display prints, a server through McpServerCheck.display) and asks once per finding through the console. Returns True when there is no finding or each one is accepted. Returns False when one is declined, or when there is no terminal to ask (nothing is then written). No secret or env value is ever logged or shown.

Types: TerminalConsole (hscaffold.core.terminal.output.console.console); SafetyScan (hscaffold.engine.managed.generation.scan.scan); SafetyScanFinding (hscaffold.model.engine.managed.safety.scan.finding.finding); McpServerCheck (hscaffold.engine.managed.generation.scan.mcp.mcp); McpFinding (hscaffold.model.engine.managed.safety.mcp.finding.finding); McpServer (hscaffold.model.engine.managed.safety.mcp.server.server). PackContent (hscaffold.model.extension.registry.source.content.content) has pin: PackPin, skills: List[SkillDefinition], hooks: List[PackHookEntry] (name, event, matcher, command, timeout_s) and servers: List[PackServerEntry] (name, command, args, url, env names, tools).

### <a id="k12"></a>K12: PackInstall: add, update and remove a skill, hook or MCP-server pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K09](#k09), [K11](#k11) | [K13](#k13), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/pack/__init__.py`
- `src/hscaffold/module/lifecycle/pack/install/__init__.py`
- `src/hscaffold/module/lifecycle/pack/install/install.py`

**Done when:** `uv run pytest tests/module/lifecycle/pack -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/lifecycle/pack` and `uv run mypy src` report no error in this task's files.

**Brief:**

Implement PackInstall of the interface, so that `tests/module/lifecycle/pack/` (K05) passes. It installs a skill, hook or MCP-server pack through the mechanism of REQ-T01-07: preview, scan, confirmation, then pin in the lock and place in the store. Specifications:

- REQ-T01-12 criteria 1, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md);
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md);
- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md);
- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).

Model it on `src/hscaffold/module/rule/pack/install/install.py` (RulePackInstall), read only: its preview display, its confirmation, the typed name of an unsigned pack, and the checkout discarded in a `finally`. Build the LifecycleFlow base as that flow and Doctor do. Rendering is left to `hscaffold upgrade`, as for rule packs.

- A hook whose command is not installed on the machine is refused (`shutil.which`).
- With `assume_yes`, the write is confirmed but a finding never is: the most conservative option, recorded in TICKET.md.

Do not change `harness.yaml`'s `packs` model: `model/core/config/README.md` is outside this ticket's files, so the pins are recorded in the lock only (recorded assumption, follow-up).

Follow AGENT.md:

- async methods after sync ones;
- logs at each level that applies;
- Google docstrings with Returns and Raises;
- `match` on PackKind;
- the messages skill's sentence rules.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install
  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs
    COMMAND: ClassVar[str] = "pack"
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode
    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
  add and update:
  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);
  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;
  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);
  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;
  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);
  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;
  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;
  - print a DONE line, then NEXT_STEP "Run hscaffold upgrade to render the pack for each AI tool.";
  - always discard the checkout.
  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.
  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.
  ExitCode: hscaffold.core.exception.enums.ExitCode.

hscaffold.command.pack
  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic
    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]           # the bound add
    def register(self, app: typer.Typer) -> None        # the group "pack" with add, update and remove
    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)
    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None
    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None
  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.

hscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)
  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.

Relies on:
- PackSource (T9.41).
- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).
- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).
- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).
- PackKind.HOOK ("hook"), MCP_SERVER ("mcp-server") and SKILL ("skill") (hscaffold.model.extension.registry.source.enums).
- Pack files: skills/&lt;name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.

### <a id="k14"></a>K14: The upgrade renders the pinned packs and reports their hook lacks

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K05](#k05), [K10](#k10) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/upgrade/render/render.py`
- `src/hscaffold/module/lifecycle/upgrade/upgrade.py`

**Done when:** `uv run pytest tests/module/lifecycle/upgrade -n 2` passes, including `tests/module/lifecycle/upgrade/pack/`, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/lifecycle/upgrade` and `uv run mypy src` report no error in this task's files.

**Brief:**

Make `hscaffold upgrade` render the pinned skill, hook and MCP-server packs into every chosen adapter, so that `tests/module/lifecycle/upgrade/pack/` (K05) passes and the existing upgrade tests still pass.

- Where the upgrade builds each adapter's file list with `adapter.files(config, scope)`, use `AdapterFileRender.files(adapter, config, scope)` of the render the upgrade already holds (`module/lifecycle/upgrade/render/render.py` builds `AdapterFileRender(scope_root)`).
- Report `AdapterFileRender.lacks(adapter)` once per adapter, the way the upgrade reports an adapter's other lacks.
- The written files go through Generation as before, so the existing SafetyScan and McpServerCheck scan the skills, hooks and servers before they are written.

Specifications:

- REQ-T01-12 criteria 2 to 5 and its measure (no skill, hook or server written for one tool only when several are chosen) (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).

Do not change `module/setup/`: its README is outside this ticket's files, so `init` gets pack skills through a later upgrade (recorded assumption). Public signatures stay unchanged. Follow AGENT.md.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install
  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs
    COMMAND: ClassVar[str] = "pack"
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode
    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
  add and update:
  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);
  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;
  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);
  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;
  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);
  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;
  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;
  - print a DONE line, then NEXT_STEP "Run hscaffold upgrade to render the pack for each AI tool.";
  - always discard the checkout.
  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.
  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.
  ExitCode: hscaffold.core.exception.enums.ExitCode.

hscaffold.command.pack
  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic
    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]           # the bound add
    def register(self, app: typer.Typer) -> None        # the group "pack" with add, update and remove
    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)
    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None
    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None
  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.

hscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)
  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.

Relies on:
- PackSource (T9.41).
- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).
- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).
- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).
- PackKind.HOOK ("hook"), MCP_SERVER ("mcp-server") and SKILL ("skill") (hscaffold.model.extension.registry.source.enums).
- Pack files: skills/&lt;name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.

### <a id="k13"></a>K13: The hscaffold pack command

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K05](#k05), [K12](#k12) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/pack.py`
- `src/hscaffold/command/hscaffold.py`

**Done when:** `uv run pytest tests/command/test_pack.py -n 2` passes, the existing `uv run pytest tests/command -n 2` still passes, `uv run pytest tests/convention -n 2` passes (command-logic, command-line-library), and `uv run ruff check src/hscaffold/command` and `uv run mypy src` report no error in this task's files.

**Brief:**

Implement PackCommand of the interface, `hscaffold pack add|update|remove <kind>`, and register it in `src/hscaffold/command/hscaffold.py` beside WorkflowCommand, so that `tests/command/test_pack.py` (K05) passes. This is the `pack add` of REQ-T01-12 criterion 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) and UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).

Model it on `src/hscaffold/command/rule/pack.py` (RulePackCommand), read only. A command class holds no logic (no branch, loop, `try`, `with` or comprehension) and only calls PackInstall. Typer is imported only in `command/`. Nothing reads `sys.argv`. Follow AGENT.md, Reversed and Typing: `Annotated` arguments, every signature annotated, Google docstrings.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install
  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs
    COMMAND: ClassVar[str] = "pack"
    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)
    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None
    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode
    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode
  add and update:
  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);
  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;
  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);
  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;
  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);
  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;
  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;
  - print a DONE line, then NEXT_STEP "Run hscaffold upgrade to render the pack for each AI tool.";
  - always discard the checkout.
  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.
  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.
  ExitCode: hscaffold.core.exception.enums.ExitCode.

hscaffold.command.pack
  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic
    NAME: ClassVar[str] = "pack"
    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]
    def __init__(self, logger: Optional[Logger] = None) -> None
    def callback(self) -> Callable[..., None]           # the bound add
    def register(self, app: typer.Typer) -> None        # the group "pack" with add, update and remove
    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)
    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None
    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None
  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.

hscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)
  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.

Relies on:
- PackSource (T9.41).
- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).
- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).
- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).
- PackKind.HOOK ("hook"), MCP_SERVER ("mcp-server") and SKILL ("skill") (hscaffold.model.extension.registry.source.enums).
- Pack files: skills/&lt;name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.

### <a id="k15"></a>K15: READMEs of the registry, the managed engine and the lifecycle module

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/README.md`
- `src/hscaffold/engine/managed/README.md`
- `src/hscaffold/module/lifecycle/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/registry`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` print nothing.

**Brief:**

Update the READMEs of the three non-container folders whose code this ticket changes (TKT-29), in the shape the `readme` skill gives (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Do not draw any graph or touch any `.graphify/` folder: graphs are drawn when the phase ends.

- `src/hscaffold/extension/registry/README.md`: the three new data kinds `skill`, `hook` and `mcp-server`, their pack layout (`skills/<name>/SKILL.md`, `hooks.yaml`, `servers.yaml`), and the refusals: PackLayout for a script, a binary or a file outside the layout, the neutral check, and PackClash for a guard clash. Then PackContentFile, and the flow from preview to PackContent.
- `src/hscaffold/engine/managed/README.md`:
  - PinnedPacks and the three renders: a skill into the skills folder of each tool, a hook after the guards or a reported lack, a server merged key by key into each MCP file;
  - AdapterFileRender.files and lacks;
  - PackScan in `generation/scan/pack/`.
- `src/hscaffold/module/lifecycle/README.md`: PackInstall (`hscaffold pack add|update|remove <kind>`), its preview, the questions about the scan findings, nothing written before the confirmation, and the upgrade that renders the pinned packs.

Specifications to cite by ID and relative link:

- REQ-T01-12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);
- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md);
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md);
- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);
- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).

Write in plain British English, with no em dash. Do not change the container READMEs (`src/hscaffold/README.md`, `engine/`, `extension/`, `module/`, `model/`, `command/`) nor `docs/technical/`: if a container's text must change, report it in `blocked_by`.

### <a id="k16"></a>K16: Document hscaffold pack in the user manual

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f03-harness-lifecycle.md`

**Done when:** `uv run pytest tests/layout/documentation/manual -n 2` passes, and the section links UC-F3-09.

**Brief:**

Document the new `hscaffold pack` group in the user manual, so that `tests/layout/documentation/manual/help/test_coverage.py` passes. In docs/manual/f03-harness-lifecycle.md, under "## Manage the workflow packs", after the `hscaffold workflow` part, add the packs of skills, hooks and MCP servers: `hscaffold pack add <KIND> <SOURCE>`, `hscaffold pack update <KIND> <NAME>` and `hscaffold pack remove <KIND> <NAME>`, each with every option its help lists (`--version`, `--yes`, `--help`), written in the page's own shape (a console block of the command, then the "In a terminal" note). Say that each writes only after its preview, scan and the person's confirmation unless `--yes` is given. Read the options from `src/hscaffold/command/pack.py` (K13) and quote no output the command does not print: run it on the page's sample project to copy its real output. Specifications: REQ-T01-12 criterion 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the skill, hook and MCP-server pack models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/registry/source/test_enums.py",
      "tests/model/extension/registry/source/hook/test_enums.py",
      "tests/model/extension/registry/source/hook/test_hook.py",
      "tests/model/extension/registry/source/hook/entry/test_entry.py",
      "tests/model/extension/registry/source/server/test_enums.py",
      "tests/model/extension/registry/source/server/test_server.py",
      "tests/model/extension/registry/source/server/entry/test_entry.py",
      "tests/model/extension/registry/source/content/test_content.py"
    ],
    "brief": "Write the tests, before the code, of the Pydantic models of the three new data pack kinds, as the interface below pins them. Specifications: REQ-T01-12 criteria 1, 3, 4 and 6 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md: the lock's kind holds skill, hook and mcp-server), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\n- `tests/model/extension/registry/source/test_enums.py`: update the existing `TestEnums`, or create it, so that PackKind holds the eight members in sorted order with `@unique` and kebab-case values (`mcp-server`).\n- `hook/test_enums.py` and `server/test_enums.py`: one `TestEnums` class each, for PackHookEvent and PackHookShape, and for PackServerShape.\n- For each model (PackHookEntry, PackHooks, PackServerEntry, PackServers, PackContent): one `Test<Model>` class with the six tests AGENT.md requires: `test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys` and `test_round_trip`. Add tests for:\n  - the cross-field rules: exactly one of command and url, args only with command, unique names, and at least one item;\n  - PackContent's check that only the pin's kind has items;\n  - the kebab-case alias `timeout-s` read from a dict;\n  - `bool` refused as a time-out;\n  - env values refused unless they are names;\n  - `PackHookEntry.executable`;\n  - `PackHooks.find` and `PackServers.find`.\n- Assert the specific exception every time (`pytest.raises(SEPackHookEntryInvalidTimeout)`) and use `pytest.mark.parametrize` for cases of one behaviour.\n- Build PackPin values with valid fields, as the existing tests of `tests/model/extension/registry/source/pin/` do (read them, do not change them), and SkillDefinition values with name, description and body.\n- Follow AGENT.md Tests: one `Test<Subject>` class per file, no `__init__.py`, and tests named as sentences.\n\nInterface (the tests and the code meet on it): Models (Pydantic, extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> before-validator that raises its own exception. Data keys are kebab-case through aliases, with populate_by_name=True. The models import only hscaffold.model and hscaffold.core.exception, and never log.\n\nhscaffold.model.extension.registry.source.enums\n  @unique class PackKind(StrEnum): AGENT = \"agent\"; CATALOGUE = \"catalogue\"; HOOK = \"hook\"; LANGUAGE = \"language\"; MCP_SERVER = \"mcp-server\"; RULE = \"rule\"; SKILL = \"skill\"; WORKFLOW = \"workflow\"\n\nhscaffold.model.extension.registry.source.hook.enums\n  @unique class PackHookEvent(StrEnum): AFTER_EDIT = \"after-edit\"; AGENT_END = \"agent-end\"; BEFORE_TOOL = \"before-tool\"; SESSION_START = \"session-start\"\n  @unique class PackHookShape(StrEnum): FLAT = \"flat\"; NESTED = \"nested\"\n\nhscaffold.model.extension.registry.source.hook.entry.entry\n  class PackHookEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    TIMEOUT_S_MAX: ClassVar[int] = 600\n    name: str                       # stripped, matches NAME_PATTERN\n    event: PackHookEvent\n    matcher: List[AgentTool] = []   # hscaffold.model.extension.adapter.ai.run.enums.AgentTool; empty means every tool; no duplicate\n    command: str                    # stripped, non-empty, one line\n    timeout_s: int                  # alias \"timeout-s\"; a bool is refused; in [TIMEOUT_S_MIN, TIMEOUT_S_MAX]\n    @property def executable(self) -> str   # the first word of command, split as a POSIX shell would (shlex.split)\nhscaffold.model.extension.registry.source.hook.entry.exception (re-exports a sorted __all__ of pack_hook_entry_exceptions.py)\n  class SEInvalidPackHookEntryException(SEInvalidModelException)\n  class SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidName(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException)\n\nhscaffold.model.extension.registry.source.hook.hook\n  class PackHooks(BaseModel)          # the file hooks.yaml of a hook pack: {hooks: [{name, event, matcher, command, timeout-s}]}\n    FILE_NAME: ClassVar[str] = \"hooks.yaml\"\n    hooks: List[PackHookEntry]        # at least one (SEPackHooksInvalidHooks); names unique (model validator, SEPackHooksDuplicateName)\n    def find(self, name: str) -> Optional[PackHookEntry]\nhscaffold.model.extension.registry.source.hook.exception (re-exports pack_hooks_exceptions.py)\n  class SEInvalidPackHooksException(SEInvalidModelException)\n  class SEPackHooksDuplicateName(SEInvalidPackHooksException)\n  class SEPackHooksInvalidHooks(SEInvalidPackHooksException)\n\nhscaffold.model.extension.registry.source.server.enums\n  @unique class PackServerShape(StrEnum): COMBINED = \"combined\"; STANDARD = \"standard\"\n\nhscaffold.model.extension.registry.source.server.entry.entry\n  class PackServerEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    ENV_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"\n    SCHEMES: ClassVar[Tuple[str, ...]] = (\"https\", \"http\")\n    name: str\n    command: Optional[str] = None     # stripped, non-empty when given\n    args: List[str] = []\n    url: Optional[str] = None         # scheme in SCHEMES, a host, no user name or password\n    env: List[str] = []               # names only, each matches ENV_PATTERN, unique; never values\n    tools: List[str] = []             # stripped, non-empty, unique\n    model validator (after): exactly one of command and url (SEPackServerEntryNoTarget); args only with command (SEPackServerEntryInvalidArgs)\n    @property def remote(self) -> bool   # True when url is given\nhscaffold.model.extension.registry.source.server.entry.exception (re-exports pack_server_entry_exceptions.py)\n  class SEInvalidPackServerEntryException(SEInvalidModelException)\n  class SEPackServerEntryInvalidArgs(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidCommand(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidEnv(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidName(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidTools(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidUrl(SEInvalidPackServerEntryException)\n  class SEPackServerEntryNoTarget(SEInvalidPackServerEntryException)\n\nhscaffold.model.extension.registry.source.server.server\n  class PackServers(BaseModel)        # the file servers.yaml of an MCP server pack: {servers: [{name, command, args, url, env, tools}]}\n    FILE_NAME: ClassVar[str] = \"servers.yaml\"\n    servers: List[PackServerEntry]    # at least one (SEPackServersInvalidServers); names unique (SEPackServersDuplicateName)\n    def find(self, name: str) -> Optional[PackServerEntry]\nhscaffold.model.extension.registry.source.server.exception (re-exports pack_servers_exceptions.py)\n  class SEInvalidPackServersException(SEInvalidModelException)\n  class SEPackServersDuplicateName(SEInvalidPackServersException)\n  class SEPackServersInvalidServers(SEInvalidPackServersException)\n\nhscaffold.model.extension.registry.source.content.content\n  class PackContent(BaseModel)\n    pin: PackPin                          # hscaffold.model.extension.registry.source.pin.pin.PackPin; its kind is SKILL, HOOK or MCP_SERVER (SEPackContentInvalidPin)\n    skills: List[SkillDefinition] = []    # hscaffold.model.core.skill.definition.definition.SkillDefinition\n    hooks: List[PackHookEntry] = []\n    servers: List[PackServerEntry] = []\n    model validator (after): only the list of the pin's kind holds items, and that list holds at least one (SEPackContentMixedKinds)\nhscaffold.model.extension.registry.source.content.exception (re-exports pack_content_exceptions.py)\n  class SEInvalidPackContentException(SEInvalidModelException)\n  class SEPackContentInvalidHooks(SEInvalidPackContentException)\n  class SEPackContentInvalidPin(SEInvalidPackContentException)\n  class SEPackContentInvalidServers(SEInvalidPackContentException)\n  class SEPackContentInvalidSkills(SEInvalidPackContentException)\n  class SEPackContentMixedKinds(SEInvalidPackContentException)\n\nSEInvalidModelException is in hscaffold.core.exception (core/exception/base_exceptions.py).",
    "done_when": "`uv run pytest tests/model/extension/registry/source -n 2` collects every new test, and they fail only because the modules of the interface do not exist yet (ImportError or AttributeError); `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "Models (Pydantic, extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> before-validator that raises its own exception. Data keys are kebab-case through aliases, with populate_by_name=True. The models import only hscaffold.model and hscaffold.core.exception, and never log.\n\nhscaffold.model.extension.registry.source.enums\n  @unique class PackKind(StrEnum): AGENT = \"agent\"; CATALOGUE = \"catalogue\"; HOOK = \"hook\"; LANGUAGE = \"language\"; MCP_SERVER = \"mcp-server\"; RULE = \"rule\"; SKILL = \"skill\"; WORKFLOW = \"workflow\"\n\nhscaffold.model.extension.registry.source.hook.enums\n  @unique class PackHookEvent(StrEnum): AFTER_EDIT = \"after-edit\"; AGENT_END = \"agent-end\"; BEFORE_TOOL = \"before-tool\"; SESSION_START = \"session-start\"\n  @unique class PackHookShape(StrEnum): FLAT = \"flat\"; NESTED = \"nested\"\n\nhscaffold.model.extension.registry.source.hook.entry.entry\n  class PackHookEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    TIMEOUT_S_MAX: ClassVar[int] = 600\n    name: str                       # stripped, matches NAME_PATTERN\n    event: PackHookEvent\n    matcher: List[AgentTool] = []   # hscaffold.model.extension.adapter.ai.run.enums.AgentTool; empty means every tool; no duplicate\n    command: str                    # stripped, non-empty, one line\n    timeout_s: int                  # alias \"timeout-s\"; a bool is refused; in [TIMEOUT_S_MIN, TIMEOUT_S_MAX]\n    @property def executable(self) -> str   # the first word of command, split as a POSIX shell would (shlex.split)\nhscaffold.model.extension.registry.source.hook.entry.exception (re-exports a sorted __all__ of pack_hook_entry_exceptions.py)\n  class SEInvalidPackHookEntryException(SEInvalidModelException)\n  class SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidName(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException)\n\nhscaffold.model.extension.registry.source.hook.hook\n  class PackHooks(BaseModel)          # the file hooks.yaml of a hook pack: {hooks: [{name, event, matcher, command, timeout-s}]}\n    FILE_NAME: ClassVar[str] = \"hooks.yaml\"\n    hooks: List[PackHookEntry]        # at least one (SEPackHooksInvalidHooks); names unique (model validator, SEPackHooksDuplicateName)\n    def find(self, name: str) -> Optional[PackHookEntry]\nhscaffold.model.extension.registry.source.hook.exception (re-exports pack_hooks_exceptions.py)\n  class SEInvalidPackHooksException(SEInvalidModelException)\n  class SEPackHooksDuplicateName(SEInvalidPackHooksException)\n  class SEPackHooksInvalidHooks(SEInvalidPackHooksException)\n\nhscaffold.model.extension.registry.source.server.enums\n  @unique class PackServerShape(StrEnum): COMBINED = \"combined\"; STANDARD = \"standard\"\n\nhscaffold.model.extension.registry.source.server.entry.entry\n  class PackServerEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    ENV_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"\n    SCHEMES: ClassVar[Tuple[str, ...]] = (\"https\", \"http\")\n    name: str\n    command: Optional[str] = None     # stripped, non-empty when given\n    args: List[str] = []\n    url: Optional[str] = None         # scheme in SCHEMES, a host, no user name or password\n    env: List[str] = []               # names only, each matches ENV_PATTERN, unique; never values\n    tools: List[str] = []             # stripped, non-empty, unique\n    model validator (after): exactly one of command and url (SEPackServerEntryNoTarget); args only with command (SEPackServerEntryInvalidArgs)\n    @property def remote(self) -> bool   # True when url is given\nhscaffold.model.extension.registry.source.server.entry.exception (re-exports pack_server_entry_exceptions.py)\n  class SEInvalidPackServerEntryException(SEInvalidModelException)\n  class SEPackServerEntryInvalidArgs(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidCommand(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidEnv(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidName(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidTools(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidUrl(SEInvalidPackServerEntryException)\n  class SEPackServerEntryNoTarget(SEInvalidPackServerEntryException)\n\nhscaffold.model.extension.registry.source.server.server\n  class PackServers(BaseModel)        # the file servers.yaml of an MCP server pack: {servers: [{name, command, args, url, env, tools}]}\n    FILE_NAME: ClassVar[str] = \"servers.yaml\"\n    servers: List[PackServerEntry]    # at least one (SEPackServersInvalidServers); names unique (SEPackServersDuplicateName)\n    def find(self, name: str) -> Optional[PackServerEntry]\nhscaffold.model.extension.registry.source.server.exception (re-exports pack_servers_exceptions.py)\n  class SEInvalidPackServersException(SEInvalidModelException)\n  class SEPackServersDuplicateName(SEInvalidPackServersException)\n  class SEPackServersInvalidServers(SEInvalidPackServersException)\n\nhscaffold.model.extension.registry.source.content.content\n  class PackContent(BaseModel)\n    pin: PackPin                          # hscaffold.model.extension.registry.source.pin.pin.PackPin; its kind is SKILL, HOOK or MCP_SERVER (SEPackContentInvalidPin)\n    skills: List[SkillDefinition] = []    # hscaffold.model.core.skill.definition.definition.SkillDefinition\n    hooks: List[PackHookEntry] = []\n    servers: List[PackServerEntry] = []\n    model validator (after): only the list of the pin's kind holds items, and that list holds at least one (SEPackContentMixedKinds)\nhscaffold.model.extension.registry.source.content.exception (re-exports pack_content_exceptions.py)\n  class SEInvalidPackContentException(SEInvalidModelException)\n  class SEPackContentInvalidHooks(SEInvalidPackContentException)\n  class SEPackContentInvalidPin(SEInvalidPackContentException)\n  class SEPackContentInvalidServers(SEInvalidPackContentException)\n  class SEPackContentInvalidSkills(SEInvalidPackContentException)\n  class SEPackContentMixedKinds(SEInvalidPackContentException)\n\nSEInvalidModelException is in hscaffold.core.exception (core/exception/base_exceptions.py).",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the pack layout, readers, clash check and content reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/registry/source/layout/test_layout.py",
      "tests/extension/registry/source/skill/test_skill.py",
      "tests/extension/registry/source/hook/test_hook.py",
      "tests/extension/registry/source/server/test_server.py",
      "tests/extension/registry/source/clash/test_clash.py",
      "tests/extension/registry/source/content/test_content.py",
      "tests/extension/registry/source/content/helpers.py"
    ],
    "brief": "Write the tests, before the code, of the registry classes that read a skill, hook or MCP-server pack folder as tool-neutral data and refuse what is not data. Specifications:\n\n- REQ-T01-12 criteria 2, 3, 4, 6, 7 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md);\n- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md);\n- BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md);\n- D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).\n\nBuild the pack folders in `tmp_path`, with no Git. Put the builders shared by several files in `tests/extension/registry/source/content/helpers.py`, and import them by full path.\n\nCover:\n\n- **PackLayout.check:**\n  - a clean skill, hook and server pack pass;\n  - a `.sh` file, a `.py` file, a file starting with `#!`, a binary (NUL byte or non-UTF-8) and a file outside the layout (`skills/deploy/run.txt`, `bin/tool`) are each refused with SEPackSourceLayoutError, whose message names the file;\n  - a skill folder without `SKILL.md` is refused;\n  - other kinds (workflow, rule) pass unchecked;\n  - `allowed()` gives each case.\n- **PackSkillFile:** `names` and `read` give SkillDefinition values. A missing, invalid or misnamed `SKILL.md`, or no skill at all, raises SEPackSourceContentError.\n- **PackHookFile and PackServerFile:** a valid file is read. A missing file, non-YAML, a non-mapping and an invalid model each raise SEPackSourceContentError.\n- **PackClash:**\n  - `reserved()` holds the shipped skill names (SkillPackFile().names()) and every HookName value;\n  - a skill, hook or server named like one of them, or starting with `hscaffold`, is refused with SEPackSourceClashError naming it;\n  - a hook whose command runs `hscaffold` (replacing or disabling a guard) is refused.\n- **PackContentFile.read:**\n  - it returns PackContent for each of the three kinds;\n  - it refuses a pin of another kind;\n  - it lets the layout, clash and content errors through;\n  - a file naming a vendor word of `vendor-words` in app.yaml raises SEPackSourceNotNeutralError (pass a VendorCatalog to PackManifestFile to keep the test independent of app.yaml).\n\nBuild PackPin values as the existing tests of `tests/model/extension/registry/source/pin/` do (read only). Use no `unittest.mock`. A coroutine, if any, runs through `asyncio.run`. Follow AGENT.md Tests.\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):\n  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's\n  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field\n  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file\n\nhscaffold.extension.registry.source.layout.layout\n  class PackLayout\n    COMMON: ClassVar[Tuple[str, ...]] = (\"hscaffold-pack.yaml\", \"README.md\", \"LICENSE\", \"LICENCE\")\n    SKILL_FOLDER: ClassVar[str] = \"skills\"\n    SKILL_FILE: ClassVar[str] = \"SKILL.md\"\n    MARKDOWN_SUFFIX: ClassVar[str] = \".md\"\n    SCRIPT_MARK: ClassVar[bytes] = b\"#!\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /\n    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None\n  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/<skill>/SKILL.md and any skills/<skill>/<path>.md below it (Markdown only), and each skills/<skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.\n\nhscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)\n  new attribute layout: PackLayout, built in __init__\n  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.\n\nhscaffold.extension.registry.source.skill.skill\n  class PackSkillFile\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile\n    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/<name>/ folders\n    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/<name>/SKILL.md parsed with SkillPackFile.parse(name, text)\n  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.\n\nhscaffold.extension.registry.source.hook.hook\n  class PackHookFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field\n\nhscaffold.extension.registry.source.server.server\n  class PackServerFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules\n\nhscaffold.extension.registry.source.clash.clash\n  class PackClash\n    RESERVED_PREFIX: ClassVar[str] = \"hscaffold\"\n    ENGINE_EXECUTABLE: ClassVar[str] = \"hscaffold\"\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None\n    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)\n    def check_skills(self, skills: Sequence[SkillDefinition]) -> None\n    def check_hooks(self, hooks: PackHooks) -> None\n    def check_servers(self, servers: PackServers) -> None\n  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.\n\nhscaffold.extension.registry.source.content.content\n  class PackContentFile\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None\n    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent\n  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.\n\nModels used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = \"hook\", MCP_SERVER = \"mcp-server\", SKILL = \"skill\"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).",
    "done_when": "`uv run pytest tests/extension/registry/source/layout tests/extension/registry/source/skill tests/extension/registry/source/hook tests/extension/registry/source/server tests/extension/registry/source/clash tests/extension/registry/source/content -n 2` collects every test, and they fail only because the modules of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):\n  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's\n  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field\n  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file\n\nhscaffold.extension.registry.source.layout.layout\n  class PackLayout\n    COMMON: ClassVar[Tuple[str, ...]] = (\"hscaffold-pack.yaml\", \"README.md\", \"LICENSE\", \"LICENCE\")\n    SKILL_FOLDER: ClassVar[str] = \"skills\"\n    SKILL_FILE: ClassVar[str] = \"SKILL.md\"\n    MARKDOWN_SUFFIX: ClassVar[str] = \".md\"\n    SCRIPT_MARK: ClassVar[bytes] = b\"#!\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /\n    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None\n  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/<skill>/SKILL.md and any skills/<skill>/<path>.md below it (Markdown only), and each skills/<skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.\n\nhscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)\n  new attribute layout: PackLayout, built in __init__\n  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.\n\nhscaffold.extension.registry.source.skill.skill\n  class PackSkillFile\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile\n    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/<name>/ folders\n    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/<name>/SKILL.md parsed with SkillPackFile.parse(name, text)\n  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.\n\nhscaffold.extension.registry.source.hook.hook\n  class PackHookFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field\n\nhscaffold.extension.registry.source.server.server\n  class PackServerFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules\n\nhscaffold.extension.registry.source.clash.clash\n  class PackClash\n    RESERVED_PREFIX: ClassVar[str] = \"hscaffold\"\n    ENGINE_EXECUTABLE: ClassVar[str] = \"hscaffold\"\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None\n    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)\n    def check_skills(self, skills: Sequence[SkillDefinition]) -> None\n    def check_hooks(self, hooks: PackHooks) -> None\n    def check_servers(self, servers: PackServers) -> None\n  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.\n\nhscaffold.extension.registry.source.content.content\n  class PackContentFile\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None\n    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent\n  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.\n\nModels used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = \"hook\", MCP_SERVER = \"mcp-server\", SKILL = \"skill\"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the engine renders of pinned skill, hook and MCP-server packs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/pack/conftest.py",
      "tests/engine/managed/pack/helpers.py",
      "tests/engine/managed/pack/test_pack.py",
      "tests/engine/managed/pack/skill/test_skill.py",
      "tests/engine/managed/pack/hook/test_hook.py",
      "tests/engine/managed/pack/server/test_server.py",
      "tests/engine/managed/render/pack/test_pack.py"
    ],
    "brief": "Write the tests, before the code, of the engine classes that render the pinned skill, hook and MCP-server packs of a project into each AI tool adapter's files. Specifications:\n\n- REQ-T01-12 criteria 2 to 4 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md);\n- the adapter design of docs/technical/interfaces/ai-tool.md#command-skills (read only).\n\nIn `conftest.py` and `helpers.py`, build a project in `tmp_path` whose lock and pack store hold a pinned skill, hook and server pack. Write the store folders and the lock through PackStore and PackLockFile as the existing tests of `tests/extension/registry/source/` do (read them, never change them), so that `PackSource.pinned()` accepts the hashes. Use the real adapters (ClaudeCodeAdapter, CodexAdapter, GeminiAdapter, CursorAdapter, AntigravityAdapter, OpenCodeAdapter), never a mock.\n\nCover:\n\n- **PinnedPacks:** contents in lock order, only the three kinds, read once, and the `skills`, `hooks` and `servers` pairs.\n- **PackSkillRender.files:**\n  - one FileSpec per skill at `adapter.target_path(FileKind.SKILL, name, scope)` for an adapter with skills;\n  - none for one without;\n  - the template and its version carry the pack name, the version and the hash.\n- **PackSkillRender.text:** gives the SKILL.md text for a pack-skill spec and None for another spec.\n- **PackHookRender:**\n  - `apply` on the hook surface appends the pack hook after the harness's own entries of the same tool event, with the matcher's tool names and the scaled time-out;\n  - another path is returned unchanged;\n  - `lacks()` reports one Lack (capability HOOKS) per hook not written: OpenCode and any tool with no surface, an event the mapping lacks, and a matcher on a FLAT surface.\n- **PackServerRender:**\n  - `paths()` gives the adapter's MCP files;\n  - `apply` sets the server under the servers key with env references and never values, and adds the tool list where the file has one (`.codex/config.toml` `enabled_tools`);\n  - the harness's entries are kept.\n- **AdapterFileRender** (in `render/pack/test_pack.py`):\n  - `files()` adds the pack skills and missing MCP files, each path once;\n  - `render()` writes a pack skill and passes the hook surface and the MCP file through the pack renders;\n  - `lacks()` is the hook lacks.\n\nUse no `unittest.mock`. Follow AGENT.md Tests.\n\nInterface (the tests and the code meet on it): hscaffold.engine.managed.pack.pack\n  class PinnedPacks\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None\n    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached\n    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]\n    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]\n    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]\n  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.\n\nhscaffold.engine.managed.pack.skill.skill\n  class PackSkillRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-skill\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]\n    def text(self, spec: FileSpec) -> Optional[str]\n  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f\"pack-skill/{pin.name}/{skill.name}\"; template_version f\"{pin.version}+{pin.hash}\" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.\n\nhscaffold.engine.managed.pack.hook.hook\n  class PackHookRender\n    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}\n    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)\n    MATCHER_SEPARATOR: ClassVar[str] = \"|\"\n    EVERY_TOOL: ClassVar[str] = \"*\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def surface(self, adapter: AiToolAdapter) -> Optional[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n    def lacks(self, adapter: AiToolAdapter) -> List[Lack]\n  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the \"hooks\" key, after the harness's own entries. NESTED entry: {\"matcher\": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, \"hooks\": [{\"type\": \"command\", \"command\": hook.command, <time-out key>: hook.timeout_s * scale}]}. FLAT entry: {\"command\": hook.command, <time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.\n\nhscaffold.engine.managed.pack.server.server\n  class PackServerRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-server\"\n    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as (\"${\", \"}\") or (\"{env:\", \"}\")\n    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None\n    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode(\"utf-8\")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.\n\nhscaffold.engine.managed.render.render.AdapterFileRender (changed)\n  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it\n  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f\"pack-server/{path}\") for each PackServerRender.paths path not already listed; each path once\n  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file\n  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)\n\nRelies on these T9.47 pieces:\n- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.\n- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.\n- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.\n- The errors in hscaffold.extension.registry.source.exception.\n- These models of hscaffold.model.extension.registry.source:\n  - enums.PackKind: SKILL \"skill\", HOOK \"hook\", MCP_SERVER \"mcp-server\".\n  - content.content.PackContent.\n  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).\n  - hook.enums: PackHookEvent and PackHookShape.\n  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.\n  - server.enums.PackServerShape.\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.\n\nPrerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).",
    "done_when": "`uv run pytest tests/engine/managed/pack tests/engine/managed/render/pack -n 2` collects every test, and they fail only because the modules or methods of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "hscaffold.engine.managed.pack.pack\n  class PinnedPacks\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None\n    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached\n    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]\n    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]\n    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]\n  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.\n\nhscaffold.engine.managed.pack.skill.skill\n  class PackSkillRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-skill\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]\n    def text(self, spec: FileSpec) -> Optional[str]\n  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f\"pack-skill/{pin.name}/{skill.name}\"; template_version f\"{pin.version}+{pin.hash}\" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.\n\nhscaffold.engine.managed.pack.hook.hook\n  class PackHookRender\n    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}\n    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)\n    MATCHER_SEPARATOR: ClassVar[str] = \"|\"\n    EVERY_TOOL: ClassVar[str] = \"*\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def surface(self, adapter: AiToolAdapter) -> Optional[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n    def lacks(self, adapter: AiToolAdapter) -> List[Lack]\n  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the \"hooks\" key, after the harness's own entries. NESTED entry: {\"matcher\": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, \"hooks\": [{\"type\": \"command\", \"command\": hook.command, <time-out key>: hook.timeout_s * scale}]}. FLAT entry: {\"command\": hook.command, <time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.\n\nhscaffold.engine.managed.pack.server.server\n  class PackServerRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-server\"\n    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as (\"${\", \"}\") or (\"{env:\", \"}\")\n    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None\n    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode(\"utf-8\")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.\n\nhscaffold.engine.managed.render.render.AdapterFileRender (changed)\n  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it\n  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f\"pack-server/{path}\") for each PackServerRender.paths path not already listed; each path once\n  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file\n  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)\n\nRelies on these T9.47 pieces:\n- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.\n- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.\n- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.\n- The errors in hscaffold.extension.registry.source.exception.\n- These models of hscaffold.model.extension.registry.source:\n  - enums.PackKind: SKILL \"skill\", HOOK \"hook\", MCP_SERVER \"mcp-server\".\n  - content.content.PackContent.\n  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).\n  - hook.enums: PackHookEvent and PackHookShape.\n  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.\n  - server.enums.PackServerShape.\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.\n\nPrerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the pack scan shown in the preview",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/generation/scan/pack/test_pack.py"
    ],
    "brief": "Write the tests, before the code, of PackScan: the scan of every skill, hook and server of a pack for the commands it runs, the network it reaches and the secrets it holds, its findings shown and asked about before anything is written. Specifications:\n\n- REQ-T01-12 criterion 5 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);\n- REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md);\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).\n\nBuild PackContent values directly from the models. Read the existing tests of `tests/engine/managed/generation/scan/` (read only) to drive a TerminalConsole with scripted answers and no terminal, without mocks.\n\nCover:\n\n- a hook whose command reaches the network (`curl https://...`) gives a finding with the path `hooks.yaml#<name>`;\n- a skill whose body runs a risky command gives a finding with the path `skills/<name>/SKILL.md`;\n- a clean pack gives none, and `review` returns True without asking;\n- an unpinned server package gives an McpFinding;\n- a literal credential in a server raises SEMcpServerCredentialRefused;\n- `review` asks once per finding and returns True when each is accepted, and False when one is declined;\n- `review` returns False with no terminal;\n- no env value or secret appears in the console output or the logs (caplog at DEBUG).\n\nFollow AGENT.md Tests.\n\nInterface (the tests and the code meet on it): hscaffold.engine.managed.generation.scan.pack.pack\n  class PackScan\n    HOOK_FILE: ClassVar[str] = \"hooks.yaml\"\n    SERVER_FILE: ClassVar[str] = \"servers.yaml\"\n    QUESTION: ClassVar[str]          # the question asked about each finding\n    def __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, content: PackContent) -> List[SafetyScanFinding]\n    def server_findings(self, content: PackContent) -> List[McpFinding]\n    def review(self, content: PackContent) -> bool\n  findings: SafetyScan.scan(path, text) over each skill's SKILL.md text (path f\"skills/{skill.name}/SKILL.md\") and each hook's command (path f\"hooks.yaml#{hook.name}\"), against the scan-patterns catalogue: the commands it runs, the network it reaches, the secrets it holds.\n  server_findings: McpServerCheck.check on each server as an McpServer(name=server.name, path=\"servers.yaml\", command, args, env={NAME: \"${NAME}\"}, url, enabled_tools=server.tools). A literal credential raises SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception), as McpServerCheck does.\n  review: shows every finding (a scan finding as the SafetyScanQuestion SafetyScan.display prints, a server through McpServerCheck.display) and asks once per finding through the console. Returns True when there is no finding or each one is accepted. Returns False when one is declined, or when there is no terminal to ask (nothing is then written). No secret or env value is ever logged or shown.\n\nTypes: TerminalConsole (hscaffold.core.terminal.output.console.console); SafetyScan (hscaffold.engine.managed.generation.scan.scan); SafetyScanFinding (hscaffold.model.engine.managed.safety.scan.finding.finding); McpServerCheck (hscaffold.engine.managed.generation.scan.mcp.mcp); McpFinding (hscaffold.model.engine.managed.safety.mcp.finding.finding); McpServer (hscaffold.model.engine.managed.safety.mcp.server.server). PackContent (hscaffold.model.extension.registry.source.content.content) has pin: PackPin, skills: List[SkillDefinition], hooks: List[PackHookEntry] (name, event, matcher, command, timeout_s) and servers: List[PackServerEntry] (name, command, args, url, env names, tools).",
    "done_when": "`uv run pytest tests/engine/managed/generation/scan/pack -n 2` collects every test, and they fail only because the module of the interface does not exist yet; `uv run pytest tests/convention -n 2` passes on the new test file.",
    "interface": "hscaffold.engine.managed.generation.scan.pack.pack\n  class PackScan\n    HOOK_FILE: ClassVar[str] = \"hooks.yaml\"\n    SERVER_FILE: ClassVar[str] = \"servers.yaml\"\n    QUESTION: ClassVar[str]          # the question asked about each finding\n    def __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, content: PackContent) -> List[SafetyScanFinding]\n    def server_findings(self, content: PackContent) -> List[McpFinding]\n    def review(self, content: PackContent) -> bool\n  findings: SafetyScan.scan(path, text) over each skill's SKILL.md text (path f\"skills/{skill.name}/SKILL.md\") and each hook's command (path f\"hooks.yaml#{hook.name}\"), against the scan-patterns catalogue: the commands it runs, the network it reaches, the secrets it holds.\n  server_findings: McpServerCheck.check on each server as an McpServer(name=server.name, path=\"servers.yaml\", command, args, env={NAME: \"${NAME}\"}, url, enabled_tools=server.tools). A literal credential raises SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception), as McpServerCheck does.\n  review: shows every finding (a scan finding as the SafetyScanQuestion SafetyScan.display prints, a server through McpServerCheck.display) and asks once per finding through the console. Returns True when there is no finding or each one is accepted. Returns False when one is declined, or when there is no terminal to ask (nothing is then written). No secret or env value is ever logged or shown.\n\nTypes: TerminalConsole (hscaffold.core.terminal.output.console.console); SafetyScan (hscaffold.engine.managed.generation.scan.scan); SafetyScanFinding (hscaffold.model.engine.managed.safety.scan.finding.finding); McpServerCheck (hscaffold.engine.managed.generation.scan.mcp.mcp); McpFinding (hscaffold.model.engine.managed.safety.mcp.finding.finding); McpServer (hscaffold.model.engine.managed.safety.mcp.server.server). PackContent (hscaffold.model.extension.registry.source.content.content) has pin: PackPin, skills: List[SkillDefinition], hooks: List[PackHookEntry] (name, event, matcher, command, timeout_s) and servers: List[PackServerEntry] (name, command, args, url, env names, tools).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the pack add, update and remove flow, its command and the upgrade",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/pack/install/install/conftest.py",
      "tests/module/lifecycle/pack/install/install/helpers.py",
      "tests/module/lifecycle/pack/install/install/test_add.py",
      "tests/module/lifecycle/pack/install/install/test_update.py",
      "tests/module/lifecycle/pack/install/install/test_remove.py",
      "tests/module/lifecycle/pack/install/install/test_finding.py",
      "tests/command/test_pack.py",
      "tests/module/lifecycle/upgrade/pack/test_pack.py",
      "tests/command/pack/test_pack.py"
    ],
    "brief": "Write the tests, before the code, of PackInstall (`hscaffold pack add|update|remove <kind>`), its Typer command, and the upgrade that renders the installed packs. Specifications:\n\n- REQ-T01-12 criteria 1, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md);\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md);\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md);\n- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n\nBuild a local Git repository per kind with a signed tag. Reuse the helpers of the existing tests of `tests/extension/registry/source/` and `tests/module/rule/pack/` (read and import them, never change them). Drive the console with scripted answers as those tests do, without mocks. Put a stand-in executable on PATH (in `tmp_path`) for the hook command.\n\nCover:\n\n- **add:**\n  - each of the three kinds is pinned in the lock and placed in the store after the preview and the confirmation;\n  - a declined preview writes nothing;\n  - a hook that reaches the network is asked about in the preview (`test_finding.py`), and nothing is written when the finding is declined or there is no terminal, even with `assume_yes`;\n  - a hook whose command is not installed is refused, FAILURE, nothing written;\n  - a kind outside the three (rule) is refused;\n  - a pack with a script, or a hook calling `hscaffold`, propagates its SEPackSource error, and no checkout is left in `.hscaffold/`;\n  - the NEXT_STEP line names `hscaffold upgrade`.\n- **update:** moves the pin to the new tag after a new scan.\n- **remove:** drops the pin and the folder after the confirmation.\n- **The command** (`tests/command/test_pack.py`): `hscaffold pack add skill <source> --yes` through Typer's CliRunner on the application of `hscaffold.command.hscaffold`, as the existing command tests do; the `pack` group lists add, update and remove.\n- **The upgrade** (`tests/module/lifecycle/upgrade/pack/test_pack.py`): after a pinned skill, hook and server pack, the upgrade of a project with two adapters chosen writes:\n  - the skill into each tool's skills folder as a managed file of the manifest;\n  - the hook after the guards in the hook surface;\n  - the server into each MCP file;\n\n  and it reports the hook lack of a tool with no surface.\n\nA coroutine runs through `asyncio.run`. Follow AGENT.md Tests.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "done_when": "`uv run pytest tests/module/lifecycle/pack tests/command/test_pack.py tests/module/lifecycle/upgrade/pack -n 2` collects every test, and they fail only because the modules of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Contract tests: each pack kind rendered on every adapter",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/contract/ai/content/conftest.py",
      "tests/contract/ai/content/helpers.py",
      "tests/contract/ai/content/test_skill.py",
      "tests/contract/ai/content/test_hook.py",
      "tests/contract/ai/content/test_server.py",
      "tests/contract/ai/content/test_refusal.py"
    ],
    "brief": "Write the contract tests REQ-T01-12 names: `tests/contract/ai/` renders each kind on every adapter, from a local Git repository per kind with a signed tag, on Windows, macOS and Linux. Specifications:\n\n- REQ-T01-12, its Tests section and criteria 2, 3, 4, 6 and 7 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md);\n- REQ-T07-11 (docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md);\n- the platforms budget (docs/specs/05-non-functional/platforms.md#measure).\n\nIn `conftest.py` and `helpers.py`, create the signed local repositories and install the packs with PackSource.preview and install. Reuse, by import, the Git and signing helpers of `tests/extension/registry/source/`, read only. Do not touch the other folders of `tests/contract/ai/`, which other tickets hold.\n\nParametrise over the adapters `claude`, `codex`, `gemini`, `cursor`, `antigravity` and `opencode`, using the real adapter classes. Cover:\n\n- **test_skill:** the skill is rendered by AdapterFileRender.files and render into each tool's skills folder, for every adapter that has skills.\n- **test_hook:** the hook is written after the guards on every surface, and is a reported Lack where the tool lacks the event or a surface (opencode).\n- **test_server:** the server is merged into every MCP file of every adapter, the harness's entries kept, with the tool list where the file has one.\n- **test_refusal:**\n  - a pack carrying a script is refused by PackSource.preview with SEPackSourceLayoutError naming the file;\n  - a hook calling `hscaffold` (replacing a guard) is refused by PackContentFile.read with SEPackSourceClashError;\n  - a pack naming a vendor word is refused with SEPackSourceNotNeutralError.\n\nNo test may depend on the operating system's path separator. A coroutine runs through `asyncio.run`. Use no `unittest.mock`. Follow AGENT.md Tests.\n\nInterface (the tests and the code meet on it): hscaffold.engine.managed.pack.pack\n  class PinnedPacks\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None\n    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached\n    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]\n    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]\n    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]\n  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.\n\nhscaffold.engine.managed.pack.skill.skill\n  class PackSkillRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-skill\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]\n    def text(self, spec: FileSpec) -> Optional[str]\n  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f\"pack-skill/{pin.name}/{skill.name}\"; template_version f\"{pin.version}+{pin.hash}\" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.\n\nhscaffold.engine.managed.pack.hook.hook\n  class PackHookRender\n    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}\n    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)\n    MATCHER_SEPARATOR: ClassVar[str] = \"|\"\n    EVERY_TOOL: ClassVar[str] = \"*\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def surface(self, adapter: AiToolAdapter) -> Optional[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n    def lacks(self, adapter: AiToolAdapter) -> List[Lack]\n  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the \"hooks\" key, after the harness's own entries. NESTED entry: {\"matcher\": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, \"hooks\": [{\"type\": \"command\", \"command\": hook.command, <time-out key>: hook.timeout_s * scale}]}. FLAT entry: {\"command\": hook.command, <time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.\n\nhscaffold.engine.managed.pack.server.server\n  class PackServerRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-server\"\n    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as (\"${\", \"}\") or (\"{env:\", \"}\")\n    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None\n    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode(\"utf-8\")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.\n\nhscaffold.engine.managed.render.render.AdapterFileRender (changed)\n  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it\n  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f\"pack-server/{path}\") for each PackServerRender.paths path not already listed; each path once\n  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file\n  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)\n\nRelies on these T9.47 pieces:\n- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.\n- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.\n- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.\n- The errors in hscaffold.extension.registry.source.exception.\n- These models of hscaffold.model.extension.registry.source:\n  - enums.PackKind: SKILL \"skill\", HOOK \"hook\", MCP_SERVER \"mcp-server\".\n  - content.content.PackContent.\n  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).\n  - hook.enums: PackHookEvent and PackHookShape.\n  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.\n  - server.enums.PackServerShape.\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.\n\nPrerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).",
    "done_when": "`uv run pytest tests/contract/ai/content -n 2` collects every test, and they fail only because the T9.47 modules or methods of the interface do not exist yet; `uv run pytest tests/convention -n 2` passes on the new test files.",
    "interface": "hscaffold.engine.managed.pack.pack\n  class PinnedPacks\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None\n    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached\n    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]\n    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]\n    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]\n  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.\n\nhscaffold.engine.managed.pack.skill.skill\n  class PackSkillRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-skill\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]\n    def text(self, spec: FileSpec) -> Optional[str]\n  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f\"pack-skill/{pin.name}/{skill.name}\"; template_version f\"{pin.version}+{pin.hash}\" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.\n\nhscaffold.engine.managed.pack.hook.hook\n  class PackHookRender\n    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}\n    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)\n    MATCHER_SEPARATOR: ClassVar[str] = \"|\"\n    EVERY_TOOL: ClassVar[str] = \"*\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def surface(self, adapter: AiToolAdapter) -> Optional[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n    def lacks(self, adapter: AiToolAdapter) -> List[Lack]\n  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the \"hooks\" key, after the harness's own entries. NESTED entry: {\"matcher\": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, \"hooks\": [{\"type\": \"command\", \"command\": hook.command, <time-out key>: hook.timeout_s * scale}]}. FLAT entry: {\"command\": hook.command, <time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.\n\nhscaffold.engine.managed.pack.server.server\n  class PackServerRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-server\"\n    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as (\"${\", \"}\") or (\"{env:\", \"}\")\n    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None\n    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode(\"utf-8\")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.\n\nhscaffold.engine.managed.render.render.AdapterFileRender (changed)\n  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it\n  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f\"pack-server/{path}\") for each PackServerRender.paths path not already listed; each path once\n  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file\n  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)\n\nRelies on these T9.47 pieces:\n- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.\n- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.\n- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.\n- The errors in hscaffold.extension.registry.source.exception.\n- These models of hscaffold.model.extension.registry.source:\n  - enums.PackKind: SKILL \"skill\", HOOK \"hook\", MCP_SERVER \"mcp-server\".\n  - content.content.PackContent.\n  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).\n  - hook.enums: PackHookEvent and PackHookShape.\n  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.\n  - server.enums.PackServerShape.\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.\n\nPrerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Models of the skill, hook and MCP-server pack kinds",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/registry/source/enums.py",
      "src/hscaffold/model/extension/registry/source/hook/__init__.py",
      "src/hscaffold/model/extension/registry/source/hook/enums.py",
      "src/hscaffold/model/extension/registry/source/hook/hook.py",
      "src/hscaffold/model/extension/registry/source/hook/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/hook/exception/pack_hooks_exceptions.py",
      "src/hscaffold/model/extension/registry/source/hook/entry/__init__.py",
      "src/hscaffold/model/extension/registry/source/hook/entry/entry.py",
      "src/hscaffold/model/extension/registry/source/hook/entry/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/hook/entry/exception/pack_hook_entry_exceptions.py",
      "src/hscaffold/model/extension/registry/source/server/__init__.py",
      "src/hscaffold/model/extension/registry/source/server/enums.py",
      "src/hscaffold/model/extension/registry/source/server/server.py",
      "src/hscaffold/model/extension/registry/source/server/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/server/exception/pack_servers_exceptions.py",
      "src/hscaffold/model/extension/registry/source/server/entry/__init__.py",
      "src/hscaffold/model/extension/registry/source/server/entry/entry.py",
      "src/hscaffold/model/extension/registry/source/server/entry/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/server/entry/exception/pack_server_entry_exceptions.py",
      "src/hscaffold/model/extension/registry/source/content/__init__.py",
      "src/hscaffold/model/extension/registry/source/content/content.py",
      "src/hscaffold/model/extension/registry/source/content/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/content/exception/pack_content_exceptions.py"
    ],
    "brief": "Implement the models of the interface so that the tests of K01 pass. This adds `skill`, `hook` and `mcp-server` to PackKind (REQ-T01-12 criterion 1, docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md; E-F3-04, docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). It also adds the tool-neutral data of a hook pack (`hooks.yaml`) and an MCP server pack (`servers.yaml`) (REQ-T01-12 criteria 3 and 4; D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), and PackContent, which groups what one pack holds.\n\nFollow AGENT.md, Pydantic models and Exceptions:\n\n- every field has a description and its own `validate_<field>` (mode=\"before\") raising its own exception;\n- `None` becomes the default; `bool` is refused for a number; strings are stripped and an empty one refused;\n- cross-field rules go in `@model_validator(mode=\"after\")`;\n- `extra=\"forbid\"` and `frozen=True`;\n- each exception package's `__init__.py` re-exports a sorted `__all__`;\n- the enums are `@unique` and sorted by name, with their members under `Attributes:`;\n- Google docstrings in British English; no `@classmethod`; no logging; imports only of `hscaffold.model` and `hscaffold.core.exception`.\n\nKeep PackKind's existing members and docstring style, and add the three. If adding them makes mypy or a test fail on a `match` over PackKind outside your files (`src/hscaffold/module/lifecycle/workflow/difference/difference.py`, `src/hscaffold/engine/orchestrator/run/journal/shaping/shaping.py`), report it in `blocked_by` rather than editing those files.\n\nInterface (the tests and the code meet on it): Models (Pydantic, extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> before-validator that raises its own exception. Data keys are kebab-case through aliases, with populate_by_name=True. The models import only hscaffold.model and hscaffold.core.exception, and never log.\n\nhscaffold.model.extension.registry.source.enums\n  @unique class PackKind(StrEnum): AGENT = \"agent\"; CATALOGUE = \"catalogue\"; HOOK = \"hook\"; LANGUAGE = \"language\"; MCP_SERVER = \"mcp-server\"; RULE = \"rule\"; SKILL = \"skill\"; WORKFLOW = \"workflow\"\n\nhscaffold.model.extension.registry.source.hook.enums\n  @unique class PackHookEvent(StrEnum): AFTER_EDIT = \"after-edit\"; AGENT_END = \"agent-end\"; BEFORE_TOOL = \"before-tool\"; SESSION_START = \"session-start\"\n  @unique class PackHookShape(StrEnum): FLAT = \"flat\"; NESTED = \"nested\"\n\nhscaffold.model.extension.registry.source.hook.entry.entry\n  class PackHookEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    TIMEOUT_S_MAX: ClassVar[int] = 600\n    name: str                       # stripped, matches NAME_PATTERN\n    event: PackHookEvent\n    matcher: List[AgentTool] = []   # hscaffold.model.extension.adapter.ai.run.enums.AgentTool; empty means every tool; no duplicate\n    command: str                    # stripped, non-empty, one line\n    timeout_s: int                  # alias \"timeout-s\"; a bool is refused; in [TIMEOUT_S_MIN, TIMEOUT_S_MAX]\n    @property def executable(self) -> str   # the first word of command, split as a POSIX shell would (shlex.split)\nhscaffold.model.extension.registry.source.hook.entry.exception (re-exports a sorted __all__ of pack_hook_entry_exceptions.py)\n  class SEInvalidPackHookEntryException(SEInvalidModelException)\n  class SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidName(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException)\n\nhscaffold.model.extension.registry.source.hook.hook\n  class PackHooks(BaseModel)          # the file hooks.yaml of a hook pack: {hooks: [{name, event, matcher, command, timeout-s}]}\n    FILE_NAME: ClassVar[str] = \"hooks.yaml\"\n    hooks: List[PackHookEntry]        # at least one (SEPackHooksInvalidHooks); names unique (model validator, SEPackHooksDuplicateName)\n    def find(self, name: str) -> Optional[PackHookEntry]\nhscaffold.model.extension.registry.source.hook.exception (re-exports pack_hooks_exceptions.py)\n  class SEInvalidPackHooksException(SEInvalidModelException)\n  class SEPackHooksDuplicateName(SEInvalidPackHooksException)\n  class SEPackHooksInvalidHooks(SEInvalidPackHooksException)\n\nhscaffold.model.extension.registry.source.server.enums\n  @unique class PackServerShape(StrEnum): COMBINED = \"combined\"; STANDARD = \"standard\"\n\nhscaffold.model.extension.registry.source.server.entry.entry\n  class PackServerEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    ENV_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"\n    SCHEMES: ClassVar[Tuple[str, ...]] = (\"https\", \"http\")\n    name: str\n    command: Optional[str] = None     # stripped, non-empty when given\n    args: List[str] = []\n    url: Optional[str] = None         # scheme in SCHEMES, a host, no user name or password\n    env: List[str] = []               # names only, each matches ENV_PATTERN, unique; never values\n    tools: List[str] = []             # stripped, non-empty, unique\n    model validator (after): exactly one of command and url (SEPackServerEntryNoTarget); args only with command (SEPackServerEntryInvalidArgs)\n    @property def remote(self) -> bool   # True when url is given\nhscaffold.model.extension.registry.source.server.entry.exception (re-exports pack_server_entry_exceptions.py)\n  class SEInvalidPackServerEntryException(SEInvalidModelException)\n  class SEPackServerEntryInvalidArgs(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidCommand(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidEnv(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidName(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidTools(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidUrl(SEInvalidPackServerEntryException)\n  class SEPackServerEntryNoTarget(SEInvalidPackServerEntryException)\n\nhscaffold.model.extension.registry.source.server.server\n  class PackServers(BaseModel)        # the file servers.yaml of an MCP server pack: {servers: [{name, command, args, url, env, tools}]}\n    FILE_NAME: ClassVar[str] = \"servers.yaml\"\n    servers: List[PackServerEntry]    # at least one (SEPackServersInvalidServers); names unique (SEPackServersDuplicateName)\n    def find(self, name: str) -> Optional[PackServerEntry]\nhscaffold.model.extension.registry.source.server.exception (re-exports pack_servers_exceptions.py)\n  class SEInvalidPackServersException(SEInvalidModelException)\n  class SEPackServersDuplicateName(SEInvalidPackServersException)\n  class SEPackServersInvalidServers(SEInvalidPackServersException)\n\nhscaffold.model.extension.registry.source.content.content\n  class PackContent(BaseModel)\n    pin: PackPin                          # hscaffold.model.extension.registry.source.pin.pin.PackPin; its kind is SKILL, HOOK or MCP_SERVER (SEPackContentInvalidPin)\n    skills: List[SkillDefinition] = []    # hscaffold.model.core.skill.definition.definition.SkillDefinition\n    hooks: List[PackHookEntry] = []\n    servers: List[PackServerEntry] = []\n    model validator (after): only the list of the pin's kind holds items, and that list holds at least one (SEPackContentMixedKinds)\nhscaffold.model.extension.registry.source.content.exception (re-exports pack_content_exceptions.py)\n  class SEInvalidPackContentException(SEInvalidModelException)\n  class SEPackContentInvalidHooks(SEInvalidPackContentException)\n  class SEPackContentInvalidPin(SEInvalidPackContentException)\n  class SEPackContentInvalidServers(SEInvalidPackContentException)\n  class SEPackContentInvalidSkills(SEInvalidPackContentException)\n  class SEPackContentMixedKinds(SEInvalidPackContentException)\n\nSEInvalidModelException is in hscaffold.core.exception (core/exception/base_exceptions.py).",
    "done_when": "`uv run pytest tests/model/extension/registry/source -n 2` passes; `uv run pytest tests/convention -n 2` passes; `uv run ruff check src/hscaffold/model/extension/registry/source` and `uv run mypy src` report no error in the files of this task.",
    "interface": "Models (Pydantic, extra=\"forbid\", frozen=True). Every field has Field(description=...) and a validate_<field> before-validator that raises its own exception. Data keys are kebab-case through aliases, with populate_by_name=True. The models import only hscaffold.model and hscaffold.core.exception, and never log.\n\nhscaffold.model.extension.registry.source.enums\n  @unique class PackKind(StrEnum): AGENT = \"agent\"; CATALOGUE = \"catalogue\"; HOOK = \"hook\"; LANGUAGE = \"language\"; MCP_SERVER = \"mcp-server\"; RULE = \"rule\"; SKILL = \"skill\"; WORKFLOW = \"workflow\"\n\nhscaffold.model.extension.registry.source.hook.enums\n  @unique class PackHookEvent(StrEnum): AFTER_EDIT = \"after-edit\"; AGENT_END = \"agent-end\"; BEFORE_TOOL = \"before-tool\"; SESSION_START = \"session-start\"\n  @unique class PackHookShape(StrEnum): FLAT = \"flat\"; NESTED = \"nested\"\n\nhscaffold.model.extension.registry.source.hook.entry.entry\n  class PackHookEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    TIMEOUT_S_MIN: ClassVar[int] = 1\n    TIMEOUT_S_MAX: ClassVar[int] = 600\n    name: str                       # stripped, matches NAME_PATTERN\n    event: PackHookEvent\n    matcher: List[AgentTool] = []   # hscaffold.model.extension.adapter.ai.run.enums.AgentTool; empty means every tool; no duplicate\n    command: str                    # stripped, non-empty, one line\n    timeout_s: int                  # alias \"timeout-s\"; a bool is refused; in [TIMEOUT_S_MIN, TIMEOUT_S_MAX]\n    @property def executable(self) -> str   # the first word of command, split as a POSIX shell would (shlex.split)\nhscaffold.model.extension.registry.source.hook.entry.exception (re-exports a sorted __all__ of pack_hook_entry_exceptions.py)\n  class SEInvalidPackHookEntryException(SEInvalidModelException)\n  class SEPackHookEntryInvalidCommand(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidEvent(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidMatcher(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidName(SEInvalidPackHookEntryException)\n  class SEPackHookEntryInvalidTimeout(SEInvalidPackHookEntryException)\n\nhscaffold.model.extension.registry.source.hook.hook\n  class PackHooks(BaseModel)          # the file hooks.yaml of a hook pack: {hooks: [{name, event, matcher, command, timeout-s}]}\n    FILE_NAME: ClassVar[str] = \"hooks.yaml\"\n    hooks: List[PackHookEntry]        # at least one (SEPackHooksInvalidHooks); names unique (model validator, SEPackHooksDuplicateName)\n    def find(self, name: str) -> Optional[PackHookEntry]\nhscaffold.model.extension.registry.source.hook.exception (re-exports pack_hooks_exceptions.py)\n  class SEInvalidPackHooksException(SEInvalidModelException)\n  class SEPackHooksDuplicateName(SEInvalidPackHooksException)\n  class SEPackHooksInvalidHooks(SEInvalidPackHooksException)\n\nhscaffold.model.extension.registry.source.server.enums\n  @unique class PackServerShape(StrEnum): COMBINED = \"combined\"; STANDARD = \"standard\"\n\nhscaffold.model.extension.registry.source.server.entry.entry\n  class PackServerEntry(BaseModel)\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n    ENV_PATTERN: ClassVar[str] = r\"^[A-Za-z_][A-Za-z0-9_]*$\"\n    SCHEMES: ClassVar[Tuple[str, ...]] = (\"https\", \"http\")\n    name: str\n    command: Optional[str] = None     # stripped, non-empty when given\n    args: List[str] = []\n    url: Optional[str] = None         # scheme in SCHEMES, a host, no user name or password\n    env: List[str] = []               # names only, each matches ENV_PATTERN, unique; never values\n    tools: List[str] = []             # stripped, non-empty, unique\n    model validator (after): exactly one of command and url (SEPackServerEntryNoTarget); args only with command (SEPackServerEntryInvalidArgs)\n    @property def remote(self) -> bool   # True when url is given\nhscaffold.model.extension.registry.source.server.entry.exception (re-exports pack_server_entry_exceptions.py)\n  class SEInvalidPackServerEntryException(SEInvalidModelException)\n  class SEPackServerEntryInvalidArgs(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidCommand(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidEnv(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidName(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidTools(SEInvalidPackServerEntryException)\n  class SEPackServerEntryInvalidUrl(SEInvalidPackServerEntryException)\n  class SEPackServerEntryNoTarget(SEInvalidPackServerEntryException)\n\nhscaffold.model.extension.registry.source.server.server\n  class PackServers(BaseModel)        # the file servers.yaml of an MCP server pack: {servers: [{name, command, args, url, env, tools}]}\n    FILE_NAME: ClassVar[str] = \"servers.yaml\"\n    servers: List[PackServerEntry]    # at least one (SEPackServersInvalidServers); names unique (SEPackServersDuplicateName)\n    def find(self, name: str) -> Optional[PackServerEntry]\nhscaffold.model.extension.registry.source.server.exception (re-exports pack_servers_exceptions.py)\n  class SEInvalidPackServersException(SEInvalidModelException)\n  class SEPackServersDuplicateName(SEInvalidPackServersException)\n  class SEPackServersInvalidServers(SEInvalidPackServersException)\n\nhscaffold.model.extension.registry.source.content.content\n  class PackContent(BaseModel)\n    pin: PackPin                          # hscaffold.model.extension.registry.source.pin.pin.PackPin; its kind is SKILL, HOOK or MCP_SERVER (SEPackContentInvalidPin)\n    skills: List[SkillDefinition] = []    # hscaffold.model.core.skill.definition.definition.SkillDefinition\n    hooks: List[PackHookEntry] = []\n    servers: List[PackServerEntry] = []\n    model validator (after): only the list of the pin's kind holds items, and that list holds at least one (SEPackContentMixedKinds)\nhscaffold.model.extension.registry.source.content.exception (re-exports pack_content_exceptions.py)\n  class SEInvalidPackContentException(SEInvalidModelException)\n  class SEPackContentInvalidHooks(SEInvalidPackContentException)\n  class SEPackContentInvalidPin(SEInvalidPackContentException)\n  class SEPackContentInvalidServers(SEInvalidPackContentException)\n  class SEPackContentInvalidSkills(SEInvalidPackContentException)\n  class SEPackContentMixedKinds(SEInvalidPackContentException)\n\nSEInvalidModelException is in hscaffold.core.exception (core/exception/base_exceptions.py).",
    "wave": 2
  },
  {
    "id": "K08",
    "title": "Pack layout check and the new pack source errors",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07"
    ],
    "files": [
      "src/hscaffold/extension/registry/source/exception/__init__.py",
      "src/hscaffold/extension/registry/source/exception/pack_source_errors.py",
      "src/hscaffold/extension/registry/source/layout/__init__.py",
      "src/hscaffold/extension/registry/source/layout/layout.py",
      "src/hscaffold/extension/registry/source/source.py",
      "tests/extension/registry/source/exception/test_pack_source_errors.py"
    ],
    "brief": "Implement the part of the interface that this task's files hold, so that the tests of `tests/extension/registry/source/layout/` (K02) pass:\n\n- the three errors SEPackSourceClashError, SEPackSourceContentError and SEPackSourceLayoutError, appended to `pack_source_errors.py` after their base, sorted, and re-exported in the sorted `__all__` of `exception/__init__.py`;\n- PackLayout;\n- in PackSource, a `layout` attribute, and in `_fetch` the layout and neutral checks for the three new kinds, before the preview is described.\n\nThe three kinds are data: a script, a binary or a file outside the layout of its kind is refused and named, and no code of a pack is imported or run (REQ-T01-12 criterion 6, docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md; REQ-T01-07, docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md). A pack naming a provider, a tool or a model is refused as a workflow pack is (REQ-T01-12 criterion 8; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).\n\nThe layout is a set of ClassVar constants of PackLayout. `conf/README.md` is held by another ticket, so `app.yaml` is not changed (recorded assumption).\n\nFollow AGENT.md:\n\n- log at ERROR before each raise, with lazy arguments, and never a file's content;\n- messages are one sentence per line, the first ending with `# noqa: E501`;\n- Google docstrings with `Raises:`;\n- the PackSource preview still removes its checkout on any SEException.\n\nThe classes of the other half of the interface (PackSkillFile, PackHookFile, PackServerFile, PackClash, PackContentFile) are K09's: do not create them.\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):\n  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's\n  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field\n  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file\n\nhscaffold.extension.registry.source.layout.layout\n  class PackLayout\n    COMMON: ClassVar[Tuple[str, ...]] = (\"hscaffold-pack.yaml\", \"README.md\", \"LICENSE\", \"LICENCE\")\n    SKILL_FOLDER: ClassVar[str] = \"skills\"\n    SKILL_FILE: ClassVar[str] = \"SKILL.md\"\n    MARKDOWN_SUFFIX: ClassVar[str] = \".md\"\n    SCRIPT_MARK: ClassVar[bytes] = b\"#!\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /\n    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None\n  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/<skill>/SKILL.md and any skills/<skill>/<path>.md below it (Markdown only), and each skills/<skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.\n\nhscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)\n  new attribute layout: PackLayout, built in __init__\n  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.\n\nhscaffold.extension.registry.source.skill.skill\n  class PackSkillFile\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile\n    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/<name>/ folders\n    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/<name>/SKILL.md parsed with SkillPackFile.parse(name, text)\n  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.\n\nhscaffold.extension.registry.source.hook.hook\n  class PackHookFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field\n\nhscaffold.extension.registry.source.server.server\n  class PackServerFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules\n\nhscaffold.extension.registry.source.clash.clash\n  class PackClash\n    RESERVED_PREFIX: ClassVar[str] = \"hscaffold\"\n    ENGINE_EXECUTABLE: ClassVar[str] = \"hscaffold\"\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None\n    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)\n    def check_skills(self, skills: Sequence[SkillDefinition]) -> None\n    def check_hooks(self, hooks: PackHooks) -> None\n    def check_servers(self, servers: PackServers) -> None\n  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.\n\nhscaffold.extension.registry.source.content.content\n  class PackContentFile\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None\n    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent\n  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.\n\nModels used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = \"hook\", MCP_SERVER = \"mcp-server\", SKILL = \"skill\"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).",
    "done_when": "`uv run pytest tests/extension/registry/source/layout -n 2` passes, the existing `uv run pytest tests/extension/registry -n 2` still passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/extension/registry` and `uv run mypy src` report no error in this task's files.",
    "interface": "hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):\n  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's\n  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field\n  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file\n\nhscaffold.extension.registry.source.layout.layout\n  class PackLayout\n    COMMON: ClassVar[Tuple[str, ...]] = (\"hscaffold-pack.yaml\", \"README.md\", \"LICENSE\", \"LICENCE\")\n    SKILL_FOLDER: ClassVar[str] = \"skills\"\n    SKILL_FILE: ClassVar[str] = \"SKILL.md\"\n    MARKDOWN_SUFFIX: ClassVar[str] = \".md\"\n    SCRIPT_MARK: ClassVar[bytes] = b\"#!\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /\n    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None\n  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/<skill>/SKILL.md and any skills/<skill>/<path>.md below it (Markdown only), and each skills/<skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.\n\nhscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)\n  new attribute layout: PackLayout, built in __init__\n  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.\n\nhscaffold.extension.registry.source.skill.skill\n  class PackSkillFile\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile\n    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/<name>/ folders\n    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/<name>/SKILL.md parsed with SkillPackFile.parse(name, text)\n  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.\n\nhscaffold.extension.registry.source.hook.hook\n  class PackHookFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field\n\nhscaffold.extension.registry.source.server.server\n  class PackServerFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules\n\nhscaffold.extension.registry.source.clash.clash\n  class PackClash\n    RESERVED_PREFIX: ClassVar[str] = \"hscaffold\"\n    ENGINE_EXECUTABLE: ClassVar[str] = \"hscaffold\"\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None\n    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)\n    def check_skills(self, skills: Sequence[SkillDefinition]) -> None\n    def check_hooks(self, hooks: PackHooks) -> None\n    def check_servers(self, servers: PackServers) -> None\n  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.\n\nhscaffold.extension.registry.source.content.content\n  class PackContentFile\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None\n    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent\n  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.\n\nModels used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = \"hook\", MCP_SERVER = \"mcp-server\", SKILL = \"skill\"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).",
    "wave": 3,
    "adopted": [
      "tests/extension/registry/source/exception/test_pack_source_errors.py"
    ]
  },
  {
    "id": "K09",
    "title": "Readers of skill, hook and server packs, the clash check and the content reader",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K07",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/registry/source/skill/__init__.py",
      "src/hscaffold/extension/registry/source/skill/skill.py",
      "src/hscaffold/extension/registry/source/hook/__init__.py",
      "src/hscaffold/extension/registry/source/hook/hook.py",
      "src/hscaffold/extension/registry/source/server/__init__.py",
      "src/hscaffold/extension/registry/source/server/server.py",
      "src/hscaffold/extension/registry/source/clash/__init__.py",
      "src/hscaffold/extension/registry/source/clash/clash.py",
      "src/hscaffold/extension/registry/source/content/__init__.py",
      "src/hscaffold/extension/registry/source/content/content.py",
      "src/hscaffold/extension/registry/source/content/document/__init__.py",
      "src/hscaffold/extension/registry/source/content/document/document.py"
    ],
    "brief": "Implement PackSkillFile, PackHookFile, PackServerFile, PackClash and PackContentFile of the interface, so that the tests of `tests/extension/registry/source/{skill,hook,server,clash,content}/` (K02) pass. Specifications:\n\n- **Skills:** a skill is a folder in the Agent Skills layout (`SKILL.md` with `name` and `description`, Markdown only). Parse it with SkillPackFile.parse of `hscaffold.core.skill.pack.pack` (REQ-T01-12 criterion 2, docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md).\n- **Hooks and servers:** read from `hooks.yaml` and `servers.yaml` (criteria 3 and 4) with `yaml.safe_load`, as PackManifestFile.load does, and turn a ValidationError or model exception into SEPackSourceContentError naming the file and the field.\n- **Clashes:** a hook that would replace, disable or run before one of the harness's guards, or a skill, hook or server named like one of the harness's, is refused and names the clash (criterion 7; BR-F5-12, docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md).\n- **Neutral and data only:** PackContentFile chains the layout check (PackLayout of K08), the neutral check (PackManifestFile.ensure_neutral; BR-F5-13, docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), the reader and the clash check, and runs no code of a pack (criterion 6; D43, docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).\n\nFollow AGENT.md:\n\n- one class per file;\n- each class takes its logger last and stores it itself;\n- every function of several statements logs, and logs at ERROR before each raise;\n- never log a file's content or an env value;\n- open files with `encoding=\"utf-8\"`;\n- Google docstrings with Args, Returns and Raises;\n- no module-level code;\n- `src/` never passes a logger when it creates a class.\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):\n  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's\n  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field\n  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file\n\nhscaffold.extension.registry.source.layout.layout\n  class PackLayout\n    COMMON: ClassVar[Tuple[str, ...]] = (\"hscaffold-pack.yaml\", \"README.md\", \"LICENSE\", \"LICENCE\")\n    SKILL_FOLDER: ClassVar[str] = \"skills\"\n    SKILL_FILE: ClassVar[str] = \"SKILL.md\"\n    MARKDOWN_SUFFIX: ClassVar[str] = \".md\"\n    SCRIPT_MARK: ClassVar[bytes] = b\"#!\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /\n    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None\n  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/<skill>/SKILL.md and any skills/<skill>/<path>.md below it (Markdown only), and each skills/<skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.\n\nhscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)\n  new attribute layout: PackLayout, built in __init__\n  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.\n\nhscaffold.extension.registry.source.skill.skill\n  class PackSkillFile\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile\n    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/<name>/ folders\n    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/<name>/SKILL.md parsed with SkillPackFile.parse(name, text)\n  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.\n\nhscaffold.extension.registry.source.hook.hook\n  class PackHookFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field\n\nhscaffold.extension.registry.source.server.server\n  class PackServerFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules\n\nhscaffold.extension.registry.source.clash.clash\n  class PackClash\n    RESERVED_PREFIX: ClassVar[str] = \"hscaffold\"\n    ENGINE_EXECUTABLE: ClassVar[str] = \"hscaffold\"\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None\n    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)\n    def check_skills(self, skills: Sequence[SkillDefinition]) -> None\n    def check_hooks(self, hooks: PackHooks) -> None\n    def check_servers(self, servers: PackServers) -> None\n  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.\n\nhscaffold.extension.registry.source.content.content\n  class PackContentFile\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None\n    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent\n  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.\n\nModels used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = \"hook\", MCP_SERVER = \"mcp-server\", SKILL = \"skill\"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).",
    "done_when": "`uv run pytest tests/extension/registry/source -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/extension/registry` and `uv run mypy src` report no error in this task's files.",
    "interface": "hscaffold.extension.registry.source.exception.pack_source_errors (three classes added, re-exported in the sorted __all__ of hscaffold.extension.registry.source.exception). Each is built like the other SEPackSourceError subclasses, with (cause: str, action: str):\n  class SEPackSourceClashError(SEPackSourceError)    # a hook replaces, disables or runs before a harness guard, or a skill, hook or server is named like one of the harness's\n  class SEPackSourceContentError(SEPackSourceError)  # SKILL.md, hooks.yaml or servers.yaml missing, unreadable, not YAML or front matter, or invalid; names the file and the field\n  class SEPackSourceLayoutError(SEPackSourceError)   # a script, a binary or a file outside the layout of its kind; names the file\n\nhscaffold.extension.registry.source.layout.layout\n  class PackLayout\n    COMMON: ClassVar[Tuple[str, ...]] = (\"hscaffold-pack.yaml\", \"README.md\", \"LICENSE\", \"LICENCE\")\n    SKILL_FOLDER: ClassVar[str] = \"skills\"\n    SKILL_FILE: ClassVar[str] = \"SKILL.md\"\n    MARKDOWN_SUFFIX: ClassVar[str] = \".md\"\n    SCRIPT_MARK: ClassVar[bytes] = b\"#!\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def allowed(self, kind: PackKind, name: str) -> bool          # name: a pack file as PackStore.files lists it, relative, with /\n    def check(self, kind: PackKind, folder: Path, names: Sequence[str]) -> None\n  Layout: the three kinds allow COMMON at the pack root. SKILL also allows skills/<skill>/SKILL.md and any skills/<skill>/<path>.md below it (Markdown only), and each skills/<skill>/ folder must hold SKILL.md. HOOK allows hooks.yaml. MCP_SERVER allows servers.yaml. check raises SEPackSourceLayoutError, naming the first such file in sorted order, for: a file outside the layout; a file whose bytes are not UTF-8 text or hold a NUL byte (a binary); a file that starts with SCRIPT_MARK (a script); a skill folder without SKILL.md. Every other kind passes unchecked. It raises SEPackSourceReadError when a file cannot be read.\n\nhscaffold.extension.registry.source.source.PackSource (changed, signatures unchanged)\n  new attribute layout: PackLayout, built in __init__\n  _fetch: for PackKind.SKILL, HOOK and MCP_SERVER, runs self.layout.check(kind, folder, self.store.files(folder)) and then self.manifests.ensure_neutral(folder, self.store.files(folder)), as it does for WORKFLOW, before the preview is described. So preview() raises SEPackSourceLayoutError and SEPackSourceNotNeutralError for those kinds, and removes its checkout.\n\nhscaffold.extension.registry.source.skill.skill\n  class PackSkillFile\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None   # hscaffold.core.skill.pack.pack.SkillPackFile\n    def names(self, folder: Path) -> List[str]                 # the sorted names of the skills/<name>/ folders\n    def read(self, folder: Path) -> List[SkillDefinition]      # each skills/<name>/SKILL.md parsed with SkillPackFile.parse(name, text)\n  Raises SEPackSourceContentError when there is no skill, a SKILL.md is unreadable or invalid (SESkillPackInvalid caught), or its front matter name differs from its folder.\n\nhscaffold.extension.registry.source.hook.hook\n  class PackHookFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackHooks      # folder / PackHooks.FILE_NAME read with yaml.safe_load; raises SEPackSourceContentError when it is missing, unreadable, not YAML, not a mapping or an invalid model, naming the field\n\nhscaffold.extension.registry.source.server.server\n  class PackServerFile\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def read(self, folder: Path) -> PackServers    # folder / PackServers.FILE_NAME, same rules\n\nhscaffold.extension.registry.source.clash.clash\n  class PackClash\n    RESERVED_PREFIX: ClassVar[str] = \"hscaffold\"\n    ENGINE_EXECUTABLE: ClassVar[str] = \"hscaffold\"\n    def __init__(self, skills: Optional[SkillPackFile] = None, logger: Optional[Logger] = None) -> None\n    def reserved(self) -> List[str]        # sorted: the names of the shipped skill pack (SkillPackFile.names()) and the values of HookName (hscaffold.model.module.rule.hook.enums.HookName)\n    def check_skills(self, skills: Sequence[SkillDefinition]) -> None\n    def check_hooks(self, hooks: PackHooks) -> None\n    def check_servers(self, servers: PackServers) -> None\n  A name in reserved(), or one that starts with RESERVED_PREFIX, clashes. A hook whose executable (PackHookEntry.executable) is ENGINE_EXECUTABLE would replace or disable a guard, and clashes. Each check raises SEPackSourceClashError naming the item and the clash. No hook runs before a guard, because the renders append pack hooks after the harness's own.\n\nhscaffold.extension.registry.source.content.content\n  class PackContentFile\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, layout: Optional[PackLayout] = None, manifests: Optional[PackManifestFile] = None, skills: Optional[PackSkillFile] = None, hooks: Optional[PackHookFile] = None, servers: Optional[PackServerFile] = None, clash: Optional[PackClash] = None, logger: Optional[Logger] = None) -> None\n    def read(self, pin: PackPin, folder: Path, names: Sequence[str]) -> PackContent\n  read refuses a pin of a kind outside KINDS (SEPackSourceContentError). Then it runs layout.check(pin.kind, folder, names) and manifests.ensure_neutral(folder, list(names)), reads the file of the kind, runs the clash check of the kind, and returns PackContent(pin=pin, skills|hooks|servers=...). It raises SEPackSourceLayoutError, SEPackSourceNotNeutralError, SEPackSourceContentError, SEPackSourceClashError and SEPackSourceReadError.\n\nModels used (hscaffold.model.extension.registry.source): enums.PackKind (HOOK = \"hook\", MCP_SERVER = \"mcp-server\", SKILL = \"skill\"); hook.hook.PackHooks; hook.entry.entry.PackHookEntry (name, event, matcher, command, timeout_s, executable); server.server.PackServers; server.entry.entry.PackServerEntry (name, command, args, url, env, tools); content.content.PackContent (pin, skills, hooks, servers); pin.pin.PackPin. Prerequisites: PackManifestFile(vendors: Optional[VendorCatalog] = None, logger=None).ensure_neutral(folder, names) and PackStore.files (T9.41).",
    "wave": 4,
    "adopted": [
      "src/hscaffold/extension/registry/source/content/document/__init__.py",
      "src/hscaffold/extension/registry/source/content/document/document.py"
    ]
  },
  {
    "id": "K10",
    "title": "Engine renders of pinned skill, hook and MCP-server packs, and AdapterFileRender",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/managed/pack/__init__.py",
      "src/hscaffold/engine/managed/pack/pack.py",
      "src/hscaffold/engine/managed/pack/skill/__init__.py",
      "src/hscaffold/engine/managed/pack/skill/skill.py",
      "src/hscaffold/engine/managed/pack/hook/__init__.py",
      "src/hscaffold/engine/managed/pack/hook/hook.py",
      "src/hscaffold/engine/managed/pack/server/__init__.py",
      "src/hscaffold/engine/managed/pack/server/server.py",
      "src/hscaffold/engine/managed/render/render.py"
    ],
    "brief": "Implement PinnedPacks, PackSkillRender, PackHookRender and PackServerRender, and extend AdapterFileRender with `packs`, `files()` and `lacks()`, as the interface pins them. The tests of `tests/engine/managed/pack/`, `tests/engine/managed/render/pack/` (K03) and `tests/contract/ai/content/` (K06) must pass. Specifications:\n\n- REQ-T01-12 criteria 2 to 4: each chosen adapter writes the pack into its tool's files (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md).\n- The skills folder (REQ-T13-09, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).\n- A missing hook event is a reported lack (REQ-T05-07, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n- MCP files are merged key by key (REQ-T07-11, docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-11-every-mcp-file-is-merged-key-by-key-toml-included.md).\n- MCP servers are checked before they are written (REQ-T13-14, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md).\n- The adapter design: docs/technical/interfaces/ai-tool.md#command-skills (read only, held by another ticket).\n\n**Do not change any adapter file**: `extension/adapter/ai/tool.py`, `hook.py`, `claude/`, `codex/` and `gemini/` stay as develop has them. Render only through what the adapters expose: `target_path`, `key_managed_paths`, `hook_mapping().hook_event`, `TOOL_NAMES`, `CAPABILITIES`, `scope(...)` and `finish_file`.\n\nFill the two SURFACES tables from the repository, and invent no fact (TKT-8):\n\n- **PackHookRender.SURFACES:** take each tool's hook file path and its shape from the hook templates of `src/hscaffold/conf/templates/adapter/ai/*/` and the template entries of `src/hscaffold/conf/app.yaml`. Antigravity, Claude and Gemini are nested; the Codex `hooks.json` is flat. Take the time-out key and its unit only where docs/technical/interfaces/ai-tool.md or a template of the repository states them. Otherwise leave the key None, so the hook is a reported lack, and record it as an assumption in your report.\n- **PackServerRender.SURFACES:** cover every path of `key-managed-files` that has a servers key. Take the environment reference form from the `environment-reference` pattern of `mcp-check` (`${NAME}`, and `{env:NAME}` for opencode.json). `opencode.json` is COMBINED, as its template shows.\n\nAll of these are ClassVar constants, since this task changes neither `conf/README.md` nor `app.yaml`.\n\nKeep AdapterFileRender's existing behaviour for every non-pack file. Its `__init__` keeps the logger as the last argument. Follow AGENT.md:\n\n- one class per file, and logs at each level that applies;\n- never log a file's content or an env value;\n- Google docstrings with Raises;\n- `match` on the enums;\n- similar logic written once.\n\nInterface (the tests and the code meet on it): hscaffold.engine.managed.pack.pack\n  class PinnedPacks\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None\n    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached\n    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]\n    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]\n    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]\n  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.\n\nhscaffold.engine.managed.pack.skill.skill\n  class PackSkillRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-skill\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]\n    def text(self, spec: FileSpec) -> Optional[str]\n  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f\"pack-skill/{pin.name}/{skill.name}\"; template_version f\"{pin.version}+{pin.hash}\" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.\n\nhscaffold.engine.managed.pack.hook.hook\n  class PackHookRender\n    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}\n    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)\n    MATCHER_SEPARATOR: ClassVar[str] = \"|\"\n    EVERY_TOOL: ClassVar[str] = \"*\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def surface(self, adapter: AiToolAdapter) -> Optional[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n    def lacks(self, adapter: AiToolAdapter) -> List[Lack]\n  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the \"hooks\" key, after the harness's own entries. NESTED entry: {\"matcher\": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, \"hooks\": [{\"type\": \"command\", \"command\": hook.command, <time-out key>: hook.timeout_s * scale}]}. FLAT entry: {\"command\": hook.command, <time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.\n\nhscaffold.engine.managed.pack.server.server\n  class PackServerRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-server\"\n    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as (\"${\", \"}\") or (\"{env:\", \"}\")\n    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None\n    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode(\"utf-8\")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.\n\nhscaffold.engine.managed.render.render.AdapterFileRender (changed)\n  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it\n  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f\"pack-server/{path}\") for each PackServerRender.paths path not already listed; each path once\n  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file\n  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)\n\nRelies on these T9.47 pieces:\n- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.\n- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.\n- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.\n- The errors in hscaffold.extension.registry.source.exception.\n- These models of hscaffold.model.extension.registry.source:\n  - enums.PackKind: SKILL \"skill\", HOOK \"hook\", MCP_SERVER \"mcp-server\".\n  - content.content.PackContent.\n  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).\n  - hook.enums: PackHookEvent and PackHookShape.\n  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.\n  - server.enums.PackServerShape.\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.\n\nPrerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).",
    "done_when": "`uv run pytest tests/engine/managed -n 2` and `uv run pytest tests/contract/ai/content -n 2` pass, the existing `uv run pytest tests/module/lifecycle/upgrade tests/module/setup -n 2` still pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/engine/managed` and `uv run mypy src` report no error in this task's files.",
    "interface": "hscaffold.engine.managed.pack.pack\n  class PinnedPacks\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, logger: Optional[Logger] = None) -> None\n    def contents(self) -> List[PackContent]       # the pins of source.pinned() whose kind is in PackContentFile.KINDS, in lock order, each read with content.read(pin, source.store.folder(pin.kind, pin.name), source.store.files(that folder)); read once, then cached\n    def skills(self) -> List[Tuple[PackPin, SkillDefinition]]\n    def hooks(self) -> List[Tuple[PackPin, PackHookEntry]]\n    def servers(self) -> List[Tuple[PackPin, PackServerEntry]]\n  Raises what PackSource.pinned and PackContentFile.read raise. Runs no Git and no network.\n\nhscaffold.engine.managed.pack.skill.skill\n  class PackSkillRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-skill\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def files(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[FileSpec]\n    def text(self, spec: FileSpec) -> Optional[str]\n  files: for an adapter with AdapterCapability.SKILLS whose scope holds FileKind.SKILL, one FileSpec per pinned skill: kind FileKind.SKILL; path adapter.target_path(FileKind.SKILL, skill.name, scope); template f\"pack-skill/{pin.name}/{skill.name}\"; template_version f\"{pin.version}+{pin.hash}\" (or the closest form FileSpec accepts, recorded as an assumption); repository_only False. Otherwise []. text: for a pack-skill spec, the skill's SKILL.md text (front matter name and description, then the body); None for any other spec.\n\nhscaffold.engine.managed.pack.hook.hook\n  class PackHookRender\n    EVENT_HOOKS: ClassVar[Dict[PackHookEvent, HookName]] = {PackHookEvent.BEFORE_TOOL: HookName.GUARD_GIT, PackHookEvent.AFTER_EDIT: HookName.FORMAT_EDITED, PackHookEvent.AGENT_END: HookName.CHECK_TOUCHED, PackHookEvent.SESSION_START: HookName.SYNC_BRANCHES}\n    SURFACES: ClassVar[Dict[str, Tuple[str, PackHookShape, Optional[str], int]]]   # adapter ID -> (hook file path relative to the scope root, shape, time-out key or None, time-out scale: 1 for seconds, 1000 for milliseconds)\n    MATCHER_SEPARATOR: ClassVar[str] = \"|\"\n    EVERY_TOOL: ClassVar[str] = \"*\"\n    def __init__(self, packs: PinnedPacks, logger: Optional[Logger] = None) -> None\n    def surface(self, adapter: AiToolAdapter) -> Optional[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n    def lacks(self, adapter: AiToolAdapter) -> List[Lack]\n  The tool event of a hook is adapter.hook_mapping().hook_event(EVENT_HOOKS[hook.event]).event. A hook is not written, and is a reported Lack(capability=AdapterCapability.HOOKS, replacement=..., message=... naming the pack, the hook and the tool), when: the adapter has no hook_mapping(); it has no SURFACES entry; hook_event gives a Lack; the surface has no time-out key; or the shape is FLAT and the hook has a matcher. apply applies only when path is the adapter's surface. It parses the JSON text and appends each written hook, in lock order then file order, at the end of the list of its tool event under the \"hooks\" key, after the harness's own entries. NESTED entry: {\"matcher\": the adapter's TOOL_NAMES of the matcher's tools joined by MATCHER_SEPARATOR, or EVERY_TOOL for an empty matcher, \"hooks\": [{\"type\": \"command\", \"command\": hook.command, <time-out key>: hook.timeout_s * scale}]}. FLAT entry: {\"command\": hook.command, <time-out key>: hook.timeout_s * scale}. Any other path, or no hook to write, returns text unchanged. The text written keeps the indent of SettingsFile.INDENT.\n\nhscaffold.engine.managed.pack.server.server\n  class PackServerRender\n    TEMPLATE_PREFIX: ClassVar[str] = \"pack-server\"\n    SURFACES: ClassVar[Dict[str, Tuple[PackServerShape, str, str]]]   # MCP file path, as key-managed-files of app.yaml lists it -> (entry shape, environment reference prefix, suffix), such as (\"${\", \"}\") or (\"{env:\", \"}\")\n    def __init__(self, packs: PinnedPacks, key_files: Optional[KeyManagedFile] = None, logger: Optional[Logger] = None) -> None\n    def paths(self, adapter: AiToolAdapter, scope: AiToolScope) -> List[str]\n    def apply(self, adapter: AiToolAdapter, path: str, text: str) -> str\n  paths: the paths of adapter.key_managed_paths(scope) whose SettingsSpec (key_files.spec(path)) has a servers key, sorted. apply, for such a path: parses text with key_files.part(path, text.encode(\"utf-8\")) and sets data[servers key][server.name] for each pinned server. STANDARD entry: command and args, or url; env as {NAME: prefix + NAME + suffix}. COMBINED entry: the form that file uses (a command list holding the command then its args, its environment and its type), as the tool's MCP template writes it. It adds the spec's tool-list key holding server.tools when the spec has one and the server names tools, and returns the text through key_files.handler(path).to_text. Other paths return text unchanged. The existing KeyManagedFile.write then merges the entry into the team's file key by key, and McpServerCheck checks it in Generation.\n\nhscaffold.engine.managed.render.render.AdapterFileRender (changed)\n  def __init__(self, scope_root: Path, agents: Optional[AgentPackResolver] = None, neutral: Optional[NeutralOverride] = None, packs: Optional[PinnedPacks] = None, logger: Optional[Logger] = None) -> None   # packs defaults to PinnedPacks(scope_root); builds skills: PackSkillRender, hooks: PackHookRender and servers: PackServerRender on it\n  def files(self, adapter: AiToolAdapter, config: HarnessConfig, scope: AiToolScope) -> List[FileSpec]   # adapter.files(config, scope), then PackSkillRender.files, then a FileSpec (template f\"pack-server/{path}\") for each PackServerRender.paths path not already listed; each path once\n  def render(self, adapter: AiToolAdapter, spec: FileSpec, templates: Sequence[Template], config: HarnessConfig) -> str   # signature unchanged: a pack-skill spec is written from PackSkillRender.text, and a pack-server spec starts from an empty document of its format; every text then goes through hooks.apply and servers.apply before adapter.finish_file\n  def lacks(self, adapter: AiToolAdapter) -> List[Lack]     # PackHookRender.lacks(adapter)\n\nRelies on these T9.47 pieces:\n- PackContentFile (hscaffold.extension.registry.source.content.content), with KINDS and read(pin, folder, names) -> PackContent.\n- PackSource.preview raising SEPackSourceLayoutError for a script, a binary or a file outside the layout, and SEPackSourceNotNeutralError for a vendor word, for the three kinds.\n- PackClash raising SEPackSourceClashError for a hook whose executable is hscaffold.\n- The errors in hscaffold.extension.registry.source.exception.\n- These models of hscaffold.model.extension.registry.source:\n  - enums.PackKind: SKILL \"skill\", HOOK \"hook\", MCP_SERVER \"mcp-server\".\n  - content.content.PackContent.\n  - hook.entry.entry.PackHookEntry, with name, event, matcher: List[AgentTool], command and timeout_s (alias timeout-s).\n  - hook.enums: PackHookEvent and PackHookShape.\n  - server.entry.entry.PackServerEntry, with name, command, args, url, env (names) and tools.\n  - server.enums.PackServerShape.\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [...]} and servers.yaml {servers: [...]}.\n\nPrerequisites: PackSource.preview, install and pinned and PackStore (T9.41); KeyManagedFile.spec, part and handler (T9.39); AiToolAdapter.target_path, key_managed_paths, hook_mapping and TOOL_NAMES; HookMapping.hook_event(name) -> Union[HookWiring, Lack]; Lack (hscaffold.model.extension.adapter.ai.lack.lack).",
    "wave": 5
  },
  {
    "id": "K11",
    "title": "The pack scan shown and asked about in the preview",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/engine/managed/generation/scan/pack/__init__.py",
      "src/hscaffold/engine/managed/generation/scan/pack/pack.py"
    ],
    "brief": "Implement PackScan as the interface pins it, so that `tests/engine/managed/generation/scan/pack/` (K04) passes. Every skill, hook and server of a pack is scanned for the commands it runs, the network it reaches and the secrets it holds. The findings are shown in the preview and asked about, and nothing is written until the person confirms. Specifications:\n\n- REQ-T01-12 criterion 5 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);\n- REQ-T13-14 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-14-mcp-servers-are-checked-before-they-are-written.md);\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md);\n- the security budget (docs/specs/05-non-functional/security.md#measure: no secret in output, logs or files).\n\nReuse SafetyScan (`scan`, `display` and its question model) and McpServerCheck (`check`, `display`) of `src/hscaffold/engine/managed/generation/scan/` as they are: do not change `scan.py` or `mcp/`. Ask through the console's prompts as SafetyScan.review does. With no terminal, `review` returns False and nothing is written: the conservative option, recorded in TICKET.md. Follow AGENT.md logging, docstrings, file shape and messages, and never log or print an env value or a secret.\n\nInterface (the tests and the code meet on it): hscaffold.engine.managed.generation.scan.pack.pack\n  class PackScan\n    HOOK_FILE: ClassVar[str] = \"hooks.yaml\"\n    SERVER_FILE: ClassVar[str] = \"servers.yaml\"\n    QUESTION: ClassVar[str]          # the question asked about each finding\n    def __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, content: PackContent) -> List[SafetyScanFinding]\n    def server_findings(self, content: PackContent) -> List[McpFinding]\n    def review(self, content: PackContent) -> bool\n  findings: SafetyScan.scan(path, text) over each skill's SKILL.md text (path f\"skills/{skill.name}/SKILL.md\") and each hook's command (path f\"hooks.yaml#{hook.name}\"), against the scan-patterns catalogue: the commands it runs, the network it reaches, the secrets it holds.\n  server_findings: McpServerCheck.check on each server as an McpServer(name=server.name, path=\"servers.yaml\", command, args, env={NAME: \"${NAME}\"}, url, enabled_tools=server.tools). A literal credential raises SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception), as McpServerCheck does.\n  review: shows every finding (a scan finding as the SafetyScanQuestion SafetyScan.display prints, a server through McpServerCheck.display) and asks once per finding through the console. Returns True when there is no finding or each one is accepted. Returns False when one is declined, or when there is no terminal to ask (nothing is then written). No secret or env value is ever logged or shown.\n\nTypes: TerminalConsole (hscaffold.core.terminal.output.console.console); SafetyScan (hscaffold.engine.managed.generation.scan.scan); SafetyScanFinding (hscaffold.model.engine.managed.safety.scan.finding.finding); McpServerCheck (hscaffold.engine.managed.generation.scan.mcp.mcp); McpFinding (hscaffold.model.engine.managed.safety.mcp.finding.finding); McpServer (hscaffold.model.engine.managed.safety.mcp.server.server). PackContent (hscaffold.model.extension.registry.source.content.content) has pin: PackPin, skills: List[SkillDefinition], hooks: List[PackHookEntry] (name, event, matcher, command, timeout_s) and servers: List[PackServerEntry] (name, command, args, url, env names, tools).",
    "done_when": "`uv run pytest tests/engine/managed/generation/scan -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/engine/managed/generation/scan/pack` and `uv run mypy src` report no error in this task's files.",
    "interface": "hscaffold.engine.managed.generation.scan.pack.pack\n  class PackScan\n    HOOK_FILE: ClassVar[str] = \"hooks.yaml\"\n    SERVER_FILE: ClassVar[str] = \"servers.yaml\"\n    QUESTION: ClassVar[str]          # the question asked about each finding\n    def __init__(self, console: Optional[TerminalConsole] = None, scan: Optional[SafetyScan] = None, mcp_check: Optional[McpServerCheck] = None, logger: Optional[Logger] = None) -> None\n    def findings(self, content: PackContent) -> List[SafetyScanFinding]\n    def server_findings(self, content: PackContent) -> List[McpFinding]\n    def review(self, content: PackContent) -> bool\n  findings: SafetyScan.scan(path, text) over each skill's SKILL.md text (path f\"skills/{skill.name}/SKILL.md\") and each hook's command (path f\"hooks.yaml#{hook.name}\"), against the scan-patterns catalogue: the commands it runs, the network it reaches, the secrets it holds.\n  server_findings: McpServerCheck.check on each server as an McpServer(name=server.name, path=\"servers.yaml\", command, args, env={NAME: \"${NAME}\"}, url, enabled_tools=server.tools). A literal credential raises SEMcpServerCredentialRefused (hscaffold.engine.managed.generation.scan.mcp.exception), as McpServerCheck does.\n  review: shows every finding (a scan finding as the SafetyScanQuestion SafetyScan.display prints, a server through McpServerCheck.display) and asks once per finding through the console. Returns True when there is no finding or each one is accepted. Returns False when one is declined, or when there is no terminal to ask (nothing is then written). No secret or env value is ever logged or shown.\n\nTypes: TerminalConsole (hscaffold.core.terminal.output.console.console); SafetyScan (hscaffold.engine.managed.generation.scan.scan); SafetyScanFinding (hscaffold.model.engine.managed.safety.scan.finding.finding); McpServerCheck (hscaffold.engine.managed.generation.scan.mcp.mcp); McpFinding (hscaffold.model.engine.managed.safety.mcp.finding.finding); McpServer (hscaffold.model.engine.managed.safety.mcp.server.server). PackContent (hscaffold.model.extension.registry.source.content.content) has pin: PackPin, skills: List[SkillDefinition], hooks: List[PackHookEntry] (name, event, matcher, command, timeout_s) and servers: List[PackServerEntry] (name, command, args, url, env names, tools).",
    "wave": 5
  },
  {
    "id": "K12",
    "title": "PackInstall: add, update and remove a skill, hook or MCP-server pack",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K09",
      "K11"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/pack/__init__.py",
      "src/hscaffold/module/lifecycle/pack/install/__init__.py",
      "src/hscaffold/module/lifecycle/pack/install/install.py"
    ],
    "brief": "Implement PackInstall of the interface, so that `tests/module/lifecycle/pack/` (K05) passes. It installs a skill, hook or MCP-server pack through the mechanism of REQ-T01-07: preview, scan, confirmation, then pin in the lock and place in the store. Specifications:\n\n- REQ-T01-12 criteria 1, 3, 5 and 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md);\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md);\n- BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md);\n- E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).\n\nModel it on `src/hscaffold/module/rule/pack/install/install.py` (RulePackInstall), read only: its preview display, its confirmation, the typed name of an unsigned pack, and the checkout discarded in a `finally`. Build the LifecycleFlow base as that flow and Doctor do. Rendering is left to `hscaffold upgrade`, as for rule packs.\n\n- A hook whose command is not installed on the machine is refused (`shutil.which`).\n- With `assume_yes`, the write is confirmed but a finding never is: the most conservative option, recorded in TICKET.md.\n\nDo not change `harness.yaml`'s `packs` model: `model/core/config/README.md` is outside this ticket's files, so the pins are recorded in the lock only (recorded assumption, follow-up).\n\nFollow AGENT.md:\n\n- async methods after sync ones;\n- logs at each level that applies;\n- Google docstrings with Returns and Raises;\n- `match` on PackKind;\n- the messages skill's sentence rules.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "done_when": "`uv run pytest tests/module/lifecycle/pack -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/lifecycle/pack` and `uv run mypy src` report no error in this task's files.",
    "interface": "hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "wave": 6
  },
  {
    "id": "K14",
    "title": "The upgrade renders the pinned packs and reports their hook lacks",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/upgrade/render/render.py",
      "src/hscaffold/module/lifecycle/upgrade/upgrade.py"
    ],
    "brief": "Make `hscaffold upgrade` render the pinned skill, hook and MCP-server packs into every chosen adapter, so that `tests/module/lifecycle/upgrade/pack/` (K05) passes and the existing upgrade tests still pass.\n\n- Where the upgrade builds each adapter's file list with `adapter.files(config, scope)`, use `AdapterFileRender.files(adapter, config, scope)` of the render the upgrade already holds (`module/lifecycle/upgrade/render/render.py` builds `AdapterFileRender(scope_root)`).\n- Report `AdapterFileRender.lacks(adapter)` once per adapter, the way the upgrade reports an adapter's other lacks.\n- The written files go through Generation as before, so the existing SafetyScan and McpServerCheck scan the skills, hooks and servers before they are written.\n\nSpecifications:\n\n- REQ-T01-12 criteria 2 to 5 and its measure (no skill, hook or server written for one tool only when several are chosen) (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- REQ-T13-09 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md).\n\nDo not change `module/setup/`: its README is outside this ticket's files, so `init` gets pack skills through a later upgrade (recorded assumption). Public signatures stay unchanged. Follow AGENT.md.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "done_when": "`uv run pytest tests/module/lifecycle/upgrade -n 2` passes, including `tests/module/lifecycle/upgrade/pack/`, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/lifecycle/upgrade` and `uv run mypy src` report no error in this task's files.",
    "interface": "hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "wave": 6
  },
  {
    "id": "K13",
    "title": "The hscaffold pack command",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/command/pack.py",
      "src/hscaffold/command/hscaffold.py"
    ],
    "brief": "Implement PackCommand of the interface, `hscaffold pack add|update|remove <kind>`, and register it in `src/hscaffold/command/hscaffold.py` beside WorkflowCommand, so that `tests/command/test_pack.py` (K05) passes. This is the `pack add` of REQ-T01-12 criterion 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md) and UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).\n\nModel it on `src/hscaffold/command/rule/pack.py` (RulePackCommand), read only. A command class holds no logic (no branch, loop, `try`, `with` or comprehension) and only calls PackInstall. Typer is imported only in `command/`. Nothing reads `sys.argv`. Follow AGENT.md, Reversed and Typing: `Annotated` arguments, every signature annotated, Google docstrings.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "done_when": "`uv run pytest tests/command/test_pack.py -n 2` passes, the existing `uv run pytest tests/command -n 2` still passes, `uv run pytest tests/convention -n 2` passes (command-logic, command-line-library), and `uv run ruff check src/hscaffold/command` and `uv run mypy src` report no error in this task's files.",
    "interface": "hscaffold.module.lifecycle.pack.install.install\n  class PackInstall(LifecycleFlow)    # hscaffold.module.lifecycle.flow.LifecycleFlow; the base is built as RulePackInstall and Doctor build theirs\n    COMMAND: ClassVar[str] = \"pack\"\n    KINDS: ClassVar[Tuple[PackKind, ...]] = (PackKind.HOOK, PackKind.MCP_SERVER, PackKind.SKILL)\n    def __init__(self, root: Path, source: Optional[PackSource] = None, content: Optional[PackContentFile] = None, scan: Optional[PackScan] = None, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None\n    def remove(self, kind: PackKind, name: str, assume_yes: bool = False) -> ExitCode\n    async def add(self, kind: PackKind, source: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n    async def update(self, kind: PackKind, name: str, version: Optional[str] = None, assume_yes: bool = False) -> ExitCode\n  add and update:\n  - refuse a kind outside KINDS (ExitCode.FAILURE, nothing fetched);\n  - preview with PackSource.preview(kind, source, version, config.packs.index if config.packs else []); update previews from the source of the pin in force;\n  - read the checkout with PackContentFile.read(preview.pin, preview.checkout, preview.files);\n  - refuse a hook whose PackHookEntry.executable is not installed (shutil.which is None): ExitCode.FAILURE, naming the hook, nothing written;\n  - show the preview (kind, name, version, signature, licence, files), then PackScan.review(content);\n  - write nothing unless review returns True and the person confirms the write (ConfirmPrompt); assume_yes confirms the write, but never answers a finding;\n  - install with PackSource.install(preview, trusted_name), the name of an unsigned pack typed by the person;\n  - print a DONE line, then NEXT_STEP \"Run hscaffold upgrade to render the pack for each AI tool.\";\n  - always discard the checkout.\n  Returns ExitCode.SUCCESS when the pack is installed, declined or already at the version. Returns ExitCode.FAILURE when nothing was written for want of an answer, a refused kind or a missing command. The SEPackSource errors (hscaffold.extension.registry.source.exception) and SEMcpServerCredentialRefused propagate, and nothing is written.\n  remove: PackSource.remove(kind, name) after the person confirms (assume_yes skips the question). Returns ExitCode.SUCCESS, or ExitCode.FAILURE for a kind outside KINDS.\n  ExitCode: hscaffold.core.exception.enums.ExitCode.\n\nhscaffold.command.pack\n  class PackCommand(LifecycleCommand)  # hscaffold.command.lifecycle.lifecycle.LifecycleCommand; holds no logic\n    NAME: ClassVar[str] = \"pack\"\n    HELP: ClassVar[str]; ADD_HELP: ClassVar[str]; UPDATE_HELP: ClassVar[str]; REMOVE_HELP: ClassVar[str]; KIND_HELP: ClassVar[str]; SOURCE_HELP: ClassVar[str]; PACK_NAME_HELP: ClassVar[str]; VERSION_HELP: ClassVar[str]; YES_HELP: ClassVar[str]\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def callback(self) -> Callable[..., None]           # the bound add\n    def register(self, app: typer.Typer) -> None        # the group \"pack\" with add, update and remove\n    def add(self, ctx: typer.Context, kind: PackKind, source: str, version: Optional[str] = None, yes: bool = False) -> None      # arguments KIND and SOURCE, options --version and --yes; code = asyncio.run(PackInstall(self._roots().project).add(kind, source, version, yes)); self._leave(ctx, code)\n    def update(self, ctx: typer.Context, kind: PackKind, name: str, version: Optional[str] = None, yes: bool = False) -> None\n    def remove(self, ctx: typer.Context, kind: PackKind, name: str, yes: bool = False) -> None\n  hscaffold.command.hscaffold registers PackCommand().register(app) beside WorkflowCommand: `hscaffold pack add skill <source>`.\n\nhscaffold.module.lifecycle.upgrade (changed, public signatures unchanged)\n  The files of each adapter and scope come from AdapterFileRender.files(adapter, config, scope) instead of adapter.files(config, scope). So pinned skills, hooks and servers are rendered and written through Generation, which scans them with SafetyScan and McpServerCheck before they are written. AdapterFileRender.lacks(adapter) is reported once per adapter, the way the upgrade reports an adapter's other lacks.\n\nRelies on:\n- PackSource (T9.41).\n- PackContentFile.read(pin, folder, names) -> PackContent (hscaffold.extension.registry.source.content.content).\n- PackScan.review(content) -> bool (hscaffold.engine.managed.generation.scan.pack.pack).\n- AdapterFileRender.files(adapter, config, scope) -> List[FileSpec] and AdapterFileRender.lacks(adapter) -> List[Lack] (hscaffold.engine.managed.render.render).\n- PackKind.HOOK (\"hook\"), MCP_SERVER (\"mcp-server\") and SKILL (\"skill\") (hscaffold.model.extension.registry.source.enums).\n- Pack files: skills/<name>/SKILL.md, hooks.yaml {hooks: [{name, event, matcher, command, timeout-s}]} and servers.yaml {servers: [{name, command, args, url, env, tools}]}.",
    "wave": 7
  },
  {
    "id": "K15",
    "title": "READMEs of the registry, the managed engine and the lifecycle module",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K09",
      "K10",
      "K11",
      "K12",
      "K13",
      "K14"
    ],
    "files": [
      "src/hscaffold/extension/registry/README.md",
      "src/hscaffold/engine/managed/README.md",
      "src/hscaffold/module/lifecycle/README.md"
    ],
    "brief": "Update the READMEs of the three non-container folders whose code this ticket changes (TKT-29), in the shape the `readme` skill gives (`.claude/skills/readme/`): the root README's header, the sections in order, prose on how it works, and a Mermaid diagram. Do not draw any graph or touch any `.graphify/` folder: graphs are drawn when the phase ends.\n\n- `src/hscaffold/extension/registry/README.md`: the three new data kinds `skill`, `hook` and `mcp-server`, their pack layout (`skills/<name>/SKILL.md`, `hooks.yaml`, `servers.yaml`), and the refusals: PackLayout for a script, a binary or a file outside the layout, the neutral check, and PackClash for a guard clash. Then PackContentFile, and the flow from preview to PackContent.\n- `src/hscaffold/engine/managed/README.md`:\n  - PinnedPacks and the three renders: a skill into the skills folder of each tool, a hook after the guards or a reported lack, a server merged key by key into each MCP file;\n  - AdapterFileRender.files and lacks;\n  - PackScan in `generation/scan/pack/`.\n- `src/hscaffold/module/lifecycle/README.md`: PackInstall (`hscaffold pack add|update|remove <kind>`), its preview, the questions about the scan findings, nothing written before the confirmation, and the upgrade that renders the pinned packs.\n\nSpecifications to cite by ID and relative link:\n\n- REQ-T01-12 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md);\n- REQ-T01-07 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-07-packs-from-a-git-repository-versioned-signed-and-pinned.md);\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md);\n- REQ-T08-06 (docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-06-skills-and-hooks-scanned-before-they-are-written.md);\n- UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md).\n\nWrite in plain British English, with no em dash. Do not change the container READMEs (`src/hscaffold/README.md`, `engine/`, `extension/`, `module/`, `model/`, `command/`) nor `docs/technical/`: if a container's text must change, report it in `blocked_by`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/registry`, `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` print nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K16",
    "title": "Document hscaffold pack in the user manual",
    "agent": "doc-writer",
    "depends_on": [
      "K13"
    ],
    "files": [
      "docs/manual/f03-harness-lifecycle.md"
    ],
    "brief": "Document the new `hscaffold pack` group in the user manual, so that `tests/layout/documentation/manual/help/test_coverage.py` passes. In docs/manual/f03-harness-lifecycle.md, under \"## Manage the workflow packs\", after the `hscaffold workflow` part, add the packs of skills, hooks and MCP servers: `hscaffold pack add <KIND> <SOURCE>`, `hscaffold pack update <KIND> <NAME>` and `hscaffold pack remove <KIND> <NAME>`, each with every option its help lists (`--version`, `--yes`, `--help`), written in the page's own shape (a console block of the command, then the \"In a terminal\" note). Say that each writes only after its preview, scan and the person's confirmation unless `--yes` is given. Read the options from `src/hscaffold/command/pack.py` (K13) and quote no output the command does not print: run it on the page's sample project to copy its real output. Specifications: REQ-T01-12 criterion 8 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-12-pack-kinds-for-skills-hooks-and-mcp-servers.md), UC-F3-09 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-09-install-a-pack-from-a-git-repository.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md).",
    "done_when": "`uv run pytest tests/layout/documentation/manual -n 2` passes, and the section links UC-F3-09.",
    "interface": "",
    "wave": 8
  }
]
```

</details>
