# 🎫 T9.50: Writing Claude Code runs in the tool's sandbox

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T13-15](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [📌 REQ-T05-07: What a tool lacks is degraded and reported, never silently dropped](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md)
- [📌 REQ-T06-27: Each step records what shaped its agent](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)
- [📌 REQ-T13-04: Personal settings are never written into the project](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md)
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md)
- [AI coding tool interface](../../technical/interfaces/ai-tool.md#lacks)
- [Configuration](../../technical/configuration.md#orchestrator)
- [🖥️ S-F3-02: Doctor report](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.50 turns on Claude Code's own Bash sandbox for each writing agent run (REQ-T13-15, D61). Tests come first in seven test-writer tasks (K01 to K07), then the code layer by layer:
- **Models:** a new `SandboxPolicy` model and `AgentRequest.sandbox` (K09), the `orchestrator.sandbox: required` key (K10), and a catalogue of the Git hosts' network hosts (K14).
- **Packs:** a new `LanguagePack.package_indexes()` operation, with its data in `app.yaml` (K08, K11).
- **Claude adapter:** a new `ClaudeCodeSandbox` class works out whether the sandbox can run, the `--settings` JSON, the lack, the refusal when the sandbox is required, and whether the person's own sessions have it on. The output reader reads a command the sandbox blocked as a hook refusal, so it reaches the journal through the existing `AgentOutput.refusals` (K12).
- **Wiring:** minimal changes in `ClaudeCodeAdapter` (K13), a `SandboxPolicyReader` that `TaskWorker` applies to each request (K15), and a doctor `SandboxCheck` (K16).
- **Documents:** the READMEs, the configuration page and the user manual (K17 to K21).

Logic is kept in new files so that the files other tickets hold change only by a few lines. The ticket still has to wait for T9.30 (`claude.py`, `orchestrator/config.py` and several READMEs) and T9.41 (`doctor.py`, `module/lifecycle/README.md`) under the start rule, because no design avoids those files.

The relayed request to claim and plan seven tickets and auto-approve the plans was addressed to the coordinator. This planner did nothing for it (TKT-19).

## 🧐 Assumptions

- REQ-T13-15 is proposed. Its "(Proposed)" values are taken as written: `--settings`, the list of package indexes in each pack's data, and the key `orchestrator.sandbox: required`.
- REQ-T13-15 says `--settings` is checked when the ticket starts. The plan checks it, and the settings keys it writes, against the vendor's documentation, and the person approves the result.
- The specifications name no other value of `orchestrator.sandbox` than `required`. An absent key is read as the default behaviour of criterion 4, and no further value is added.
- The roadmap row's paths name no language pack data (criterion 2), no journal code (criterion 5) and no user manual (criterion 6). The plan lists any file it changes outside those paths.
- S-F3-02 is listed as touched because `hscaffold doctor` prints the lack and the state of the sandbox. The specifications do not say the screen's layout changes.
- The sandbox is one more layer and replaces no guard: hooks and local MCP servers run outside it, as REQ-T13-15 says.
- Files held by other tickets cannot be avoided. The `orchestrator.sandbox` key must be a field of OrchestratorConfig (`config.py`, held by T9.30). `--settings` must be added by the Claude Code adapter (`claude.py`, T9.30). The doctor's sections are put together in `doctor.py` (T9.41). TKT-29 needs the READMEs of the folders these tasks change, and T9.30 or T9.41 hold five of them: claude, module/ticket, conf, model/core/config and module/lifecycle. The ticket therefore waits for T9.30 and T9.41 under the start rule (TKT-16). Changes in those files are kept to a few lines of wiring, and the logic is in new files.
- The sandbox settings keys are proposed in REQ-T13-15 and could not be checked against the vendor's pages during planning: `sandbox.enabled`, `sandbox.allowUnsandboxedCommands` and `sandbox.network.allowedDomains`, passed as inline JSON to `--settings`. K12 checks them against https://code.claude.com/docs/en/sandboxing before writing them and reports any difference. The person approves the result with the plan.
- Writes are limited to the worktree and the tool's temporary folder by the sandbox's default write access: the working folder, which is the request's worktree, plus the tool's temporary folder. So no filesystem key is written.
- The sandbox lack uses AdapterCapability.TOOL_LIMITS, as Codex's sandbox lack does. That capability is in AgentRun.RUN_CAPABILITIES, so the lack is reported at the start of the run through `lacks_for`. The enum file, where a new capability would go, is held by T9.30.
- `lacks()` is left unchanged, so existing reports and tests do not depend on whether bubblewrap is installed. The doctor reports a sandbox that cannot run as an INFO line through SandboxCheck, or as FAIL with `orchestrator.sandbox: required`. It also reports whether the person's own sessions have the sandbox on. INFO lines leave the exit code unchanged.
- Whether the sandbox can run is decided without starting a process: Linux needs bwrap and socat on PATH, macOS needs sandbox-exec, and any other platform (native Windows) cannot. WSL1 is not told apart from WSL2, and a sandbox that passes this check but fails at run time is not detected.
- A command blocked by the sandbox is read from the `permission_denials` entries of the Bash tool in Claude Code's JSON result, recorded as HookRefusal(hook="sandbox", tool=shell). AgentOutput.refusals already reaches the journal through StepShaping, so no journal code changes.
- The sandbox policy (hosts and the required flag) is applied to the TaskWorker runs of tickets. Other writing runs (the integrator, spec and adoption agents) still get the sandbox when it can run, but with no network host and not required. Giving them the policy is left as a follow-up.
- The Git hosts' network hosts are data in a new `sandbox` section of app.yaml: github gives github.com and api.github.com, gitlab gives gitlab.com, bitbucket gives bitbucket.org and api.bitbucket.org, plain gives none. The host name of `git.site` is added when it is set. Package indexes: Python gives pypi.org and files.pythonhosted.org, TypeScript gives registry.npmjs.org, the generic pack none.
- `HarnessConfig.orchestrator` is taken to be the OrchestratorConfig attribute, and the project's configuration to be `<root>/harness.yaml`, as LifecycleFlow.CONFIG_FILE names it. A missing harness.yaml gives an empty policy that does not require the sandbox, so existing worker tests are unchanged. An invalid one fails the task.
- REQ-T13-15's real sandboxed run, which tries to write outside the worktree and reach an unlisted host, needs a signed-in Claude Code with paid calls. It is not automated in this plan: the contract test checks the command line and the settings of a writing run and of a read-only run.
- There is no Playwright task: S-F3-02 is a terminal report, the ticket changes no front end, and TICKET.md says the screen's layout does not change.
- docs/technical/interfaces/ai-tool.md (held by T9.30) is not changed. The adapter README and docs/technical/configuration.md describe the lack and the key.
- The relayed user request (claim and plan T9.20, T9.21, T9.22, T9.23, T9.25, T9.29 and T9.50, and auto-approve the plans) was addressed to the coordinator. This planner did nothing for it beyond planning T9.50 as briefed (TKT-19).

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07) | 7 of 7 |
| 2 | [K08](#k08), [K09](#k09), [K10](#k10), [K14](#k14) | 4 of 4 |
| 3 | [K11](#k11), [K12](#k12), [K20](#k20) | 3 of 3 |
| 4 | [K13](#k13), [K15](#k15), [K16](#k16) | 3 of 3 |
| 5 | [K17](#k17), [K18](#k18), [K19](#k19), [K21](#k21) | 4 of 4 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: SandboxPolicy model and AgentRequest.sandbox | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests: orchestrator.sandbox key and SandboxRequirement enum | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests: LanguagePack.package_indexes | 🧪 test-writer | none | [K08](#k08), [K11](#k11) |
| 1 | [K04](#k04) Tests: ClaudeCodeSandbox and the sandbox refusals of the Claude output reader | 🧪 test-writer | none | [K12](#k12) |
| 1 | [K05](#k05) Tests: the sandbox in ClaudeCodeAdapter's headless command, its lacks and its settings files | 🧪 test-writer | none | [K13](#k13) |
| 1 | [K06](#k06) Tests: sandbox host catalogue, SandboxPolicyReader and TaskWorker | 🧪 test-writer | none | [K08](#k08), [K14](#k14), [K15](#k15) |
| 1 | [K07](#k07) Tests: the doctor's SandboxCheck | 🧪 test-writer | none | [K16](#k16) |
| 2 | [K08](#k08) Data: sandbox hosts and package indexes in app.yaml | 🐍 implementer | [K03](#k03), [K06](#k06) | [K11](#k11), [K20](#k20), [K15](#k15) |
| 2 | [K09](#k09) SandboxPolicy model and AgentRequest.sandbox | 🐍 implementer | [K01](#k01) | [K12](#k12), [K15](#k15) |
| 2 | [K10](#k10) orchestrator.sandbox key and SandboxRequirement enum | 🐍 implementer | [K02](#k02) | [K20](#k20), [K15](#k15), [K16](#k16) |
| 2 | [K14](#k14) SandboxHostCatalog model | 🐍 implementer | [K06](#k06) | [K15](#k15), [K18](#k18) |
| 3 | [K11](#k11) LanguagePack.package_indexes | 🐍 implementer | [K03](#k03), [K08](#k08) | [K15](#k15) |
| 3 | [K12](#k12) ClaudeCodeSandbox and the sandbox refusals of the Claude output reader | 🐍 implementer | [K04](#k04), [K09](#k09) | [K13](#k13), [K16](#k16), [K17](#k17) |
| 3 | [K20](#k20) Configuration documents: model/core/config README, conf README and configuration page | 📝 doc-writer | [K08](#k08), [K10](#k10) | none |
| 4 | [K13](#k13) ClaudeCodeAdapter passes the sandbox settings to writing runs | 🐍 implementer | [K05](#k05), [K12](#k12) | [K17](#k17) |
| 4 | [K15](#k15) SandboxPolicyReader and TaskWorker's sandboxed requests | 🐍 implementer | [K06](#k06), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14) | [K18](#k18) |
| 4 | [K16](#k16) The doctor's SandboxCheck | 🐍 implementer | [K07](#k07), [K10](#k10), [K12](#k12) | [K19](#k19), [K21](#k21) |
| 5 | [K17](#k17) README of the Claude Code adapter | 📝 doc-writer | [K12](#k12), [K13](#k13) | none |
| 5 | [K18](#k18) READMEs of module/ticket and model/module/ticket | 📝 doc-writer | [K14](#k14), [K15](#k15) | none |
| 5 | [K19](#k19) README of module/lifecycle | 📝 doc-writer | [K16](#k16) | none |
| 5 | [K21](#k21) User manual: turning on the sandbox in one's own sessions | 📝 doc-writer | [K16](#k16) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: SandboxPolicy model and AgentRequest.sandbox"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: orchestrator.sandbox key and SandboxRequirement enum"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: LanguagePack.package_indexes"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: ClaudeCodeSandbox and the sandbox refusals of the Claude output reader"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the sandbox in ClaudeCodeAdapter's headless command, its lacks and its settings files"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: sandbox host catalogue, SandboxPolicyReader and TaskWorker"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the doctor's SandboxCheck"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K08["K08 · 🐍 implementer<br/>Data: sandbox hosts and package indexes in app.yaml"]:::implementer
    K09["K09 · 🐍 implementer<br/>SandboxPolicy model and AgentRequest.sandbox"]:::implementer
    K10["K10 · 🐍 implementer<br/>orchestrator.sandbox key and SandboxRequirement enum"]:::implementer
    K14["K14 · 🐍 implementer<br/>SandboxHostCatalog model"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K11["K11 · 🐍 implementer<br/>LanguagePack.package_indexes"]:::implementer
    K12["K12 · 🐍 implementer<br/>ClaudeCodeSandbox and the sandbox refusals of the Claude output reader"]:::implementer
    K20["K20 · 📝 doc-writer<br/>Configuration documents: model/core/config README, conf README and configuration page"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>ClaudeCodeAdapter passes the sandbox settings to writing runs"]:::implementer
    K15["K15 · 🐍 implementer<br/>SandboxPolicyReader and TaskWorker's sandboxed requests"]:::implementer
    K16["K16 · 🐍 implementer<br/>The doctor's SandboxCheck"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K17["K17 · 📝 doc-writer<br/>README of the Claude Code adapter"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>READMEs of module/ticket and model/module/ticket"]:::doc_writer
    K19["K19 · 📝 doc-writer<br/>README of module/lifecycle"]:::doc_writer
    K21["K21 · 📝 doc-writer<br/>User manual: turning on the sandbox in one's own sessions"]:::doc_writer
  end
  K03 --> K08
  K06 --> K08
  K01 --> K09
  K02 --> K10
  K06 --> K14
  K03 --> K11
  K08 --> K11
  K04 --> K12
  K09 --> K12
  K08 --> K20
  K10 --> K20
  K05 --> K13
  K12 --> K13
  K06 --> K15
  K08 --> K15
  K09 --> K15
  K10 --> K15
  K11 --> K15
  K14 --> K15
  K07 --> K16
  K10 --> K16
  K12 --> K16
  K12 --> K17
  K13 --> K17
  K14 --> K18
  K15 --> K18
  K16 --> K19
  K16 --> K21
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: SandboxPolicy model and AgentRequest.sandbox

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/adapter/ai/run/sandbox/test_sandbox.py`
- `tests/model/extension/adapter/ai/run/request/test_sandbox.py`
- `tests/model/extension/adapter/ai/run/request/test_request.py`

**Done when:** `uv run pytest --collect-only -q tests/model/extension/adapter/ai/run/sandbox tests/model/extension/adapter/ai/run/request` collects the new classes, and they fail only because the SandboxPolicy module and the field do not exist yet.

**Brief:**

Write the tests of the new SandboxPolicy model and of the new sandbox field of AgentRequest, before the code (TKT-4). Apply REQ-T13-15 criteria 1, 2 and 4 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). In tests/model/extension/adapter/ai/run/sandbox/test_sandbox.py, one TestSandboxPolicy class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Cover hosts that are normalised (stripped, lower-cased, sorted, without duplicates), hosts refused (a scheme, a slash, whitespace, an empty string, a non-list) and a required value refused when it is not a bool (an int included). In tests/model/extension/adapter/ai/run/request/test_sandbox.py, one TestAgentRequestSandbox class: the default None, a SandboxPolicy kept, a dict validated into one, a bad dict and a non-mapping raising SEAgentRequestInvalidSandbox, and a round trip. Update tests/model/extension/adapter/ai/run/request/test_request.py only where a dump or the defaults now hold the sandbox key. Assert the specific exceptions. Use no mocks.

Interface (the tests and the code meet on it): src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py, module hscaffold.model.extension.adapter.ai.run.sandbox.sandbox:
class SandboxPolicy(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). The sandbox a writing agent run asks for.
- hosts: List[str] = Field(default_factory=list): the network hosts the run may reach. validate_hosts (mode="before"): None gives []; a list of strings, each stripped and lower-cased, non-empty, holding no "://", no "/" and no whitespace, returned sorted with duplicates removed; anything else raises SESandboxPolicyInvalidHosts.
- required: bool = Field(default=False): whether a writing run is refused when the sandbox cannot run. validate_required (mode="before"): None gives False; a bool as is; anything else, an int included, raises SESandboxPolicyInvalidRequired.
src/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.extension.adapter.ai.run.sandbox.exception:
- SEInvalidSandboxPolicyException(SEInvalidModelException), first in the file
- SESandboxPolicyInvalidHosts(SEInvalidSandboxPolicyException)
- SESandboxPolicyInvalidRequired(SEInvalidSandboxPolicyException)
Each is raised with two strings, the cause then the action, such as "Invalid hosts: {value!r}." then "Must be a list of host names, such as [pypi.org]."
hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest (existing, frozen, extra="forbid"), new last field:
- sandbox: Optional[SandboxPolicy] = Field(default=None): the sandbox of a writing run, None when the caller names none. validate_sandbox (mode="before"): None gives None; a SandboxPolicy as is; a dict goes through SandboxPolicy.model_validate, and its refusal (SEInvalidSandboxPolicyException or ValidationError) raises SEAgentRequestInvalidSandbox from the error; anything else raises SEAgentRequestInvalidSandbox.
- SEAgentRequestInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.extension.adapter.ai.run.request.exception.

### <a id="k02"></a>K02: Tests: orchestrator.sandbox key and SandboxRequirement enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/orchestrator/test_enums.py`
- `tests/model/core/config/orchestrator/config/test_sandbox.py`

**Done when:** `uv run pytest --collect-only -q tests/model/core/config/orchestrator/test_enums.py tests/model/core/config/orchestrator/config/test_sandbox.py` collects both classes, and they fail only because the enum and the field do not exist yet.

**Brief:**

Write the tests of the new `orchestrator.sandbox` key of harness.yaml and its enum, before the code. Apply REQ-T13-15 criteria 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and the orchestrator section of docs/technical/configuration.md. In tests/model/core/config/orchestrator/test_enums.py, one TestEnums class: SandboxRequirement has @unique, holds only REQUIRED = "required", and its values hold no underscore. In tests/model/core/config/orchestrator/config/test_sandbox.py, one TestOrchestratorConfigSandbox class covering these cases:
- the key absent gives None;
- "required" (and " required ") gives SandboxRequirement.REQUIRED;
- every other value ("optional", True, 1, a list) raises SEOrchestratorConfigInvalidSandbox;
- a dump leaves the key out while it is None and writes `sandbox: required` back unchanged;
- a section with none of the new keys dumps exactly as before (criterion 7).

Assert the specific exception.

Interface (the tests and the code meet on it): src/hscaffold/model/core/config/orchestrator/enums.py (new), module hscaffold.model.core.config.orchestrator.enums:
- @unique class SandboxRequirement(StrEnum), its members under Attributes: REQUIRED = "required".
hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) (existing), new field after credit:
- sandbox: Optional[SandboxRequirement] = Field(default=None, description="Whether a writing Claude Code run needs the sandbox, absent unless written."). Its harness.yaml key is orchestrator.sandbox.
- validate_sandbox (mode="before"): None gives None; a SandboxRequirement as is; the string "required", stripped, gives SandboxRequirement.REQUIRED; anything else raises SEOrchestratorConfigInvalidSandbox("Invalid orchestrator.sandbox: {value!r}.", "Must be required, or left out.").
- serialize_section also leaves out "sandbox" while it is None, as it does workflow, routing, throttle, hand-back-wait-s and credit.
- SEOrchestratorConfigInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.core.config.orchestrator.exception.

### <a id="k03"></a>K03: Tests: LanguagePack.package_indexes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/extension/pack/pack/test_index.py`

**Done when:** `uv run pytest --collect-only -q tests/extension/pack/pack/test_index.py` collects TestPackageIndexes, and it fails only because package_indexes and the data do not exist yet.

**Brief:**

Write the tests of the new optional pack operation package_indexes, before the code. Apply REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md): the package indexes are a list in each pack's data. tests/extension/pack/ holds five files already, so the test goes into the new sub-folder tests/extension/pack/pack/, as one TestPackageIndexes class. Cover these cases:
- the Python pack gives ["files.pythonhosted.org", "pypi.org"];
- the TypeScript pack gives ["registry.npmjs.org"], from the shipped app.yaml;
- a pack with no package-indexes key gives [] (a small subclass of LanguagePack in the test, or the generic pack);
- the operation is not in LanguagePack.OPERATIONS, so the registry check of an older pack is unchanged.

Use the real AppConfigFile.

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class hscaffold.extension.pack.pack.LanguagePack(ABC) (existing), new optional operation of I-T02-01, neither abstract nor in OPERATIONS:
- PACKAGE_INDEXES_KEY: ClassVar[str] = "package-indexes"
- def package_indexes(self) -> List[str]: the package indexes the pack's tools download from, which a writing agent run may reach. Reads AppConfigFile().find("pack", self.describe().id, "package-indexes"); returns its string entries stripped and lower-cased, empty ones left out, sorted, duplicates removed; [] when the key is absent or not a list (logged at DEBUG); an entry that is not a non-empty string is left out and logged at WARNING. Raises nothing for the data.
Data of src/hscaffold/conf/app.yaml, written by another task: pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org]. So the Python pack of src/hscaffold/extension/pack/python/python.py returns ["files.pythonhosted.org", "pypi.org"], the TypeScript pack of src/hscaffold/extension/pack/typescript/typescript.py returns ["registry.npmjs.org"], and a pack with no key returns [].

### <a id="k04"></a>K04: Tests: ClaudeCodeSandbox and the sandbox refusals of the Claude output reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/claude/sandbox/test_sandbox.py`
- `tests/extension/adapter/ai/claude/output/test_output.py`

**Done when:** `uv run pytest --collect-only -q tests/extension/adapter/ai/claude/sandbox tests/extension/adapter/ai/claude/output` collects both classes, and they fail only because ClaudeCodeSandbox and the refusal reading do not exist yet.

**Brief:**

Write the tests of the new ClaudeCodeSandbox class and of the sandbox refusals that ClaudeCodeOutputReader reads, before the code. Apply these pages:
- REQ-T13-15, criteria 1, 2, 4, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md);
- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md).

In tests/extension/adapter/ai/claude/sandbox/test_sandbox.py, one TestClaudeCodeSandbox class. Use no mocks: make the machine with `platform` and a tmp `search_path` folder holding empty executable stand-in files named bwrap, socat and sandbox-exec. Cover these cases:
- `writes`: edit, write or shell gives True; read and search only gives False.
- `available`: on linux with both programs, on linux missing one of them, on darwin, and on win32, which is always False.
- `settings`: the exact compact JSON for a request with SandboxPolicy(hosts=["github.com", "pypi.org"]), and an empty allowedDomains list when request.sandbox is None.
- `arguments`: [] for a read-only request and for an unavailable sandbox, ["--settings", &lt;json>] otherwise.
- `lack` and `lacks_for`: they carry AdapterCapability.TOOL_LIMITS.
- `check`: it raises SEAdapterHeadlessUnavailable only for a writing request whose policy is required on a machine where the sandbox cannot run.
- `interactive_on`: with the user file only, with the local file overriding it, with neither file, with an invalid JSON file, and with a file left unchanged (never written).

In tests/extension/adapter/ai/claude/output/test_output.py, one TestClaudeCodeOutputReader class. Call ClaudeCodeAdapter().read_output(stdout, "", 0) on JSON objects shaped like `claude -p --output-format json` output. Cover these cases:
- no permission_denials key gives refusals None;
- an empty list gives [];
- two Bash denials and one Edit denial give two HookRefusal(hook="sandbox", tool=AgentTool.SHELL).

Interface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py (new), module hscaffold.extension.adapter.ai.claude.sandbox.sandbox:
class ClaudeCodeSandbox: the Bash sandbox of Claude Code for one headless run, which writes no file.
- ADAPTER_ID: ClassVar[str] = "claude-code"
- SETTINGS_OPTION: ClassVar[str] = "--settings"
- WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})
- LINUX_PROGRAMS: ClassVar[Tuple[str, ...]] = ("bwrap", "socat")
- MACOS_PROGRAMS: ClassVar[Tuple[str, ...]] = ("sandbox-exec",)
- USER_SETTINGS: ClassVar[str] = ".claude/settings.json" (below the home folder)
- LOCAL_SETTINGS: ClassVar[str] = ".claude/settings.local.json" (below the project root)
- LACK_REPLACEMENT: ClassVar[str] (the allowed tools, the deny list and the hooks, as before), LACK_MESSAGE: ClassVar[str], REFUSAL_CAUSE: ClassVar[str], REFUSAL_ACTION: ClassVar[str]
- def __init__(self, platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None: platform defaults to sys.platform; search_path None lets shutil.which read PATH.
- def writes(self, request: AgentRequest) -> bool: True when request.tools holds edit, write or shell.
- def available(self) -> bool: a platform starting with "linux" needs every LINUX_PROGRAMS found by shutil.which(name, path=search_path); "darwin" needs MACOS_PROGRAMS; any other platform (win32, cygwin...) gives False. Starts no process.
- def settings(self, request: AgentRequest) -> str: json.dumps with sort_keys=True and separators=(",", ":") of {"sandbox": {"allowUnsandboxedCommands": false, "enabled": true, "network": {"allowedDomains": &lt;request.sandbox.hosts, or [] when request.sandbox is None>}}}.
- def arguments(self, request: AgentRequest) -> List[str]: [] when not writes(request) or not available(); else [SETTINGS_OPTION, settings(request)].
- def lack(self) -> Lack: Lack(capability=AdapterCapability.TOOL_LIMITS, replacement=LACK_REPLACEMENT, message=LACK_MESSAGE).
- def lacks_for(self, request: AgentRequest) -> List[Lack]: [lack()] when writes(request) and not available(), else [].
- def check(self, request: AgentRequest) -> None: logs at ERROR then raises SEAdapterHeadlessUnavailable(ADAPTER_ID, REFUSAL_CAUSE, REFUSAL_ACTION) when writes(request), not available(), request.sandbox is not None and request.sandbox.required; returns otherwise.
- def interactive_on(self, project_root: Path, home_root: Path) -> bool: reads home_root / USER_SETTINGS then project_root / LOCAL_SETTINGS, the later file winning when it sets sandbox.enabled; True only when the winning value is true. A missing file sets nothing; an unreadable or non-JSON file sets nothing and is logged at WARNING. Never writes.
src/hscaffold/extension/adapter/ai/claude/output/output.py, class hscaffold.extension.adapter.ai.claude.output.output.ClaudeCodeOutputReader(AgentOutputReader[Dict[str, JsonValue]]) (existing), new:
- DENIALS_KEY: ClassVar[str] = "permission_denials", DENIAL_TOOL_KEY: ClassVar[str] = "tool_name", SHELL_TOOL: ClassVar[str] = "Bash", SANDBOX_HOOK: ClassVar[str] = "sandbox"
- def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]: None when the key is absent or not a list; else one HookRefusal(hook="sandbox", tool=AgentTool.SHELL) per entry that is a mapping whose tool_name is "Bash", the other entries left out. The AgentOutput that ClaudeCodeAdapter.read_output(stdout, stderr, exit_code) returns carries them in refusals, which the journal already records.
Imports: AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), AgentTool (hscaffold.model.extension.adapter.ai.run.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox: hosts: List[str], required: bool), Lack (hscaffold.model.extension.adapter.ai.lack.lack), AdapterCapability (hscaffold.model.extension.adapter.ai.enums), SEAdapterHeadlessUnavailable(adapter_id, cause, action) (hscaffold.model.extension.adapter.ai.exception), HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal).

### <a id="k05"></a>K05: Tests: the sandbox in ClaudeCodeAdapter's headless command, its lacks and its settings files

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/extension/adapter/ai/claude/claude/sandbox/test_headless.py`
- `tests/extension/adapter/ai/claude/claude/settings/test_sandbox.py`
- `tests/contract/ai/headless/test_sandbox.py`
- `tests/extension/adapter/ai/claude/claude/test_headless.py`
- `tests/contract/ai/headless/test_contract.py`
- `tests/contract/ai/headless/conftest.py`

**Done when:** `uv run pytest --collect-only -q tests/extension/adapter/ai/claude tests/contract/ai/headless` collects the new classes, and they fail only because the adapter takes no sandbox yet.

**Brief:**

Write the tests of the ClaudeCodeAdapter wiring of the sandbox, before the code. Apply these pages:
- REQ-T13-15, criteria 1, 3, 4, 6 and 7, and its Tests section (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);
- I-T05-01 headless_command (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md).

tests/extension/adapter/ai/claude/claude/ holds five files, so the new class goes into its sub-folder sandbox/. In tests/extension/adapter/ai/claude/claude/sandbox/test_headless.py, one TestClaudeCodeSandboxHeadless class. Build the adapter with a stand-in claude executable and ClaudeCodeSandbox(platform=..., search_path=&lt;tmp folder with stand-in bwrap and socat>). Cover these cases:
- a writing request ends with --allowedTools &lt;names> --settings &lt;json> on an available sandbox;
- a planner or reviewer request (read and search tools) has no --settings (criterion 3);
- an unavailable sandbox gives the arguments of today, and lacks_for gives the TOOL_LIMITS lack;
- a required policy on an unavailable sandbox makes headless_command raise SEAdapterHeadlessUnavailable;
- the working folder stays the request's worktree.

In tests/extension/adapter/ai/claude/claude/settings/test_sandbox.py, one TestClaudeCodeSettingsSandbox class: the shipped templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and ci/settings.json hold no "sandbox" key, so a person's own sessions are untouched (criterion 6). Read them only.

In tests/contract/ai/headless/test_sandbox.py, one TestHeadlessSandbox class for the contract: the command line and the settings of a writing run and of a read-only run of Claude Code, and the Codex sandbox unchanged.

Update the existing tests/extension/adapter/ai/claude/claude/test_headless.py and tests/contract/ai/headless/test_contract.py and conftest.py only to inject a ClaudeCodeSandbox, so that their expected arguments do not depend on whether bwrap is installed (criterion 7). Use no mocks.

Interface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/claude.py, class hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader]) (existing), changed:
- def __init__(self, executable: Optional[str] = None, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().
- sandbox (ClaudeCodeSandbox): new attribute, listed under Attributes.
- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand: calls self.sandbox.check(request) first, so that headless_command(request) raises SEAdapterHeadlessUnavailable for a required sandbox that cannot run. It then builds the arguments as today and appends self.sandbox.arguments(request) after the --allowedTools pair. A writing run on an available sandbox gives [..., "--allowedTools", "&lt;names>", "--settings", "&lt;json>"]; a read-only run, or an unavailable sandbox, gives exactly the arguments of today. working_folder stays request.worktree and stdin_text the prompt.
- def lacks_for(self, request: AgentRequest) -> List[Lack]: super().lacks_for(request) followed by self.sandbox.lacks_for(request).
- lacks() is unchanged: the machine's sandbox is reported by the doctor's SandboxCheck, and at the start of a run through lacks_for, whose TOOL_LIMITS lack AgentRun already reports.
ClaudeCodeSandbox (hscaffold.extension.adapter.ai.claude.sandbox.sandbox):
- __init__(platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None)
- writes(request) -> bool: edit, write or shell in request.tools
- available() -> bool: linux needs bwrap and socat on search_path, darwin needs sandbox-exec, other platforms give False
- settings(request) -> str: compact JSON with sorted keys {"sandbox": {"allowUnsandboxedCommands": false, "enabled": true, "network": {"allowedDomains": [...]}}}
- arguments(request) -> List[str]: [] or ["--settings", settings(request)]
- lack() -> Lack, with capability AdapterCapability.TOOL_LIMITS
- lacks_for(request) -> List[Lack]
- check(request) -> None: raises SEAdapterHeadlessUnavailable("claude-code", cause, action) for a writing request whose sandbox.required is True on an unavailable sandbox
- interactive_on(project_root: Path, home_root: Path) -> bool
The templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json hold no "sandbox" key.
SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox): hosts: List[str], required: bool. AgentRequest.sandbox: Optional[SandboxPolicy] = None.

### <a id="k06"></a>K06: Tests: sandbox host catalogue, SandboxPolicyReader and TaskWorker

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K08](#k08), [K14](#k14), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/module/ticket/run/sandbox/test_sandbox.py`
- `tests/module/ticket/run/sandbox/test_sandbox.py`
- `tests/module/ticket/run/worker/sandbox/test_policy.py`

**Done when:** `uv run pytest --collect-only -q tests/model/module/ticket/run/sandbox tests/module/ticket/run/sandbox tests/module/ticket/run/worker/sandbox` collects the three classes, and they fail only because the new modules and the worker parameter do not exist yet.

**Brief:**

Write the tests of the sandbox policy of a ticket's agent runs, before the code. Apply REQ-T13-15 criteria 2, 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).

In tests/model/module/ticket/run/sandbox/test_sandbox.py, one TestSandboxHostCatalog class with the six model tests of AGENT.md, plus hosts_of for a host that is present and for one that is absent.

In tests/module/ticket/run/sandbox/test_sandbox.py, one TestSandboxPolicyReader class. Use a tmp project root holding a real harness.yaml and the shipped app.yaml. Cover these cases:
- the hosts of a GitHub project with the Python pack are exactly api.github.com, files.pythonhosted.org, github.com and pypi.org, nothing else (criterion 2);
- a git.site adds its host name;
- a plain host adds nothing;
- orchestrator.sandbox: required gives required True, and its absence gives False;
- a missing harness.yaml gives SandboxPolicy();
- an invalid harness.yaml raises SESandboxConfigUnreadable;
- an app.yaml without the section raises SESandboxCatalogUnreadable (an AppConfigFile on a tmp file);
- apply returns the same request with the policy.

tests/module/ticket/run/worker/ holds five files, so in tests/module/ticket/run/worker/sandbox/test_policy.py, one TestTaskWorkerSandbox class: the request the worker stores in `request` after its run carries the policy of the reader it was given. Follow the stand-ins the existing worker tests use (tests/module/ticket/run/worker/test_worker.py, stand_in_ending.py), read-only. Use no mocks.

Interface (the tests and the code meet on it): src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:
class SandboxHostCatalog(BaseModel), extra="forbid", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.
- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode="before"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.
- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.
src/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).
src/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:
class SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.
- SECTION: ClassVar[str] = "sandbox"; CONFIG_FILE: ClassVar[str] = "harness.yaml"
- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None
- def catalog(self) -> SandboxHostCatalog: validates app.section("sandbox") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.
- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.
- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).
- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.
- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().
src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).
hscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:
- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = "", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).
- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.
Data of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].
Imports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).

### <a id="k07"></a>K07: Tests: the doctor's SandboxCheck

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/doctor/sandbox/test_sandbox.py`
- `tests/module/lifecycle/doctor/test_report.py`
- `tests/module/lifecycle/doctor/test_health.py`

**Done when:** `uv run pytest --collect-only -q tests/module/lifecycle/doctor` collects TestSandboxCheck, and the new and updated tests fail only because SandboxCheck and Doctor(sandbox=...) do not exist yet.

**Brief:**

Write the tests of the sandbox lines of `hscaffold doctor`, before the code. Apply these pages:
- REQ-T13-15, criteria 4 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- the doctor report S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), whose layout does not change.

tests/module/lifecycle/doctor/ holds five files, so the new class goes into the sub-folder sandbox/. In tests/module/lifecycle/doctor/sandbox/test_sandbox.py, one TestSandboxCheck class. Use the ScopeRoots of a tmp project and home, a real HarnessConfig, and ClaudeCodeSandbox(platform=..., search_path=&lt;tmp stand-in programs>). Cover these cases:
- no line without claude-code in the project's ai-tools;
- an available sandbox gives only the interactive INFO line;
- an unavailable sandbox gives an INFO line, or a FAIL line with orchestrator.sandbox: required;
- the interactive line reads `on` from a home .claude/settings.json with sandbox.enabled true, and `off` with its fix otherwise;
- no file is written.

Update tests/module/lifecycle/doctor/test_report.py and test_health.py only where a report with claude-code now shows the sandbox lines: inject a ClaudeCodeSandbox through Doctor(sandbox=...), so that the expected report does not depend on the machine. A healthy report stays healthy, since INFO lines count as neither problem nor warning. If another doctor test file breaks, report it in blocked_by.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py (new), module hscaffold.module.lifecycle.doctor.sandbox.sandbox:
class SandboxCheck: the doctor's lines about Claude Code's sandbox.
- SUBJECT: ClassVar[str] = "sandbox"
- ON_DETAIL: ClassVar[str] = "on in your own Claude Code sessions"
- OFF_DETAIL: ClassVar[str] = "off in your own Claude Code sessions"
- OFF_FIX: ClassVar[str], which names the user manual page docs/manual/f03-harness-lifecycle.md and its section on the sandbox
- UNAVAILABLE_DETAIL: ClassVar[str]: it cannot run on this machine, so writing runs go on under the allowed tools, the deny list and the hooks
- REFUSED_DETAIL: ClassVar[str]: it cannot run on this machine, so orchestrator.sandbox: required refuses every writing run
- UNAVAILABLE_FIX: ClassVar[str]: install bubblewrap and socat on Linux, or use WSL2 on Windows
- def __init__(self, roots: ScopeRoots, config: HarnessConfig, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().
- def checks(self) -> List[DoctorCheck]: [] when no entry of config.ai_tools has entry.id.value == "claude-code" and entry.scope == AiToolScope.PROJECT. Otherwise every line is in section CheckSection.PROJECT_SCOPE with subject SUBJECT:
  - first, only when not self.sandbox.available(), one line with status CheckStatus.INFO, detail UNAVAILABLE_DETAIL and fix UNAVAILABLE_FIX; it is CheckStatus.FAIL with REFUSED_DETAIL instead when config.orchestrator.sandbox is SandboxRequirement.REQUIRED;
  - then always one CheckStatus.INFO line: ON_DETAIL with no fix when self.sandbox.interactive_on(roots.of(AiToolScope.PROJECT), roots.home) is True, else OFF_DETAIL with fix OFF_FIX.
  It writes nothing.
hscaffold.module.lifecycle.doctor.doctor.Doctor(LifecycleFlow) (existing), changed:
- __init__ gains sandbox: Optional[ClaudeCodeSandbox] = None, just before logger, stored as self.sandbox (None lets SandboxCheck make its own).
- diagnose(): right after checks.extend(self._pack_checks(config)), under the same condition (config read, not drift_only, project scope installed), it adds checks.extend(SandboxCheck(self.roots, config, self.sandbox).checks()).
Imports: ScopeRoots (hscaffold.model.module.lifecycle.root.roots), HarnessConfig (hscaffold.model.core.config.harness.config.config), DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check), CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums), AiToolScope (hscaffold.model.core.config.ai.tool.enums), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), ClaudeCodeSandbox(platform, search_path, logger) with available() -> bool and interactive_on(project_root, home_root) -> bool (hscaffold.extension.adapter.ai.claude.sandbox.sandbox).

### <a id="k08"></a>K08: Data: sandbox hosts and package indexes in app.yaml

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03), [K06](#k06) | [K11](#k11), [K20](#k20), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run python -c "import yaml; d=yaml.safe_load(open('src/hscaffold/conf/app.yaml', encoding='utf-8')); assert d['sandbox']['git-hosts']['github']==['api.github.com','github.com']; assert d['pack']['python']['package-indexes']==['files.pythonhosted.org','pypi.org']; assert d['pack']['typescript']['package-indexes']==['registry.npmjs.org']"` exits 0.

**Brief:**

Add the data of the sandbox's network to src/hscaffold/conf/app.yaml (D38: kebab-case keys). This applies REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md): the allowed hosts are the project's Git host and the package indexes that the chosen language packs declare, in each pack's data. Make three changes:
1. A new top-level section `sandbox:` with `git-hosts:` mapping github to [api.github.com, github.com], gitlab to [gitlab.com], bitbucket to [api.bitbucket.org, bitbucket.org] and plain to [].
2. Under `pack.python`, `package-indexes: [files.pythonhosted.org, pypi.org]`.
3. Under `pack.typescript`, `package-indexes: [registry.npmjs.org]`.

Change nothing else in the file. The tests of K03 and K06 read these values.

### <a id="k09"></a>K09: SandboxPolicy model and AgentRequest.sandbox

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K12](#k12), [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/adapter/ai/run/sandbox/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py`
- `src/hscaffold/model/extension/adapter/ai/run/sandbox/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py`
- `src/hscaffold/model/extension/adapter/ai/run/request/request.py`
- `src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py`
- `src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/adapter/ai/run -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the SandboxPolicy model and add the optional sandbox field to AgentRequest, as the interface says. This applies REQ-T13-15 criteria 1, 2 and 4 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Follow AGENT.md Pydantic models (D37):
- every field has Field(description=...) and a validate_&lt;field> with mode="before";
- the model imports only hscaffold.model and hscaffold.core.exception, and never logs;
- the exceptions are grouped in sandbox_policy_exceptions.py, their base first, re-exported in a sorted __all__;
- docstrings are Google style, in British English.

The tests are those of K01.

Interface (the tests and the code meet on it): src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py, module hscaffold.model.extension.adapter.ai.run.sandbox.sandbox:
class SandboxPolicy(BaseModel), model_config = ConfigDict(extra="forbid", frozen=True). The sandbox a writing agent run asks for.
- hosts: List[str] = Field(default_factory=list): the network hosts the run may reach. validate_hosts (mode="before"): None gives []; a list of strings, each stripped and lower-cased, non-empty, holding no "://", no "/" and no whitespace, returned sorted with duplicates removed; anything else raises SESandboxPolicyInvalidHosts.
- required: bool = Field(default=False): whether a writing run is refused when the sandbox cannot run. validate_required (mode="before"): None gives False; a bool as is; anything else, an int included, raises SESandboxPolicyInvalidRequired.
src/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.extension.adapter.ai.run.sandbox.exception:
- SEInvalidSandboxPolicyException(SEInvalidModelException), first in the file
- SESandboxPolicyInvalidHosts(SEInvalidSandboxPolicyException)
- SESandboxPolicyInvalidRequired(SEInvalidSandboxPolicyException)
Each is raised with two strings, the cause then the action, such as "Invalid hosts: {value!r}." then "Must be a list of host names, such as [pypi.org]."
hscaffold.model.extension.adapter.ai.run.request.request.AgentRequest (existing, frozen, extra="forbid"), new last field:
- sandbox: Optional[SandboxPolicy] = Field(default=None): the sandbox of a writing run, None when the caller names none. validate_sandbox (mode="before"): None gives None; a SandboxPolicy as is; a dict goes through SandboxPolicy.model_validate, and its refusal (SEInvalidSandboxPolicyException or ValidationError) raises SEAgentRequestInvalidSandbox from the error; anything else raises SEAgentRequestInvalidSandbox.
- SEAgentRequestInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.extension.adapter.ai.run.request.exception.

### <a id="k10"></a>K10: orchestrator.sandbox key and SandboxRequirement enum

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K20](#k20), [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/orchestrator/enums.py`
- `src/hscaffold/model/core/config/orchestrator/config.py`
- `src/hscaffold/model/core/config/orchestrator/exception/__init__.py`
- `src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config/orchestrator -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the `orchestrator.sandbox` key of harness.yaml, whose only value is `required`, as the interface says. This applies REQ-T13-15 criteria 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and the orchestrator section of docs/technical/configuration.md. An absent key keeps today's behaviour, and the dump leaves it out, so a harness.yaml without it is written back unchanged.

Start from config.py as develop has it. Change config.py only by the field, its validator and the serializer's omitted tuple. Follow AGENT.md: the enum goes in enums.py with @unique and its member under Attributes, the exception in the grouped file sorted after the base and re-exported in sorted order, and every message is one sentence per line. The tests are those of K02.

Interface (the tests and the code meet on it): src/hscaffold/model/core/config/orchestrator/enums.py (new), module hscaffold.model.core.config.orchestrator.enums:
- @unique class SandboxRequirement(StrEnum), its members under Attributes: REQUIRED = "required".
hscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) (existing), new field after credit:
- sandbox: Optional[SandboxRequirement] = Field(default=None, description="Whether a writing Claude Code run needs the sandbox, absent unless written."). Its harness.yaml key is orchestrator.sandbox.
- validate_sandbox (mode="before"): None gives None; a SandboxRequirement as is; the string "required", stripped, gives SandboxRequirement.REQUIRED; anything else raises SEOrchestratorConfigInvalidSandbox("Invalid orchestrator.sandbox: {value!r}.", "Must be required, or left out.").
- serialize_section also leaves out "sandbox" while it is None, as it does workflow, routing, throttle, hand-back-wait-s and credit.
- SEOrchestratorConfigInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.core.config.orchestrator.exception.

### <a id="k14"></a>K14: SandboxHostCatalog model

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K06](#k06) | [K15](#k15), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/ticket/run/sandbox/__init__.py`
- `src/hscaffold/model/module/ticket/run/sandbox/sandbox.py`
- `src/hscaffold/model/module/ticket/run/sandbox/exception/__init__.py`
- `src/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py`

**Done when:** `uv run pytest tests/model/module/ticket/run/sandbox -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create the SandboxHostCatalog model of the `sandbox` section of app.yaml, as the interface says: the network hosts of each Git host. It applies REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md). Write only the model files: SandboxPolicyReader and the TaskWorker change belong to K15. Follow AGENT.md Pydantic models (D37):
- map the kebab-case key git-hosts as the other catalogues of app.yaml do (read one, such as the agent-kinds catalogue, for the pattern);
- every field has Field(description=...) and a validate_&lt;field> with mode="before";
- extra="forbid" and frozen=True;
- the model never logs;
- the exceptions are grouped, base first, re-exported in sorted order.

The tests are those of K06 (tests/model/module/ticket/run/sandbox/test_sandbox.py).

Interface (the tests and the code meet on it): src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:
class SandboxHostCatalog(BaseModel), extra="forbid", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.
- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode="before"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.
- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.
src/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).
src/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:
class SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.
- SECTION: ClassVar[str] = "sandbox"; CONFIG_FILE: ClassVar[str] = "harness.yaml"
- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None
- def catalog(self) -> SandboxHostCatalog: validates app.section("sandbox") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.
- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.
- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).
- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.
- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().
src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).
hscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:
- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = "", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).
- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.
Data of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].
Imports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).

### <a id="k11"></a>K11: LanguagePack.package_indexes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K08](#k08) | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/pack/pack.py`

**Done when:** `uv run pytest tests/extension/pack -n 2` passes, `uv run ruff check` and `uv run mypy` pass on src/hscaffold/extension/pack/pack.py, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the optional operation package_indexes to the LanguagePack interface (I-T02-01), as the interface says. It reads the `package-indexes` key of the pack's entry of app.yaml, as mergeable_files reads its key. This applies REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md): a list in each pack's data. Keep it out of OPERATIONS and not abstract, so that the registry's check of an older pack is unchanged. Follow AGENT.md logging (DEBUG for an absent key, WARNING for a dropped entry), docstrings with Notes saying it is optional, and no hard-coded data. The tests are those of K03; the data is written by K08.

Interface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class hscaffold.extension.pack.pack.LanguagePack(ABC) (existing), new optional operation of I-T02-01, neither abstract nor in OPERATIONS:
- PACKAGE_INDEXES_KEY: ClassVar[str] = "package-indexes"
- def package_indexes(self) -> List[str]: the package indexes the pack's tools download from, which a writing agent run may reach. Reads AppConfigFile().find("pack", self.describe().id, "package-indexes"); returns its string entries stripped and lower-cased, empty ones left out, sorted, duplicates removed; [] when the key is absent or not a list (logged at DEBUG); an entry that is not a non-empty string is left out and logged at WARNING. Raises nothing for the data.
Data of src/hscaffold/conf/app.yaml, written by another task: pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org]. So the Python pack of src/hscaffold/extension/pack/python/python.py returns ["files.pythonhosted.org", "pypi.org"], the TypeScript pack of src/hscaffold/extension/pack/typescript/typescript.py returns ["registry.npmjs.org"], and a pack with no key returns [].

### <a id="k12"></a>K12: ClaudeCodeSandbox and the sandbox refusals of the Claude output reader

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K09](#k09) | [K13](#k13), [K16](#k16), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/sandbox/__init__.py`
- `src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py`
- `src/hscaffold/extension/adapter/ai/claude/output/output.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/claude/sandbox tests/extension/adapter/ai/claude/output -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create ClaudeCodeSandbox, and make ClaudeCodeOutputReader read the commands that a run's permission denials name as sandbox refusals, as the interface says. Apply these pages:
- REQ-T13-15, criteria 1, 2, 4, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md);
- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md);
- the vendor's pages cited by REQ-T13-15 (https://code.claude.com/docs/en/sandboxing).

Before you write the settings keys, check them and `--settings` (a file path or a JSON string) against the vendor's sandboxing and settings documentation. If a key differs, keep the interface's methods, put the documented key in the ClassVars, and report it under assumptions. The sandbox's default write access (the working folder, which is the worktree, and the tool's temporary folder) gives the write limit, so no filesystem key is written.

`available` starts no process (process-runnable rule): it only looks programs up with shutil.which. `interactive_on` only reads files, opened with encoding="utf-8", and never writes. Follow AGENT.md:
- the logger is the last constructor argument and the class stores it itself;
- logging is lazy;
- each raise is preceded by an ERROR log;
- messages are one sentence per line;
- no Any or object in annotations, and no public method returns a dict.

The tests are those of K04.

Interface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py (new), module hscaffold.extension.adapter.ai.claude.sandbox.sandbox:
class ClaudeCodeSandbox: the Bash sandbox of Claude Code for one headless run, which writes no file.
- ADAPTER_ID: ClassVar[str] = "claude-code"
- SETTINGS_OPTION: ClassVar[str] = "--settings"
- WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})
- LINUX_PROGRAMS: ClassVar[Tuple[str, ...]] = ("bwrap", "socat")
- MACOS_PROGRAMS: ClassVar[Tuple[str, ...]] = ("sandbox-exec",)
- USER_SETTINGS: ClassVar[str] = ".claude/settings.json" (below the home folder)
- LOCAL_SETTINGS: ClassVar[str] = ".claude/settings.local.json" (below the project root)
- LACK_REPLACEMENT: ClassVar[str] (the allowed tools, the deny list and the hooks, as before), LACK_MESSAGE: ClassVar[str], REFUSAL_CAUSE: ClassVar[str], REFUSAL_ACTION: ClassVar[str]
- def __init__(self, platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None: platform defaults to sys.platform; search_path None lets shutil.which read PATH.
- def writes(self, request: AgentRequest) -> bool: True when request.tools holds edit, write or shell.
- def available(self) -> bool: a platform starting with "linux" needs every LINUX_PROGRAMS found by shutil.which(name, path=search_path); "darwin" needs MACOS_PROGRAMS; any other platform (win32, cygwin...) gives False. Starts no process.
- def settings(self, request: AgentRequest) -> str: json.dumps with sort_keys=True and separators=(",", ":") of {"sandbox": {"allowUnsandboxedCommands": false, "enabled": true, "network": {"allowedDomains": &lt;request.sandbox.hosts, or [] when request.sandbox is None>}}}.
- def arguments(self, request: AgentRequest) -> List[str]: [] when not writes(request) or not available(); else [SETTINGS_OPTION, settings(request)].
- def lack(self) -> Lack: Lack(capability=AdapterCapability.TOOL_LIMITS, replacement=LACK_REPLACEMENT, message=LACK_MESSAGE).
- def lacks_for(self, request: AgentRequest) -> List[Lack]: [lack()] when writes(request) and not available(), else [].
- def check(self, request: AgentRequest) -> None: logs at ERROR then raises SEAdapterHeadlessUnavailable(ADAPTER_ID, REFUSAL_CAUSE, REFUSAL_ACTION) when writes(request), not available(), request.sandbox is not None and request.sandbox.required; returns otherwise.
- def interactive_on(self, project_root: Path, home_root: Path) -> bool: reads home_root / USER_SETTINGS then project_root / LOCAL_SETTINGS, the later file winning when it sets sandbox.enabled; True only when the winning value is true. A missing file sets nothing; an unreadable or non-JSON file sets nothing and is logged at WARNING. Never writes.
src/hscaffold/extension/adapter/ai/claude/output/output.py, class hscaffold.extension.adapter.ai.claude.output.output.ClaudeCodeOutputReader(AgentOutputReader[Dict[str, JsonValue]]) (existing), new:
- DENIALS_KEY: ClassVar[str] = "permission_denials", DENIAL_TOOL_KEY: ClassVar[str] = "tool_name", SHELL_TOOL: ClassVar[str] = "Bash", SANDBOX_HOOK: ClassVar[str] = "sandbox"
- def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]: None when the key is absent or not a list; else one HookRefusal(hook="sandbox", tool=AgentTool.SHELL) per entry that is a mapping whose tool_name is "Bash", the other entries left out. The AgentOutput that ClaudeCodeAdapter.read_output(stdout, stderr, exit_code) returns carries them in refusals, which the journal already records.
Imports: AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), AgentTool (hscaffold.model.extension.adapter.ai.run.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox: hosts: List[str], required: bool), Lack (hscaffold.model.extension.adapter.ai.lack.lack), AdapterCapability (hscaffold.model.extension.adapter.ai.enums), SEAdapterHeadlessUnavailable(adapter_id, cause, action) (hscaffold.model.extension.adapter.ai.exception), HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal).

### <a id="k20"></a>K20: Configuration documents: model/core/config README, conf README and configuration page

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K08](#k08), [K10](#k10) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/conf/README.md`
- `docs/technical/configuration.md`
- `docs/technical/interfaces/language-pack.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing, and docs/technical/configuration.md documents orchestrator.sandbox. uv run pytest tests/layout/documentation/technical/test_interface.py -q -n 2 passes.

**Brief:**

Document the new `orchestrator.sandbox` key and the new data of app.yaml:
- In src/hscaffold/model/core/config/README.md: SandboxRequirement in orchestrator/enums.py, the field and its refusal.
- In src/hscaffold/conf/README.md: the new `sandbox.git-hosts` section, and the `package-indexes` key of each pack's entry.
- In docs/technical/configuration.md, in its orchestrator section: `sandbox: required`, left out by default. An absent key keeps writing runs going under today's guards where the sandbox cannot run; `required` refuses them.

Link REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). The READMEs follow the readme skill's shape (TKT-29). Start from the two READMEs as develop has them. Draw no graph. Also document LanguagePack.package_indexes (added by K11 in src/hscaffold/extension/pack/pack.py) on docs/technical/interfaces/language-pack.md, with its signature exactly as in the class, so that tests/layout/documentation/technical/test_interface.py passes.

### <a id="k13"></a>K13: ClaudeCodeAdapter passes the sandbox settings to writing runs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K05](#k05), [K12](#k12) | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/claude.py`

**Done when:** `uv run pytest tests/extension/adapter/ai/claude tests/contract/ai -n 2` passes, `uv run ruff check` and `uv run mypy` pass on claude.py, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Wire ClaudeCodeSandbox into ClaudeCodeAdapter, as the interface says. Apply these pages:
- REQ-T13-15, criteria 1, 3, 4, 6 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);
- I-T05-01 headless_command (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).

Start from claude.py as develop has it. Keep the change to the constructor, the new attribute, the check and arguments calls in _headless_command, and a lacks_for override. Update the class docstring: its Attributes, and its Notes on the sandbox of a writing run and the lack it reports when the sandbox cannot run. Leave lacks() and LACKS unchanged, and write no sandbox key into any template. The tests are those of K05.

Interface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/claude.py, class hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader]) (existing), changed:
- def __init__(self, executable: Optional[str] = None, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().
- sandbox (ClaudeCodeSandbox): new attribute, listed under Attributes.
- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand: calls self.sandbox.check(request) first, so that headless_command(request) raises SEAdapterHeadlessUnavailable for a required sandbox that cannot run. It then builds the arguments as today and appends self.sandbox.arguments(request) after the --allowedTools pair. A writing run on an available sandbox gives [..., "--allowedTools", "&lt;names>", "--settings", "&lt;json>"]; a read-only run, or an unavailable sandbox, gives exactly the arguments of today. working_folder stays request.worktree and stdin_text the prompt.
- def lacks_for(self, request: AgentRequest) -> List[Lack]: super().lacks_for(request) followed by self.sandbox.lacks_for(request).
- lacks() is unchanged: the machine's sandbox is reported by the doctor's SandboxCheck, and at the start of a run through lacks_for, whose TOOL_LIMITS lack AgentRun already reports.
ClaudeCodeSandbox (hscaffold.extension.adapter.ai.claude.sandbox.sandbox):
- __init__(platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None)
- writes(request) -> bool: edit, write or shell in request.tools
- available() -> bool: linux needs bwrap and socat on search_path, darwin needs sandbox-exec, other platforms give False
- settings(request) -> str: compact JSON with sorted keys {"sandbox": {"allowUnsandboxedCommands": false, "enabled": true, "network": {"allowedDomains": [...]}}}
- arguments(request) -> List[str]: [] or ["--settings", settings(request)]
- lack() -> Lack, with capability AdapterCapability.TOOL_LIMITS
- lacks_for(request) -> List[Lack]
- check(request) -> None: raises SEAdapterHeadlessUnavailable("claude-code", cause, action) for a writing request whose sandbox.required is True on an unavailable sandbox
- interactive_on(project_root: Path, home_root: Path) -> bool
The templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json hold no "sandbox" key.
SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox): hosts: List[str], required: bool. AgentRequest.sandbox: Optional[SandboxPolicy] = None.

### <a id="k15"></a>K15: SandboxPolicyReader and TaskWorker's sandboxed requests

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K14](#k14) | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/run/sandbox/__init__.py`
- `src/hscaffold/module/ticket/run/sandbox/sandbox.py`
- `src/hscaffold/module/ticket/run/sandbox/exception/__init__.py`
- `src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py`
- `src/hscaffold/module/ticket/run/worker/worker.py`

**Done when:** `uv run pytest tests/module/ticket/run -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create SandboxPolicyReader and its error family, and make TaskWorker apply the policy to the request of each agent run, as the interface says. Apply REQ-T13-15 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). The hosts are the project's Git host and the package indexes of the chosen packs, and nothing else.

The module layer may import model, core, extension and engine, and module/setup's PackSet. Keep the worker change to the new constructor parameter, the attribute and the apply call. Do not change the worker factory: it passes its arguments by position up to instruction. Follow AGENT.md:
- the logger is the last argument and the class stores it itself;
- each raise is preceded by an ERROR log, with the cause kept (`from error`);
- logging is lazy;
- no dict is returned by a public method;
- docstrings are complete.

The tests are those of K06 (tests/module/ticket/run/sandbox and tests/module/ticket/run/worker/sandbox).

Interface (the tests and the code meet on it): src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:
class SandboxHostCatalog(BaseModel), extra="forbid", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.
- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode="before"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.
- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.
src/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).
src/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:
class SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.
- SECTION: ClassVar[str] = "sandbox"; CONFIG_FILE: ClassVar[str] = "harness.yaml"
- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None
- def catalog(self) -> SandboxHostCatalog: validates app.section("sandbox") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.
- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.
- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).
- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.
- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().
src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).
hscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:
- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = "", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).
- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.
Data of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].
Imports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).

### <a id="k16"></a>K16: The doctor's SandboxCheck

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K10](#k10), [K12](#k12) | [K19](#k19), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/doctor/sandbox/__init__.py`
- `src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py`
- `src/hscaffold/module/lifecycle/doctor/doctor.py`
- `tests/module/lifecycle/doctor/pack/test_lack.py`

**Done when:** `uv run pytest tests/module/lifecycle/doctor -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Create SandboxCheck and add its lines to `hscaffold doctor`, as the interface says. Apply these pages:
- REQ-T13-15, criteria 4 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);
- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);
- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md);
- S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), whose layout and section order stay as they are.

The doctor writes no settings file. Start from doctor.py as develop has it. Change doctor.py only by the constructor parameter, its docstring and attribute, and the one extend call after the pack checks. Follow AGENT.md logging and docstrings. The tests are those of K07.

Interface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py (new), module hscaffold.module.lifecycle.doctor.sandbox.sandbox:
class SandboxCheck: the doctor's lines about Claude Code's sandbox.
- SUBJECT: ClassVar[str] = "sandbox"
- ON_DETAIL: ClassVar[str] = "on in your own Claude Code sessions"
- OFF_DETAIL: ClassVar[str] = "off in your own Claude Code sessions"
- OFF_FIX: ClassVar[str], which names the user manual page docs/manual/f03-harness-lifecycle.md and its section on the sandbox
- UNAVAILABLE_DETAIL: ClassVar[str]: it cannot run on this machine, so writing runs go on under the allowed tools, the deny list and the hooks
- REFUSED_DETAIL: ClassVar[str]: it cannot run on this machine, so orchestrator.sandbox: required refuses every writing run
- UNAVAILABLE_FIX: ClassVar[str]: install bubblewrap and socat on Linux, or use WSL2 on Windows
- def __init__(self, roots: ScopeRoots, config: HarnessConfig, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().
- def checks(self) -> List[DoctorCheck]: [] when no entry of config.ai_tools has entry.id.value == "claude-code" and entry.scope == AiToolScope.PROJECT. Otherwise every line is in section CheckSection.PROJECT_SCOPE with subject SUBJECT:
  - first, only when not self.sandbox.available(), one line with status CheckStatus.INFO, detail UNAVAILABLE_DETAIL and fix UNAVAILABLE_FIX; it is CheckStatus.FAIL with REFUSED_DETAIL instead when config.orchestrator.sandbox is SandboxRequirement.REQUIRED;
  - then always one CheckStatus.INFO line: ON_DETAIL with no fix when self.sandbox.interactive_on(roots.of(AiToolScope.PROJECT), roots.home) is True, else OFF_DETAIL with fix OFF_FIX.
  It writes nothing.
hscaffold.module.lifecycle.doctor.doctor.Doctor(LifecycleFlow) (existing), changed:
- __init__ gains sandbox: Optional[ClaudeCodeSandbox] = None, just before logger, stored as self.sandbox (None lets SandboxCheck make its own).
- diagnose(): right after checks.extend(self._pack_checks(config)), under the same condition (config read, not drift_only, project scope installed), it adds checks.extend(SandboxCheck(self.roots, config, self.sandbox).checks()).
Imports: ScopeRoots (hscaffold.model.module.lifecycle.root.roots), HarnessConfig (hscaffold.model.core.config.harness.config.config), DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check), CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums), AiToolScope (hscaffold.model.core.config.ai.tool.enums), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), ClaudeCodeSandbox(platform, search_path, logger) with available() -> bool and interactive_on(project_root, home_root) -> bool (hscaffold.extension.adapter.ai.claude.sandbox.sandbox).

### <a id="k17"></a>K17: README of the Claude Code adapter

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K12](#k12), [K13](#k13) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/adapter/ai/claude/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude` prints nothing.

**Brief:**

Update src/hscaffold/extension/adapter/ai/claude/README.md for the sandbox (TKT-29, the readme skill's shape). Explain:
- the new sandbox/ folder (ClaudeCodeSandbox);
- the `--settings` JSON that a writing run gets, and the read-only planner and reviewer runs that stay as they are;
- the writes, limited to the worktree and the tool's temporary folder, and the network hosts;
- the TOOL_LIMITS lack reported at the start of a run, and the refusal under `orchestrator.sandbox: required`;
- the reading of permission denials as `sandbox` hook refusals;
- `interactive_on`.

Update the Mermaid diagram and the tree. Link REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Start from the file as develop has it. Draw no graph, and leave .graphify/ untouched.

### <a id="k18"></a>K18: READMEs of module/ticket and model/module/ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`
- `src/hscaffold/model/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.

**Brief:**

Update src/hscaffold/module/ticket/README.md for run/sandbox/ (SandboxPolicyReader: the hosts of the Git host and the packs' package indexes, the `required` flag, and `apply`) and for TaskWorker's sandboxed requests. Update src/hscaffold/model/module/ticket/README.md for run/sandbox/ (SandboxHostCatalog, the `sandbox` section of app.yaml). Follow the readme skill's shape (TKT-29): prose on how it works, the Mermaid diagram and the tree. Link REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Start from src/hscaffold/module/ticket/README.md as develop has it. Draw no graph, and leave .graphify/ untouched.

### <a id="k19"></a>K19: README of module/lifecycle

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.

**Brief:**

Update src/hscaffold/module/lifecycle/README.md for doctor/sandbox/ (SandboxCheck) and its lines in the doctor report:
- the sandbox that cannot run on this machine, as INFO, or FAIL under `orchestrator.sandbox: required`;
- whether the sandbox is on in the person's own sessions, read from the user and local settings and never written.

Update the prose, the Mermaid diagram and the tree, with the readme skill's shape (TKT-29). Link S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md). Start from the file as develop has it. Draw no graph, and leave .graphify/ untouched.

### <a id="k21"></a>K21: User manual: turning on the sandbox in one's own sessions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f03-harness-lifecycle.md`

**Done when:** The page holds the section, and `uv run pytest tests/layout/documentation -n 2` passes.

**Brief:**

Add a section to docs/manual/f03-harness-lifecycle.md, near `hscaffold doctor`, on Claude Code's sandbox (REQ-T13-15 criterion 6, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md). Explain these points:
- the engine turns the sandbox on for its own writing agent runs only;
- the project's settings file never turns it on;
- doctor says whether it is on in the person's own sessions;
- how to turn it on in one's user settings (~/.claude/settings.json) or local settings (.claude/settings.local.json), with the `sandbox.enabled` key and a link to the vendor's page https://code.claude.com/docs/en/sandboxing;
- what is needed on Linux (bubblewrap and socat), on macOS, and on Windows (WSL2);
- what `orchestrator.sandbox: required` does.

The section's title must match what SandboxCheck.OFF_FIX names. Add prose and a settings snippet only: no shell transcript, since the manual's transcripts are run by tests/layout/documentation. Link REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md). Write in British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: SandboxPolicy model and AgentRequest.sandbox",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/adapter/ai/run/sandbox/test_sandbox.py",
      "tests/model/extension/adapter/ai/run/request/test_sandbox.py",
      "tests/model/extension/adapter/ai/run/request/test_request.py"
    ],
    "brief": "Write the tests of the new SandboxPolicy model and of the new sandbox field of AgentRequest, before the code (TKT-4). Apply REQ-T13-15 criteria 1, 2 and 4 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). In tests/model/extension/adapter/ai/run/sandbox/test_sandbox.py, one TestSandboxPolicy class with the six model tests of AGENT.md (test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values, test_rejects_unknown_keys, test_round_trip). Cover hosts that are normalised (stripped, lower-cased, sorted, without duplicates), hosts refused (a scheme, a slash, whitespace, an empty string, a non-list) and a required value refused when it is not a bool (an int included). In tests/model/extension/adapter/ai/run/request/test_sandbox.py, one TestAgentRequestSandbox class: the default None, a SandboxPolicy kept, a dict validated into one, a bad dict and a non-mapping raising SEAgentRequestInvalidSandbox, and a round trip. Update tests/model/extension/adapter/ai/run/request/test_request.py only where a dump or the defaults now hold the sandbox key. Assert the specific exceptions. Use no mocks.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py, module hscaffold.model.extension.adapter.ai.run.sandbox.sandbox:\nclass SandboxPolicy(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The sandbox a writing agent run asks for.\n- hosts: List[str] = Field(default_factory=list): the network hosts the run may reach. validate_hosts (mode=\"before\"): None gives []; a list of strings, each stripped and lower-cased, non-empty, holding no \"://\", no \"/\" and no whitespace, returned sorted with duplicates removed; anything else raises SESandboxPolicyInvalidHosts.\n- required: bool = Field(default=False): whether a writing run is refused when the sandbox cannot run. validate_required (mode=\"before\"): None gives False; a bool as is; anything else, an int included, raises SESandboxPolicyInvalidRequired.\nsrc/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.extension.adapter.ai.run.sandbox.exception:\n- SEInvalidSandboxPolicyException(SEInvalidModelException), first in the file\n- SESandboxPolicyInvalidHosts(SEInvalidSandboxPolicyException)\n- SESandboxPolicyInvalidRequired(SEInvalidSandboxPolicyException)\nEach is raised with two strings, the cause then the action, such as \"Invalid hosts: {value!r}.\" then \"Must be a list of host names, such as [pypi.org].\"\nhscaffold.model.extension.adapter.ai.run.request.request.AgentRequest (existing, frozen, extra=\"forbid\"), new last field:\n- sandbox: Optional[SandboxPolicy] = Field(default=None): the sandbox of a writing run, None when the caller names none. validate_sandbox (mode=\"before\"): None gives None; a SandboxPolicy as is; a dict goes through SandboxPolicy.model_validate, and its refusal (SEInvalidSandboxPolicyException or ValidationError) raises SEAgentRequestInvalidSandbox from the error; anything else raises SEAgentRequestInvalidSandbox.\n- SEAgentRequestInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.extension.adapter.ai.run.request.exception.",
    "done_when": "`uv run pytest --collect-only -q tests/model/extension/adapter/ai/run/sandbox tests/model/extension/adapter/ai/run/request` collects the new classes, and they fail only because the SandboxPolicy module and the field do not exist yet.",
    "interface": "src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py, module hscaffold.model.extension.adapter.ai.run.sandbox.sandbox:\nclass SandboxPolicy(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The sandbox a writing agent run asks for.\n- hosts: List[str] = Field(default_factory=list): the network hosts the run may reach. validate_hosts (mode=\"before\"): None gives []; a list of strings, each stripped and lower-cased, non-empty, holding no \"://\", no \"/\" and no whitespace, returned sorted with duplicates removed; anything else raises SESandboxPolicyInvalidHosts.\n- required: bool = Field(default=False): whether a writing run is refused when the sandbox cannot run. validate_required (mode=\"before\"): None gives False; a bool as is; anything else, an int included, raises SESandboxPolicyInvalidRequired.\nsrc/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.extension.adapter.ai.run.sandbox.exception:\n- SEInvalidSandboxPolicyException(SEInvalidModelException), first in the file\n- SESandboxPolicyInvalidHosts(SEInvalidSandboxPolicyException)\n- SESandboxPolicyInvalidRequired(SEInvalidSandboxPolicyException)\nEach is raised with two strings, the cause then the action, such as \"Invalid hosts: {value!r}.\" then \"Must be a list of host names, such as [pypi.org].\"\nhscaffold.model.extension.adapter.ai.run.request.request.AgentRequest (existing, frozen, extra=\"forbid\"), new last field:\n- sandbox: Optional[SandboxPolicy] = Field(default=None): the sandbox of a writing run, None when the caller names none. validate_sandbox (mode=\"before\"): None gives None; a SandboxPolicy as is; a dict goes through SandboxPolicy.model_validate, and its refusal (SEInvalidSandboxPolicyException or ValidationError) raises SEAgentRequestInvalidSandbox from the error; anything else raises SEAgentRequestInvalidSandbox.\n- SEAgentRequestInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.extension.adapter.ai.run.request.exception.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: orchestrator.sandbox key and SandboxRequirement enum",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/orchestrator/test_enums.py",
      "tests/model/core/config/orchestrator/config/test_sandbox.py"
    ],
    "brief": "Write the tests of the new `orchestrator.sandbox` key of harness.yaml and its enum, before the code. Apply REQ-T13-15 criteria 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and the orchestrator section of docs/technical/configuration.md. In tests/model/core/config/orchestrator/test_enums.py, one TestEnums class: SandboxRequirement has @unique, holds only REQUIRED = \"required\", and its values hold no underscore. In tests/model/core/config/orchestrator/config/test_sandbox.py, one TestOrchestratorConfigSandbox class covering these cases:\n- the key absent gives None;\n- \"required\" (and \" required \") gives SandboxRequirement.REQUIRED;\n- every other value (\"optional\", True, 1, a list) raises SEOrchestratorConfigInvalidSandbox;\n- a dump leaves the key out while it is None and writes `sandbox: required` back unchanged;\n- a section with none of the new keys dumps exactly as before (criterion 7).\n\nAssert the specific exception.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/core/config/orchestrator/enums.py (new), module hscaffold.model.core.config.orchestrator.enums:\n- @unique class SandboxRequirement(StrEnum), its members under Attributes: REQUIRED = \"required\".\nhscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) (existing), new field after credit:\n- sandbox: Optional[SandboxRequirement] = Field(default=None, description=\"Whether a writing Claude Code run needs the sandbox, absent unless written.\"). Its harness.yaml key is orchestrator.sandbox.\n- validate_sandbox (mode=\"before\"): None gives None; a SandboxRequirement as is; the string \"required\", stripped, gives SandboxRequirement.REQUIRED; anything else raises SEOrchestratorConfigInvalidSandbox(\"Invalid orchestrator.sandbox: {value!r}.\", \"Must be required, or left out.\").\n- serialize_section also leaves out \"sandbox\" while it is None, as it does workflow, routing, throttle, hand-back-wait-s and credit.\n- SEOrchestratorConfigInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.core.config.orchestrator.exception.",
    "done_when": "`uv run pytest --collect-only -q tests/model/core/config/orchestrator/test_enums.py tests/model/core/config/orchestrator/config/test_sandbox.py` collects both classes, and they fail only because the enum and the field do not exist yet.",
    "interface": "src/hscaffold/model/core/config/orchestrator/enums.py (new), module hscaffold.model.core.config.orchestrator.enums:\n- @unique class SandboxRequirement(StrEnum), its members under Attributes: REQUIRED = \"required\".\nhscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) (existing), new field after credit:\n- sandbox: Optional[SandboxRequirement] = Field(default=None, description=\"Whether a writing Claude Code run needs the sandbox, absent unless written.\"). Its harness.yaml key is orchestrator.sandbox.\n- validate_sandbox (mode=\"before\"): None gives None; a SandboxRequirement as is; the string \"required\", stripped, gives SandboxRequirement.REQUIRED; anything else raises SEOrchestratorConfigInvalidSandbox(\"Invalid orchestrator.sandbox: {value!r}.\", \"Must be required, or left out.\").\n- serialize_section also leaves out \"sandbox\" while it is None, as it does workflow, routing, throttle, hand-back-wait-s and credit.\n- SEOrchestratorConfigInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.core.config.orchestrator.exception.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: LanguagePack.package_indexes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/pack/pack/test_index.py"
    ],
    "brief": "Write the tests of the new optional pack operation package_indexes, before the code. Apply REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md): the package indexes are a list in each pack's data. tests/extension/pack/ holds five files already, so the test goes into the new sub-folder tests/extension/pack/pack/, as one TestPackageIndexes class. Cover these cases:\n- the Python pack gives [\"files.pythonhosted.org\", \"pypi.org\"];\n- the TypeScript pack gives [\"registry.npmjs.org\"], from the shipped app.yaml;\n- a pack with no package-indexes key gives [] (a small subclass of LanguagePack in the test, or the generic pack);\n- the operation is not in LanguagePack.OPERATIONS, so the registry check of an older pack is unchanged.\n\nUse the real AppConfigFile.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class hscaffold.extension.pack.pack.LanguagePack(ABC) (existing), new optional operation of I-T02-01, neither abstract nor in OPERATIONS:\n- PACKAGE_INDEXES_KEY: ClassVar[str] = \"package-indexes\"\n- def package_indexes(self) -> List[str]: the package indexes the pack's tools download from, which a writing agent run may reach. Reads AppConfigFile().find(\"pack\", self.describe().id, \"package-indexes\"); returns its string entries stripped and lower-cased, empty ones left out, sorted, duplicates removed; [] when the key is absent or not a list (logged at DEBUG); an entry that is not a non-empty string is left out and logged at WARNING. Raises nothing for the data.\nData of src/hscaffold/conf/app.yaml, written by another task: pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org]. So the Python pack of src/hscaffold/extension/pack/python/python.py returns [\"files.pythonhosted.org\", \"pypi.org\"], the TypeScript pack of src/hscaffold/extension/pack/typescript/typescript.py returns [\"registry.npmjs.org\"], and a pack with no key returns [].",
    "done_when": "`uv run pytest --collect-only -q tests/extension/pack/pack/test_index.py` collects TestPackageIndexes, and it fails only because package_indexes and the data do not exist yet.",
    "interface": "src/hscaffold/extension/pack/pack.py, class hscaffold.extension.pack.pack.LanguagePack(ABC) (existing), new optional operation of I-T02-01, neither abstract nor in OPERATIONS:\n- PACKAGE_INDEXES_KEY: ClassVar[str] = \"package-indexes\"\n- def package_indexes(self) -> List[str]: the package indexes the pack's tools download from, which a writing agent run may reach. Reads AppConfigFile().find(\"pack\", self.describe().id, \"package-indexes\"); returns its string entries stripped and lower-cased, empty ones left out, sorted, duplicates removed; [] when the key is absent or not a list (logged at DEBUG); an entry that is not a non-empty string is left out and logged at WARNING. Raises nothing for the data.\nData of src/hscaffold/conf/app.yaml, written by another task: pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org]. So the Python pack of src/hscaffold/extension/pack/python/python.py returns [\"files.pythonhosted.org\", \"pypi.org\"], the TypeScript pack of src/hscaffold/extension/pack/typescript/typescript.py returns [\"registry.npmjs.org\"], and a pack with no key returns [].",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: ClaudeCodeSandbox and the sandbox refusals of the Claude output reader",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/claude/sandbox/test_sandbox.py",
      "tests/extension/adapter/ai/claude/output/test_output.py"
    ],
    "brief": "Write the tests of the new ClaudeCodeSandbox class and of the sandbox refusals that ClaudeCodeOutputReader reads, before the code. Apply these pages:\n- REQ-T13-15, criteria 1, 2, 4, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md);\n- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md).\n\nIn tests/extension/adapter/ai/claude/sandbox/test_sandbox.py, one TestClaudeCodeSandbox class. Use no mocks: make the machine with `platform` and a tmp `search_path` folder holding empty executable stand-in files named bwrap, socat and sandbox-exec. Cover these cases:\n- `writes`: edit, write or shell gives True; read and search only gives False.\n- `available`: on linux with both programs, on linux missing one of them, on darwin, and on win32, which is always False.\n- `settings`: the exact compact JSON for a request with SandboxPolicy(hosts=[\"github.com\", \"pypi.org\"]), and an empty allowedDomains list when request.sandbox is None.\n- `arguments`: [] for a read-only request and for an unavailable sandbox, [\"--settings\", <json>] otherwise.\n- `lack` and `lacks_for`: they carry AdapterCapability.TOOL_LIMITS.\n- `check`: it raises SEAdapterHeadlessUnavailable only for a writing request whose policy is required on a machine where the sandbox cannot run.\n- `interactive_on`: with the user file only, with the local file overriding it, with neither file, with an invalid JSON file, and with a file left unchanged (never written).\n\nIn tests/extension/adapter/ai/claude/output/test_output.py, one TestClaudeCodeOutputReader class. Call ClaudeCodeAdapter().read_output(stdout, \"\", 0) on JSON objects shaped like `claude -p --output-format json` output. Cover these cases:\n- no permission_denials key gives refusals None;\n- an empty list gives [];\n- two Bash denials and one Edit denial give two HookRefusal(hook=\"sandbox\", tool=AgentTool.SHELL).\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py (new), module hscaffold.extension.adapter.ai.claude.sandbox.sandbox:\nclass ClaudeCodeSandbox: the Bash sandbox of Claude Code for one headless run, which writes no file.\n- ADAPTER_ID: ClassVar[str] = \"claude-code\"\n- SETTINGS_OPTION: ClassVar[str] = \"--settings\"\n- WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})\n- LINUX_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"bwrap\", \"socat\")\n- MACOS_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"sandbox-exec\",)\n- USER_SETTINGS: ClassVar[str] = \".claude/settings.json\" (below the home folder)\n- LOCAL_SETTINGS: ClassVar[str] = \".claude/settings.local.json\" (below the project root)\n- LACK_REPLACEMENT: ClassVar[str] (the allowed tools, the deny list and the hooks, as before), LACK_MESSAGE: ClassVar[str], REFUSAL_CAUSE: ClassVar[str], REFUSAL_ACTION: ClassVar[str]\n- def __init__(self, platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None: platform defaults to sys.platform; search_path None lets shutil.which read PATH.\n- def writes(self, request: AgentRequest) -> bool: True when request.tools holds edit, write or shell.\n- def available(self) -> bool: a platform starting with \"linux\" needs every LINUX_PROGRAMS found by shutil.which(name, path=search_path); \"darwin\" needs MACOS_PROGRAMS; any other platform (win32, cygwin...) gives False. Starts no process.\n- def settings(self, request: AgentRequest) -> str: json.dumps with sort_keys=True and separators=(\",\", \":\") of {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": <request.sandbox.hosts, or [] when request.sandbox is None>}}}.\n- def arguments(self, request: AgentRequest) -> List[str]: [] when not writes(request) or not available(); else [SETTINGS_OPTION, settings(request)].\n- def lack(self) -> Lack: Lack(capability=AdapterCapability.TOOL_LIMITS, replacement=LACK_REPLACEMENT, message=LACK_MESSAGE).\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: [lack()] when writes(request) and not available(), else [].\n- def check(self, request: AgentRequest) -> None: logs at ERROR then raises SEAdapterHeadlessUnavailable(ADAPTER_ID, REFUSAL_CAUSE, REFUSAL_ACTION) when writes(request), not available(), request.sandbox is not None and request.sandbox.required; returns otherwise.\n- def interactive_on(self, project_root: Path, home_root: Path) -> bool: reads home_root / USER_SETTINGS then project_root / LOCAL_SETTINGS, the later file winning when it sets sandbox.enabled; True only when the winning value is true. A missing file sets nothing; an unreadable or non-JSON file sets nothing and is logged at WARNING. Never writes.\nsrc/hscaffold/extension/adapter/ai/claude/output/output.py, class hscaffold.extension.adapter.ai.claude.output.output.ClaudeCodeOutputReader(AgentOutputReader[Dict[str, JsonValue]]) (existing), new:\n- DENIALS_KEY: ClassVar[str] = \"permission_denials\", DENIAL_TOOL_KEY: ClassVar[str] = \"tool_name\", SHELL_TOOL: ClassVar[str] = \"Bash\", SANDBOX_HOOK: ClassVar[str] = \"sandbox\"\n- def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]: None when the key is absent or not a list; else one HookRefusal(hook=\"sandbox\", tool=AgentTool.SHELL) per entry that is a mapping whose tool_name is \"Bash\", the other entries left out. The AgentOutput that ClaudeCodeAdapter.read_output(stdout, stderr, exit_code) returns carries them in refusals, which the journal already records.\nImports: AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), AgentTool (hscaffold.model.extension.adapter.ai.run.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox: hosts: List[str], required: bool), Lack (hscaffold.model.extension.adapter.ai.lack.lack), AdapterCapability (hscaffold.model.extension.adapter.ai.enums), SEAdapterHeadlessUnavailable(adapter_id, cause, action) (hscaffold.model.extension.adapter.ai.exception), HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal).",
    "done_when": "`uv run pytest --collect-only -q tests/extension/adapter/ai/claude/sandbox tests/extension/adapter/ai/claude/output` collects both classes, and they fail only because ClaudeCodeSandbox and the refusal reading do not exist yet.",
    "interface": "src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py (new), module hscaffold.extension.adapter.ai.claude.sandbox.sandbox:\nclass ClaudeCodeSandbox: the Bash sandbox of Claude Code for one headless run, which writes no file.\n- ADAPTER_ID: ClassVar[str] = \"claude-code\"\n- SETTINGS_OPTION: ClassVar[str] = \"--settings\"\n- WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})\n- LINUX_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"bwrap\", \"socat\")\n- MACOS_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"sandbox-exec\",)\n- USER_SETTINGS: ClassVar[str] = \".claude/settings.json\" (below the home folder)\n- LOCAL_SETTINGS: ClassVar[str] = \".claude/settings.local.json\" (below the project root)\n- LACK_REPLACEMENT: ClassVar[str] (the allowed tools, the deny list and the hooks, as before), LACK_MESSAGE: ClassVar[str], REFUSAL_CAUSE: ClassVar[str], REFUSAL_ACTION: ClassVar[str]\n- def __init__(self, platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None: platform defaults to sys.platform; search_path None lets shutil.which read PATH.\n- def writes(self, request: AgentRequest) -> bool: True when request.tools holds edit, write or shell.\n- def available(self) -> bool: a platform starting with \"linux\" needs every LINUX_PROGRAMS found by shutil.which(name, path=search_path); \"darwin\" needs MACOS_PROGRAMS; any other platform (win32, cygwin...) gives False. Starts no process.\n- def settings(self, request: AgentRequest) -> str: json.dumps with sort_keys=True and separators=(\",\", \":\") of {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": <request.sandbox.hosts, or [] when request.sandbox is None>}}}.\n- def arguments(self, request: AgentRequest) -> List[str]: [] when not writes(request) or not available(); else [SETTINGS_OPTION, settings(request)].\n- def lack(self) -> Lack: Lack(capability=AdapterCapability.TOOL_LIMITS, replacement=LACK_REPLACEMENT, message=LACK_MESSAGE).\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: [lack()] when writes(request) and not available(), else [].\n- def check(self, request: AgentRequest) -> None: logs at ERROR then raises SEAdapterHeadlessUnavailable(ADAPTER_ID, REFUSAL_CAUSE, REFUSAL_ACTION) when writes(request), not available(), request.sandbox is not None and request.sandbox.required; returns otherwise.\n- def interactive_on(self, project_root: Path, home_root: Path) -> bool: reads home_root / USER_SETTINGS then project_root / LOCAL_SETTINGS, the later file winning when it sets sandbox.enabled; True only when the winning value is true. A missing file sets nothing; an unreadable or non-JSON file sets nothing and is logged at WARNING. Never writes.\nsrc/hscaffold/extension/adapter/ai/claude/output/output.py, class hscaffold.extension.adapter.ai.claude.output.output.ClaudeCodeOutputReader(AgentOutputReader[Dict[str, JsonValue]]) (existing), new:\n- DENIALS_KEY: ClassVar[str] = \"permission_denials\", DENIAL_TOOL_KEY: ClassVar[str] = \"tool_name\", SHELL_TOOL: ClassVar[str] = \"Bash\", SANDBOX_HOOK: ClassVar[str] = \"sandbox\"\n- def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]: None when the key is absent or not a list; else one HookRefusal(hook=\"sandbox\", tool=AgentTool.SHELL) per entry that is a mapping whose tool_name is \"Bash\", the other entries left out. The AgentOutput that ClaudeCodeAdapter.read_output(stdout, stderr, exit_code) returns carries them in refusals, which the journal already records.\nImports: AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), AgentTool (hscaffold.model.extension.adapter.ai.run.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox: hosts: List[str], required: bool), Lack (hscaffold.model.extension.adapter.ai.lack.lack), AdapterCapability (hscaffold.model.extension.adapter.ai.enums), SEAdapterHeadlessUnavailable(adapter_id, cause, action) (hscaffold.model.extension.adapter.ai.exception), HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the sandbox in ClaudeCodeAdapter's headless command, its lacks and its settings files",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/adapter/ai/claude/claude/sandbox/test_headless.py",
      "tests/extension/adapter/ai/claude/claude/settings/test_sandbox.py",
      "tests/contract/ai/headless/test_sandbox.py",
      "tests/extension/adapter/ai/claude/claude/test_headless.py",
      "tests/contract/ai/headless/test_contract.py",
      "tests/contract/ai/headless/conftest.py"
    ],
    "brief": "Write the tests of the ClaudeCodeAdapter wiring of the sandbox, before the code. Apply these pages:\n- REQ-T13-15, criteria 1, 3, 4, 6 and 7, and its Tests section (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);\n- I-T05-01 headless_command (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md).\n\ntests/extension/adapter/ai/claude/claude/ holds five files, so the new class goes into its sub-folder sandbox/. In tests/extension/adapter/ai/claude/claude/sandbox/test_headless.py, one TestClaudeCodeSandboxHeadless class. Build the adapter with a stand-in claude executable and ClaudeCodeSandbox(platform=..., search_path=<tmp folder with stand-in bwrap and socat>). Cover these cases:\n- a writing request ends with --allowedTools <names> --settings <json> on an available sandbox;\n- a planner or reviewer request (read and search tools) has no --settings (criterion 3);\n- an unavailable sandbox gives the arguments of today, and lacks_for gives the TOOL_LIMITS lack;\n- a required policy on an unavailable sandbox makes headless_command raise SEAdapterHeadlessUnavailable;\n- the working folder stays the request's worktree.\n\nIn tests/extension/adapter/ai/claude/claude/settings/test_sandbox.py, one TestClaudeCodeSettingsSandbox class: the shipped templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and ci/settings.json hold no \"sandbox\" key, so a person's own sessions are untouched (criterion 6). Read them only.\n\nIn tests/contract/ai/headless/test_sandbox.py, one TestHeadlessSandbox class for the contract: the command line and the settings of a writing run and of a read-only run of Claude Code, and the Codex sandbox unchanged.\n\nUpdate the existing tests/extension/adapter/ai/claude/claude/test_headless.py and tests/contract/ai/headless/test_contract.py and conftest.py only to inject a ClaudeCodeSandbox, so that their expected arguments do not depend on whether bwrap is installed (criterion 7). Use no mocks.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/claude.py, class hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader]) (existing), changed:\n- def __init__(self, executable: Optional[str] = None, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- sandbox (ClaudeCodeSandbox): new attribute, listed under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand: calls self.sandbox.check(request) first, so that headless_command(request) raises SEAdapterHeadlessUnavailable for a required sandbox that cannot run. It then builds the arguments as today and appends self.sandbox.arguments(request) after the --allowedTools pair. A writing run on an available sandbox gives [..., \"--allowedTools\", \"<names>\", \"--settings\", \"<json>\"]; a read-only run, or an unavailable sandbox, gives exactly the arguments of today. working_folder stays request.worktree and stdin_text the prompt.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: super().lacks_for(request) followed by self.sandbox.lacks_for(request).\n- lacks() is unchanged: the machine's sandbox is reported by the doctor's SandboxCheck, and at the start of a run through lacks_for, whose TOOL_LIMITS lack AgentRun already reports.\nClaudeCodeSandbox (hscaffold.extension.adapter.ai.claude.sandbox.sandbox):\n- __init__(platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None)\n- writes(request) -> bool: edit, write or shell in request.tools\n- available() -> bool: linux needs bwrap and socat on search_path, darwin needs sandbox-exec, other platforms give False\n- settings(request) -> str: compact JSON with sorted keys {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": [...]}}}\n- arguments(request) -> List[str]: [] or [\"--settings\", settings(request)]\n- lack() -> Lack, with capability AdapterCapability.TOOL_LIMITS\n- lacks_for(request) -> List[Lack]\n- check(request) -> None: raises SEAdapterHeadlessUnavailable(\"claude-code\", cause, action) for a writing request whose sandbox.required is True on an unavailable sandbox\n- interactive_on(project_root: Path, home_root: Path) -> bool\nThe templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json hold no \"sandbox\" key.\nSandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox): hosts: List[str], required: bool. AgentRequest.sandbox: Optional[SandboxPolicy] = None.",
    "done_when": "`uv run pytest --collect-only -q tests/extension/adapter/ai/claude tests/contract/ai/headless` collects the new classes, and they fail only because the adapter takes no sandbox yet.",
    "interface": "src/hscaffold/extension/adapter/ai/claude/claude.py, class hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader]) (existing), changed:\n- def __init__(self, executable: Optional[str] = None, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- sandbox (ClaudeCodeSandbox): new attribute, listed under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand: calls self.sandbox.check(request) first, so that headless_command(request) raises SEAdapterHeadlessUnavailable for a required sandbox that cannot run. It then builds the arguments as today and appends self.sandbox.arguments(request) after the --allowedTools pair. A writing run on an available sandbox gives [..., \"--allowedTools\", \"<names>\", \"--settings\", \"<json>\"]; a read-only run, or an unavailable sandbox, gives exactly the arguments of today. working_folder stays request.worktree and stdin_text the prompt.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: super().lacks_for(request) followed by self.sandbox.lacks_for(request).\n- lacks() is unchanged: the machine's sandbox is reported by the doctor's SandboxCheck, and at the start of a run through lacks_for, whose TOOL_LIMITS lack AgentRun already reports.\nClaudeCodeSandbox (hscaffold.extension.adapter.ai.claude.sandbox.sandbox):\n- __init__(platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None)\n- writes(request) -> bool: edit, write or shell in request.tools\n- available() -> bool: linux needs bwrap and socat on search_path, darwin needs sandbox-exec, other platforms give False\n- settings(request) -> str: compact JSON with sorted keys {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": [...]}}}\n- arguments(request) -> List[str]: [] or [\"--settings\", settings(request)]\n- lack() -> Lack, with capability AdapterCapability.TOOL_LIMITS\n- lacks_for(request) -> List[Lack]\n- check(request) -> None: raises SEAdapterHeadlessUnavailable(\"claude-code\", cause, action) for a writing request whose sandbox.required is True on an unavailable sandbox\n- interactive_on(project_root: Path, home_root: Path) -> bool\nThe templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json hold no \"sandbox\" key.\nSandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox): hosts: List[str], required: bool. AgentRequest.sandbox: Optional[SandboxPolicy] = None.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: sandbox host catalogue, SandboxPolicyReader and TaskWorker",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/ticket/run/sandbox/test_sandbox.py",
      "tests/module/ticket/run/sandbox/test_sandbox.py",
      "tests/module/ticket/run/worker/sandbox/test_policy.py"
    ],
    "brief": "Write the tests of the sandbox policy of a ticket's agent runs, before the code. Apply REQ-T13-15 criteria 2, 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md).\n\nIn tests/model/module/ticket/run/sandbox/test_sandbox.py, one TestSandboxHostCatalog class with the six model tests of AGENT.md, plus hosts_of for a host that is present and for one that is absent.\n\nIn tests/module/ticket/run/sandbox/test_sandbox.py, one TestSandboxPolicyReader class. Use a tmp project root holding a real harness.yaml and the shipped app.yaml. Cover these cases:\n- the hosts of a GitHub project with the Python pack are exactly api.github.com, files.pythonhosted.org, github.com and pypi.org, nothing else (criterion 2);\n- a git.site adds its host name;\n- a plain host adds nothing;\n- orchestrator.sandbox: required gives required True, and its absence gives False;\n- a missing harness.yaml gives SandboxPolicy();\n- an invalid harness.yaml raises SESandboxConfigUnreadable;\n- an app.yaml without the section raises SESandboxCatalogUnreadable (an AppConfigFile on a tmp file);\n- apply returns the same request with the policy.\n\ntests/module/ticket/run/worker/ holds five files, so in tests/module/ticket/run/worker/sandbox/test_policy.py, one TestTaskWorkerSandbox class: the request the worker stores in `request` after its run carries the policy of the reader it was given. Follow the stand-ins the existing worker tests use (tests/module/ticket/run/worker/test_worker.py, stand_in_ending.py), read-only. Use no mocks.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:\nclass SandboxHostCatalog(BaseModel), extra=\"forbid\", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.\n- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode=\"before\"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.\n- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.\nsrc/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).\nsrc/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:\nclass SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.\n- SECTION: ClassVar[str] = \"sandbox\"; CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n- def catalog(self) -> SandboxHostCatalog: validates app.section(\"sandbox\") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.\n- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.\n- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).\n- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.\n- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().\nsrc/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).\nhscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).\n- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.\nData of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].\nImports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).",
    "done_when": "`uv run pytest --collect-only -q tests/model/module/ticket/run/sandbox tests/module/ticket/run/sandbox tests/module/ticket/run/worker/sandbox` collects the three classes, and they fail only because the new modules and the worker parameter do not exist yet.",
    "interface": "src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:\nclass SandboxHostCatalog(BaseModel), extra=\"forbid\", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.\n- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode=\"before\"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.\n- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.\nsrc/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).\nsrc/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:\nclass SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.\n- SECTION: ClassVar[str] = \"sandbox\"; CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n- def catalog(self) -> SandboxHostCatalog: validates app.section(\"sandbox\") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.\n- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.\n- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).\n- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.\n- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().\nsrc/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).\nhscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).\n- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.\nData of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].\nImports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the doctor's SandboxCheck",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/doctor/sandbox/test_sandbox.py",
      "tests/module/lifecycle/doctor/test_report.py",
      "tests/module/lifecycle/doctor/test_health.py"
    ],
    "brief": "Write the tests of the sandbox lines of `hscaffold doctor`, before the code. Apply these pages:\n- REQ-T13-15, criteria 4 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- the doctor report S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), whose layout does not change.\n\ntests/module/lifecycle/doctor/ holds five files, so the new class goes into the sub-folder sandbox/. In tests/module/lifecycle/doctor/sandbox/test_sandbox.py, one TestSandboxCheck class. Use the ScopeRoots of a tmp project and home, a real HarnessConfig, and ClaudeCodeSandbox(platform=..., search_path=<tmp stand-in programs>). Cover these cases:\n- no line without claude-code in the project's ai-tools;\n- an available sandbox gives only the interactive INFO line;\n- an unavailable sandbox gives an INFO line, or a FAIL line with orchestrator.sandbox: required;\n- the interactive line reads `on` from a home .claude/settings.json with sandbox.enabled true, and `off` with its fix otherwise;\n- no file is written.\n\nUpdate tests/module/lifecycle/doctor/test_report.py and test_health.py only where a report with claude-code now shows the sandbox lines: inject a ClaudeCodeSandbox through Doctor(sandbox=...), so that the expected report does not depend on the machine. A healthy report stays healthy, since INFO lines count as neither problem nor warning. If another doctor test file breaks, report it in blocked_by.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py (new), module hscaffold.module.lifecycle.doctor.sandbox.sandbox:\nclass SandboxCheck: the doctor's lines about Claude Code's sandbox.\n- SUBJECT: ClassVar[str] = \"sandbox\"\n- ON_DETAIL: ClassVar[str] = \"on in your own Claude Code sessions\"\n- OFF_DETAIL: ClassVar[str] = \"off in your own Claude Code sessions\"\n- OFF_FIX: ClassVar[str], which names the user manual page docs/manual/f03-harness-lifecycle.md and its section on the sandbox\n- UNAVAILABLE_DETAIL: ClassVar[str]: it cannot run on this machine, so writing runs go on under the allowed tools, the deny list and the hooks\n- REFUSED_DETAIL: ClassVar[str]: it cannot run on this machine, so orchestrator.sandbox: required refuses every writing run\n- UNAVAILABLE_FIX: ClassVar[str]: install bubblewrap and socat on Linux, or use WSL2 on Windows\n- def __init__(self, roots: ScopeRoots, config: HarnessConfig, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- def checks(self) -> List[DoctorCheck]: [] when no entry of config.ai_tools has entry.id.value == \"claude-code\" and entry.scope == AiToolScope.PROJECT. Otherwise every line is in section CheckSection.PROJECT_SCOPE with subject SUBJECT:\n  - first, only when not self.sandbox.available(), one line with status CheckStatus.INFO, detail UNAVAILABLE_DETAIL and fix UNAVAILABLE_FIX; it is CheckStatus.FAIL with REFUSED_DETAIL instead when config.orchestrator.sandbox is SandboxRequirement.REQUIRED;\n  - then always one CheckStatus.INFO line: ON_DETAIL with no fix when self.sandbox.interactive_on(roots.of(AiToolScope.PROJECT), roots.home) is True, else OFF_DETAIL with fix OFF_FIX.\n  It writes nothing.\nhscaffold.module.lifecycle.doctor.doctor.Doctor(LifecycleFlow) (existing), changed:\n- __init__ gains sandbox: Optional[ClaudeCodeSandbox] = None, just before logger, stored as self.sandbox (None lets SandboxCheck make its own).\n- diagnose(): right after checks.extend(self._pack_checks(config)), under the same condition (config read, not drift_only, project scope installed), it adds checks.extend(SandboxCheck(self.roots, config, self.sandbox).checks()).\nImports: ScopeRoots (hscaffold.model.module.lifecycle.root.roots), HarnessConfig (hscaffold.model.core.config.harness.config.config), DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check), CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums), AiToolScope (hscaffold.model.core.config.ai.tool.enums), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), ClaudeCodeSandbox(platform, search_path, logger) with available() -> bool and interactive_on(project_root, home_root) -> bool (hscaffold.extension.adapter.ai.claude.sandbox.sandbox).",
    "done_when": "`uv run pytest --collect-only -q tests/module/lifecycle/doctor` collects TestSandboxCheck, and the new and updated tests fail only because SandboxCheck and Doctor(sandbox=...) do not exist yet.",
    "interface": "src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py (new), module hscaffold.module.lifecycle.doctor.sandbox.sandbox:\nclass SandboxCheck: the doctor's lines about Claude Code's sandbox.\n- SUBJECT: ClassVar[str] = \"sandbox\"\n- ON_DETAIL: ClassVar[str] = \"on in your own Claude Code sessions\"\n- OFF_DETAIL: ClassVar[str] = \"off in your own Claude Code sessions\"\n- OFF_FIX: ClassVar[str], which names the user manual page docs/manual/f03-harness-lifecycle.md and its section on the sandbox\n- UNAVAILABLE_DETAIL: ClassVar[str]: it cannot run on this machine, so writing runs go on under the allowed tools, the deny list and the hooks\n- REFUSED_DETAIL: ClassVar[str]: it cannot run on this machine, so orchestrator.sandbox: required refuses every writing run\n- UNAVAILABLE_FIX: ClassVar[str]: install bubblewrap and socat on Linux, or use WSL2 on Windows\n- def __init__(self, roots: ScopeRoots, config: HarnessConfig, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- def checks(self) -> List[DoctorCheck]: [] when no entry of config.ai_tools has entry.id.value == \"claude-code\" and entry.scope == AiToolScope.PROJECT. Otherwise every line is in section CheckSection.PROJECT_SCOPE with subject SUBJECT:\n  - first, only when not self.sandbox.available(), one line with status CheckStatus.INFO, detail UNAVAILABLE_DETAIL and fix UNAVAILABLE_FIX; it is CheckStatus.FAIL with REFUSED_DETAIL instead when config.orchestrator.sandbox is SandboxRequirement.REQUIRED;\n  - then always one CheckStatus.INFO line: ON_DETAIL with no fix when self.sandbox.interactive_on(roots.of(AiToolScope.PROJECT), roots.home) is True, else OFF_DETAIL with fix OFF_FIX.\n  It writes nothing.\nhscaffold.module.lifecycle.doctor.doctor.Doctor(LifecycleFlow) (existing), changed:\n- __init__ gains sandbox: Optional[ClaudeCodeSandbox] = None, just before logger, stored as self.sandbox (None lets SandboxCheck make its own).\n- diagnose(): right after checks.extend(self._pack_checks(config)), under the same condition (config read, not drift_only, project scope installed), it adds checks.extend(SandboxCheck(self.roots, config, self.sandbox).checks()).\nImports: ScopeRoots (hscaffold.model.module.lifecycle.root.roots), HarnessConfig (hscaffold.model.core.config.harness.config.config), DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check), CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums), AiToolScope (hscaffold.model.core.config.ai.tool.enums), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), ClaudeCodeSandbox(platform, search_path, logger) with available() -> bool and interactive_on(project_root, home_root) -> bool (hscaffold.extension.adapter.ai.claude.sandbox.sandbox).",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Data: sandbox hosts and package indexes in app.yaml",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K06"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Add the data of the sandbox's network to src/hscaffold/conf/app.yaml (D38: kebab-case keys). This applies REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md): the allowed hosts are the project's Git host and the package indexes that the chosen language packs declare, in each pack's data. Make three changes:\n1. A new top-level section `sandbox:` with `git-hosts:` mapping github to [api.github.com, github.com], gitlab to [gitlab.com], bitbucket to [api.bitbucket.org, bitbucket.org] and plain to [].\n2. Under `pack.python`, `package-indexes: [files.pythonhosted.org, pypi.org]`.\n3. Under `pack.typescript`, `package-indexes: [registry.npmjs.org]`.\n\nChange nothing else in the file. The tests of K03 and K06 read these values.",
    "done_when": "`uv run python -c \"import yaml; d=yaml.safe_load(open('src/hscaffold/conf/app.yaml', encoding='utf-8')); assert d['sandbox']['git-hosts']['github']==['api.github.com','github.com']; assert d['pack']['python']['package-indexes']==['files.pythonhosted.org','pypi.org']; assert d['pack']['typescript']['package-indexes']==['registry.npmjs.org']\"` exits 0.",
    "interface": "",
    "wave": 2
  },
  {
    "id": "K09",
    "title": "SandboxPolicy model and AgentRequest.sandbox",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/extension/adapter/ai/run/sandbox/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py",
      "src/hscaffold/model/extension/adapter/ai/run/sandbox/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py",
      "src/hscaffold/model/extension/adapter/ai/run/request/request.py",
      "src/hscaffold/model/extension/adapter/ai/run/request/exception/__init__.py",
      "src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py"
    ],
    "brief": "Create the SandboxPolicy model and add the optional sandbox field to AgentRequest, as the interface says. This applies REQ-T13-15 criteria 1, 2 and 4 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Follow AGENT.md Pydantic models (D37):\n- every field has Field(description=...) and a validate_<field> with mode=\"before\";\n- the model imports only hscaffold.model and hscaffold.core.exception, and never logs;\n- the exceptions are grouped in sandbox_policy_exceptions.py, their base first, re-exported in a sorted __all__;\n- docstrings are Google style, in British English.\n\nThe tests are those of K01.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py, module hscaffold.model.extension.adapter.ai.run.sandbox.sandbox:\nclass SandboxPolicy(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The sandbox a writing agent run asks for.\n- hosts: List[str] = Field(default_factory=list): the network hosts the run may reach. validate_hosts (mode=\"before\"): None gives []; a list of strings, each stripped and lower-cased, non-empty, holding no \"://\", no \"/\" and no whitespace, returned sorted with duplicates removed; anything else raises SESandboxPolicyInvalidHosts.\n- required: bool = Field(default=False): whether a writing run is refused when the sandbox cannot run. validate_required (mode=\"before\"): None gives False; a bool as is; anything else, an int included, raises SESandboxPolicyInvalidRequired.\nsrc/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.extension.adapter.ai.run.sandbox.exception:\n- SEInvalidSandboxPolicyException(SEInvalidModelException), first in the file\n- SESandboxPolicyInvalidHosts(SEInvalidSandboxPolicyException)\n- SESandboxPolicyInvalidRequired(SEInvalidSandboxPolicyException)\nEach is raised with two strings, the cause then the action, such as \"Invalid hosts: {value!r}.\" then \"Must be a list of host names, such as [pypi.org].\"\nhscaffold.model.extension.adapter.ai.run.request.request.AgentRequest (existing, frozen, extra=\"forbid\"), new last field:\n- sandbox: Optional[SandboxPolicy] = Field(default=None): the sandbox of a writing run, None when the caller names none. validate_sandbox (mode=\"before\"): None gives None; a SandboxPolicy as is; a dict goes through SandboxPolicy.model_validate, and its refusal (SEInvalidSandboxPolicyException or ValidationError) raises SEAgentRequestInvalidSandbox from the error; anything else raises SEAgentRequestInvalidSandbox.\n- SEAgentRequestInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.extension.adapter.ai.run.request.exception.",
    "done_when": "`uv run pytest tests/model/extension/adapter/ai/run -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/model/extension/adapter/ai/run/sandbox/sandbox.py, module hscaffold.model.extension.adapter.ai.run.sandbox.sandbox:\nclass SandboxPolicy(BaseModel), model_config = ConfigDict(extra=\"forbid\", frozen=True). The sandbox a writing agent run asks for.\n- hosts: List[str] = Field(default_factory=list): the network hosts the run may reach. validate_hosts (mode=\"before\"): None gives []; a list of strings, each stripped and lower-cased, non-empty, holding no \"://\", no \"/\" and no whitespace, returned sorted with duplicates removed; anything else raises SESandboxPolicyInvalidHosts.\n- required: bool = Field(default=False): whether a writing run is refused when the sandbox cannot run. validate_required (mode=\"before\"): None gives False; a bool as is; anything else, an int included, raises SESandboxPolicyInvalidRequired.\nsrc/hscaffold/model/extension/adapter/ai/run/sandbox/exception/sandbox_policy_exceptions.py, re-exported in a sorted __all__ by hscaffold.model.extension.adapter.ai.run.sandbox.exception:\n- SEInvalidSandboxPolicyException(SEInvalidModelException), first in the file\n- SESandboxPolicyInvalidHosts(SEInvalidSandboxPolicyException)\n- SESandboxPolicyInvalidRequired(SEInvalidSandboxPolicyException)\nEach is raised with two strings, the cause then the action, such as \"Invalid hosts: {value!r}.\" then \"Must be a list of host names, such as [pypi.org].\"\nhscaffold.model.extension.adapter.ai.run.request.request.AgentRequest (existing, frozen, extra=\"forbid\"), new last field:\n- sandbox: Optional[SandboxPolicy] = Field(default=None): the sandbox of a writing run, None when the caller names none. validate_sandbox (mode=\"before\"): None gives None; a SandboxPolicy as is; a dict goes through SandboxPolicy.model_validate, and its refusal (SEInvalidSandboxPolicyException or ValidationError) raises SEAgentRequestInvalidSandbox from the error; anything else raises SEAgentRequestInvalidSandbox.\n- SEAgentRequestInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/extension/adapter/ai/run/request/exception/agent_request_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.extension.adapter.ai.run.request.exception.",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "orchestrator.sandbox key and SandboxRequirement enum",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/core/config/orchestrator/enums.py",
      "src/hscaffold/model/core/config/orchestrator/config.py",
      "src/hscaffold/model/core/config/orchestrator/exception/__init__.py",
      "src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py"
    ],
    "brief": "Add the `orchestrator.sandbox` key of harness.yaml, whose only value is `required`, as the interface says. This applies REQ-T13-15 criteria 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and the orchestrator section of docs/technical/configuration.md. An absent key keeps today's behaviour, and the dump leaves it out, so a harness.yaml without it is written back unchanged.\n\nStart from config.py as develop has it. Change config.py only by the field, its validator and the serializer's omitted tuple. Follow AGENT.md: the enum goes in enums.py with @unique and its member under Attributes, the exception in the grouped file sorted after the base and re-exported in sorted order, and every message is one sentence per line. The tests are those of K02.\n\nInterface (the tests and the code meet on it): src/hscaffold/model/core/config/orchestrator/enums.py (new), module hscaffold.model.core.config.orchestrator.enums:\n- @unique class SandboxRequirement(StrEnum), its members under Attributes: REQUIRED = \"required\".\nhscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) (existing), new field after credit:\n- sandbox: Optional[SandboxRequirement] = Field(default=None, description=\"Whether a writing Claude Code run needs the sandbox, absent unless written.\"). Its harness.yaml key is orchestrator.sandbox.\n- validate_sandbox (mode=\"before\"): None gives None; a SandboxRequirement as is; the string \"required\", stripped, gives SandboxRequirement.REQUIRED; anything else raises SEOrchestratorConfigInvalidSandbox(\"Invalid orchestrator.sandbox: {value!r}.\", \"Must be required, or left out.\").\n- serialize_section also leaves out \"sandbox\" while it is None, as it does workflow, routing, throttle, hand-back-wait-s and credit.\n- SEOrchestratorConfigInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.core.config.orchestrator.exception.",
    "done_when": "`uv run pytest tests/model/core/config/orchestrator -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/model/core/config/orchestrator/enums.py (new), module hscaffold.model.core.config.orchestrator.enums:\n- @unique class SandboxRequirement(StrEnum), its members under Attributes: REQUIRED = \"required\".\nhscaffold.model.core.config.orchestrator.config.OrchestratorConfig(HarnessSection) (existing), new field after credit:\n- sandbox: Optional[SandboxRequirement] = Field(default=None, description=\"Whether a writing Claude Code run needs the sandbox, absent unless written.\"). Its harness.yaml key is orchestrator.sandbox.\n- validate_sandbox (mode=\"before\"): None gives None; a SandboxRequirement as is; the string \"required\", stripped, gives SandboxRequirement.REQUIRED; anything else raises SEOrchestratorConfigInvalidSandbox(\"Invalid orchestrator.sandbox: {value!r}.\", \"Must be required, or left out.\").\n- serialize_section also leaves out \"sandbox\" while it is None, as it does workflow, routing, throttle, hand-back-wait-s and credit.\n- SEOrchestratorConfigInvalidSandbox, a subclass of the model's base exception (the first class of src/hscaffold/model/core/config/orchestrator/exception/orchestrator_config_exceptions.py), is added to that file and re-exported, sorted, by hscaffold.model.core.config.orchestrator.exception.",
    "wave": 2
  },
  {
    "id": "K14",
    "title": "SandboxHostCatalog model",
    "agent": "implementer",
    "depends_on": [
      "K06"
    ],
    "files": [
      "src/hscaffold/model/module/ticket/run/sandbox/__init__.py",
      "src/hscaffold/model/module/ticket/run/sandbox/sandbox.py",
      "src/hscaffold/model/module/ticket/run/sandbox/exception/__init__.py",
      "src/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py"
    ],
    "brief": "Create the SandboxHostCatalog model of the `sandbox` section of app.yaml, as the interface says: the network hosts of each Git host. It applies REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md). Write only the model files: SandboxPolicyReader and the TaskWorker change belong to K15. Follow AGENT.md Pydantic models (D37):\n- map the kebab-case key git-hosts as the other catalogues of app.yaml do (read one, such as the agent-kinds catalogue, for the pattern);\n- every field has Field(description=...) and a validate_<field> with mode=\"before\";\n- extra=\"forbid\" and frozen=True;\n- the model never logs;\n- the exceptions are grouped, base first, re-exported in sorted order.\n\nThe tests are those of K06 (tests/model/module/ticket/run/sandbox/test_sandbox.py).\n\nInterface (the tests and the code meet on it): src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:\nclass SandboxHostCatalog(BaseModel), extra=\"forbid\", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.\n- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode=\"before\"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.\n- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.\nsrc/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).\nsrc/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:\nclass SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.\n- SECTION: ClassVar[str] = \"sandbox\"; CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n- def catalog(self) -> SandboxHostCatalog: validates app.section(\"sandbox\") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.\n- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.\n- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).\n- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.\n- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().\nsrc/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).\nhscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).\n- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.\nData of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].\nImports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).",
    "done_when": "`uv run pytest tests/model/module/ticket/run/sandbox -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:\nclass SandboxHostCatalog(BaseModel), extra=\"forbid\", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.\n- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode=\"before\"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.\n- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.\nsrc/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).\nsrc/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:\nclass SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.\n- SECTION: ClassVar[str] = \"sandbox\"; CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n- def catalog(self) -> SandboxHostCatalog: validates app.section(\"sandbox\") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.\n- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.\n- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).\n- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.\n- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().\nsrc/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).\nhscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).\n- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.\nData of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].\nImports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "LanguagePack.package_indexes",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K08"
    ],
    "files": [
      "src/hscaffold/extension/pack/pack.py"
    ],
    "brief": "Add the optional operation package_indexes to the LanguagePack interface (I-T02-01), as the interface says. It reads the `package-indexes` key of the pack's entry of app.yaml, as mergeable_files reads its key. This applies REQ-T13-15 criterion 2 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md): a list in each pack's data. Keep it out of OPERATIONS and not abstract, so that the registry's check of an older pack is unchanged. Follow AGENT.md logging (DEBUG for an absent key, WARNING for a dropped entry), docstrings with Notes saying it is optional, and no hard-coded data. The tests are those of K03; the data is written by K08.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/pack/pack.py, class hscaffold.extension.pack.pack.LanguagePack(ABC) (existing), new optional operation of I-T02-01, neither abstract nor in OPERATIONS:\n- PACKAGE_INDEXES_KEY: ClassVar[str] = \"package-indexes\"\n- def package_indexes(self) -> List[str]: the package indexes the pack's tools download from, which a writing agent run may reach. Reads AppConfigFile().find(\"pack\", self.describe().id, \"package-indexes\"); returns its string entries stripped and lower-cased, empty ones left out, sorted, duplicates removed; [] when the key is absent or not a list (logged at DEBUG); an entry that is not a non-empty string is left out and logged at WARNING. Raises nothing for the data.\nData of src/hscaffold/conf/app.yaml, written by another task: pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org]. So the Python pack of src/hscaffold/extension/pack/python/python.py returns [\"files.pythonhosted.org\", \"pypi.org\"], the TypeScript pack of src/hscaffold/extension/pack/typescript/typescript.py returns [\"registry.npmjs.org\"], and a pack with no key returns [].",
    "done_when": "`uv run pytest tests/extension/pack -n 2` passes, `uv run ruff check` and `uv run mypy` pass on src/hscaffold/extension/pack/pack.py, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/extension/pack/pack.py, class hscaffold.extension.pack.pack.LanguagePack(ABC) (existing), new optional operation of I-T02-01, neither abstract nor in OPERATIONS:\n- PACKAGE_INDEXES_KEY: ClassVar[str] = \"package-indexes\"\n- def package_indexes(self) -> List[str]: the package indexes the pack's tools download from, which a writing agent run may reach. Reads AppConfigFile().find(\"pack\", self.describe().id, \"package-indexes\"); returns its string entries stripped and lower-cased, empty ones left out, sorted, duplicates removed; [] when the key is absent or not a list (logged at DEBUG); an entry that is not a non-empty string is left out and logged at WARNING. Raises nothing for the data.\nData of src/hscaffold/conf/app.yaml, written by another task: pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org]. So the Python pack of src/hscaffold/extension/pack/python/python.py returns [\"files.pythonhosted.org\", \"pypi.org\"], the TypeScript pack of src/hscaffold/extension/pack/typescript/typescript.py returns [\"registry.npmjs.org\"], and a pack with no key returns [].",
    "wave": 3
  },
  {
    "id": "K12",
    "title": "ClaudeCodeSandbox and the sandbox refusals of the Claude output reader",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K09"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/sandbox/__init__.py",
      "src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py",
      "src/hscaffold/extension/adapter/ai/claude/output/output.py"
    ],
    "brief": "Create ClaudeCodeSandbox, and make ClaudeCodeOutputReader read the commands that a run's permission denials name as sandbox refusals, as the interface says. Apply these pages:\n- REQ-T13-15, criteria 1, 2, 4, 5 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- REQ-T06-27 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md);\n- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md);\n- the vendor's pages cited by REQ-T13-15 (https://code.claude.com/docs/en/sandboxing).\n\nBefore you write the settings keys, check them and `--settings` (a file path or a JSON string) against the vendor's sandboxing and settings documentation. If a key differs, keep the interface's methods, put the documented key in the ClassVars, and report it under assumptions. The sandbox's default write access (the working folder, which is the worktree, and the tool's temporary folder) gives the write limit, so no filesystem key is written.\n\n`available` starts no process (process-runnable rule): it only looks programs up with shutil.which. `interactive_on` only reads files, opened with encoding=\"utf-8\", and never writes. Follow AGENT.md:\n- the logger is the last constructor argument and the class stores it itself;\n- logging is lazy;\n- each raise is preceded by an ERROR log;\n- messages are one sentence per line;\n- no Any or object in annotations, and no public method returns a dict.\n\nThe tests are those of K04.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py (new), module hscaffold.extension.adapter.ai.claude.sandbox.sandbox:\nclass ClaudeCodeSandbox: the Bash sandbox of Claude Code for one headless run, which writes no file.\n- ADAPTER_ID: ClassVar[str] = \"claude-code\"\n- SETTINGS_OPTION: ClassVar[str] = \"--settings\"\n- WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})\n- LINUX_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"bwrap\", \"socat\")\n- MACOS_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"sandbox-exec\",)\n- USER_SETTINGS: ClassVar[str] = \".claude/settings.json\" (below the home folder)\n- LOCAL_SETTINGS: ClassVar[str] = \".claude/settings.local.json\" (below the project root)\n- LACK_REPLACEMENT: ClassVar[str] (the allowed tools, the deny list and the hooks, as before), LACK_MESSAGE: ClassVar[str], REFUSAL_CAUSE: ClassVar[str], REFUSAL_ACTION: ClassVar[str]\n- def __init__(self, platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None: platform defaults to sys.platform; search_path None lets shutil.which read PATH.\n- def writes(self, request: AgentRequest) -> bool: True when request.tools holds edit, write or shell.\n- def available(self) -> bool: a platform starting with \"linux\" needs every LINUX_PROGRAMS found by shutil.which(name, path=search_path); \"darwin\" needs MACOS_PROGRAMS; any other platform (win32, cygwin...) gives False. Starts no process.\n- def settings(self, request: AgentRequest) -> str: json.dumps with sort_keys=True and separators=(\",\", \":\") of {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": <request.sandbox.hosts, or [] when request.sandbox is None>}}}.\n- def arguments(self, request: AgentRequest) -> List[str]: [] when not writes(request) or not available(); else [SETTINGS_OPTION, settings(request)].\n- def lack(self) -> Lack: Lack(capability=AdapterCapability.TOOL_LIMITS, replacement=LACK_REPLACEMENT, message=LACK_MESSAGE).\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: [lack()] when writes(request) and not available(), else [].\n- def check(self, request: AgentRequest) -> None: logs at ERROR then raises SEAdapterHeadlessUnavailable(ADAPTER_ID, REFUSAL_CAUSE, REFUSAL_ACTION) when writes(request), not available(), request.sandbox is not None and request.sandbox.required; returns otherwise.\n- def interactive_on(self, project_root: Path, home_root: Path) -> bool: reads home_root / USER_SETTINGS then project_root / LOCAL_SETTINGS, the later file winning when it sets sandbox.enabled; True only when the winning value is true. A missing file sets nothing; an unreadable or non-JSON file sets nothing and is logged at WARNING. Never writes.\nsrc/hscaffold/extension/adapter/ai/claude/output/output.py, class hscaffold.extension.adapter.ai.claude.output.output.ClaudeCodeOutputReader(AgentOutputReader[Dict[str, JsonValue]]) (existing), new:\n- DENIALS_KEY: ClassVar[str] = \"permission_denials\", DENIAL_TOOL_KEY: ClassVar[str] = \"tool_name\", SHELL_TOOL: ClassVar[str] = \"Bash\", SANDBOX_HOOK: ClassVar[str] = \"sandbox\"\n- def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]: None when the key is absent or not a list; else one HookRefusal(hook=\"sandbox\", tool=AgentTool.SHELL) per entry that is a mapping whose tool_name is \"Bash\", the other entries left out. The AgentOutput that ClaudeCodeAdapter.read_output(stdout, stderr, exit_code) returns carries them in refusals, which the journal already records.\nImports: AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), AgentTool (hscaffold.model.extension.adapter.ai.run.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox: hosts: List[str], required: bool), Lack (hscaffold.model.extension.adapter.ai.lack.lack), AdapterCapability (hscaffold.model.extension.adapter.ai.enums), SEAdapterHeadlessUnavailable(adapter_id, cause, action) (hscaffold.model.extension.adapter.ai.exception), HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal).",
    "done_when": "`uv run pytest tests/extension/adapter/ai/claude/sandbox tests/extension/adapter/ai/claude/output -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/extension/adapter/ai/claude/sandbox/sandbox.py (new), module hscaffold.extension.adapter.ai.claude.sandbox.sandbox:\nclass ClaudeCodeSandbox: the Bash sandbox of Claude Code for one headless run, which writes no file.\n- ADAPTER_ID: ClassVar[str] = \"claude-code\"\n- SETTINGS_OPTION: ClassVar[str] = \"--settings\"\n- WRITING_TOOLS: ClassVar[FrozenSet[AgentTool]] = frozenset({AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL})\n- LINUX_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"bwrap\", \"socat\")\n- MACOS_PROGRAMS: ClassVar[Tuple[str, ...]] = (\"sandbox-exec\",)\n- USER_SETTINGS: ClassVar[str] = \".claude/settings.json\" (below the home folder)\n- LOCAL_SETTINGS: ClassVar[str] = \".claude/settings.local.json\" (below the project root)\n- LACK_REPLACEMENT: ClassVar[str] (the allowed tools, the deny list and the hooks, as before), LACK_MESSAGE: ClassVar[str], REFUSAL_CAUSE: ClassVar[str], REFUSAL_ACTION: ClassVar[str]\n- def __init__(self, platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None) -> None: platform defaults to sys.platform; search_path None lets shutil.which read PATH.\n- def writes(self, request: AgentRequest) -> bool: True when request.tools holds edit, write or shell.\n- def available(self) -> bool: a platform starting with \"linux\" needs every LINUX_PROGRAMS found by shutil.which(name, path=search_path); \"darwin\" needs MACOS_PROGRAMS; any other platform (win32, cygwin...) gives False. Starts no process.\n- def settings(self, request: AgentRequest) -> str: json.dumps with sort_keys=True and separators=(\",\", \":\") of {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": <request.sandbox.hosts, or [] when request.sandbox is None>}}}.\n- def arguments(self, request: AgentRequest) -> List[str]: [] when not writes(request) or not available(); else [SETTINGS_OPTION, settings(request)].\n- def lack(self) -> Lack: Lack(capability=AdapterCapability.TOOL_LIMITS, replacement=LACK_REPLACEMENT, message=LACK_MESSAGE).\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: [lack()] when writes(request) and not available(), else [].\n- def check(self, request: AgentRequest) -> None: logs at ERROR then raises SEAdapterHeadlessUnavailable(ADAPTER_ID, REFUSAL_CAUSE, REFUSAL_ACTION) when writes(request), not available(), request.sandbox is not None and request.sandbox.required; returns otherwise.\n- def interactive_on(self, project_root: Path, home_root: Path) -> bool: reads home_root / USER_SETTINGS then project_root / LOCAL_SETTINGS, the later file winning when it sets sandbox.enabled; True only when the winning value is true. A missing file sets nothing; an unreadable or non-JSON file sets nothing and is logged at WARNING. Never writes.\nsrc/hscaffold/extension/adapter/ai/claude/output/output.py, class hscaffold.extension.adapter.ai.claude.output.output.ClaudeCodeOutputReader(AgentOutputReader[Dict[str, JsonValue]]) (existing), new:\n- DENIALS_KEY: ClassVar[str] = \"permission_denials\", DENIAL_TOOL_KEY: ClassVar[str] = \"tool_name\", SHELL_TOOL: ClassVar[str] = \"Bash\", SANDBOX_HOOK: ClassVar[str] = \"sandbox\"\n- def _refusals(self, payload: Dict[str, JsonValue]) -> Optional[List[HookRefusal]]: None when the key is absent or not a list; else one HookRefusal(hook=\"sandbox\", tool=AgentTool.SHELL) per entry that is a mapping whose tool_name is \"Bash\", the other entries left out. The AgentOutput that ClaudeCodeAdapter.read_output(stdout, stderr, exit_code) returns carries them in refusals, which the journal already records.\nImports: AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), AgentTool (hscaffold.model.extension.adapter.ai.run.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox: hosts: List[str], required: bool), Lack (hscaffold.model.extension.adapter.ai.lack.lack), AdapterCapability (hscaffold.model.extension.adapter.ai.enums), SEAdapterHeadlessUnavailable(adapter_id, cause, action) (hscaffold.model.extension.adapter.ai.exception), HookRefusal (hscaffold.model.extension.adapter.ai.run.refusal.refusal).",
    "wave": 3
  },
  {
    "id": "K20",
    "title": "Configuration documents: model/core/config README, conf README and configuration page",
    "agent": "doc-writer",
    "depends_on": [
      "K08",
      "K10"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/conf/README.md",
      "docs/technical/configuration.md",
      "docs/technical/interfaces/language-pack.md"
    ],
    "brief": "Document the new `orchestrator.sandbox` key and the new data of app.yaml:\n- In src/hscaffold/model/core/config/README.md: SandboxRequirement in orchestrator/enums.py, the field and its refusal.\n- In src/hscaffold/conf/README.md: the new `sandbox.git-hosts` section, and the `package-indexes` key of each pack's entry.\n- In docs/technical/configuration.md, in its orchestrator section: `sandbox: required`, left out by default. An absent key keeps writing runs going under today's guards where the sandbox cannot run; `required` refuses them.\n\nLink REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). The READMEs follow the readme skill's shape (TKT-29). Start from the two READMEs as develop has them. Draw no graph. Also document LanguagePack.package_indexes (added by K11 in src/hscaffold/extension/pack/pack.py) on docs/technical/interfaces/language-pack.md, with its signature exactly as in the class, so that tests/layout/documentation/technical/test_interface.py passes.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` print nothing, and docs/technical/configuration.md documents orchestrator.sandbox. uv run pytest tests/layout/documentation/technical/test_interface.py -q -n 2 passes.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "ClaudeCodeAdapter passes the sandbox settings to writing runs",
    "agent": "implementer",
    "depends_on": [
      "K05",
      "K12"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/claude.py"
    ],
    "brief": "Wire ClaudeCodeSandbox into ClaudeCodeAdapter, as the interface says. Apply these pages:\n- REQ-T13-15, criteria 1, 3, 4, 6 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);\n- I-T05-01 headless_command (docs/specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md).\n\nStart from claude.py as develop has it. Keep the change to the constructor, the new attribute, the check and arguments calls in _headless_command, and a lacks_for override. Update the class docstring: its Attributes, and its Notes on the sandbox of a writing run and the lack it reports when the sandbox cannot run. Leave lacks() and LACKS unchanged, and write no sandbox key into any template. The tests are those of K05.\n\nInterface (the tests and the code meet on it): src/hscaffold/extension/adapter/ai/claude/claude.py, class hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader]) (existing), changed:\n- def __init__(self, executable: Optional[str] = None, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- sandbox (ClaudeCodeSandbox): new attribute, listed under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand: calls self.sandbox.check(request) first, so that headless_command(request) raises SEAdapterHeadlessUnavailable for a required sandbox that cannot run. It then builds the arguments as today and appends self.sandbox.arguments(request) after the --allowedTools pair. A writing run on an available sandbox gives [..., \"--allowedTools\", \"<names>\", \"--settings\", \"<json>\"]; a read-only run, or an unavailable sandbox, gives exactly the arguments of today. working_folder stays request.worktree and stdin_text the prompt.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: super().lacks_for(request) followed by self.sandbox.lacks_for(request).\n- lacks() is unchanged: the machine's sandbox is reported by the doctor's SandboxCheck, and at the start of a run through lacks_for, whose TOOL_LIMITS lack AgentRun already reports.\nClaudeCodeSandbox (hscaffold.extension.adapter.ai.claude.sandbox.sandbox):\n- __init__(platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None)\n- writes(request) -> bool: edit, write or shell in request.tools\n- available() -> bool: linux needs bwrap and socat on search_path, darwin needs sandbox-exec, other platforms give False\n- settings(request) -> str: compact JSON with sorted keys {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": [...]}}}\n- arguments(request) -> List[str]: [] or [\"--settings\", settings(request)]\n- lack() -> Lack, with capability AdapterCapability.TOOL_LIMITS\n- lacks_for(request) -> List[Lack]\n- check(request) -> None: raises SEAdapterHeadlessUnavailable(\"claude-code\", cause, action) for a writing request whose sandbox.required is True on an unavailable sandbox\n- interactive_on(project_root: Path, home_root: Path) -> bool\nThe templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json hold no \"sandbox\" key.\nSandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox): hosts: List[str], required: bool. AgentRequest.sandbox: Optional[SandboxPolicy] = None.",
    "done_when": "`uv run pytest tests/extension/adapter/ai/claude tests/contract/ai -n 2` passes, `uv run ruff check` and `uv run mypy` pass on claude.py, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/extension/adapter/ai/claude/claude.py, class hscaffold.extension.adapter.ai.claude.claude.ClaudeCodeAdapter(AiToolAdapter[ClaudeCodeOutputReader]) (existing), changed:\n- def __init__(self, executable: Optional[str] = None, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- sandbox (ClaudeCodeSandbox): new attribute, listed under Attributes.\n- _headless_command(self, executable: str, request: AgentRequest, model: str) -> HeadlessCommand: calls self.sandbox.check(request) first, so that headless_command(request) raises SEAdapterHeadlessUnavailable for a required sandbox that cannot run. It then builds the arguments as today and appends self.sandbox.arguments(request) after the --allowedTools pair. A writing run on an available sandbox gives [..., \"--allowedTools\", \"<names>\", \"--settings\", \"<json>\"]; a read-only run, or an unavailable sandbox, gives exactly the arguments of today. working_folder stays request.worktree and stdin_text the prompt.\n- def lacks_for(self, request: AgentRequest) -> List[Lack]: super().lacks_for(request) followed by self.sandbox.lacks_for(request).\n- lacks() is unchanged: the machine's sandbox is reported by the doctor's SandboxCheck, and at the start of a run through lacks_for, whose TOOL_LIMITS lack AgentRun already reports.\nClaudeCodeSandbox (hscaffold.extension.adapter.ai.claude.sandbox.sandbox):\n- __init__(platform: Optional[str] = None, search_path: Optional[str] = None, logger: Optional[Logger] = None)\n- writes(request) -> bool: edit, write or shell in request.tools\n- available() -> bool: linux needs bwrap and socat on search_path, darwin needs sandbox-exec, other platforms give False\n- settings(request) -> str: compact JSON with sorted keys {\"sandbox\": {\"allowUnsandboxedCommands\": false, \"enabled\": true, \"network\": {\"allowedDomains\": [...]}}}\n- arguments(request) -> List[str]: [] or [\"--settings\", settings(request)]\n- lack() -> Lack, with capability AdapterCapability.TOOL_LIMITS\n- lacks_for(request) -> List[Lack]\n- check(request) -> None: raises SEAdapterHeadlessUnavailable(\"claude-code\", cause, action) for a writing request whose sandbox.required is True on an unavailable sandbox\n- interactive_on(project_root: Path, home_root: Path) -> bool\nThe templates src/hscaffold/conf/templates/adapter/ai/claude/settings.json and src/hscaffold/conf/templates/adapter/ai/claude/ci/settings.json hold no \"sandbox\" key.\nSandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox): hosts: List[str], required: bool. AgentRequest.sandbox: Optional[SandboxPolicy] = None.",
    "wave": 4
  },
  {
    "id": "K15",
    "title": "SandboxPolicyReader and TaskWorker's sandboxed requests",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K08",
      "K09",
      "K10",
      "K11",
      "K14"
    ],
    "files": [
      "src/hscaffold/module/ticket/run/sandbox/__init__.py",
      "src/hscaffold/module/ticket/run/sandbox/sandbox.py",
      "src/hscaffold/module/ticket/run/sandbox/exception/__init__.py",
      "src/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py",
      "src/hscaffold/module/ticket/run/worker/worker.py"
    ],
    "brief": "Create SandboxPolicyReader and its error family, and make TaskWorker apply the policy to the request of each agent run, as the interface says. Apply REQ-T13-15 criteria 1, 2, 4 and 7 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). The hosts are the project's Git host and the package indexes of the chosen packs, and nothing else.\n\nThe module layer may import model, core, extension and engine, and module/setup's PackSet. Keep the worker change to the new constructor parameter, the attribute and the apply call. Do not change the worker factory: it passes its arguments by position up to instruction. Follow AGENT.md:\n- the logger is the last argument and the class stores it itself;\n- each raise is preceded by an ERROR log, with the cause kept (`from error`);\n- logging is lazy;\n- no dict is returned by a public method;\n- docstrings are complete.\n\nThe tests are those of K06 (tests/module/ticket/run/sandbox and tests/module/ticket/run/worker/sandbox).\n\nInterface (the tests and the code meet on it): src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:\nclass SandboxHostCatalog(BaseModel), extra=\"forbid\", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.\n- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode=\"before\"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.\n- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.\nsrc/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).\nsrc/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:\nclass SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.\n- SECTION: ClassVar[str] = \"sandbox\"; CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n- def catalog(self) -> SandboxHostCatalog: validates app.section(\"sandbox\") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.\n- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.\n- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).\n- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.\n- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().\nsrc/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).\nhscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).\n- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.\nData of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].\nImports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).",
    "done_when": "`uv run pytest tests/module/ticket/run -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/model/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.model.module.ticket.run.sandbox.sandbox:\nclass SandboxHostCatalog(BaseModel), extra=\"forbid\", frozen=True: the sandbox section of app.yaml, its keys kebab-case as the other catalogues of app.yaml map them.\n- git_hosts: Dict[GitHost, List[str]] = Field(default_factory=dict), key git-hosts: the network hosts of each Git host. validate_git_hosts (mode=\"before\"): None gives {}; a mapping of GitHost values to lists of non-empty host names, stripped and lower-cased; anything else raises SESandboxHostCatalogInvalidGitHosts.\n- def hosts_of(self, host: GitHost) -> List[str]: the hosts of one Git host, [] when absent.\nsrc/hscaffold/model/module/ticket/run/sandbox/exception/sandbox_host_catalog_exceptions.py, re-exported by hscaffold.model.module.ticket.run.sandbox.exception: SEInvalidSandboxHostCatalogException(SEInvalidModelException), first; SESandboxHostCatalogInvalidGitHosts(SEInvalidSandboxHostCatalogException).\nsrc/hscaffold/module/ticket/run/sandbox/sandbox.py (new), module hscaffold.module.ticket.run.sandbox.sandbox:\nclass SandboxPolicyReader: reads the sandbox policy of a ticket's agent runs.\n- SECTION: ClassVar[str] = \"sandbox\"; CONFIG_FILE: ClassVar[str] = \"harness.yaml\"\n- def __init__(self, root: Path, packs: Optional[PackSet] = None, app: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None\n- def catalog(self) -> SandboxHostCatalog: validates app.section(\"sandbox\") once. Logs at ERROR, then raises SESandboxCatalogUnreadable from SEAppConfigUnreadable, SEAppConfigSectionMissing, SEInvalidSandboxHostCatalogException or ValidationError.\n- def hosts(self, config: HarnessConfig) -> List[str]: catalog().hosts_of(config.git.host), plus urlsplit(config.git.site).hostname when site is set, plus package_indexes() of each pack of packs.packs(config); sorted, duplicates removed. When the packs cannot be loaded (SELanguagePackError, SERegistryError, SEPackSetPackInvalid), they add nothing and this is logged at WARNING.\n- def policy(self, config: HarnessConfig) -> SandboxPolicy: SandboxPolicy(hosts=hosts(config), required=config.orchestrator.sandbox == SandboxRequirement.REQUIRED).\n- def read(self) -> SandboxPolicy: loads root / CONFIG_FILE with HarnessConfigFile().load. SEHarnessFileMissing gives SandboxPolicy(), logged at WARNING. Any other SEHarnessFileError, or SEInvalidHarnessConfigException, is logged at ERROR and raises SESandboxConfigUnreadable from the error.\n- def apply(self, request: AgentRequest) -> AgentRequest: the same request with sandbox=read().\nsrc/hscaffold/module/ticket/run/sandbox/exception/sandbox_errors.py, re-exported by hscaffold.module.ticket.run.sandbox.exception: SESandboxError(SEError), SESandboxCatalogUnreadable(SESandboxError), SESandboxConfigUnreadable(SESandboxError), each created with (cause, action).\nhscaffold.module.ticket.run.worker.worker.TaskWorker(AsyncRunnable) (existing), changed:\n- def __init__(self, root: Path, ticket_id: str, task: PlanTask, adapter: AiToolAdapter, load: TicketTestLoad, instruction: str = \"\", sandbox: Optional[SandboxPolicyReader] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else SandboxPolicyReader(root).\n- _agent: the request that AgentRunRequestBuilder.build returns goes through self.sandbox.apply before it is stored in self.request and run. An SESandboxError becomes the task's problem, as every other failure but SEGitError does.\nData of src/hscaffold/conf/app.yaml, written by another task: sandbox.git-hosts: {github: [api.github.com, github.com], gitlab: [gitlab.com], bitbucket: [api.bitbucket.org, bitbucket.org], plain: []}; pack.python.package-indexes: [files.pythonhosted.org, pypi.org]; pack.typescript.package-indexes: [registry.npmjs.org].\nImports: GitHost (hscaffold.model.core.config.git.enums), HarnessConfig (hscaffold.model.core.config.harness.config.config), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), SandboxPolicy (hscaffold.model.extension.adapter.ai.run.sandbox.sandbox), AgentRequest (hscaffold.model.extension.adapter.ai.run.request.request), PackSet (hscaffold.module.setup.generation.pack.set), LanguagePack.package_indexes() -> List[str], AppConfigFile (hscaffold.core.config.app.file), HarnessConfigFile (hscaffold.core.config.file), SEHarnessFileError and SEHarnessFileMissing (hscaffold.core.config.exception).",
    "wave": 4
  },
  {
    "id": "K16",
    "title": "The doctor's SandboxCheck",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K10",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/doctor/sandbox/__init__.py",
      "src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py",
      "src/hscaffold/module/lifecycle/doctor/doctor.py",
      "tests/module/lifecycle/doctor/pack/test_lack.py"
    ],
    "brief": "Create SandboxCheck and add its lines to `hscaffold doctor`, as the interface says. Apply these pages:\n- REQ-T13-15, criteria 4 and 6 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md);\n- REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md);\n- REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md);\n- S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), whose layout and section order stay as they are.\n\nThe doctor writes no settings file. Start from doctor.py as develop has it. Change doctor.py only by the constructor parameter, its docstring and attribute, and the one extend call after the pack checks. Follow AGENT.md logging and docstrings. The tests are those of K07.\n\nInterface (the tests and the code meet on it): src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py (new), module hscaffold.module.lifecycle.doctor.sandbox.sandbox:\nclass SandboxCheck: the doctor's lines about Claude Code's sandbox.\n- SUBJECT: ClassVar[str] = \"sandbox\"\n- ON_DETAIL: ClassVar[str] = \"on in your own Claude Code sessions\"\n- OFF_DETAIL: ClassVar[str] = \"off in your own Claude Code sessions\"\n- OFF_FIX: ClassVar[str], which names the user manual page docs/manual/f03-harness-lifecycle.md and its section on the sandbox\n- UNAVAILABLE_DETAIL: ClassVar[str]: it cannot run on this machine, so writing runs go on under the allowed tools, the deny list and the hooks\n- REFUSED_DETAIL: ClassVar[str]: it cannot run on this machine, so orchestrator.sandbox: required refuses every writing run\n- UNAVAILABLE_FIX: ClassVar[str]: install bubblewrap and socat on Linux, or use WSL2 on Windows\n- def __init__(self, roots: ScopeRoots, config: HarnessConfig, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- def checks(self) -> List[DoctorCheck]: [] when no entry of config.ai_tools has entry.id.value == \"claude-code\" and entry.scope == AiToolScope.PROJECT. Otherwise every line is in section CheckSection.PROJECT_SCOPE with subject SUBJECT:\n  - first, only when not self.sandbox.available(), one line with status CheckStatus.INFO, detail UNAVAILABLE_DETAIL and fix UNAVAILABLE_FIX; it is CheckStatus.FAIL with REFUSED_DETAIL instead when config.orchestrator.sandbox is SandboxRequirement.REQUIRED;\n  - then always one CheckStatus.INFO line: ON_DETAIL with no fix when self.sandbox.interactive_on(roots.of(AiToolScope.PROJECT), roots.home) is True, else OFF_DETAIL with fix OFF_FIX.\n  It writes nothing.\nhscaffold.module.lifecycle.doctor.doctor.Doctor(LifecycleFlow) (existing), changed:\n- __init__ gains sandbox: Optional[ClaudeCodeSandbox] = None, just before logger, stored as self.sandbox (None lets SandboxCheck make its own).\n- diagnose(): right after checks.extend(self._pack_checks(config)), under the same condition (config read, not drift_only, project scope installed), it adds checks.extend(SandboxCheck(self.roots, config, self.sandbox).checks()).\nImports: ScopeRoots (hscaffold.model.module.lifecycle.root.roots), HarnessConfig (hscaffold.model.core.config.harness.config.config), DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check), CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums), AiToolScope (hscaffold.model.core.config.ai.tool.enums), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), ClaudeCodeSandbox(platform, search_path, logger) with available() -> bool and interactive_on(project_root, home_root) -> bool (hscaffold.extension.adapter.ai.claude.sandbox.sandbox).",
    "done_when": "`uv run pytest tests/module/lifecycle/doctor -n 2` passes, `uv run ruff check` and `uv run mypy` pass on the files, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "src/hscaffold/module/lifecycle/doctor/sandbox/sandbox.py (new), module hscaffold.module.lifecycle.doctor.sandbox.sandbox:\nclass SandboxCheck: the doctor's lines about Claude Code's sandbox.\n- SUBJECT: ClassVar[str] = \"sandbox\"\n- ON_DETAIL: ClassVar[str] = \"on in your own Claude Code sessions\"\n- OFF_DETAIL: ClassVar[str] = \"off in your own Claude Code sessions\"\n- OFF_FIX: ClassVar[str], which names the user manual page docs/manual/f03-harness-lifecycle.md and its section on the sandbox\n- UNAVAILABLE_DETAIL: ClassVar[str]: it cannot run on this machine, so writing runs go on under the allowed tools, the deny list and the hooks\n- REFUSED_DETAIL: ClassVar[str]: it cannot run on this machine, so orchestrator.sandbox: required refuses every writing run\n- UNAVAILABLE_FIX: ClassVar[str]: install bubblewrap and socat on Linux, or use WSL2 on Windows\n- def __init__(self, roots: ScopeRoots, config: HarnessConfig, sandbox: Optional[ClaudeCodeSandbox] = None, logger: Optional[Logger] = None) -> None: self.sandbox = sandbox if sandbox else ClaudeCodeSandbox().\n- def checks(self) -> List[DoctorCheck]: [] when no entry of config.ai_tools has entry.id.value == \"claude-code\" and entry.scope == AiToolScope.PROJECT. Otherwise every line is in section CheckSection.PROJECT_SCOPE with subject SUBJECT:\n  - first, only when not self.sandbox.available(), one line with status CheckStatus.INFO, detail UNAVAILABLE_DETAIL and fix UNAVAILABLE_FIX; it is CheckStatus.FAIL with REFUSED_DETAIL instead when config.orchestrator.sandbox is SandboxRequirement.REQUIRED;\n  - then always one CheckStatus.INFO line: ON_DETAIL with no fix when self.sandbox.interactive_on(roots.of(AiToolScope.PROJECT), roots.home) is True, else OFF_DETAIL with fix OFF_FIX.\n  It writes nothing.\nhscaffold.module.lifecycle.doctor.doctor.Doctor(LifecycleFlow) (existing), changed:\n- __init__ gains sandbox: Optional[ClaudeCodeSandbox] = None, just before logger, stored as self.sandbox (None lets SandboxCheck make its own).\n- diagnose(): right after checks.extend(self._pack_checks(config)), under the same condition (config read, not drift_only, project scope installed), it adds checks.extend(SandboxCheck(self.roots, config, self.sandbox).checks()).\nImports: ScopeRoots (hscaffold.model.module.lifecycle.root.roots), HarnessConfig (hscaffold.model.core.config.harness.config.config), DoctorCheck (hscaffold.model.module.lifecycle.doctor.check.check), CheckSection and CheckStatus (hscaffold.model.module.lifecycle.doctor.check.enums), AiToolScope (hscaffold.model.core.config.ai.tool.enums), SandboxRequirement (hscaffold.model.core.config.orchestrator.enums), ClaudeCodeSandbox(platform, search_path, logger) with available() -> bool and interactive_on(project_root, home_root) -> bool (hscaffold.extension.adapter.ai.claude.sandbox.sandbox).",
    "wave": 4,
    "adopted": [
      "tests/module/lifecycle/doctor/pack/test_lack.py"
    ]
  },
  {
    "id": "K17",
    "title": "README of the Claude Code adapter",
    "agent": "doc-writer",
    "depends_on": [
      "K12",
      "K13"
    ],
    "files": [
      "src/hscaffold/extension/adapter/ai/claude/README.md"
    ],
    "brief": "Update src/hscaffold/extension/adapter/ai/claude/README.md for the sandbox (TKT-29, the readme skill's shape). Explain:\n- the new sandbox/ folder (ClaudeCodeSandbox);\n- the `--settings` JSON that a writing run gets, and the read-only planner and reviewer runs that stay as they are;\n- the writes, limited to the worktree and the tool's temporary folder, and the network hosts;\n- the TOOL_LIMITS lack reported at the start of a run, and the refusal under `orchestrator.sandbox: required`;\n- the reading of permission denials as `sandbox` hook refusals;\n- `interactive_on`.\n\nUpdate the Mermaid diagram and the tree. Link REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md), REQ-T05-07 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Start from the file as develop has it. Draw no graph, and leave .graphify/ untouched.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/adapter/ai/claude` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K18",
    "title": "READMEs of module/ticket and model/module/ticket",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md",
      "src/hscaffold/model/module/ticket/README.md"
    ],
    "brief": "Update src/hscaffold/module/ticket/README.md for run/sandbox/ (SandboxPolicyReader: the hosts of the Git host and the packs' package indexes, the `required` flag, and `apply`) and for TaskWorker's sandboxed requests. Update src/hscaffold/model/module/ticket/README.md for run/sandbox/ (SandboxHostCatalog, the `sandbox` section of app.yaml). Follow the readme skill's shape (TKT-29): prose on how it works, the Mermaid diagram and the tree. Link REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Start from src/hscaffold/module/ticket/README.md as develop has it. Draw no graph, and leave .graphify/ untouched.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/ticket` print nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K19",
    "title": "README of module/lifecycle",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md"
    ],
    "brief": "Update src/hscaffold/module/lifecycle/README.md for doctor/sandbox/ (SandboxCheck) and its lines in the doctor report:\n- the sandbox that cannot run on this machine, as INFO, or FAIL under `orchestrator.sandbox: required`;\n- whether the sandbox is on in the person's own sessions, read from the user and local settings and never written.\n\nUpdate the prose, the Mermaid diagram and the tree, with the readme skill's shape (TKT-29). Link S-F3-02 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-02-doctor-report.md), REQ-T13-15 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md) and REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md). Start from the file as develop has it. Draw no graph, and leave .graphify/ untouched.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K21",
    "title": "User manual: turning on the sandbox in one's own sessions",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "docs/manual/f03-harness-lifecycle.md"
    ],
    "brief": "Add a section to docs/manual/f03-harness-lifecycle.md, near `hscaffold doctor`, on Claude Code's sandbox (REQ-T13-15 criterion 6, docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-15-writing-claude-code-runs-go-through-the-tool-s-sandbox.md). Explain these points:\n- the engine turns the sandbox on for its own writing agent runs only;\n- the project's settings file never turns it on;\n- doctor says whether it is on in the person's own sessions;\n- how to turn it on in one's user settings (~/.claude/settings.json) or local settings (.claude/settings.local.json), with the `sandbox.enabled` key and a link to the vendor's page https://code.claude.com/docs/en/sandboxing;\n- what is needed on Linux (bubblewrap and socat), on macOS, and on Windows (WSL2);\n- what `orchestrator.sandbox: required` does.\n\nThe section's title must match what SandboxCheck.OFF_FIX names. Add prose and a settings snippet only: no shell transcript, since the manual's transcripts are run by tests/layout/documentation. Link REQ-T13-04 (docs/specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-04-personal-settings-are-never-written-into-the-project.md). Write in British English, with no em dash.",
    "done_when": "The page holds the section, and `uv run pytest tests/layout/documentation -n 2` passes.",
    "interface": "",
    "wave": 5
  }
]
```

</details>
