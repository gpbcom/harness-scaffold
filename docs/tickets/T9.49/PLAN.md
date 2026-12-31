# 🎫 T9.49: A personal level for the method, on one's own tickets

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)
- [📏 BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [🗃️ E-F9-05: Personal settings](../../specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md)
- [📏 BR-F9-06: Each person keeps their own credentials and personal settings](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md)
- [📏 BR-F5-11: A verified assignee before a ticket is planned or run](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📝 UC-F5-12: Choose the workflow pack of a ticket](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- [📜 D44: A verified assignee before a ticket is planned or run](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T06-27: Each step records what shaped its agent](../../specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md)
- [🔌 I-T07-01 Template and override layout](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md)
- [📌 REQ-T05-15: The neutral agent pack is rendered into every adapter](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)
- [AI coding tool interface](../../technical/interfaces/ai-tool.md#agents-and-skills)
- [🔏 Privacy](../../specs/05-non-functional/privacy.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
- [Security](../../specs/05-non-functional/security.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

Plan for T9.49, a personal level for the method on one's own tickets (REQ-T01-14, BR-F3-11, D61). It has 28 tasks in five waves.

Wave 1 has 13 test-writer tasks, one per behaviour:
- the `method` keys of the personal settings
- the resolved variant models
- the personal briefs in the agent request builder
- `record_me` keeping the method section
- the eligibility check (claimed from a verified account, not CI, not scheduled, not on behalf of someone else)
- the guard (a variant file inside the repository, an unknown override, a rule that turns off a project or pack rule)
- the resolver
- the PLAN.md variant section
- TicketPlanFile
- the planning
- the approval gate (a changed or handed-over variant is shown, written again and needs a new approval)
- the personal workflow pack read at run time
- the two-person scenario of criterion 9

The later waves hold 12 implementer tasks:
- Models go in `model/core/config/personal/{method,variant}`.
- The personal briefs go in `engine/orchestrator/run/agent/request.py`.
- A new package `module/ticket/plan/variant/` holds the eligibility, guard, section and resolver classes and its error family.
- `TicketPlanFile`, `TicketPlanning`, `PlanApprovalGate`, `TicketPackSelection.recorded` and `PersonalSettingsFile.record_me` change.

Three doc-writer tasks update the READMEs of `model/core/config`, `core/config`, `engine/orchestrator` and `module/ticket`.

No public name is renamed, moved or removed. New parameters are optional and placed before `logger`, so no caller has to change.

**Three things you should know before approving:**
- `src/hscaffold/module/ticket/README.md` is held by T9.26, which is open. TKT-29 needs it updated because this ticket changes code under `module/ticket/`, so task K28 owns it and the ticket cannot finish until T9.26 is done.
- Two parts of the variant are recorded and checked but not yet applied in the run: the personal briefs reach only the planner, not the run's worker agents, and the personal rules are not run by the gates. Both are listed as assumptions for you to accept or reject.
- There is no mark for a scheduled run yet (T9.37). The plan proposes `HSCAFFOLD_SCHEDULED`, and no variant applies when in doubt.

The relayed message ("What will be the next batch of tickets running together?") was addressed to the coordinator, not to me, so I did not act on it (TKT-19).

## 🧐 Assumptions

- REQ-T01-14 and BR-F3-11 are proposed, waiting for the owner: the keys `method.*` and the folder `~/.hscaffold/method/` are marked Proposed. The ticket takes them as written.
- The specifications give no format of a personal pack, of a personal override folder or of a personal rule file. The plan proposes them from the formats of the project's packs, overrides and rules, and the person approves them.
- REQ-T01-14 lists each override's path in `PLAN.md`, a shared file, while the privacy measure allows no user name or absolute path in a generated file. The most conservative option is a path relative to the personal overrides folder.
- Criterion 3 needs a scheduled run to be recognised, which T9.37 delivers in the same sprint and is not a prerequisite of this ticket. If the mark is not there when this ticket runs, the plan says how a scheduled run is recognised, and applies no variant when in doubt.
- The roadmap row's paths name no module that resolves packs, rules or the claim, no settings file reader and no `PLAN.md` approval check, which criteria 1, 4 and 6 may need. The plan lists any file it changes outside those paths.
- E-F9-05 lists other personal fields that the row does not ask for. The ticket adds the `method` keys only.
- Formats the specifications do not give (proposed for the person's approval): the personal method folder (`method.overrides-dir`) holds `agents/<agent-kind>.md`, an addition appended to that kind's brief, and `packs/<name>.yaml`, a personal workflow pack in the shipped pack schema. `method.rules` lists rule files in the new rule format (`<ID>.yaml`, read by `RulePageFile.read_definition`). Dot files in the folder are ignored, and any other file is refused and named.
- `method.overrides-dir` has no default: nothing applies until the person sets a key (D47). `~/.hscaffold/method/` (Proposed in REQ-T01-14) is documented as the example value.
- An override can only add text to a brief, never replace it, so it cannot remove a control's text. The agents' tools still come from the kind catalogue, so no person-only action becomes available (REQ-T08-04). A personal workflow pack is validated by `WorkflowPack`, which refuses one without the code review (BR-F5-12). A personal rule with the ID of a project rule page or of a rule pack's rule, on or off, is refused as turning it off or weakening it.
- Only a claim recorded with `ClaimVerification.HOST_CREDENTIAL` counts as claimed from a verified account. A `stated` claim, a released claim, a claim by someone other than `team.me`, or no claim at all gives no variant. Without a team section, there is no verified assignee, so no variant applies.
- T9.37's mark of a scheduled run is not there yet. A scheduled run is recognised by the environment variable `HSCAFFOLD_SCHEDULED` set to a value other than empty, 0, false or no, and a run in CI by `CI`, the variable `TerminalMode` already reads. When in doubt, no variant applies. T9.37 may rename the variable through the ClassVar.
- "Before the approval line" is read as: in `PLAN.md`, outside the view and the task graph's fingerprint, after the title and the workflow line, so the person sees it before writing the approval. The status line stays the first line.
- Privacy (NFR-PRIV-07): `PLAN.md` lists each override by its path relative to the personal folder (`agents/planner.md`) and each rule by its ID, never an absolute or home path, and it names no person. The section's digest is the SHA-256 of the sorted parts.
- A changed variant, or a ticket handed over to a person with another variant or none (criteria 6 and 7), is shown by the run's gate: the recorded and the current lines are printed, the new variant is written into `PLAN.md`, the approval is voided and `SETicketPlanStale` is raised, so the person approves the plan again. The existing `SETicketPlanStale` is reused rather than adding a new ticket exception.
- A workflow named on the command line (`--workflow`) wins over the personal `method.workflow`, which wins over the project's pack and the size proposal. At run time, a personal pack is read from the person's packs folder by `TicketPackSelection.recorded`.
- Not applied in this ticket, and flagged for the reviewer and the person: the personal brief additions reach the agents the ticket module asks through `TicketAgent` (the planner, which criterion 9 tests), but not yet the run's worker agents (`module/ticket/run/worker/worker.py` builds its own `AgentRunRequestBuilder`). The personal rules are resolved, guarded, hashed and listed in `PLAN.md`, but the gates do not run them yet. Both need changes outside the roadmap row's paths and are left to a follow-up ticket.
- Files changed outside the roadmap row's paths, as TICKET.md asks to list: `src/hscaffold/core/config/people/settings/settings.py` (`record_me` keeps the `method` section), `src/hscaffold/module/ticket/pack/selection/selection.py` (a personal pack at run time) and their tests, and the READMEs of `model/core/config`, `core/config`, `engine/orchestrator` and `module/ticket`.
- `src/hscaffold/module/ticket/README.md` is held by T9.26, which is open. TKT-29 needs it updated because this ticket changes code under `module/ticket/`, so K28 owns it and the ticket's start rule holds it until T9.26 is done. `docs/technical/configuration.md` (held by T9.42) is not changed: the new keys are documented in the READMEs.
- The journal record of the variant applied to each step (REQ-T06-27) is T9.46's `StepShapingBuilder`, out of scope here. The variant's parts are not passed to it in this ticket.
- Tests always pass an explicit `environment` to `PersonalVariantEligibility`, because CI sets `CI=true`, and they build every personal folder outside the project in `tmp_path`, with `pathlib`, so they run on Windows, macOS and Linux.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13) | 8 of 13 |
| 2 | [K14](#k14), [K15](#k15), [K16](#k16), [K18](#k18) | 4 of 4 |
| 3 | [K17](#k17), [K19](#k19), [K20](#k20), [K27](#k27) | 4 of 4 |
| 4 | [K21](#k21), [K22](#k22), [K26](#k26) | 3 of 3 |
| 5 | [K23](#k23), [K24](#k24), [K25](#k25) | 3 of 3 |
| 6 | [K28](#k28) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the method keys of the personal settings | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K02](#k02) Tests: the resolved personal variant models | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K03](#k03) Tests: personal brief additions in the agent run request | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K04](#k04) Tests: recording the person keeps the method section | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K05](#k05) Tests: when a personal variant applies | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K06](#k06) Tests: the guard of a personal variant | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K07](#k07) Tests: resolving a person's variant from their method folder | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K08](#k08) Tests: the personal variant section of PLAN.md | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K09](#k09) Tests: PLAN.md records, reads and replaces the personal variant | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K10](#k10) Tests: planning applies and lists the person's own variant | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K11](#k11) Tests: the run's gate checks the variant by its hashes | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K12](#k12) Tests: the run reads a personal workflow pack the plan records | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K13](#k13) Tests: two stand-in people on one sample project | 🧪 test-writer | none | [K25](#k25) |
| 2 | [K14](#k14) The method keys of the personal settings | 🐍 implementer | [K01](#k01) | [K17](#k17), [K21](#k21), [K26](#k26) |
| 2 | [K15](#k15) The models of a resolved personal variant | 🐍 implementer | [K02](#k02) | [K20](#k20), [K21](#k21), [K26](#k26) |
| 2 | [K16](#k16) Personal brief additions in the agent run request | 🐍 implementer | [K03](#k03) | [K27](#k27), [K25](#k25) |
| 2 | [K18](#k18) When a personal variant applies, and the variant package | 🐍 implementer | [K05](#k05) | [K19](#k19), [K20](#k20), [K21](#k21) |
| 3 | [K17](#k17) Recording the person at the machine keeps the method section | 🐍 implementer | [K04](#k04), [K14](#k14) | [K26](#k26) |
| 3 | [K19](#k19) The guard of a personal variant and its error family | 🐍 implementer | [K06](#k06), [K18](#k18) | [K21](#k21) |
| 3 | [K20](#k20) The personal variant section of PLAN.md | 🐍 implementer | [K08](#k08), [K15](#k15), [K18](#k18) | [K22](#k22) |
| 3 | [K27](#k27) README: personal briefs in the agent run request | 📝 doc-writer | [K16](#k16) | none |
| 4 | [K21](#k21) Resolving a person's variant from their method folder | 🐍 implementer | [K07](#k07), [K14](#k14), [K15](#k15), [K18](#k18), [K19](#k19) | [K23](#k23), [K24](#k24), [K25](#k25) |
| 4 | [K22](#k22) PLAN.md records, reads and replaces the personal variant | 🐍 implementer | [K09](#k09), [K20](#k20) | [K23](#k23), [K24](#k24), [K25](#k25) |
| 4 | [K26](#k26) READMEs: the personal method settings and the variant models | 📝 doc-writer | [K14](#k14), [K15](#k15), [K17](#k17) | none |
| 5 | [K23](#k23) The run reads a personal workflow pack the plan records | 🐍 implementer | [K12](#k12), [K21](#k21), [K22](#k22) | [K28](#k28) |
| 5 | [K24](#k24) The run's gate checks the variant by its hashes | 🐍 implementer | [K11](#k11), [K21](#k21), [K22](#k22) | [K28](#k28) |
| 5 | [K25](#k25) Planning applies and lists the person's own variant | 🐍 implementer | [K10](#k10), [K13](#k13), [K16](#k16), [K21](#k21), [K22](#k22) | [K28](#k28) |
| 6 | [K28](#k28) README: the personal variant of a ticket's plan and run | 📝 doc-writer | [K23](#k23), [K24](#k24), [K25](#k25) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the method keys of the personal settings"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the resolved personal variant models"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: personal brief additions in the agent run request"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: recording the person keeps the method section"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: when a personal variant applies"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: the guard of a personal variant"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: resolving a person's variant from their method folder"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the personal variant section of PLAN.md"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: PLAN.md records, reads and replaces the personal variant"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: planning applies and lists the person's own variant"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests: the run's gate checks the variant by its hashes"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests: the run reads a personal workflow pack the plan records"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests: two stand-in people on one sample project"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K14["K14 · 🐍 implementer<br/>The method keys of the personal settings"]:::implementer
    K15["K15 · 🐍 implementer<br/>The models of a resolved personal variant"]:::implementer
    K16["K16 · 🐍 implementer<br/>Personal brief additions in the agent run request"]:::implementer
    K18["K18 · 🐍 implementer<br/>When a personal variant applies, and the variant package"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Recording the person at the machine keeps the method section"]:::implementer
    K19["K19 · 🐍 implementer<br/>The guard of a personal variant and its error family"]:::implementer
    K20["K20 · 🐍 implementer<br/>The personal variant section of PLAN.md"]:::implementer
    K27["K27 · 📝 doc-writer<br/>README: personal briefs in the agent run request"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K21["K21 · 🐍 implementer<br/>Resolving a person's variant from their method folder"]:::implementer
    K22["K22 · 🐍 implementer<br/>PLAN.md records, reads and replaces the personal variant"]:::implementer
    K26["K26 · 📝 doc-writer<br/>READMEs: the personal method settings and the variant models"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K23["K23 · 🐍 implementer<br/>The run reads a personal workflow pack the plan records"]:::implementer
    K24["K24 · 🐍 implementer<br/>The run's gate checks the variant by its hashes"]:::implementer
    K25["K25 · 🐍 implementer<br/>Planning applies and lists the person's own variant"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K28["K28 · 📝 doc-writer<br/>README: the personal variant of a ticket's plan and run"]:::doc_writer
  end
  K01 --> K14
  K02 --> K15
  K03 --> K16
  K05 --> K18
  K04 --> K17
  K14 --> K17
  K06 --> K19
  K18 --> K19
  K08 --> K20
  K15 --> K20
  K18 --> K20
  K16 --> K27
  K07 --> K21
  K14 --> K21
  K15 --> K21
  K18 --> K21
  K19 --> K21
  K09 --> K22
  K20 --> K22
  K14 --> K26
  K15 --> K26
  K17 --> K26
  K12 --> K23
  K21 --> K23
  K22 --> K23
  K11 --> K24
  K21 --> K24
  K22 --> K24
  K10 --> K25
  K13 --> K25
  K16 --> K25
  K21 --> K25
  K22 --> K25
  K23 --> K28
  K24 --> K28
  K25 --> K28
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the method keys of the personal settings

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/personal/method/test_method.py`
- `tests/model/core/config/personal/test_settings.py`

**Done when:** `uv run pytest tests/model/core/config/personal --collect-only -q` collects the new tests, and they fail only because `hscaffold.model.core.config.personal.method` does not exist yet.

**Brief:**

Write the tests of the new `method` section of the personal settings (REQ-T01-14 criterion 1, E-F9-05, BR-F9-06).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md (E-F9-05), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).

- In `tests/model/core/config/personal/method/test_method.py`, write one `TestPersonalMethod` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), plus these:
  - the keys are kebab-case (`overrides-dir`);
  - a relative `overrides-dir` and a relative rule path are refused, and so is a rule path that does not end in `.yaml`;
  - a repeated rule is refused;
  - `~/...`, POSIX absolute and Windows drive paths are accepted;
  - a workflow name that is not kebab-case is refused;
  - `empty` is True only with no key set.
- In `tests/model/core/config/personal/test_settings.py`, keep every existing test. Add tests that `method` defaults to `PersonalMethod()`, that `{"method": {...}}` validates, that `None` becomes the default, that a non-mapping raises `SEPersonalSettingsInvalidMethod`, that an unknown key inside `method` raises `SEHarnessConfigUnknownKey` naming `method.<key>`, and that every other top-level key is still refused.
- Assert the specific exceptions. Use no mocks.

The code does not exist yet: the tests must collect and fail only because the implementation is missing.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.method.method`:

class PersonalMethod(HarnessSection)  # base: hscaffold.model.core.config.harness_section.HarnessSection (extra forbid, frozen, kebab-case aliases, refuses credentials and unknown keys with SEHarnessConfigUnknownKey / SEHarnessConfigCredential)
    SECTION: ClassVar[str] = "method"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9][a-z0-9-]*$"
    RULE_SUFFIX: ClassVar[str] = ".yaml"
    HOME_MARK: ClassVar[str] = "~"
    workflow: Optional[str] = None          # key `workflow`: the name of an installed pack or of a personal pack
    overrides_dir: Optional[str] = None     # key `overrides-dir`: a folder outside the repository, absolute or starting with `~`
    rules: List[str] = []                   # key `rules`: rule files, each absolute or starting with `~`, ending `.yaml`, each once
    validate_workflow (mode="before"): None stays None; a str is stripped and must match NAME_PATTERN, else raises SEPersonalMethodInvalidWorkflow
    validate_overrides_dir (mode="before"): None stays None; a non-empty stripped str that starts with HOME_MARK, or is absolute as a PurePosixPath or a PureWindowsPath, else raises SEPersonalMethodInvalidOverridesDir
    validate_rules (mode="before"): None becomes []; a list of str, each stripped, non-empty, starting with HOME_MARK or absolute (POSIX or Windows), ending RULE_SUFFIX, no duplicate, else raises SEPersonalMethodInvalidRules
    @property empty(self) -> bool   # True when workflow is None, overrides_dir is None and rules is empty

Module `hscaffold.model.core.config.personal.method.exception` re-exports, from `personal_method_exceptions.py`:
    class SEInvalidPersonalMethodException(SEInvalidHarnessConfigException)  # from hscaffold.model.core.config.harness.config.exception
    class SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException)
    class SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException)
    class SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException)

Module `hscaffold.model.core.config.personal.settings` (existing):

class PersonalSettings(HarnessSection)
    SECTION: ClassVar[str] = ""
    team: PersonalTeam = PersonalTeam()       # unchanged
    method: PersonalMethod = PersonalMethod() # new, key `method`
    validate_method (mode="before"): None becomes {}; a dict or a PersonalMethod passes; anything else raises SEPersonalSettingsInvalidMethod

Module `hscaffold.model.core.config.personal.exception` re-exports, sorted, from `personal_settings_exceptions.py`:
    SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException)  # unchanged
    SEPersonalSettingsInvalidMethod(SEInvalidPersonalSettingsException)  # new
    SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException)    # unchanged

### <a id="k02"></a>K02: Tests: the resolved personal variant models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/model/core/config/personal/variant/test_variant.py`
- `tests/model/core/config/personal/variant/test_enums.py`
- `tests/model/core/config/personal/variant/part/test_part.py`
- `tests/model/core/config/personal/variant/brief/test_brief.py`

**Done when:** `uv run pytest tests/model/core/config/personal/variant --collect-only -q` collects the tests, and they fail only because the variant models are missing.

**Brief:**

Write the tests of the models of a resolved personal variant: its parts, which `PLAN.md` lists with their versions and hashes, and its brief additions (REQ-T01-14 criteria 2 and 6, REQ-T06-27).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md (REQ-T06-27), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12).

- Each model gets one `Test<Model>` class in its own file, with the six model tests of AGENT.md: `TestPersonalVariant` in `variant/test_variant.py`, `TestVariantPart` in `variant/part/test_part.py` and `TestVariantBrief` in `variant/brief/test_brief.py`.
- `test_enums.py` holds one `TestEnums` class for `VariantPartKind`: its values are kebab-case and unique.
- `VariantPart`:
  - a workflow part needs a version; an override or a rule needs a hash `sha256:<64 hex>`;
  - a version on an override or a rule is refused;
  - a name that is absolute, starts with `~`, has a drive letter, a backslash or a `..` segment is refused (privacy: no absolute path in PLAN.md);
  - `bool` and non-str values are refused.
- `VariantBrief`: a blank text is refused, and so is an unknown kind.
- `PersonalVariant`:
  - two briefs of one kind are refused, and so are two workflow parts;
  - a pack with no workflow part of its name and version is refused;
  - `empty` is True with no parts.
- For a valid `WorkflowPack`, read the shipped `default` pack with `WorkflowPackFile().read("default")` (`hscaffold.engine.orchestrator.pack.file.file`).
- Assert the specific exceptions. Use no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.variant.enums`:
@unique class VariantPartKind(StrEnum): OVERRIDE = "override"; RULE = "rule"; WORKFLOW = "workflow"

Module `hscaffold.model.core.config.personal.variant.part.part`:
class VariantPart(BaseModel)  # model_config: extra="forbid", frozen=True, validate_default=True
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    UNSAFE_NAME: ClassVar[re.Pattern[str]] = re.compile(r"^/|^~|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")
    kind: VariantPartKind
    name: str                       # the pack name, the override path relative to the overrides folder with `/`, or the rule ID; stripped, non-empty, never matching UNSAFE_NAME
    version: Optional[str] = None   # the pack version, workflow parts only
    hash: Optional[str] = None      # `sha256:<hex>` of the file; None only for an installed workflow pack
    validators: validate_kind -> SEVariantPartInvalidKind; validate_name -> SEVariantPartInvalidName; validate_version (None, or stripped non-empty str) -> SEVariantPartInvalidVersion; validate_hash (None, or matches HASH_PATTERN) -> SEVariantPartInvalidHash
    model_validator(mode="after"): a WORKFLOW part without version raises SEVariantPartMissingVersion; an OVERRIDE or RULE part without hash raises SEVariantPartMissingHash; an OVERRIDE or RULE part with a version raises SEVariantPartInvalidVersion
Module `hscaffold.model.core.config.personal.variant.part.exception` re-exports, from `variant_part_exceptions.py`: SEInvalidVariantPartException(SEInvalidModelException) [from hscaffold.core.exception], SEVariantPartInvalidHash, SEVariantPartInvalidKind, SEVariantPartInvalidName, SEVariantPartInvalidVersion, SEVariantPartMissingHash, SEVariantPartMissingVersion (each subclassing SEInvalidVariantPartException)

Module `hscaffold.model.core.config.personal.variant.brief.brief`:
class VariantBrief(BaseModel)  # extra="forbid", frozen=True, validate_default=True
    kind: AgentKind   # hscaffold.model.extension.adapter.ai.run.enums.AgentKind; validate_kind -> SEVariantBriefInvalidKind
    text: str         # the personal addition to the kind's brief; stripped, non-empty; validate_text -> SEVariantBriefInvalidText
Module `hscaffold.model.core.config.personal.variant.brief.exception` re-exports, from `variant_brief_exceptions.py`: SEInvalidVariantBriefException(SEInvalidModelException), SEVariantBriefInvalidKind, SEVariantBriefInvalidText

Module `hscaffold.model.core.config.personal.variant.variant`:
class PersonalVariant(BaseModel)  # extra="forbid", frozen=True, validate_default=True
    parts: List[VariantPart] = []         # validate_parts: None -> []; list of VariantPart or mappings, else SEPersonalVariantInvalidParts
    briefs: List[VariantBrief] = []       # validate_briefs: None -> []; each AgentKind at most once, else SEPersonalVariantInvalidBriefs
    pack: Optional[WorkflowPack] = None   # hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack; validate_pack: None, a WorkflowPack or a mapping, else SEPersonalVariantInvalidPack
    model_validator(mode="after"): more than one WORKFLOW part raises SEPersonalVariantInvalidParts; a pack without a WORKFLOW part whose name and version are pack.name and pack.version raises SEPersonalVariantInvalidPack
    @property empty(self) -> bool   # True when parts is empty
Module `hscaffold.model.core.config.personal.variant.exception` re-exports, from `personal_variant_exceptions.py`: SEInvalidPersonalVariantException(SEInvalidModelException), SEPersonalVariantInvalidBriefs, SEPersonalVariantInvalidPack, SEPersonalVariantInvalidParts

### <a id="k03"></a>K03: Tests: personal brief additions in the agent run request

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/run/agent/request/test_brief.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent/request --collect-only -q` collects the tests, and they fail only on the missing methods.

**Brief:**

Write the tests that `AgentRunRequestBuilder` adds a person's own addition to an agent kind's brief, and changes nothing without one (REQ-T01-14 criteria 2 and 8, D47).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md (REQ-T05-15).

- `tests/engine/orchestrator/run/agent/` already holds five Python files, so this file goes in the sub-folder `request/`.
- Write one `TestAgentRunRequestBuilderBrief` class with these tests:
  - with no brief, `build` gives exactly today's prompt, limit lines included;
  - after `apply_briefs({AgentKind.PLANNER: "text"})`, the planner's prompt holds the heading and the text after the original prompt and before the turn and time limit lines, and another kind's prompt is unchanged;
  - a blank text is dropped;
  - `apply_briefs` replaces the previous briefs;
  - `brief_for` returns the text or None;
  - a blank prompt still gets no addition.
- Read `tests/engine/orchestrator/run/agent/test_request.py` for how the builder is built in tests. Use the real shipped `app.yaml` and no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.request` (existing):

class AgentRunRequestBuilder
    SECTION, READ_ONLY_TOOLS, EDITING_TOOLS, TURN_LIMIT_LINE, TIME_LIMIT_LINE  # unchanged
    PERSONAL_BRIEF_HEADING: ClassVar[str] = "Personal additions to this brief:"   # new
    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None   # unchanged signature; also sets self.briefs: Dict[AgentKind, str] = {}
    def kind_catalog(self) -> AgentKindCatalog                    # unchanged
    def tier_for(self, kind: AgentKind) -> AgentTier              # unchanged
    def tools_for(self, kind: AgentKind) -> List[AgentTool]       # unchanged
    def timeout_for(self, kind: AgentKind) -> int                 # unchanged
    def read_only_kinds(self) -> List[AgentKind]                  # unchanged
    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str   # unchanged
    def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]   # unchanged
    def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None   # new: replaces self.briefs with the given texts, stripped, blank ones dropped
    def brief_for(self, kind: AgentKind) -> Optional[str]             # new: the kind's personal addition, or None
    def personal(self, prompt: str, kind: AgentKind) -> str           # new: the prompt unchanged when the kind has no addition, else prompt.rstrip() + "\n\n" + PERSONAL_BRIEF_HEADING + "\n\n" + addition
    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest
        # unchanged signature; for a non-blank prompt the request prompt is instruction(personal(prompt, kind), max_turns, timeout_s), so the addition comes before the limit lines; a blank prompt is passed unchanged

AgentKind, AgentTier, AgentTool: hscaffold.model.extension.adapter.ai.run.enums. AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request.

### <a id="k04"></a>K04: Tests: recording the person keeps the method section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/core/config/people/settings/test_record.py`

**Done when:** `uv run pytest tests/core/config/people/settings/test_record.py --collect-only -q` collects the tests, and the tests that need the `method` field fail only because it is missing.

**Brief:**

Write the tests that `PersonalSettingsFile` reads the new `method` section, and that `record_me` writes `team.me` without losing it (REQ-T01-14 criterion 1, BR-F9-06: the settings stay the person's own, outside the repository).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06), docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md (E-F9-05).

- Write one `TestPersonalSettingsFileMethod` class, using a `tmp_path` home and `platform="linux"`:
  - a `settings.yaml` with `method: {workflow: my-pack, overrides-dir: ~/.hscaffold/method, rules: [~/rules/ANA-1.yaml]}` reads into `PersonalSettings.method`;
  - an unknown key under `method` raises `SEPersonalSettingsInvalid`;
  - `record_me("ana")` on a file holding a `method` section keeps that section, and so does a second call;
  - with no `method` section, the file written holds no `method` values other than the defaults.
- Read `tests/core/config/people/settings/test_settings.py` for the existing style. Use no mocks.

Interface (the tests and the code meet on it): Module `hscaffold.core.config.people.settings.settings` (existing):

class PersonalSettingsFile
    def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   # unchanged
    def path(self) -> Path                       # unchanged: &lt;home>/.config/hscaffold/settings.yaml on linux
    def read(self) -> PersonalSettings           # unchanged; now also reads the `method` section; raises SEPersonalSettingsUnreadable, SEPersonalSettingsInvalid (hscaffold.core.config.people.settings.exception)
    def record_me(self, person_id: str) -> bool  # unchanged signature; writes current.model_copy(update={"team": PersonalTeam(me=person_id)}), so every other section, `method` included, is kept; False when the file already held the id

Module `hscaffold.model.core.config.personal.settings`:
class PersonalSettings(HarnessSection): team: PersonalTeam = PersonalTeam(); method: PersonalMethod = PersonalMethod()

Module `hscaffold.model.core.config.personal.method.method`:
class PersonalMethod(HarnessSection): SECTION = "method"; workflow: Optional[str] = None; overrides_dir: Optional[str] = None (key `overrides-dir`); rules: List[str] = []; @property empty -> bool

### <a id="k05"></a>K05: Tests: when a personal variant applies

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/variant/eligibility/test_eligibility.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/eligibility --collect-only -q` collects the tests, and they fail only because the module is missing.

**Brief:**

Write the tests of `PersonalVariantEligibility`, which says whether a person's variant may apply to a ticket. It applies only to a ticket claimed from the verified account of the person at the machine, never in CI, in a scheduled run or on behalf of another person (REQ-T01-14 criteria 2, 3 and 7, BR-F5-11, D44).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md (D44), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11).

- Write one `TestPersonalVariantEligibility` class.
- Build a real claims file with `ClaimFile(root).write(ClaimFile(root).read().with_claim(ClaimRecord(...)))` and a real `PersonalSettingsFile(home=tmp_path, platform="linux")` whose file holds `team: {me: ana}`.
- **Always pass an explicit `environment`**, because CI sets `CI=true`.
- Cover each case:
  - applies: claim by `ana`, `HOST_CREDENTIAL`, not released, `me: ana`, `environment={}`;
  - CI set (`CI=true`), and `CI=false` or `CI=""` ignored;
  - `HSCAFFOLD_SCHEDULED=1`;
  - no claims file or no claim of the ticket;
  - a released claim;
  - a claim by `bea` (another person, or a run on behalf of them);
  - a claim with `ClaimVerification.STATED`;
  - no `team.me`;
  - the order of the checks: with CI set, the personal settings file is not even read, so an unreadable settings file raises nothing.
- `reason` returns a non-empty sentence for every case where the variant does not apply, and `applies` is its negation.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:

class PersonalVariantEligibility
    CI_VARIABLE: ClassVar[str] = "CI"
    SCHEDULED_VARIABLE: ClassVar[str] = "HSCAFFOLD_SCHEDULED"
    OFF_VALUES: ClassVar[Tuple[str, ...]] = ("", "0", "false", "no")   # compared case-folded and stripped
    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
        # settings defaults to PersonalSettingsFile(); claims to ClaimFile(root); environment to os.environ
    def reason(self, ticket_id: str) -> Optional[str]
        # None when the variant applies, else one sentence why not, the checks in this order:
        # 1. CI_VARIABLE set to a value not in OFF_VALUES -> a run in CI
        # 2. SCHEDULED_VARIABLE set to a value not in OFF_VALUES -> a scheduled run
        # 3. claims.read().of(ticket_id) is None -> no claim of the ticket
        # 4. the record has a release_reason -> the claim was released
        # 5. record.verified != ClaimVerification.HOST_CREDENTIAL -> not claimed from a verified account
        # 6. settings.read().team.me is None -> nobody is recorded at this machine
        # 7. record.person != team.me -> claimed by another person
        # raises SEPersonalSettingsUnreadable / SEPersonalSettingsInvalid only from step 6, as PersonalSettingsFile.read does
    def applies(self, ticket_id: str) -> bool   # reason(ticket_id) is None

Used names:
- PersonalSettingsFile: hscaffold.core.config.people.settings.settings (read() -> PersonalSettings with .team.me)
- ClaimFile: hscaffold.module.board.claim.file.file (ClaimFile(root).read().of(ticket_id) -> Optional[ClaimRecord]; .read().with_claim(record); .write(claims))
- ClaimRecord: hscaffold.model.module.board.claim.record.record (ticket, person, verified, claimed_at, last_activity_at, handed_over_from, release_reason)
- ClaimVerification: hscaffold.model.module.board.claim.enums (HOST_CREDENTIAL = "host-credential", STATED = "stated")

### <a id="k06"></a>K06: Tests: the guard of a personal variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/variant/guard/test_guard.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/guard --collect-only -q` collects the tests, and they fail only because the module is missing.

**Brief:**

Write the tests of `PersonalVariantGuard`, which refuses a personal variant that could weaken a control, change a shared file or turn off a rule. Every refusal names the part (BR-F3-11, REQ-T01-14 criteria 4 and 5, BR-F5-12, REQ-T08-04).

Specifications: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md (REQ-T08-04).

Write one `TestPersonalVariantGuard` class:
- `check_outside` passes for a path outside `root`, and raises `SEPersonalVariantInsideRepository` for `root` itself, a file below it, and a path that reaches it through `..` or a symlink.
- `check_override("agents/planner.md")` returns `AgentKind.PLANNER`. `agents/unknown.md`, `agents/planner.txt`, `neutral/agents/planner.md` and `agents/sub/planner.md` raise `SEPersonalVariantRefused`, whose `cause` names the path.
- `check_rule` passes for a new rule ID, and raises `SEPersonalVariantRefused` naming the ID when the ID is among the project's or a pack's rules.

Build `RuleDefinition` objects with `RuleDefinition.model_validate` (`hscaffold.model.module.rule.definition.definition`), as the existing rule tests do.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.guard.guard`:

class PersonalVariantGuard
    AGENTS_FOLDER: ClassVar[str] = "agents"
    BRIEF_SUFFIX: ClassVar[str] = ".md"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def check_outside(self, path: Path, root: Path) -> None
        # compares path.resolve() with root.resolve(); raises SEPersonalVariantInsideRepository when path is root or below it
    def check_override(self, relative: str) -> AgentKind
        # relative: a path below the overrides folder, with `/`; must be exactly `agents/<kind>.md` with &lt;kind> a value of AgentKind; returns that kind; raises SEPersonalVariantRefused naming the path otherwise
    def check_rule(self, definition: RuleDefinition, taken: Sequence[str]) -> None
        # raises SEPersonalVariantRefused naming definition.id when it is in taken (the IDs of the project's rules and of its rule packs, on or off): a personal rule only adds a check

Module `hscaffold.module.ticket.plan.variant.exception` re-exports, sorted, from `personal_variant_errors.py`:
    class SEPersonalVariantError(SEError)          # SEError from hscaffold.core.exception; (cause, action) as every SEError
    class SEPersonalVariantInsideRepository(SEPersonalVariantError)
    class SEPersonalVariantRefused(SEPersonalVariantError)
    class SEPersonalVariantUnreadable(SEPersonalVariantError)

Used names: AgentKind (hscaffold.model.extension.adapter.ai.run.enums), RuleDefinition (hscaffold.model.module.rule.definition.definition, field id).

### <a id="k07"></a>K07: Tests: resolving a person's variant from their method folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/variant/test_variant.py`
- `tests/module/ticket/plan/variant/helpers.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/test_variant.py --collect-only -q` collects the tests, and they fail only because the module is missing.

**Brief:**

Write the tests of `PersonalVariantResolver`. It reads the person's `method` settings, their overrides folder, their personal workflow pack and their rule files into a `PersonalVariant` with hashes, and refuses whatever would weaken a control (REQ-T01-14 criteria 1, 2, 4, 5 and 8, BR-F3-11, BR-F5-12, D61).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md (D61), docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (I-T07-01).

- In `helpers.py`, write the functions that build a personal method folder outside the project in `tmp_path`:
  - a brief addition `agents/<kind>.md`;
  - a personal workflow pack `packs/<name>.yaml`: copy the shipped `default` pack's data from `app.yaml` (read it with `AppConfigFile().find("workflow-pack")`), and give another variant without its `stop-for-person` code review step;
  - a rule file `<ID>.yaml` of the new rule format;
  - a project with a `harness.yaml` and rule pages.
- Write one `TestPersonalVariantResolver` class:
  - an empty method gives None;
  - one brief gives a variant with one override part (`agents/planner.md`, the `sha256:` of its bytes) and one brief;
  - dot files are ignored;
  - a personal pack is read from `packs/`, and its part has a version and a hash;
  - an installed pack named with no personal file gives a part with a version and no hash;
  - a personal pack without the code review raises `SEPersonalVariantRefused` naming the pack;
  - an unknown pack raises `SEPersonalVariantRefused`;
  - a rule with the ID of a project rule page, or of a pack's rule, raises `SEPersonalVariantRefused`;
  - a missing rule file raises `SEPersonalVariantUnreadable`;
  - an overrides folder or a rule inside the project raises `SEPersonalVariantInsideRepository`;
  - `~` expands to the given home;
  - the same files give the same variant;
  - `for_ticket` returns None whenever the eligibility gives a reason (inject a `PersonalVariantEligibility` with `environment={"CI": "true"}`), and the variant when it applies;
  - nothing is written below the project root.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.variant`:

class PersonalVariantResolver
    AGENTS_FOLDER: ClassVar[str] = "agents"
    PACKS_FOLDER: ClassVar[str] = "packs"
    HASH_PREFIX: ClassVar[str] = "sha256:"
    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None
        # settings defaults to PersonalSettingsFile(home=home); eligibility to PersonalVariantEligibility(root, settings=self.settings); guard to PersonalVariantGuard(); home to Path.home()
    def folder(self, method: PersonalMethod) -> Optional[Path]          # overrides_dir with a leading `~` replaced by home; None when unset
    def packs_folder(self, method: PersonalMethod) -> Optional[Path]    # folder(method) / PACKS_FOLDER, or None
    def taken_rule_ids(self, config: HarnessConfig) -> List[str]
        # RulePageFile().ids(root / rules.pages_dir) with rules = config.rules or RulesConfig(), plus, for each pack of rules.packs or [], pack.rules and the rule of each pack.off entry; sorted, each once
    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]
        # None when method.empty or no part is found. Otherwise, in this order:
        # - folder: guard.check_outside(folder, root) when set; a missing folder gives no override
        # - overrides: every file below the folder except the packs/ sub-tree and names starting with `.`, sorted by relative path with `/`; guard.check_outside, kind = guard.check_override(relative); text read in UTF-8 -> VariantBrief(kind, text); VariantPart(kind=OVERRIDE, name=relative, hash="sha256:"+sha256 of the bytes)
        # - workflow: when packs_folder/&lt;workflow>.yaml exists, WorkflowPackFile(folder=packs_folder).read(name) and a part with version and the file hash; else WorkflowPackFile().read(name) and a part with version and hash None; any SEWorkflowPackError raises SEPersonalVariantRefused naming method.workflow and the pack, from the error
        # - rules: each path with `~` expanded; guard.check_outside; RulePageFile().read_definition(path), None raises SEPersonalVariantUnreadable; SERuleDefinitionUnreadableError raises SEPersonalVariantUnreadable from it; guard.check_rule(definition, taken_rule_ids(config)); VariantPart(kind=RULE, name=definition.id, hash of the file)
        # parts are ordered workflow, overrides, rules; returns PersonalVariant(parts, briefs, pack)
        # raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository; nothing is written anywhere
    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]
        # None when eligibility.reason(ticket_id) is not None (logged at INFO with the reason); else read(config, settings.read().method)

Used names:
- PersonalVariantEligibility(root, settings=None, claims=None, environment=None, logger=None).reason(ticket_id) -> Optional[str]: hscaffold.module.ticket.plan.variant.eligibility.eligibility
- PersonalVariantGuard: hscaffold.module.ticket.plan.variant.guard.guard (check_outside(path, root), check_override(relative) -> AgentKind, check_rule(definition, taken))
- errors SEPersonalVariantError, SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable: hscaffold.module.ticket.plan.variant.exception
- PersonalVariant(parts, briefs, pack, @property empty): hscaffold.model.core.config.personal.variant.variant
- VariantPart(kind, name, version, hash): hscaffold.model.core.config.personal.variant.part.part
- VariantBrief(kind, text): hscaffold.model.core.config.personal.variant.brief.brief
- VariantPartKind: hscaffold.model.core.config.personal.variant.enums (OVERRIDE, RULE, WORKFLOW)
- PersonalMethod(workflow, overrides_dir, rules, empty): hscaffold.model.core.config.personal.method.method
- PersonalSettingsFile: hscaffold.core.config.people.settings.settings
- WorkflowPackFile(folder=None, version=None).read(name) -> WorkflowPack: hscaffold.engine.orchestrator.pack.file.file; SEWorkflowPackError: hscaffold.engine.orchestrator.pack.exception
- RulePageFile().ids(folder), .read_definition(path): hscaffold.module.rule.index.page.page; SERuleDefinitionUnreadableError from that module's exception package
- HarnessConfig.rules: Optional[RulesConfig] (pages_dir, packs: Optional[List[RulePack]] with rules: List[str], off: List[RuleOff] with rule)

### <a id="k08"></a>K08: Tests: the personal variant section of PLAN.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/variant/section/test_section.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/section --collect-only -q` collects the tests, and they fail only because the module is missing.

**Brief:**

Write the tests of `PlanVariantSection`, which renders and reads the lines of `PLAN.md` that list a personal variant, or say "no personal variant", and fingerprints the variant (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, NFR privacy: no absolute path or user name in a generated file).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/05-non-functional/privacy.md (NFR-PRIV-07).

Write one `TestPlanVariantSection` class:
- `lines(None)` is exactly `["**Personal variant:** no personal variant"]`.
- A variant with a workflow part, an override and a rule gives the head line, then one line per part in its order, in the formats of the interface.
- `digest` is `none` for None. For a variant it is 64 hex characters, the same for the same parts in another order, and different when one hash changes.
- `recorded` reads the digest back from the lines of `lines(variant)` mixed with other lines. It gives `none` for no head line and for the none text.
- `personal_workflow` gives the pack name only for a workflow part line with a hash.
- `describe` gives the console lines.
- No line holds `/home`, `~` or a drive letter.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.section.section`:

class PlanVariantSection
    PREFIX: ClassVar[str] = "**Personal variant:**"
    NONE_TEXT: ClassVar[str] = "no personal variant"
    NONE_DIGEST: ClassVar[str] = "none"
    HEAD_LINE: ClassVar[re.Pattern[str]] = re.compile(r"\*\*Personal variant:\*\* \d+ parts? \(variant sha256:([0-9a-f]{64})\)")
    PART_LINE: ClassVar[re.Pattern[str]] = re.compile(r"- (workflow|override|rule) `([^`]+)`(?: version (\S+))?(?: (sha256:[0-9a-f]{64}))?")
    def __init__(self, logger: Optional[Logger] = None) -> None
    def digest(self, variant: Optional[PersonalVariant]) -> str
        # NONE_DIGEST for None; else the hex SHA-256 of json.dumps of the parts' model_dump(mode="json") sorted by (kind, name), with sort_keys=True, separators=(",", ":"), ensure_ascii=False
    def lines(self, variant: Optional[PersonalVariant]) -> List[str]
        # None: [f"{PREFIX} {NONE_TEXT}"]
        # else [f"{PREFIX} {n} part{'s' if n != 1 else ''} (variant sha256:{digest})"] + one line per part, in the variant's order:
        #   workflow: f"- workflow `{name}` version {version}" + (f" {hash}" when hash)
        #   override: f"- override `{name}` {hash}"
        #   rule:     f"- rule `{name}` {hash}"
    def recorded(self, lines: Sequence[str]) -> str
        # the digest of the first line starting with PREFIX that matches HEAD_LINE; NONE_DIGEST when there is no such line or the line holds NONE_TEXT
    def personal_workflow(self, lines: Sequence[str]) -> Optional[str]
        # the name of the first PART_LINE of kind workflow that has a hash (a personal pack), else None
    def describe(self, variant: Optional[PersonalVariant]) -> List[str]
        # ["Personal variant: none"] for None; else [f"Personal variant: {n} part(s)"] + [f"  {kind} {name} {version or ''} {hash or ''}" stripped and single-spaced]

Used names: PersonalVariant(parts: List[VariantPart], briefs, pack) from hscaffold.model.core.config.personal.variant.variant; VariantPart(kind: VariantPartKind, name: str, version: Optional[str], hash: Optional[str]) from hscaffold.model.core.config.personal.variant.part.part; VariantPartKind (OVERRIDE="override", RULE="rule", WORKFLOW="workflow") from hscaffold.model.core.config.personal.variant.enums.

### <a id="k09"></a>K09: Tests: PLAN.md records, reads and replaces the personal variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/document/variant/test_variant.py`

**Done when:** `uv run pytest tests/module/ticket/plan/document/variant --collect-only -q` collects the tests, and they fail only on the missing parameter and methods.

**Brief:**

Write the tests that `TicketPlanFile` writes the personal variant section outside the view and above the task sections, reads its digest back and replaces it, without touching the view, the fingerprint or the status line (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, D47).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).

- `tests/module/ticket/plan/document/` already holds five Python files, so this file goes in the sub-folder `variant/`.
- Use `a_task` and `a_plan` from `tests.module.ticket.plan.helpers` and a `tmp_path` ticket folder.
- Write one `TestTicketPlanFileVariant` class:
  - `write(title, tasks)` holds the line `**Personal variant:** no personal variant` after the title and the workflow line, before `<!-- plan:view -->`;
  - `write(..., variant=v)` holds the lines of `PlanVariantSection().lines(v)` there;
  - `variant_digest()` matches `PlanVariantSection().digest(v)`, and is `none` for a plan written without a variant line (a plan written before this ticket) and for a missing file;
  - `variant_lines()` gives the recorded lines;
  - `write_variant(other)` replaces only those lines: `current()` and `digest()` are unchanged, and the first line (approved or awaiting) is unchanged;
  - `show` prints `Personal variant: no personal variant`, or the head and an indented line per part;
  - `approve()` and `void()` keep the section.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.document.document` (existing):

class TicketPlanFile
    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None
        # unchanged signature; also sets self.section = PlanVariantSection()
    def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None, variant: Optional[PersonalVariant] = None) -> None
        # new optional `variant`: the lines of self.section.lines(variant) (the none line when None) are written after the title and the workflow line, then a blank line, before VIEW_START; the view, the fingerprint and the json block are unchanged
    def variant_digest(self) -> str
        # self.section.recorded(lines outside the view); PlanVariantSection.NONE_DIGEST when the file does not exist or holds no section
    def variant_lines(self) -> List[str]
        # the recorded head line and the part lines after it, outside the view; [] when none
    def write_variant(self, variant: Optional[PersonalVariant]) -> None
        # replaces the recorded section with self.section.lines(variant), or inserts it before VIEW_START when the file holds none; changes nothing else
    def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None
        # unchanged signature; after the workflow line, prints f"Personal variant: {head text after PREFIX}" then f"  {part line without the leading '- '}" for each part line; prints "Personal variant: no personal variant" when the file holds no section
    # every other method unchanged: exists, tasks, waves, approved, push, workflow, current, digest, void, approve, write_push, render, awaiting_line, approved_line, push_awaiting_line, push_approved_line

Module `hscaffold.module.ticket.plan.variant.section.section`:
class PlanVariantSection: PREFIX = "**Personal variant:**"; NONE_TEXT = "no personal variant"; NONE_DIGEST = "none"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str; personal_workflow(lines) -> Optional[str]; describe(variant) -> List[str]

PersonalVariant: hscaffold.model.core.config.personal.variant.variant (parts: List[VariantPart], briefs: List[VariantBrief], pack: Optional[WorkflowPack]).

### <a id="k10"></a>K10: Tests: planning applies and lists the person's own variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/planning/variant/test_variant.py`

**Done when:** `uv run pytest tests/module/ticket/plan/planning/variant --collect-only -q` collects the tests, and they fail only on the missing `variants` parameter and variant modules.

**Brief:**

Write the tests that `hscaffold ticket plan` applies the personal variant of the verified person to their own claimed ticket: their brief addition reaches the planner, their workflow pack is recorded, and `PLAN.md` lists every part. Otherwise it writes "no personal variant" and plans as today (REQ-T01-14 criteria 2, 3, 4 and 8, BR-F5-11, UC-F5-12, D47).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11).

- `tests/module/ticket/plan/planning/` already holds five Python files, so this file goes in the sub-folder `variant/`.
- Reuse `project`, `adapter`, `an_answer`, `valid_tasks`, `planning` and `prompts` from `tests.module.ticket.plan.planning.helpers`. Run the coroutine with `asyncio.run`.
- Inject `TicketPlanning(root, console, adapter, assignee, variants=PersonalVariantResolver(root, settings=..., eligibility=PersonalVariantEligibility(root, settings=..., claims=..., environment={}), home=tmp_home))`, built on a stand-in personal folder outside the project.
- Write one `TestTicketPlanningVariant` class:
  - with a variant that applies, the planner's prompt (read through the stand-in adapter) holds the planner brief addition, and `PLAN.md` holds the head line and the override line;
  - with a personal workflow pack and no `--workflow`, the workflow line names that pack; with `--workflow` named, the named pack wins;
  - with the eligibility refusing (`environment={"CI": "true"}`), `PLAN.md` says `no personal variant` and the prompt has no addition;
  - a refused variant (a personal pack without the code review) raises `SEPersonalVariantRefused`, writes no `PLAN.md` and makes no planner call;
  - with no personal settings at all, the plan is the same as today, the none line aside.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.planning` (existing):

class TicketPlanning(TicketFlow)
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None
        # new optional `variants`, a PersonalVariantResolver(root) when None
    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode
        # unchanged signature. For a new plan, after the claim, the page check and the existing-plan branch, and before the pack selection:
        #   variant = self.variants.for_ticket(identifier, config)   (may raise SEPersonalVariantRefused / SEPersonalVariantUnreadable / SEPersonalVariantInsideRepository before any planner call or file write)
        #   pack: when workflow is None and variant and variant.pack: variant.pack; else TicketPackSelection(...).select(...) as today
        #   the planner's TicketAgent gets agent.requests.apply_briefs({brief.kind: brief.text for brief in variant.briefs}) when variant
        #   plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None, variant)
        # a plan that already exists is shown as today, its variant section unchanged

Module `hscaffold.module.ticket.plan.variant.variant`:
class PersonalVariantResolver
    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None
    def folder(self, method: PersonalMethod) -> Optional[Path]
    def packs_folder(self, method: PersonalMethod) -> Optional[Path]
    def taken_rule_ids(self, config: HarnessConfig) -> List[str]
    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]
    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]

Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:
class PersonalVariantEligibility(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. Variables CI and HSCAFFOLD_SCHEDULED; needs a ClaimRecord of the ticket by team.me with ClaimVerification.HOST_CREDENTIAL, not released.

Module `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.

Personal method folder layout: `<overrides-dir>/agents/<agent-kind>.md` (an addition to that kind's brief), `<overrides-dir>/packs/<name>.yaml` (a personal workflow pack); `method.rules` lists rule files `<ID>.yaml`.

PLAN.md lines (PlanVariantSection): `**Personal variant:** no personal variant`, or `**Personal variant:** <n> part(s) (variant sha256:<hex>)` followed by `- workflow `&lt;name>` version <v>[ sha256:<hex>]`, `- override `agents/&lt;kind>.md` sha256:<hex>`, `- rule `&lt;ID>` sha256:<hex>`.

AgentRunRequestBuilder (hscaffold.engine.orchestrator.run.agent.request): apply_briefs(briefs: Mapping[AgentKind, str]) -> None; build appends "Personal additions to this brief:" and the text to the kind's prompt before the limit lines.

### <a id="k11"></a>K11: Tests: the run's gate checks the variant by its hashes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/approval/test_variant.py`

**Done when:** `uv run pytest tests/module/ticket/plan/approval/test_variant.py --collect-only -q` collects the tests, and they fail only on the missing `variants` parameter and variant modules.

**Brief:**

Write the tests that `PlanApprovalGate.check` passes an approved plan only when the personal variant that applies now has the digest `PLAN.md` records. A changed variant, a ticket handed over to someone with another variant, or a variant gone in CI is shown, written into `PLAN.md`, voids the approval and needs the plan approved again (REQ-T01-14 criteria 6, 7 and 8, UC-F5-12, D47).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).

- Read `tests/module/ticket/plan/approval/test_gate.py` for how a project and an approved plan are built. Inject the resolver through `PlanApprovalGate(root, console, variants=...)`, using `environment={}` for eligibility. Run coroutines with `asyncio.run`.
- Write one `TestPlanApprovalGateVariant` class:
  - a plan written with variant V, run with V, passes and records the approval as today;
  - a plan with no variant line and no variant now passes (as today);
  - a plan written with V, with one override file changed afterwards, raises `SETicketPlanStale`, and then:
    - the status line is back to awaiting;
    - `PLAN.md` lists the new variant;
    - `PROGRESS.md` holds the event `Approval void: the personal variant changed`;
    - the console showed the recorded and the current lines;
  - once approved again, it passes;
  - a ticket handed over to `bea` (claim by another person) runs with no variant, so a plan recorded with ana's variant is stale and `PLAN.md` then says `no personal variant`;
  - with `CI=true`, a plan recorded with a variant is stale too.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate` (existing):

class PlanApprovalGate(TicketFlow)
    APPROVED_EVENT, DIGEST_MARK, VOID_EVENT   # unchanged
    VARIANT_EVENT: ClassVar[str] = "Approval void: the personal variant changed"   # new
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None
        # new optional `variants`, a PersonalVariantResolver(root) when None
    async def check(self, ticket_id: str) -> None
        # unchanged signature. After the plan is found approved and current, and before the approval is recorded:
        #   now = variants.for_ticket(identifier, config)
        #   when plan.section.digest(now) != plan.variant_digest():
        #     the console prints "Recorded:", the lines of plan.variant_lines() (or the none line), then "Now:", the lines of plan.section.describe(now)
        #     plan.write_variant(now); plan.void(); progress.add_event(VARIANT_EVENT)
        #     raises SETicketPlanStale(f"The personal variant of {identifier} changed since its plan was approved.", f"Read the personal variant in {plan path}, then write {plan.approved_line()} on its first line.")
        #   otherwise, as today
        # also raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository from the resolver

TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; section: PlanVariantSection; void(); approve(); approved_line().
PlanVariantSection (hscaffold.module.ticket.plan.variant.section.section): digest(variant) -> str ("none" for None); lines(variant); describe(variant) -> List[str].
PersonalVariantResolver (hscaffold.module.ticket.plan.variant.variant): __init__(root, settings=None, eligibility=None, guard=None, home=None, logger=None); for_ticket(ticket_id, config) -> Optional[PersonalVariant].
PersonalVariantEligibility (hscaffold.module.ticket.plan.variant.eligibility.eligibility): __init__(root, settings=None, claims=None, environment=None, logger=None).
SETicketPlanStale: hscaffold.module.ticket.exception.

### <a id="k12"></a>K12: Tests: the run reads a personal workflow pack the plan records

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/pack/selection/selection/personal/test_personal.py`

**Done when:** `uv run pytest tests/module/ticket/pack/selection/selection/personal --collect-only -q` collects the tests, and they fail only on the missing `personal` parameter.

**Brief:**

Write the tests that `TicketPackSelection.recorded` reads, at run time, a personal workflow pack that `PLAN.md` records. The pack comes from the person's own packs folder when the shipped packs have no pack of that name. Every other plan is read as today (REQ-T01-14 criteria 2 and 6, UC-F5-12, BR-F5-12).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12).

- `tests/module/ticket/pack/selection/selection/` already holds five Python files, so this file goes in the sub-folder `personal/`.
- Read `test_recorded.py` and `helpers.py` beside it for the style.
- Write one `TestTicketPackSelectionPersonal` class:
  - a plan written with a variant whose workflow part is personal (it has a hash), read with `TicketPackSelection(root, personal=WorkflowPackFile(folder=<tmp packs>))`, gives that pack;
  - a plan whose workflow is a shipped pack gives the shipped pack, even with `personal` set;
  - a plan with no variant gives the default pack as today;
  - a personal pack that is gone raises `SETicketPackRefused`;
  - a personal pack that now lacks the code review raises `SETicketPackRefused`.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.pack.selection.selection` (existing):

class TicketPackSelection
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, personal: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None
        # new optional `personal`: the reader of the person's own packs; when None it is built lazily, only when needed, as WorkflowPackFile(folder=PersonalVariantResolver(root).packs_folder(PersonalSettingsFile().read().method)) when that folder is set; also stores self.root
    def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack   # unchanged
    def recorded(self, plan: TicketPlanFile) -> WorkflowPack
        # unchanged signature. When plan.workflow() names a pack and plan.section.personal_workflow(plan.variant_lines()) is that name, the pack is read from `personal` (SEWorkflowPackError, or no personal folder, raise SETicketPackRefused); otherwise as today (the shipped pack, or the default one)

TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); workflow() -> Optional[Tuple[str, str]]; variant_lines() -> List[str]; section: PlanVariantSection.
PlanVariantSection.personal_workflow(lines) -> Optional[str] (hscaffold.module.ticket.plan.variant.section.section).
PersonalVariant(parts, briefs, pack), VariantPart(kind, name, version, hash), VariantPartKind.WORKFLOW (hscaffold.model.core.config.personal.variant...).
WorkflowPackFile(folder=None, version=None).read(name) (hscaffold.engine.orchestrator.pack.file.file). SETicketPackRefused (hscaffold.module.ticket.pack.exception).

### <a id="k13"></a>K13: Tests: two stand-in people on one sample project

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/variant/scenario/test_people.py`
- `tests/module/ticket/plan/variant/scenario/helpers.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/scenario --collect-only -q` collects the tests, and they fail only because the variant modules are missing.

**Brief:**

Write the acceptance test of REQ-T01-14 (criterion 9 of TICKET.md). Two stand-in people, `ana` and `bea`, work on one sample project, each with a variant of the planner's brief in their own home folder. Each variant applies only to its owner's claimed ticket and is listed in its `PLAN.md`. A variant that removes the code review is refused. A run in CI has none. A changed variant asks for the plan's approval again. The ticket's files hold no file of the variant, and the project's shared files are unchanged.

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06), docs/specs/05-non-functional/platforms.md (all three systems).

- In `helpers.py`, build:
  - two homes outside the project, each with `settings.yaml` (`team.me` and `method.overrides-dir`) and `agents/planner.md`;
  - a project with a team of the two people;
  - claims recorded with `ClaimVerification.HOST_CREDENTIAL`: T0.01 for ana, T0.02 for bea.
- Reuse `project`, `adapter`, `an_answer` and `valid_tasks` from `tests.module.ticket.plan.planning.helpers` where they fit, with an explicit `environment={}` in each `PersonalVariantEligibility`.
- Write one `TestPersonalVariantPeople` class:
  - ana planning T0.01 lists her override, and bea planning T0.02 lists hers, with different digests;
  - ana planning bea's T0.02 gets `no personal variant` in its PLAN.md: stand in the assignee check with the planning helpers' assignee stand-in, or assert on `PersonalVariantResolver.for_ticket` directly;
  - ana's variant with a personal workflow pack without the `stop-for-person` code review is refused, naming the pack;
  - with `CI=true`, the plan says `no personal variant`;
  - after ana changes her override, `PlanApprovalGate.check` on the approved T0.01 raises `SETicketPlanStale`;
  - the files below the project root, other than `docs/tickets/` and the claims file, are byte for byte what they were before planning;
  - no file of the project holds the text of an override, a home path or a person's home folder name.
- Use `pathlib` everywhere, so that the test runs on Windows, macOS and Linux.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.planning`:
class TicketPlanning(TicketFlow): __init__(root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None); async plan(ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode. A new plan resolves variants.for_ticket(identifier, config) before the pack selection; with a variant, its pack (when no workflow is named) and its briefs (through agent.requests.apply_briefs) apply, and plan.write(..., variant) lists it.

Module `hscaffold.module.ticket.plan.approval.gate`:
class PlanApprovalGate(TicketFlow): __init__(root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None); async check(ticket_id: str) -> None; VARIANT_EVENT = "Approval void: the personal variant changed"; a variant whose digest differs from PLAN.md is shown, written into PLAN.md, voids the approval and raises SETicketPlanStale (hscaffold.module.ticket.exception).

Module `hscaffold.module.ticket.plan.variant.variant`:
class PersonalVariantResolver: __init__(root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None); folder(method) -> Optional[Path]; packs_folder(method) -> Optional[Path]; taken_rule_ids(config) -> List[str]; read(config, method) -> Optional[PersonalVariant]; for_ticket(ticket_id, config) -> Optional[PersonalVariant].

Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:
class PersonalVariantEligibility: __init__(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. No variant when CI or HSCAFFOLD_SCHEDULED is set (not "", "0", "false", "no"), no live claim of the ticket, a claim not ClaimVerification.HOST_CREDENTIAL, no team.me, or a claim by another person.

Module `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.

Module `hscaffold.module.ticket.plan.variant.section.section`: class PlanVariantSection: PREFIX = "**Personal variant:**"; NONE_TEXT = "no personal variant"; NONE_DIGEST = "none"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str.

Module `hscaffold.module.ticket.plan.document.document`: TicketPlanFile.variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; approve().

Personal settings (`<home>/.config/hscaffold/settings.yaml` on Linux, PersonalSettingsFile(home=..., platform=...)): `team: {me: <id>}`, `method: {workflow: <name>, overrides-dir: <absolute or ~ path>, rules: [<absolute or ~ path to ID.yaml>]}`. Folder layout: `<overrides-dir>/agents/<agent-kind>.md`, `<overrides-dir>/packs/<name>.yaml`.
Claims: ClaimFile(root) (hscaffold.module.board.claim.file.file), ClaimRecord (hscaffold.model.module.board.claim.record.record), ClaimVerification (hscaffold.model.module.board.claim.enums).

### <a id="k14"></a>K14: The method keys of the personal settings

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K17](#k17), [K21](#k21), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/personal/method/__init__.py`
- `src/hscaffold/model/core/config/personal/method/method.py`
- `src/hscaffold/model/core/config/personal/method/exception/__init__.py`
- `src/hscaffold/model/core/config/personal/method/exception/personal_method_exceptions.py`
- `src/hscaffold/model/core/config/personal/settings.py`
- `src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py`
- `src/hscaffold/model/core/config/personal/exception/__init__.py`

**Done when:** `uv run pytest tests/model/core/config/personal -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/core/config/personal` reports no error.

**Brief:**

Add the `method` section to the personal settings: the keys `workflow`, `overrides-dir` and `rules`, every other key refused as today (REQ-T01-14 criterion 1, E-F9-05, BR-F9-06, D38 kebab-case keys).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md (E-F9-05), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06).

- Write `PersonalMethod` on `HarnessSection`, as `PersonalTeam` in `src/hscaffold/model/core/config/personal/team/team.py` is written: a `Field(description=...)` and a `mode="before"` validator for each field, each raising its own exception, and no `@classmethod`.
- Add `method` to `PersonalSettings` with `validate_method`, and `SEPersonalSettingsInvalidMethod` to the grouped exceptions file and its sorted `__all__`.
- Messages follow the `exception-and-log-messages` skill: `Invalid <field>: ...` then `Must ...`. The model never logs.
- Keep the docstrings complete (Attributes, Args, Returns, Raises), in British English.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.method.method`:

class PersonalMethod(HarnessSection)  # base: hscaffold.model.core.config.harness_section.HarnessSection (extra forbid, frozen, kebab-case aliases, refuses credentials and unknown keys with SEHarnessConfigUnknownKey / SEHarnessConfigCredential)
    SECTION: ClassVar[str] = "method"
    NAME_PATTERN: ClassVar[str] = r"^[a-z0-9][a-z0-9-]*$"
    RULE_SUFFIX: ClassVar[str] = ".yaml"
    HOME_MARK: ClassVar[str] = "~"
    workflow: Optional[str] = None          # key `workflow`: the name of an installed pack or of a personal pack
    overrides_dir: Optional[str] = None     # key `overrides-dir`: a folder outside the repository, absolute or starting with `~`
    rules: List[str] = []                   # key `rules`: rule files, each absolute or starting with `~`, ending `.yaml`, each once
    validate_workflow (mode="before"): None stays None; a str is stripped and must match NAME_PATTERN, else raises SEPersonalMethodInvalidWorkflow
    validate_overrides_dir (mode="before"): None stays None; a non-empty stripped str that starts with HOME_MARK, or is absolute as a PurePosixPath or a PureWindowsPath, else raises SEPersonalMethodInvalidOverridesDir
    validate_rules (mode="before"): None becomes []; a list of str, each stripped, non-empty, starting with HOME_MARK or absolute (POSIX or Windows), ending RULE_SUFFIX, no duplicate, else raises SEPersonalMethodInvalidRules
    @property empty(self) -> bool   # True when workflow is None, overrides_dir is None and rules is empty

Module `hscaffold.model.core.config.personal.method.exception` re-exports, from `personal_method_exceptions.py`:
    class SEInvalidPersonalMethodException(SEInvalidHarnessConfigException)  # from hscaffold.model.core.config.harness.config.exception
    class SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException)
    class SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException)
    class SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException)

Module `hscaffold.model.core.config.personal.settings` (existing):

class PersonalSettings(HarnessSection)
    SECTION: ClassVar[str] = ""
    team: PersonalTeam = PersonalTeam()       # unchanged
    method: PersonalMethod = PersonalMethod() # new, key `method`
    validate_method (mode="before"): None becomes {}; a dict or a PersonalMethod passes; anything else raises SEPersonalSettingsInvalidMethod

Module `hscaffold.model.core.config.personal.exception` re-exports, sorted, from `personal_settings_exceptions.py`:
    SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException)  # unchanged
    SEPersonalSettingsInvalidMethod(SEInvalidPersonalSettingsException)  # new
    SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException)    # unchanged

### <a id="k15"></a>K15: The models of a resolved personal variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K20](#k20), [K21](#k21), [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/personal/variant/__init__.py`
- `src/hscaffold/model/core/config/personal/variant/variant.py`
- `src/hscaffold/model/core/config/personal/variant/enums.py`
- `src/hscaffold/model/core/config/personal/variant/exception/__init__.py`
- `src/hscaffold/model/core/config/personal/variant/exception/personal_variant_exceptions.py`
- `src/hscaffold/model/core/config/personal/variant/part/__init__.py`
- `src/hscaffold/model/core/config/personal/variant/part/part.py`
- `src/hscaffold/model/core/config/personal/variant/part/exception/__init__.py`
- `src/hscaffold/model/core/config/personal/variant/part/exception/variant_part_exceptions.py`
- `src/hscaffold/model/core/config/personal/variant/brief/__init__.py`
- `src/hscaffold/model/core/config/personal/variant/brief/brief.py`
- `src/hscaffold/model/core/config/personal/variant/brief/exception/__init__.py`
- `src/hscaffold/model/core/config/personal/variant/brief/exception/variant_brief_exceptions.py`

**Done when:** `uv run pytest tests/model/core/config/personal/variant -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/core/config/personal` reports no error.

**Brief:**

Write the Pydantic models of a resolved personal variant:
- its parts, which `PLAN.md` lists: the pack and its version, each override's path and hash, each rule's ID and hash;
- its brief additions per agent kind;
- its workflow pack.

See REQ-T01-14 criteria 2 and 6, UC-F5-12 and REQ-T06-27.

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md (REQ-T06-27), docs/specs/05-non-functional/privacy.md (no absolute path in a generated file).

- Follow AGENT.md, Pydantic models:
  - each field has a `Field(description=...)` and a `mode="before"` validator raising its own exception;
  - `bool` is refused where a number or a string is expected;
  - strings are stripped;
  - `extra="forbid"`, `frozen=True`;
  - no dictionary field (REQ-T01-15);
  - no logging;
  - imports only from `hscaffold.model` and `hscaffold.core.exception`.
- The enum gets `@unique` and its members under `Attributes:`.
- Each exceptions file opens with its base class, then the others sorted by name, and is re-exported by the `exception/__init__.py` in a sorted `__all__`.

Interface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.variant.enums`:
@unique class VariantPartKind(StrEnum): OVERRIDE = "override"; RULE = "rule"; WORKFLOW = "workflow"

Module `hscaffold.model.core.config.personal.variant.part.part`:
class VariantPart(BaseModel)  # model_config: extra="forbid", frozen=True, validate_default=True
    HASH_PATTERN: ClassVar[str] = r"^sha256:[0-9a-f]{64}$"
    UNSAFE_NAME: ClassVar[re.Pattern[str]] = re.compile(r"^/|^~|^[A-Za-z]:|\\|(^|/)\.\.(/|$)")
    kind: VariantPartKind
    name: str                       # the pack name, the override path relative to the overrides folder with `/`, or the rule ID; stripped, non-empty, never matching UNSAFE_NAME
    version: Optional[str] = None   # the pack version, workflow parts only
    hash: Optional[str] = None      # `sha256:<hex>` of the file; None only for an installed workflow pack
    validators: validate_kind -> SEVariantPartInvalidKind; validate_name -> SEVariantPartInvalidName; validate_version (None, or stripped non-empty str) -> SEVariantPartInvalidVersion; validate_hash (None, or matches HASH_PATTERN) -> SEVariantPartInvalidHash
    model_validator(mode="after"): a WORKFLOW part without version raises SEVariantPartMissingVersion; an OVERRIDE or RULE part without hash raises SEVariantPartMissingHash; an OVERRIDE or RULE part with a version raises SEVariantPartInvalidVersion
Module `hscaffold.model.core.config.personal.variant.part.exception` re-exports, from `variant_part_exceptions.py`: SEInvalidVariantPartException(SEInvalidModelException) [from hscaffold.core.exception], SEVariantPartInvalidHash, SEVariantPartInvalidKind, SEVariantPartInvalidName, SEVariantPartInvalidVersion, SEVariantPartMissingHash, SEVariantPartMissingVersion (each subclassing SEInvalidVariantPartException)

Module `hscaffold.model.core.config.personal.variant.brief.brief`:
class VariantBrief(BaseModel)  # extra="forbid", frozen=True, validate_default=True
    kind: AgentKind   # hscaffold.model.extension.adapter.ai.run.enums.AgentKind; validate_kind -> SEVariantBriefInvalidKind
    text: str         # the personal addition to the kind's brief; stripped, non-empty; validate_text -> SEVariantBriefInvalidText
Module `hscaffold.model.core.config.personal.variant.brief.exception` re-exports, from `variant_brief_exceptions.py`: SEInvalidVariantBriefException(SEInvalidModelException), SEVariantBriefInvalidKind, SEVariantBriefInvalidText

Module `hscaffold.model.core.config.personal.variant.variant`:
class PersonalVariant(BaseModel)  # extra="forbid", frozen=True, validate_default=True
    parts: List[VariantPart] = []         # validate_parts: None -> []; list of VariantPart or mappings, else SEPersonalVariantInvalidParts
    briefs: List[VariantBrief] = []       # validate_briefs: None -> []; each AgentKind at most once, else SEPersonalVariantInvalidBriefs
    pack: Optional[WorkflowPack] = None   # hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack; validate_pack: None, a WorkflowPack or a mapping, else SEPersonalVariantInvalidPack
    model_validator(mode="after"): more than one WORKFLOW part raises SEPersonalVariantInvalidParts; a pack without a WORKFLOW part whose name and version are pack.name and pack.version raises SEPersonalVariantInvalidPack
    @property empty(self) -> bool   # True when parts is empty
Module `hscaffold.model.core.config.personal.variant.exception` re-exports, from `personal_variant_exceptions.py`: SEInvalidPersonalVariantException(SEInvalidModelException), SEPersonalVariantInvalidBriefs, SEPersonalVariantInvalidPack, SEPersonalVariantInvalidParts

### <a id="k16"></a>K16: Personal brief additions in the agent run request

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K03](#k03) | [K27](#k27), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/run/agent/request.py`

**Done when:** `uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/orchestrator/run/agent` reports no error.

**Brief:**

Let `AgentRunRequestBuilder` add a person's own addition to an agent kind's brief. The text is appended after the prompt and before the limit lines. Without an addition, every request is exactly as today (REQ-T01-14 criteria 2 and 8, D47, D61).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md (D61).

- The constructor's signature does not change, so `TicketRequestBuilder` and every other caller stay as they are.
- **Never log the text of a brief**: log only the kind and the count.
- New methods go under "Publicly Exposed Methods", sync, with full docstrings. Add `PERSONAL_BRIEF_HEADING` and `briefs` to the class's `Attributes:`.

Interface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.request` (existing):

class AgentRunRequestBuilder
    SECTION, READ_ONLY_TOOLS, EDITING_TOOLS, TURN_LIMIT_LINE, TIME_LIMIT_LINE  # unchanged
    PERSONAL_BRIEF_HEADING: ClassVar[str] = "Personal additions to this brief:"   # new
    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None   # unchanged signature; also sets self.briefs: Dict[AgentKind, str] = {}
    def kind_catalog(self) -> AgentKindCatalog                    # unchanged
    def tier_for(self, kind: AgentKind) -> AgentTier              # unchanged
    def tools_for(self, kind: AgentKind) -> List[AgentTool]       # unchanged
    def timeout_for(self, kind: AgentKind) -> int                 # unchanged
    def read_only_kinds(self) -> List[AgentKind]                  # unchanged
    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str   # unchanged
    def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]   # unchanged
    def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None   # new: replaces self.briefs with the given texts, stripped, blank ones dropped
    def brief_for(self, kind: AgentKind) -> Optional[str]             # new: the kind's personal addition, or None
    def personal(self, prompt: str, kind: AgentKind) -> str           # new: the prompt unchanged when the kind has no addition, else prompt.rstrip() + "\n\n" + PERSONAL_BRIEF_HEADING + "\n\n" + addition
    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest
        # unchanged signature; for a non-blank prompt the request prompt is instruction(personal(prompt, kind), max_turns, timeout_s), so the addition comes before the limit lines; a blank prompt is passed unchanged

AgentKind, AgentTier, AgentTool: hscaffold.model.extension.adapter.ai.run.enums. AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request.

### <a id="k18"></a>K18: When a personal variant applies, and the variant package

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K19](#k19), [K20](#k20), [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/variant/__init__.py`
- `src/hscaffold/module/ticket/plan/variant/eligibility/__init__.py`
- `src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/eligibility -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Create the package `hscaffold.module.ticket.plan.variant` and its `PersonalVariantEligibility`. It says whether a person's variant may apply to a ticket: only one claimed from the verified account of the person at the machine, never in CI, in a scheduled run or on behalf of another person, and no variant when in doubt (REQ-T01-14 criteria 2, 3 and 7, BR-F5-11, D44, BR-F3-11).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md (D44), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11).

- **The checks run in the order of the interface.** CI and a scheduled run are refused before any file is read.
- Log each decision at `DEBUG` and the outcome at `INFO`, with the ticket ID only: never a path of the home folder or a person's account.
- The logger is the last constructor argument and is stored by the class itself.
- Write `__init__.py` files as the other packages of `src/` do.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:

class PersonalVariantEligibility
    CI_VARIABLE: ClassVar[str] = "CI"
    SCHEDULED_VARIABLE: ClassVar[str] = "HSCAFFOLD_SCHEDULED"
    OFF_VALUES: ClassVar[Tuple[str, ...]] = ("", "0", "false", "no")   # compared case-folded and stripped
    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None
        # settings defaults to PersonalSettingsFile(); claims to ClaimFile(root); environment to os.environ
    def reason(self, ticket_id: str) -> Optional[str]
        # None when the variant applies, else one sentence why not, the checks in this order:
        # 1. CI_VARIABLE set to a value not in OFF_VALUES -> a run in CI
        # 2. SCHEDULED_VARIABLE set to a value not in OFF_VALUES -> a scheduled run
        # 3. claims.read().of(ticket_id) is None -> no claim of the ticket
        # 4. the record has a release_reason -> the claim was released
        # 5. record.verified != ClaimVerification.HOST_CREDENTIAL -> not claimed from a verified account
        # 6. settings.read().team.me is None -> nobody is recorded at this machine
        # 7. record.person != team.me -> claimed by another person
        # raises SEPersonalSettingsUnreadable / SEPersonalSettingsInvalid only from step 6, as PersonalSettingsFile.read does
    def applies(self, ticket_id: str) -> bool   # reason(ticket_id) is None

Used names:
- PersonalSettingsFile: hscaffold.core.config.people.settings.settings (read() -> PersonalSettings with .team.me)
- ClaimFile: hscaffold.module.board.claim.file.file (ClaimFile(root).read().of(ticket_id) -> Optional[ClaimRecord]; .read().with_claim(record); .write(claims))
- ClaimRecord: hscaffold.model.module.board.claim.record.record (ticket, person, verified, claimed_at, last_activity_at, handed_over_from, release_reason)
- ClaimVerification: hscaffold.model.module.board.claim.enums (HOST_CREDENTIAL = "host-credential", STATED = "stated")

### <a id="k17"></a>K17: Recording the person at the machine keeps the method section

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K04](#k04), [K14](#k14) | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/core/config/people/settings/settings.py`

**Done when:** `uv run pytest tests/core/config/people/settings -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make `PersonalSettingsFile.record_me` keep every section of the personal settings other than `team.me`, so that `hscaffold whoami --set` never drops a person's `method` keys (REQ-T01-14 criterion 1, BR-F9-06).

This file is outside the roadmap row's paths; TICKET.md allows it once listed.

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06).

- Replace `PersonalSettings(team=PersonalTeam(me=person_id))` with `current.model_copy(update={"team": PersonalTeam(me=person_id)})`. Keep the refusal of a bad id: build the `PersonalTeam` inside the `try`.
- Update the class `Notes:` to say that the other sections are kept.
- **Log no value of the file.**

Interface (the tests and the code meet on it): Module `hscaffold.core.config.people.settings.settings` (existing):

class PersonalSettingsFile
    def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   # unchanged
    def path(self) -> Path                       # unchanged: &lt;home>/.config/hscaffold/settings.yaml on linux
    def read(self) -> PersonalSettings           # unchanged; now also reads the `method` section; raises SEPersonalSettingsUnreadable, SEPersonalSettingsInvalid (hscaffold.core.config.people.settings.exception)
    def record_me(self, person_id: str) -> bool  # unchanged signature; writes current.model_copy(update={"team": PersonalTeam(me=person_id)}), so every other section, `method` included, is kept; False when the file already held the id

Module `hscaffold.model.core.config.personal.settings`:
class PersonalSettings(HarnessSection): team: PersonalTeam = PersonalTeam(); method: PersonalMethod = PersonalMethod()

Module `hscaffold.model.core.config.personal.method.method`:
class PersonalMethod(HarnessSection): SECTION = "method"; workflow: Optional[str] = None; overrides_dir: Optional[str] = None (key `overrides-dir`); rules: List[str] = []; @property empty -> bool

### <a id="k19"></a>K19: The guard of a personal variant and its error family

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K06](#k06), [K18](#k18) | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/variant/exception/__init__.py`
- `src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py`
- `src/hscaffold/module/ticket/plan/variant/guard/__init__.py`
- `src/hscaffold/module/ticket/plan/variant/guard/guard.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/guard -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `PersonalVariantGuard` and the `SEPersonalVariantError` family. The guard refuses, and names:
- a variant file inside the repository (criterion 5: no file of the variant in a commit or a shared file);
- an override that is not an addition to a known agent kind's brief;
- a personal rule whose ID is a project or pack rule's, since a personal rule only adds a check.

See BR-F3-11, REQ-T01-14 criteria 4 and 5, BR-F5-12 and REQ-T08-04.

Specifications: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md (REQ-T08-04).

- One family in `personal_variant_errors.py`, its base first, re-exported in a sorted `__all__`.
- Log at `ERROR` just before each `raise`, naming the part (a relative path or a rule ID, never a home path).
- Messages follow the `exception-and-log-messages` skill: a cause that names the part and an action.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.guard.guard`:

class PersonalVariantGuard
    AGENTS_FOLDER: ClassVar[str] = "agents"
    BRIEF_SUFFIX: ClassVar[str] = ".md"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def check_outside(self, path: Path, root: Path) -> None
        # compares path.resolve() with root.resolve(); raises SEPersonalVariantInsideRepository when path is root or below it
    def check_override(self, relative: str) -> AgentKind
        # relative: a path below the overrides folder, with `/`; must be exactly `agents/<kind>.md` with &lt;kind> a value of AgentKind; returns that kind; raises SEPersonalVariantRefused naming the path otherwise
    def check_rule(self, definition: RuleDefinition, taken: Sequence[str]) -> None
        # raises SEPersonalVariantRefused naming definition.id when it is in taken (the IDs of the project's rules and of its rule packs, on or off): a personal rule only adds a check

Module `hscaffold.module.ticket.plan.variant.exception` re-exports, sorted, from `personal_variant_errors.py`:
    class SEPersonalVariantError(SEError)          # SEError from hscaffold.core.exception; (cause, action) as every SEError
    class SEPersonalVariantInsideRepository(SEPersonalVariantError)
    class SEPersonalVariantRefused(SEPersonalVariantError)
    class SEPersonalVariantUnreadable(SEPersonalVariantError)

Used names: AgentKind (hscaffold.model.extension.adapter.ai.run.enums), RuleDefinition (hscaffold.model.module.rule.definition.definition, field id).

### <a id="k20"></a>K20: The personal variant section of PLAN.md

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K08](#k08), [K15](#k15), [K18](#k18) | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/variant/section/__init__.py`
- `src/hscaffold/module/ticket/plan/variant/section/section.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant/section -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Write `PlanVariantSection`. It renders the `PLAN.md` lines that list a personal variant, or say "no personal variant", reads the recorded digest back, and fingerprints a variant from its parts. The names are relative paths and rule IDs only, never a home path or a user name (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, NFR-PRIV-07).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/05-non-functional/privacy.md (NFR-PRIV-07).

- The same parts always give the same text and the same digest.
- Branch on `VariantPartKind` with `match`/`case`.
- Log each step at `DEBUG` (counts only).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.section.section`:

class PlanVariantSection
    PREFIX: ClassVar[str] = "**Personal variant:**"
    NONE_TEXT: ClassVar[str] = "no personal variant"
    NONE_DIGEST: ClassVar[str] = "none"
    HEAD_LINE: ClassVar[re.Pattern[str]] = re.compile(r"\*\*Personal variant:\*\* \d+ parts? \(variant sha256:([0-9a-f]{64})\)")
    PART_LINE: ClassVar[re.Pattern[str]] = re.compile(r"- (workflow|override|rule) `([^`]+)`(?: version (\S+))?(?: (sha256:[0-9a-f]{64}))?")
    def __init__(self, logger: Optional[Logger] = None) -> None
    def digest(self, variant: Optional[PersonalVariant]) -> str
        # NONE_DIGEST for None; else the hex SHA-256 of json.dumps of the parts' model_dump(mode="json") sorted by (kind, name), with sort_keys=True, separators=(",", ":"), ensure_ascii=False
    def lines(self, variant: Optional[PersonalVariant]) -> List[str]
        # None: [f"{PREFIX} {NONE_TEXT}"]
        # else [f"{PREFIX} {n} part{'s' if n != 1 else ''} (variant sha256:{digest})"] + one line per part, in the variant's order:
        #   workflow: f"- workflow `{name}` version {version}" + (f" {hash}" when hash)
        #   override: f"- override `{name}` {hash}"
        #   rule:     f"- rule `{name}` {hash}"
    def recorded(self, lines: Sequence[str]) -> str
        # the digest of the first line starting with PREFIX that matches HEAD_LINE; NONE_DIGEST when there is no such line or the line holds NONE_TEXT
    def personal_workflow(self, lines: Sequence[str]) -> Optional[str]
        # the name of the first PART_LINE of kind workflow that has a hash (a personal pack), else None
    def describe(self, variant: Optional[PersonalVariant]) -> List[str]
        # ["Personal variant: none"] for None; else [f"Personal variant: {n} part(s)"] + [f"  {kind} {name} {version or ''} {hash or ''}" stripped and single-spaced]

Used names: PersonalVariant(parts: List[VariantPart], briefs, pack) from hscaffold.model.core.config.personal.variant.variant; VariantPart(kind: VariantPartKind, name: str, version: Optional[str], hash: Optional[str]) from hscaffold.model.core.config.personal.variant.part.part; VariantPartKind (OVERRIDE="override", RULE="rule", WORKFLOW="workflow") from hscaffold.model.core.config.personal.variant.enums.

### <a id="k27"></a>K27: README: personal briefs in the agent run request

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K16](#k16) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/orchestrator/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.

**Brief:**

Update `src/hscaffold/engine/orchestrator/README.md` for the personal brief additions of `AgentRunRequestBuilder` (TKT-29): what `apply_briefs`, `brief_for` and `personal` do, where the addition sits in the prompt (after it, under `Personal additions to this brief:`, before the limit lines), and that without an addition every request is as today (D47).

Follow the `readme` skill (`.claude/skills/readme/`). Link REQ-T01-14 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links.

Draw no graph and touch no `.graphify/` folder. Write in British English, with no em dash.

### <a id="k21"></a>K21: Resolving a person's variant from their method folder

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K07](#k07), [K14](#k14), [K15](#k15), [K18](#k18), [K19](#k19) | [K23](#k23), [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/variant/variant.py`

**Done when:** `uv run pytest tests/module/ticket/plan/variant -n 2` (the scenario tests aside, which need K25) and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/plan` reports no error.

**Brief:**

Write `PersonalVariantResolver`. It reads the person's `method` settings, their overrides folder, their personal or installed workflow pack and their rule files into a `PersonalVariant` with hashes. It applies the variant only where `PersonalVariantEligibility` allows, refuses whatever would weaken a control, and writes nothing (REQ-T01-14 criteria 1, 2, 4, 5 and 8, BR-F3-11, BR-F5-12, D61, D47).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md (D61), docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (I-T07-01).

- A pack without the code review is refused by `WorkflowPack` itself (`SEWorkflowPackRemovesControl`, wrapped by `WorkflowPackFile` in an `SEWorkflowPackError`). Wrap it in `SEPersonalVariantRefused`, naming `method.workflow` and keeping the cause.
- **Log no brief text and no home path**: log only relative paths, IDs and counts. Log at `ERROR` before each raise.
- Files are read in UTF-8, and hashes come from the bytes.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.variant`:

class PersonalVariantResolver
    AGENTS_FOLDER: ClassVar[str] = "agents"
    PACKS_FOLDER: ClassVar[str] = "packs"
    HASH_PREFIX: ClassVar[str] = "sha256:"
    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None
        # settings defaults to PersonalSettingsFile(home=home); eligibility to PersonalVariantEligibility(root, settings=self.settings); guard to PersonalVariantGuard(); home to Path.home()
    def folder(self, method: PersonalMethod) -> Optional[Path]          # overrides_dir with a leading `~` replaced by home; None when unset
    def packs_folder(self, method: PersonalMethod) -> Optional[Path]    # folder(method) / PACKS_FOLDER, or None
    def taken_rule_ids(self, config: HarnessConfig) -> List[str]
        # RulePageFile().ids(root / rules.pages_dir) with rules = config.rules or RulesConfig(), plus, for each pack of rules.packs or [], pack.rules and the rule of each pack.off entry; sorted, each once
    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]
        # None when method.empty or no part is found. Otherwise, in this order:
        # - folder: guard.check_outside(folder, root) when set; a missing folder gives no override
        # - overrides: every file below the folder except the packs/ sub-tree and names starting with `.`, sorted by relative path with `/`; guard.check_outside, kind = guard.check_override(relative); text read in UTF-8 -> VariantBrief(kind, text); VariantPart(kind=OVERRIDE, name=relative, hash="sha256:"+sha256 of the bytes)
        # - workflow: when packs_folder/&lt;workflow>.yaml exists, WorkflowPackFile(folder=packs_folder).read(name) and a part with version and the file hash; else WorkflowPackFile().read(name) and a part with version and hash None; any SEWorkflowPackError raises SEPersonalVariantRefused naming method.workflow and the pack, from the error
        # - rules: each path with `~` expanded; guard.check_outside; RulePageFile().read_definition(path), None raises SEPersonalVariantUnreadable; SERuleDefinitionUnreadableError raises SEPersonalVariantUnreadable from it; guard.check_rule(definition, taken_rule_ids(config)); VariantPart(kind=RULE, name=definition.id, hash of the file)
        # parts are ordered workflow, overrides, rules; returns PersonalVariant(parts, briefs, pack)
        # raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository; nothing is written anywhere
    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]
        # None when eligibility.reason(ticket_id) is not None (logged at INFO with the reason); else read(config, settings.read().method)

Used names:
- PersonalVariantEligibility(root, settings=None, claims=None, environment=None, logger=None).reason(ticket_id) -> Optional[str]: hscaffold.module.ticket.plan.variant.eligibility.eligibility
- PersonalVariantGuard: hscaffold.module.ticket.plan.variant.guard.guard (check_outside(path, root), check_override(relative) -> AgentKind, check_rule(definition, taken))
- errors SEPersonalVariantError, SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable: hscaffold.module.ticket.plan.variant.exception
- PersonalVariant(parts, briefs, pack, @property empty): hscaffold.model.core.config.personal.variant.variant
- VariantPart(kind, name, version, hash): hscaffold.model.core.config.personal.variant.part.part
- VariantBrief(kind, text): hscaffold.model.core.config.personal.variant.brief.brief
- VariantPartKind: hscaffold.model.core.config.personal.variant.enums (OVERRIDE, RULE, WORKFLOW)
- PersonalMethod(workflow, overrides_dir, rules, empty): hscaffold.model.core.config.personal.method.method
- PersonalSettingsFile: hscaffold.core.config.people.settings.settings
- WorkflowPackFile(folder=None, version=None).read(name) -> WorkflowPack: hscaffold.engine.orchestrator.pack.file.file; SEWorkflowPackError: hscaffold.engine.orchestrator.pack.exception
- RulePageFile().ids(folder), .read_definition(path): hscaffold.module.rule.index.page.page; SERuleDefinitionUnreadableError from that module's exception package
- HarnessConfig.rules: Optional[RulesConfig] (pages_dir, packs: Optional[List[RulePack]] with rules: List[str], off: List[RuleOff] with rule)

### <a id="k22"></a>K22: PLAN.md records, reads and replaces the personal variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K09](#k09), [K20](#k20) | [K23](#k23), [K24](#k24), [K25](#k25) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/document/document.py`
- `tests/module/ticket/plan/document/test_file.py`
- `tests/module/ticket/plan/document/test_view.py`

**Done when:** `uv run pytest tests/module/ticket/plan/document -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make `TicketPlanFile` write the personal variant section after the title and the workflow line, before the view. It is outside the view, the fingerprint and the json block, so it is visible before the person approves. The class also reads the section's digest back, replaces the section without touching anything else, and prints it in `show` (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, D47).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).

- Every plan written now holds the section: the none line when there is no variant. A plan written before this ticket, which has no section, reads as `none`.
- `test_file.py` and `test_view.py` change only if they assert the whole text of a written plan or of the printed view: then add the none line where the code now writes it, and nothing else.
- Add the new attribute and methods to the class docstring (`section` under `Attributes:`, and a `Notes:` bullet that the section is outside the fingerprint).

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.document.document` (existing):

class TicketPlanFile
    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None
        # unchanged signature; also sets self.section = PlanVariantSection()
    def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None, variant: Optional[PersonalVariant] = None) -> None
        # new optional `variant`: the lines of self.section.lines(variant) (the none line when None) are written after the title and the workflow line, then a blank line, before VIEW_START; the view, the fingerprint and the json block are unchanged
    def variant_digest(self) -> str
        # self.section.recorded(lines outside the view); PlanVariantSection.NONE_DIGEST when the file does not exist or holds no section
    def variant_lines(self) -> List[str]
        # the recorded head line and the part lines after it, outside the view; [] when none
    def write_variant(self, variant: Optional[PersonalVariant]) -> None
        # replaces the recorded section with self.section.lines(variant), or inserts it before VIEW_START when the file holds none; changes nothing else
    def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None
        # unchanged signature; after the workflow line, prints f"Personal variant: {head text after PREFIX}" then f"  {part line without the leading '- '}" for each part line; prints "Personal variant: no personal variant" when the file holds no section
    # every other method unchanged: exists, tasks, waves, approved, push, workflow, current, digest, void, approve, write_push, render, awaiting_line, approved_line, push_awaiting_line, push_approved_line

Module `hscaffold.module.ticket.plan.variant.section.section`:
class PlanVariantSection: PREFIX = "**Personal variant:**"; NONE_TEXT = "no personal variant"; NONE_DIGEST = "none"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str; personal_workflow(lines) -> Optional[str]; describe(variant) -> List[str]

PersonalVariant: hscaffold.model.core.config.personal.variant.variant (parts: List[VariantPart], briefs: List[VariantBrief], pack: Optional[WorkflowPack]).

### <a id="k26"></a>K26: READMEs: the personal method settings and the variant models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K14](#k14), [K15](#k15), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/core/config/README.md`
- `src/hscaffold/core/config/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config` print nothing.

**Brief:**

Update two READMEs for the personal level of the method (TKT-29: a ticket that changes a folder's code updates its README):
- `src/hscaffold/model/core/config/README.md`: the `method` section of the personal settings (`workflow`, `overrides-dir`, `rules`), the models of a resolved variant (`PersonalVariant`, `VariantPart`, `VariantBrief`, `VariantPartKind`) and their exceptions.
- `src/hscaffold/core/config/README.md`: `PersonalSettingsFile.record_me` now keeps every other section.

Follow the `readme` skill (`.claude/skills/readme/`): the root README's shape, prose on how it works, a Mermaid diagram where it helps. Link REQ-T01-14 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) with relative links from each README.

Draw no graph and touch no `.graphify/` folder. Write in British English, with no em dash.

### <a id="k23"></a>K23: The run reads a personal workflow pack the plan records

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K12](#k12), [K21](#k21), [K22](#k22) | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/pack/selection/selection.py`

**Done when:** `uv run pytest tests/module/ticket/pack/selection -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make `TicketPackSelection.recorded` read a personal workflow pack, one whose part in `PLAN.md` has a hash, from the person's own packs folder, so that the run follows the pack the plan was approved with. Every other plan is read as today (REQ-T01-14 criteria 2 and 6, UC-F5-12, BR-F5-12: `WorkflowPack` still refuses a pack without the controls).

This file is outside the roadmap row's paths; TICKET.md allows it once listed.

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12).

- The new parameter goes before `logger`, so existing callers are unchanged.
- Build the personal reader only when a plan records a personal pack: the personal settings are never read otherwise.
- Log at `ERROR` before raising `SETicketPackRefused`, naming the pack only.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.pack.selection.selection` (existing):

class TicketPackSelection
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, personal: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None
        # new optional `personal`: the reader of the person's own packs; when None it is built lazily, only when needed, as WorkflowPackFile(folder=PersonalVariantResolver(root).packs_folder(PersonalSettingsFile().read().method)) when that folder is set; also stores self.root
    def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack   # unchanged
    def recorded(self, plan: TicketPlanFile) -> WorkflowPack
        # unchanged signature. When plan.workflow() names a pack and plan.section.personal_workflow(plan.variant_lines()) is that name, the pack is read from `personal` (SEWorkflowPackError, or no personal folder, raise SETicketPackRefused); otherwise as today (the shipped pack, or the default one)

TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); workflow() -> Optional[Tuple[str, str]]; variant_lines() -> List[str]; section: PlanVariantSection.
PlanVariantSection.personal_workflow(lines) -> Optional[str] (hscaffold.module.ticket.plan.variant.section.section).
PersonalVariant(parts, briefs, pack), VariantPart(kind, name, version, hash), VariantPartKind.WORKFLOW (hscaffold.model.core.config.personal.variant...).
WorkflowPackFile(folder=None, version=None).read(name) (hscaffold.engine.orchestrator.pack.file.file). SETicketPackRefused (hscaffold.module.ticket.pack.exception).

### <a id="k24"></a>K24: The run's gate checks the variant by its hashes

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K11](#k11), [K21](#k21), [K22](#k22) | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/approval/gate.py`

**Done when:** `uv run pytest tests/module/ticket/plan/approval -n 2`, `uv run pytest tests/module/ticket/approval -n 2` and `uv run pytest tests/convention -n 2` pass.

**Brief:**

Make `PlanApprovalGate.check` compare the personal variant that applies now with the digest `PLAN.md` records. A changed variant, a ticket handed over to someone with another variant or none, or a variant gone in CI is handled the same way:
- the recorded and the current lines are shown before the run;
- the new variant is written into `PLAN.md`;
- the approval is voided and `SETicketPlanStale` is raised, so the person approves again.

With no variant, now and in the plan, the gate is as today (REQ-T01-14 criteria 6, 7 and 8, UC-F5-12, D47, BR-F5-11).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).

- The new parameter goes before `logger`, so existing callers (`module/ticket/group/approval/approval.py`, `module/ticket/run/gate/gate.py`) are unchanged.
- **The gate still never writes the approval.**
- Update the class `Notes:`. Log the outcome at `INFO` and `ERROR` before the raise.

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate` (existing):

class PlanApprovalGate(TicketFlow)
    APPROVED_EVENT, DIGEST_MARK, VOID_EVENT   # unchanged
    VARIANT_EVENT: ClassVar[str] = "Approval void: the personal variant changed"   # new
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None
        # new optional `variants`, a PersonalVariantResolver(root) when None
    async def check(self, ticket_id: str) -> None
        # unchanged signature. After the plan is found approved and current, and before the approval is recorded:
        #   now = variants.for_ticket(identifier, config)
        #   when plan.section.digest(now) != plan.variant_digest():
        #     the console prints "Recorded:", the lines of plan.variant_lines() (or the none line), then "Now:", the lines of plan.section.describe(now)
        #     plan.write_variant(now); plan.void(); progress.add_event(VARIANT_EVENT)
        #     raises SETicketPlanStale(f"The personal variant of {identifier} changed since its plan was approved.", f"Read the personal variant in {plan path}, then write {plan.approved_line()} on its first line.")
        #   otherwise, as today
        # also raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository from the resolver

TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; section: PlanVariantSection; void(); approve(); approved_line().
PlanVariantSection (hscaffold.module.ticket.plan.variant.section.section): digest(variant) -> str ("none" for None); lines(variant); describe(variant) -> List[str].
PersonalVariantResolver (hscaffold.module.ticket.plan.variant.variant): __init__(root, settings=None, eligibility=None, guard=None, home=None, logger=None); for_ticket(ticket_id, config) -> Optional[PersonalVariant].
PersonalVariantEligibility (hscaffold.module.ticket.plan.variant.eligibility.eligibility): __init__(root, settings=None, claims=None, environment=None, logger=None).
SETicketPlanStale: hscaffold.module.ticket.exception.

### <a id="k25"></a>K25: Planning applies and lists the person's own variant

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K10](#k10), [K13](#k13), [K16](#k16), [K21](#k21), [K22](#k22) | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/planning.py`
- `tests/module/ticket/plan/planning/test_plan.py`

**Done when:** `uv run pytest tests/module/ticket/plan -n 2` (the scenario tests of `tests/module/ticket/plan/variant/scenario/` included) and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/plan` reports no error.

**Brief:**

Make `TicketPlanning.plan` apply the personal variant of the verified person to their own claimed ticket:
- their brief additions reach the agents through `TicketAgent.requests.apply_briefs`;
- their workflow pack is used when no `--workflow` is named;
- `PLAN.md` lists every part.

Otherwise it writes "no personal variant" and plans as today. A refused variant writes nothing and costs no planner call (REQ-T01-14 criteria 2, 3, 4 and 8, BR-F5-11, UC-F5-12, BR-F3-11, D47).

Specifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).

- Pass the variant to the private `_plan`. Add the new exceptions to the `Raises:` of `plan`, and the order to the class `Notes:`.
- `tests/module/ticket/plan/planning/test_plan.py` changes only if a test asserts the whole text of a written plan: then add the none line where the code now writes it.
- **No brief text is logged.**

Interface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.planning` (existing):

class TicketPlanning(TicketFlow)
    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None
        # new optional `variants`, a PersonalVariantResolver(root) when None
    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode
        # unchanged signature. For a new plan, after the claim, the page check and the existing-plan branch, and before the pack selection:
        #   variant = self.variants.for_ticket(identifier, config)   (may raise SEPersonalVariantRefused / SEPersonalVariantUnreadable / SEPersonalVariantInsideRepository before any planner call or file write)
        #   pack: when workflow is None and variant and variant.pack: variant.pack; else TicketPackSelection(...).select(...) as today
        #   the planner's TicketAgent gets agent.requests.apply_briefs({brief.kind: brief.text for brief in variant.briefs}) when variant
        #   plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None, variant)
        # a plan that already exists is shown as today, its variant section unchanged

Module `hscaffold.module.ticket.plan.variant.variant`:
class PersonalVariantResolver
    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None
    def folder(self, method: PersonalMethod) -> Optional[Path]
    def packs_folder(self, method: PersonalMethod) -> Optional[Path]
    def taken_rule_ids(self, config: HarnessConfig) -> List[str]
    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]
    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]

Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:
class PersonalVariantEligibility(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. Variables CI and HSCAFFOLD_SCHEDULED; needs a ClaimRecord of the ticket by team.me with ClaimVerification.HOST_CREDENTIAL, not released.

Module `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.

Personal method folder layout: `<overrides-dir>/agents/<agent-kind>.md` (an addition to that kind's brief), `<overrides-dir>/packs/<name>.yaml` (a personal workflow pack); `method.rules` lists rule files `<ID>.yaml`.

PLAN.md lines (PlanVariantSection): `**Personal variant:** no personal variant`, or `**Personal variant:** <n> part(s) (variant sha256:<hex>)` followed by `- workflow `&lt;name>` version <v>[ sha256:<hex>]`, `- override `agents/&lt;kind>.md` sha256:<hex>`, `- rule `&lt;ID>` sha256:<hex>`.

AgentRunRequestBuilder (hscaffold.engine.orchestrator.run.agent.request): apply_briefs(briefs: Mapping[AgentKind, str]) -> None; build appends "Personal additions to this brief:" and the text to the kind's prompt before the limit lines.

### <a id="k28"></a>K28: README: the personal variant of a ticket's plan and run

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 6 | [K23](#k23), [K24](#k24), [K25](#k25) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update `src/hscaffold/module/ticket/README.md` for the personal variant (TKT-29). Cover:
- the new package `plan/variant/` (eligibility, guard, section, resolver, errors);
- when a variant applies: the ticket claimed from the verified account of the person at the machine, never with `CI` or `HSCAFFOLD_SCHEDULED` set, never on behalf of another person;
- the layout of the person's method folder (`agents/<kind>.md`, `packs/<name>.yaml`, rule files);
- the refusals;
- the `**Personal variant:**` section of `PLAN.md`;
- how the gate checks it at run time and asks for a new approval when it changed or the ticket was handed over;
- how `TicketPackSelection.recorded` reads a personal pack.

Include a Mermaid diagram of plan, then approval, then run, with the variant check.

T9.26 (open) holds this README: the ticket's start rule holds this task until T9.26 releases it.

Follow the `readme` skill (`.claude/skills/readme/`). Link with relative links:
- REQ-T01-14 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)
- BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)
- BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)
- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)

Draw no graph and touch no `.graphify/` folder. Write in British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the method keys of the personal settings",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/personal/method/test_method.py",
      "tests/model/core/config/personal/test_settings.py"
    ],
    "brief": "Write the tests of the new `method` section of the personal settings (REQ-T01-14 criterion 1, E-F9-05, BR-F9-06).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md (E-F9-05), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).\n\n- In `tests/model/core/config/personal/method/test_method.py`, write one `TestPersonalMethod` class with the six model tests of AGENT.md (`test_defaults`, `test_full_valid_construction`, `test_none_becomes_the_default`, `test_rejects_bad_values`, `test_rejects_unknown_keys`, `test_round_trip`), plus these:\n  - the keys are kebab-case (`overrides-dir`);\n  - a relative `overrides-dir` and a relative rule path are refused, and so is a rule path that does not end in `.yaml`;\n  - a repeated rule is refused;\n  - `~/...`, POSIX absolute and Windows drive paths are accepted;\n  - a workflow name that is not kebab-case is refused;\n  - `empty` is True only with no key set.\n- In `tests/model/core/config/personal/test_settings.py`, keep every existing test. Add tests that `method` defaults to `PersonalMethod()`, that `{\"method\": {...}}` validates, that `None` becomes the default, that a non-mapping raises `SEPersonalSettingsInvalidMethod`, that an unknown key inside `method` raises `SEHarnessConfigUnknownKey` naming `method.<key>`, and that every other top-level key is still refused.\n- Assert the specific exceptions. Use no mocks.\n\nThe code does not exist yet: the tests must collect and fail only because the implementation is missing.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.method.method`:\n\nclass PersonalMethod(HarnessSection)  # base: hscaffold.model.core.config.harness_section.HarnessSection (extra forbid, frozen, kebab-case aliases, refuses credentials and unknown keys with SEHarnessConfigUnknownKey / SEHarnessConfigCredential)\n    SECTION: ClassVar[str] = \"method\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9][a-z0-9-]*$\"\n    RULE_SUFFIX: ClassVar[str] = \".yaml\"\n    HOME_MARK: ClassVar[str] = \"~\"\n    workflow: Optional[str] = None          # key `workflow`: the name of an installed pack or of a personal pack\n    overrides_dir: Optional[str] = None     # key `overrides-dir`: a folder outside the repository, absolute or starting with `~`\n    rules: List[str] = []                   # key `rules`: rule files, each absolute or starting with `~`, ending `.yaml`, each once\n    validate_workflow (mode=\"before\"): None stays None; a str is stripped and must match NAME_PATTERN, else raises SEPersonalMethodInvalidWorkflow\n    validate_overrides_dir (mode=\"before\"): None stays None; a non-empty stripped str that starts with HOME_MARK, or is absolute as a PurePosixPath or a PureWindowsPath, else raises SEPersonalMethodInvalidOverridesDir\n    validate_rules (mode=\"before\"): None becomes []; a list of str, each stripped, non-empty, starting with HOME_MARK or absolute (POSIX or Windows), ending RULE_SUFFIX, no duplicate, else raises SEPersonalMethodInvalidRules\n    @property empty(self) -> bool   # True when workflow is None, overrides_dir is None and rules is empty\n\nModule `hscaffold.model.core.config.personal.method.exception` re-exports, from `personal_method_exceptions.py`:\n    class SEInvalidPersonalMethodException(SEInvalidHarnessConfigException)  # from hscaffold.model.core.config.harness.config.exception\n    class SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException)\n\nModule `hscaffold.model.core.config.personal.settings` (existing):\n\nclass PersonalSettings(HarnessSection)\n    SECTION: ClassVar[str] = \"\"\n    team: PersonalTeam = PersonalTeam()       # unchanged\n    method: PersonalMethod = PersonalMethod() # new, key `method`\n    validate_method (mode=\"before\"): None becomes {}; a dict or a PersonalMethod passes; anything else raises SEPersonalSettingsInvalidMethod\n\nModule `hscaffold.model.core.config.personal.exception` re-exports, sorted, from `personal_settings_exceptions.py`:\n    SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException)  # unchanged\n    SEPersonalSettingsInvalidMethod(SEInvalidPersonalSettingsException)  # new\n    SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException)    # unchanged",
    "done_when": "`uv run pytest tests/model/core/config/personal --collect-only -q` collects the new tests, and they fail only because `hscaffold.model.core.config.personal.method` does not exist yet.",
    "interface": "Module `hscaffold.model.core.config.personal.method.method`:\n\nclass PersonalMethod(HarnessSection)  # base: hscaffold.model.core.config.harness_section.HarnessSection (extra forbid, frozen, kebab-case aliases, refuses credentials and unknown keys with SEHarnessConfigUnknownKey / SEHarnessConfigCredential)\n    SECTION: ClassVar[str] = \"method\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9][a-z0-9-]*$\"\n    RULE_SUFFIX: ClassVar[str] = \".yaml\"\n    HOME_MARK: ClassVar[str] = \"~\"\n    workflow: Optional[str] = None          # key `workflow`: the name of an installed pack or of a personal pack\n    overrides_dir: Optional[str] = None     # key `overrides-dir`: a folder outside the repository, absolute or starting with `~`\n    rules: List[str] = []                   # key `rules`: rule files, each absolute or starting with `~`, ending `.yaml`, each once\n    validate_workflow (mode=\"before\"): None stays None; a str is stripped and must match NAME_PATTERN, else raises SEPersonalMethodInvalidWorkflow\n    validate_overrides_dir (mode=\"before\"): None stays None; a non-empty stripped str that starts with HOME_MARK, or is absolute as a PurePosixPath or a PureWindowsPath, else raises SEPersonalMethodInvalidOverridesDir\n    validate_rules (mode=\"before\"): None becomes []; a list of str, each stripped, non-empty, starting with HOME_MARK or absolute (POSIX or Windows), ending RULE_SUFFIX, no duplicate, else raises SEPersonalMethodInvalidRules\n    @property empty(self) -> bool   # True when workflow is None, overrides_dir is None and rules is empty\n\nModule `hscaffold.model.core.config.personal.method.exception` re-exports, from `personal_method_exceptions.py`:\n    class SEInvalidPersonalMethodException(SEInvalidHarnessConfigException)  # from hscaffold.model.core.config.harness.config.exception\n    class SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException)\n\nModule `hscaffold.model.core.config.personal.settings` (existing):\n\nclass PersonalSettings(HarnessSection)\n    SECTION: ClassVar[str] = \"\"\n    team: PersonalTeam = PersonalTeam()       # unchanged\n    method: PersonalMethod = PersonalMethod() # new, key `method`\n    validate_method (mode=\"before\"): None becomes {}; a dict or a PersonalMethod passes; anything else raises SEPersonalSettingsInvalidMethod\n\nModule `hscaffold.model.core.config.personal.exception` re-exports, sorted, from `personal_settings_exceptions.py`:\n    SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException)  # unchanged\n    SEPersonalSettingsInvalidMethod(SEInvalidPersonalSettingsException)  # new\n    SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException)    # unchanged",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the resolved personal variant models",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/core/config/personal/variant/test_variant.py",
      "tests/model/core/config/personal/variant/test_enums.py",
      "tests/model/core/config/personal/variant/part/test_part.py",
      "tests/model/core/config/personal/variant/brief/test_brief.py"
    ],
    "brief": "Write the tests of the models of a resolved personal variant: its parts, which `PLAN.md` lists with their versions and hashes, and its brief additions (REQ-T01-14 criteria 2 and 6, REQ-T06-27).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md (REQ-T06-27), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12).\n\n- Each model gets one `Test<Model>` class in its own file, with the six model tests of AGENT.md: `TestPersonalVariant` in `variant/test_variant.py`, `TestVariantPart` in `variant/part/test_part.py` and `TestVariantBrief` in `variant/brief/test_brief.py`.\n- `test_enums.py` holds one `TestEnums` class for `VariantPartKind`: its values are kebab-case and unique.\n- `VariantPart`:\n  - a workflow part needs a version; an override or a rule needs a hash `sha256:<64 hex>`;\n  - a version on an override or a rule is refused;\n  - a name that is absolute, starts with `~`, has a drive letter, a backslash or a `..` segment is refused (privacy: no absolute path in PLAN.md);\n  - `bool` and non-str values are refused.\n- `VariantBrief`: a blank text is refused, and so is an unknown kind.\n- `PersonalVariant`:\n  - two briefs of one kind are refused, and so are two workflow parts;\n  - a pack with no workflow part of its name and version is refused;\n  - `empty` is True with no parts.\n- For a valid `WorkflowPack`, read the shipped `default` pack with `WorkflowPackFile().read(\"default\")` (`hscaffold.engine.orchestrator.pack.file.file`).\n- Assert the specific exceptions. Use no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.variant.enums`:\n@unique class VariantPartKind(StrEnum): OVERRIDE = \"override\"; RULE = \"rule\"; WORKFLOW = \"workflow\"\n\nModule `hscaffold.model.core.config.personal.variant.part.part`:\nclass VariantPart(BaseModel)  # model_config: extra=\"forbid\", frozen=True, validate_default=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    UNSAFE_NAME: ClassVar[re.Pattern[str]] = re.compile(r\"^/|^~|^[A-Za-z]:|\\\\|(^|/)\\.\\.(/|$)\")\n    kind: VariantPartKind\n    name: str                       # the pack name, the override path relative to the overrides folder with `/`, or the rule ID; stripped, non-empty, never matching UNSAFE_NAME\n    version: Optional[str] = None   # the pack version, workflow parts only\n    hash: Optional[str] = None      # `sha256:<hex>` of the file; None only for an installed workflow pack\n    validators: validate_kind -> SEVariantPartInvalidKind; validate_name -> SEVariantPartInvalidName; validate_version (None, or stripped non-empty str) -> SEVariantPartInvalidVersion; validate_hash (None, or matches HASH_PATTERN) -> SEVariantPartInvalidHash\n    model_validator(mode=\"after\"): a WORKFLOW part without version raises SEVariantPartMissingVersion; an OVERRIDE or RULE part without hash raises SEVariantPartMissingHash; an OVERRIDE or RULE part with a version raises SEVariantPartInvalidVersion\nModule `hscaffold.model.core.config.personal.variant.part.exception` re-exports, from `variant_part_exceptions.py`: SEInvalidVariantPartException(SEInvalidModelException) [from hscaffold.core.exception], SEVariantPartInvalidHash, SEVariantPartInvalidKind, SEVariantPartInvalidName, SEVariantPartInvalidVersion, SEVariantPartMissingHash, SEVariantPartMissingVersion (each subclassing SEInvalidVariantPartException)\n\nModule `hscaffold.model.core.config.personal.variant.brief.brief`:\nclass VariantBrief(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    kind: AgentKind   # hscaffold.model.extension.adapter.ai.run.enums.AgentKind; validate_kind -> SEVariantBriefInvalidKind\n    text: str         # the personal addition to the kind's brief; stripped, non-empty; validate_text -> SEVariantBriefInvalidText\nModule `hscaffold.model.core.config.personal.variant.brief.exception` re-exports, from `variant_brief_exceptions.py`: SEInvalidVariantBriefException(SEInvalidModelException), SEVariantBriefInvalidKind, SEVariantBriefInvalidText\n\nModule `hscaffold.model.core.config.personal.variant.variant`:\nclass PersonalVariant(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    parts: List[VariantPart] = []         # validate_parts: None -> []; list of VariantPart or mappings, else SEPersonalVariantInvalidParts\n    briefs: List[VariantBrief] = []       # validate_briefs: None -> []; each AgentKind at most once, else SEPersonalVariantInvalidBriefs\n    pack: Optional[WorkflowPack] = None   # hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack; validate_pack: None, a WorkflowPack or a mapping, else SEPersonalVariantInvalidPack\n    model_validator(mode=\"after\"): more than one WORKFLOW part raises SEPersonalVariantInvalidParts; a pack without a WORKFLOW part whose name and version are pack.name and pack.version raises SEPersonalVariantInvalidPack\n    @property empty(self) -> bool   # True when parts is empty\nModule `hscaffold.model.core.config.personal.variant.exception` re-exports, from `personal_variant_exceptions.py`: SEInvalidPersonalVariantException(SEInvalidModelException), SEPersonalVariantInvalidBriefs, SEPersonalVariantInvalidPack, SEPersonalVariantInvalidParts",
    "done_when": "`uv run pytest tests/model/core/config/personal/variant --collect-only -q` collects the tests, and they fail only because the variant models are missing.",
    "interface": "Module `hscaffold.model.core.config.personal.variant.enums`:\n@unique class VariantPartKind(StrEnum): OVERRIDE = \"override\"; RULE = \"rule\"; WORKFLOW = \"workflow\"\n\nModule `hscaffold.model.core.config.personal.variant.part.part`:\nclass VariantPart(BaseModel)  # model_config: extra=\"forbid\", frozen=True, validate_default=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    UNSAFE_NAME: ClassVar[re.Pattern[str]] = re.compile(r\"^/|^~|^[A-Za-z]:|\\\\|(^|/)\\.\\.(/|$)\")\n    kind: VariantPartKind\n    name: str                       # the pack name, the override path relative to the overrides folder with `/`, or the rule ID; stripped, non-empty, never matching UNSAFE_NAME\n    version: Optional[str] = None   # the pack version, workflow parts only\n    hash: Optional[str] = None      # `sha256:<hex>` of the file; None only for an installed workflow pack\n    validators: validate_kind -> SEVariantPartInvalidKind; validate_name -> SEVariantPartInvalidName; validate_version (None, or stripped non-empty str) -> SEVariantPartInvalidVersion; validate_hash (None, or matches HASH_PATTERN) -> SEVariantPartInvalidHash\n    model_validator(mode=\"after\"): a WORKFLOW part without version raises SEVariantPartMissingVersion; an OVERRIDE or RULE part without hash raises SEVariantPartMissingHash; an OVERRIDE or RULE part with a version raises SEVariantPartInvalidVersion\nModule `hscaffold.model.core.config.personal.variant.part.exception` re-exports, from `variant_part_exceptions.py`: SEInvalidVariantPartException(SEInvalidModelException) [from hscaffold.core.exception], SEVariantPartInvalidHash, SEVariantPartInvalidKind, SEVariantPartInvalidName, SEVariantPartInvalidVersion, SEVariantPartMissingHash, SEVariantPartMissingVersion (each subclassing SEInvalidVariantPartException)\n\nModule `hscaffold.model.core.config.personal.variant.brief.brief`:\nclass VariantBrief(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    kind: AgentKind   # hscaffold.model.extension.adapter.ai.run.enums.AgentKind; validate_kind -> SEVariantBriefInvalidKind\n    text: str         # the personal addition to the kind's brief; stripped, non-empty; validate_text -> SEVariantBriefInvalidText\nModule `hscaffold.model.core.config.personal.variant.brief.exception` re-exports, from `variant_brief_exceptions.py`: SEInvalidVariantBriefException(SEInvalidModelException), SEVariantBriefInvalidKind, SEVariantBriefInvalidText\n\nModule `hscaffold.model.core.config.personal.variant.variant`:\nclass PersonalVariant(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    parts: List[VariantPart] = []         # validate_parts: None -> []; list of VariantPart or mappings, else SEPersonalVariantInvalidParts\n    briefs: List[VariantBrief] = []       # validate_briefs: None -> []; each AgentKind at most once, else SEPersonalVariantInvalidBriefs\n    pack: Optional[WorkflowPack] = None   # hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack; validate_pack: None, a WorkflowPack or a mapping, else SEPersonalVariantInvalidPack\n    model_validator(mode=\"after\"): more than one WORKFLOW part raises SEPersonalVariantInvalidParts; a pack without a WORKFLOW part whose name and version are pack.name and pack.version raises SEPersonalVariantInvalidPack\n    @property empty(self) -> bool   # True when parts is empty\nModule `hscaffold.model.core.config.personal.variant.exception` re-exports, from `personal_variant_exceptions.py`: SEInvalidPersonalVariantException(SEInvalidModelException), SEPersonalVariantInvalidBriefs, SEPersonalVariantInvalidPack, SEPersonalVariantInvalidParts",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: personal brief additions in the agent run request",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/run/agent/request/test_brief.py"
    ],
    "brief": "Write the tests that `AgentRunRequestBuilder` adds a person's own addition to an agent kind's brief, and changes nothing without one (REQ-T01-14 criteria 2 and 8, D47).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md (REQ-T05-15).\n\n- `tests/engine/orchestrator/run/agent/` already holds five Python files, so this file goes in the sub-folder `request/`.\n- Write one `TestAgentRunRequestBuilderBrief` class with these tests:\n  - with no brief, `build` gives exactly today's prompt, limit lines included;\n  - after `apply_briefs({AgentKind.PLANNER: \"text\"})`, the planner's prompt holds the heading and the text after the original prompt and before the turn and time limit lines, and another kind's prompt is unchanged;\n  - a blank text is dropped;\n  - `apply_briefs` replaces the previous briefs;\n  - `brief_for` returns the text or None;\n  - a blank prompt still gets no addition.\n- Read `tests/engine/orchestrator/run/agent/test_request.py` for how the builder is built in tests. Use the real shipped `app.yaml` and no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.request` (existing):\n\nclass AgentRunRequestBuilder\n    SECTION, READ_ONLY_TOOLS, EDITING_TOOLS, TURN_LIMIT_LINE, TIME_LIMIT_LINE  # unchanged\n    PERSONAL_BRIEF_HEADING: ClassVar[str] = \"Personal additions to this brief:\"   # new\n    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None   # unchanged signature; also sets self.briefs: Dict[AgentKind, str] = {}\n    def kind_catalog(self) -> AgentKindCatalog                    # unchanged\n    def tier_for(self, kind: AgentKind) -> AgentTier              # unchanged\n    def tools_for(self, kind: AgentKind) -> List[AgentTool]       # unchanged\n    def timeout_for(self, kind: AgentKind) -> int                 # unchanged\n    def read_only_kinds(self) -> List[AgentKind]                  # unchanged\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str   # unchanged\n    def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]   # unchanged\n    def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None   # new: replaces self.briefs with the given texts, stripped, blank ones dropped\n    def brief_for(self, kind: AgentKind) -> Optional[str]             # new: the kind's personal addition, or None\n    def personal(self, prompt: str, kind: AgentKind) -> str           # new: the prompt unchanged when the kind has no addition, else prompt.rstrip() + \"\\n\\n\" + PERSONAL_BRIEF_HEADING + \"\\n\\n\" + addition\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n        # unchanged signature; for a non-blank prompt the request prompt is instruction(personal(prompt, kind), max_turns, timeout_s), so the addition comes before the limit lines; a blank prompt is passed unchanged\n\nAgentKind, AgentTier, AgentTool: hscaffold.model.extension.adapter.ai.run.enums. AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent/request --collect-only -q` collects the tests, and they fail only on the missing methods.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.request` (existing):\n\nclass AgentRunRequestBuilder\n    SECTION, READ_ONLY_TOOLS, EDITING_TOOLS, TURN_LIMIT_LINE, TIME_LIMIT_LINE  # unchanged\n    PERSONAL_BRIEF_HEADING: ClassVar[str] = \"Personal additions to this brief:\"   # new\n    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None   # unchanged signature; also sets self.briefs: Dict[AgentKind, str] = {}\n    def kind_catalog(self) -> AgentKindCatalog                    # unchanged\n    def tier_for(self, kind: AgentKind) -> AgentTier              # unchanged\n    def tools_for(self, kind: AgentKind) -> List[AgentTool]       # unchanged\n    def timeout_for(self, kind: AgentKind) -> int                 # unchanged\n    def read_only_kinds(self) -> List[AgentKind]                  # unchanged\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str   # unchanged\n    def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]   # unchanged\n    def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None   # new: replaces self.briefs with the given texts, stripped, blank ones dropped\n    def brief_for(self, kind: AgentKind) -> Optional[str]             # new: the kind's personal addition, or None\n    def personal(self, prompt: str, kind: AgentKind) -> str           # new: the prompt unchanged when the kind has no addition, else prompt.rstrip() + \"\\n\\n\" + PERSONAL_BRIEF_HEADING + \"\\n\\n\" + addition\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n        # unchanged signature; for a non-blank prompt the request prompt is instruction(personal(prompt, kind), max_turns, timeout_s), so the addition comes before the limit lines; a blank prompt is passed unchanged\n\nAgentKind, AgentTier, AgentTool: hscaffold.model.extension.adapter.ai.run.enums. AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: recording the person keeps the method section",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/core/config/people/settings/test_record.py"
    ],
    "brief": "Write the tests that `PersonalSettingsFile` reads the new `method` section, and that `record_me` writes `team.me` without losing it (REQ-T01-14 criterion 1, BR-F9-06: the settings stay the person's own, outside the repository).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06), docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md (E-F9-05).\n\n- Write one `TestPersonalSettingsFileMethod` class, using a `tmp_path` home and `platform=\"linux\"`:\n  - a `settings.yaml` with `method: {workflow: my-pack, overrides-dir: ~/.hscaffold/method, rules: [~/rules/ANA-1.yaml]}` reads into `PersonalSettings.method`;\n  - an unknown key under `method` raises `SEPersonalSettingsInvalid`;\n  - `record_me(\"ana\")` on a file holding a `method` section keeps that section, and so does a second call;\n  - with no `method` section, the file written holds no `method` values other than the defaults.\n- Read `tests/core/config/people/settings/test_settings.py` for the existing style. Use no mocks.\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.config.people.settings.settings` (existing):\n\nclass PersonalSettingsFile\n    def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   # unchanged\n    def path(self) -> Path                       # unchanged: <home>/.config/hscaffold/settings.yaml on linux\n    def read(self) -> PersonalSettings           # unchanged; now also reads the `method` section; raises SEPersonalSettingsUnreadable, SEPersonalSettingsInvalid (hscaffold.core.config.people.settings.exception)\n    def record_me(self, person_id: str) -> bool  # unchanged signature; writes current.model_copy(update={\"team\": PersonalTeam(me=person_id)}), so every other section, `method` included, is kept; False when the file already held the id\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection): team: PersonalTeam = PersonalTeam(); method: PersonalMethod = PersonalMethod()\n\nModule `hscaffold.model.core.config.personal.method.method`:\nclass PersonalMethod(HarnessSection): SECTION = \"method\"; workflow: Optional[str] = None; overrides_dir: Optional[str] = None (key `overrides-dir`); rules: List[str] = []; @property empty -> bool",
    "done_when": "`uv run pytest tests/core/config/people/settings/test_record.py --collect-only -q` collects the tests, and the tests that need the `method` field fail only because it is missing.",
    "interface": "Module `hscaffold.core.config.people.settings.settings` (existing):\n\nclass PersonalSettingsFile\n    def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   # unchanged\n    def path(self) -> Path                       # unchanged: <home>/.config/hscaffold/settings.yaml on linux\n    def read(self) -> PersonalSettings           # unchanged; now also reads the `method` section; raises SEPersonalSettingsUnreadable, SEPersonalSettingsInvalid (hscaffold.core.config.people.settings.exception)\n    def record_me(self, person_id: str) -> bool  # unchanged signature; writes current.model_copy(update={\"team\": PersonalTeam(me=person_id)}), so every other section, `method` included, is kept; False when the file already held the id\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection): team: PersonalTeam = PersonalTeam(); method: PersonalMethod = PersonalMethod()\n\nModule `hscaffold.model.core.config.personal.method.method`:\nclass PersonalMethod(HarnessSection): SECTION = \"method\"; workflow: Optional[str] = None; overrides_dir: Optional[str] = None (key `overrides-dir`); rules: List[str] = []; @property empty -> bool",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: when a personal variant applies",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/variant/eligibility/test_eligibility.py"
    ],
    "brief": "Write the tests of `PersonalVariantEligibility`, which says whether a person's variant may apply to a ticket. It applies only to a ticket claimed from the verified account of the person at the machine, never in CI, in a scheduled run or on behalf of another person (REQ-T01-14 criteria 2, 3 and 7, BR-F5-11, D44).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md (D44), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11).\n\n- Write one `TestPersonalVariantEligibility` class.\n- Build a real claims file with `ClaimFile(root).write(ClaimFile(root).read().with_claim(ClaimRecord(...)))` and a real `PersonalSettingsFile(home=tmp_path, platform=\"linux\")` whose file holds `team: {me: ana}`.\n- **Always pass an explicit `environment`**, because CI sets `CI=true`.\n- Cover each case:\n  - applies: claim by `ana`, `HOST_CREDENTIAL`, not released, `me: ana`, `environment={}`;\n  - CI set (`CI=true`), and `CI=false` or `CI=\"\"` ignored;\n  - `HSCAFFOLD_SCHEDULED=1`;\n  - no claims file or no claim of the ticket;\n  - a released claim;\n  - a claim by `bea` (another person, or a run on behalf of them);\n  - a claim with `ClaimVerification.STATED`;\n  - no `team.me`;\n  - the order of the checks: with CI set, the personal settings file is not even read, so an unreadable settings file raises nothing.\n- `reason` returns a non-empty sentence for every case where the variant does not apply, and `applies` is its negation.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\n\nclass PersonalVariantEligibility\n    CI_VARIABLE: ClassVar[str] = \"CI\"\n    SCHEDULED_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n    OFF_VALUES: ClassVar[Tuple[str, ...]] = (\"\", \"0\", \"false\", \"no\")   # compared case-folded and stripped\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(); claims to ClaimFile(root); environment to os.environ\n    def reason(self, ticket_id: str) -> Optional[str]\n        # None when the variant applies, else one sentence why not, the checks in this order:\n        # 1. CI_VARIABLE set to a value not in OFF_VALUES -> a run in CI\n        # 2. SCHEDULED_VARIABLE set to a value not in OFF_VALUES -> a scheduled run\n        # 3. claims.read().of(ticket_id) is None -> no claim of the ticket\n        # 4. the record has a release_reason -> the claim was released\n        # 5. record.verified != ClaimVerification.HOST_CREDENTIAL -> not claimed from a verified account\n        # 6. settings.read().team.me is None -> nobody is recorded at this machine\n        # 7. record.person != team.me -> claimed by another person\n        # raises SEPersonalSettingsUnreadable / SEPersonalSettingsInvalid only from step 6, as PersonalSettingsFile.read does\n    def applies(self, ticket_id: str) -> bool   # reason(ticket_id) is None\n\nUsed names:\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings (read() -> PersonalSettings with .team.me)\n- ClaimFile: hscaffold.module.board.claim.file.file (ClaimFile(root).read().of(ticket_id) -> Optional[ClaimRecord]; .read().with_claim(record); .write(claims))\n- ClaimRecord: hscaffold.model.module.board.claim.record.record (ticket, person, verified, claimed_at, last_activity_at, handed_over_from, release_reason)\n- ClaimVerification: hscaffold.model.module.board.claim.enums (HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\")",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/eligibility --collect-only -q` collects the tests, and they fail only because the module is missing.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\n\nclass PersonalVariantEligibility\n    CI_VARIABLE: ClassVar[str] = \"CI\"\n    SCHEDULED_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n    OFF_VALUES: ClassVar[Tuple[str, ...]] = (\"\", \"0\", \"false\", \"no\")   # compared case-folded and stripped\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(); claims to ClaimFile(root); environment to os.environ\n    def reason(self, ticket_id: str) -> Optional[str]\n        # None when the variant applies, else one sentence why not, the checks in this order:\n        # 1. CI_VARIABLE set to a value not in OFF_VALUES -> a run in CI\n        # 2. SCHEDULED_VARIABLE set to a value not in OFF_VALUES -> a scheduled run\n        # 3. claims.read().of(ticket_id) is None -> no claim of the ticket\n        # 4. the record has a release_reason -> the claim was released\n        # 5. record.verified != ClaimVerification.HOST_CREDENTIAL -> not claimed from a verified account\n        # 6. settings.read().team.me is None -> nobody is recorded at this machine\n        # 7. record.person != team.me -> claimed by another person\n        # raises SEPersonalSettingsUnreadable / SEPersonalSettingsInvalid only from step 6, as PersonalSettingsFile.read does\n    def applies(self, ticket_id: str) -> bool   # reason(ticket_id) is None\n\nUsed names:\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings (read() -> PersonalSettings with .team.me)\n- ClaimFile: hscaffold.module.board.claim.file.file (ClaimFile(root).read().of(ticket_id) -> Optional[ClaimRecord]; .read().with_claim(record); .write(claims))\n- ClaimRecord: hscaffold.model.module.board.claim.record.record (ticket, person, verified, claimed_at, last_activity_at, handed_over_from, release_reason)\n- ClaimVerification: hscaffold.model.module.board.claim.enums (HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\")",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: the guard of a personal variant",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/variant/guard/test_guard.py"
    ],
    "brief": "Write the tests of `PersonalVariantGuard`, which refuses a personal variant that could weaken a control, change a shared file or turn off a rule. Every refusal names the part (BR-F3-11, REQ-T01-14 criteria 4 and 5, BR-F5-12, REQ-T08-04).\n\nSpecifications: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md (REQ-T08-04).\n\nWrite one `TestPersonalVariantGuard` class:\n- `check_outside` passes for a path outside `root`, and raises `SEPersonalVariantInsideRepository` for `root` itself, a file below it, and a path that reaches it through `..` or a symlink.\n- `check_override(\"agents/planner.md\")` returns `AgentKind.PLANNER`. `agents/unknown.md`, `agents/planner.txt`, `neutral/agents/planner.md` and `agents/sub/planner.md` raise `SEPersonalVariantRefused`, whose `cause` names the path.\n- `check_rule` passes for a new rule ID, and raises `SEPersonalVariantRefused` naming the ID when the ID is among the project's or a pack's rules.\n\nBuild `RuleDefinition` objects with `RuleDefinition.model_validate` (`hscaffold.model.module.rule.definition.definition`), as the existing rule tests do.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.guard.guard`:\n\nclass PersonalVariantGuard\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    BRIEF_SUFFIX: ClassVar[str] = \".md\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check_outside(self, path: Path, root: Path) -> None\n        # compares path.resolve() with root.resolve(); raises SEPersonalVariantInsideRepository when path is root or below it\n    def check_override(self, relative: str) -> AgentKind\n        # relative: a path below the overrides folder, with `/`; must be exactly `agents/<kind>.md` with <kind> a value of AgentKind; returns that kind; raises SEPersonalVariantRefused naming the path otherwise\n    def check_rule(self, definition: RuleDefinition, taken: Sequence[str]) -> None\n        # raises SEPersonalVariantRefused naming definition.id when it is in taken (the IDs of the project's rules and of its rule packs, on or off): a personal rule only adds a check\n\nModule `hscaffold.module.ticket.plan.variant.exception` re-exports, sorted, from `personal_variant_errors.py`:\n    class SEPersonalVariantError(SEError)          # SEError from hscaffold.core.exception; (cause, action) as every SEError\n    class SEPersonalVariantInsideRepository(SEPersonalVariantError)\n    class SEPersonalVariantRefused(SEPersonalVariantError)\n    class SEPersonalVariantUnreadable(SEPersonalVariantError)\n\nUsed names: AgentKind (hscaffold.model.extension.adapter.ai.run.enums), RuleDefinition (hscaffold.model.module.rule.definition.definition, field id).",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/guard --collect-only -q` collects the tests, and they fail only because the module is missing.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.guard.guard`:\n\nclass PersonalVariantGuard\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    BRIEF_SUFFIX: ClassVar[str] = \".md\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check_outside(self, path: Path, root: Path) -> None\n        # compares path.resolve() with root.resolve(); raises SEPersonalVariantInsideRepository when path is root or below it\n    def check_override(self, relative: str) -> AgentKind\n        # relative: a path below the overrides folder, with `/`; must be exactly `agents/<kind>.md` with <kind> a value of AgentKind; returns that kind; raises SEPersonalVariantRefused naming the path otherwise\n    def check_rule(self, definition: RuleDefinition, taken: Sequence[str]) -> None\n        # raises SEPersonalVariantRefused naming definition.id when it is in taken (the IDs of the project's rules and of its rule packs, on or off): a personal rule only adds a check\n\nModule `hscaffold.module.ticket.plan.variant.exception` re-exports, sorted, from `personal_variant_errors.py`:\n    class SEPersonalVariantError(SEError)          # SEError from hscaffold.core.exception; (cause, action) as every SEError\n    class SEPersonalVariantInsideRepository(SEPersonalVariantError)\n    class SEPersonalVariantRefused(SEPersonalVariantError)\n    class SEPersonalVariantUnreadable(SEPersonalVariantError)\n\nUsed names: AgentKind (hscaffold.model.extension.adapter.ai.run.enums), RuleDefinition (hscaffold.model.module.rule.definition.definition, field id).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: resolving a person's variant from their method folder",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/variant/test_variant.py",
      "tests/module/ticket/plan/variant/helpers.py"
    ],
    "brief": "Write the tests of `PersonalVariantResolver`. It reads the person's `method` settings, their overrides folder, their personal workflow pack and their rule files into a `PersonalVariant` with hashes, and refuses whatever would weaken a control (REQ-T01-14 criteria 1, 2, 4, 5 and 8, BR-F3-11, BR-F5-12, D61).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md (D61), docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (I-T07-01).\n\n- In `helpers.py`, write the functions that build a personal method folder outside the project in `tmp_path`:\n  - a brief addition `agents/<kind>.md`;\n  - a personal workflow pack `packs/<name>.yaml`: copy the shipped `default` pack's data from `app.yaml` (read it with `AppConfigFile().find(\"workflow-pack\")`), and give another variant without its `stop-for-person` code review step;\n  - a rule file `<ID>.yaml` of the new rule format;\n  - a project with a `harness.yaml` and rule pages.\n- Write one `TestPersonalVariantResolver` class:\n  - an empty method gives None;\n  - one brief gives a variant with one override part (`agents/planner.md`, the `sha256:` of its bytes) and one brief;\n  - dot files are ignored;\n  - a personal pack is read from `packs/`, and its part has a version and a hash;\n  - an installed pack named with no personal file gives a part with a version and no hash;\n  - a personal pack without the code review raises `SEPersonalVariantRefused` naming the pack;\n  - an unknown pack raises `SEPersonalVariantRefused`;\n  - a rule with the ID of a project rule page, or of a pack's rule, raises `SEPersonalVariantRefused`;\n  - a missing rule file raises `SEPersonalVariantUnreadable`;\n  - an overrides folder or a rule inside the project raises `SEPersonalVariantInsideRepository`;\n  - `~` expands to the given home;\n  - the same files give the same variant;\n  - `for_ticket` returns None whenever the eligibility gives a reason (inject a `PersonalVariantEligibility` with `environment={\"CI\": \"true\"}`), and the variant when it applies;\n  - nothing is written below the project root.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.variant`:\n\nclass PersonalVariantResolver\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    PACKS_FOLDER: ClassVar[str] = \"packs\"\n    HASH_PREFIX: ClassVar[str] = \"sha256:\"\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(home=home); eligibility to PersonalVariantEligibility(root, settings=self.settings); guard to PersonalVariantGuard(); home to Path.home()\n    def folder(self, method: PersonalMethod) -> Optional[Path]          # overrides_dir with a leading `~` replaced by home; None when unset\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]    # folder(method) / PACKS_FOLDER, or None\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n        # RulePageFile().ids(root / rules.pages_dir) with rules = config.rules or RulesConfig(), plus, for each pack of rules.packs or [], pack.rules and the rule of each pack.off entry; sorted, each once\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n        # None when method.empty or no part is found. Otherwise, in this order:\n        # - folder: guard.check_outside(folder, root) when set; a missing folder gives no override\n        # - overrides: every file below the folder except the packs/ sub-tree and names starting with `.`, sorted by relative path with `/`; guard.check_outside, kind = guard.check_override(relative); text read in UTF-8 -> VariantBrief(kind, text); VariantPart(kind=OVERRIDE, name=relative, hash=\"sha256:\"+sha256 of the bytes)\n        # - workflow: when packs_folder/<workflow>.yaml exists, WorkflowPackFile(folder=packs_folder).read(name) and a part with version and the file hash; else WorkflowPackFile().read(name) and a part with version and hash None; any SEWorkflowPackError raises SEPersonalVariantRefused naming method.workflow and the pack, from the error\n        # - rules: each path with `~` expanded; guard.check_outside; RulePageFile().read_definition(path), None raises SEPersonalVariantUnreadable; SERuleDefinitionUnreadableError raises SEPersonalVariantUnreadable from it; guard.check_rule(definition, taken_rule_ids(config)); VariantPart(kind=RULE, name=definition.id, hash of the file)\n        # parts are ordered workflow, overrides, rules; returns PersonalVariant(parts, briefs, pack)\n        # raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository; nothing is written anywhere\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n        # None when eligibility.reason(ticket_id) is not None (logged at INFO with the reason); else read(config, settings.read().method)\n\nUsed names:\n- PersonalVariantEligibility(root, settings=None, claims=None, environment=None, logger=None).reason(ticket_id) -> Optional[str]: hscaffold.module.ticket.plan.variant.eligibility.eligibility\n- PersonalVariantGuard: hscaffold.module.ticket.plan.variant.guard.guard (check_outside(path, root), check_override(relative) -> AgentKind, check_rule(definition, taken))\n- errors SEPersonalVariantError, SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable: hscaffold.module.ticket.plan.variant.exception\n- PersonalVariant(parts, briefs, pack, @property empty): hscaffold.model.core.config.personal.variant.variant\n- VariantPart(kind, name, version, hash): hscaffold.model.core.config.personal.variant.part.part\n- VariantBrief(kind, text): hscaffold.model.core.config.personal.variant.brief.brief\n- VariantPartKind: hscaffold.model.core.config.personal.variant.enums (OVERRIDE, RULE, WORKFLOW)\n- PersonalMethod(workflow, overrides_dir, rules, empty): hscaffold.model.core.config.personal.method.method\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings\n- WorkflowPackFile(folder=None, version=None).read(name) -> WorkflowPack: hscaffold.engine.orchestrator.pack.file.file; SEWorkflowPackError: hscaffold.engine.orchestrator.pack.exception\n- RulePageFile().ids(folder), .read_definition(path): hscaffold.module.rule.index.page.page; SERuleDefinitionUnreadableError from that module's exception package\n- HarnessConfig.rules: Optional[RulesConfig] (pages_dir, packs: Optional[List[RulePack]] with rules: List[str], off: List[RuleOff] with rule)",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/test_variant.py --collect-only -q` collects the tests, and they fail only because the module is missing.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.variant`:\n\nclass PersonalVariantResolver\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    PACKS_FOLDER: ClassVar[str] = \"packs\"\n    HASH_PREFIX: ClassVar[str] = \"sha256:\"\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(home=home); eligibility to PersonalVariantEligibility(root, settings=self.settings); guard to PersonalVariantGuard(); home to Path.home()\n    def folder(self, method: PersonalMethod) -> Optional[Path]          # overrides_dir with a leading `~` replaced by home; None when unset\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]    # folder(method) / PACKS_FOLDER, or None\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n        # RulePageFile().ids(root / rules.pages_dir) with rules = config.rules or RulesConfig(), plus, for each pack of rules.packs or [], pack.rules and the rule of each pack.off entry; sorted, each once\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n        # None when method.empty or no part is found. Otherwise, in this order:\n        # - folder: guard.check_outside(folder, root) when set; a missing folder gives no override\n        # - overrides: every file below the folder except the packs/ sub-tree and names starting with `.`, sorted by relative path with `/`; guard.check_outside, kind = guard.check_override(relative); text read in UTF-8 -> VariantBrief(kind, text); VariantPart(kind=OVERRIDE, name=relative, hash=\"sha256:\"+sha256 of the bytes)\n        # - workflow: when packs_folder/<workflow>.yaml exists, WorkflowPackFile(folder=packs_folder).read(name) and a part with version and the file hash; else WorkflowPackFile().read(name) and a part with version and hash None; any SEWorkflowPackError raises SEPersonalVariantRefused naming method.workflow and the pack, from the error\n        # - rules: each path with `~` expanded; guard.check_outside; RulePageFile().read_definition(path), None raises SEPersonalVariantUnreadable; SERuleDefinitionUnreadableError raises SEPersonalVariantUnreadable from it; guard.check_rule(definition, taken_rule_ids(config)); VariantPart(kind=RULE, name=definition.id, hash of the file)\n        # parts are ordered workflow, overrides, rules; returns PersonalVariant(parts, briefs, pack)\n        # raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository; nothing is written anywhere\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n        # None when eligibility.reason(ticket_id) is not None (logged at INFO with the reason); else read(config, settings.read().method)\n\nUsed names:\n- PersonalVariantEligibility(root, settings=None, claims=None, environment=None, logger=None).reason(ticket_id) -> Optional[str]: hscaffold.module.ticket.plan.variant.eligibility.eligibility\n- PersonalVariantGuard: hscaffold.module.ticket.plan.variant.guard.guard (check_outside(path, root), check_override(relative) -> AgentKind, check_rule(definition, taken))\n- errors SEPersonalVariantError, SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable: hscaffold.module.ticket.plan.variant.exception\n- PersonalVariant(parts, briefs, pack, @property empty): hscaffold.model.core.config.personal.variant.variant\n- VariantPart(kind, name, version, hash): hscaffold.model.core.config.personal.variant.part.part\n- VariantBrief(kind, text): hscaffold.model.core.config.personal.variant.brief.brief\n- VariantPartKind: hscaffold.model.core.config.personal.variant.enums (OVERRIDE, RULE, WORKFLOW)\n- PersonalMethod(workflow, overrides_dir, rules, empty): hscaffold.model.core.config.personal.method.method\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings\n- WorkflowPackFile(folder=None, version=None).read(name) -> WorkflowPack: hscaffold.engine.orchestrator.pack.file.file; SEWorkflowPackError: hscaffold.engine.orchestrator.pack.exception\n- RulePageFile().ids(folder), .read_definition(path): hscaffold.module.rule.index.page.page; SERuleDefinitionUnreadableError from that module's exception package\n- HarnessConfig.rules: Optional[RulesConfig] (pages_dir, packs: Optional[List[RulePack]] with rules: List[str], off: List[RuleOff] with rule)",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the personal variant section of PLAN.md",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/variant/section/test_section.py"
    ],
    "brief": "Write the tests of `PlanVariantSection`, which renders and reads the lines of `PLAN.md` that list a personal variant, or say \"no personal variant\", and fingerprints the variant (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, NFR privacy: no absolute path or user name in a generated file).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/05-non-functional/privacy.md (NFR-PRIV-07).\n\nWrite one `TestPlanVariantSection` class:\n- `lines(None)` is exactly `[\"**Personal variant:** no personal variant\"]`.\n- A variant with a workflow part, an override and a rule gives the head line, then one line per part in its order, in the formats of the interface.\n- `digest` is `none` for None. For a variant it is 64 hex characters, the same for the same parts in another order, and different when one hash changes.\n- `recorded` reads the digest back from the lines of `lines(variant)` mixed with other lines. It gives `none` for no head line and for the none text.\n- `personal_workflow` gives the pack name only for a workflow part line with a hash.\n- `describe` gives the console lines.\n- No line holds `/home`, `~` or a drive letter.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.section.section`:\n\nclass PlanVariantSection\n    PREFIX: ClassVar[str] = \"**Personal variant:**\"\n    NONE_TEXT: ClassVar[str] = \"no personal variant\"\n    NONE_DIGEST: ClassVar[str] = \"none\"\n    HEAD_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"\\*\\*Personal variant:\\*\\* \\d+ parts? \\(variant sha256:([0-9a-f]{64})\\)\")\n    PART_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"- (workflow|override|rule) `([^`]+)`(?: version (\\S+))?(?: (sha256:[0-9a-f]{64}))?\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def digest(self, variant: Optional[PersonalVariant]) -> str\n        # NONE_DIGEST for None; else the hex SHA-256 of json.dumps of the parts' model_dump(mode=\"json\") sorted by (kind, name), with sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False\n    def lines(self, variant: Optional[PersonalVariant]) -> List[str]\n        # None: [f\"{PREFIX} {NONE_TEXT}\"]\n        # else [f\"{PREFIX} {n} part{'s' if n != 1 else ''} (variant sha256:{digest})\"] + one line per part, in the variant's order:\n        #   workflow: f\"- workflow `{name}` version {version}\" + (f\" {hash}\" when hash)\n        #   override: f\"- override `{name}` {hash}\"\n        #   rule:     f\"- rule `{name}` {hash}\"\n    def recorded(self, lines: Sequence[str]) -> str\n        # the digest of the first line starting with PREFIX that matches HEAD_LINE; NONE_DIGEST when there is no such line or the line holds NONE_TEXT\n    def personal_workflow(self, lines: Sequence[str]) -> Optional[str]\n        # the name of the first PART_LINE of kind workflow that has a hash (a personal pack), else None\n    def describe(self, variant: Optional[PersonalVariant]) -> List[str]\n        # [\"Personal variant: none\"] for None; else [f\"Personal variant: {n} part(s)\"] + [f\"  {kind} {name} {version or ''} {hash or ''}\" stripped and single-spaced]\n\nUsed names: PersonalVariant(parts: List[VariantPart], briefs, pack) from hscaffold.model.core.config.personal.variant.variant; VariantPart(kind: VariantPartKind, name: str, version: Optional[str], hash: Optional[str]) from hscaffold.model.core.config.personal.variant.part.part; VariantPartKind (OVERRIDE=\"override\", RULE=\"rule\", WORKFLOW=\"workflow\") from hscaffold.model.core.config.personal.variant.enums.",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/section --collect-only -q` collects the tests, and they fail only because the module is missing.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.section.section`:\n\nclass PlanVariantSection\n    PREFIX: ClassVar[str] = \"**Personal variant:**\"\n    NONE_TEXT: ClassVar[str] = \"no personal variant\"\n    NONE_DIGEST: ClassVar[str] = \"none\"\n    HEAD_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"\\*\\*Personal variant:\\*\\* \\d+ parts? \\(variant sha256:([0-9a-f]{64})\\)\")\n    PART_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"- (workflow|override|rule) `([^`]+)`(?: version (\\S+))?(?: (sha256:[0-9a-f]{64}))?\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def digest(self, variant: Optional[PersonalVariant]) -> str\n        # NONE_DIGEST for None; else the hex SHA-256 of json.dumps of the parts' model_dump(mode=\"json\") sorted by (kind, name), with sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False\n    def lines(self, variant: Optional[PersonalVariant]) -> List[str]\n        # None: [f\"{PREFIX} {NONE_TEXT}\"]\n        # else [f\"{PREFIX} {n} part{'s' if n != 1 else ''} (variant sha256:{digest})\"] + one line per part, in the variant's order:\n        #   workflow: f\"- workflow `{name}` version {version}\" + (f\" {hash}\" when hash)\n        #   override: f\"- override `{name}` {hash}\"\n        #   rule:     f\"- rule `{name}` {hash}\"\n    def recorded(self, lines: Sequence[str]) -> str\n        # the digest of the first line starting with PREFIX that matches HEAD_LINE; NONE_DIGEST when there is no such line or the line holds NONE_TEXT\n    def personal_workflow(self, lines: Sequence[str]) -> Optional[str]\n        # the name of the first PART_LINE of kind workflow that has a hash (a personal pack), else None\n    def describe(self, variant: Optional[PersonalVariant]) -> List[str]\n        # [\"Personal variant: none\"] for None; else [f\"Personal variant: {n} part(s)\"] + [f\"  {kind} {name} {version or ''} {hash or ''}\" stripped and single-spaced]\n\nUsed names: PersonalVariant(parts: List[VariantPart], briefs, pack) from hscaffold.model.core.config.personal.variant.variant; VariantPart(kind: VariantPartKind, name: str, version: Optional[str], hash: Optional[str]) from hscaffold.model.core.config.personal.variant.part.part; VariantPartKind (OVERRIDE=\"override\", RULE=\"rule\", WORKFLOW=\"workflow\") from hscaffold.model.core.config.personal.variant.enums.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: PLAN.md records, reads and replaces the personal variant",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/document/variant/test_variant.py"
    ],
    "brief": "Write the tests that `TicketPlanFile` writes the personal variant section outside the view and above the task sections, reads its digest back and replaces it, without touching the view, the fingerprint or the status line (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, D47).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).\n\n- `tests/module/ticket/plan/document/` already holds five Python files, so this file goes in the sub-folder `variant/`.\n- Use `a_task` and `a_plan` from `tests.module.ticket.plan.helpers` and a `tmp_path` ticket folder.\n- Write one `TestTicketPlanFileVariant` class:\n  - `write(title, tasks)` holds the line `**Personal variant:** no personal variant` after the title and the workflow line, before `<!-- plan:view -->`;\n  - `write(..., variant=v)` holds the lines of `PlanVariantSection().lines(v)` there;\n  - `variant_digest()` matches `PlanVariantSection().digest(v)`, and is `none` for a plan written without a variant line (a plan written before this ticket) and for a missing file;\n  - `variant_lines()` gives the recorded lines;\n  - `write_variant(other)` replaces only those lines: `current()` and `digest()` are unchanged, and the first line (approved or awaiting) is unchanged;\n  - `show` prints `Personal variant: no personal variant`, or the head and an indented line per part;\n  - `approve()` and `void()` keep the section.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.document.document` (existing):\n\nclass TicketPlanFile\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None\n        # unchanged signature; also sets self.section = PlanVariantSection()\n    def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None, variant: Optional[PersonalVariant] = None) -> None\n        # new optional `variant`: the lines of self.section.lines(variant) (the none line when None) are written after the title and the workflow line, then a blank line, before VIEW_START; the view, the fingerprint and the json block are unchanged\n    def variant_digest(self) -> str\n        # self.section.recorded(lines outside the view); PlanVariantSection.NONE_DIGEST when the file does not exist or holds no section\n    def variant_lines(self) -> List[str]\n        # the recorded head line and the part lines after it, outside the view; [] when none\n    def write_variant(self, variant: Optional[PersonalVariant]) -> None\n        # replaces the recorded section with self.section.lines(variant), or inserts it before VIEW_START when the file holds none; changes nothing else\n    def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # unchanged signature; after the workflow line, prints f\"Personal variant: {head text after PREFIX}\" then f\"  {part line without the leading '- '}\" for each part line; prints \"Personal variant: no personal variant\" when the file holds no section\n    # every other method unchanged: exists, tasks, waves, approved, push, workflow, current, digest, void, approve, write_push, render, awaiting_line, approved_line, push_awaiting_line, push_approved_line\n\nModule `hscaffold.module.ticket.plan.variant.section.section`:\nclass PlanVariantSection: PREFIX = \"**Personal variant:**\"; NONE_TEXT = \"no personal variant\"; NONE_DIGEST = \"none\"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str; personal_workflow(lines) -> Optional[str]; describe(variant) -> List[str]\n\nPersonalVariant: hscaffold.model.core.config.personal.variant.variant (parts: List[VariantPart], briefs: List[VariantBrief], pack: Optional[WorkflowPack]).",
    "done_when": "`uv run pytest tests/module/ticket/plan/document/variant --collect-only -q` collects the tests, and they fail only on the missing parameter and methods.",
    "interface": "Module `hscaffold.module.ticket.plan.document.document` (existing):\n\nclass TicketPlanFile\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None\n        # unchanged signature; also sets self.section = PlanVariantSection()\n    def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None, variant: Optional[PersonalVariant] = None) -> None\n        # new optional `variant`: the lines of self.section.lines(variant) (the none line when None) are written after the title and the workflow line, then a blank line, before VIEW_START; the view, the fingerprint and the json block are unchanged\n    def variant_digest(self) -> str\n        # self.section.recorded(lines outside the view); PlanVariantSection.NONE_DIGEST when the file does not exist or holds no section\n    def variant_lines(self) -> List[str]\n        # the recorded head line and the part lines after it, outside the view; [] when none\n    def write_variant(self, variant: Optional[PersonalVariant]) -> None\n        # replaces the recorded section with self.section.lines(variant), or inserts it before VIEW_START when the file holds none; changes nothing else\n    def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # unchanged signature; after the workflow line, prints f\"Personal variant: {head text after PREFIX}\" then f\"  {part line without the leading '- '}\" for each part line; prints \"Personal variant: no personal variant\" when the file holds no section\n    # every other method unchanged: exists, tasks, waves, approved, push, workflow, current, digest, void, approve, write_push, render, awaiting_line, approved_line, push_awaiting_line, push_approved_line\n\nModule `hscaffold.module.ticket.plan.variant.section.section`:\nclass PlanVariantSection: PREFIX = \"**Personal variant:**\"; NONE_TEXT = \"no personal variant\"; NONE_DIGEST = \"none\"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str; personal_workflow(lines) -> Optional[str]; describe(variant) -> List[str]\n\nPersonalVariant: hscaffold.model.core.config.personal.variant.variant (parts: List[VariantPart], briefs: List[VariantBrief], pack: Optional[WorkflowPack]).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: planning applies and lists the person's own variant",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/planning/variant/test_variant.py"
    ],
    "brief": "Write the tests that `hscaffold ticket plan` applies the personal variant of the verified person to their own claimed ticket: their brief addition reaches the planner, their workflow pack is recorded, and `PLAN.md` lists every part. Otherwise it writes \"no personal variant\" and plans as today (REQ-T01-14 criteria 2, 3, 4 and 8, BR-F5-11, UC-F5-12, D47).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11).\n\n- `tests/module/ticket/plan/planning/` already holds five Python files, so this file goes in the sub-folder `variant/`.\n- Reuse `project`, `adapter`, `an_answer`, `valid_tasks`, `planning` and `prompts` from `tests.module.ticket.plan.planning.helpers`. Run the coroutine with `asyncio.run`.\n- Inject `TicketPlanning(root, console, adapter, assignee, variants=PersonalVariantResolver(root, settings=..., eligibility=PersonalVariantEligibility(root, settings=..., claims=..., environment={}), home=tmp_home))`, built on a stand-in personal folder outside the project.\n- Write one `TestTicketPlanningVariant` class:\n  - with a variant that applies, the planner's prompt (read through the stand-in adapter) holds the planner brief addition, and `PLAN.md` holds the head line and the override line;\n  - with a personal workflow pack and no `--workflow`, the workflow line names that pack; with `--workflow` named, the named pack wins;\n  - with the eligibility refusing (`environment={\"CI\": \"true\"}`), `PLAN.md` says `no personal variant` and the prompt has no addition;\n  - a refused variant (a personal pack without the code review) raises `SEPersonalVariantRefused`, writes no `PLAN.md` and makes no planner call;\n  - with no personal settings at all, the plan is the same as today, the none line aside.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.planning` (existing):\n\nclass TicketPlanning(TicketFlow)\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n        # unchanged signature. For a new plan, after the claim, the page check and the existing-plan branch, and before the pack selection:\n        #   variant = self.variants.for_ticket(identifier, config)   (may raise SEPersonalVariantRefused / SEPersonalVariantUnreadable / SEPersonalVariantInsideRepository before any planner call or file write)\n        #   pack: when workflow is None and variant and variant.pack: variant.pack; else TicketPackSelection(...).select(...) as today\n        #   the planner's TicketAgent gets agent.requests.apply_briefs({brief.kind: brief.text for brief in variant.briefs}) when variant\n        #   plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None, variant)\n        # a plan that already exists is shown as today, its variant section unchanged\n\nModule `hscaffold.module.ticket.plan.variant.variant`:\nclass PersonalVariantResolver\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, method: PersonalMethod) -> Optional[Path]\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n\nModule `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\nclass PersonalVariantEligibility(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. Variables CI and HSCAFFOLD_SCHEDULED; needs a ClaimRecord of the ticket by team.me with ClaimVerification.HOST_CREDENTIAL, not released.\n\nModule `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.\n\nPersonal method folder layout: `<overrides-dir>/agents/<agent-kind>.md` (an addition to that kind's brief), `<overrides-dir>/packs/<name>.yaml` (a personal workflow pack); `method.rules` lists rule files `<ID>.yaml`.\n\nPLAN.md lines (PlanVariantSection): `**Personal variant:** no personal variant`, or `**Personal variant:** <n> part(s) (variant sha256:<hex>)` followed by `- workflow `<name>` version <v>[ sha256:<hex>]`, `- override `agents/<kind>.md` sha256:<hex>`, `- rule `<ID>` sha256:<hex>`.\n\nAgentRunRequestBuilder (hscaffold.engine.orchestrator.run.agent.request): apply_briefs(briefs: Mapping[AgentKind, str]) -> None; build appends \"Personal additions to this brief:\" and the text to the kind's prompt before the limit lines.",
    "done_when": "`uv run pytest tests/module/ticket/plan/planning/variant --collect-only -q` collects the tests, and they fail only on the missing `variants` parameter and variant modules.",
    "interface": "Module `hscaffold.module.ticket.plan.planning` (existing):\n\nclass TicketPlanning(TicketFlow)\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n        # unchanged signature. For a new plan, after the claim, the page check and the existing-plan branch, and before the pack selection:\n        #   variant = self.variants.for_ticket(identifier, config)   (may raise SEPersonalVariantRefused / SEPersonalVariantUnreadable / SEPersonalVariantInsideRepository before any planner call or file write)\n        #   pack: when workflow is None and variant and variant.pack: variant.pack; else TicketPackSelection(...).select(...) as today\n        #   the planner's TicketAgent gets agent.requests.apply_briefs({brief.kind: brief.text for brief in variant.briefs}) when variant\n        #   plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None, variant)\n        # a plan that already exists is shown as today, its variant section unchanged\n\nModule `hscaffold.module.ticket.plan.variant.variant`:\nclass PersonalVariantResolver\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, method: PersonalMethod) -> Optional[Path]\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n\nModule `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\nclass PersonalVariantEligibility(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. Variables CI and HSCAFFOLD_SCHEDULED; needs a ClaimRecord of the ticket by team.me with ClaimVerification.HOST_CREDENTIAL, not released.\n\nModule `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.\n\nPersonal method folder layout: `<overrides-dir>/agents/<agent-kind>.md` (an addition to that kind's brief), `<overrides-dir>/packs/<name>.yaml` (a personal workflow pack); `method.rules` lists rule files `<ID>.yaml`.\n\nPLAN.md lines (PlanVariantSection): `**Personal variant:** no personal variant`, or `**Personal variant:** <n> part(s) (variant sha256:<hex>)` followed by `- workflow `<name>` version <v>[ sha256:<hex>]`, `- override `agents/<kind>.md` sha256:<hex>`, `- rule `<ID>` sha256:<hex>`.\n\nAgentRunRequestBuilder (hscaffold.engine.orchestrator.run.agent.request): apply_briefs(briefs: Mapping[AgentKind, str]) -> None; build appends \"Personal additions to this brief:\" and the text to the kind's prompt before the limit lines.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests: the run's gate checks the variant by its hashes",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/approval/test_variant.py"
    ],
    "brief": "Write the tests that `PlanApprovalGate.check` passes an approved plan only when the personal variant that applies now has the digest `PLAN.md` records. A changed variant, a ticket handed over to someone with another variant, or a variant gone in CI is shown, written into `PLAN.md`, voids the approval and needs the plan approved again (REQ-T01-14 criteria 6, 7 and 8, UC-F5-12, D47).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).\n\n- Read `tests/module/ticket/plan/approval/test_gate.py` for how a project and an approved plan are built. Inject the resolver through `PlanApprovalGate(root, console, variants=...)`, using `environment={}` for eligibility. Run coroutines with `asyncio.run`.\n- Write one `TestPlanApprovalGateVariant` class:\n  - a plan written with variant V, run with V, passes and records the approval as today;\n  - a plan with no variant line and no variant now passes (as today);\n  - a plan written with V, with one override file changed afterwards, raises `SETicketPlanStale`, and then:\n    - the status line is back to awaiting;\n    - `PLAN.md` lists the new variant;\n    - `PROGRESS.md` holds the event `Approval void: the personal variant changed`;\n    - the console showed the recorded and the current lines;\n  - once approved again, it passes;\n  - a ticket handed over to `bea` (claim by another person) runs with no variant, so a plan recorded with ana's variant is stale and `PLAN.md` then says `no personal variant`;\n  - with `CI=true`, a plan recorded with a variant is stale too.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate` (existing):\n\nclass PlanApprovalGate(TicketFlow)\n    APPROVED_EVENT, DIGEST_MARK, VOID_EVENT   # unchanged\n    VARIANT_EVENT: ClassVar[str] = \"Approval void: the personal variant changed\"   # new\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def check(self, ticket_id: str) -> None\n        # unchanged signature. After the plan is found approved and current, and before the approval is recorded:\n        #   now = variants.for_ticket(identifier, config)\n        #   when plan.section.digest(now) != plan.variant_digest():\n        #     the console prints \"Recorded:\", the lines of plan.variant_lines() (or the none line), then \"Now:\", the lines of plan.section.describe(now)\n        #     plan.write_variant(now); plan.void(); progress.add_event(VARIANT_EVENT)\n        #     raises SETicketPlanStale(f\"The personal variant of {identifier} changed since its plan was approved.\", f\"Read the personal variant in {plan path}, then write {plan.approved_line()} on its first line.\")\n        #   otherwise, as today\n        # also raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository from the resolver\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; section: PlanVariantSection; void(); approve(); approved_line().\nPlanVariantSection (hscaffold.module.ticket.plan.variant.section.section): digest(variant) -> str (\"none\" for None); lines(variant); describe(variant) -> List[str].\nPersonalVariantResolver (hscaffold.module.ticket.plan.variant.variant): __init__(root, settings=None, eligibility=None, guard=None, home=None, logger=None); for_ticket(ticket_id, config) -> Optional[PersonalVariant].\nPersonalVariantEligibility (hscaffold.module.ticket.plan.variant.eligibility.eligibility): __init__(root, settings=None, claims=None, environment=None, logger=None).\nSETicketPlanStale: hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/plan/approval/test_variant.py --collect-only -q` collects the tests, and they fail only on the missing `variants` parameter and variant modules.",
    "interface": "Module `hscaffold.module.ticket.plan.approval.gate` (existing):\n\nclass PlanApprovalGate(TicketFlow)\n    APPROVED_EVENT, DIGEST_MARK, VOID_EVENT   # unchanged\n    VARIANT_EVENT: ClassVar[str] = \"Approval void: the personal variant changed\"   # new\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def check(self, ticket_id: str) -> None\n        # unchanged signature. After the plan is found approved and current, and before the approval is recorded:\n        #   now = variants.for_ticket(identifier, config)\n        #   when plan.section.digest(now) != plan.variant_digest():\n        #     the console prints \"Recorded:\", the lines of plan.variant_lines() (or the none line), then \"Now:\", the lines of plan.section.describe(now)\n        #     plan.write_variant(now); plan.void(); progress.add_event(VARIANT_EVENT)\n        #     raises SETicketPlanStale(f\"The personal variant of {identifier} changed since its plan was approved.\", f\"Read the personal variant in {plan path}, then write {plan.approved_line()} on its first line.\")\n        #   otherwise, as today\n        # also raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository from the resolver\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; section: PlanVariantSection; void(); approve(); approved_line().\nPlanVariantSection (hscaffold.module.ticket.plan.variant.section.section): digest(variant) -> str (\"none\" for None); lines(variant); describe(variant) -> List[str].\nPersonalVariantResolver (hscaffold.module.ticket.plan.variant.variant): __init__(root, settings=None, eligibility=None, guard=None, home=None, logger=None); for_ticket(ticket_id, config) -> Optional[PersonalVariant].\nPersonalVariantEligibility (hscaffold.module.ticket.plan.variant.eligibility.eligibility): __init__(root, settings=None, claims=None, environment=None, logger=None).\nSETicketPlanStale: hscaffold.module.ticket.exception.",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests: the run reads a personal workflow pack the plan records",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/pack/selection/selection/personal/test_personal.py"
    ],
    "brief": "Write the tests that `TicketPackSelection.recorded` reads, at run time, a personal workflow pack that `PLAN.md` records. The pack comes from the person's own packs folder when the shipped packs have no pack of that name. Every other plan is read as today (REQ-T01-14 criteria 2 and 6, UC-F5-12, BR-F5-12).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12).\n\n- `tests/module/ticket/pack/selection/selection/` already holds five Python files, so this file goes in the sub-folder `personal/`.\n- Read `test_recorded.py` and `helpers.py` beside it for the style.\n- Write one `TestTicketPackSelectionPersonal` class:\n  - a plan written with a variant whose workflow part is personal (it has a hash), read with `TicketPackSelection(root, personal=WorkflowPackFile(folder=<tmp packs>))`, gives that pack;\n  - a plan whose workflow is a shipped pack gives the shipped pack, even with `personal` set;\n  - a plan with no variant gives the default pack as today;\n  - a personal pack that is gone raises `SETicketPackRefused`;\n  - a personal pack that now lacks the code review raises `SETicketPackRefused`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.pack.selection.selection` (existing):\n\nclass TicketPackSelection\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, personal: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None\n        # new optional `personal`: the reader of the person's own packs; when None it is built lazily, only when needed, as WorkflowPackFile(folder=PersonalVariantResolver(root).packs_folder(PersonalSettingsFile().read().method)) when that folder is set; also stores self.root\n    def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack   # unchanged\n    def recorded(self, plan: TicketPlanFile) -> WorkflowPack\n        # unchanged signature. When plan.workflow() names a pack and plan.section.personal_workflow(plan.variant_lines()) is that name, the pack is read from `personal` (SEWorkflowPackError, or no personal folder, raise SETicketPackRefused); otherwise as today (the shipped pack, or the default one)\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); workflow() -> Optional[Tuple[str, str]]; variant_lines() -> List[str]; section: PlanVariantSection.\nPlanVariantSection.personal_workflow(lines) -> Optional[str] (hscaffold.module.ticket.plan.variant.section.section).\nPersonalVariant(parts, briefs, pack), VariantPart(kind, name, version, hash), VariantPartKind.WORKFLOW (hscaffold.model.core.config.personal.variant...).\nWorkflowPackFile(folder=None, version=None).read(name) (hscaffold.engine.orchestrator.pack.file.file). SETicketPackRefused (hscaffold.module.ticket.pack.exception).",
    "done_when": "`uv run pytest tests/module/ticket/pack/selection/selection/personal --collect-only -q` collects the tests, and they fail only on the missing `personal` parameter.",
    "interface": "Module `hscaffold.module.ticket.pack.selection.selection` (existing):\n\nclass TicketPackSelection\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, personal: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None\n        # new optional `personal`: the reader of the person's own packs; when None it is built lazily, only when needed, as WorkflowPackFile(folder=PersonalVariantResolver(root).packs_folder(PersonalSettingsFile().read().method)) when that folder is set; also stores self.root\n    def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack   # unchanged\n    def recorded(self, plan: TicketPlanFile) -> WorkflowPack\n        # unchanged signature. When plan.workflow() names a pack and plan.section.personal_workflow(plan.variant_lines()) is that name, the pack is read from `personal` (SEWorkflowPackError, or no personal folder, raise SETicketPackRefused); otherwise as today (the shipped pack, or the default one)\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); workflow() -> Optional[Tuple[str, str]]; variant_lines() -> List[str]; section: PlanVariantSection.\nPlanVariantSection.personal_workflow(lines) -> Optional[str] (hscaffold.module.ticket.plan.variant.section.section).\nPersonalVariant(parts, briefs, pack), VariantPart(kind, name, version, hash), VariantPartKind.WORKFLOW (hscaffold.model.core.config.personal.variant...).\nWorkflowPackFile(folder=None, version=None).read(name) (hscaffold.engine.orchestrator.pack.file.file). SETicketPackRefused (hscaffold.module.ticket.pack.exception).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests: two stand-in people on one sample project",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/variant/scenario/test_people.py",
      "tests/module/ticket/plan/variant/scenario/helpers.py"
    ],
    "brief": "Write the acceptance test of REQ-T01-14 (criterion 9 of TICKET.md). Two stand-in people, `ana` and `bea`, work on one sample project, each with a variant of the planner's brief in their own home folder. Each variant applies only to its owner's claimed ticket and is listed in its `PLAN.md`. A variant that removes the code review is refused. A run in CI has none. A changed variant asks for the plan's approval again. The ticket's files hold no file of the variant, and the project's shared files are unchanged.\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06), docs/specs/05-non-functional/platforms.md (all three systems).\n\n- In `helpers.py`, build:\n  - two homes outside the project, each with `settings.yaml` (`team.me` and `method.overrides-dir`) and `agents/planner.md`;\n  - a project with a team of the two people;\n  - claims recorded with `ClaimVerification.HOST_CREDENTIAL`: T0.01 for ana, T0.02 for bea.\n- Reuse `project`, `adapter`, `an_answer` and `valid_tasks` from `tests.module.ticket.plan.planning.helpers` where they fit, with an explicit `environment={}` in each `PersonalVariantEligibility`.\n- Write one `TestPersonalVariantPeople` class:\n  - ana planning T0.01 lists her override, and bea planning T0.02 lists hers, with different digests;\n  - ana planning bea's T0.02 gets `no personal variant` in its PLAN.md: stand in the assignee check with the planning helpers' assignee stand-in, or assert on `PersonalVariantResolver.for_ticket` directly;\n  - ana's variant with a personal workflow pack without the `stop-for-person` code review is refused, naming the pack;\n  - with `CI=true`, the plan says `no personal variant`;\n  - after ana changes her override, `PlanApprovalGate.check` on the approved T0.01 raises `SETicketPlanStale`;\n  - the files below the project root, other than `docs/tickets/` and the claims file, are byte for byte what they were before planning;\n  - no file of the project holds the text of an override, a home path or a person's home folder name.\n- Use `pathlib` everywhere, so that the test runs on Windows, macOS and Linux.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.planning`:\nclass TicketPlanning(TicketFlow): __init__(root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None); async plan(ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode. A new plan resolves variants.for_ticket(identifier, config) before the pack selection; with a variant, its pack (when no workflow is named) and its briefs (through agent.requests.apply_briefs) apply, and plan.write(..., variant) lists it.\n\nModule `hscaffold.module.ticket.plan.approval.gate`:\nclass PlanApprovalGate(TicketFlow): __init__(root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None); async check(ticket_id: str) -> None; VARIANT_EVENT = \"Approval void: the personal variant changed\"; a variant whose digest differs from PLAN.md is shown, written into PLAN.md, voids the approval and raises SETicketPlanStale (hscaffold.module.ticket.exception).\n\nModule `hscaffold.module.ticket.plan.variant.variant`:\nclass PersonalVariantResolver: __init__(root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None); folder(method) -> Optional[Path]; packs_folder(method) -> Optional[Path]; taken_rule_ids(config) -> List[str]; read(config, method) -> Optional[PersonalVariant]; for_ticket(ticket_id, config) -> Optional[PersonalVariant].\n\nModule `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\nclass PersonalVariantEligibility: __init__(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. No variant when CI or HSCAFFOLD_SCHEDULED is set (not \"\", \"0\", \"false\", \"no\"), no live claim of the ticket, a claim not ClaimVerification.HOST_CREDENTIAL, no team.me, or a claim by another person.\n\nModule `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.\n\nModule `hscaffold.module.ticket.plan.variant.section.section`: class PlanVariantSection: PREFIX = \"**Personal variant:**\"; NONE_TEXT = \"no personal variant\"; NONE_DIGEST = \"none\"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str.\n\nModule `hscaffold.module.ticket.plan.document.document`: TicketPlanFile.variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; approve().\n\nPersonal settings (`<home>/.config/hscaffold/settings.yaml` on Linux, PersonalSettingsFile(home=..., platform=...)): `team: {me: <id>}`, `method: {workflow: <name>, overrides-dir: <absolute or ~ path>, rules: [<absolute or ~ path to ID.yaml>]}`. Folder layout: `<overrides-dir>/agents/<agent-kind>.md`, `<overrides-dir>/packs/<name>.yaml`.\nClaims: ClaimFile(root) (hscaffold.module.board.claim.file.file), ClaimRecord (hscaffold.model.module.board.claim.record.record), ClaimVerification (hscaffold.model.module.board.claim.enums).",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/scenario --collect-only -q` collects the tests, and they fail only because the variant modules are missing.",
    "interface": "Module `hscaffold.module.ticket.plan.planning`:\nclass TicketPlanning(TicketFlow): __init__(root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None); async plan(ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode. A new plan resolves variants.for_ticket(identifier, config) before the pack selection; with a variant, its pack (when no workflow is named) and its briefs (through agent.requests.apply_briefs) apply, and plan.write(..., variant) lists it.\n\nModule `hscaffold.module.ticket.plan.approval.gate`:\nclass PlanApprovalGate(TicketFlow): __init__(root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None); async check(ticket_id: str) -> None; VARIANT_EVENT = \"Approval void: the personal variant changed\"; a variant whose digest differs from PLAN.md is shown, written into PLAN.md, voids the approval and raises SETicketPlanStale (hscaffold.module.ticket.exception).\n\nModule `hscaffold.module.ticket.plan.variant.variant`:\nclass PersonalVariantResolver: __init__(root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None); folder(method) -> Optional[Path]; packs_folder(method) -> Optional[Path]; taken_rule_ids(config) -> List[str]; read(config, method) -> Optional[PersonalVariant]; for_ticket(ticket_id, config) -> Optional[PersonalVariant].\n\nModule `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\nclass PersonalVariantEligibility: __init__(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. No variant when CI or HSCAFFOLD_SCHEDULED is set (not \"\", \"0\", \"false\", \"no\"), no live claim of the ticket, a claim not ClaimVerification.HOST_CREDENTIAL, no team.me, or a claim by another person.\n\nModule `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.\n\nModule `hscaffold.module.ticket.plan.variant.section.section`: class PlanVariantSection: PREFIX = \"**Personal variant:**\"; NONE_TEXT = \"no personal variant\"; NONE_DIGEST = \"none\"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str.\n\nModule `hscaffold.module.ticket.plan.document.document`: TicketPlanFile.variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; approve().\n\nPersonal settings (`<home>/.config/hscaffold/settings.yaml` on Linux, PersonalSettingsFile(home=..., platform=...)): `team: {me: <id>}`, `method: {workflow: <name>, overrides-dir: <absolute or ~ path>, rules: [<absolute or ~ path to ID.yaml>]}`. Folder layout: `<overrides-dir>/agents/<agent-kind>.md`, `<overrides-dir>/packs/<name>.yaml`.\nClaims: ClaimFile(root) (hscaffold.module.board.claim.file.file), ClaimRecord (hscaffold.model.module.board.claim.record.record), ClaimVerification (hscaffold.model.module.board.claim.enums).",
    "changes": [],
    "wave": 1
  },
  {
    "id": "K14",
    "title": "The method keys of the personal settings",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/core/config/personal/method/__init__.py",
      "src/hscaffold/model/core/config/personal/method/method.py",
      "src/hscaffold/model/core/config/personal/method/exception/__init__.py",
      "src/hscaffold/model/core/config/personal/method/exception/personal_method_exceptions.py",
      "src/hscaffold/model/core/config/personal/settings.py",
      "src/hscaffold/model/core/config/personal/exception/personal_settings_exceptions.py",
      "src/hscaffold/model/core/config/personal/exception/__init__.py"
    ],
    "brief": "Add the `method` section to the personal settings: the keys `workflow`, `overrides-dir` and `rules`, every other key refused as today (REQ-T01-14 criterion 1, E-F9-05, BR-F9-06, D38 kebab-case keys).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md (E-F9-05), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06).\n\n- Write `PersonalMethod` on `HarnessSection`, as `PersonalTeam` in `src/hscaffold/model/core/config/personal/team/team.py` is written: a `Field(description=...)` and a `mode=\"before\"` validator for each field, each raising its own exception, and no `@classmethod`.\n- Add `method` to `PersonalSettings` with `validate_method`, and `SEPersonalSettingsInvalidMethod` to the grouped exceptions file and its sorted `__all__`.\n- Messages follow the `exception-and-log-messages` skill: `Invalid <field>: ...` then `Must ...`. The model never logs.\n- Keep the docstrings complete (Attributes, Args, Returns, Raises), in British English.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.method.method`:\n\nclass PersonalMethod(HarnessSection)  # base: hscaffold.model.core.config.harness_section.HarnessSection (extra forbid, frozen, kebab-case aliases, refuses credentials and unknown keys with SEHarnessConfigUnknownKey / SEHarnessConfigCredential)\n    SECTION: ClassVar[str] = \"method\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9][a-z0-9-]*$\"\n    RULE_SUFFIX: ClassVar[str] = \".yaml\"\n    HOME_MARK: ClassVar[str] = \"~\"\n    workflow: Optional[str] = None          # key `workflow`: the name of an installed pack or of a personal pack\n    overrides_dir: Optional[str] = None     # key `overrides-dir`: a folder outside the repository, absolute or starting with `~`\n    rules: List[str] = []                   # key `rules`: rule files, each absolute or starting with `~`, ending `.yaml`, each once\n    validate_workflow (mode=\"before\"): None stays None; a str is stripped and must match NAME_PATTERN, else raises SEPersonalMethodInvalidWorkflow\n    validate_overrides_dir (mode=\"before\"): None stays None; a non-empty stripped str that starts with HOME_MARK, or is absolute as a PurePosixPath or a PureWindowsPath, else raises SEPersonalMethodInvalidOverridesDir\n    validate_rules (mode=\"before\"): None becomes []; a list of str, each stripped, non-empty, starting with HOME_MARK or absolute (POSIX or Windows), ending RULE_SUFFIX, no duplicate, else raises SEPersonalMethodInvalidRules\n    @property empty(self) -> bool   # True when workflow is None, overrides_dir is None and rules is empty\n\nModule `hscaffold.model.core.config.personal.method.exception` re-exports, from `personal_method_exceptions.py`:\n    class SEInvalidPersonalMethodException(SEInvalidHarnessConfigException)  # from hscaffold.model.core.config.harness.config.exception\n    class SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException)\n\nModule `hscaffold.model.core.config.personal.settings` (existing):\n\nclass PersonalSettings(HarnessSection)\n    SECTION: ClassVar[str] = \"\"\n    team: PersonalTeam = PersonalTeam()       # unchanged\n    method: PersonalMethod = PersonalMethod() # new, key `method`\n    validate_method (mode=\"before\"): None becomes {}; a dict or a PersonalMethod passes; anything else raises SEPersonalSettingsInvalidMethod\n\nModule `hscaffold.model.core.config.personal.exception` re-exports, sorted, from `personal_settings_exceptions.py`:\n    SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException)  # unchanged\n    SEPersonalSettingsInvalidMethod(SEInvalidPersonalSettingsException)  # new\n    SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException)    # unchanged",
    "done_when": "`uv run pytest tests/model/core/config/personal -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/core/config/personal` reports no error.",
    "interface": "Module `hscaffold.model.core.config.personal.method.method`:\n\nclass PersonalMethod(HarnessSection)  # base: hscaffold.model.core.config.harness_section.HarnessSection (extra forbid, frozen, kebab-case aliases, refuses credentials and unknown keys with SEHarnessConfigUnknownKey / SEHarnessConfigCredential)\n    SECTION: ClassVar[str] = \"method\"\n    NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9][a-z0-9-]*$\"\n    RULE_SUFFIX: ClassVar[str] = \".yaml\"\n    HOME_MARK: ClassVar[str] = \"~\"\n    workflow: Optional[str] = None          # key `workflow`: the name of an installed pack or of a personal pack\n    overrides_dir: Optional[str] = None     # key `overrides-dir`: a folder outside the repository, absolute or starting with `~`\n    rules: List[str] = []                   # key `rules`: rule files, each absolute or starting with `~`, ending `.yaml`, each once\n    validate_workflow (mode=\"before\"): None stays None; a str is stripped and must match NAME_PATTERN, else raises SEPersonalMethodInvalidWorkflow\n    validate_overrides_dir (mode=\"before\"): None stays None; a non-empty stripped str that starts with HOME_MARK, or is absolute as a PurePosixPath or a PureWindowsPath, else raises SEPersonalMethodInvalidOverridesDir\n    validate_rules (mode=\"before\"): None becomes []; a list of str, each stripped, non-empty, starting with HOME_MARK or absolute (POSIX or Windows), ending RULE_SUFFIX, no duplicate, else raises SEPersonalMethodInvalidRules\n    @property empty(self) -> bool   # True when workflow is None, overrides_dir is None and rules is empty\n\nModule `hscaffold.model.core.config.personal.method.exception` re-exports, from `personal_method_exceptions.py`:\n    class SEInvalidPersonalMethodException(SEInvalidHarnessConfigException)  # from hscaffold.model.core.config.harness.config.exception\n    class SEPersonalMethodInvalidOverridesDir(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidRules(SEInvalidPersonalMethodException)\n    class SEPersonalMethodInvalidWorkflow(SEInvalidPersonalMethodException)\n\nModule `hscaffold.model.core.config.personal.settings` (existing):\n\nclass PersonalSettings(HarnessSection)\n    SECTION: ClassVar[str] = \"\"\n    team: PersonalTeam = PersonalTeam()       # unchanged\n    method: PersonalMethod = PersonalMethod() # new, key `method`\n    validate_method (mode=\"before\"): None becomes {}; a dict or a PersonalMethod passes; anything else raises SEPersonalSettingsInvalidMethod\n\nModule `hscaffold.model.core.config.personal.exception` re-exports, sorted, from `personal_settings_exceptions.py`:\n    SEInvalidPersonalSettingsException(SEInvalidHarnessConfigException)  # unchanged\n    SEPersonalSettingsInvalidMethod(SEInvalidPersonalSettingsException)  # new\n    SEPersonalSettingsInvalidTeam(SEInvalidPersonalSettingsException)    # unchanged",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K15",
    "title": "The models of a resolved personal variant",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/model/core/config/personal/variant/__init__.py",
      "src/hscaffold/model/core/config/personal/variant/variant.py",
      "src/hscaffold/model/core/config/personal/variant/enums.py",
      "src/hscaffold/model/core/config/personal/variant/exception/__init__.py",
      "src/hscaffold/model/core/config/personal/variant/exception/personal_variant_exceptions.py",
      "src/hscaffold/model/core/config/personal/variant/part/__init__.py",
      "src/hscaffold/model/core/config/personal/variant/part/part.py",
      "src/hscaffold/model/core/config/personal/variant/part/exception/__init__.py",
      "src/hscaffold/model/core/config/personal/variant/part/exception/variant_part_exceptions.py",
      "src/hscaffold/model/core/config/personal/variant/brief/__init__.py",
      "src/hscaffold/model/core/config/personal/variant/brief/brief.py",
      "src/hscaffold/model/core/config/personal/variant/brief/exception/__init__.py",
      "src/hscaffold/model/core/config/personal/variant/brief/exception/variant_brief_exceptions.py"
    ],
    "brief": "Write the Pydantic models of a resolved personal variant:\n- its parts, which `PLAN.md` lists: the pack and its version, each override's path and hash, each rule's ID and hash;\n- its brief additions per agent kind;\n- its workflow pack.\n\nSee REQ-T01-14 criteria 2 and 6, UC-F5-12 and REQ-T06-27.\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/03-technical/t06-orchestrator/requirements/req-t06-27-each-step-records-what-shaped-its-agent.md (REQ-T06-27), docs/specs/05-non-functional/privacy.md (no absolute path in a generated file).\n\n- Follow AGENT.md, Pydantic models:\n  - each field has a `Field(description=...)` and a `mode=\"before\"` validator raising its own exception;\n  - `bool` is refused where a number or a string is expected;\n  - strings are stripped;\n  - `extra=\"forbid\"`, `frozen=True`;\n  - no dictionary field (REQ-T01-15);\n  - no logging;\n  - imports only from `hscaffold.model` and `hscaffold.core.exception`.\n- The enum gets `@unique` and its members under `Attributes:`.\n- Each exceptions file opens with its base class, then the others sorted by name, and is re-exported by the `exception/__init__.py` in a sorted `__all__`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.model.core.config.personal.variant.enums`:\n@unique class VariantPartKind(StrEnum): OVERRIDE = \"override\"; RULE = \"rule\"; WORKFLOW = \"workflow\"\n\nModule `hscaffold.model.core.config.personal.variant.part.part`:\nclass VariantPart(BaseModel)  # model_config: extra=\"forbid\", frozen=True, validate_default=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    UNSAFE_NAME: ClassVar[re.Pattern[str]] = re.compile(r\"^/|^~|^[A-Za-z]:|\\\\|(^|/)\\.\\.(/|$)\")\n    kind: VariantPartKind\n    name: str                       # the pack name, the override path relative to the overrides folder with `/`, or the rule ID; stripped, non-empty, never matching UNSAFE_NAME\n    version: Optional[str] = None   # the pack version, workflow parts only\n    hash: Optional[str] = None      # `sha256:<hex>` of the file; None only for an installed workflow pack\n    validators: validate_kind -> SEVariantPartInvalidKind; validate_name -> SEVariantPartInvalidName; validate_version (None, or stripped non-empty str) -> SEVariantPartInvalidVersion; validate_hash (None, or matches HASH_PATTERN) -> SEVariantPartInvalidHash\n    model_validator(mode=\"after\"): a WORKFLOW part without version raises SEVariantPartMissingVersion; an OVERRIDE or RULE part without hash raises SEVariantPartMissingHash; an OVERRIDE or RULE part with a version raises SEVariantPartInvalidVersion\nModule `hscaffold.model.core.config.personal.variant.part.exception` re-exports, from `variant_part_exceptions.py`: SEInvalidVariantPartException(SEInvalidModelException) [from hscaffold.core.exception], SEVariantPartInvalidHash, SEVariantPartInvalidKind, SEVariantPartInvalidName, SEVariantPartInvalidVersion, SEVariantPartMissingHash, SEVariantPartMissingVersion (each subclassing SEInvalidVariantPartException)\n\nModule `hscaffold.model.core.config.personal.variant.brief.brief`:\nclass VariantBrief(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    kind: AgentKind   # hscaffold.model.extension.adapter.ai.run.enums.AgentKind; validate_kind -> SEVariantBriefInvalidKind\n    text: str         # the personal addition to the kind's brief; stripped, non-empty; validate_text -> SEVariantBriefInvalidText\nModule `hscaffold.model.core.config.personal.variant.brief.exception` re-exports, from `variant_brief_exceptions.py`: SEInvalidVariantBriefException(SEInvalidModelException), SEVariantBriefInvalidKind, SEVariantBriefInvalidText\n\nModule `hscaffold.model.core.config.personal.variant.variant`:\nclass PersonalVariant(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    parts: List[VariantPart] = []         # validate_parts: None -> []; list of VariantPart or mappings, else SEPersonalVariantInvalidParts\n    briefs: List[VariantBrief] = []       # validate_briefs: None -> []; each AgentKind at most once, else SEPersonalVariantInvalidBriefs\n    pack: Optional[WorkflowPack] = None   # hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack; validate_pack: None, a WorkflowPack or a mapping, else SEPersonalVariantInvalidPack\n    model_validator(mode=\"after\"): more than one WORKFLOW part raises SEPersonalVariantInvalidParts; a pack without a WORKFLOW part whose name and version are pack.name and pack.version raises SEPersonalVariantInvalidPack\n    @property empty(self) -> bool   # True when parts is empty\nModule `hscaffold.model.core.config.personal.variant.exception` re-exports, from `personal_variant_exceptions.py`: SEInvalidPersonalVariantException(SEInvalidModelException), SEPersonalVariantInvalidBriefs, SEPersonalVariantInvalidPack, SEPersonalVariantInvalidParts",
    "done_when": "`uv run pytest tests/model/core/config/personal/variant -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/model/core/config/personal` reports no error.",
    "interface": "Module `hscaffold.model.core.config.personal.variant.enums`:\n@unique class VariantPartKind(StrEnum): OVERRIDE = \"override\"; RULE = \"rule\"; WORKFLOW = \"workflow\"\n\nModule `hscaffold.model.core.config.personal.variant.part.part`:\nclass VariantPart(BaseModel)  # model_config: extra=\"forbid\", frozen=True, validate_default=True\n    HASH_PATTERN: ClassVar[str] = r\"^sha256:[0-9a-f]{64}$\"\n    UNSAFE_NAME: ClassVar[re.Pattern[str]] = re.compile(r\"^/|^~|^[A-Za-z]:|\\\\|(^|/)\\.\\.(/|$)\")\n    kind: VariantPartKind\n    name: str                       # the pack name, the override path relative to the overrides folder with `/`, or the rule ID; stripped, non-empty, never matching UNSAFE_NAME\n    version: Optional[str] = None   # the pack version, workflow parts only\n    hash: Optional[str] = None      # `sha256:<hex>` of the file; None only for an installed workflow pack\n    validators: validate_kind -> SEVariantPartInvalidKind; validate_name -> SEVariantPartInvalidName; validate_version (None, or stripped non-empty str) -> SEVariantPartInvalidVersion; validate_hash (None, or matches HASH_PATTERN) -> SEVariantPartInvalidHash\n    model_validator(mode=\"after\"): a WORKFLOW part without version raises SEVariantPartMissingVersion; an OVERRIDE or RULE part without hash raises SEVariantPartMissingHash; an OVERRIDE or RULE part with a version raises SEVariantPartInvalidVersion\nModule `hscaffold.model.core.config.personal.variant.part.exception` re-exports, from `variant_part_exceptions.py`: SEInvalidVariantPartException(SEInvalidModelException) [from hscaffold.core.exception], SEVariantPartInvalidHash, SEVariantPartInvalidKind, SEVariantPartInvalidName, SEVariantPartInvalidVersion, SEVariantPartMissingHash, SEVariantPartMissingVersion (each subclassing SEInvalidVariantPartException)\n\nModule `hscaffold.model.core.config.personal.variant.brief.brief`:\nclass VariantBrief(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    kind: AgentKind   # hscaffold.model.extension.adapter.ai.run.enums.AgentKind; validate_kind -> SEVariantBriefInvalidKind\n    text: str         # the personal addition to the kind's brief; stripped, non-empty; validate_text -> SEVariantBriefInvalidText\nModule `hscaffold.model.core.config.personal.variant.brief.exception` re-exports, from `variant_brief_exceptions.py`: SEInvalidVariantBriefException(SEInvalidModelException), SEVariantBriefInvalidKind, SEVariantBriefInvalidText\n\nModule `hscaffold.model.core.config.personal.variant.variant`:\nclass PersonalVariant(BaseModel)  # extra=\"forbid\", frozen=True, validate_default=True\n    parts: List[VariantPart] = []         # validate_parts: None -> []; list of VariantPart or mappings, else SEPersonalVariantInvalidParts\n    briefs: List[VariantBrief] = []       # validate_briefs: None -> []; each AgentKind at most once, else SEPersonalVariantInvalidBriefs\n    pack: Optional[WorkflowPack] = None   # hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack; validate_pack: None, a WorkflowPack or a mapping, else SEPersonalVariantInvalidPack\n    model_validator(mode=\"after\"): more than one WORKFLOW part raises SEPersonalVariantInvalidParts; a pack without a WORKFLOW part whose name and version are pack.name and pack.version raises SEPersonalVariantInvalidPack\n    @property empty(self) -> bool   # True when parts is empty\nModule `hscaffold.model.core.config.personal.variant.exception` re-exports, from `personal_variant_exceptions.py`: SEInvalidPersonalVariantException(SEInvalidModelException), SEPersonalVariantInvalidBriefs, SEPersonalVariantInvalidPack, SEPersonalVariantInvalidParts",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K16",
    "title": "Personal brief additions in the agent run request",
    "agent": "implementer",
    "depends_on": [
      "K03"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/run/agent/request.py"
    ],
    "brief": "Let `AgentRunRequestBuilder` add a person's own addition to an agent kind's brief. The text is appended after the prompt and before the limit lines. Without an addition, every request is exactly as today (REQ-T01-14 criteria 2 and 8, D47, D61).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47), docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md (D61).\n\n- The constructor's signature does not change, so `TicketRequestBuilder` and every other caller stay as they are.\n- **Never log the text of a brief**: log only the kind and the count.\n- New methods go under \"Publicly Exposed Methods\", sync, with full docstrings. Add `PERSONAL_BRIEF_HEADING` and `briefs` to the class's `Attributes:`.\n\nInterface (the tests and the code meet on it): Module `hscaffold.engine.orchestrator.run.agent.request` (existing):\n\nclass AgentRunRequestBuilder\n    SECTION, READ_ONLY_TOOLS, EDITING_TOOLS, TURN_LIMIT_LINE, TIME_LIMIT_LINE  # unchanged\n    PERSONAL_BRIEF_HEADING: ClassVar[str] = \"Personal additions to this brief:\"   # new\n    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None   # unchanged signature; also sets self.briefs: Dict[AgentKind, str] = {}\n    def kind_catalog(self) -> AgentKindCatalog                    # unchanged\n    def tier_for(self, kind: AgentKind) -> AgentTier              # unchanged\n    def tools_for(self, kind: AgentKind) -> List[AgentTool]       # unchanged\n    def timeout_for(self, kind: AgentKind) -> int                 # unchanged\n    def read_only_kinds(self) -> List[AgentKind]                  # unchanged\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str   # unchanged\n    def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]   # unchanged\n    def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None   # new: replaces self.briefs with the given texts, stripped, blank ones dropped\n    def brief_for(self, kind: AgentKind) -> Optional[str]             # new: the kind's personal addition, or None\n    def personal(self, prompt: str, kind: AgentKind) -> str           # new: the prompt unchanged when the kind has no addition, else prompt.rstrip() + \"\\n\\n\" + PERSONAL_BRIEF_HEADING + \"\\n\\n\" + addition\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n        # unchanged signature; for a non-blank prompt the request prompt is instruction(personal(prompt, kind), max_turns, timeout_s), so the addition comes before the limit lines; a blank prompt is passed unchanged\n\nAgentKind, AgentTier, AgentTool: hscaffold.model.extension.adapter.ai.run.enums. AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request.",
    "done_when": "`uv run pytest tests/engine/orchestrator/run/agent -n 2` and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/engine/orchestrator/run/agent` reports no error.",
    "interface": "Module `hscaffold.engine.orchestrator.run.agent.request` (existing):\n\nclass AgentRunRequestBuilder\n    SECTION, READ_ONLY_TOOLS, EDITING_TOOLS, TURN_LIMIT_LINE, TIME_LIMIT_LINE  # unchanged\n    PERSONAL_BRIEF_HEADING: ClassVar[str] = \"Personal additions to this brief:\"   # new\n    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None   # unchanged signature; also sets self.briefs: Dict[AgentKind, str] = {}\n    def kind_catalog(self) -> AgentKindCatalog                    # unchanged\n    def tier_for(self, kind: AgentKind) -> AgentTier              # unchanged\n    def tools_for(self, kind: AgentKind) -> List[AgentTool]       # unchanged\n    def timeout_for(self, kind: AgentKind) -> int                 # unchanged\n    def read_only_kinds(self) -> List[AgentKind]                  # unchanged\n    def instruction(self, prompt: str, max_turns: Optional[int], timeout_s: Optional[int] = None) -> str   # unchanged\n    def turn_limit(self, adapter: AiToolAdapter, tier: AgentTier) -> Optional[int]   # unchanged\n    def apply_briefs(self, briefs: Mapping[AgentKind, str]) -> None   # new: replaces self.briefs with the given texts, stripped, blank ones dropped\n    def brief_for(self, kind: AgentKind) -> Optional[str]             # new: the kind's personal addition, or None\n    def personal(self, prompt: str, kind: AgentKind) -> str           # new: the prompt unchanged when the kind has no addition, else prompt.rstrip() + \"\\n\\n\" + PERSONAL_BRIEF_HEADING + \"\\n\\n\" + addition\n    def build(self, task_id: str, kind: AgentKind, prompt: str, worktree: str, timeout_s: int, max_turns: Optional[int] = None) -> AgentRequest\n        # unchanged signature; for a non-blank prompt the request prompt is instruction(personal(prompt, kind), max_turns, timeout_s), so the addition comes before the limit lines; a blank prompt is passed unchanged\n\nAgentKind, AgentTier, AgentTool: hscaffold.model.extension.adapter.ai.run.enums. AgentRequest: hscaffold.model.extension.adapter.ai.run.request.request.",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K18",
    "title": "When a personal variant applies, and the variant package",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/variant/__init__.py",
      "src/hscaffold/module/ticket/plan/variant/eligibility/__init__.py",
      "src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py"
    ],
    "brief": "Create the package `hscaffold.module.ticket.plan.variant` and its `PersonalVariantEligibility`. It says whether a person's variant may apply to a ticket: only one claimed from the verified account of the person at the machine, never in CI, in a scheduled run or on behalf of another person, and no variant when in doubt (REQ-T01-14 criteria 2, 3 and 7, BR-F5-11, D44, BR-F3-11).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md (D44), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11).\n\n- **The checks run in the order of the interface.** CI and a scheduled run are refused before any file is read.\n- Log each decision at `DEBUG` and the outcome at `INFO`, with the ticket ID only: never a path of the home folder or a person's account.\n- The logger is the last constructor argument and is stored by the class itself.\n- Write `__init__.py` files as the other packages of `src/` do.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\n\nclass PersonalVariantEligibility\n    CI_VARIABLE: ClassVar[str] = \"CI\"\n    SCHEDULED_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n    OFF_VALUES: ClassVar[Tuple[str, ...]] = (\"\", \"0\", \"false\", \"no\")   # compared case-folded and stripped\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(); claims to ClaimFile(root); environment to os.environ\n    def reason(self, ticket_id: str) -> Optional[str]\n        # None when the variant applies, else one sentence why not, the checks in this order:\n        # 1. CI_VARIABLE set to a value not in OFF_VALUES -> a run in CI\n        # 2. SCHEDULED_VARIABLE set to a value not in OFF_VALUES -> a scheduled run\n        # 3. claims.read().of(ticket_id) is None -> no claim of the ticket\n        # 4. the record has a release_reason -> the claim was released\n        # 5. record.verified != ClaimVerification.HOST_CREDENTIAL -> not claimed from a verified account\n        # 6. settings.read().team.me is None -> nobody is recorded at this machine\n        # 7. record.person != team.me -> claimed by another person\n        # raises SEPersonalSettingsUnreadable / SEPersonalSettingsInvalid only from step 6, as PersonalSettingsFile.read does\n    def applies(self, ticket_id: str) -> bool   # reason(ticket_id) is None\n\nUsed names:\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings (read() -> PersonalSettings with .team.me)\n- ClaimFile: hscaffold.module.board.claim.file.file (ClaimFile(root).read().of(ticket_id) -> Optional[ClaimRecord]; .read().with_claim(record); .write(claims))\n- ClaimRecord: hscaffold.model.module.board.claim.record.record (ticket, person, verified, claimed_at, last_activity_at, handed_over_from, release_reason)\n- ClaimVerification: hscaffold.model.module.board.claim.enums (HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\")",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/eligibility -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\n\nclass PersonalVariantEligibility\n    CI_VARIABLE: ClassVar[str] = \"CI\"\n    SCHEDULED_VARIABLE: ClassVar[str] = \"HSCAFFOLD_SCHEDULED\"\n    OFF_VALUES: ClassVar[Tuple[str, ...]] = (\"\", \"0\", \"false\", \"no\")   # compared case-folded and stripped\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(); claims to ClaimFile(root); environment to os.environ\n    def reason(self, ticket_id: str) -> Optional[str]\n        # None when the variant applies, else one sentence why not, the checks in this order:\n        # 1. CI_VARIABLE set to a value not in OFF_VALUES -> a run in CI\n        # 2. SCHEDULED_VARIABLE set to a value not in OFF_VALUES -> a scheduled run\n        # 3. claims.read().of(ticket_id) is None -> no claim of the ticket\n        # 4. the record has a release_reason -> the claim was released\n        # 5. record.verified != ClaimVerification.HOST_CREDENTIAL -> not claimed from a verified account\n        # 6. settings.read().team.me is None -> nobody is recorded at this machine\n        # 7. record.person != team.me -> claimed by another person\n        # raises SEPersonalSettingsUnreadable / SEPersonalSettingsInvalid only from step 6, as PersonalSettingsFile.read does\n    def applies(self, ticket_id: str) -> bool   # reason(ticket_id) is None\n\nUsed names:\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings (read() -> PersonalSettings with .team.me)\n- ClaimFile: hscaffold.module.board.claim.file.file (ClaimFile(root).read().of(ticket_id) -> Optional[ClaimRecord]; .read().with_claim(record); .write(claims))\n- ClaimRecord: hscaffold.model.module.board.claim.record.record (ticket, person, verified, claimed_at, last_activity_at, handed_over_from, release_reason)\n- ClaimVerification: hscaffold.model.module.board.claim.enums (HOST_CREDENTIAL = \"host-credential\", STATED = \"stated\")",
    "changes": [],
    "wave": 2
  },
  {
    "id": "K17",
    "title": "Recording the person at the machine keeps the method section",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K14"
    ],
    "files": [
      "src/hscaffold/core/config/people/settings/settings.py"
    ],
    "brief": "Make `PersonalSettingsFile.record_me` keep every section of the personal settings other than `team.me`, so that `hscaffold whoami --set` never drops a person's `method` keys (REQ-T01-14 criterion 1, BR-F9-06).\n\nThis file is outside the roadmap row's paths; TICKET.md allows it once listed.\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md (BR-F9-06).\n\n- Replace `PersonalSettings(team=PersonalTeam(me=person_id))` with `current.model_copy(update={\"team\": PersonalTeam(me=person_id)})`. Keep the refusal of a bad id: build the `PersonalTeam` inside the `try`.\n- Update the class `Notes:` to say that the other sections are kept.\n- **Log no value of the file.**\n\nInterface (the tests and the code meet on it): Module `hscaffold.core.config.people.settings.settings` (existing):\n\nclass PersonalSettingsFile\n    def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   # unchanged\n    def path(self) -> Path                       # unchanged: <home>/.config/hscaffold/settings.yaml on linux\n    def read(self) -> PersonalSettings           # unchanged; now also reads the `method` section; raises SEPersonalSettingsUnreadable, SEPersonalSettingsInvalid (hscaffold.core.config.people.settings.exception)\n    def record_me(self, person_id: str) -> bool  # unchanged signature; writes current.model_copy(update={\"team\": PersonalTeam(me=person_id)}), so every other section, `method` included, is kept; False when the file already held the id\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection): team: PersonalTeam = PersonalTeam(); method: PersonalMethod = PersonalMethod()\n\nModule `hscaffold.model.core.config.personal.method.method`:\nclass PersonalMethod(HarnessSection): SECTION = \"method\"; workflow: Optional[str] = None; overrides_dir: Optional[str] = None (key `overrides-dir`); rules: List[str] = []; @property empty -> bool",
    "done_when": "`uv run pytest tests/core/config/people/settings -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.core.config.people.settings.settings` (existing):\n\nclass PersonalSettingsFile\n    def __init__(self, home: Optional[Path] = None, environment: Optional[Mapping[str, str]] = None, platform: Optional[str] = None, logger: Optional[Logger] = None) -> None   # unchanged\n    def path(self) -> Path                       # unchanged: <home>/.config/hscaffold/settings.yaml on linux\n    def read(self) -> PersonalSettings           # unchanged; now also reads the `method` section; raises SEPersonalSettingsUnreadable, SEPersonalSettingsInvalid (hscaffold.core.config.people.settings.exception)\n    def record_me(self, person_id: str) -> bool  # unchanged signature; writes current.model_copy(update={\"team\": PersonalTeam(me=person_id)}), so every other section, `method` included, is kept; False when the file already held the id\n\nModule `hscaffold.model.core.config.personal.settings`:\nclass PersonalSettings(HarnessSection): team: PersonalTeam = PersonalTeam(); method: PersonalMethod = PersonalMethod()\n\nModule `hscaffold.model.core.config.personal.method.method`:\nclass PersonalMethod(HarnessSection): SECTION = \"method\"; workflow: Optional[str] = None; overrides_dir: Optional[str] = None (key `overrides-dir`); rules: List[str] = []; @property empty -> bool",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K19",
    "title": "The guard of a personal variant and its error family",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/variant/exception/__init__.py",
      "src/hscaffold/module/ticket/plan/variant/exception/personal_variant_errors.py",
      "src/hscaffold/module/ticket/plan/variant/guard/__init__.py",
      "src/hscaffold/module/ticket/plan/variant/guard/guard.py"
    ],
    "brief": "Write `PersonalVariantGuard` and the `SEPersonalVariantError` family. The guard refuses, and names:\n- a variant file inside the repository (criterion 5: no file of the variant in a commit or a shared file);\n- an override that is not an addition to a known agent kind's brief;\n- a personal rule whose ID is a project or pack rule's, since a personal rule only adds a check.\n\nSee BR-F3-11, REQ-T01-14 criteria 4 and 5, BR-F5-12 and REQ-T08-04.\n\nSpecifications: docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md (REQ-T08-04).\n\n- One family in `personal_variant_errors.py`, its base first, re-exported in a sorted `__all__`.\n- Log at `ERROR` just before each `raise`, naming the part (a relative path or a rule ID, never a home path).\n- Messages follow the `exception-and-log-messages` skill: a cause that names the part and an action.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.guard.guard`:\n\nclass PersonalVariantGuard\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    BRIEF_SUFFIX: ClassVar[str] = \".md\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check_outside(self, path: Path, root: Path) -> None\n        # compares path.resolve() with root.resolve(); raises SEPersonalVariantInsideRepository when path is root or below it\n    def check_override(self, relative: str) -> AgentKind\n        # relative: a path below the overrides folder, with `/`; must be exactly `agents/<kind>.md` with <kind> a value of AgentKind; returns that kind; raises SEPersonalVariantRefused naming the path otherwise\n    def check_rule(self, definition: RuleDefinition, taken: Sequence[str]) -> None\n        # raises SEPersonalVariantRefused naming definition.id when it is in taken (the IDs of the project's rules and of its rule packs, on or off): a personal rule only adds a check\n\nModule `hscaffold.module.ticket.plan.variant.exception` re-exports, sorted, from `personal_variant_errors.py`:\n    class SEPersonalVariantError(SEError)          # SEError from hscaffold.core.exception; (cause, action) as every SEError\n    class SEPersonalVariantInsideRepository(SEPersonalVariantError)\n    class SEPersonalVariantRefused(SEPersonalVariantError)\n    class SEPersonalVariantUnreadable(SEPersonalVariantError)\n\nUsed names: AgentKind (hscaffold.model.extension.adapter.ai.run.enums), RuleDefinition (hscaffold.model.module.rule.definition.definition, field id).",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/guard -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.guard.guard`:\n\nclass PersonalVariantGuard\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    BRIEF_SUFFIX: ClassVar[str] = \".md\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def check_outside(self, path: Path, root: Path) -> None\n        # compares path.resolve() with root.resolve(); raises SEPersonalVariantInsideRepository when path is root or below it\n    def check_override(self, relative: str) -> AgentKind\n        # relative: a path below the overrides folder, with `/`; must be exactly `agents/<kind>.md` with <kind> a value of AgentKind; returns that kind; raises SEPersonalVariantRefused naming the path otherwise\n    def check_rule(self, definition: RuleDefinition, taken: Sequence[str]) -> None\n        # raises SEPersonalVariantRefused naming definition.id when it is in taken (the IDs of the project's rules and of its rule packs, on or off): a personal rule only adds a check\n\nModule `hscaffold.module.ticket.plan.variant.exception` re-exports, sorted, from `personal_variant_errors.py`:\n    class SEPersonalVariantError(SEError)          # SEError from hscaffold.core.exception; (cause, action) as every SEError\n    class SEPersonalVariantInsideRepository(SEPersonalVariantError)\n    class SEPersonalVariantRefused(SEPersonalVariantError)\n    class SEPersonalVariantUnreadable(SEPersonalVariantError)\n\nUsed names: AgentKind (hscaffold.model.extension.adapter.ai.run.enums), RuleDefinition (hscaffold.model.module.rule.definition.definition, field id).",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K20",
    "title": "The personal variant section of PLAN.md",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K15",
      "K18"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/variant/section/__init__.py",
      "src/hscaffold/module/ticket/plan/variant/section/section.py"
    ],
    "brief": "Write `PlanVariantSection`. It renders the `PLAN.md` lines that list a personal variant, or say \"no personal variant\", reads the recorded digest back, and fingerprints a variant from its parts. The names are relative paths and rule IDs only, never a home path or a user name (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, NFR-PRIV-07).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/05-non-functional/privacy.md (NFR-PRIV-07).\n\n- The same parts always give the same text and the same digest.\n- Branch on `VariantPartKind` with `match`/`case`.\n- Log each step at `DEBUG` (counts only).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.section.section`:\n\nclass PlanVariantSection\n    PREFIX: ClassVar[str] = \"**Personal variant:**\"\n    NONE_TEXT: ClassVar[str] = \"no personal variant\"\n    NONE_DIGEST: ClassVar[str] = \"none\"\n    HEAD_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"\\*\\*Personal variant:\\*\\* \\d+ parts? \\(variant sha256:([0-9a-f]{64})\\)\")\n    PART_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"- (workflow|override|rule) `([^`]+)`(?: version (\\S+))?(?: (sha256:[0-9a-f]{64}))?\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def digest(self, variant: Optional[PersonalVariant]) -> str\n        # NONE_DIGEST for None; else the hex SHA-256 of json.dumps of the parts' model_dump(mode=\"json\") sorted by (kind, name), with sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False\n    def lines(self, variant: Optional[PersonalVariant]) -> List[str]\n        # None: [f\"{PREFIX} {NONE_TEXT}\"]\n        # else [f\"{PREFIX} {n} part{'s' if n != 1 else ''} (variant sha256:{digest})\"] + one line per part, in the variant's order:\n        #   workflow: f\"- workflow `{name}` version {version}\" + (f\" {hash}\" when hash)\n        #   override: f\"- override `{name}` {hash}\"\n        #   rule:     f\"- rule `{name}` {hash}\"\n    def recorded(self, lines: Sequence[str]) -> str\n        # the digest of the first line starting with PREFIX that matches HEAD_LINE; NONE_DIGEST when there is no such line or the line holds NONE_TEXT\n    def personal_workflow(self, lines: Sequence[str]) -> Optional[str]\n        # the name of the first PART_LINE of kind workflow that has a hash (a personal pack), else None\n    def describe(self, variant: Optional[PersonalVariant]) -> List[str]\n        # [\"Personal variant: none\"] for None; else [f\"Personal variant: {n} part(s)\"] + [f\"  {kind} {name} {version or ''} {hash or ''}\" stripped and single-spaced]\n\nUsed names: PersonalVariant(parts: List[VariantPart], briefs, pack) from hscaffold.model.core.config.personal.variant.variant; VariantPart(kind: VariantPartKind, name: str, version: Optional[str], hash: Optional[str]) from hscaffold.model.core.config.personal.variant.part.part; VariantPartKind (OVERRIDE=\"override\", RULE=\"rule\", WORKFLOW=\"workflow\") from hscaffold.model.core.config.personal.variant.enums.",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant/section -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.section.section`:\n\nclass PlanVariantSection\n    PREFIX: ClassVar[str] = \"**Personal variant:**\"\n    NONE_TEXT: ClassVar[str] = \"no personal variant\"\n    NONE_DIGEST: ClassVar[str] = \"none\"\n    HEAD_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"\\*\\*Personal variant:\\*\\* \\d+ parts? \\(variant sha256:([0-9a-f]{64})\\)\")\n    PART_LINE: ClassVar[re.Pattern[str]] = re.compile(r\"- (workflow|override|rule) `([^`]+)`(?: version (\\S+))?(?: (sha256:[0-9a-f]{64}))?\")\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def digest(self, variant: Optional[PersonalVariant]) -> str\n        # NONE_DIGEST for None; else the hex SHA-256 of json.dumps of the parts' model_dump(mode=\"json\") sorted by (kind, name), with sort_keys=True, separators=(\",\", \":\"), ensure_ascii=False\n    def lines(self, variant: Optional[PersonalVariant]) -> List[str]\n        # None: [f\"{PREFIX} {NONE_TEXT}\"]\n        # else [f\"{PREFIX} {n} part{'s' if n != 1 else ''} (variant sha256:{digest})\"] + one line per part, in the variant's order:\n        #   workflow: f\"- workflow `{name}` version {version}\" + (f\" {hash}\" when hash)\n        #   override: f\"- override `{name}` {hash}\"\n        #   rule:     f\"- rule `{name}` {hash}\"\n    def recorded(self, lines: Sequence[str]) -> str\n        # the digest of the first line starting with PREFIX that matches HEAD_LINE; NONE_DIGEST when there is no such line or the line holds NONE_TEXT\n    def personal_workflow(self, lines: Sequence[str]) -> Optional[str]\n        # the name of the first PART_LINE of kind workflow that has a hash (a personal pack), else None\n    def describe(self, variant: Optional[PersonalVariant]) -> List[str]\n        # [\"Personal variant: none\"] for None; else [f\"Personal variant: {n} part(s)\"] + [f\"  {kind} {name} {version or ''} {hash or ''}\" stripped and single-spaced]\n\nUsed names: PersonalVariant(parts: List[VariantPart], briefs, pack) from hscaffold.model.core.config.personal.variant.variant; VariantPart(kind: VariantPartKind, name: str, version: Optional[str], hash: Optional[str]) from hscaffold.model.core.config.personal.variant.part.part; VariantPartKind (OVERRIDE=\"override\", RULE=\"rule\", WORKFLOW=\"workflow\") from hscaffold.model.core.config.personal.variant.enums.",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K27",
    "title": "README: personal briefs in the agent run request",
    "agent": "doc-writer",
    "depends_on": [
      "K16"
    ],
    "files": [
      "src/hscaffold/engine/orchestrator/README.md"
    ],
    "brief": "Update `src/hscaffold/engine/orchestrator/README.md` for the personal brief additions of `AgentRunRequestBuilder` (TKT-29): what `apply_briefs`, `brief_for` and `personal` do, where the addition sits in the prompt (after it, under `Personal additions to this brief:`, before the limit lines), and that without an addition every request is as today (D47).\n\nFollow the `readme` skill (`.claude/skills/readme/`). Link REQ-T01-14 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) with relative links.\n\nDraw no graph and touch no `.graphify/` folder. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/orchestrator` prints nothing.",
    "interface": "",
    "changes": [],
    "wave": 3
  },
  {
    "id": "K21",
    "title": "Resolving a person's variant from their method folder",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14",
      "K15",
      "K18",
      "K19"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/variant/variant.py"
    ],
    "brief": "Write `PersonalVariantResolver`. It reads the person's `method` settings, their overrides folder, their personal or installed workflow pack and their rule files into a `PersonalVariant` with hashes. It applies the variant only where `PersonalVariantEligibility` allows, refuses whatever would weaken a control, and writes nothing (REQ-T01-14 criteria 1, 2, 4, 5 and 8, BR-F3-11, BR-F5-12, D61, D47).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12), docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md (D61), docs/specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md (I-T07-01).\n\n- A pack without the code review is refused by `WorkflowPack` itself (`SEWorkflowPackRemovesControl`, wrapped by `WorkflowPackFile` in an `SEWorkflowPackError`). Wrap it in `SEPersonalVariantRefused`, naming `method.workflow` and keeping the cause.\n- **Log no brief text and no home path**: log only relative paths, IDs and counts. Log at `ERROR` before each raise.\n- Files are read in UTF-8, and hashes come from the bytes.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.variant.variant`:\n\nclass PersonalVariantResolver\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    PACKS_FOLDER: ClassVar[str] = \"packs\"\n    HASH_PREFIX: ClassVar[str] = \"sha256:\"\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(home=home); eligibility to PersonalVariantEligibility(root, settings=self.settings); guard to PersonalVariantGuard(); home to Path.home()\n    def folder(self, method: PersonalMethod) -> Optional[Path]          # overrides_dir with a leading `~` replaced by home; None when unset\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]    # folder(method) / PACKS_FOLDER, or None\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n        # RulePageFile().ids(root / rules.pages_dir) with rules = config.rules or RulesConfig(), plus, for each pack of rules.packs or [], pack.rules and the rule of each pack.off entry; sorted, each once\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n        # None when method.empty or no part is found. Otherwise, in this order:\n        # - folder: guard.check_outside(folder, root) when set; a missing folder gives no override\n        # - overrides: every file below the folder except the packs/ sub-tree and names starting with `.`, sorted by relative path with `/`; guard.check_outside, kind = guard.check_override(relative); text read in UTF-8 -> VariantBrief(kind, text); VariantPart(kind=OVERRIDE, name=relative, hash=\"sha256:\"+sha256 of the bytes)\n        # - workflow: when packs_folder/<workflow>.yaml exists, WorkflowPackFile(folder=packs_folder).read(name) and a part with version and the file hash; else WorkflowPackFile().read(name) and a part with version and hash None; any SEWorkflowPackError raises SEPersonalVariantRefused naming method.workflow and the pack, from the error\n        # - rules: each path with `~` expanded; guard.check_outside; RulePageFile().read_definition(path), None raises SEPersonalVariantUnreadable; SERuleDefinitionUnreadableError raises SEPersonalVariantUnreadable from it; guard.check_rule(definition, taken_rule_ids(config)); VariantPart(kind=RULE, name=definition.id, hash of the file)\n        # parts are ordered workflow, overrides, rules; returns PersonalVariant(parts, briefs, pack)\n        # raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository; nothing is written anywhere\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n        # None when eligibility.reason(ticket_id) is not None (logged at INFO with the reason); else read(config, settings.read().method)\n\nUsed names:\n- PersonalVariantEligibility(root, settings=None, claims=None, environment=None, logger=None).reason(ticket_id) -> Optional[str]: hscaffold.module.ticket.plan.variant.eligibility.eligibility\n- PersonalVariantGuard: hscaffold.module.ticket.plan.variant.guard.guard (check_outside(path, root), check_override(relative) -> AgentKind, check_rule(definition, taken))\n- errors SEPersonalVariantError, SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable: hscaffold.module.ticket.plan.variant.exception\n- PersonalVariant(parts, briefs, pack, @property empty): hscaffold.model.core.config.personal.variant.variant\n- VariantPart(kind, name, version, hash): hscaffold.model.core.config.personal.variant.part.part\n- VariantBrief(kind, text): hscaffold.model.core.config.personal.variant.brief.brief\n- VariantPartKind: hscaffold.model.core.config.personal.variant.enums (OVERRIDE, RULE, WORKFLOW)\n- PersonalMethod(workflow, overrides_dir, rules, empty): hscaffold.model.core.config.personal.method.method\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings\n- WorkflowPackFile(folder=None, version=None).read(name) -> WorkflowPack: hscaffold.engine.orchestrator.pack.file.file; SEWorkflowPackError: hscaffold.engine.orchestrator.pack.exception\n- RulePageFile().ids(folder), .read_definition(path): hscaffold.module.rule.index.page.page; SERuleDefinitionUnreadableError from that module's exception package\n- HarnessConfig.rules: Optional[RulesConfig] (pages_dir, packs: Optional[List[RulePack]] with rules: List[str], off: List[RuleOff] with rule)",
    "done_when": "`uv run pytest tests/module/ticket/plan/variant -n 2` (the scenario tests aside, which need K25) and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/plan` reports no error.",
    "interface": "Module `hscaffold.module.ticket.plan.variant.variant`:\n\nclass PersonalVariantResolver\n    AGENTS_FOLDER: ClassVar[str] = \"agents\"\n    PACKS_FOLDER: ClassVar[str] = \"packs\"\n    HASH_PREFIX: ClassVar[str] = \"sha256:\"\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n        # settings defaults to PersonalSettingsFile(home=home); eligibility to PersonalVariantEligibility(root, settings=self.settings); guard to PersonalVariantGuard(); home to Path.home()\n    def folder(self, method: PersonalMethod) -> Optional[Path]          # overrides_dir with a leading `~` replaced by home; None when unset\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]    # folder(method) / PACKS_FOLDER, or None\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n        # RulePageFile().ids(root / rules.pages_dir) with rules = config.rules or RulesConfig(), plus, for each pack of rules.packs or [], pack.rules and the rule of each pack.off entry; sorted, each once\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n        # None when method.empty or no part is found. Otherwise, in this order:\n        # - folder: guard.check_outside(folder, root) when set; a missing folder gives no override\n        # - overrides: every file below the folder except the packs/ sub-tree and names starting with `.`, sorted by relative path with `/`; guard.check_outside, kind = guard.check_override(relative); text read in UTF-8 -> VariantBrief(kind, text); VariantPart(kind=OVERRIDE, name=relative, hash=\"sha256:\"+sha256 of the bytes)\n        # - workflow: when packs_folder/<workflow>.yaml exists, WorkflowPackFile(folder=packs_folder).read(name) and a part with version and the file hash; else WorkflowPackFile().read(name) and a part with version and hash None; any SEWorkflowPackError raises SEPersonalVariantRefused naming method.workflow and the pack, from the error\n        # - rules: each path with `~` expanded; guard.check_outside; RulePageFile().read_definition(path), None raises SEPersonalVariantUnreadable; SERuleDefinitionUnreadableError raises SEPersonalVariantUnreadable from it; guard.check_rule(definition, taken_rule_ids(config)); VariantPart(kind=RULE, name=definition.id, hash of the file)\n        # parts are ordered workflow, overrides, rules; returns PersonalVariant(parts, briefs, pack)\n        # raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository; nothing is written anywhere\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n        # None when eligibility.reason(ticket_id) is not None (logged at INFO with the reason); else read(config, settings.read().method)\n\nUsed names:\n- PersonalVariantEligibility(root, settings=None, claims=None, environment=None, logger=None).reason(ticket_id) -> Optional[str]: hscaffold.module.ticket.plan.variant.eligibility.eligibility\n- PersonalVariantGuard: hscaffold.module.ticket.plan.variant.guard.guard (check_outside(path, root), check_override(relative) -> AgentKind, check_rule(definition, taken))\n- errors SEPersonalVariantError, SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable: hscaffold.module.ticket.plan.variant.exception\n- PersonalVariant(parts, briefs, pack, @property empty): hscaffold.model.core.config.personal.variant.variant\n- VariantPart(kind, name, version, hash): hscaffold.model.core.config.personal.variant.part.part\n- VariantBrief(kind, text): hscaffold.model.core.config.personal.variant.brief.brief\n- VariantPartKind: hscaffold.model.core.config.personal.variant.enums (OVERRIDE, RULE, WORKFLOW)\n- PersonalMethod(workflow, overrides_dir, rules, empty): hscaffold.model.core.config.personal.method.method\n- PersonalSettingsFile: hscaffold.core.config.people.settings.settings\n- WorkflowPackFile(folder=None, version=None).read(name) -> WorkflowPack: hscaffold.engine.orchestrator.pack.file.file; SEWorkflowPackError: hscaffold.engine.orchestrator.pack.exception\n- RulePageFile().ids(folder), .read_definition(path): hscaffold.module.rule.index.page.page; SERuleDefinitionUnreadableError from that module's exception package\n- HarnessConfig.rules: Optional[RulesConfig] (pages_dir, packs: Optional[List[RulePack]] with rules: List[str], off: List[RuleOff] with rule)",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K22",
    "title": "PLAN.md records, reads and replaces the personal variant",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K20"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/document/document.py",
      "tests/module/ticket/plan/document/test_file.py",
      "tests/module/ticket/plan/document/test_view.py"
    ],
    "brief": "Make `TicketPlanFile` write the personal variant section after the title and the workflow line, before the view. It is outside the view, the fingerprint and the json block, so it is visible before the person approves. The class also reads the section's digest back, replaces the section without touching anything else, and prints it in `show` (REQ-T01-14 criteria 2, 3 and 6, UC-F5-12, D47).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).\n\n- Every plan written now holds the section: the none line when there is no variant. A plan written before this ticket, which has no section, reads as `none`.\n- `test_file.py` and `test_view.py` change only if they assert the whole text of a written plan or of the printed view: then add the none line where the code now writes it, and nothing else.\n- Add the new attribute and methods to the class docstring (`section` under `Attributes:`, and a `Notes:` bullet that the section is outside the fingerprint).\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.document.document` (existing):\n\nclass TicketPlanFile\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None\n        # unchanged signature; also sets self.section = PlanVariantSection()\n    def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None, variant: Optional[PersonalVariant] = None) -> None\n        # new optional `variant`: the lines of self.section.lines(variant) (the none line when None) are written after the title and the workflow line, then a blank line, before VIEW_START; the view, the fingerprint and the json block are unchanged\n    def variant_digest(self) -> str\n        # self.section.recorded(lines outside the view); PlanVariantSection.NONE_DIGEST when the file does not exist or holds no section\n    def variant_lines(self) -> List[str]\n        # the recorded head line and the part lines after it, outside the view; [] when none\n    def write_variant(self, variant: Optional[PersonalVariant]) -> None\n        # replaces the recorded section with self.section.lines(variant), or inserts it before VIEW_START when the file holds none; changes nothing else\n    def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # unchanged signature; after the workflow line, prints f\"Personal variant: {head text after PREFIX}\" then f\"  {part line without the leading '- '}\" for each part line; prints \"Personal variant: no personal variant\" when the file holds no section\n    # every other method unchanged: exists, tasks, waves, approved, push, workflow, current, digest, void, approve, write_push, render, awaiting_line, approved_line, push_awaiting_line, push_approved_line\n\nModule `hscaffold.module.ticket.plan.variant.section.section`:\nclass PlanVariantSection: PREFIX = \"**Personal variant:**\"; NONE_TEXT = \"no personal variant\"; NONE_DIGEST = \"none\"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str; personal_workflow(lines) -> Optional[str]; describe(variant) -> List[str]\n\nPersonalVariant: hscaffold.model.core.config.personal.variant.variant (parts: List[VariantPart], briefs: List[VariantBrief], pack: Optional[WorkflowPack]).",
    "done_when": "`uv run pytest tests/module/ticket/plan/document -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.plan.document.document` (existing):\n\nclass TicketPlanFile\n    def __init__(self, folder: Path, arrangement: Optional[PlanArrangement] = None, text_file: Optional[TextFile] = None, console: Optional[TerminalConsole] = None, icons: Optional[DocumentIcons] = None, logger: Optional[Logger] = None) -> None\n        # unchanged signature; also sets self.section = PlanVariantSection()\n    def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None, variant: Optional[PersonalVariant] = None) -> None\n        # new optional `variant`: the lines of self.section.lines(variant) (the none line when None) are written after the title and the workflow line, then a blank line, before VIEW_START; the view, the fingerprint and the json block are unchanged\n    def variant_digest(self) -> str\n        # self.section.recorded(lines outside the view); PlanVariantSection.NONE_DIGEST when the file does not exist or holds no section\n    def variant_lines(self) -> List[str]\n        # the recorded head line and the part lines after it, outside the view; [] when none\n    def write_variant(self, variant: Optional[PersonalVariant]) -> None\n        # replaces the recorded section with self.section.lines(variant), or inserts it before VIEW_START when the file holds none; changes nothing else\n    def show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None\n        # unchanged signature; after the workflow line, prints f\"Personal variant: {head text after PREFIX}\" then f\"  {part line without the leading '- '}\" for each part line; prints \"Personal variant: no personal variant\" when the file holds no section\n    # every other method unchanged: exists, tasks, waves, approved, push, workflow, current, digest, void, approve, write_push, render, awaiting_line, approved_line, push_awaiting_line, push_approved_line\n\nModule `hscaffold.module.ticket.plan.variant.section.section`:\nclass PlanVariantSection: PREFIX = \"**Personal variant:**\"; NONE_TEXT = \"no personal variant\"; NONE_DIGEST = \"none\"; digest(variant) -> str; lines(variant) -> List[str]; recorded(lines) -> str; personal_workflow(lines) -> Optional[str]; describe(variant) -> List[str]\n\nPersonalVariant: hscaffold.model.core.config.personal.variant.variant (parts: List[VariantPart], briefs: List[VariantBrief], pack: Optional[WorkflowPack]).",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K26",
    "title": "READMEs: the personal method settings and the variant models",
    "agent": "doc-writer",
    "depends_on": [
      "K14",
      "K15",
      "K17"
    ],
    "files": [
      "src/hscaffold/model/core/config/README.md",
      "src/hscaffold/core/config/README.md"
    ],
    "brief": "Update two READMEs for the personal level of the method (TKT-29: a ticket that changes a folder's code updates its README):\n- `src/hscaffold/model/core/config/README.md`: the `method` section of the personal settings (`workflow`, `overrides-dir`, `rules`), the models of a resolved variant (`PersonalVariant`, `VariantPart`, `VariantBrief`, `VariantPartKind`) and their exceptions.\n- `src/hscaffold/core/config/README.md`: `PersonalSettingsFile.record_me` now keeps every other section.\n\nFollow the `readme` skill (`.claude/skills/readme/`): the root README's shape, prose on how it works, a Mermaid diagram where it helps. Link REQ-T01-14 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md), E-F9-05 (docs/specs/02-functional/f09-team-collaboration/data/e-f9-05-personal-settings.md), BR-F9-06 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-06-each-person-keeps-their-own-credentials-and-personal-settings.md) and D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md) with relative links from each README.\n\nDraw no graph and touch no `.graphify/` folder. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/core/config` and `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/core/config` print nothing.",
    "interface": "",
    "changes": [],
    "wave": 4
  },
  {
    "id": "K23",
    "title": "The run reads a personal workflow pack the plan records",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K21",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/ticket/pack/selection/selection.py"
    ],
    "brief": "Make `TicketPackSelection.recorded` read a personal workflow pack, one whose part in `PLAN.md` has a hash, from the person's own packs folder, so that the run follows the pack the plan was approved with. Every other plan is read as today (REQ-T01-14 criteria 2 and 6, UC-F5-12, BR-F5-12: `WorkflowPack` still refuses a pack without the controls).\n\nThis file is outside the roadmap row's paths; TICKET.md allows it once listed.\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md (BR-F5-12).\n\n- The new parameter goes before `logger`, so existing callers are unchanged.\n- Build the personal reader only when a plan records a personal pack: the personal settings are never read otherwise.\n- Log at `ERROR` before raising `SETicketPackRefused`, naming the pack only.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.pack.selection.selection` (existing):\n\nclass TicketPackSelection\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, personal: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None\n        # new optional `personal`: the reader of the person's own packs; when None it is built lazily, only when needed, as WorkflowPackFile(folder=PersonalVariantResolver(root).packs_folder(PersonalSettingsFile().read().method)) when that folder is set; also stores self.root\n    def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack   # unchanged\n    def recorded(self, plan: TicketPlanFile) -> WorkflowPack\n        # unchanged signature. When plan.workflow() names a pack and plan.section.personal_workflow(plan.variant_lines()) is that name, the pack is read from `personal` (SEWorkflowPackError, or no personal folder, raise SETicketPackRefused); otherwise as today (the shipped pack, or the default one)\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); workflow() -> Optional[Tuple[str, str]]; variant_lines() -> List[str]; section: PlanVariantSection.\nPlanVariantSection.personal_workflow(lines) -> Optional[str] (hscaffold.module.ticket.plan.variant.section.section).\nPersonalVariant(parts, briefs, pack), VariantPart(kind, name, version, hash), VariantPartKind.WORKFLOW (hscaffold.model.core.config.personal.variant...).\nWorkflowPackFile(folder=None, version=None).read(name) (hscaffold.engine.orchestrator.pack.file.file). SETicketPackRefused (hscaffold.module.ticket.pack.exception).",
    "done_when": "`uv run pytest tests/module/ticket/pack/selection -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.pack.selection.selection` (existing):\n\nclass TicketPackSelection\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, personal: Optional[WorkflowPackFile] = None, logger: Optional[Logger] = None) -> None\n        # new optional `personal`: the reader of the person's own packs; when None it is built lazily, only when needed, as WorkflowPackFile(folder=PersonalVariantResolver(root).packs_folder(PersonalSettingsFile().read().method)) when that folder is set; also stores self.root\n    def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack   # unchanged\n    def recorded(self, plan: TicketPlanFile) -> WorkflowPack\n        # unchanged signature. When plan.workflow() names a pack and plan.section.personal_workflow(plan.variant_lines()) is that name, the pack is read from `personal` (SEWorkflowPackError, or no personal folder, raise SETicketPackRefused); otherwise as today (the shipped pack, or the default one)\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); workflow() -> Optional[Tuple[str, str]]; variant_lines() -> List[str]; section: PlanVariantSection.\nPlanVariantSection.personal_workflow(lines) -> Optional[str] (hscaffold.module.ticket.plan.variant.section.section).\nPersonalVariant(parts, briefs, pack), VariantPart(kind, name, version, hash), VariantPartKind.WORKFLOW (hscaffold.model.core.config.personal.variant...).\nWorkflowPackFile(folder=None, version=None).read(name) (hscaffold.engine.orchestrator.pack.file.file). SETicketPackRefused (hscaffold.module.ticket.pack.exception).",
    "changes": [],
    "wave": 5
  },
  {
    "id": "K24",
    "title": "The run's gate checks the variant by its hashes",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K21",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/approval/gate.py"
    ],
    "brief": "Make `PlanApprovalGate.check` compare the personal variant that applies now with the digest `PLAN.md` records. A changed variant, a ticket handed over to someone with another variant or none, or a variant gone in CI is handled the same way:\n- the recorded and the current lines are shown before the run;\n- the new variant is written into `PLAN.md`;\n- the approval is voided and `SETicketPlanStale` is raised, so the person approves again.\n\nWith no variant, now and in the plan, the gate is as today (REQ-T01-14 criteria 6, 7 and 8, UC-F5-12, D47, BR-F5-11).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).\n\n- The new parameter goes before `logger`, so existing callers (`module/ticket/group/approval/approval.py`, `module/ticket/run/gate/gate.py`) are unchanged.\n- **The gate still never writes the approval.**\n- Update the class `Notes:`. Log the outcome at `INFO` and `ERROR` before the raise.\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.approval.gate` (existing):\n\nclass PlanApprovalGate(TicketFlow)\n    APPROVED_EVENT, DIGEST_MARK, VOID_EVENT   # unchanged\n    VARIANT_EVENT: ClassVar[str] = \"Approval void: the personal variant changed\"   # new\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def check(self, ticket_id: str) -> None\n        # unchanged signature. After the plan is found approved and current, and before the approval is recorded:\n        #   now = variants.for_ticket(identifier, config)\n        #   when plan.section.digest(now) != plan.variant_digest():\n        #     the console prints \"Recorded:\", the lines of plan.variant_lines() (or the none line), then \"Now:\", the lines of plan.section.describe(now)\n        #     plan.write_variant(now); plan.void(); progress.add_event(VARIANT_EVENT)\n        #     raises SETicketPlanStale(f\"The personal variant of {identifier} changed since its plan was approved.\", f\"Read the personal variant in {plan path}, then write {plan.approved_line()} on its first line.\")\n        #   otherwise, as today\n        # also raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository from the resolver\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; section: PlanVariantSection; void(); approve(); approved_line().\nPlanVariantSection (hscaffold.module.ticket.plan.variant.section.section): digest(variant) -> str (\"none\" for None); lines(variant); describe(variant) -> List[str].\nPersonalVariantResolver (hscaffold.module.ticket.plan.variant.variant): __init__(root, settings=None, eligibility=None, guard=None, home=None, logger=None); for_ticket(ticket_id, config) -> Optional[PersonalVariant].\nPersonalVariantEligibility (hscaffold.module.ticket.plan.variant.eligibility.eligibility): __init__(root, settings=None, claims=None, environment=None, logger=None).\nSETicketPlanStale: hscaffold.module.ticket.exception.",
    "done_when": "`uv run pytest tests/module/ticket/plan/approval -n 2`, `uv run pytest tests/module/ticket/approval -n 2` and `uv run pytest tests/convention -n 2` pass.",
    "interface": "Module `hscaffold.module.ticket.plan.approval.gate` (existing):\n\nclass PlanApprovalGate(TicketFlow)\n    APPROVED_EVENT, DIGEST_MARK, VOID_EVENT   # unchanged\n    VARIANT_EVENT: ClassVar[str] = \"Approval void: the personal variant changed\"   # new\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, guard: Optional[ApprovalGuard] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def check(self, ticket_id: str) -> None\n        # unchanged signature. After the plan is found approved and current, and before the approval is recorded:\n        #   now = variants.for_ticket(identifier, config)\n        #   when plan.section.digest(now) != plan.variant_digest():\n        #     the console prints \"Recorded:\", the lines of plan.variant_lines() (or the none line), then \"Now:\", the lines of plan.section.describe(now)\n        #     plan.write_variant(now); plan.void(); progress.add_event(VARIANT_EVENT)\n        #     raises SETicketPlanStale(f\"The personal variant of {identifier} changed since its plan was approved.\", f\"Read the personal variant in {plan path}, then write {plan.approved_line()} on its first line.\")\n        #   otherwise, as today\n        # also raises SEPersonalVariantRefused, SEPersonalVariantUnreadable, SEPersonalVariantInsideRepository from the resolver\n\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(title, tasks, pack=None, variant=None); variant_digest() -> str; variant_lines() -> List[str]; write_variant(variant) -> None; section: PlanVariantSection; void(); approve(); approved_line().\nPlanVariantSection (hscaffold.module.ticket.plan.variant.section.section): digest(variant) -> str (\"none\" for None); lines(variant); describe(variant) -> List[str].\nPersonalVariantResolver (hscaffold.module.ticket.plan.variant.variant): __init__(root, settings=None, eligibility=None, guard=None, home=None, logger=None); for_ticket(ticket_id, config) -> Optional[PersonalVariant].\nPersonalVariantEligibility (hscaffold.module.ticket.plan.variant.eligibility.eligibility): __init__(root, settings=None, claims=None, environment=None, logger=None).\nSETicketPlanStale: hscaffold.module.ticket.exception.",
    "changes": [],
    "wave": 5
  },
  {
    "id": "K25",
    "title": "Planning applies and lists the person's own variant",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K13",
      "K16",
      "K21",
      "K22"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/planning.py",
      "tests/module/ticket/plan/planning/test_plan.py"
    ],
    "brief": "Make `TicketPlanning.plan` apply the personal variant of the verified person to their own claimed ticket:\n- their brief additions reach the agents through `TicketAgent.requests.apply_briefs`;\n- their workflow pack is used when no `--workflow` is named;\n- `PLAN.md` lists every part.\n\nOtherwise it writes \"no personal variant\" and plans as today. A refused variant writes nothing and costs no planner call (REQ-T01-14 criteria 2, 3, 4 and 8, BR-F5-11, UC-F5-12, BR-F3-11, D47).\n\nSpecifications: docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md (REQ-T01-14), docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md (BR-F5-11), docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md (UC-F5-12), docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md (BR-F3-11), docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md (D47).\n\n- Pass the variant to the private `_plan`. Add the new exceptions to the `Raises:` of `plan`, and the order to the class `Notes:`.\n- `tests/module/ticket/plan/planning/test_plan.py` changes only if a test asserts the whole text of a written plan: then add the none line where the code now writes it.\n- **No brief text is logged.**\n\nInterface (the tests and the code meet on it): Module `hscaffold.module.ticket.plan.planning` (existing):\n\nclass TicketPlanning(TicketFlow)\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n        # unchanged signature. For a new plan, after the claim, the page check and the existing-plan branch, and before the pack selection:\n        #   variant = self.variants.for_ticket(identifier, config)   (may raise SEPersonalVariantRefused / SEPersonalVariantUnreadable / SEPersonalVariantInsideRepository before any planner call or file write)\n        #   pack: when workflow is None and variant and variant.pack: variant.pack; else TicketPackSelection(...).select(...) as today\n        #   the planner's TicketAgent gets agent.requests.apply_briefs({brief.kind: brief.text for brief in variant.briefs}) when variant\n        #   plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None, variant)\n        # a plan that already exists is shown as today, its variant section unchanged\n\nModule `hscaffold.module.ticket.plan.variant.variant`:\nclass PersonalVariantResolver\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, method: PersonalMethod) -> Optional[Path]\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n\nModule `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\nclass PersonalVariantEligibility(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. Variables CI and HSCAFFOLD_SCHEDULED; needs a ClaimRecord of the ticket by team.me with ClaimVerification.HOST_CREDENTIAL, not released.\n\nModule `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.\n\nPersonal method folder layout: `<overrides-dir>/agents/<agent-kind>.md` (an addition to that kind's brief), `<overrides-dir>/packs/<name>.yaml` (a personal workflow pack); `method.rules` lists rule files `<ID>.yaml`.\n\nPLAN.md lines (PlanVariantSection): `**Personal variant:** no personal variant`, or `**Personal variant:** <n> part(s) (variant sha256:<hex>)` followed by `- workflow `<name>` version <v>[ sha256:<hex>]`, `- override `agents/<kind>.md` sha256:<hex>`, `- rule `<ID>` sha256:<hex>`.\n\nAgentRunRequestBuilder (hscaffold.engine.orchestrator.run.agent.request): apply_briefs(briefs: Mapping[AgentKind, str]) -> None; build appends \"Personal additions to this brief:\" and the text to the kind's prompt before the limit lines.",
    "done_when": "`uv run pytest tests/module/ticket/plan -n 2` (the scenario tests of `tests/module/ticket/plan/variant/scenario/` included) and `uv run pytest tests/convention -n 2` pass, and `uv run mypy src/hscaffold/module/ticket/plan` reports no error.",
    "interface": "Module `hscaffold.module.ticket.plan.planning` (existing):\n\nclass TicketPlanning(TicketFlow)\n    def __init__(self, root: Path, console: Optional[TerminalConsole] = None, adapter: Optional[AiToolAdapter] = None, assignee: Optional[TicketAssignee] = None, variants: Optional[PersonalVariantResolver] = None, logger: Optional[Logger] = None) -> None\n        # new optional `variants`, a PersonalVariantResolver(root) when None\n    async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n        # unchanged signature. For a new plan, after the claim, the page check and the existing-plan branch, and before the pack selection:\n        #   variant = self.variants.for_ticket(identifier, config)   (may raise SEPersonalVariantRefused / SEPersonalVariantUnreadable / SEPersonalVariantInsideRepository before any planner call or file write)\n        #   pack: when workflow is None and variant and variant.pack: variant.pack; else TicketPackSelection(...).select(...) as today\n        #   the planner's TicketAgent gets agent.requests.apply_briefs({brief.kind: brief.text for brief in variant.briefs}) when variant\n        #   plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None, variant)\n        # a plan that already exists is shown as today, its variant section unchanged\n\nModule `hscaffold.module.ticket.plan.variant.variant`:\nclass PersonalVariantResolver\n    def __init__(self, root: Path, settings: Optional[PersonalSettingsFile] = None, eligibility: Optional[PersonalVariantEligibility] = None, guard: Optional[PersonalVariantGuard] = None, home: Optional[Path] = None, logger: Optional[Logger] = None) -> None\n    def folder(self, method: PersonalMethod) -> Optional[Path]\n    def packs_folder(self, method: PersonalMethod) -> Optional[Path]\n    def taken_rule_ids(self, config: HarnessConfig) -> List[str]\n    def read(self, config: HarnessConfig, method: PersonalMethod) -> Optional[PersonalVariant]\n    def for_ticket(self, ticket_id: str, config: HarnessConfig) -> Optional[PersonalVariant]\n\nModule `hscaffold.module.ticket.plan.variant.eligibility.eligibility`:\nclass PersonalVariantEligibility(root: Path, settings: Optional[PersonalSettingsFile] = None, claims: Optional[ClaimFile] = None, environment: Optional[Mapping[str, str]] = None, logger: Optional[Logger] = None); reason(ticket_id) -> Optional[str]; applies(ticket_id) -> bool. Variables CI and HSCAFFOLD_SCHEDULED; needs a ClaimRecord of the ticket by team.me with ClaimVerification.HOST_CREDENTIAL, not released.\n\nModule `hscaffold.module.ticket.plan.variant.exception`: SEPersonalVariantError(SEError), SEPersonalVariantInsideRepository, SEPersonalVariantRefused, SEPersonalVariantUnreadable.\n\nPersonal method folder layout: `<overrides-dir>/agents/<agent-kind>.md` (an addition to that kind's brief), `<overrides-dir>/packs/<name>.yaml` (a personal workflow pack); `method.rules` lists rule files `<ID>.yaml`.\n\nPLAN.md lines (PlanVariantSection): `**Personal variant:** no personal variant`, or `**Personal variant:** <n> part(s) (variant sha256:<hex>)` followed by `- workflow `<name>` version <v>[ sha256:<hex>]`, `- override `agents/<kind>.md` sha256:<hex>`, `- rule `<ID>` sha256:<hex>`.\n\nAgentRunRequestBuilder (hscaffold.engine.orchestrator.run.agent.request): apply_briefs(briefs: Mapping[AgentKind, str]) -> None; build appends \"Personal additions to this brief:\" and the text to the kind's prompt before the limit lines.",
    "changes": [],
    "wave": 5
  },
  {
    "id": "K28",
    "title": "README: the personal variant of a ticket's plan and run",
    "agent": "doc-writer",
    "depends_on": [
      "K23",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update `src/hscaffold/module/ticket/README.md` for the personal variant (TKT-29). Cover:\n- the new package `plan/variant/` (eligibility, guard, section, resolver, errors);\n- when a variant applies: the ticket claimed from the verified account of the person at the machine, never with `CI` or `HSCAFFOLD_SCHEDULED` set, never on behalf of another person;\n- the layout of the person's method folder (`agents/<kind>.md`, `packs/<name>.yaml`, rule files);\n- the refusals;\n- the `**Personal variant:**` section of `PLAN.md`;\n- how the gate checks it at run time and asks for a new approval when it changed or the ticket was handed over;\n- how `TicketPackSelection.recorded` reads a personal pack.\n\nInclude a Mermaid diagram of plan, then approval, then run, with the variant check.\n\nT9.26 (open) holds this README: the ticket's start rule holds this task until T9.26 releases it.\n\nFollow the `readme` skill (`.claude/skills/readme/`). Link with relative links:\n- REQ-T01-14 (docs/specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md)\n- BR-F3-11 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)\n- BR-F5-11 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)\n- BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)\n- UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)\n- D44 (docs/specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)\n- D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)\n\nDraw no graph and touch no `.graphify/` folder. Write in British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "changes": [],
    "wave": 6
  }
]
```

</details>
