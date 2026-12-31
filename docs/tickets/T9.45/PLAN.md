# 🎫 T9.45: Layered packs that extend another, with a three-way merge

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-26](../../specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md)
- [📜 D61: Extensible at every level: team-owned files, layered packs, company and personal levels](../../specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md)
- [📜 D43: Workflows as provider-neutral data](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📜 D47: V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [📏 BR-F3-10: An overridden managed file is merged three ways](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md)
- [📏 BR-F3-08: Nothing is written without the person's approval](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md)
- [📏 BR-F5-12: No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📏 BR-F9-05: The shared configuration changes only through a pull request](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)
- [📝 UC-F3-08: Update the workflow packs and model catalogues](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md)
- [📝 UC-F7-09: Choose the rule packs of a project](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md)
- [🗃️ E-F3-04: Pack pin and lock](../../specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md)
- [🗃️ E-F7-04: Rule pack](../../specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)
- [📌 REQ-T06-14: The engine runs versioned workflow packs](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)
- [📌 REQ-T05-15: The neutral agent pack is rendered into every adapter](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md)
- [📌 REQ-T07-07: Three-way merge of an overridden managed file](../../specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)
- [🖥️ S-F3-01: Upgrade preview](../../specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md)
- [Platforms](../../specs/05-non-functional/platforms.md#measure)
<!-- /ticket:specs -->

## 📑 Summary

T9.45 builds layered packs for workflow, agent and rule packs (REQ-T06-26). A pack declares `extends: <pack>@<range>` and holds only its changes. One extension format serves all three kinds: PackExtension, a list of LayerChange items (add, replace, change, append, remove, off). It is applied by a generic layering engine in `src/hscaffold/engine/managed/layer/`, which sits beside the three-way merge of overrides and has a README no other ticket holds. That engine provides PackChain (chains from the deepest base up, loops and chains deeper than three refused), LayerApplication and ThreeWayPackMerge (overlaps asked with "keep the extension's" first, then settled into the extension to write). On top of it, a PackLayering base has one subclass each for workflow, agent and rule packs, and each subclass keeps the person's controls (BR-F5-12) and the planner's and reviewer's read-only tools. The plan also records the base in the lock: `PackPin.base`, `PackManifest.extends`, and PackSource refusing an extension whose base is not pinned. Team agent packs are read from `.hscaffold/agent-packs/` by AgentPackResolver. In `module/lifecycle/workflow/`, WorkflowExtension resolves and merges the team's workflow extensions; `workflow new` writes an extension and `--copy` writes the whole copy; `workflow check` validates the resolved pack; `workflow explain` says what the pack extends and names the pack that set each step; `workflow update` previews and asks about overlaps, and the old base stays pinned until the person answers. The plan has 15 test-writer tasks in wave 1, 15 implementer tasks and 6 README tasks. Open tickets hold the READMEs above `engine/orchestrator/` (T9.29, T9.30) and `module/rule/` (T9.23, T9.30), so no task touches code there. As a result, connecting rule pack extensions to `rule pack add` and `rule pack update` waits for a plan change: until then, criteria 4, 6 and 10 are met for rule packs at the engine level only.

## 🧐 Assumptions

- REQ-T06-26 is proposed, waiting for the owner: the `extends` name, the `agent-packs/` and `rule-packs/` folders, `--copy` and the chain limit of three are marked Proposed. The ticket takes them as written.
- The roadmap row's paths name no agent pack code (`core/agent/pack/`, `model/core/agent/pack/`) and no `command/` folder for `--copy`, although REQ-T06-26 covers agent packs. The plan lists any file it changes outside those paths.
- REQ-T06-26 gives no file format for the changes of an agent pack or rule pack extension, nor what counts as an overlap in each kind. The plan proposes them, and the person approves them.
- BR-F3-10 lets `--yes` merge non-overlapping changes and keep the team's text on an overlap, while REQ-T06-26 criterion 5 keeps the old base pinned until the person confirms. The specifications do not settle `--yes` with an overlap in a pack. The ticket takes the most conservative option: the old base stays pinned until the person answers the overlap.
- UC-F3-08 "Files written" puts the team's own pack in the overrides folder, while its flow A4 and REQ-T06-26 criterion 1 put it in the project's packs folder. The ticket follows REQ-T06-26.
- The commands `pack update` and `rule pack update` are named by REQ-T06-26 criterion 5. The plan says which of them exist today and adds no other behaviour to them.
- S-F3-01 is listed because UC-F3-08 gives the pack update preview its layout. The ticket changes no front end, and the screen page shows no extension overlap: the plan proposes its lines from the screen's overlap line.
- The relayed user request (prepare the next batch of tickets for Ready, then plan and auto-approve them) was addressed to the coordinator, not to the planner (TKT-19). This plan does nothing for it.
- Other open tickets hold the READMEs above some of the code this ticket would touch: `src/hscaffold/engine/orchestrator/README.md` (T9.29, T9.30), `src/hscaffold/model/engine/orchestrator/README.md` (T9.30), and `src/hscaffold/module/rule/README.md` and `src/hscaffold/model/module/rule/README.md` (T9.23, T9.30). Changing code below them would make this ticket wait (TKT-16, TKT-29), so no task does. The generic layering goes in `src/hscaffold/engine/managed/layer/`, beside the three-way merge of overrides (REQ-T07-07). The workflow resolution goes in `src/hscaffold/module/lifecycle/workflow/`. WorkflowPackFile is left unchanged.
- Because of that lock, this plan builds RulePackLayering in the engine with its tests, but does not connect it to `rule pack add` and `rule pack update` (`module/rule/pack/install/install.py`) and does not read `.hscaffold/rule-packs/`. Until T9.23 and T9.30 have merged and a plan change adds that wiring, criteria 4, 6 and 10 are met for rule packs at the engine level only. This also covers keeping the refusal of a project rule that has the ID of a pack rule.
- Today only `workflow update` and `rule pack update` exist. There is no `pack update` command and none is added (TICKET.md assumption). Agent packs have no update command either, so the three-way merge of an agent extension is built (AgentPackLayering.merge) but no command calls it.
- REQ-T06-26 gives no file format for an extension. The plan proposes one format for all three kinds, PackExtension: `name`, `version`, `engine`, `extends: <pack>@<range>`, `base` (the exact base version it was last merged with) and a list of `changes` (`operation`, `key`, `after`, `fields`, `reason`). The operations allowed per kind are: workflow add, replace, change and remove; agent add, change and append; rule add, replace and off.
- A team's extension is not in the lock, so the version of the base it was made against is kept in its own file's `base` key. A fetched extension declares `extends` in `hscaffold-pack.yaml`, and its pin records `base: <name>@<version>` (E-F3-04). A fetched extension whose base is not pinned, or is pinned outside its range, is refused.
- `workflow new --from default` writes an extension that has the shipped pack's version and engine, `extends: default@>=<v>,<<major+1>>` and `base: <v>`, and no change. This follows today's copy, which keeps the shipped version.
- A base is looked for in this order: the team file of its name; when the base has the extension's own name (an extension `default` of `default`), the workflow pack pinned in the lock, then the shipped pack.
- A chain longer than three (Proposed) means more than three extensions above the full base pack.
- What counts as an overlap: a change or append overlaps on each field the new base changed; a replace, remove or off overlaps when the base changed or removed that item; an add overlaps when the base added the same key or removed the item it follows. "Take the base's" drops that change, or that one field, from the extension.
- The three-way merge runs where the base the extension was made against is still available: a workflow pack pinned in the lock, whose old version is in the store. An extension of a shipped pack is applied on the shipped pack in force, and its range is checked against that pack's version.
- With `--yes`, or with no terminal, and an overlap in a pack, nothing is written, the exit code is 1 and the old base stays pinned (TICKET.md takes the most conservative option).
- Team agent packs live in `.hscaffold/agent-packs/<name>.yaml`. An extension of `default` applies to the pack resolved from the shipped and pinned packs, and its range is checked against the running engine's version, since an agent pack has no version of its own. The team's extensions must form one chain.
- The person's controls in a workflow extension: a stop-for-person, run-gate or commit-and-publish step may not be removed or replaced, and the resolved pack must pass every control of WorkflowPack, the plan's approval included (BR-F5-12). The planner's and the reviewer's tools may not go beyond AgentDefinition.READING_TOOLS.
- Ticket runs (`module/ticket/pack/selection`) read only the shipped packs today, and other tickets hold the README of `module/ticket`. This plan does not change which pack a run uses.
- No front end changes, and Playwright checks are dormant in this repository (CLAUDE.md), so the plan has no Playwright task. The S-F3-01 overlap line becomes the terminal line `? overlap   <extension> <key> <setting>: keep the extension's (recommended), take the base's`.
- `src/hscaffold/model/README.md`, `src/hscaffold/engine/README.md`, `src/hscaffold/module/README.md`, `src/hscaffold/extension/README.md` and `src/hscaffold/README.md` are container READMEs, left to the run. `src/hscaffold/command/README.md`, which no ticket holds, is given to K36.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08), [K09](#k09), [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | 8 of 15 |
| 2 | [K16](#k16), [K20](#k20) | 2 of 2 |
| 3 | [K17](#k17), [K18](#k18) | 2 of 2 |
| 4 | [K19](#k19), [K21](#k21), [K26](#k26), [K32](#k32) | 4 of 4 |
| 5 | [K22](#k22), [K34](#k34), [K35](#k35) | 3 of 3 |
| 6 | [K23](#k23), [K24](#k24), [K27](#k27) | 3 of 3 |
| 7 | [K25](#k25), [K28](#k28), [K29](#k29) | 3 of 3 |
| 8 | [K30](#k30), [K31](#k31), [K33](#k33) | 3 of 3 |
| 9 | [K36](#k36) | 1 of 1 |
| 10 | [K37](#k37) | 1 of 1 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests: the extension file models (enums, PackBase, LayerChange, PackExtension) | 🧪 test-writer | none | [K16](#k16) |
| 1 | [K02](#k02) Tests: the merge models (PackItem, PackOverlap, PackMerge, LayerPolicy) | 🧪 test-writer | none | [K17](#k17) |
| 1 | [K03](#k03) Tests: the base in the pin and extends in the pack manifest | 🧪 test-writer | none | [K18](#k18) |
| 1 | [K04](#k04) Tests: PackSource records the base of a fetched extension, and the lock keeps it | 🧪 test-writer | none | [K19](#k19) |
| 1 | [K05](#k05) Tests: the layering errors and the chain of extensions | 🧪 test-writer | none | [K20](#k20) |
| 1 | [K06](#k06) Tests: applying an extension and the three-way merge | 🧪 test-writer | none | [K21](#k21) |
| 1 | [K07](#k07) Tests: the PackLayering base and the workflow pack layering | 🧪 test-writer | none | [K22](#k22) |
| 1 | [K08](#k08) Tests: the agent pack layering | 🧪 test-writer | none | [K23](#k23) |
| 1 | [K09](#k09) Tests: the rule pack layering | 🧪 test-writer | none | [K24](#k24) |
| 1 | [K10](#k10) Tests: the team's agent packs resolved by AgentPackResolver | 🧪 test-writer | none | [K25](#k25) |
| 1 | [K11](#k11) Tests: the resolved workflow pack, the extension merge and the update plan's merges | 🧪 test-writer | none | [K26](#k26) |
| 1 | [K12](#k12) Tests: WorkflowExtension reads, resolves and merges the team's workflow extensions | 🧪 test-writer | none | [K27](#k27) |
| 1 | [K13](#k13) Tests: workflow new writes an extension, --copy a copy, check and explain an extension | 🧪 test-writer | none | [K28](#k28) |
| 1 | [K14](#k14) Tests: workflow update merges the team's extensions three ways and asks about overlaps | 🧪 test-writer | none | [K29](#k29) |
| 1 | [K15](#k15) Tests: hscaffold workflow new --copy | 🧪 test-writer | none | [K30](#k30) |
| 2 | [K16](#k16) Build the extension file models: enums, PackBase, LayerChange, PackExtension | 🐍 implementer | [K01](#k01) | [K17](#k17), [K18](#k18), [K32](#k32) |
| 2 | [K20](#k20) Build the layering errors and PackChain | 🐍 implementer | [K05](#k05) | [K21](#k21), [K25](#k25), [K31](#k31) |
| 3 | [K17](#k17) Build the merge models: PackItem, PackOverlap, PackMerge, LayerPolicy | 🐍 implementer | [K02](#k02), [K16](#k16) | [K21](#k21), [K26](#k26), [K32](#k32) |
| 3 | [K18](#k18) Add base to PackPin and extends to PackManifest | 🐍 implementer | [K03](#k03), [K16](#k16) | [K19](#k19) |
| 4 | [K19](#k19) PackSource records the base of a fetched extension in its pin | 🐍 implementer | [K04](#k04), [K18](#k18) | [K35](#k35) |
| 4 | [K21](#k21) Build LayerApplication and ThreeWayPackMerge | 🐍 implementer | [K06](#k06), [K17](#k17), [K20](#k20) | [K22](#k22), [K31](#k31) |
| 4 | [K26](#k26) Build ResolvedWorkflowPack, ExtensionMerge and the plan's merges | 🐍 implementer | [K11](#k11), [K17](#k17) | [K34](#k34), [K27](#k27) |
| 4 | [K32](#k32) README of src/hscaffold/model/engine/managed: the layer models | 📝 doc-writer | [K16](#k16), [K17](#k17) | none |
| 5 | [K22](#k22) Build the PackLayering base and WorkflowPackLayering | 🐍 implementer | [K07](#k07), [K21](#k21) | [K23](#k23), [K24](#k24), [K27](#k27), [K31](#k31) |
| 5 | [K34](#k34) README of src/hscaffold/model/module/lifecycle: the resolved pack and the extension merge | 📝 doc-writer | [K26](#k26) | none |
| 5 | [K35](#k35) README of src/hscaffold/extension/registry: the base of an extension in the lock | 📝 doc-writer | [K19](#k19) | none |
| 6 | [K23](#k23) Build AgentPackLayering | 🐍 implementer | [K08](#k08), [K22](#k22) | [K25](#k25), [K31](#k31) |
| 6 | [K24](#k24) Build RulePackLayering | 🐍 implementer | [K09](#k09), [K22](#k22) | [K31](#k31) |
| 6 | [K27](#k27) Build WorkflowExtension: read, resolve and merge the team's workflow extensions | 🐍 implementer | [K12](#k12), [K22](#k22), [K26](#k26) | [K28](#k28), [K29](#k29), [K33](#k33) |
| 7 | [K25](#k25) AgentPackResolver applies the team's agent pack extensions | 🐍 implementer | [K10](#k10), [K20](#k20), [K23](#k23) | [K31](#k31) |
| 7 | [K28](#k28) workflow new writes an extension, --copy a copy; check and explain resolve it | 🐍 implementer | [K13](#k13), [K27](#k27) | [K30](#k30), [K33](#k33), [K37](#k37) |
| 7 | [K29](#k29) workflow update merges the team's extensions three ways and asks about overlaps | 🐍 implementer | [K14](#k14), [K27](#k27) | [K33](#k33) |
| 8 | [K30](#k30) Add --copy to hscaffold workflow new | 🐍 implementer | [K15](#k15), [K28](#k28) | [K36](#k36), [K37](#k37) |
| 8 | [K31](#k31) README of src/hscaffold/engine/managed: the layered packs | 📝 doc-writer | [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25) | none |
| 8 | [K33](#k33) README of src/hscaffold/module/lifecycle: team extensions, new, check, explain and update | 📝 doc-writer | [K27](#k27), [K28](#k28), [K29](#k29) | none |
| 9 | [K36](#k36) README of src/hscaffold/command: workflow new --copy | 📝 doc-writer | [K30](#k30) | none |
| 10 | [K37](#k37) Manual page f03-harness-lifecycle: workflow new writes an extension, --copy a copy, explain names the base | 📝 doc-writer | [K28](#k28), [K30](#k30) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests: the extension file models (enums, PackBase, LayerChange, PackExtension)"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests: the merge models (PackItem, PackOverlap, PackMerge, LayerPolicy)"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests: the base in the pin and extends in the pack manifest"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests: PackSource records the base of a fetched extension, and the lock keeps it"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests: the layering errors and the chain of extensions"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests: applying an extension and the three-way merge"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests: the PackLayering base and the workflow pack layering"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests: the agent pack layering"]:::test_writer
    K09["K09 · 🧪 test-writer<br/>Tests: the rule pack layering"]:::test_writer
    K10["K10 · 🧪 test-writer<br/>Tests: the team's agent packs resolved by AgentPackResolver"]:::test_writer
    K11["K11 · 🧪 test-writer<br/>Tests: the resolved workflow pack, the extension merge and the update plan's merges"]:::test_writer
    K12["K12 · 🧪 test-writer<br/>Tests: WorkflowExtension reads, resolves and merges the team's workflow extensions"]:::test_writer
    K13["K13 · 🧪 test-writer<br/>Tests: workflow new writes an extension, --copy a copy, check and explain an extension"]:::test_writer
    K14["K14 · 🧪 test-writer<br/>Tests: workflow update merges the team's extensions three ways and asks about overlaps"]:::test_writer
    K15["K15 · 🧪 test-writer<br/>Tests: hscaffold workflow new --copy"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K16["K16 · 🐍 implementer<br/>Build the extension file models: enums, PackBase, LayerChange, PackExtension"]:::implementer
    K20["K20 · 🐍 implementer<br/>Build the layering errors and PackChain"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K17["K17 · 🐍 implementer<br/>Build the merge models: PackItem, PackOverlap, PackMerge, LayerPolicy"]:::implementer
    K18["K18 · 🐍 implementer<br/>Add base to PackPin and extends to PackManifest"]:::implementer
  end
  subgraph W4["Wave 4"]
    direction TB
    K19["K19 · 🐍 implementer<br/>PackSource records the base of a fetched extension in its pin"]:::implementer
    K21["K21 · 🐍 implementer<br/>Build LayerApplication and ThreeWayPackMerge"]:::implementer
    K26["K26 · 🐍 implementer<br/>Build ResolvedWorkflowPack, ExtensionMerge and the plan's merges"]:::implementer
    K32["K32 · 📝 doc-writer<br/>README of src/hscaffold/model/engine/managed: the layer models"]:::doc_writer
  end
  subgraph W5["Wave 5"]
    direction TB
    K22["K22 · 🐍 implementer<br/>Build the PackLayering base and WorkflowPackLayering"]:::implementer
    K34["K34 · 📝 doc-writer<br/>README of src/hscaffold/model/module/lifecycle: the resolved pack and the extension merge"]:::doc_writer
    K35["K35 · 📝 doc-writer<br/>README of src/hscaffold/extension/registry: the base of an extension in the lock"]:::doc_writer
  end
  subgraph W6["Wave 6"]
    direction TB
    K23["K23 · 🐍 implementer<br/>Build AgentPackLayering"]:::implementer
    K24["K24 · 🐍 implementer<br/>Build RulePackLayering"]:::implementer
    K27["K27 · 🐍 implementer<br/>Build WorkflowExtension: read, resolve and merge the team's workflow extensions"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K25["K25 · 🐍 implementer<br/>AgentPackResolver applies the team's agent pack extensions"]:::implementer
    K28["K28 · 🐍 implementer<br/>workflow new writes an extension, --copy a copy; check and explain resolve it"]:::implementer
    K29["K29 · 🐍 implementer<br/>workflow update merges the team's extensions three ways and asks about overlaps"]:::implementer
  end
  subgraph W8["Wave 8"]
    direction TB
    K30["K30 · 🐍 implementer<br/>Add --copy to hscaffold workflow new"]:::implementer
    K31["K31 · 📝 doc-writer<br/>README of src/hscaffold/engine/managed: the layered packs"]:::doc_writer
    K33["K33 · 📝 doc-writer<br/>README of src/hscaffold/module/lifecycle: team extensions, new, check, explain and update"]:::doc_writer
  end
  subgraph W9["Wave 9"]
    direction TB
    K36["K36 · 📝 doc-writer<br/>README of src/hscaffold/command: workflow new --copy"]:::doc_writer
  end
  subgraph W10["Wave 10"]
    direction TB
    K37["K37 · 📝 doc-writer<br/>Manual page f03-harness-lifecycle: workflow new writes an extension, --copy a copy, explain names the base"]:::doc_writer
  end
  K01 --> K16
  K05 --> K20
  K02 --> K17
  K16 --> K17
  K03 --> K18
  K16 --> K18
  K04 --> K19
  K18 --> K19
  K06 --> K21
  K17 --> K21
  K20 --> K21
  K11 --> K26
  K17 --> K26
  K16 --> K32
  K17 --> K32
  K07 --> K22
  K21 --> K22
  K26 --> K34
  K19 --> K35
  K08 --> K23
  K22 --> K23
  K09 --> K24
  K22 --> K24
  K12 --> K27
  K22 --> K27
  K26 --> K27
  K10 --> K25
  K20 --> K25
  K23 --> K25
  K13 --> K28
  K27 --> K28
  K14 --> K29
  K27 --> K29
  K15 --> K30
  K28 --> K30
  K20 --> K31
  K21 --> K31
  K22 --> K31
  K23 --> K31
  K24 --> K31
  K25 --> K31
  K27 --> K33
  K28 --> K33
  K29 --> K33
  K30 --> K36
  K28 --> K37
  K30 --> K37
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests: the extension file models (enums, PackBase, LayerChange, PackExtension)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K16](#k16) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/managed/layer/test_enums.py`
- `tests/model/engine/managed/layer/base/test_base.py`
- `tests/model/engine/managed/layer/change/test_change.py`
- `tests/model/engine/managed/layer/extension/test_extension.py`

**Done when:** `uv run ruff check tests/model/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/model/engine/managed/layer/test_enums.py tests/model/engine/managed/layer/base tests/model/engine/managed/layer/change tests/model/engine/managed/layer/extension` fails only because the modules of the interface are missing.

**Brief:**

Write the failing tests of the models that hold a layered pack's file: the enums LayerOperation and OverlapChoice, PackBase (the `extends: <pack>@<range>` reference), LayerChange (one change to the base) and PackExtension (a pack that extends another and holds only its changes). Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5, E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md). Follow AGENT.md, Tests: one `Test<Subject>` class per file, no `__init__.py`, no mocks, `TestEnums` in test_enums.py, and for each model the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, asserting each specific exception), test_rejects_unknown_keys and test_round_trip. Also cover: PackBase read from the text `default@>=1,<2` and from a mapping, a text with no `@` refused, `contains`; LayerChange's rules across fields (after only with add, fields empty only for remove and off, reason only and always for off); PackExtension refusing two changes with one key, its round trip through `model_dump(mode="json", by_alias=True)` writing `extends` as text, `with_base` and `without` (whole change, one field, the change dropped once no field is left). The modules do not exist yet: the tests fail on their import.

Interface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra="forbid", frozen=True), every field with Field(description=...), validators named validate_&lt;field> with mode="before" raising their own exception, built with (cause: str, action: str) as every SEInvalidModelException subclass (hscaffold.core.exception) is.

Module hscaffold.model.engine.managed.layer.enums
- @unique class LayerOperation(StrEnum): ADD = "add", APPEND = "append", CHANGE = "change", OFF = "off", REMOVE = "remove", REPLACE = "replace".
- @unique class OverlapChoice(StrEnum): KEEP_EXTENSION = "keep-extension", TAKE_BASE = "take-base".

Module hscaffold.model.engine.managed.layer.base.base
- class PackBase(BaseModel): the base an extension names, written "&lt;name>@&lt;range>".
  - SEPARATOR: ClassVar[str] = "@"; NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
  - name: str (kebab-case, stripped; else SEPackBaseInvalidName)
  - range: str (normalised as EngineRange(text=value).text of hscaffold.model.extension.registry.source.range.range; an invalid range raises SEPackBaseInvalidRange)
  - @model_validator(mode="before") validate_text: a str is split at its first "@" into name and range; a mapping or a PackBase passes; any other value, or a str with no "@", raises SEPackBaseInvalidText.
  - @property text -> str: f"{name}@{range}".
  - def contains(self, version: str) -> bool: EngineRange(text=self.range).contains(version).
Module hscaffold.model.engine.managed.layer.base.exception (re-exports in a sorted __all__, from base/exception/pack_base_exceptions.py): SEInvalidPackBaseException(SEInvalidModelException), then SEPackBaseInvalidName, SEPackBaseInvalidRange, SEPackBaseInvalidText, each a subclass of SEInvalidPackBaseException.

Module hscaffold.model.engine.managed.layer.change.change
- class LayerChange(BaseModel): one change an extension makes to its base.
  - operation: LayerOperation (a member or its value; else SELayerChangeInvalidOperation)
  - key: str (the step name, agent kind or rule ID changed; stripped, non-empty; else SELayerChangeInvalidKey)
  - after: Optional[str] = None (only for ADD: the key the new item follows, None for the end; set on another operation raises SELayerChangeInvalidAfter)
  - fields: Dict[str, JsonValue] = {} (a mapping with str keys; non-empty for ADD, REPLACE, CHANGE and APPEND, empty for REMOVE and OFF; else SELayerChangeInvalidFields)
  - reason: Optional[str] = None (stripped; required and non-empty for OFF, refused on any other operation: SELayerChangeInvalidReason)
  - the rules across fields are checked in @model_validator(mode="after").
Module hscaffold.model.engine.managed.layer.change.exception (from change/exception/layer_change_exceptions.py): SEInvalidLayerChangeException(SEInvalidModelException), then SELayerChangeInvalidAfter, SELayerChangeInvalidFields, SELayerChangeInvalidKey, SELayerChangeInvalidOperation, SELayerChangeInvalidReason.

Module hscaffold.model.engine.managed.layer.extension.extension
- class PackExtension(BaseModel): a pack that extends another and holds only its changes (REQ-T06-26). model_config also has alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True.
  - KEY: ClassVar[str] = "extends"; NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"; VERSION_PATTERN: ClassVar[str] = r"\d+(\.\d+)*"
  - name: str (kebab-case; else SEPackExtensionInvalidName)
  - version: str (dotted numbers; else SEPackExtensionInvalidVersion)
  - engine: str (normalised by EngineRange; else SEPackExtensionInvalidEngine)
  - extends: PackBase (a text or a mapping; an invalid one raises SEPackExtensionInvalidExtends from the PackBase error)
  - base: Optional[str] = None (the exact version of the base it was last merged with, VERSION_PATTERN; else SEPackExtensionInvalidBase)
  - changes: List[LayerChange] = [] (a list; else SEPackExtensionInvalidChanges); @model_validator(mode="after"): two changes with one key raise SEPackExtensionDuplicateChange
  - @field_serializer("extends") gives extends.text, so model_dump(mode="json", by_alias=True) writes extends as "&lt;name>@&lt;range>" and validates back.
  - def with_base(self, version: str) -> PackExtension: a copy whose base is version.
  - def without(self, key: str, setting: Optional[str] = None) -> PackExtension: a copy without the change of key, or, when setting is given and that change is a CHANGE or an APPEND, without that one field (the change dropped once no field is left); an equal copy when no change has the key.
Module hscaffold.model.engine.managed.layer.extension.exception (from extension/exception/pack_extension_exceptions.py): SEInvalidPackExtensionException(SEInvalidModelException), then SEPackExtensionDuplicateChange, SEPackExtensionInvalidBase, SEPackExtensionInvalidChanges, SEPackExtensionInvalidEngine, SEPackExtensionInvalidExtends, SEPackExtensionInvalidName, SEPackExtensionInvalidVersion.

### <a id="k02"></a>K02: Tests: the merge models (PackItem, PackOverlap, PackMerge, LayerPolicy)

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K17](#k17) |

**Files** (only this task may change them in its wave):

- `tests/model/engine/managed/layer/item/test_item.py`
- `tests/model/engine/managed/layer/overlap/test_overlap.py`
- `tests/model/engine/managed/layer/merge/test_merge.py`
- `tests/model/engine/managed/layer/policy/test_policy.py`

**Done when:** `uv run ruff check tests/model/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/model/engine/managed/layer/item tests/model/engine/managed/layer/overlap tests/model/engine/managed/layer/merge tests/model/engine/managed/layer/policy` fails only because the modules of the interface are missing.

**Brief:**

Write the failing tests of the models the layering works on: PackItem (one keyed item of a pack), PackOverlap (a change of the extension and of the base on one setting), PackMerge (a three-way merge's result) and LayerPolicy (what an extension of a kind may change). Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5, BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Follow AGENT.md, Tests: one `Test<Model>` class per file with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, specific exceptions), test_rejects_unknown_keys and test_round_trip; no mocks, no `__init__.py`. Also cover PackMerge refusing two items with one key and `clean`, and LayerPolicy.allows. LayerOperation comes from hscaffold.model.engine.managed.layer.enums (values add, append, change, off, remove, replace). The modules do not exist yet.

Interface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra="forbid", frozen=True), every field with Field(description=...), validators validate_&lt;field> with mode="before" raising their own SEInvalidModelException subclass built with (cause: str, action: str). LayerOperation is the StrEnum of hscaffold.model.engine.managed.layer.enums (ADD "add", APPEND "append", CHANGE "change", OFF "off", REMOVE "remove", REPLACE "replace").

Module hscaffold.model.engine.managed.layer.item.item
- class PackItem(BaseModel): one keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.
  - key: str (stripped, non-empty; else SEPackItemInvalidKey)
  - fields: Dict[str, JsonValue] (a mapping with str keys; else SEPackItemInvalidFields)
  - origin: str (the name of the pack that set the item, stripped, non-empty; else SEPackItemInvalidOrigin)
Module hscaffold.model.engine.managed.layer.item.exception (from item/exception/pack_item_exceptions.py): SEInvalidPackItemException(SEInvalidModelException), then SEPackItemInvalidFields, SEPackItemInvalidKey, SEPackItemInvalidOrigin.

Module hscaffold.model.engine.managed.layer.overlap.overlap
- class PackOverlap(BaseModel): a change of the extension and a change of the base on one setting of one item.
  - WHOLE: ClassVar[str] = "*" (the setting of an overlap on the whole item)
  - key: str (stripped, non-empty; else SEPackOverlapInvalidKey)
  - setting: str (a field name or WHOLE, stripped, non-empty; else SEPackOverlapInvalidSetting)
  - base: JsonValue = None (the value in the base the extension was made against)
  - extension: JsonValue = None (the extension's value)
  - offered: JsonValue = None (the new base's value)
Module hscaffold.model.engine.managed.layer.overlap.exception (from overlap/exception/pack_overlap_exceptions.py): SEInvalidPackOverlapException(SEInvalidModelException), then SEPackOverlapInvalidKey, SEPackOverlapInvalidSetting.

Module hscaffold.model.engine.managed.layer.merge.merge
- class PackMerge(BaseModel): the result of a three-way merge.
  - items: List[PackItem] (a list; else SEPackMergeInvalidItems); @model_validator(mode="after"): two items with one key raise SEPackMergeDuplicateItem
  - overlaps: List[PackOverlap] = [] (a list; else SEPackMergeInvalidOverlaps)
  - @property clean -> bool: True when overlaps is empty.
Module hscaffold.model.engine.managed.layer.merge.exception (from merge/exception/pack_merge_exceptions.py): SEInvalidPackMergeException(SEInvalidModelException), then SEPackMergeDuplicateItem, SEPackMergeInvalidItems, SEPackMergeInvalidOverlaps.

Module hscaffold.model.engine.managed.layer.policy.policy
- class LayerPolicy(BaseModel): what an extension of one kind of pack may change.
  - operations: List[LayerOperation] (a non-empty list of members or values; else SELayerPolicyInvalidOperations)
  - settings: List[str] = [] (the fields a CHANGE may set, empty for any; a list of non-empty str, else SELayerPolicyInvalidSettings)
  - appendable: List[str] = [] (the fields an APPEND may extend; else SELayerPolicyInvalidAppendable)
  - protected: List[str] = [] (the keys no REMOVE, OFF or REPLACE may touch, the person's controls; else SELayerPolicyInvalidProtected)
  - def allows(self, operation: LayerOperation) -> bool: whether operations holds it.
Module hscaffold.model.engine.managed.layer.policy.exception (from policy/exception/layer_policy_exceptions.py): SEInvalidLayerPolicyException(SEInvalidModelException), then SELayerPolicyInvalidAppendable, SELayerPolicyInvalidOperations, SELayerPolicyInvalidProtected, SELayerPolicyInvalidSettings.

### <a id="k03"></a>K03: Tests: the base in the pin and extends in the pack manifest

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K18](#k18) |

**Files** (only this task may change them in its wave):

- `tests/model/extension/registry/source/pin/test_pin.py`
- `tests/model/extension/registry/source/manifest/test_manifest.py`

**Done when:** `uv run ruff check tests/model/extension/registry/source` passes, and `uv run pytest tests/model/extension/registry/source/pin tests/model/extension/registry/source/manifest` fails only on the new cases, for want of the new fields and exceptions.

**Brief:**

Extend the existing TestPackPin and TestPackManifest classes with the new fields. A pin gets `base`, the base and version an extension was merged with, such as `default@1.4.0`. A manifest gets `extends`, the base a fetched pack extends. Add cases to the six model tests: a valid base, a base that is a range or has no `@` refused with SEPackPinInvalidBase, a pin without base dumping no `base` key (an older lock stays valid), extends normalised and parsed by `base()`, and an invalid extends refused with SEPackManifestInvalidExtends. Specifications: E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), field `base`; REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criterion 5; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) for the unchanged older files. Keep every existing test as it is. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): hscaffold.model.extension.registry.source.pin.pin.PackPin keeps every field and behaviour of T9.41, plus:
  - BASE_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$"
  - base: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): for a pack that extends another, "&lt;base name>@&lt;exact version>" it was merged with (E-F3-04), such as "default@1.4.0". validate_base (mode="before"): None stays None; a str is stripped and must match BASE_PATTERN; any other value raises SEPackPinInvalidBase.
hscaffold.model.extension.registry.source.pin.exception re-exports, in its sorted __all__, the new SEPackPinInvalidBase(SEInvalidPackPinException), defined in pin/exception/pack_pin_exceptions.py.

hscaffold.model.extension.registry.source.manifest.manifest.PackManifest keeps every field and behaviour of T9.41, plus:
  - extends: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): the base "&lt;name>@&lt;range>" of a pack that extends another. validate_extends (mode="before"): None stays None; otherwise PackBase.model_validate(value).text (PackBase of hscaffold.model.engine.managed.layer.base.base, which splits "&lt;name>@&lt;range>" and normalises the range with EngineRange); an invalid value raises SEPackManifestInvalidExtends from the PackBase error.
  - def base(self) -> Optional[PackBase]: the parsed base, None when extends is None.
hscaffold.model.extension.registry.source.manifest.exception re-exports, in its sorted __all__, the new SEPackManifestInvalidExtends(SEInvalidPackManifestException), defined in manifest/exception/pack_manifest_exceptions.py.

### <a id="k04"></a>K04: Tests: PackSource records the base of a fetched extension, and the lock keeps it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `tests/extension/registry/source/source/test_base.py`
- `tests/extension/registry/source/source/conftest.py`
- `tests/extension/registry/source/lock/test_file.py`
- `tests/extension/registry/source/exception/test_pack_source_errors.py`

**Done when:** `uv run ruff check tests/extension/registry/source` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/extension/registry/source/source tests/extension/registry/source/lock tests/extension/registry/source/exception` fails only on the new cases, for want of the interface.

**Brief:**

Write failing tests for criterion 5 of REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md): when an extension is pinned, the lock records its base and that base's version, as E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) states. In tests/extension/registry/source/source/test_base.py (one TestPackSourceBase class), use local Git packs like the ones the existing tests build. Read tests/extension/registry/source/conftest.py and local_source.py and import them by full path, without changing them; put any fixture of your own in source/conftest.py. Cover: a pack whose `hscaffold-pack.yaml` declares `extends: <base>@<range>` previewed while its base is pinned in range, giving pin.base `<base>@<pinned version>`; install writing that base to hscaffold.lock; a base not pinned, or pinned outside the range, raising SEPackSourceBaseError with the checkout removed; a manifest without extends giving base None. Run coroutines through asyncio.run, as AGENT.md requires (no async test). In lock/test_file.py, add a round trip of a pin with base: `base: <name>@<version>` among the sorted keys, and no key when it is None. In exception/test_pack_source_errors.py, add the new error to the family. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md): use Path, not string paths.

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors adds class SEPackSourceBaseError(SEPackSourceError), built with (cause: str, action: str), re-exported by hscaffold.extension.registry.source.exception in its sorted __all__.
hscaffold.extension.registry.source.source.PackSource keeps the signatures of T9.41:
  - async def preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: when the checkout's manifest names a base (PackManifest.base() returns a PackBase with name and range, and contains(version) -> bool), preview.pin.base is f"{base.name}@{pinned.version}", where pinned is the lock's pin of the same kind and the base's name. It raises SEPackSourceBaseError, logged at ERROR with the checkout discarded, when the base is not pinned or base.contains(pinned.version) is False. A manifest with no extends gives pin.base None, as before.
  - def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin: the pin written to hscaffold.lock keeps preview.pin.base.
hscaffold.extension.registry.source.lock.lock.PackLockFile keeps its signatures: read(root: Path) -> PackLock and render(lock: PackLock) -> str round-trip a pin with base; render writes "base: &lt;name>@&lt;version>" among the sorted keys and leaves it out when it is None.
PackPin (hscaffold.model.extension.registry.source.pin.pin) gains base: Optional[str] ("&lt;name>@&lt;exact version>", None by default), and PackManifest (hscaffold.model.extension.registry.source.manifest.manifest) gains extends: Optional[str] ("&lt;name>@&lt;range>") with def base(self) -> Optional[PackBase].

### <a id="k05"></a>K05: Tests: the layering errors and the chain of extensions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K20](#k20) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/layer/exception/test_pack_layer_errors.py`
- `tests/engine/managed/layer/chain/test_chain.py`

**Done when:** `uv run ruff check tests/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/engine/managed/layer/exception tests/engine/managed/layer/chain` fails only because the modules are missing.

**Brief:**

Write failing tests for the SEPackLayerError family (each error a subclass of the base, built with cause and action) and for PackChain. PackChain orders a chain of extensions from the deepest base up (REQ-T06-26 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md). Cover: a full pack giving `[name]`; one, two and three extensions in order; a fourth extension refused with SEPackLayerTooDeepError; a loop (a extends b extends a, and a pack that extends itself) refused with SEPackLayerLoopError; a base that is no key refused with SEPackLayerBaseMissingError. Use pytest.mark.parametrize for the cases of one behaviour. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Module hscaffold.engine.managed.layer.exception (re-exports in a sorted __all__) from engine/managed/layer/exception/pack_layer_errors.py:
  class SEPackLayerError(SEError) (SEError of hscaffold.core.exception), built with (cause: str, action: str); then its subclasses: SEPackLayerBaseMissingError (a base names no pack known), SEPackLayerBaseRangeError (the base's version is outside the range of extends), SEPackLayerChangeError (a change the kind does not allow, or that does not apply), SEPackLayerControlError (a change that removes or weakens a control of the person, BR-F5-12, or widens the read-only tools of the planner or the reviewer), SEPackLayerLoopError (a chain that comes back to a pack), SEPackLayerTooDeepError (a chain longer than three extensions), SEPackLayerUnreadableError (an extension file that cannot be read, is not UTF-8 or is not YAML).
Module hscaffold.engine.managed.layer.chain.chain
  class PackChain:
    DEPTH_MAX: ClassVar[int] = 3
    def __init__(self, logger: Optional[Logger] = None) -> None
    def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]
      bases maps each pack known to the key of the pack it extends, None for a full pack. Returns the keys from the deepest base (a full pack) up to name, [name] for a full pack. Raises SEPackLayerBaseMissingError when name or a base is no key of bases, SEPackLayerLoopError when a key comes back, SEPackLayerTooDeepError when more than DEPTH_MAX extensions lie above the full pack. Logs at ERROR before each raise and at DEBUG the chain found.

### <a id="k06"></a>K06: Tests: applying an extension and the three-way merge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K21](#k21) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/layer/application/test_application.py`
- `tests/engine/managed/layer/merge/test_merge.py`

**Done when:** `uv run ruff check tests/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/engine/managed/layer/application tests/engine/managed/layer/merge` fails only because the modules are missing.

**Brief:**

Write failing tests for LayerApplication, which applies an extension's changes to a base's items, and ThreeWayPackMerge, which merges the base the extension was made against, the extension and a newer base. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5; BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): changes that do not overlap both survive, and an overlap is asked about, "keep the extension's" first; BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Build the items, policies and extensions with the models of the interface. Application: cover each operation, the origins, and each refusal. Merge: build a base at two versions and an extension. Cover: a change of the base and a change of the extension on different items or fields both surviving with `clean` True; each kind of overlap reported with its base, extension and offered values; the items keeping the extension's values; settle with keep-extension and take-base; a wrong number of choices refused. Follow AGENT.md, Tests (no mocks).

Interface (the tests and the code meet on it): Uses, from hscaffold.model.engine.managed.layer: item.item.PackItem(key: str, fields: Dict[str, JsonValue], origin: str); merge.merge.PackMerge(items: List[PackItem], overlaps: List[PackOverlap] = [], property clean -> bool); overlap.overlap.PackOverlap(key: str, setting: str, base: JsonValue = None, extension: JsonValue = None, offered: JsonValue = None, WHOLE: ClassVar[str] = "*"); policy.policy.LayerPolicy(operations: List[LayerOperation], settings: List[str] = [], appendable: List[str] = [], protected: List[str] = [], allows(operation) -> bool); change.change.LayerChange(operation, key, after: Optional[str] = None, fields: Dict[str, JsonValue] = {}, reason: Optional[str] = None); extension.extension.PackExtension(name, version, engine, extends: PackBase given as "&lt;name>@&lt;range>", base: Optional[str] = None, changes: List[LayerChange] = [], with_base(version) -> PackExtension, without(key, setting=None) -> PackExtension); enums.LayerOperation (ADD, APPEND, CHANGE, OFF, REMOVE, REPLACE) and enums.OverlapChoice (KEEP_EXTENSION "keep-extension", TAKE_BASE "take-base"). Errors SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception (subclasses of SEPackLayerError(SEError)).

Module hscaffold.engine.managed.layer.application.application
  class LayerApplication:
    APPEND_SEPARATOR: ClassVar[str] = "\n\n"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]
      Applies extension.changes in order to a copy of base. Each item it adds or touches gets origin = extension.name, and the others keep theirs:
      - ADD: a new PackItem(key, fields), right after the item `after`, or at the end when after is None.
      - REPLACE: the item's fields become change.fields.
      - CHANGE: the item's fields are updated with change.fields.
      - APPEND: each field becomes the base's string + APPEND_SEPARATOR + the change's string.
      - REMOVE and OFF: the item is dropped.
      Raises SEPackLayerChangeError for: an operation policy does not allow; an ADD of a key base holds; another operation on a key base lacks; an `after` base lacks; a CHANGE field outside policy.settings (when settings is non-empty); an APPEND field outside policy.appendable, or whose base value is not a str. Raises SEPackLayerControlError for a REMOVE, OFF or REPLACE of a key in policy.protected.
Module hscaffold.engine.managed.layer.merge.merge
  class ThreeWayPackMerge:
    def __init__(self, application: Optional[LayerApplication] = None, logger: Optional[Logger] = None) -> None
    def merge(self, ancestor: Sequence[PackItem], extension: PackExtension, offered: Sequence[PackItem], policy: LayerPolicy) -> PackMerge
      ancestor is the base the extension was made against, and offered is the new base. Overlaps come in the order of the changes:
      - CHANGE or APPEND: one PackOverlap(key, setting=&lt;field>, base=&lt;ancestor value>, extension=&lt;change value>, offered=&lt;offered value>) per field whose value in ancestor differs from offered's, or when offered lacks the key.
      - REPLACE, REMOVE or OFF: one PackOverlap(setting=PackOverlap.WHOLE) when the ancestor item's fields differ from the offered item's, or offered lacks it.
      - ADD: one PackOverlap(setting=PackOverlap.WHOLE) when offered already holds the key, or lacks the `after`.
      items: the extension applied on offered, every overlap kept as the extension's ("keep the extension's" comes first). A change that no longer applies (its key or `after` gone from offered) is left out of items. A change of the base and a change of the extension that do not overlap both survive; with no overlap, PackMerge.clean is True.
    def settle(self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str) -> PackExtension
      The extension to write after the person's answers, one choice per overlap, in order. KEEP_EXTENSION keeps the change. TAKE_BASE drops it: extension.without(key) for a WHOLE overlap, extension.without(key, setting) otherwise. The result's base is version (with_base). Raises SEPackLayerChangeError when len(choices) != len(merge.overlaps).

### <a id="k07"></a>K07: Tests: the PackLayering base and the workflow pack layering

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K22](#k22) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/layer/test_base.py`
- `tests/engine/managed/layer/stand_in_layering.py`
- `tests/engine/managed/layer/workflow/test_workflow.py`

**Done when:** `uv run ruff check tests/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/engine/managed/layer/test_base.py tests/engine/managed/layer/workflow` fails only because the modules are missing.

**Brief:**

Write failing tests for the generic PackLayering base and for WorkflowPackLayering, which turns a WorkflowPack into items and back and keeps the person's controls. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 and 8; BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), the resolved pack validated whole. In stand_in_layering.py, write a small concrete subclass of PackLayering (one class, its own file) for test_base.py to drive layered, apply and merge. In test_workflow.py, read the shipped `default` pack with WorkflowPackFile() (hscaffold.engine.orchestrator.pack.file.file). Cover: adding a step after another; replacing a step by its name; changing a step's tier, reasoning, limits, lenses and rounds; removing a non-control step; refusing a change of `tools` (not a setting) with SEPackLayerChangeError; refusing the removal or replacement of a stop-for-person, run-gate or commit-and-publish step with SEPackLayerControlError; refusing a pack that loses the plan's approval through moved steps with SEPackLayerControlError; checking that the items' origins name the pack that set each step. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Built on: PackItem(key, fields: Dict[str, JsonValue], origin), PackMerge(items, overlaps, clean), LayerPolicy(operations, settings, appendable, protected), PackExtension(name, version, engine, extends, base, changes) and LayerOperation of hscaffold.model.engine.managed.layer (item.item, merge.merge, policy.policy, extension.extension, enums); LayerApplication.apply(base, extension, policy) -> List[PackItem] of hscaffold.engine.managed.layer.application.application; ThreeWayPackMerge.merge(ancestor, extension, offered, policy) -> PackMerge of hscaffold.engine.managed.layer.merge.merge; SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception.

Module hscaffold.engine.managed.layer.base
  PackT = TypeVar("PackT")
  class PackLayering(ABC, Generic[PackT]): the layering of one kind of pack.
    def __init__(self, logger: Optional[Logger] = None) -> None: stores self.application = LayerApplication(), self.merger = ThreeWayPackMerge() and self.logger.
    @abstractmethod def items(self, pack: PackT, origin: str) -> List[PackItem]
    @abstractmethod def policy(self, base: Sequence[PackItem]) -> LayerPolicy
    @abstractmethod def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT
    def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]: applies each extension in order, from the deepest up, each with the policy of the items it applies to.
    def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT: pack(extensions[-1], layered(items(base, origin), extensions)); raises SEPackLayerChangeError when extensions is empty.
    def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge: self.merger.merge(items(ancestor, origin), extension, items(offered, origin), policy(items(offered, origin))).
Module hscaffold.engine.managed.layer.workflow.workflow
  class WorkflowPackLayering(PackLayering[WorkflowPack]) (WorkflowPack of hscaffold.model.engine.orchestrator.pack.pack, StepKind of hscaffold.model.engine.orchestrator.pack.enums):
    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.CHANGE, LayerOperation.REMOVE)
    SETTINGS: ClassVar[Tuple[str, ...]] = ("agent-kind", "tier", "reasoning", "max-turns", "max-agents", "timeout-s", "lenses", "rounds")
    CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.STOP_FOR_PERSON, StepKind.RUN_GATE, StepKind.COMMIT_AND_PUBLISH)
    def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]: key = step.name, fields = step.model_dump(mode="json", by_alias=True, exclude_none=True), in step order.
    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS and SETTINGS, no appendable field, and protected = the keys of the items whose "kind" field is the value of one of CONTROL_KINDS.
    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack: WorkflowPack.model_validate({"name": extension.name, "version": extension.version, "engine": extension.engine, "steps": [item.fields for item in items]}). A SEWorkflowPackRemovesControl (hscaffold.model.engine.orchestrator.pack.exception) raises SEPackLayerControlError from it; any other SEInvalidModelException or pydantic ValidationError raises SEPackLayerChangeError.

### <a id="k08"></a>K08: Tests: the agent pack layering

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K23](#k23) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/layer/agent/test_agent.py`

**Done when:** `uv run ruff check tests/engine/managed/layer/agent` passes and `uv run pytest tests/engine/managed/layer/agent` fails only because the module is missing.

**Brief:**

Write failing tests for AgentPackLayering (REQ-T06-26 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; REQ-T05-15, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md). An agent extension may add a kind, or change a kind's description, tools, tier or instructions, replacing the instructions or appending to them. The read-only tools of the planner and the reviewer cannot be widened. Build the base AgentPack from the shipped one with AgentPackFile().read() (hscaffold.core.agent.pack.pack). Cover: each allowed change and its origin; an append joined by a blank line; an append to description refused; replace, remove and off refused with SEPackLayerChangeError; a write tool given to the planner or the reviewer refused with SEPackLayerControlError; a merge of two versions of a base where a non-overlapping change survives and an overlapping one is reported. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT (SEPackLayerChangeError when extensions is empty), merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge. Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange and LayerOperation of hscaffold.model.engine.managed.layer; LayerApplication joins an APPEND with "\n\n" and refuses an operation the policy does not allow, or an APPEND field outside policy.appendable, with SEPackLayerChangeError (hscaffold.engine.managed.layer.exception).

Module hscaffold.engine.managed.layer.agent.agent
  class AgentPackLayering(PackLayering[AgentPack]) (AgentPack of hscaffold.model.core.agent.pack.pack, AgentDefinition of hscaffold.model.core.agent.definition.definition):
    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.CHANGE, LayerOperation.APPEND)
    SETTINGS: ClassVar[Tuple[str, ...]] = ("description", "tools", "tier", "instructions")
    APPENDABLE: ClassVar[Tuple[str, ...]] = ("instructions",)
    def items(self, pack: AgentPack, origin: str) -> List[PackItem]: key = definition.kind.value, fields = definition.model_dump(mode="json", by_alias=True), in pack order.
    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS, SETTINGS, APPENDABLE, and no protected key.
    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack: AgentPack.model_validate({"name": extension.name, "agents": [item.fields for item in items]}). A definition of a kind in AgentDefinition.READ_ONLY_KINDS (planner, reviewer) whose tools hold one outside AgentDefinition.READING_TOOLS raises SEPackLayerControlError before the model is built; any other SEInvalidModelException or ValidationError raises SEPackLayerChangeError.

### <a id="k09"></a>K09: Tests: the rule pack layering

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K24](#k24) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/layer/rule/test_rule.py`

**Done when:** `uv run ruff check tests/engine/managed/layer/rule` passes and `uv run pytest tests/engine/managed/layer/rule` fails only because the module is missing.

**Brief:**

Write failing tests for RulePackLayering (REQ-T06-26 criterion 4, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F7-09, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md; E-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). A rule pack extension may add rules, replace a base rule by its ID, or turn a base rule off with its reason. Build RulePackRule values with hscaffold.model.module.rule.pack.rule.rule.RulePackRule, as the existing tests of tests/model/module/rule/pack/rule/ do (read them, change nothing there). Cover: an added rule; a replaced rule keeping its ID; an off rule dropped and listed by off() with its reason; a change or append refused with SEPackLayerChangeError; a replacing rule whose ID differs from its key refused; a merge where the base changed a rule the extension replaced, reported as a WHOLE overlap. Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT, merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge (overlap setting "*", PackOverlap.WHOLE, for a REPLACE or OFF whose base item changed). Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange (operation, key, fields, reason) and LayerOperation of hscaffold.model.engine.managed.layer; SEPackLayerChangeError of hscaffold.engine.managed.layer.exception.

Module hscaffold.engine.managed.layer.rule.rule
  class RulePackLayering(PackLayering[List[RulePackRule]]) (RulePackRule of hscaffold.model.module.rule.pack.rule.rule, with its property id; RuleOff(rule: str, reason: str) of hscaffold.model.module.rule.pack.off.off):
    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.OFF)
    def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]: key = rule.id, fields = rule.model_dump(mode="json", by_alias=True), in order.
    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS only, no setting, no protected key.
    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]: RulePackRule.model_validate(item.fields) for each item. An invalid rule, or a rule whose id differs from its item's key, raises SEPackLayerChangeError.
    def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]: each OFF change of the extensions, in order, as RuleOff(rule=change.key, reason=change.reason).

### <a id="k10"></a>K10: Tests: the team's agent packs resolved by AgentPackResolver

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K25](#k25) |

**Files** (only this task may change them in its wave):

- `tests/engine/managed/agent/agent/test_team.py`
- `tests/engine/managed/agent/agent/conftest.py`

**Done when:** `uv run ruff check tests/engine/managed/agent` passes and `uv run pytest tests/engine/managed/agent/agent` fails only for want of the interface.

**Brief:**

Write failing tests for the team's own agent packs. They are extensions in `.hscaffold/agent-packs/<name>.yaml`, applied by AgentPackResolver.resolve() over the shipped and pinned packs. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 3 and 8; REQ-T05-15 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md); BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). Read tests/engine/managed/agent/test_agent.py for how a project is built, and change nothing there. In conftest.py, give a tmp project root and a writer of extension files (YAML through yaml.safe_dump, UTF-8, LF). Cover: no team folder, the result unchanged; an extension of default changing a tier and appending to instructions; a chain of two team extensions; a loop, a chain deeper than three, a missing base, and two extensions that are not one chain, each refused with its error; a range that excludes the engine's version refused with SEPackLayerBaseRangeError (pass engine_version); a planner given a write tool refused with SEPackLayerControlError; an unreadable or invalid file refused. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow AGENT.md, Tests.

Interface (the tests and the code meet on it): hscaffold.engine.managed.agent.agent.AgentPackResolver keeps pinned() of T9.44. Its constructor adds engine_version before logger:
  def __init__(self, root: Path, packs: Optional[AgentPackFile] = None, source: Optional[PackSource] = None, store: Optional[PackStore] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None (engine_version: the running engine's version, PackageVersion().read() of hscaffold.core.terminal.version.version when None)
  TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "agent-packs")
  SUFFIX: ClassVar[str] = ".yaml"
  def team_folder(self) -> Path: root / ".hscaffold" / "agent-packs".
  def team(self) -> List[PackExtension]: every &lt;name>.yaml of the team folder read as a PackExtension (hscaffold.model.engine.managed.layer.extension.extension), sorted by name; [] when the folder is missing. Raises SEPackLayerUnreadableError when a file cannot be read, or is not UTF-8 or YAML, and SEPackLayerChangeError when it does not validate or its name is not the file's stem.
  def resolve(self) -> AgentPack: as before, the shipped pack replaced by the pinned ones; then the team extensions applied with AgentPackLayering (hscaffold.engine.managed.layer.agent.agent) apply(resolved, resolved.name, chain) from the deepest base up, ordered by PackChain.order (hscaffold.engine.managed.layer.chain.chain). A base named AgentPack.DEFAULT_NAME ("default") is the pack resolved so far; any other base must be a team extension. With no team extension the result is unchanged. Besides the existing errors it raises, all of hscaffold.engine.managed.layer.exception: SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError (more than three extensions), SEPackLayerControlError, SEPackLayerChangeError (also when the team extensions are not one chain, that is when more than one is extended by none), and SEPackLayerBaseRangeError when the extends range of an extension of default does not hold engine_version.

### <a id="k11"></a>K11: Tests: the resolved workflow pack, the extension merge and the update plan's merges

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K26](#k26) |

**Files** (only this task may change them in its wave):

- `tests/model/module/lifecycle/workflow/resolved/test_resolved.py`
- `tests/model/module/lifecycle/workflow/merge/test_merge.py`
- `tests/model/module/lifecycle/workflow/plan/test_plan.py`

**Done when:** `uv run ruff check tests/model/module/lifecycle/workflow` passes and `uv run pytest tests/model/module/lifecycle/workflow` fails only on the new cases, for want of the interface.

**Brief:**

Write failing tests for ResolvedWorkflowPack (a workflow pack with its chain and the pack that set each step, for `workflow explain`) and ExtensionMerge (one team extension merged with an offered base), and extend TestWorkflowUpdatePlan with `merges` and `overlaps`. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 5, 7 and 8; UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Each new model gets the six model tests of AGENT.md, Tests. Also cover extends_nothing, and origins that miss a step or name an unknown one. Build the WorkflowPack from the shipped `default` with WorkflowPackFile().read("default"). Keep the existing plan tests.

Interface (the tests and the code meet on it): Models: Pydantic v2 BaseModel with ConfigDict(extra="forbid", frozen=True), Field(description=...) on every field, validate_&lt;field> with mode="before".

Module hscaffold.model.module.lifecycle.workflow.resolved.resolved
  class ResolvedWorkflowPack(BaseModel): a workflow pack as it runs, with the packs that made it.
    pack: WorkflowPack (hscaffold.model.engine.orchestrator.pack.pack)
    chain: List[str] (non-empty, each "&lt;name>@&lt;version>", from the deepest base up to the pack itself; else SEResolvedWorkflowPackInvalidChain)
    origins: Dict[str, str] (each step name of pack -> the name of the pack that set it; a step missing or a key that is no step raises SEResolvedWorkflowPackInvalidOrigins in @model_validator(mode="after"))
    @property extends_nothing -> bool: len(chain) == 1.
  hscaffold.model.module.lifecycle.workflow.resolved.exception (from resolved/exception/resolved_workflow_pack_exceptions.py): SEInvalidResolvedWorkflowPackException(SEInvalidModelException), then SEResolvedWorkflowPackInvalidChain, SEResolvedWorkflowPackInvalidOrigins.
Module hscaffold.model.module.lifecycle.workflow.merge.merge
  class ExtensionMerge(BaseModel): one team extension merged three ways with a newer base.
    extension: PackExtension (hscaffold.model.engine.managed.layer.extension.extension; the team extension as it is now)
    version: str (the base version offered, stripped, non-empty; else SEExtensionMergeInvalidVersion)
    merge: PackMerge (hscaffold.model.engine.managed.layer.merge.merge: items, overlaps, clean)
  hscaffold.model.module.lifecycle.workflow.merge.exception (from merge/exception/extension_merge_exceptions.py): SEInvalidExtensionMergeException(SEInvalidModelException), then SEExtensionMergeInvalidVersion.
hscaffold.model.module.lifecycle.workflow.plan.plan.WorkflowUpdatePlan keeps changes, refusals and idle, plus:
  merges: List[ExtensionMerge] = [] (a list; else SEWorkflowUpdatePlanInvalidMerges, added to plan/exception/workflow_update_plan_exceptions.py and the sorted __all__ of plan/exception/__init__.py)
  @property overlaps -> int: the number of overlaps of every merge.

### <a id="k12"></a>K12: Tests: WorkflowExtension reads, resolves and merges the team's workflow extensions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K27](#k27) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/workflow/extension/extension/test_read.py`
- `tests/module/lifecycle/workflow/extension/extension/test_resolve.py`
- `tests/module/lifecycle/workflow/extension/extension/test_merges.py`
- `tests/module/lifecycle/workflow/extension/extension/helpers.py`
- `tests/module/lifecycle/workflow/extension/extension/conftest.py`

**Done when:** `uv run ruff check tests/module/lifecycle/workflow/extension` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/lifecycle/workflow/extension` fails only because the module is missing.

**Brief:**

Write failing tests for WorkflowExtension, the team's workflow extensions in `.hscaffold/workflows/`. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 2, 5, 6, 7 and 8; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md). One Test class per file. test_read: is_extension for an extension, a full copy and a missing file; read refusing an unreadable or invalid file; blank of `default` (no change, the shipped version and engine, extends `default@>=<v>,<<major+1>>`, base `<v>`); render giving the same bytes twice with LF line ends; write. test_resolve: a full copy or a shipped pack giving a chain of one (extends_nothing) with every origin its own name; an extension named `default` that extends `default` resolved on the shipped pack; a chain of two team extensions with each step's origin; a loop, a chain deeper than three and a missing base refused; a range excluding the base's version refused; an extension that removes the plan's approval refused with SEPackLayerControlError. test_merges: pin a workflow pack at two versions in a local Git source, as tests/module/lifecycle/workflow/update/update/conftest.py and helpers.py do (import them by full path, change nothing there), and cover a merge without overlap and one with an overlap, with a catalogue change giving []. Run coroutines through asyncio.run. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): Module hscaffold.module.lifecycle.workflow.extension.extension
  class WorkflowExtension: the team's own workflow extensions (REQ-T06-26).
    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "workflows")
    SUFFIX: ClassVar[str] = ".yaml"
    def __init__(self, root: Path, engine_version: Optional[str] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None (source: PackSource(root, engine_version) of hscaffold.extension.registry.source.source when None)
    def folder(self) -> Path: root / ".hscaffold" / "workflows".
    def path(self, name: str) -> Path: folder() / f"{name}.yaml".
    def is_extension(self, name: str) -> bool: True when the team file exists and is a mapping holding the key PackExtension.KEY ("extends"); False for a full copy or a missing file.
    def read(self, name: str) -> PackExtension: raises SEPackLayerUnreadableError (unreadable, not UTF-8, not YAML) and SEPackLayerChangeError (invalid, or a name other than the file's stem).
    def blank(self, source: str, name: str) -> PackExtension: an extension of the shipped pack source (WorkflowPackFile(version=engine_version).read(source)) with no change: name, the shipped version and engine, extends f"{source}@>={v},&lt;{major + 1}" (v the shipped version, major its first number), base v.
    def render(self, extension: PackExtension) -> bytes: the YAML of extension.model_dump(mode="json", by_alias=True, exclude_none=True), keys in model order, UTF-8 with LF line ends, the same bytes on every system.
    def write(self, extension: PackExtension) -> None: writes path(extension.name) whole, through a temporary file beside it, creating the folder.
    def resolve(self, name: str) -> ResolvedWorkflowPack: a full pack (a team copy, else the shipped pack) gives chain [f"{name}@{version}"] and every origin name. An extension is resolved from the deepest base up, with PackChain (hscaffold.engine.managed.layer.chain.chain) and WorkflowPackLayering (hscaffold.engine.managed.layer.workflow.workflow). The base of an extension is the team file of its name, but when the base has the extension's own name it is the workflow pack pinned in the lock (read from the PackSource store folder of kind workflow), and then the shipped pack. The base's version must lie inside extends (SEPackLayerBaseRangeError). The resolved WorkflowPack passes WorkflowPack's validation, every control included. Raises SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError, SEPackLayerControlError, SEPackLayerChangeError, SEPackLayerUnreadableError (hscaffold.engine.managed.layer.exception), and the WorkflowPackFile errors of a base (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded).
    def extensions_of(self, base: str) -> List[PackExtension]: the team extensions whose extends.name is base, sorted by name.
    def merges(self, change: PackChange) -> List[ExtensionMerge]: for an offered update of a pinned workflow pack (PackChange of hscaffold.model.module.lifecycle.workflow.change.change: preview, current, differences), one ExtensionMerge(extension, version=change.preview.pin.version, merge) per team extension of change.current.name whose extends holds the offered version. ancestor is the pack in the store at the pinned version; offered is WorkflowPackFile(folder=change.preview.checkout, version=engine_version).read(name); merge = WorkflowPackLayering().merge(ancestor, extension, offered, name). Returns [] for a catalogue.
Models used: PackExtension (name, version, engine, extends: PackBase with name, range, text, contains(version), base, changes) of hscaffold.model.engine.managed.layer.extension.extension; ResolvedWorkflowPack (pack, chain, origins, extends_nothing) of hscaffold.model.module.lifecycle.workflow.resolved.resolved; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) of hscaffold.model.engine.managed.layer.merge.merge.

### <a id="k13"></a>K13: Tests: workflow new writes an extension, --copy a copy, check and explain an extension

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K28](#k28) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/workflow/custom/custom/test_new.py`
- `tests/module/lifecycle/workflow/custom/custom/test_check.py`
- `tests/module/lifecycle/workflow/custom/custom/test_explain.py`
- `tests/module/lifecycle/workflow/custom/custom/test_extension.py`
- `tests/module/lifecycle/workflow/diagram/test_diagram.py`

**Done when:** `uv run ruff check tests/module/lifecycle/workflow` passes and `uv run pytest tests/module/lifecycle/workflow/custom tests/module/lifecycle/workflow/diagram` fails only on the new cases, for want of the interface.

**Brief:**

Change the tests of CustomWorkflow and WorkflowDiagram to the new behaviour. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2, 6, 7 and 8; UC-F3-08 A4 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md); BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Cases: `new` (default) writes an extension of the shipped `default` at its version with no change, after approval, and a second run prints "Already up to date."; `new(copy=True)` writes the whole copy as the current tests expect (move today's copy assertions there); `check` of an extension validates the resolved pack, and refuses one that removes the plan's approval with SEPackLayerControlError; `explain` of a copied pack writes "Extends nothing." and the unchanged diagram; `explain` of an extension writes "Extends default@&lt;v>." and the steps it set carry "set by &lt;its name>". test_extension.py (TestCustomWorkflowExtension) holds a copied pack written before this ticket running unchanged through check and explain. In test_diagram.py, add label with an origin and draw with origins, leaving the existing cases untouched. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.custom.custom.CustomWorkflow (constructor unchanged: root, engine_version=None, assume_yes=False, console=None, logger=None):
  def new(self, source: str = "default", name: Optional[str] = None, copy: bool = False) -> ExitCode: copy=True writes the whole copy, as before. Otherwise it writes WorkflowExtension.blank(source, name or source), rendered by WorkflowExtension.render, to WorkflowExtension.path(name), after the same approval (QUESTION, COMMAND). The same bytes already there print "Already up to date." and return SUCCESS; a different file raises SEWorkflowPackExists. FAILURE with no terminal and no --yes.
  def check(self, name: str = "default") -> ExitCode: for an extension (WorkflowExtension.is_extension), it validates the resolved pack (WorkflowExtension.resolve), refuses a provider's word in the extension file's text (WorkflowPackCheck().ensure_text(name, text)) and checks each full pack of the chain as before; a full pack is checked as before. Prints "The workflow pack {name} is valid." and returns SUCCESS. Raises the SEPackLayer* errors of resolve (hscaffold.engine.managed.layer.exception), SEWorkflowPackCheckNotNeutral and the existing errors.
  def explain(self, name: str = "default") -> ExitCode: writes "Extends nothing." for a pack with no extends, else f"Extends {bases}." where bases are the chain entries below the pack, deepest first, joined by ", " (such as "Extends default@1.4.0."); then the lines of WorkflowDiagram.draw(resolved.pack, resolved.origins) for an extension, or WorkflowDiagram.draw(pack) for a full pack.
hscaffold.module.lifecycle.workflow.diagram.diagram.WorkflowDiagram:
  def label(self, step: WorkflowStep, origin: Optional[str] = None) -> str: as before, plus the words f"set by {origin}" when origin is given.
  def draw(self, pack: WorkflowPack, origins: Optional[Mapping[str, str]] = None) -> str: as before; with origins, each step's label names the pack that set it. Without origins the text is byte for byte what it was.
Uses WorkflowExtension (hscaffold.module.lifecycle.workflow.extension.extension): is_extension(name) -> bool, read(name) -> PackExtension, blank(source, name) -> PackExtension, render(extension) -> bytes, path(name) -> Path, resolve(name) -> ResolvedWorkflowPack (pack, chain of "&lt;name>@&lt;version>" deepest first, origins step -> pack name, extends_nothing).

### <a id="k14"></a>K14: Tests: workflow update merges the team's extensions three ways and asks about overlaps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K29](#k29) |

**Files** (only this task may change them in its wave):

- `tests/module/lifecycle/workflow/update/update/extension/test_merge.py`
- `tests/module/lifecycle/workflow/update/update/extension/test_overlap.py`
- `tests/module/lifecycle/workflow/update/update/extension/helpers.py`
- `tests/module/lifecycle/workflow/update/update/extension/conftest.py`
- `tests/module/lifecycle/workflow/preview/test_preview.py`

**Done when:** `uv run ruff check tests/module/lifecycle/workflow` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/lifecycle/workflow/update/update/extension tests/module/lifecycle/workflow/preview` fails only on the new cases, for want of the interface.

**Brief:**

Write failing tests for criteria 5, 6 and 10 of REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) in `workflow update`. Also read BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) and the overlap line of S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md). tests/module/lifecycle/workflow/update/update/ is at the folder limit (5 of 5), so the new tests go in its sub-folder extension/. Import the existing helpers.py and conftest fixtures of update/update/ by full path, without changing them. Build a workflow base pack at two versions in a local Git source, pinned at the first, and a team extension of it. test_merge.py: the non-overlapping changes of the base and of the extension both survive the update, and the extension's `base` is the new version. test_overlap.py: an overlap is asked with "keep-extension" first and as the default; take-base drops the change from the extension; a declined confirmation keeps the old base pinned and the extension unchanged; with --yes, or with no terminal, an overlap writes nothing, returns FAILURE and keeps the old base. Drive the console as the existing update tests do. Run coroutines through asyncio.run. In test_preview.py, add the merge and overlap lines to TestWorkflowUpdatePreview. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.update.update.WorkflowUpdate keeps its constructor (root, engine_version=None, dry_run=False, assume_yes=False, console=None, source=None, logger=None) and adds self.extensions = WorkflowExtension(root, engine_version, source=self.source) and self.merger = ThreeWayPackMerge():
  OVERLAP_QUESTION: ClassVar[str] = "Overlap in {name}, {key} {setting}: which to keep?"
  async def plan(self) -> WorkflowUpdatePlan: as before, and plan.merges holds WorkflowExtension.merges(change) for every workflow change.
  def settle(self, plan: WorkflowUpdatePlan) -> Optional[List[PackExtension]]: asks each overlap of each merge through a ChoicePrompt (hscaffold.core.terminal.prompt.choice.choice: console, question, answer_from, choices, default) whose choices are [OverlapChoice.KEEP_EXTENSION.value, OverlapChoice.TAKE_BASE.value], "keep-extension" first and the default. Returns ThreeWayPackMerge.settle(merge.merge, merge.extension, choices, merge.version) for each merge, or None, asking nothing, when an overlap cannot be asked (assume_yes, or no terminal).
  def apply(self, plan: WorkflowUpdatePlan, extensions: Sequence[PackExtension] = ()) -> List[PackPin]: installs the pins as before, then writes each extension with WorkflowExtension.write. A failed write puts the lock, the store and the extension files back, and the error propagates.
  async def update(self, rollback: Optional[str] = None) -> ExitCode: preview and confirmation as before. When the plan has an overlap and settle gives None, it prints that the overlaps wait for the person, writes nothing and returns ExitCode.FAILURE, so the old base stays pinned. A declined confirmation writes nothing. After the answers it calls apply(plan, extensions), where a clean merge's extension is merge.extension.with_base(merge.version).
hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview.display(plan) prints, after the packs, one line per merge f"{extension.name} extends {extension.extends.name}: merged with {version}, {n} overlaps." and one line per overlap f"? overlap   {extension.name} {key} {setting}: keep the extension's (recommended), take the base's".
Models: WorkflowUpdatePlan (changes, refusals, merges: List[ExtensionMerge], idle, overlaps -> int) of hscaffold.model.module.lifecycle.workflow.plan.plan; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) and PackOverlap (key, setting, base, extension, offered) of hscaffold.model.engine.managed.layer; PackExtension (with_base, without, base) of hscaffold.model.engine.managed.layer.extension.extension; OverlapChoice of hscaffold.model.engine.managed.layer.enums.

### <a id="k15"></a>K15: Tests: hscaffold workflow new --copy

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K30](#k30) |

**Files** (only this task may change them in its wave):

- `tests/command/workflow/test_workflow.py`

**Done when:** `uv run ruff check tests/command/workflow` passes and `uv run pytest tests/command/workflow` fails only on the new cases, for want of the interface.

**Brief:**

Extend the tests of WorkflowCommand: `hscaffold workflow new --from default` now writes an extension, and `--copy` writes the whole copy (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Through Typer's CliRunner, as the existing tests do, cover: `workflow new --from default --yes` writing a file holding `extends: default@`; `workflow new --from default --copy --yes` writing a file with `steps:` and no `extends`; the help of `new` listing `--copy`. Keep the existing cases.

Interface (the tests and the code meet on it): hscaffold.command.workflow.WorkflowCommand (a command class: no logic, it calls a module):
  COPY_HELP: ClassVar[str] = "Write the whole copy of the pack instead of an extension of it."
  NEW_HELP: ClassVar[str] = "Write an extension of a shipped workflow pack into the project, to make your own."
  def new(self, ctx: typer.Context, source: Annotated[str, typer.Option("--from", help=WorkflowCommand.FROM_HELP)] = "default", name: Annotated[Optional[str], typer.Option("--name", help=WorkflowCommand.NAME_HELP)] = None, copy: Annotated[bool, typer.Option("--copy", help=WorkflowCommand.COPY_HELP)] = False, yes: Annotated[bool, typer.Option("--yes", help=WorkflowCommand.YES_HELP)] = False) -> None: calls CustomWorkflow(self._roots().project, assume_yes=yes).new(source, name, copy) and leaves with its code.
CustomWorkflow.new(source: str = "default", name: Optional[str] = None, copy: bool = False) -> ExitCode of hscaffold.module.lifecycle.workflow.custom.custom writes an extension of source (a YAML file with the key extends: "&lt;source>@&lt;range>") or, with copy=True, the whole copy (with steps and no extends), to .hscaffold/workflows/&lt;name>.yaml.

### <a id="k16"></a>K16: Build the extension file models: enums, PackBase, LayerChange, PackExtension

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01) | [K17](#k17), [K18](#k18), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/layer/__init__.py`
- `src/hscaffold/model/engine/managed/layer/enums.py`
- `src/hscaffold/model/engine/managed/layer/base/__init__.py`
- `src/hscaffold/model/engine/managed/layer/base/base.py`
- `src/hscaffold/model/engine/managed/layer/base/exception/__init__.py`
- `src/hscaffold/model/engine/managed/layer/base/exception/pack_base_exceptions.py`
- `src/hscaffold/model/engine/managed/layer/change/__init__.py`
- `src/hscaffold/model/engine/managed/layer/change/change.py`
- `src/hscaffold/model/engine/managed/layer/change/exception/__init__.py`
- `src/hscaffold/model/engine/managed/layer/change/exception/layer_change_exceptions.py`
- `src/hscaffold/model/engine/managed/layer/extension/__init__.py`
- `src/hscaffold/model/engine/managed/layer/extension/extension.py`
- `src/hscaffold/model/engine/managed/layer/extension/exception/__init__.py`
- `src/hscaffold/model/engine/managed/layer/extension/exception/pack_extension_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/managed/layer/test_enums.py tests/model/engine/managed/layer/base tests/model/engine/managed/layer/change tests/model/engine/managed/layer/extension -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Create the models of a layered pack's file in src/hscaffold/model/engine/managed/layer/, so that the tests of K01 pass. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md). Follow AGENT.md, Models (D37): Pydantic models that import only hscaffold.model and hscaffold.core.exception, never log, have no @classmethod, keep their exceptions in exception/&lt;model>_exceptions.py re-exported by a sorted __all__, a Google docstring with Attributes listing every attribute, and messages per the exception-and-log-messages skill ("Invalid &lt;field>: {value!r}." then "Must be ..."). Copy the shape of hscaffold.model.extension.registry.source.manifest.manifest and its exceptions.

Interface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra="forbid", frozen=True), every field with Field(description=...), validators named validate_&lt;field> with mode="before" raising their own exception, built with (cause: str, action: str) as every SEInvalidModelException subclass (hscaffold.core.exception) is.

Module hscaffold.model.engine.managed.layer.enums
- @unique class LayerOperation(StrEnum): ADD = "add", APPEND = "append", CHANGE = "change", OFF = "off", REMOVE = "remove", REPLACE = "replace".
- @unique class OverlapChoice(StrEnum): KEEP_EXTENSION = "keep-extension", TAKE_BASE = "take-base".

Module hscaffold.model.engine.managed.layer.base.base
- class PackBase(BaseModel): the base an extension names, written "&lt;name>@&lt;range>".
  - SEPARATOR: ClassVar[str] = "@"; NAME_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*$"
  - name: str (kebab-case, stripped; else SEPackBaseInvalidName)
  - range: str (normalised as EngineRange(text=value).text of hscaffold.model.extension.registry.source.range.range; an invalid range raises SEPackBaseInvalidRange)
  - @model_validator(mode="before") validate_text: a str is split at its first "@" into name and range; a mapping or a PackBase passes; any other value, or a str with no "@", raises SEPackBaseInvalidText.
  - @property text -> str: f"{name}@{range}".
  - def contains(self, version: str) -> bool: EngineRange(text=self.range).contains(version).
Module hscaffold.model.engine.managed.layer.base.exception (re-exports in a sorted __all__, from base/exception/pack_base_exceptions.py): SEInvalidPackBaseException(SEInvalidModelException), then SEPackBaseInvalidName, SEPackBaseInvalidRange, SEPackBaseInvalidText, each a subclass of SEInvalidPackBaseException.

Module hscaffold.model.engine.managed.layer.change.change
- class LayerChange(BaseModel): one change an extension makes to its base.
  - operation: LayerOperation (a member or its value; else SELayerChangeInvalidOperation)
  - key: str (the step name, agent kind or rule ID changed; stripped, non-empty; else SELayerChangeInvalidKey)
  - after: Optional[str] = None (only for ADD: the key the new item follows, None for the end; set on another operation raises SELayerChangeInvalidAfter)
  - fields: Dict[str, JsonValue] = {} (a mapping with str keys; non-empty for ADD, REPLACE, CHANGE and APPEND, empty for REMOVE and OFF; else SELayerChangeInvalidFields)
  - reason: Optional[str] = None (stripped; required and non-empty for OFF, refused on any other operation: SELayerChangeInvalidReason)
  - the rules across fields are checked in @model_validator(mode="after").
Module hscaffold.model.engine.managed.layer.change.exception (from change/exception/layer_change_exceptions.py): SEInvalidLayerChangeException(SEInvalidModelException), then SELayerChangeInvalidAfter, SELayerChangeInvalidFields, SELayerChangeInvalidKey, SELayerChangeInvalidOperation, SELayerChangeInvalidReason.

Module hscaffold.model.engine.managed.layer.extension.extension
- class PackExtension(BaseModel): a pack that extends another and holds only its changes (REQ-T06-26). model_config also has alias_generator=lambda name: name.replace("_", "-"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True.
  - KEY: ClassVar[str] = "extends"; NAME_PATTERN: ClassVar[str] = r"[a-z0-9]+(-[a-z0-9]+)*"; VERSION_PATTERN: ClassVar[str] = r"\d+(\.\d+)*"
  - name: str (kebab-case; else SEPackExtensionInvalidName)
  - version: str (dotted numbers; else SEPackExtensionInvalidVersion)
  - engine: str (normalised by EngineRange; else SEPackExtensionInvalidEngine)
  - extends: PackBase (a text or a mapping; an invalid one raises SEPackExtensionInvalidExtends from the PackBase error)
  - base: Optional[str] = None (the exact version of the base it was last merged with, VERSION_PATTERN; else SEPackExtensionInvalidBase)
  - changes: List[LayerChange] = [] (a list; else SEPackExtensionInvalidChanges); @model_validator(mode="after"): two changes with one key raise SEPackExtensionDuplicateChange
  - @field_serializer("extends") gives extends.text, so model_dump(mode="json", by_alias=True) writes extends as "&lt;name>@&lt;range>" and validates back.
  - def with_base(self, version: str) -> PackExtension: a copy whose base is version.
  - def without(self, key: str, setting: Optional[str] = None) -> PackExtension: a copy without the change of key, or, when setting is given and that change is a CHANGE or an APPEND, without that one field (the change dropped once no field is left); an equal copy when no change has the key.
Module hscaffold.model.engine.managed.layer.extension.exception (from extension/exception/pack_extension_exceptions.py): SEInvalidPackExtensionException(SEInvalidModelException), then SEPackExtensionDuplicateChange, SEPackExtensionInvalidBase, SEPackExtensionInvalidChanges, SEPackExtensionInvalidEngine, SEPackExtensionInvalidExtends, SEPackExtensionInvalidName, SEPackExtensionInvalidVersion.

### <a id="k20"></a>K20: Build the layering errors and PackChain

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K21](#k21), [K25](#k25), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/layer/__init__.py`
- `src/hscaffold/engine/managed/layer/exception/__init__.py`
- `src/hscaffold/engine/managed/layer/exception/pack_layer_errors.py`
- `src/hscaffold/engine/managed/layer/chain/__init__.py`
- `src/hscaffold/engine/managed/layer/chain/chain.py`

**Done when:** `uv run pytest tests/engine/managed/layer/exception tests/engine/managed/layer/chain -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Create the engine package src/hscaffold/engine/managed/layer/, with the SEPackLayerError family and PackChain, which orders a chain of extensions from the deepest base up and refuses a loop or a chain longer than three (REQ-T06-26 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; D61, docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). The package sits beside the engine's three-way merge of overrides (REQ-T07-07, docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md). Follow AGENT.md (Layers D54: engine imports only engine, extension, core and model; Logging; Messages; Exceptions; banners). The tests are K05's.

Interface (the tests and the code meet on it): Module hscaffold.engine.managed.layer.exception (re-exports in a sorted __all__) from engine/managed/layer/exception/pack_layer_errors.py:
  class SEPackLayerError(SEError) (SEError of hscaffold.core.exception), built with (cause: str, action: str); then its subclasses: SEPackLayerBaseMissingError (a base names no pack known), SEPackLayerBaseRangeError (the base's version is outside the range of extends), SEPackLayerChangeError (a change the kind does not allow, or that does not apply), SEPackLayerControlError (a change that removes or weakens a control of the person, BR-F5-12, or widens the read-only tools of the planner or the reviewer), SEPackLayerLoopError (a chain that comes back to a pack), SEPackLayerTooDeepError (a chain longer than three extensions), SEPackLayerUnreadableError (an extension file that cannot be read, is not UTF-8 or is not YAML).
Module hscaffold.engine.managed.layer.chain.chain
  class PackChain:
    DEPTH_MAX: ClassVar[int] = 3
    def __init__(self, logger: Optional[Logger] = None) -> None
    def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]
      bases maps each pack known to the key of the pack it extends, None for a full pack. Returns the keys from the deepest base (a full pack) up to name, [name] for a full pack. Raises SEPackLayerBaseMissingError when name or a base is no key of bases, SEPackLayerLoopError when a key comes back, SEPackLayerTooDeepError when more than DEPTH_MAX extensions lie above the full pack. Logs at ERROR before each raise and at DEBUG the chain found.

### <a id="k17"></a>K17: Build the merge models: PackItem, PackOverlap, PackMerge, LayerPolicy

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K02](#k02), [K16](#k16) | [K21](#k21), [K26](#k26), [K32](#k32) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/layer/item/__init__.py`
- `src/hscaffold/model/engine/managed/layer/item/item.py`
- `src/hscaffold/model/engine/managed/layer/item/exception/__init__.py`
- `src/hscaffold/model/engine/managed/layer/item/exception/pack_item_exceptions.py`
- `src/hscaffold/model/engine/managed/layer/overlap/__init__.py`
- `src/hscaffold/model/engine/managed/layer/overlap/overlap.py`
- `src/hscaffold/model/engine/managed/layer/overlap/exception/__init__.py`
- `src/hscaffold/model/engine/managed/layer/overlap/exception/pack_overlap_exceptions.py`
- `src/hscaffold/model/engine/managed/layer/merge/__init__.py`
- `src/hscaffold/model/engine/managed/layer/merge/merge.py`
- `src/hscaffold/model/engine/managed/layer/merge/exception/__init__.py`
- `src/hscaffold/model/engine/managed/layer/merge/exception/pack_merge_exceptions.py`
- `src/hscaffold/model/engine/managed/layer/policy/__init__.py`
- `src/hscaffold/model/engine/managed/layer/policy/policy.py`
- `src/hscaffold/model/engine/managed/layer/policy/exception/__init__.py`
- `src/hscaffold/model/engine/managed/layer/policy/exception/layer_policy_exceptions.py`

**Done when:** `uv run pytest tests/model/engine/managed/layer -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Create the models the layering works on in src/hscaffold/model/engine/managed/layer/ (item/, overlap/, merge/, policy/), so that the tests of K02 pass. K16 created the package's `__init__.py` and enums.py: leave them as they are. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Follow AGENT.md, Models (D37) and Exceptions: no logging, no @classmethod, grouped exception files with a sorted __all__, complete Google docstrings.

Interface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra="forbid", frozen=True), every field with Field(description=...), validators validate_&lt;field> with mode="before" raising their own SEInvalidModelException subclass built with (cause: str, action: str). LayerOperation is the StrEnum of hscaffold.model.engine.managed.layer.enums (ADD "add", APPEND "append", CHANGE "change", OFF "off", REMOVE "remove", REPLACE "replace").

Module hscaffold.model.engine.managed.layer.item.item
- class PackItem(BaseModel): one keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.
  - key: str (stripped, non-empty; else SEPackItemInvalidKey)
  - fields: Dict[str, JsonValue] (a mapping with str keys; else SEPackItemInvalidFields)
  - origin: str (the name of the pack that set the item, stripped, non-empty; else SEPackItemInvalidOrigin)
Module hscaffold.model.engine.managed.layer.item.exception (from item/exception/pack_item_exceptions.py): SEInvalidPackItemException(SEInvalidModelException), then SEPackItemInvalidFields, SEPackItemInvalidKey, SEPackItemInvalidOrigin.

Module hscaffold.model.engine.managed.layer.overlap.overlap
- class PackOverlap(BaseModel): a change of the extension and a change of the base on one setting of one item.
  - WHOLE: ClassVar[str] = "*" (the setting of an overlap on the whole item)
  - key: str (stripped, non-empty; else SEPackOverlapInvalidKey)
  - setting: str (a field name or WHOLE, stripped, non-empty; else SEPackOverlapInvalidSetting)
  - base: JsonValue = None (the value in the base the extension was made against)
  - extension: JsonValue = None (the extension's value)
  - offered: JsonValue = None (the new base's value)
Module hscaffold.model.engine.managed.layer.overlap.exception (from overlap/exception/pack_overlap_exceptions.py): SEInvalidPackOverlapException(SEInvalidModelException), then SEPackOverlapInvalidKey, SEPackOverlapInvalidSetting.

Module hscaffold.model.engine.managed.layer.merge.merge
- class PackMerge(BaseModel): the result of a three-way merge.
  - items: List[PackItem] (a list; else SEPackMergeInvalidItems); @model_validator(mode="after"): two items with one key raise SEPackMergeDuplicateItem
  - overlaps: List[PackOverlap] = [] (a list; else SEPackMergeInvalidOverlaps)
  - @property clean -> bool: True when overlaps is empty.
Module hscaffold.model.engine.managed.layer.merge.exception (from merge/exception/pack_merge_exceptions.py): SEInvalidPackMergeException(SEInvalidModelException), then SEPackMergeDuplicateItem, SEPackMergeInvalidItems, SEPackMergeInvalidOverlaps.

Module hscaffold.model.engine.managed.layer.policy.policy
- class LayerPolicy(BaseModel): what an extension of one kind of pack may change.
  - operations: List[LayerOperation] (a non-empty list of members or values; else SELayerPolicyInvalidOperations)
  - settings: List[str] = [] (the fields a CHANGE may set, empty for any; a list of non-empty str, else SELayerPolicyInvalidSettings)
  - appendable: List[str] = [] (the fields an APPEND may extend; else SELayerPolicyInvalidAppendable)
  - protected: List[str] = [] (the keys no REMOVE, OFF or REPLACE may touch, the person's controls; else SELayerPolicyInvalidProtected)
  - def allows(self, operation: LayerOperation) -> bool: whether operations holds it.
Module hscaffold.model.engine.managed.layer.policy.exception (from policy/exception/layer_policy_exceptions.py): SEInvalidLayerPolicyException(SEInvalidModelException), then SELayerPolicyInvalidAppendable, SELayerPolicyInvalidOperations, SELayerPolicyInvalidProtected, SELayerPolicyInvalidSettings.

### <a id="k18"></a>K18: Add base to PackPin and extends to PackManifest

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K16](#k16) | [K19](#k19) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/extension/registry/source/pin/pin.py`
- `src/hscaffold/model/extension/registry/source/pin/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/pin/exception/pack_pin_exceptions.py`
- `src/hscaffold/model/extension/registry/source/manifest/manifest.py`
- `src/hscaffold/model/extension/registry/source/manifest/exception/__init__.py`
- `src/hscaffold/model/extension/registry/source/manifest/exception/pack_manifest_exceptions.py`

**Done when:** `uv run pytest tests/model/extension/registry/source -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Add the `base` field of E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) to PackPin, and `extends` to PackManifest, so that a fetched pack can declare its base and its pin can record it (REQ-T06-26 criterion 5, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md). Keep every existing field and behaviour: a lock or a manifest written before stays valid (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Follow AGENT.md, Models and Exceptions: the new exception in its grouped file, sorted by name after the base class, re-exported in the sorted __all__. The tests are K03's.

Interface (the tests and the code meet on it): hscaffold.model.extension.registry.source.pin.pin.PackPin keeps every field and behaviour of T9.41, plus:
  - BASE_PATTERN: ClassVar[str] = r"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$"
  - base: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): for a pack that extends another, "&lt;base name>@&lt;exact version>" it was merged with (E-F3-04), such as "default@1.4.0". validate_base (mode="before"): None stays None; a str is stripped and must match BASE_PATTERN; any other value raises SEPackPinInvalidBase.
hscaffold.model.extension.registry.source.pin.exception re-exports, in its sorted __all__, the new SEPackPinInvalidBase(SEInvalidPackPinException), defined in pin/exception/pack_pin_exceptions.py.

hscaffold.model.extension.registry.source.manifest.manifest.PackManifest keeps every field and behaviour of T9.41, plus:
  - extends: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): the base "&lt;name>@&lt;range>" of a pack that extends another. validate_extends (mode="before"): None stays None; otherwise PackBase.model_validate(value).text (PackBase of hscaffold.model.engine.managed.layer.base.base, which splits "&lt;name>@&lt;range>" and normalises the range with EngineRange); an invalid value raises SEPackManifestInvalidExtends from the PackBase error.
  - def base(self) -> Optional[PackBase]: the parsed base, None when extends is None.
hscaffold.model.extension.registry.source.manifest.exception re-exports, in its sorted __all__, the new SEPackManifestInvalidExtends(SEInvalidPackManifestException), defined in manifest/exception/pack_manifest_exceptions.py.

### <a id="k19"></a>K19: PackSource records the base of a fetched extension in its pin

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K18](#k18) | [K35](#k35) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/source/source.py`
- `src/hscaffold/extension/registry/source/exception/__init__.py`
- `src/hscaffold/extension/registry/source/exception/pack_source_errors.py`
- `src/hscaffold/extension/registry/source/lock/lock.py`

**Done when:** `uv run pytest tests/extension/registry/source -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Make PackSource set `pin.base` when the fetched pack's manifest declares `extends`, and refuse an extension whose base is not pinned or is pinned outside the range, so that the lock records the base beside the extension (REQ-T06-26 criterion 5, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; E-F3-04, docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). The pin is built in `_describe`. Add SEPackSourceBaseError to the family in pack_source_errors.py and to the sorted __all__. PackLockFile should already round-trip the new field: change lock.py only if K04's test shows it does not. Log at ERROR before each raise, discard the checkout on a refusal, and never log a source. Follow AGENT.md (Logging, Messages, Exceptions). Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors adds class SEPackSourceBaseError(SEPackSourceError), built with (cause: str, action: str), re-exported by hscaffold.extension.registry.source.exception in its sorted __all__.
hscaffold.extension.registry.source.source.PackSource keeps the signatures of T9.41:
  - async def preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: when the checkout's manifest names a base (PackManifest.base() returns a PackBase with name and range, and contains(version) -> bool), preview.pin.base is f"{base.name}@{pinned.version}", where pinned is the lock's pin of the same kind and the base's name. It raises SEPackSourceBaseError, logged at ERROR with the checkout discarded, when the base is not pinned or base.contains(pinned.version) is False. A manifest with no extends gives pin.base None, as before.
  - def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin: the pin written to hscaffold.lock keeps preview.pin.base.
hscaffold.extension.registry.source.lock.lock.PackLockFile keeps its signatures: read(root: Path) -> PackLock and render(lock: PackLock) -> str round-trip a pin with base; render writes "base: &lt;name>@&lt;version>" among the sorted keys and leaves it out when it is None.
PackPin (hscaffold.model.extension.registry.source.pin.pin) gains base: Optional[str] ("&lt;name>@&lt;exact version>", None by default), and PackManifest (hscaffold.model.extension.registry.source.manifest.manifest) gains extends: Optional[str] ("&lt;name>@&lt;range>") with def base(self) -> Optional[PackBase].

### <a id="k21"></a>K21: Build LayerApplication and ThreeWayPackMerge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K06](#k06), [K17](#k17), [K20](#k20) | [K22](#k22), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/layer/application/__init__.py`
- `src/hscaffold/engine/managed/layer/application/application.py`
- `src/hscaffold/engine/managed/layer/merge/__init__.py`
- `src/hscaffold/engine/managed/layer/merge/merge.py`

**Done when:** `uv run pytest tests/engine/managed/layer -n 2` passes, except tests/engine/managed/layer/test_base.py and the agent/, rule/ and workflow/ folders that later tasks build, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Build the generic application of an extension's changes and the three-way merge of the base the extension was made against, the extension and a newer base. Changes that do not overlap both survive, and an overlap is reported with "keep the extension's" first. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5; BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md); BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Both classes are pure: they read and write no file. Branch on LayerOperation with match/case. Never log a field's value, only keys and operations. Follow AGENT.md (Logging, Messages, banners). The tests are K06's.

Interface (the tests and the code meet on it): Uses, from hscaffold.model.engine.managed.layer: item.item.PackItem(key: str, fields: Dict[str, JsonValue], origin: str); merge.merge.PackMerge(items: List[PackItem], overlaps: List[PackOverlap] = [], property clean -> bool); overlap.overlap.PackOverlap(key: str, setting: str, base: JsonValue = None, extension: JsonValue = None, offered: JsonValue = None, WHOLE: ClassVar[str] = "*"); policy.policy.LayerPolicy(operations: List[LayerOperation], settings: List[str] = [], appendable: List[str] = [], protected: List[str] = [], allows(operation) -> bool); change.change.LayerChange(operation, key, after: Optional[str] = None, fields: Dict[str, JsonValue] = {}, reason: Optional[str] = None); extension.extension.PackExtension(name, version, engine, extends: PackBase given as "&lt;name>@&lt;range>", base: Optional[str] = None, changes: List[LayerChange] = [], with_base(version) -> PackExtension, without(key, setting=None) -> PackExtension); enums.LayerOperation (ADD, APPEND, CHANGE, OFF, REMOVE, REPLACE) and enums.OverlapChoice (KEEP_EXTENSION "keep-extension", TAKE_BASE "take-base"). Errors SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception (subclasses of SEPackLayerError(SEError)).

Module hscaffold.engine.managed.layer.application.application
  class LayerApplication:
    APPEND_SEPARATOR: ClassVar[str] = "\n\n"
    def __init__(self, logger: Optional[Logger] = None) -> None
    def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]
      Applies extension.changes in order to a copy of base. Each item it adds or touches gets origin = extension.name, and the others keep theirs:
      - ADD: a new PackItem(key, fields), right after the item `after`, or at the end when after is None.
      - REPLACE: the item's fields become change.fields.
      - CHANGE: the item's fields are updated with change.fields.
      - APPEND: each field becomes the base's string + APPEND_SEPARATOR + the change's string.
      - REMOVE and OFF: the item is dropped.
      Raises SEPackLayerChangeError for: an operation policy does not allow; an ADD of a key base holds; another operation on a key base lacks; an `after` base lacks; a CHANGE field outside policy.settings (when settings is non-empty); an APPEND field outside policy.appendable, or whose base value is not a str. Raises SEPackLayerControlError for a REMOVE, OFF or REPLACE of a key in policy.protected.
Module hscaffold.engine.managed.layer.merge.merge
  class ThreeWayPackMerge:
    def __init__(self, application: Optional[LayerApplication] = None, logger: Optional[Logger] = None) -> None
    def merge(self, ancestor: Sequence[PackItem], extension: PackExtension, offered: Sequence[PackItem], policy: LayerPolicy) -> PackMerge
      ancestor is the base the extension was made against, and offered is the new base. Overlaps come in the order of the changes:
      - CHANGE or APPEND: one PackOverlap(key, setting=&lt;field>, base=&lt;ancestor value>, extension=&lt;change value>, offered=&lt;offered value>) per field whose value in ancestor differs from offered's, or when offered lacks the key.
      - REPLACE, REMOVE or OFF: one PackOverlap(setting=PackOverlap.WHOLE) when the ancestor item's fields differ from the offered item's, or offered lacks it.
      - ADD: one PackOverlap(setting=PackOverlap.WHOLE) when offered already holds the key, or lacks the `after`.
      items: the extension applied on offered, every overlap kept as the extension's ("keep the extension's" comes first). A change that no longer applies (its key or `after` gone from offered) is left out of items. A change of the base and a change of the extension that do not overlap both survive; with no overlap, PackMerge.clean is True.
    def settle(self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str) -> PackExtension
      The extension to write after the person's answers, one choice per overlap, in order. KEEP_EXTENSION keeps the change. TAKE_BASE drops it: extension.without(key) for a WHOLE overlap, extension.without(key, setting) otherwise. The result's base is version (with_base). Raises SEPackLayerChangeError when len(choices) != len(merge.overlaps).

### <a id="k26"></a>K26: Build ResolvedWorkflowPack, ExtensionMerge and the plan's merges

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K11](#k11), [K17](#k17) | [K34](#k34), [K27](#k27) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/lifecycle/workflow/resolved/__init__.py`
- `src/hscaffold/model/module/lifecycle/workflow/resolved/resolved.py`
- `src/hscaffold/model/module/lifecycle/workflow/resolved/exception/__init__.py`
- `src/hscaffold/model/module/lifecycle/workflow/resolved/exception/resolved_workflow_pack_exceptions.py`
- `src/hscaffold/model/module/lifecycle/workflow/merge/__init__.py`
- `src/hscaffold/model/module/lifecycle/workflow/merge/merge.py`
- `src/hscaffold/model/module/lifecycle/workflow/merge/exception/__init__.py`
- `src/hscaffold/model/module/lifecycle/workflow/merge/exception/extension_merge_exceptions.py`
- `src/hscaffold/model/module/lifecycle/workflow/plan/plan.py`
- `src/hscaffold/model/module/lifecycle/workflow/plan/exception/__init__.py`
- `src/hscaffold/model/module/lifecycle/workflow/plan/exception/workflow_update_plan_exceptions.py`

**Done when:** `uv run pytest tests/model/module/lifecycle/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Create the models of a resolved workflow pack and of one extension merge, and add `merges` and `overlaps` to WorkflowUpdatePlan. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 5, 7 and 8; UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Follow AGENT.md, Models (D37): imports only from hscaffold.model and hscaffold.core.exception, no logging, grouped exceptions with a sorted __all__. The tests are K11's.

Interface (the tests and the code meet on it): Models: Pydantic v2 BaseModel with ConfigDict(extra="forbid", frozen=True), Field(description=...) on every field, validate_&lt;field> with mode="before".

Module hscaffold.model.module.lifecycle.workflow.resolved.resolved
  class ResolvedWorkflowPack(BaseModel): a workflow pack as it runs, with the packs that made it.
    pack: WorkflowPack (hscaffold.model.engine.orchestrator.pack.pack)
    chain: List[str] (non-empty, each "&lt;name>@&lt;version>", from the deepest base up to the pack itself; else SEResolvedWorkflowPackInvalidChain)
    origins: Dict[str, str] (each step name of pack -> the name of the pack that set it; a step missing or a key that is no step raises SEResolvedWorkflowPackInvalidOrigins in @model_validator(mode="after"))
    @property extends_nothing -> bool: len(chain) == 1.
  hscaffold.model.module.lifecycle.workflow.resolved.exception (from resolved/exception/resolved_workflow_pack_exceptions.py): SEInvalidResolvedWorkflowPackException(SEInvalidModelException), then SEResolvedWorkflowPackInvalidChain, SEResolvedWorkflowPackInvalidOrigins.
Module hscaffold.model.module.lifecycle.workflow.merge.merge
  class ExtensionMerge(BaseModel): one team extension merged three ways with a newer base.
    extension: PackExtension (hscaffold.model.engine.managed.layer.extension.extension; the team extension as it is now)
    version: str (the base version offered, stripped, non-empty; else SEExtensionMergeInvalidVersion)
    merge: PackMerge (hscaffold.model.engine.managed.layer.merge.merge: items, overlaps, clean)
  hscaffold.model.module.lifecycle.workflow.merge.exception (from merge/exception/extension_merge_exceptions.py): SEInvalidExtensionMergeException(SEInvalidModelException), then SEExtensionMergeInvalidVersion.
hscaffold.model.module.lifecycle.workflow.plan.plan.WorkflowUpdatePlan keeps changes, refusals and idle, plus:
  merges: List[ExtensionMerge] = [] (a list; else SEWorkflowUpdatePlanInvalidMerges, added to plan/exception/workflow_update_plan_exceptions.py and the sorted __all__ of plan/exception/__init__.py)
  @property overlaps -> int: the number of overlaps of every merge.

### <a id="k32"></a>K32: README of src/hscaffold/model/engine/managed: the layer models

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 4 | [K16](#k16), [K17](#k17) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/engine/managed/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/managed` prints nothing.

**Brief:**

Update the README of src/hscaffold/model/engine/managed/ with the models of `layer/`: PackBase, LayerChange, PackExtension (the one file format of an extension of any kind, with a YAML example of a workflow extension holding `extends: default@>=1,<2`, `base` and its `changes`), PackItem, PackOverlap, PackMerge, LayerPolicy, and the enums LayerOperation and OverlapChoice. Extend its Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).

### <a id="k22"></a>K22: Build the PackLayering base and WorkflowPackLayering

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K07](#k07), [K21](#k21) | [K23](#k23), [K24](#k24), [K27](#k27), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/layer/base.py`
- `src/hscaffold/engine/managed/layer/workflow/__init__.py`
- `src/hscaffold/engine/managed/layer/workflow/workflow.py`

**Done when:** `uv run pytest tests/engine/managed/layer/test_base.py tests/engine/managed/layer/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Build the generic base of the three kinds of layering, PackLayering[PackT], written once (AGENT.md: similar logic in a generic base), and the workflow pack layering, which keeps every control of the person. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 and 8; BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), the resolved pack validated whole by WorkflowPack. The type variable PackT is the only module-level name besides the class. Follow AGENT.md (Layers, Logging, banners). The tests are K07's.

Interface (the tests and the code meet on it): Built on: PackItem(key, fields: Dict[str, JsonValue], origin), PackMerge(items, overlaps, clean), LayerPolicy(operations, settings, appendable, protected), PackExtension(name, version, engine, extends, base, changes) and LayerOperation of hscaffold.model.engine.managed.layer (item.item, merge.merge, policy.policy, extension.extension, enums); LayerApplication.apply(base, extension, policy) -> List[PackItem] of hscaffold.engine.managed.layer.application.application; ThreeWayPackMerge.merge(ancestor, extension, offered, policy) -> PackMerge of hscaffold.engine.managed.layer.merge.merge; SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception.

Module hscaffold.engine.managed.layer.base
  PackT = TypeVar("PackT")
  class PackLayering(ABC, Generic[PackT]): the layering of one kind of pack.
    def __init__(self, logger: Optional[Logger] = None) -> None: stores self.application = LayerApplication(), self.merger = ThreeWayPackMerge() and self.logger.
    @abstractmethod def items(self, pack: PackT, origin: str) -> List[PackItem]
    @abstractmethod def policy(self, base: Sequence[PackItem]) -> LayerPolicy
    @abstractmethod def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT
    def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]: applies each extension in order, from the deepest up, each with the policy of the items it applies to.
    def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT: pack(extensions[-1], layered(items(base, origin), extensions)); raises SEPackLayerChangeError when extensions is empty.
    def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge: self.merger.merge(items(ancestor, origin), extension, items(offered, origin), policy(items(offered, origin))).
Module hscaffold.engine.managed.layer.workflow.workflow
  class WorkflowPackLayering(PackLayering[WorkflowPack]) (WorkflowPack of hscaffold.model.engine.orchestrator.pack.pack, StepKind of hscaffold.model.engine.orchestrator.pack.enums):
    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.CHANGE, LayerOperation.REMOVE)
    SETTINGS: ClassVar[Tuple[str, ...]] = ("agent-kind", "tier", "reasoning", "max-turns", "max-agents", "timeout-s", "lenses", "rounds")
    CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.STOP_FOR_PERSON, StepKind.RUN_GATE, StepKind.COMMIT_AND_PUBLISH)
    def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]: key = step.name, fields = step.model_dump(mode="json", by_alias=True, exclude_none=True), in step order.
    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS and SETTINGS, no appendable field, and protected = the keys of the items whose "kind" field is the value of one of CONTROL_KINDS.
    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack: WorkflowPack.model_validate({"name": extension.name, "version": extension.version, "engine": extension.engine, "steps": [item.fields for item in items]}). A SEWorkflowPackRemovesControl (hscaffold.model.engine.orchestrator.pack.exception) raises SEPackLayerControlError from it; any other SEInvalidModelException or pydantic ValidationError raises SEPackLayerChangeError.

### <a id="k34"></a>K34: README of src/hscaffold/model/module/lifecycle: the resolved pack and the extension merge

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K26](#k26) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/model/module/lifecycle/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` prints nothing.

**Brief:**

Update the README of src/hscaffold/model/module/lifecycle/ with ResolvedWorkflowPack (chain and origins, extends_nothing), ExtensionMerge, and the `merges` and `overlaps` of WorkflowUpdatePlan. Extend its Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md).

### <a id="k35"></a>K35: README of src/hscaffold/extension/registry: the base of an extension in the lock

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 5 | [K19](#k19) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/extension/registry/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/registry` prints nothing.

**Brief:**

Update the README of src/hscaffold/extension/registry/. Explain that a fetched pack may declare `extends: <pack>@<range>` in its `hscaffold-pack.yaml`, that PackSource refuses it when its base is not pinned or is pinned outside the range (SEPackSourceBaseError), and that the lock records `base: <name>@<version>` beside the extension (E-F3-04). Say that the pack store holds only fetched packs, as the lock lists them. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1 and 5, E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).

### <a id="k23"></a>K23: Build AgentPackLayering

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K08](#k08), [K22](#k22) | [K25](#k25), [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/layer/agent/__init__.py`
- `src/hscaffold/engine/managed/layer/agent/agent.py`

**Done when:** `uv run pytest tests/engine/managed/layer/agent -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Build the agent pack layering (REQ-T06-26 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; REQ-T05-15, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md). An extension may add a kind, or change a kind's description, tools, tier or instructions, replacing them or appending to them. The planner's and the reviewer's read-only tools cannot be widened. It subclasses PackLayering of hscaffold.engine.managed.layer.base. Follow AGENT.md (Layers, Logging, Messages). The tests are K08's.

Interface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT (SEPackLayerChangeError when extensions is empty), merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge. Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange and LayerOperation of hscaffold.model.engine.managed.layer; LayerApplication joins an APPEND with "\n\n" and refuses an operation the policy does not allow, or an APPEND field outside policy.appendable, with SEPackLayerChangeError (hscaffold.engine.managed.layer.exception).

Module hscaffold.engine.managed.layer.agent.agent
  class AgentPackLayering(PackLayering[AgentPack]) (AgentPack of hscaffold.model.core.agent.pack.pack, AgentDefinition of hscaffold.model.core.agent.definition.definition):
    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.CHANGE, LayerOperation.APPEND)
    SETTINGS: ClassVar[Tuple[str, ...]] = ("description", "tools", "tier", "instructions")
    APPENDABLE: ClassVar[Tuple[str, ...]] = ("instructions",)
    def items(self, pack: AgentPack, origin: str) -> List[PackItem]: key = definition.kind.value, fields = definition.model_dump(mode="json", by_alias=True), in pack order.
    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS, SETTINGS, APPENDABLE, and no protected key.
    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack: AgentPack.model_validate({"name": extension.name, "agents": [item.fields for item in items]}). A definition of a kind in AgentDefinition.READ_ONLY_KINDS (planner, reviewer) whose tools hold one outside AgentDefinition.READING_TOOLS raises SEPackLayerControlError before the model is built; any other SEInvalidModelException or ValidationError raises SEPackLayerChangeError.

### <a id="k24"></a>K24: Build RulePackLayering

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K09](#k09), [K22](#k22) | [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/layer/rule/__init__.py`
- `src/hscaffold/engine/managed/layer/rule/rule.py`

**Done when:** `uv run pytest tests/engine/managed/layer/rule -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Build the rule pack layering (REQ-T06-26 criterion 4, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F7-09, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md; E-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). An extension may add rules, replace a base rule by its ID, or turn a base rule off with its reason. It subclasses PackLayering of hscaffold.engine.managed.layer.base. It only reads the rule models of hscaffold.model.module.rule.pack and changes nothing under src/hscaffold/module/rule/ or src/hscaffold/model/module/rule/, whose READMEs other tickets hold. Follow AGENT.md. The tests are K09's.

Interface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT, merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge (overlap setting "*", PackOverlap.WHOLE, for a REPLACE or OFF whose base item changed). Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange (operation, key, fields, reason) and LayerOperation of hscaffold.model.engine.managed.layer; SEPackLayerChangeError of hscaffold.engine.managed.layer.exception.

Module hscaffold.engine.managed.layer.rule.rule
  class RulePackLayering(PackLayering[List[RulePackRule]]) (RulePackRule of hscaffold.model.module.rule.pack.rule.rule, with its property id; RuleOff(rule: str, reason: str) of hscaffold.model.module.rule.pack.off.off):
    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.OFF)
    def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]: key = rule.id, fields = rule.model_dump(mode="json", by_alias=True), in order.
    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS only, no setting, no protected key.
    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]: RulePackRule.model_validate(item.fields) for each item. An invalid rule, or a rule whose id differs from its item's key, raises SEPackLayerChangeError.
    def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]: each OFF change of the extensions, in order, as RuleOff(rule=change.key, reason=change.reason).

### <a id="k27"></a>K27: Build WorkflowExtension: read, resolve and merge the team's workflow extensions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K12](#k12), [K22](#k22), [K26](#k26) | [K28](#k28), [K29](#k29), [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/workflow/extension/__init__.py`
- `src/hscaffold/module/lifecycle/workflow/extension/extension.py`

**Done when:** `uv run pytest tests/module/lifecycle/workflow/extension -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Build WorkflowExtension, the team's own workflow packs in `.hscaffold/workflows/`, which the project versions and changes by pull request (BR-F9-05, docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). A file with `extends` is an extension; a file without is a full copy, which runs unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 2, 5, 6, 7 and 8; UC-F3-08 A4 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md); BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md). Read pinned packs as WorkflowUpdate and PackDifference do (PackSource.pinned(), PackSource.store.folder(kind, name), WorkflowPackFile(folder=...)). Write through a temporary file and os.replace, as CustomWorkflow._write does. Never log a pack's content. Follow AGENT.md (Layers: module imports engine, extension, core and model; Logging; Messages). Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). The tests are K12's.

Interface (the tests and the code meet on it): Module hscaffold.module.lifecycle.workflow.extension.extension
  class WorkflowExtension: the team's own workflow extensions (REQ-T06-26).
    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "workflows")
    SUFFIX: ClassVar[str] = ".yaml"
    def __init__(self, root: Path, engine_version: Optional[str] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None (source: PackSource(root, engine_version) of hscaffold.extension.registry.source.source when None)
    def folder(self) -> Path: root / ".hscaffold" / "workflows".
    def path(self, name: str) -> Path: folder() / f"{name}.yaml".
    def is_extension(self, name: str) -> bool: True when the team file exists and is a mapping holding the key PackExtension.KEY ("extends"); False for a full copy or a missing file.
    def read(self, name: str) -> PackExtension: raises SEPackLayerUnreadableError (unreadable, not UTF-8, not YAML) and SEPackLayerChangeError (invalid, or a name other than the file's stem).
    def blank(self, source: str, name: str) -> PackExtension: an extension of the shipped pack source (WorkflowPackFile(version=engine_version).read(source)) with no change: name, the shipped version and engine, extends f"{source}@>={v},&lt;{major + 1}" (v the shipped version, major its first number), base v.
    def render(self, extension: PackExtension) -> bytes: the YAML of extension.model_dump(mode="json", by_alias=True, exclude_none=True), keys in model order, UTF-8 with LF line ends, the same bytes on every system.
    def write(self, extension: PackExtension) -> None: writes path(extension.name) whole, through a temporary file beside it, creating the folder.
    def resolve(self, name: str) -> ResolvedWorkflowPack: a full pack (a team copy, else the shipped pack) gives chain [f"{name}@{version}"] and every origin name. An extension is resolved from the deepest base up, with PackChain (hscaffold.engine.managed.layer.chain.chain) and WorkflowPackLayering (hscaffold.engine.managed.layer.workflow.workflow). The base of an extension is the team file of its name, but when the base has the extension's own name it is the workflow pack pinned in the lock (read from the PackSource store folder of kind workflow), and then the shipped pack. The base's version must lie inside extends (SEPackLayerBaseRangeError). The resolved WorkflowPack passes WorkflowPack's validation, every control included. Raises SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError, SEPackLayerControlError, SEPackLayerChangeError, SEPackLayerUnreadableError (hscaffold.engine.managed.layer.exception), and the WorkflowPackFile errors of a base (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded).
    def extensions_of(self, base: str) -> List[PackExtension]: the team extensions whose extends.name is base, sorted by name.
    def merges(self, change: PackChange) -> List[ExtensionMerge]: for an offered update of a pinned workflow pack (PackChange of hscaffold.model.module.lifecycle.workflow.change.change: preview, current, differences), one ExtensionMerge(extension, version=change.preview.pin.version, merge) per team extension of change.current.name whose extends holds the offered version. ancestor is the pack in the store at the pinned version; offered is WorkflowPackFile(folder=change.preview.checkout, version=engine_version).read(name); merge = WorkflowPackLayering().merge(ancestor, extension, offered, name). Returns [] for a catalogue.
Models used: PackExtension (name, version, engine, extends: PackBase with name, range, text, contains(version), base, changes) of hscaffold.model.engine.managed.layer.extension.extension; ResolvedWorkflowPack (pack, chain, origins, extends_nothing) of hscaffold.model.module.lifecycle.workflow.resolved.resolved; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) of hscaffold.model.engine.managed.layer.merge.merge.

### <a id="k25"></a>K25: AgentPackResolver applies the team's agent pack extensions

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K10](#k10), [K20](#k20), [K23](#k23) | [K31](#k31) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/agent/agent.py`

**Done when:** `uv run pytest tests/engine/managed/agent tests/engine/managed/render -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Make AgentPackResolver read the team's agent packs from `.hscaffold/agent-packs/<name>.yaml` and apply them over the shipped and pinned packs, from the deepest base up. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 3 and 8; REQ-T05-15 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md); BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). Open files with encoding="utf-8", parse YAML with yaml.safe_load, never log the content of a file, and log at ERROR before each raise. With no team folder, resolve() gives byte for byte what it gave before (D47). Follow AGENT.md. The tests are K10's, and the existing tests/engine/managed/agent/test_agent.py and tests/engine/managed/render/test_render.py keep passing.

Interface (the tests and the code meet on it): hscaffold.engine.managed.agent.agent.AgentPackResolver keeps pinned() of T9.44. Its constructor adds engine_version before logger:
  def __init__(self, root: Path, packs: Optional[AgentPackFile] = None, source: Optional[PackSource] = None, store: Optional[PackStore] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None (engine_version: the running engine's version, PackageVersion().read() of hscaffold.core.terminal.version.version when None)
  TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (".hscaffold", "agent-packs")
  SUFFIX: ClassVar[str] = ".yaml"
  def team_folder(self) -> Path: root / ".hscaffold" / "agent-packs".
  def team(self) -> List[PackExtension]: every &lt;name>.yaml of the team folder read as a PackExtension (hscaffold.model.engine.managed.layer.extension.extension), sorted by name; [] when the folder is missing. Raises SEPackLayerUnreadableError when a file cannot be read, or is not UTF-8 or YAML, and SEPackLayerChangeError when it does not validate or its name is not the file's stem.
  def resolve(self) -> AgentPack: as before, the shipped pack replaced by the pinned ones; then the team extensions applied with AgentPackLayering (hscaffold.engine.managed.layer.agent.agent) apply(resolved, resolved.name, chain) from the deepest base up, ordered by PackChain.order (hscaffold.engine.managed.layer.chain.chain). A base named AgentPack.DEFAULT_NAME ("default") is the pack resolved so far; any other base must be a team extension. With no team extension the result is unchanged. Besides the existing errors it raises, all of hscaffold.engine.managed.layer.exception: SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError (more than three extensions), SEPackLayerControlError, SEPackLayerChangeError (also when the team extensions are not one chain, that is when more than one is extended by none), and SEPackLayerBaseRangeError when the extends range of an extension of default does not hold engine_version.

### <a id="k28"></a>K28: workflow new writes an extension, --copy a copy; check and explain resolve it

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K13](#k13), [K27](#k27) | [K30](#k30), [K33](#k33), [K37](#k37) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/workflow/custom/custom.py`
- `src/hscaffold/module/lifecycle/workflow/diagram/diagram.py`

**Done when:** `uv run pytest tests/module/lifecycle/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Change CustomWorkflow and WorkflowDiagram. `new` now writes an extension with no change at the installed version, and `copy=True` writes the whole copy as before. `check` validates the resolved pack. `explain` says what a pack extends ("Extends nothing." for a copied pack) and names the pack that set each step. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2, 6, 7 and 8; UC-F3-08 A4 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md); BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md); BR-F5-13, through WorkflowPackCheck; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a diagram drawn without origins is byte for byte what it was. Use WorkflowExtension of hscaffold.module.lifecycle.workflow.extension.extension, and change nothing under src/hscaffold/engine/orchestrator/. Follow AGENT.md. The tests are K13's, and every other test under tests/module/lifecycle/workflow keeps passing.

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.custom.custom.CustomWorkflow (constructor unchanged: root, engine_version=None, assume_yes=False, console=None, logger=None):
  def new(self, source: str = "default", name: Optional[str] = None, copy: bool = False) -> ExitCode: copy=True writes the whole copy, as before. Otherwise it writes WorkflowExtension.blank(source, name or source), rendered by WorkflowExtension.render, to WorkflowExtension.path(name), after the same approval (QUESTION, COMMAND). The same bytes already there print "Already up to date." and return SUCCESS; a different file raises SEWorkflowPackExists. FAILURE with no terminal and no --yes.
  def check(self, name: str = "default") -> ExitCode: for an extension (WorkflowExtension.is_extension), it validates the resolved pack (WorkflowExtension.resolve), refuses a provider's word in the extension file's text (WorkflowPackCheck().ensure_text(name, text)) and checks each full pack of the chain as before; a full pack is checked as before. Prints "The workflow pack {name} is valid." and returns SUCCESS. Raises the SEPackLayer* errors of resolve (hscaffold.engine.managed.layer.exception), SEWorkflowPackCheckNotNeutral and the existing errors.
  def explain(self, name: str = "default") -> ExitCode: writes "Extends nothing." for a pack with no extends, else f"Extends {bases}." where bases are the chain entries below the pack, deepest first, joined by ", " (such as "Extends default@1.4.0."); then the lines of WorkflowDiagram.draw(resolved.pack, resolved.origins) for an extension, or WorkflowDiagram.draw(pack) for a full pack.
hscaffold.module.lifecycle.workflow.diagram.diagram.WorkflowDiagram:
  def label(self, step: WorkflowStep, origin: Optional[str] = None) -> str: as before, plus the words f"set by {origin}" when origin is given.
  def draw(self, pack: WorkflowPack, origins: Optional[Mapping[str, str]] = None) -> str: as before; with origins, each step's label names the pack that set it. Without origins the text is byte for byte what it was.
Uses WorkflowExtension (hscaffold.module.lifecycle.workflow.extension.extension): is_extension(name) -> bool, read(name) -> PackExtension, blank(source, name) -> PackExtension, render(extension) -> bytes, path(name) -> Path, resolve(name) -> ResolvedWorkflowPack (pack, chain of "&lt;name>@&lt;version>" deepest first, origins step -> pack name, extends_nothing).

### <a id="k29"></a>K29: workflow update merges the team's extensions three ways and asks about overlaps

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 7 | [K14](#k14), [K27](#k27) | [K33](#k33) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/workflow/update/update.py`
- `src/hscaffold/module/lifecycle/workflow/preview/preview.py`

**Done when:** `uv run pytest tests/module/lifecycle/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Extend `workflow update` to the team's extensions. When a newer version of a pinned workflow pack is offered, each team extension of it is merged three ways and shown in the preview. Each overlap is asked with "keep the extension's" first, and nothing is pinned or written until the person has confirmed and answered every overlap; with --yes or no terminal and an overlap, the old base stays pinned and the exit code is 1. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criterion 5; BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md); BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md); UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) A5 and E4; S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md), its overlap line. A failed write of an extension file restores the lock, the store and the extension files: extend the existing snapshot logic with the extension files' previous bytes. Follow AGENT.md: Logging (never a source or a pack's content), and async methods after the sync ones in each banner. The tests are K14's, and every existing test under tests/module/lifecycle/workflow keeps passing. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).

Interface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.update.update.WorkflowUpdate keeps its constructor (root, engine_version=None, dry_run=False, assume_yes=False, console=None, source=None, logger=None) and adds self.extensions = WorkflowExtension(root, engine_version, source=self.source) and self.merger = ThreeWayPackMerge():
  OVERLAP_QUESTION: ClassVar[str] = "Overlap in {name}, {key} {setting}: which to keep?"
  async def plan(self) -> WorkflowUpdatePlan: as before, and plan.merges holds WorkflowExtension.merges(change) for every workflow change.
  def settle(self, plan: WorkflowUpdatePlan) -> Optional[List[PackExtension]]: asks each overlap of each merge through a ChoicePrompt (hscaffold.core.terminal.prompt.choice.choice: console, question, answer_from, choices, default) whose choices are [OverlapChoice.KEEP_EXTENSION.value, OverlapChoice.TAKE_BASE.value], "keep-extension" first and the default. Returns ThreeWayPackMerge.settle(merge.merge, merge.extension, choices, merge.version) for each merge, or None, asking nothing, when an overlap cannot be asked (assume_yes, or no terminal).
  def apply(self, plan: WorkflowUpdatePlan, extensions: Sequence[PackExtension] = ()) -> List[PackPin]: installs the pins as before, then writes each extension with WorkflowExtension.write. A failed write puts the lock, the store and the extension files back, and the error propagates.
  async def update(self, rollback: Optional[str] = None) -> ExitCode: preview and confirmation as before. When the plan has an overlap and settle gives None, it prints that the overlaps wait for the person, writes nothing and returns ExitCode.FAILURE, so the old base stays pinned. A declined confirmation writes nothing. After the answers it calls apply(plan, extensions), where a clean merge's extension is merge.extension.with_base(merge.version).
hscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview.display(plan) prints, after the packs, one line per merge f"{extension.name} extends {extension.extends.name}: merged with {version}, {n} overlaps." and one line per overlap f"? overlap   {extension.name} {key} {setting}: keep the extension's (recommended), take the base's".
Models: WorkflowUpdatePlan (changes, refusals, merges: List[ExtensionMerge], idle, overlaps -> int) of hscaffold.model.module.lifecycle.workflow.plan.plan; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) and PackOverlap (key, setting, base, extension, offered) of hscaffold.model.engine.managed.layer; PackExtension (with_base, without, base) of hscaffold.model.engine.managed.layer.extension.extension; OverlapChoice of hscaffold.model.engine.managed.layer.enums.

### <a id="k30"></a>K30: Add --copy to hscaffold workflow new

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 8 | [K15](#k15), [K28](#k28) | [K36](#k36), [K37](#k37) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/workflow.py`

**Done when:** `uv run pytest tests/command/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.

**Brief:**

Add the `--copy` option (Proposed) to `hscaffold workflow new`, and say in NEW_HELP that `new` now writes an extension (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). The command class holds no logic (AGENT.md, Reversed: no branch, loop, try, with or comprehension): it calls CustomWorkflow.new. Update the class's Attributes docstring. The tests are K15's.

Interface (the tests and the code meet on it): hscaffold.command.workflow.WorkflowCommand (a command class: no logic, it calls a module):
  COPY_HELP: ClassVar[str] = "Write the whole copy of the pack instead of an extension of it."
  NEW_HELP: ClassVar[str] = "Write an extension of a shipped workflow pack into the project, to make your own."
  def new(self, ctx: typer.Context, source: Annotated[str, typer.Option("--from", help=WorkflowCommand.FROM_HELP)] = "default", name: Annotated[Optional[str], typer.Option("--name", help=WorkflowCommand.NAME_HELP)] = None, copy: Annotated[bool, typer.Option("--copy", help=WorkflowCommand.COPY_HELP)] = False, yes: Annotated[bool, typer.Option("--yes", help=WorkflowCommand.YES_HELP)] = False) -> None: calls CustomWorkflow(self._roots().project, assume_yes=yes).new(source, name, copy) and leaves with its code.
CustomWorkflow.new(source: str = "default", name: Optional[str] = None, copy: bool = False) -> ExitCode of hscaffold.module.lifecycle.workflow.custom.custom writes an extension of source (a YAML file with the key extends: "&lt;source>@&lt;range>") or, with copy=True, the whole copy (with steps and no extends), to .hscaffold/workflows/&lt;name>.yaml.

### <a id="k31"></a>K31: README of src/hscaffold/engine/managed: the layered packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K20](#k20), [K21](#k21), [K22](#k22), [K23](#k23), [K24](#k24), [K25](#k25) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/engine/managed/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed` prints nothing.

**Brief:**

Update the README of src/hscaffold/engine/managed/ to cover the new `layer/` package and the team's agent packs in AgentPackResolver. Explain how an extension of a workflow, agent or rule pack is applied (LayerApplication), how a chain is ordered and limited (PackChain), and how the three-way merge reports overlaps and settles them (ThreeWayPackMerge), with the PackLayering base and its three kinds. Extend the Mermaid diagram with the layering. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md): the root README's shape and prose on how it works. Draw no graph and touch no `.graphify/` folder. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Say that the rule pack layering is not yet called by `rule pack add` or `rule pack update`.

### <a id="k33"></a>K33: README of src/hscaffold/module/lifecycle: team extensions, new, check, explain and update

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 8 | [K27](#k27), [K28](#k28), [K29](#k29) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/lifecycle/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.

**Brief:**

Update the README of src/hscaffold/module/lifecycle/. Cover WorkflowExtension and the folders `.hscaffold/workflows/` and `.hscaffold/agent-packs/` (`rule-packs/` is not read yet). Explain that `workflow new` writes an extension and `--copy` the whole copy, that `workflow check` validates the resolved pack, that `workflow explain` says what a pack extends and who set each step, and how `workflow update` merges extensions three ways, asks about overlaps ("keep the extension's" first) and keeps the old base pinned until the person answers. Replace the sentence that says `new` copies the pack. Extend the Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md).

### <a id="k36"></a>K36: README of src/hscaffold/command: workflow new --copy

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 9 | [K30](#k30) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update the README of src/hscaffold/command/ wherever it describes `hscaffold workflow new`: it now writes an extension of the shipped pack, and `--copy` (Proposed) writes the whole copy (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Change nothing else. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph.

### <a id="k37"></a>K37: Manual page f03-harness-lifecycle: workflow new writes an extension, --copy a copy, explain names the base

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 10 | [K28](#k28), [K30](#k30) | none |

**Files** (only this task may change them in its wave):

- `docs/manual/f03-harness-lifecycle.md`

**Done when:** `uv run pytest tests/layout/documentation/manual -n 2` passes, with test_run.py[f03-harness-lifecycle] and test_coverage.py[hscaffold-workflow-new] among the passing tests.

**Brief:**

Update the user manual page docs/manual/f03-harness-lifecycle.md where it shows `hscaffold workflow new` and `hscaffold workflow explain`, so that it matches what K28 and K30 built (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md): (1) the prose says that `new` now writes an extension of the shipped pack and that `--copy` writes the whole copy, and the page mentions the `--copy` option beside `hscaffold workflow new`, as tests/layout/documentation/manual/help/test_coverage.py requires; (2) every console block shows the real output of its command, run in this ticket's tree: the `$ hscaffold workflow explain` block starts with the line `Extends nothing.` before `flowchart TD`, as tests/layout/documentation/manual/run/test_run.py checks. Run each command shown to copy its output exactly; invent no output. Change nothing else on the page.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests: the extension file models (enums, PackBase, LayerChange, PackExtension)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/managed/layer/test_enums.py",
      "tests/model/engine/managed/layer/base/test_base.py",
      "tests/model/engine/managed/layer/change/test_change.py",
      "tests/model/engine/managed/layer/extension/test_extension.py"
    ],
    "brief": "Write the failing tests of the models that hold a layered pack's file: the enums LayerOperation and OverlapChoice, PackBase (the `extends: <pack>@<range>` reference), LayerChange (one change to the base) and PackExtension (a pack that extends another and holds only its changes). Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5, E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md). Follow AGENT.md, Tests: one `Test<Subject>` class per file, no `__init__.py`, no mocks, `TestEnums` in test_enums.py, and for each model the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, asserting each specific exception), test_rejects_unknown_keys and test_round_trip. Also cover: PackBase read from the text `default@>=1,<2` and from a mapping, a text with no `@` refused, `contains`; LayerChange's rules across fields (after only with add, fields empty only for remove and off, reason only and always for off); PackExtension refusing two changes with one key, its round trip through `model_dump(mode=\"json\", by_alias=True)` writing `extends` as text, `with_base` and `without` (whole change, one field, the change dropped once no field is left). The modules do not exist yet: the tests fail on their import.\n\nInterface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators named validate_<field> with mode=\"before\" raising their own exception, built with (cause: str, action: str) as every SEInvalidModelException subclass (hscaffold.core.exception) is.\n\nModule hscaffold.model.engine.managed.layer.enums\n- @unique class LayerOperation(StrEnum): ADD = \"add\", APPEND = \"append\", CHANGE = \"change\", OFF = \"off\", REMOVE = \"remove\", REPLACE = \"replace\".\n- @unique class OverlapChoice(StrEnum): KEEP_EXTENSION = \"keep-extension\", TAKE_BASE = \"take-base\".\n\nModule hscaffold.model.engine.managed.layer.base.base\n- class PackBase(BaseModel): the base an extension names, written \"<name>@<range>\".\n  - SEPARATOR: ClassVar[str] = \"@\"; NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  - name: str (kebab-case, stripped; else SEPackBaseInvalidName)\n  - range: str (normalised as EngineRange(text=value).text of hscaffold.model.extension.registry.source.range.range; an invalid range raises SEPackBaseInvalidRange)\n  - @model_validator(mode=\"before\") validate_text: a str is split at its first \"@\" into name and range; a mapping or a PackBase passes; any other value, or a str with no \"@\", raises SEPackBaseInvalidText.\n  - @property text -> str: f\"{name}@{range}\".\n  - def contains(self, version: str) -> bool: EngineRange(text=self.range).contains(version).\nModule hscaffold.model.engine.managed.layer.base.exception (re-exports in a sorted __all__, from base/exception/pack_base_exceptions.py): SEInvalidPackBaseException(SEInvalidModelException), then SEPackBaseInvalidName, SEPackBaseInvalidRange, SEPackBaseInvalidText, each a subclass of SEInvalidPackBaseException.\n\nModule hscaffold.model.engine.managed.layer.change.change\n- class LayerChange(BaseModel): one change an extension makes to its base.\n  - operation: LayerOperation (a member or its value; else SELayerChangeInvalidOperation)\n  - key: str (the step name, agent kind or rule ID changed; stripped, non-empty; else SELayerChangeInvalidKey)\n  - after: Optional[str] = None (only for ADD: the key the new item follows, None for the end; set on another operation raises SELayerChangeInvalidAfter)\n  - fields: Dict[str, JsonValue] = {} (a mapping with str keys; non-empty for ADD, REPLACE, CHANGE and APPEND, empty for REMOVE and OFF; else SELayerChangeInvalidFields)\n  - reason: Optional[str] = None (stripped; required and non-empty for OFF, refused on any other operation: SELayerChangeInvalidReason)\n  - the rules across fields are checked in @model_validator(mode=\"after\").\nModule hscaffold.model.engine.managed.layer.change.exception (from change/exception/layer_change_exceptions.py): SEInvalidLayerChangeException(SEInvalidModelException), then SELayerChangeInvalidAfter, SELayerChangeInvalidFields, SELayerChangeInvalidKey, SELayerChangeInvalidOperation, SELayerChangeInvalidReason.\n\nModule hscaffold.model.engine.managed.layer.extension.extension\n- class PackExtension(BaseModel): a pack that extends another and holds only its changes (REQ-T06-26). model_config also has alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True.\n  - KEY: ClassVar[str] = \"extends\"; NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"; VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n  - name: str (kebab-case; else SEPackExtensionInvalidName)\n  - version: str (dotted numbers; else SEPackExtensionInvalidVersion)\n  - engine: str (normalised by EngineRange; else SEPackExtensionInvalidEngine)\n  - extends: PackBase (a text or a mapping; an invalid one raises SEPackExtensionInvalidExtends from the PackBase error)\n  - base: Optional[str] = None (the exact version of the base it was last merged with, VERSION_PATTERN; else SEPackExtensionInvalidBase)\n  - changes: List[LayerChange] = [] (a list; else SEPackExtensionInvalidChanges); @model_validator(mode=\"after\"): two changes with one key raise SEPackExtensionDuplicateChange\n  - @field_serializer(\"extends\") gives extends.text, so model_dump(mode=\"json\", by_alias=True) writes extends as \"<name>@<range>\" and validates back.\n  - def with_base(self, version: str) -> PackExtension: a copy whose base is version.\n  - def without(self, key: str, setting: Optional[str] = None) -> PackExtension: a copy without the change of key, or, when setting is given and that change is a CHANGE or an APPEND, without that one field (the change dropped once no field is left); an equal copy when no change has the key.\nModule hscaffold.model.engine.managed.layer.extension.exception (from extension/exception/pack_extension_exceptions.py): SEInvalidPackExtensionException(SEInvalidModelException), then SEPackExtensionDuplicateChange, SEPackExtensionInvalidBase, SEPackExtensionInvalidChanges, SEPackExtensionInvalidEngine, SEPackExtensionInvalidExtends, SEPackExtensionInvalidName, SEPackExtensionInvalidVersion.",
    "done_when": "`uv run ruff check tests/model/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/model/engine/managed/layer/test_enums.py tests/model/engine/managed/layer/base tests/model/engine/managed/layer/change tests/model/engine/managed/layer/extension` fails only because the modules of the interface are missing.",
    "interface": "All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators named validate_<field> with mode=\"before\" raising their own exception, built with (cause: str, action: str) as every SEInvalidModelException subclass (hscaffold.core.exception) is.\n\nModule hscaffold.model.engine.managed.layer.enums\n- @unique class LayerOperation(StrEnum): ADD = \"add\", APPEND = \"append\", CHANGE = \"change\", OFF = \"off\", REMOVE = \"remove\", REPLACE = \"replace\".\n- @unique class OverlapChoice(StrEnum): KEEP_EXTENSION = \"keep-extension\", TAKE_BASE = \"take-base\".\n\nModule hscaffold.model.engine.managed.layer.base.base\n- class PackBase(BaseModel): the base an extension names, written \"<name>@<range>\".\n  - SEPARATOR: ClassVar[str] = \"@\"; NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  - name: str (kebab-case, stripped; else SEPackBaseInvalidName)\n  - range: str (normalised as EngineRange(text=value).text of hscaffold.model.extension.registry.source.range.range; an invalid range raises SEPackBaseInvalidRange)\n  - @model_validator(mode=\"before\") validate_text: a str is split at its first \"@\" into name and range; a mapping or a PackBase passes; any other value, or a str with no \"@\", raises SEPackBaseInvalidText.\n  - @property text -> str: f\"{name}@{range}\".\n  - def contains(self, version: str) -> bool: EngineRange(text=self.range).contains(version).\nModule hscaffold.model.engine.managed.layer.base.exception (re-exports in a sorted __all__, from base/exception/pack_base_exceptions.py): SEInvalidPackBaseException(SEInvalidModelException), then SEPackBaseInvalidName, SEPackBaseInvalidRange, SEPackBaseInvalidText, each a subclass of SEInvalidPackBaseException.\n\nModule hscaffold.model.engine.managed.layer.change.change\n- class LayerChange(BaseModel): one change an extension makes to its base.\n  - operation: LayerOperation (a member or its value; else SELayerChangeInvalidOperation)\n  - key: str (the step name, agent kind or rule ID changed; stripped, non-empty; else SELayerChangeInvalidKey)\n  - after: Optional[str] = None (only for ADD: the key the new item follows, None for the end; set on another operation raises SELayerChangeInvalidAfter)\n  - fields: Dict[str, JsonValue] = {} (a mapping with str keys; non-empty for ADD, REPLACE, CHANGE and APPEND, empty for REMOVE and OFF; else SELayerChangeInvalidFields)\n  - reason: Optional[str] = None (stripped; required and non-empty for OFF, refused on any other operation: SELayerChangeInvalidReason)\n  - the rules across fields are checked in @model_validator(mode=\"after\").\nModule hscaffold.model.engine.managed.layer.change.exception (from change/exception/layer_change_exceptions.py): SEInvalidLayerChangeException(SEInvalidModelException), then SELayerChangeInvalidAfter, SELayerChangeInvalidFields, SELayerChangeInvalidKey, SELayerChangeInvalidOperation, SELayerChangeInvalidReason.\n\nModule hscaffold.model.engine.managed.layer.extension.extension\n- class PackExtension(BaseModel): a pack that extends another and holds only its changes (REQ-T06-26). model_config also has alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True.\n  - KEY: ClassVar[str] = \"extends\"; NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"; VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n  - name: str (kebab-case; else SEPackExtensionInvalidName)\n  - version: str (dotted numbers; else SEPackExtensionInvalidVersion)\n  - engine: str (normalised by EngineRange; else SEPackExtensionInvalidEngine)\n  - extends: PackBase (a text or a mapping; an invalid one raises SEPackExtensionInvalidExtends from the PackBase error)\n  - base: Optional[str] = None (the exact version of the base it was last merged with, VERSION_PATTERN; else SEPackExtensionInvalidBase)\n  - changes: List[LayerChange] = [] (a list; else SEPackExtensionInvalidChanges); @model_validator(mode=\"after\"): two changes with one key raise SEPackExtensionDuplicateChange\n  - @field_serializer(\"extends\") gives extends.text, so model_dump(mode=\"json\", by_alias=True) writes extends as \"<name>@<range>\" and validates back.\n  - def with_base(self, version: str) -> PackExtension: a copy whose base is version.\n  - def without(self, key: str, setting: Optional[str] = None) -> PackExtension: a copy without the change of key, or, when setting is given and that change is a CHANGE or an APPEND, without that one field (the change dropped once no field is left); an equal copy when no change has the key.\nModule hscaffold.model.engine.managed.layer.extension.exception (from extension/exception/pack_extension_exceptions.py): SEInvalidPackExtensionException(SEInvalidModelException), then SEPackExtensionDuplicateChange, SEPackExtensionInvalidBase, SEPackExtensionInvalidChanges, SEPackExtensionInvalidEngine, SEPackExtensionInvalidExtends, SEPackExtensionInvalidName, SEPackExtensionInvalidVersion.",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests: the merge models (PackItem, PackOverlap, PackMerge, LayerPolicy)",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/engine/managed/layer/item/test_item.py",
      "tests/model/engine/managed/layer/overlap/test_overlap.py",
      "tests/model/engine/managed/layer/merge/test_merge.py",
      "tests/model/engine/managed/layer/policy/test_policy.py"
    ],
    "brief": "Write the failing tests of the models the layering works on: PackItem (one keyed item of a pack), PackOverlap (a change of the extension and of the base on one setting), PackMerge (a three-way merge's result) and LayerPolicy (what an extension of a kind may change). Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5, BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Follow AGENT.md, Tests: one `Test<Model>` class per file with the six tests test_defaults, test_full_valid_construction, test_none_becomes_the_default, test_rejects_bad_values (parametrised, specific exceptions), test_rejects_unknown_keys and test_round_trip; no mocks, no `__init__.py`. Also cover PackMerge refusing two items with one key and `clean`, and LayerPolicy.allows. LayerOperation comes from hscaffold.model.engine.managed.layer.enums (values add, append, change, off, remove, replace). The modules do not exist yet.\n\nInterface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators validate_<field> with mode=\"before\" raising their own SEInvalidModelException subclass built with (cause: str, action: str). LayerOperation is the StrEnum of hscaffold.model.engine.managed.layer.enums (ADD \"add\", APPEND \"append\", CHANGE \"change\", OFF \"off\", REMOVE \"remove\", REPLACE \"replace\").\n\nModule hscaffold.model.engine.managed.layer.item.item\n- class PackItem(BaseModel): one keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.\n  - key: str (stripped, non-empty; else SEPackItemInvalidKey)\n  - fields: Dict[str, JsonValue] (a mapping with str keys; else SEPackItemInvalidFields)\n  - origin: str (the name of the pack that set the item, stripped, non-empty; else SEPackItemInvalidOrigin)\nModule hscaffold.model.engine.managed.layer.item.exception (from item/exception/pack_item_exceptions.py): SEInvalidPackItemException(SEInvalidModelException), then SEPackItemInvalidFields, SEPackItemInvalidKey, SEPackItemInvalidOrigin.\n\nModule hscaffold.model.engine.managed.layer.overlap.overlap\n- class PackOverlap(BaseModel): a change of the extension and a change of the base on one setting of one item.\n  - WHOLE: ClassVar[str] = \"*\" (the setting of an overlap on the whole item)\n  - key: str (stripped, non-empty; else SEPackOverlapInvalidKey)\n  - setting: str (a field name or WHOLE, stripped, non-empty; else SEPackOverlapInvalidSetting)\n  - base: JsonValue = None (the value in the base the extension was made against)\n  - extension: JsonValue = None (the extension's value)\n  - offered: JsonValue = None (the new base's value)\nModule hscaffold.model.engine.managed.layer.overlap.exception (from overlap/exception/pack_overlap_exceptions.py): SEInvalidPackOverlapException(SEInvalidModelException), then SEPackOverlapInvalidKey, SEPackOverlapInvalidSetting.\n\nModule hscaffold.model.engine.managed.layer.merge.merge\n- class PackMerge(BaseModel): the result of a three-way merge.\n  - items: List[PackItem] (a list; else SEPackMergeInvalidItems); @model_validator(mode=\"after\"): two items with one key raise SEPackMergeDuplicateItem\n  - overlaps: List[PackOverlap] = [] (a list; else SEPackMergeInvalidOverlaps)\n  - @property clean -> bool: True when overlaps is empty.\nModule hscaffold.model.engine.managed.layer.merge.exception (from merge/exception/pack_merge_exceptions.py): SEInvalidPackMergeException(SEInvalidModelException), then SEPackMergeDuplicateItem, SEPackMergeInvalidItems, SEPackMergeInvalidOverlaps.\n\nModule hscaffold.model.engine.managed.layer.policy.policy\n- class LayerPolicy(BaseModel): what an extension of one kind of pack may change.\n  - operations: List[LayerOperation] (a non-empty list of members or values; else SELayerPolicyInvalidOperations)\n  - settings: List[str] = [] (the fields a CHANGE may set, empty for any; a list of non-empty str, else SELayerPolicyInvalidSettings)\n  - appendable: List[str] = [] (the fields an APPEND may extend; else SELayerPolicyInvalidAppendable)\n  - protected: List[str] = [] (the keys no REMOVE, OFF or REPLACE may touch, the person's controls; else SELayerPolicyInvalidProtected)\n  - def allows(self, operation: LayerOperation) -> bool: whether operations holds it.\nModule hscaffold.model.engine.managed.layer.policy.exception (from policy/exception/layer_policy_exceptions.py): SEInvalidLayerPolicyException(SEInvalidModelException), then SELayerPolicyInvalidAppendable, SELayerPolicyInvalidOperations, SELayerPolicyInvalidProtected, SELayerPolicyInvalidSettings.",
    "done_when": "`uv run ruff check tests/model/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/model/engine/managed/layer/item tests/model/engine/managed/layer/overlap tests/model/engine/managed/layer/merge tests/model/engine/managed/layer/policy` fails only because the modules of the interface are missing.",
    "interface": "All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators validate_<field> with mode=\"before\" raising their own SEInvalidModelException subclass built with (cause: str, action: str). LayerOperation is the StrEnum of hscaffold.model.engine.managed.layer.enums (ADD \"add\", APPEND \"append\", CHANGE \"change\", OFF \"off\", REMOVE \"remove\", REPLACE \"replace\").\n\nModule hscaffold.model.engine.managed.layer.item.item\n- class PackItem(BaseModel): one keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.\n  - key: str (stripped, non-empty; else SEPackItemInvalidKey)\n  - fields: Dict[str, JsonValue] (a mapping with str keys; else SEPackItemInvalidFields)\n  - origin: str (the name of the pack that set the item, stripped, non-empty; else SEPackItemInvalidOrigin)\nModule hscaffold.model.engine.managed.layer.item.exception (from item/exception/pack_item_exceptions.py): SEInvalidPackItemException(SEInvalidModelException), then SEPackItemInvalidFields, SEPackItemInvalidKey, SEPackItemInvalidOrigin.\n\nModule hscaffold.model.engine.managed.layer.overlap.overlap\n- class PackOverlap(BaseModel): a change of the extension and a change of the base on one setting of one item.\n  - WHOLE: ClassVar[str] = \"*\" (the setting of an overlap on the whole item)\n  - key: str (stripped, non-empty; else SEPackOverlapInvalidKey)\n  - setting: str (a field name or WHOLE, stripped, non-empty; else SEPackOverlapInvalidSetting)\n  - base: JsonValue = None (the value in the base the extension was made against)\n  - extension: JsonValue = None (the extension's value)\n  - offered: JsonValue = None (the new base's value)\nModule hscaffold.model.engine.managed.layer.overlap.exception (from overlap/exception/pack_overlap_exceptions.py): SEInvalidPackOverlapException(SEInvalidModelException), then SEPackOverlapInvalidKey, SEPackOverlapInvalidSetting.\n\nModule hscaffold.model.engine.managed.layer.merge.merge\n- class PackMerge(BaseModel): the result of a three-way merge.\n  - items: List[PackItem] (a list; else SEPackMergeInvalidItems); @model_validator(mode=\"after\"): two items with one key raise SEPackMergeDuplicateItem\n  - overlaps: List[PackOverlap] = [] (a list; else SEPackMergeInvalidOverlaps)\n  - @property clean -> bool: True when overlaps is empty.\nModule hscaffold.model.engine.managed.layer.merge.exception (from merge/exception/pack_merge_exceptions.py): SEInvalidPackMergeException(SEInvalidModelException), then SEPackMergeDuplicateItem, SEPackMergeInvalidItems, SEPackMergeInvalidOverlaps.\n\nModule hscaffold.model.engine.managed.layer.policy.policy\n- class LayerPolicy(BaseModel): what an extension of one kind of pack may change.\n  - operations: List[LayerOperation] (a non-empty list of members or values; else SELayerPolicyInvalidOperations)\n  - settings: List[str] = [] (the fields a CHANGE may set, empty for any; a list of non-empty str, else SELayerPolicyInvalidSettings)\n  - appendable: List[str] = [] (the fields an APPEND may extend; else SELayerPolicyInvalidAppendable)\n  - protected: List[str] = [] (the keys no REMOVE, OFF or REPLACE may touch, the person's controls; else SELayerPolicyInvalidProtected)\n  - def allows(self, operation: LayerOperation) -> bool: whether operations holds it.\nModule hscaffold.model.engine.managed.layer.policy.exception (from policy/exception/layer_policy_exceptions.py): SEInvalidLayerPolicyException(SEInvalidModelException), then SELayerPolicyInvalidAppendable, SELayerPolicyInvalidOperations, SELayerPolicyInvalidProtected, SELayerPolicyInvalidSettings.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests: the base in the pin and extends in the pack manifest",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/extension/registry/source/pin/test_pin.py",
      "tests/model/extension/registry/source/manifest/test_manifest.py"
    ],
    "brief": "Extend the existing TestPackPin and TestPackManifest classes with the new fields. A pin gets `base`, the base and version an extension was merged with, such as `default@1.4.0`. A manifest gets `extends`, the base a fetched pack extends. Add cases to the six model tests: a valid base, a base that is a range or has no `@` refused with SEPackPinInvalidBase, a pin without base dumping no `base` key (an older lock stays valid), extends normalised and parsed by `base()`, and an invalid extends refused with SEPackManifestInvalidExtends. Specifications: E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), field `base`; REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criterion 5; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) for the unchanged older files. Keep every existing test as it is. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): hscaffold.model.extension.registry.source.pin.pin.PackPin keeps every field and behaviour of T9.41, plus:\n  - BASE_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$\"\n  - base: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): for a pack that extends another, \"<base name>@<exact version>\" it was merged with (E-F3-04), such as \"default@1.4.0\". validate_base (mode=\"before\"): None stays None; a str is stripped and must match BASE_PATTERN; any other value raises SEPackPinInvalidBase.\nhscaffold.model.extension.registry.source.pin.exception re-exports, in its sorted __all__, the new SEPackPinInvalidBase(SEInvalidPackPinException), defined in pin/exception/pack_pin_exceptions.py.\n\nhscaffold.model.extension.registry.source.manifest.manifest.PackManifest keeps every field and behaviour of T9.41, plus:\n  - extends: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): the base \"<name>@<range>\" of a pack that extends another. validate_extends (mode=\"before\"): None stays None; otherwise PackBase.model_validate(value).text (PackBase of hscaffold.model.engine.managed.layer.base.base, which splits \"<name>@<range>\" and normalises the range with EngineRange); an invalid value raises SEPackManifestInvalidExtends from the PackBase error.\n  - def base(self) -> Optional[PackBase]: the parsed base, None when extends is None.\nhscaffold.model.extension.registry.source.manifest.exception re-exports, in its sorted __all__, the new SEPackManifestInvalidExtends(SEInvalidPackManifestException), defined in manifest/exception/pack_manifest_exceptions.py.",
    "done_when": "`uv run ruff check tests/model/extension/registry/source` passes, and `uv run pytest tests/model/extension/registry/source/pin tests/model/extension/registry/source/manifest` fails only on the new cases, for want of the new fields and exceptions.",
    "interface": "hscaffold.model.extension.registry.source.pin.pin.PackPin keeps every field and behaviour of T9.41, plus:\n  - BASE_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$\"\n  - base: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): for a pack that extends another, \"<base name>@<exact version>\" it was merged with (E-F3-04), such as \"default@1.4.0\". validate_base (mode=\"before\"): None stays None; a str is stripped and must match BASE_PATTERN; any other value raises SEPackPinInvalidBase.\nhscaffold.model.extension.registry.source.pin.exception re-exports, in its sorted __all__, the new SEPackPinInvalidBase(SEInvalidPackPinException), defined in pin/exception/pack_pin_exceptions.py.\n\nhscaffold.model.extension.registry.source.manifest.manifest.PackManifest keeps every field and behaviour of T9.41, plus:\n  - extends: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): the base \"<name>@<range>\" of a pack that extends another. validate_extends (mode=\"before\"): None stays None; otherwise PackBase.model_validate(value).text (PackBase of hscaffold.model.engine.managed.layer.base.base, which splits \"<name>@<range>\" and normalises the range with EngineRange); an invalid value raises SEPackManifestInvalidExtends from the PackBase error.\n  - def base(self) -> Optional[PackBase]: the parsed base, None when extends is None.\nhscaffold.model.extension.registry.source.manifest.exception re-exports, in its sorted __all__, the new SEPackManifestInvalidExtends(SEInvalidPackManifestException), defined in manifest/exception/pack_manifest_exceptions.py.",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests: PackSource records the base of a fetched extension, and the lock keeps it",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/extension/registry/source/source/test_base.py",
      "tests/extension/registry/source/source/conftest.py",
      "tests/extension/registry/source/lock/test_file.py",
      "tests/extension/registry/source/exception/test_pack_source_errors.py"
    ],
    "brief": "Write failing tests for criterion 5 of REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md): when an extension is pinned, the lock records its base and that base's version, as E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) states. In tests/extension/registry/source/source/test_base.py (one TestPackSourceBase class), use local Git packs like the ones the existing tests build. Read tests/extension/registry/source/conftest.py and local_source.py and import them by full path, without changing them; put any fixture of your own in source/conftest.py. Cover: a pack whose `hscaffold-pack.yaml` declares `extends: <base>@<range>` previewed while its base is pinned in range, giving pin.base `<base>@<pinned version>`; install writing that base to hscaffold.lock; a base not pinned, or pinned outside the range, raising SEPackSourceBaseError with the checkout removed; a manifest without extends giving base None. Run coroutines through asyncio.run, as AGENT.md requires (no async test). In lock/test_file.py, add a round trip of a pin with base: `base: <name>@<version>` among the sorted keys, and no key when it is None. In exception/test_pack_source_errors.py, add the new error to the family. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md): use Path, not string paths.\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors adds class SEPackSourceBaseError(SEPackSourceError), built with (cause: str, action: str), re-exported by hscaffold.extension.registry.source.exception in its sorted __all__.\nhscaffold.extension.registry.source.source.PackSource keeps the signatures of T9.41:\n  - async def preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: when the checkout's manifest names a base (PackManifest.base() returns a PackBase with name and range, and contains(version) -> bool), preview.pin.base is f\"{base.name}@{pinned.version}\", where pinned is the lock's pin of the same kind and the base's name. It raises SEPackSourceBaseError, logged at ERROR with the checkout discarded, when the base is not pinned or base.contains(pinned.version) is False. A manifest with no extends gives pin.base None, as before.\n  - def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin: the pin written to hscaffold.lock keeps preview.pin.base.\nhscaffold.extension.registry.source.lock.lock.PackLockFile keeps its signatures: read(root: Path) -> PackLock and render(lock: PackLock) -> str round-trip a pin with base; render writes \"base: <name>@<version>\" among the sorted keys and leaves it out when it is None.\nPackPin (hscaffold.model.extension.registry.source.pin.pin) gains base: Optional[str] (\"<name>@<exact version>\", None by default), and PackManifest (hscaffold.model.extension.registry.source.manifest.manifest) gains extends: Optional[str] (\"<name>@<range>\") with def base(self) -> Optional[PackBase].",
    "done_when": "`uv run ruff check tests/extension/registry/source` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/extension/registry/source/source tests/extension/registry/source/lock tests/extension/registry/source/exception` fails only on the new cases, for want of the interface.",
    "interface": "hscaffold.extension.registry.source.exception.pack_source_errors adds class SEPackSourceBaseError(SEPackSourceError), built with (cause: str, action: str), re-exported by hscaffold.extension.registry.source.exception in its sorted __all__.\nhscaffold.extension.registry.source.source.PackSource keeps the signatures of T9.41:\n  - async def preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: when the checkout's manifest names a base (PackManifest.base() returns a PackBase with name and range, and contains(version) -> bool), preview.pin.base is f\"{base.name}@{pinned.version}\", where pinned is the lock's pin of the same kind and the base's name. It raises SEPackSourceBaseError, logged at ERROR with the checkout discarded, when the base is not pinned or base.contains(pinned.version) is False. A manifest with no extends gives pin.base None, as before.\n  - def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin: the pin written to hscaffold.lock keeps preview.pin.base.\nhscaffold.extension.registry.source.lock.lock.PackLockFile keeps its signatures: read(root: Path) -> PackLock and render(lock: PackLock) -> str round-trip a pin with base; render writes \"base: <name>@<version>\" among the sorted keys and leaves it out when it is None.\nPackPin (hscaffold.model.extension.registry.source.pin.pin) gains base: Optional[str] (\"<name>@<exact version>\", None by default), and PackManifest (hscaffold.model.extension.registry.source.manifest.manifest) gains extends: Optional[str] (\"<name>@<range>\") with def base(self) -> Optional[PackBase].",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests: the layering errors and the chain of extensions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/layer/exception/test_pack_layer_errors.py",
      "tests/engine/managed/layer/chain/test_chain.py"
    ],
    "brief": "Write failing tests for the SEPackLayerError family (each error a subclass of the base, built with cause and action) and for PackChain. PackChain orders a chain of extensions from the deepest base up (REQ-T06-26 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md). Cover: a full pack giving `[name]`; one, two and three extensions in order; a fourth extension refused with SEPackLayerTooDeepError; a loop (a extends b extends a, and a pack that extends itself) refused with SEPackLayerLoopError; a base that is no key refused with SEPackLayerBaseMissingError. Use pytest.mark.parametrize for the cases of one behaviour. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.managed.layer.exception (re-exports in a sorted __all__) from engine/managed/layer/exception/pack_layer_errors.py:\n  class SEPackLayerError(SEError) (SEError of hscaffold.core.exception), built with (cause: str, action: str); then its subclasses: SEPackLayerBaseMissingError (a base names no pack known), SEPackLayerBaseRangeError (the base's version is outside the range of extends), SEPackLayerChangeError (a change the kind does not allow, or that does not apply), SEPackLayerControlError (a change that removes or weakens a control of the person, BR-F5-12, or widens the read-only tools of the planner or the reviewer), SEPackLayerLoopError (a chain that comes back to a pack), SEPackLayerTooDeepError (a chain longer than three extensions), SEPackLayerUnreadableError (an extension file that cannot be read, is not UTF-8 or is not YAML).\nModule hscaffold.engine.managed.layer.chain.chain\n  class PackChain:\n    DEPTH_MAX: ClassVar[int] = 3\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]\n      bases maps each pack known to the key of the pack it extends, None for a full pack. Returns the keys from the deepest base (a full pack) up to name, [name] for a full pack. Raises SEPackLayerBaseMissingError when name or a base is no key of bases, SEPackLayerLoopError when a key comes back, SEPackLayerTooDeepError when more than DEPTH_MAX extensions lie above the full pack. Logs at ERROR before each raise and at DEBUG the chain found.",
    "done_when": "`uv run ruff check tests/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/engine/managed/layer/exception tests/engine/managed/layer/chain` fails only because the modules are missing.",
    "interface": "Module hscaffold.engine.managed.layer.exception (re-exports in a sorted __all__) from engine/managed/layer/exception/pack_layer_errors.py:\n  class SEPackLayerError(SEError) (SEError of hscaffold.core.exception), built with (cause: str, action: str); then its subclasses: SEPackLayerBaseMissingError (a base names no pack known), SEPackLayerBaseRangeError (the base's version is outside the range of extends), SEPackLayerChangeError (a change the kind does not allow, or that does not apply), SEPackLayerControlError (a change that removes or weakens a control of the person, BR-F5-12, or widens the read-only tools of the planner or the reviewer), SEPackLayerLoopError (a chain that comes back to a pack), SEPackLayerTooDeepError (a chain longer than three extensions), SEPackLayerUnreadableError (an extension file that cannot be read, is not UTF-8 or is not YAML).\nModule hscaffold.engine.managed.layer.chain.chain\n  class PackChain:\n    DEPTH_MAX: ClassVar[int] = 3\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]\n      bases maps each pack known to the key of the pack it extends, None for a full pack. Returns the keys from the deepest base (a full pack) up to name, [name] for a full pack. Raises SEPackLayerBaseMissingError when name or a base is no key of bases, SEPackLayerLoopError when a key comes back, SEPackLayerTooDeepError when more than DEPTH_MAX extensions lie above the full pack. Logs at ERROR before each raise and at DEBUG the chain found.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests: applying an extension and the three-way merge",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/layer/application/test_application.py",
      "tests/engine/managed/layer/merge/test_merge.py"
    ],
    "brief": "Write failing tests for LayerApplication, which applies an extension's changes to a base's items, and ThreeWayPackMerge, which merges the base the extension was made against, the extension and a newer base. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5; BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md): changes that do not overlap both survive, and an overlap is asked about, \"keep the extension's\" first; BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Build the items, policies and extensions with the models of the interface. Application: cover each operation, the origins, and each refusal. Merge: build a base at two versions and an extension. Cover: a change of the base and a change of the extension on different items or fields both surviving with `clean` True; each kind of overlap reported with its base, extension and offered values; the items keeping the extension's values; settle with keep-extension and take-base; a wrong number of choices refused. Follow AGENT.md, Tests (no mocks).\n\nInterface (the tests and the code meet on it): Uses, from hscaffold.model.engine.managed.layer: item.item.PackItem(key: str, fields: Dict[str, JsonValue], origin: str); merge.merge.PackMerge(items: List[PackItem], overlaps: List[PackOverlap] = [], property clean -> bool); overlap.overlap.PackOverlap(key: str, setting: str, base: JsonValue = None, extension: JsonValue = None, offered: JsonValue = None, WHOLE: ClassVar[str] = \"*\"); policy.policy.LayerPolicy(operations: List[LayerOperation], settings: List[str] = [], appendable: List[str] = [], protected: List[str] = [], allows(operation) -> bool); change.change.LayerChange(operation, key, after: Optional[str] = None, fields: Dict[str, JsonValue] = {}, reason: Optional[str] = None); extension.extension.PackExtension(name, version, engine, extends: PackBase given as \"<name>@<range>\", base: Optional[str] = None, changes: List[LayerChange] = [], with_base(version) -> PackExtension, without(key, setting=None) -> PackExtension); enums.LayerOperation (ADD, APPEND, CHANGE, OFF, REMOVE, REPLACE) and enums.OverlapChoice (KEEP_EXTENSION \"keep-extension\", TAKE_BASE \"take-base\"). Errors SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception (subclasses of SEPackLayerError(SEError)).\n\nModule hscaffold.engine.managed.layer.application.application\n  class LayerApplication:\n    APPEND_SEPARATOR: ClassVar[str] = \"\\n\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]\n      Applies extension.changes in order to a copy of base. Each item it adds or touches gets origin = extension.name, and the others keep theirs:\n      - ADD: a new PackItem(key, fields), right after the item `after`, or at the end when after is None.\n      - REPLACE: the item's fields become change.fields.\n      - CHANGE: the item's fields are updated with change.fields.\n      - APPEND: each field becomes the base's string + APPEND_SEPARATOR + the change's string.\n      - REMOVE and OFF: the item is dropped.\n      Raises SEPackLayerChangeError for: an operation policy does not allow; an ADD of a key base holds; another operation on a key base lacks; an `after` base lacks; a CHANGE field outside policy.settings (when settings is non-empty); an APPEND field outside policy.appendable, or whose base value is not a str. Raises SEPackLayerControlError for a REMOVE, OFF or REPLACE of a key in policy.protected.\nModule hscaffold.engine.managed.layer.merge.merge\n  class ThreeWayPackMerge:\n    def __init__(self, application: Optional[LayerApplication] = None, logger: Optional[Logger] = None) -> None\n    def merge(self, ancestor: Sequence[PackItem], extension: PackExtension, offered: Sequence[PackItem], policy: LayerPolicy) -> PackMerge\n      ancestor is the base the extension was made against, and offered is the new base. Overlaps come in the order of the changes:\n      - CHANGE or APPEND: one PackOverlap(key, setting=<field>, base=<ancestor value>, extension=<change value>, offered=<offered value>) per field whose value in ancestor differs from offered's, or when offered lacks the key.\n      - REPLACE, REMOVE or OFF: one PackOverlap(setting=PackOverlap.WHOLE) when the ancestor item's fields differ from the offered item's, or offered lacks it.\n      - ADD: one PackOverlap(setting=PackOverlap.WHOLE) when offered already holds the key, or lacks the `after`.\n      items: the extension applied on offered, every overlap kept as the extension's (\"keep the extension's\" comes first). A change that no longer applies (its key or `after` gone from offered) is left out of items. A change of the base and a change of the extension that do not overlap both survive; with no overlap, PackMerge.clean is True.\n    def settle(self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str) -> PackExtension\n      The extension to write after the person's answers, one choice per overlap, in order. KEEP_EXTENSION keeps the change. TAKE_BASE drops it: extension.without(key) for a WHOLE overlap, extension.without(key, setting) otherwise. The result's base is version (with_base). Raises SEPackLayerChangeError when len(choices) != len(merge.overlaps).",
    "done_when": "`uv run ruff check tests/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/engine/managed/layer/application tests/engine/managed/layer/merge` fails only because the modules are missing.",
    "interface": "Uses, from hscaffold.model.engine.managed.layer: item.item.PackItem(key: str, fields: Dict[str, JsonValue], origin: str); merge.merge.PackMerge(items: List[PackItem], overlaps: List[PackOverlap] = [], property clean -> bool); overlap.overlap.PackOverlap(key: str, setting: str, base: JsonValue = None, extension: JsonValue = None, offered: JsonValue = None, WHOLE: ClassVar[str] = \"*\"); policy.policy.LayerPolicy(operations: List[LayerOperation], settings: List[str] = [], appendable: List[str] = [], protected: List[str] = [], allows(operation) -> bool); change.change.LayerChange(operation, key, after: Optional[str] = None, fields: Dict[str, JsonValue] = {}, reason: Optional[str] = None); extension.extension.PackExtension(name, version, engine, extends: PackBase given as \"<name>@<range>\", base: Optional[str] = None, changes: List[LayerChange] = [], with_base(version) -> PackExtension, without(key, setting=None) -> PackExtension); enums.LayerOperation (ADD, APPEND, CHANGE, OFF, REMOVE, REPLACE) and enums.OverlapChoice (KEEP_EXTENSION \"keep-extension\", TAKE_BASE \"take-base\"). Errors SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception (subclasses of SEPackLayerError(SEError)).\n\nModule hscaffold.engine.managed.layer.application.application\n  class LayerApplication:\n    APPEND_SEPARATOR: ClassVar[str] = \"\\n\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]\n      Applies extension.changes in order to a copy of base. Each item it adds or touches gets origin = extension.name, and the others keep theirs:\n      - ADD: a new PackItem(key, fields), right after the item `after`, or at the end when after is None.\n      - REPLACE: the item's fields become change.fields.\n      - CHANGE: the item's fields are updated with change.fields.\n      - APPEND: each field becomes the base's string + APPEND_SEPARATOR + the change's string.\n      - REMOVE and OFF: the item is dropped.\n      Raises SEPackLayerChangeError for: an operation policy does not allow; an ADD of a key base holds; another operation on a key base lacks; an `after` base lacks; a CHANGE field outside policy.settings (when settings is non-empty); an APPEND field outside policy.appendable, or whose base value is not a str. Raises SEPackLayerControlError for a REMOVE, OFF or REPLACE of a key in policy.protected.\nModule hscaffold.engine.managed.layer.merge.merge\n  class ThreeWayPackMerge:\n    def __init__(self, application: Optional[LayerApplication] = None, logger: Optional[Logger] = None) -> None\n    def merge(self, ancestor: Sequence[PackItem], extension: PackExtension, offered: Sequence[PackItem], policy: LayerPolicy) -> PackMerge\n      ancestor is the base the extension was made against, and offered is the new base. Overlaps come in the order of the changes:\n      - CHANGE or APPEND: one PackOverlap(key, setting=<field>, base=<ancestor value>, extension=<change value>, offered=<offered value>) per field whose value in ancestor differs from offered's, or when offered lacks the key.\n      - REPLACE, REMOVE or OFF: one PackOverlap(setting=PackOverlap.WHOLE) when the ancestor item's fields differ from the offered item's, or offered lacks it.\n      - ADD: one PackOverlap(setting=PackOverlap.WHOLE) when offered already holds the key, or lacks the `after`.\n      items: the extension applied on offered, every overlap kept as the extension's (\"keep the extension's\" comes first). A change that no longer applies (its key or `after` gone from offered) is left out of items. A change of the base and a change of the extension that do not overlap both survive; with no overlap, PackMerge.clean is True.\n    def settle(self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str) -> PackExtension\n      The extension to write after the person's answers, one choice per overlap, in order. KEEP_EXTENSION keeps the change. TAKE_BASE drops it: extension.without(key) for a WHOLE overlap, extension.without(key, setting) otherwise. The result's base is version (with_base). Raises SEPackLayerChangeError when len(choices) != len(merge.overlaps).",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests: the PackLayering base and the workflow pack layering",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/layer/test_base.py",
      "tests/engine/managed/layer/stand_in_layering.py",
      "tests/engine/managed/layer/workflow/test_workflow.py"
    ],
    "brief": "Write failing tests for the generic PackLayering base and for WorkflowPackLayering, which turns a WorkflowPack into items and back and keeps the person's controls. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 and 8; BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), the resolved pack validated whole. In stand_in_layering.py, write a small concrete subclass of PackLayering (one class, its own file) for test_base.py to drive layered, apply and merge. In test_workflow.py, read the shipped `default` pack with WorkflowPackFile() (hscaffold.engine.orchestrator.pack.file.file). Cover: adding a step after another; replacing a step by its name; changing a step's tier, reasoning, limits, lenses and rounds; removing a non-control step; refusing a change of `tools` (not a setting) with SEPackLayerChangeError; refusing the removal or replacement of a stop-for-person, run-gate or commit-and-publish step with SEPackLayerControlError; refusing a pack that loses the plan's approval through moved steps with SEPackLayerControlError; checking that the items' origins name the pack that set each step. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Built on: PackItem(key, fields: Dict[str, JsonValue], origin), PackMerge(items, overlaps, clean), LayerPolicy(operations, settings, appendable, protected), PackExtension(name, version, engine, extends, base, changes) and LayerOperation of hscaffold.model.engine.managed.layer (item.item, merge.merge, policy.policy, extension.extension, enums); LayerApplication.apply(base, extension, policy) -> List[PackItem] of hscaffold.engine.managed.layer.application.application; ThreeWayPackMerge.merge(ancestor, extension, offered, policy) -> PackMerge of hscaffold.engine.managed.layer.merge.merge; SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.base\n  PackT = TypeVar(\"PackT\")\n  class PackLayering(ABC, Generic[PackT]): the layering of one kind of pack.\n    def __init__(self, logger: Optional[Logger] = None) -> None: stores self.application = LayerApplication(), self.merger = ThreeWayPackMerge() and self.logger.\n    @abstractmethod def items(self, pack: PackT, origin: str) -> List[PackItem]\n    @abstractmethod def policy(self, base: Sequence[PackItem]) -> LayerPolicy\n    @abstractmethod def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT\n    def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]: applies each extension in order, from the deepest up, each with the policy of the items it applies to.\n    def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT: pack(extensions[-1], layered(items(base, origin), extensions)); raises SEPackLayerChangeError when extensions is empty.\n    def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge: self.merger.merge(items(ancestor, origin), extension, items(offered, origin), policy(items(offered, origin))).\nModule hscaffold.engine.managed.layer.workflow.workflow\n  class WorkflowPackLayering(PackLayering[WorkflowPack]) (WorkflowPack of hscaffold.model.engine.orchestrator.pack.pack, StepKind of hscaffold.model.engine.orchestrator.pack.enums):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.CHANGE, LayerOperation.REMOVE)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"agent-kind\", \"tier\", \"reasoning\", \"max-turns\", \"max-agents\", \"timeout-s\", \"lenses\", \"rounds\")\n    CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.STOP_FOR_PERSON, StepKind.RUN_GATE, StepKind.COMMIT_AND_PUBLISH)\n    def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]: key = step.name, fields = step.model_dump(mode=\"json\", by_alias=True, exclude_none=True), in step order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS and SETTINGS, no appendable field, and protected = the keys of the items whose \"kind\" field is the value of one of CONTROL_KINDS.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack: WorkflowPack.model_validate({\"name\": extension.name, \"version\": extension.version, \"engine\": extension.engine, \"steps\": [item.fields for item in items]}). A SEWorkflowPackRemovesControl (hscaffold.model.engine.orchestrator.pack.exception) raises SEPackLayerControlError from it; any other SEInvalidModelException or pydantic ValidationError raises SEPackLayerChangeError.",
    "done_when": "`uv run ruff check tests/engine/managed/layer` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/engine/managed/layer/test_base.py tests/engine/managed/layer/workflow` fails only because the modules are missing.",
    "interface": "Built on: PackItem(key, fields: Dict[str, JsonValue], origin), PackMerge(items, overlaps, clean), LayerPolicy(operations, settings, appendable, protected), PackExtension(name, version, engine, extends, base, changes) and LayerOperation of hscaffold.model.engine.managed.layer (item.item, merge.merge, policy.policy, extension.extension, enums); LayerApplication.apply(base, extension, policy) -> List[PackItem] of hscaffold.engine.managed.layer.application.application; ThreeWayPackMerge.merge(ancestor, extension, offered, policy) -> PackMerge of hscaffold.engine.managed.layer.merge.merge; SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.base\n  PackT = TypeVar(\"PackT\")\n  class PackLayering(ABC, Generic[PackT]): the layering of one kind of pack.\n    def __init__(self, logger: Optional[Logger] = None) -> None: stores self.application = LayerApplication(), self.merger = ThreeWayPackMerge() and self.logger.\n    @abstractmethod def items(self, pack: PackT, origin: str) -> List[PackItem]\n    @abstractmethod def policy(self, base: Sequence[PackItem]) -> LayerPolicy\n    @abstractmethod def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT\n    def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]: applies each extension in order, from the deepest up, each with the policy of the items it applies to.\n    def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT: pack(extensions[-1], layered(items(base, origin), extensions)); raises SEPackLayerChangeError when extensions is empty.\n    def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge: self.merger.merge(items(ancestor, origin), extension, items(offered, origin), policy(items(offered, origin))).\nModule hscaffold.engine.managed.layer.workflow.workflow\n  class WorkflowPackLayering(PackLayering[WorkflowPack]) (WorkflowPack of hscaffold.model.engine.orchestrator.pack.pack, StepKind of hscaffold.model.engine.orchestrator.pack.enums):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.CHANGE, LayerOperation.REMOVE)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"agent-kind\", \"tier\", \"reasoning\", \"max-turns\", \"max-agents\", \"timeout-s\", \"lenses\", \"rounds\")\n    CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.STOP_FOR_PERSON, StepKind.RUN_GATE, StepKind.COMMIT_AND_PUBLISH)\n    def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]: key = step.name, fields = step.model_dump(mode=\"json\", by_alias=True, exclude_none=True), in step order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS and SETTINGS, no appendable field, and protected = the keys of the items whose \"kind\" field is the value of one of CONTROL_KINDS.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack: WorkflowPack.model_validate({\"name\": extension.name, \"version\": extension.version, \"engine\": extension.engine, \"steps\": [item.fields for item in items]}). A SEWorkflowPackRemovesControl (hscaffold.model.engine.orchestrator.pack.exception) raises SEPackLayerControlError from it; any other SEInvalidModelException or pydantic ValidationError raises SEPackLayerChangeError.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests: the agent pack layering",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/layer/agent/test_agent.py"
    ],
    "brief": "Write failing tests for AgentPackLayering (REQ-T06-26 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; REQ-T05-15, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md). An agent extension may add a kind, or change a kind's description, tools, tier or instructions, replacing the instructions or appending to them. The read-only tools of the planner and the reviewer cannot be widened. Build the base AgentPack from the shipped one with AgentPackFile().read() (hscaffold.core.agent.pack.pack). Cover: each allowed change and its origin; an append joined by a blank line; an append to description refused; replace, remove and off refused with SEPackLayerChangeError; a write tool given to the planner or the reviewer refused with SEPackLayerControlError; a merge of two versions of a base where a non-overlapping change survives and an overlapping one is reported. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT (SEPackLayerChangeError when extensions is empty), merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge. Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange and LayerOperation of hscaffold.model.engine.managed.layer; LayerApplication joins an APPEND with \"\\n\\n\" and refuses an operation the policy does not allow, or an APPEND field outside policy.appendable, with SEPackLayerChangeError (hscaffold.engine.managed.layer.exception).\n\nModule hscaffold.engine.managed.layer.agent.agent\n  class AgentPackLayering(PackLayering[AgentPack]) (AgentPack of hscaffold.model.core.agent.pack.pack, AgentDefinition of hscaffold.model.core.agent.definition.definition):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.CHANGE, LayerOperation.APPEND)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"description\", \"tools\", \"tier\", \"instructions\")\n    APPENDABLE: ClassVar[Tuple[str, ...]] = (\"instructions\",)\n    def items(self, pack: AgentPack, origin: str) -> List[PackItem]: key = definition.kind.value, fields = definition.model_dump(mode=\"json\", by_alias=True), in pack order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS, SETTINGS, APPENDABLE, and no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack: AgentPack.model_validate({\"name\": extension.name, \"agents\": [item.fields for item in items]}). A definition of a kind in AgentDefinition.READ_ONLY_KINDS (planner, reviewer) whose tools hold one outside AgentDefinition.READING_TOOLS raises SEPackLayerControlError before the model is built; any other SEInvalidModelException or ValidationError raises SEPackLayerChangeError.",
    "done_when": "`uv run ruff check tests/engine/managed/layer/agent` passes and `uv run pytest tests/engine/managed/layer/agent` fails only because the module is missing.",
    "interface": "Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT (SEPackLayerChangeError when extensions is empty), merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge. Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange and LayerOperation of hscaffold.model.engine.managed.layer; LayerApplication joins an APPEND with \"\\n\\n\" and refuses an operation the policy does not allow, or an APPEND field outside policy.appendable, with SEPackLayerChangeError (hscaffold.engine.managed.layer.exception).\n\nModule hscaffold.engine.managed.layer.agent.agent\n  class AgentPackLayering(PackLayering[AgentPack]) (AgentPack of hscaffold.model.core.agent.pack.pack, AgentDefinition of hscaffold.model.core.agent.definition.definition):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.CHANGE, LayerOperation.APPEND)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"description\", \"tools\", \"tier\", \"instructions\")\n    APPENDABLE: ClassVar[Tuple[str, ...]] = (\"instructions\",)\n    def items(self, pack: AgentPack, origin: str) -> List[PackItem]: key = definition.kind.value, fields = definition.model_dump(mode=\"json\", by_alias=True), in pack order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS, SETTINGS, APPENDABLE, and no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack: AgentPack.model_validate({\"name\": extension.name, \"agents\": [item.fields for item in items]}). A definition of a kind in AgentDefinition.READ_ONLY_KINDS (planner, reviewer) whose tools hold one outside AgentDefinition.READING_TOOLS raises SEPackLayerControlError before the model is built; any other SEInvalidModelException or ValidationError raises SEPackLayerChangeError.",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Tests: the rule pack layering",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/layer/rule/test_rule.py"
    ],
    "brief": "Write failing tests for RulePackLayering (REQ-T06-26 criterion 4, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F7-09, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md; E-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). A rule pack extension may add rules, replace a base rule by its ID, or turn a base rule off with its reason. Build RulePackRule values with hscaffold.model.module.rule.pack.rule.rule.RulePackRule, as the existing tests of tests/model/module/rule/pack/rule/ do (read them, change nothing there). Cover: an added rule; a replaced rule keeping its ID; an off rule dropped and listed by off() with its reason; a change or append refused with SEPackLayerChangeError; a replacing rule whose ID differs from its key refused; a merge where the base changed a rule the extension replaced, reported as a WHOLE overlap. Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT, merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge (overlap setting \"*\", PackOverlap.WHOLE, for a REPLACE or OFF whose base item changed). Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange (operation, key, fields, reason) and LayerOperation of hscaffold.model.engine.managed.layer; SEPackLayerChangeError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.rule.rule\n  class RulePackLayering(PackLayering[List[RulePackRule]]) (RulePackRule of hscaffold.model.module.rule.pack.rule.rule, with its property id; RuleOff(rule: str, reason: str) of hscaffold.model.module.rule.pack.off.off):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.OFF)\n    def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]: key = rule.id, fields = rule.model_dump(mode=\"json\", by_alias=True), in order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS only, no setting, no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]: RulePackRule.model_validate(item.fields) for each item. An invalid rule, or a rule whose id differs from its item's key, raises SEPackLayerChangeError.\n    def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]: each OFF change of the extensions, in order, as RuleOff(rule=change.key, reason=change.reason).",
    "done_when": "`uv run ruff check tests/engine/managed/layer/rule` passes and `uv run pytest tests/engine/managed/layer/rule` fails only because the module is missing.",
    "interface": "Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT, merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge (overlap setting \"*\", PackOverlap.WHOLE, for a REPLACE or OFF whose base item changed). Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange (operation, key, fields, reason) and LayerOperation of hscaffold.model.engine.managed.layer; SEPackLayerChangeError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.rule.rule\n  class RulePackLayering(PackLayering[List[RulePackRule]]) (RulePackRule of hscaffold.model.module.rule.pack.rule.rule, with its property id; RuleOff(rule: str, reason: str) of hscaffold.model.module.rule.pack.off.off):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.OFF)\n    def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]: key = rule.id, fields = rule.model_dump(mode=\"json\", by_alias=True), in order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS only, no setting, no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]: RulePackRule.model_validate(item.fields) for each item. An invalid rule, or a rule whose id differs from its item's key, raises SEPackLayerChangeError.\n    def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]: each OFF change of the extensions, in order, as RuleOff(rule=change.key, reason=change.reason).",
    "wave": 1
  },
  {
    "id": "K10",
    "title": "Tests: the team's agent packs resolved by AgentPackResolver",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/managed/agent/agent/test_team.py",
      "tests/engine/managed/agent/agent/conftest.py"
    ],
    "brief": "Write failing tests for the team's own agent packs. They are extensions in `.hscaffold/agent-packs/<name>.yaml`, applied by AgentPackResolver.resolve() over the shipped and pinned packs. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 3 and 8; REQ-T05-15 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md); BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). Read tests/engine/managed/agent/test_agent.py for how a project is built, and change nothing there. In conftest.py, give a tmp project root and a writer of extension files (YAML through yaml.safe_dump, UTF-8, LF). Cover: no team folder, the result unchanged; an extension of default changing a tier and appending to instructions; a chain of two team extensions; a loop, a chain deeper than three, a missing base, and two extensions that are not one chain, each refused with its error; a range that excludes the engine's version refused with SEPackLayerBaseRangeError (pass engine_version); a planner given a write tool refused with SEPackLayerControlError; an unreadable or invalid file refused. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). Follow AGENT.md, Tests.\n\nInterface (the tests and the code meet on it): hscaffold.engine.managed.agent.agent.AgentPackResolver keeps pinned() of T9.44. Its constructor adds engine_version before logger:\n  def __init__(self, root: Path, packs: Optional[AgentPackFile] = None, source: Optional[PackSource] = None, store: Optional[PackStore] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None (engine_version: the running engine's version, PackageVersion().read() of hscaffold.core.terminal.version.version when None)\n  TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"agent-packs\")\n  SUFFIX: ClassVar[str] = \".yaml\"\n  def team_folder(self) -> Path: root / \".hscaffold\" / \"agent-packs\".\n  def team(self) -> List[PackExtension]: every <name>.yaml of the team folder read as a PackExtension (hscaffold.model.engine.managed.layer.extension.extension), sorted by name; [] when the folder is missing. Raises SEPackLayerUnreadableError when a file cannot be read, or is not UTF-8 or YAML, and SEPackLayerChangeError when it does not validate or its name is not the file's stem.\n  def resolve(self) -> AgentPack: as before, the shipped pack replaced by the pinned ones; then the team extensions applied with AgentPackLayering (hscaffold.engine.managed.layer.agent.agent) apply(resolved, resolved.name, chain) from the deepest base up, ordered by PackChain.order (hscaffold.engine.managed.layer.chain.chain). A base named AgentPack.DEFAULT_NAME (\"default\") is the pack resolved so far; any other base must be a team extension. With no team extension the result is unchanged. Besides the existing errors it raises, all of hscaffold.engine.managed.layer.exception: SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError (more than three extensions), SEPackLayerControlError, SEPackLayerChangeError (also when the team extensions are not one chain, that is when more than one is extended by none), and SEPackLayerBaseRangeError when the extends range of an extension of default does not hold engine_version.",
    "done_when": "`uv run ruff check tests/engine/managed/agent` passes and `uv run pytest tests/engine/managed/agent/agent` fails only for want of the interface.",
    "interface": "hscaffold.engine.managed.agent.agent.AgentPackResolver keeps pinned() of T9.44. Its constructor adds engine_version before logger:\n  def __init__(self, root: Path, packs: Optional[AgentPackFile] = None, source: Optional[PackSource] = None, store: Optional[PackStore] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None (engine_version: the running engine's version, PackageVersion().read() of hscaffold.core.terminal.version.version when None)\n  TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"agent-packs\")\n  SUFFIX: ClassVar[str] = \".yaml\"\n  def team_folder(self) -> Path: root / \".hscaffold\" / \"agent-packs\".\n  def team(self) -> List[PackExtension]: every <name>.yaml of the team folder read as a PackExtension (hscaffold.model.engine.managed.layer.extension.extension), sorted by name; [] when the folder is missing. Raises SEPackLayerUnreadableError when a file cannot be read, or is not UTF-8 or YAML, and SEPackLayerChangeError when it does not validate or its name is not the file's stem.\n  def resolve(self) -> AgentPack: as before, the shipped pack replaced by the pinned ones; then the team extensions applied with AgentPackLayering (hscaffold.engine.managed.layer.agent.agent) apply(resolved, resolved.name, chain) from the deepest base up, ordered by PackChain.order (hscaffold.engine.managed.layer.chain.chain). A base named AgentPack.DEFAULT_NAME (\"default\") is the pack resolved so far; any other base must be a team extension. With no team extension the result is unchanged. Besides the existing errors it raises, all of hscaffold.engine.managed.layer.exception: SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError (more than three extensions), SEPackLayerControlError, SEPackLayerChangeError (also when the team extensions are not one chain, that is when more than one is extended by none), and SEPackLayerBaseRangeError when the extends range of an extension of default does not hold engine_version.",
    "wave": 1
  },
  {
    "id": "K11",
    "title": "Tests: the resolved workflow pack, the extension merge and the update plan's merges",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/model/module/lifecycle/workflow/resolved/test_resolved.py",
      "tests/model/module/lifecycle/workflow/merge/test_merge.py",
      "tests/model/module/lifecycle/workflow/plan/test_plan.py"
    ],
    "brief": "Write failing tests for ResolvedWorkflowPack (a workflow pack with its chain and the pack that set each step, for `workflow explain`) and ExtensionMerge (one team extension merged with an offered base), and extend TestWorkflowUpdatePlan with `merges` and `overlaps`. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 5, 7 and 8; UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Each new model gets the six model tests of AGENT.md, Tests. Also cover extends_nothing, and origins that miss a step or name an unknown one. Build the WorkflowPack from the shipped `default` with WorkflowPackFile().read(\"default\"). Keep the existing plan tests.\n\nInterface (the tests and the code meet on it): Models: Pydantic v2 BaseModel with ConfigDict(extra=\"forbid\", frozen=True), Field(description=...) on every field, validate_<field> with mode=\"before\".\n\nModule hscaffold.model.module.lifecycle.workflow.resolved.resolved\n  class ResolvedWorkflowPack(BaseModel): a workflow pack as it runs, with the packs that made it.\n    pack: WorkflowPack (hscaffold.model.engine.orchestrator.pack.pack)\n    chain: List[str] (non-empty, each \"<name>@<version>\", from the deepest base up to the pack itself; else SEResolvedWorkflowPackInvalidChain)\n    origins: Dict[str, str] (each step name of pack -> the name of the pack that set it; a step missing or a key that is no step raises SEResolvedWorkflowPackInvalidOrigins in @model_validator(mode=\"after\"))\n    @property extends_nothing -> bool: len(chain) == 1.\n  hscaffold.model.module.lifecycle.workflow.resolved.exception (from resolved/exception/resolved_workflow_pack_exceptions.py): SEInvalidResolvedWorkflowPackException(SEInvalidModelException), then SEResolvedWorkflowPackInvalidChain, SEResolvedWorkflowPackInvalidOrigins.\nModule hscaffold.model.module.lifecycle.workflow.merge.merge\n  class ExtensionMerge(BaseModel): one team extension merged three ways with a newer base.\n    extension: PackExtension (hscaffold.model.engine.managed.layer.extension.extension; the team extension as it is now)\n    version: str (the base version offered, stripped, non-empty; else SEExtensionMergeInvalidVersion)\n    merge: PackMerge (hscaffold.model.engine.managed.layer.merge.merge: items, overlaps, clean)\n  hscaffold.model.module.lifecycle.workflow.merge.exception (from merge/exception/extension_merge_exceptions.py): SEInvalidExtensionMergeException(SEInvalidModelException), then SEExtensionMergeInvalidVersion.\nhscaffold.model.module.lifecycle.workflow.plan.plan.WorkflowUpdatePlan keeps changes, refusals and idle, plus:\n  merges: List[ExtensionMerge] = [] (a list; else SEWorkflowUpdatePlanInvalidMerges, added to plan/exception/workflow_update_plan_exceptions.py and the sorted __all__ of plan/exception/__init__.py)\n  @property overlaps -> int: the number of overlaps of every merge.",
    "done_when": "`uv run ruff check tests/model/module/lifecycle/workflow` passes and `uv run pytest tests/model/module/lifecycle/workflow` fails only on the new cases, for want of the interface.",
    "interface": "Models: Pydantic v2 BaseModel with ConfigDict(extra=\"forbid\", frozen=True), Field(description=...) on every field, validate_<field> with mode=\"before\".\n\nModule hscaffold.model.module.lifecycle.workflow.resolved.resolved\n  class ResolvedWorkflowPack(BaseModel): a workflow pack as it runs, with the packs that made it.\n    pack: WorkflowPack (hscaffold.model.engine.orchestrator.pack.pack)\n    chain: List[str] (non-empty, each \"<name>@<version>\", from the deepest base up to the pack itself; else SEResolvedWorkflowPackInvalidChain)\n    origins: Dict[str, str] (each step name of pack -> the name of the pack that set it; a step missing or a key that is no step raises SEResolvedWorkflowPackInvalidOrigins in @model_validator(mode=\"after\"))\n    @property extends_nothing -> bool: len(chain) == 1.\n  hscaffold.model.module.lifecycle.workflow.resolved.exception (from resolved/exception/resolved_workflow_pack_exceptions.py): SEInvalidResolvedWorkflowPackException(SEInvalidModelException), then SEResolvedWorkflowPackInvalidChain, SEResolvedWorkflowPackInvalidOrigins.\nModule hscaffold.model.module.lifecycle.workflow.merge.merge\n  class ExtensionMerge(BaseModel): one team extension merged three ways with a newer base.\n    extension: PackExtension (hscaffold.model.engine.managed.layer.extension.extension; the team extension as it is now)\n    version: str (the base version offered, stripped, non-empty; else SEExtensionMergeInvalidVersion)\n    merge: PackMerge (hscaffold.model.engine.managed.layer.merge.merge: items, overlaps, clean)\n  hscaffold.model.module.lifecycle.workflow.merge.exception (from merge/exception/extension_merge_exceptions.py): SEInvalidExtensionMergeException(SEInvalidModelException), then SEExtensionMergeInvalidVersion.\nhscaffold.model.module.lifecycle.workflow.plan.plan.WorkflowUpdatePlan keeps changes, refusals and idle, plus:\n  merges: List[ExtensionMerge] = [] (a list; else SEWorkflowUpdatePlanInvalidMerges, added to plan/exception/workflow_update_plan_exceptions.py and the sorted __all__ of plan/exception/__init__.py)\n  @property overlaps -> int: the number of overlaps of every merge.",
    "wave": 1
  },
  {
    "id": "K12",
    "title": "Tests: WorkflowExtension reads, resolves and merges the team's workflow extensions",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/workflow/extension/extension/test_read.py",
      "tests/module/lifecycle/workflow/extension/extension/test_resolve.py",
      "tests/module/lifecycle/workflow/extension/extension/test_merges.py",
      "tests/module/lifecycle/workflow/extension/extension/helpers.py",
      "tests/module/lifecycle/workflow/extension/extension/conftest.py"
    ],
    "brief": "Write failing tests for WorkflowExtension, the team's workflow extensions in `.hscaffold/workflows/`. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 2, 5, 6, 7 and 8; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md); BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md). One Test class per file. test_read: is_extension for an extension, a full copy and a missing file; read refusing an unreadable or invalid file; blank of `default` (no change, the shipped version and engine, extends `default@>=<v>,<<major+1>>`, base `<v>`); render giving the same bytes twice with LF line ends; write. test_resolve: a full copy or a shipped pack giving a chain of one (extends_nothing) with every origin its own name; an extension named `default` that extends `default` resolved on the shipped pack; a chain of two team extensions with each step's origin; a loop, a chain deeper than three and a missing base refused; a range excluding the base's version refused; an extension that removes the plan's approval refused with SEPackLayerControlError. test_merges: pin a workflow pack at two versions in a local Git source, as tests/module/lifecycle/workflow/update/update/conftest.py and helpers.py do (import them by full path, change nothing there), and cover a merge without overlap and one with an overlap, with a catalogue change giving []. Run coroutines through asyncio.run. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): Module hscaffold.module.lifecycle.workflow.extension.extension\n  class WorkflowExtension: the team's own workflow extensions (REQ-T06-26).\n    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"workflows\")\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, root: Path, engine_version: Optional[str] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None (source: PackSource(root, engine_version) of hscaffold.extension.registry.source.source when None)\n    def folder(self) -> Path: root / \".hscaffold\" / \"workflows\".\n    def path(self, name: str) -> Path: folder() / f\"{name}.yaml\".\n    def is_extension(self, name: str) -> bool: True when the team file exists and is a mapping holding the key PackExtension.KEY (\"extends\"); False for a full copy or a missing file.\n    def read(self, name: str) -> PackExtension: raises SEPackLayerUnreadableError (unreadable, not UTF-8, not YAML) and SEPackLayerChangeError (invalid, or a name other than the file's stem).\n    def blank(self, source: str, name: str) -> PackExtension: an extension of the shipped pack source (WorkflowPackFile(version=engine_version).read(source)) with no change: name, the shipped version and engine, extends f\"{source}@>={v},<{major + 1}\" (v the shipped version, major its first number), base v.\n    def render(self, extension: PackExtension) -> bytes: the YAML of extension.model_dump(mode=\"json\", by_alias=True, exclude_none=True), keys in model order, UTF-8 with LF line ends, the same bytes on every system.\n    def write(self, extension: PackExtension) -> None: writes path(extension.name) whole, through a temporary file beside it, creating the folder.\n    def resolve(self, name: str) -> ResolvedWorkflowPack: a full pack (a team copy, else the shipped pack) gives chain [f\"{name}@{version}\"] and every origin name. An extension is resolved from the deepest base up, with PackChain (hscaffold.engine.managed.layer.chain.chain) and WorkflowPackLayering (hscaffold.engine.managed.layer.workflow.workflow). The base of an extension is the team file of its name, but when the base has the extension's own name it is the workflow pack pinned in the lock (read from the PackSource store folder of kind workflow), and then the shipped pack. The base's version must lie inside extends (SEPackLayerBaseRangeError). The resolved WorkflowPack passes WorkflowPack's validation, every control included. Raises SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError, SEPackLayerControlError, SEPackLayerChangeError, SEPackLayerUnreadableError (hscaffold.engine.managed.layer.exception), and the WorkflowPackFile errors of a base (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded).\n    def extensions_of(self, base: str) -> List[PackExtension]: the team extensions whose extends.name is base, sorted by name.\n    def merges(self, change: PackChange) -> List[ExtensionMerge]: for an offered update of a pinned workflow pack (PackChange of hscaffold.model.module.lifecycle.workflow.change.change: preview, current, differences), one ExtensionMerge(extension, version=change.preview.pin.version, merge) per team extension of change.current.name whose extends holds the offered version. ancestor is the pack in the store at the pinned version; offered is WorkflowPackFile(folder=change.preview.checkout, version=engine_version).read(name); merge = WorkflowPackLayering().merge(ancestor, extension, offered, name). Returns [] for a catalogue.\nModels used: PackExtension (name, version, engine, extends: PackBase with name, range, text, contains(version), base, changes) of hscaffold.model.engine.managed.layer.extension.extension; ResolvedWorkflowPack (pack, chain, origins, extends_nothing) of hscaffold.model.module.lifecycle.workflow.resolved.resolved; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) of hscaffold.model.engine.managed.layer.merge.merge.",
    "done_when": "`uv run ruff check tests/module/lifecycle/workflow/extension` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/lifecycle/workflow/extension` fails only because the module is missing.",
    "interface": "Module hscaffold.module.lifecycle.workflow.extension.extension\n  class WorkflowExtension: the team's own workflow extensions (REQ-T06-26).\n    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"workflows\")\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, root: Path, engine_version: Optional[str] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None (source: PackSource(root, engine_version) of hscaffold.extension.registry.source.source when None)\n    def folder(self) -> Path: root / \".hscaffold\" / \"workflows\".\n    def path(self, name: str) -> Path: folder() / f\"{name}.yaml\".\n    def is_extension(self, name: str) -> bool: True when the team file exists and is a mapping holding the key PackExtension.KEY (\"extends\"); False for a full copy or a missing file.\n    def read(self, name: str) -> PackExtension: raises SEPackLayerUnreadableError (unreadable, not UTF-8, not YAML) and SEPackLayerChangeError (invalid, or a name other than the file's stem).\n    def blank(self, source: str, name: str) -> PackExtension: an extension of the shipped pack source (WorkflowPackFile(version=engine_version).read(source)) with no change: name, the shipped version and engine, extends f\"{source}@>={v},<{major + 1}\" (v the shipped version, major its first number), base v.\n    def render(self, extension: PackExtension) -> bytes: the YAML of extension.model_dump(mode=\"json\", by_alias=True, exclude_none=True), keys in model order, UTF-8 with LF line ends, the same bytes on every system.\n    def write(self, extension: PackExtension) -> None: writes path(extension.name) whole, through a temporary file beside it, creating the folder.\n    def resolve(self, name: str) -> ResolvedWorkflowPack: a full pack (a team copy, else the shipped pack) gives chain [f\"{name}@{version}\"] and every origin name. An extension is resolved from the deepest base up, with PackChain (hscaffold.engine.managed.layer.chain.chain) and WorkflowPackLayering (hscaffold.engine.managed.layer.workflow.workflow). The base of an extension is the team file of its name, but when the base has the extension's own name it is the workflow pack pinned in the lock (read from the PackSource store folder of kind workflow), and then the shipped pack. The base's version must lie inside extends (SEPackLayerBaseRangeError). The resolved WorkflowPack passes WorkflowPack's validation, every control included. Raises SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError, SEPackLayerControlError, SEPackLayerChangeError, SEPackLayerUnreadableError (hscaffold.engine.managed.layer.exception), and the WorkflowPackFile errors of a base (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded).\n    def extensions_of(self, base: str) -> List[PackExtension]: the team extensions whose extends.name is base, sorted by name.\n    def merges(self, change: PackChange) -> List[ExtensionMerge]: for an offered update of a pinned workflow pack (PackChange of hscaffold.model.module.lifecycle.workflow.change.change: preview, current, differences), one ExtensionMerge(extension, version=change.preview.pin.version, merge) per team extension of change.current.name whose extends holds the offered version. ancestor is the pack in the store at the pinned version; offered is WorkflowPackFile(folder=change.preview.checkout, version=engine_version).read(name); merge = WorkflowPackLayering().merge(ancestor, extension, offered, name). Returns [] for a catalogue.\nModels used: PackExtension (name, version, engine, extends: PackBase with name, range, text, contains(version), base, changes) of hscaffold.model.engine.managed.layer.extension.extension; ResolvedWorkflowPack (pack, chain, origins, extends_nothing) of hscaffold.model.module.lifecycle.workflow.resolved.resolved; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) of hscaffold.model.engine.managed.layer.merge.merge.",
    "wave": 1
  },
  {
    "id": "K13",
    "title": "Tests: workflow new writes an extension, --copy a copy, check and explain an extension",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/workflow/custom/custom/test_new.py",
      "tests/module/lifecycle/workflow/custom/custom/test_check.py",
      "tests/module/lifecycle/workflow/custom/custom/test_explain.py",
      "tests/module/lifecycle/workflow/custom/custom/test_extension.py",
      "tests/module/lifecycle/workflow/diagram/test_diagram.py"
    ],
    "brief": "Change the tests of CustomWorkflow and WorkflowDiagram to the new behaviour. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2, 6, 7 and 8; UC-F3-08 A4 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md); BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md); D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Cases: `new` (default) writes an extension of the shipped `default` at its version with no change, after approval, and a second run prints \"Already up to date.\"; `new(copy=True)` writes the whole copy as the current tests expect (move today's copy assertions there); `check` of an extension validates the resolved pack, and refuses one that removes the plan's approval with SEPackLayerControlError; `explain` of a copied pack writes \"Extends nothing.\" and the unchanged diagram; `explain` of an extension writes \"Extends default@<v>.\" and the steps it set carry \"set by <its name>\". test_extension.py (TestCustomWorkflowExtension) holds a copied pack written before this ticket running unchanged through check and explain. In test_diagram.py, add label with an origin and draw with origins, leaving the existing cases untouched. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.custom.custom.CustomWorkflow (constructor unchanged: root, engine_version=None, assume_yes=False, console=None, logger=None):\n  def new(self, source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode: copy=True writes the whole copy, as before. Otherwise it writes WorkflowExtension.blank(source, name or source), rendered by WorkflowExtension.render, to WorkflowExtension.path(name), after the same approval (QUESTION, COMMAND). The same bytes already there print \"Already up to date.\" and return SUCCESS; a different file raises SEWorkflowPackExists. FAILURE with no terminal and no --yes.\n  def check(self, name: str = \"default\") -> ExitCode: for an extension (WorkflowExtension.is_extension), it validates the resolved pack (WorkflowExtension.resolve), refuses a provider's word in the extension file's text (WorkflowPackCheck().ensure_text(name, text)) and checks each full pack of the chain as before; a full pack is checked as before. Prints \"The workflow pack {name} is valid.\" and returns SUCCESS. Raises the SEPackLayer* errors of resolve (hscaffold.engine.managed.layer.exception), SEWorkflowPackCheckNotNeutral and the existing errors.\n  def explain(self, name: str = \"default\") -> ExitCode: writes \"Extends nothing.\" for a pack with no extends, else f\"Extends {bases}.\" where bases are the chain entries below the pack, deepest first, joined by \", \" (such as \"Extends default@1.4.0.\"); then the lines of WorkflowDiagram.draw(resolved.pack, resolved.origins) for an extension, or WorkflowDiagram.draw(pack) for a full pack.\nhscaffold.module.lifecycle.workflow.diagram.diagram.WorkflowDiagram:\n  def label(self, step: WorkflowStep, origin: Optional[str] = None) -> str: as before, plus the words f\"set by {origin}\" when origin is given.\n  def draw(self, pack: WorkflowPack, origins: Optional[Mapping[str, str]] = None) -> str: as before; with origins, each step's label names the pack that set it. Without origins the text is byte for byte what it was.\nUses WorkflowExtension (hscaffold.module.lifecycle.workflow.extension.extension): is_extension(name) -> bool, read(name) -> PackExtension, blank(source, name) -> PackExtension, render(extension) -> bytes, path(name) -> Path, resolve(name) -> ResolvedWorkflowPack (pack, chain of \"<name>@<version>\" deepest first, origins step -> pack name, extends_nothing).",
    "done_when": "`uv run ruff check tests/module/lifecycle/workflow` passes and `uv run pytest tests/module/lifecycle/workflow/custom tests/module/lifecycle/workflow/diagram` fails only on the new cases, for want of the interface.",
    "interface": "hscaffold.module.lifecycle.workflow.custom.custom.CustomWorkflow (constructor unchanged: root, engine_version=None, assume_yes=False, console=None, logger=None):\n  def new(self, source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode: copy=True writes the whole copy, as before. Otherwise it writes WorkflowExtension.blank(source, name or source), rendered by WorkflowExtension.render, to WorkflowExtension.path(name), after the same approval (QUESTION, COMMAND). The same bytes already there print \"Already up to date.\" and return SUCCESS; a different file raises SEWorkflowPackExists. FAILURE with no terminal and no --yes.\n  def check(self, name: str = \"default\") -> ExitCode: for an extension (WorkflowExtension.is_extension), it validates the resolved pack (WorkflowExtension.resolve), refuses a provider's word in the extension file's text (WorkflowPackCheck().ensure_text(name, text)) and checks each full pack of the chain as before; a full pack is checked as before. Prints \"The workflow pack {name} is valid.\" and returns SUCCESS. Raises the SEPackLayer* errors of resolve (hscaffold.engine.managed.layer.exception), SEWorkflowPackCheckNotNeutral and the existing errors.\n  def explain(self, name: str = \"default\") -> ExitCode: writes \"Extends nothing.\" for a pack with no extends, else f\"Extends {bases}.\" where bases are the chain entries below the pack, deepest first, joined by \", \" (such as \"Extends default@1.4.0.\"); then the lines of WorkflowDiagram.draw(resolved.pack, resolved.origins) for an extension, or WorkflowDiagram.draw(pack) for a full pack.\nhscaffold.module.lifecycle.workflow.diagram.diagram.WorkflowDiagram:\n  def label(self, step: WorkflowStep, origin: Optional[str] = None) -> str: as before, plus the words f\"set by {origin}\" when origin is given.\n  def draw(self, pack: WorkflowPack, origins: Optional[Mapping[str, str]] = None) -> str: as before; with origins, each step's label names the pack that set it. Without origins the text is byte for byte what it was.\nUses WorkflowExtension (hscaffold.module.lifecycle.workflow.extension.extension): is_extension(name) -> bool, read(name) -> PackExtension, blank(source, name) -> PackExtension, render(extension) -> bytes, path(name) -> Path, resolve(name) -> ResolvedWorkflowPack (pack, chain of \"<name>@<version>\" deepest first, origins step -> pack name, extends_nothing).",
    "wave": 1
  },
  {
    "id": "K14",
    "title": "Tests: workflow update merges the team's extensions three ways and asks about overlaps",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/lifecycle/workflow/update/update/extension/test_merge.py",
      "tests/module/lifecycle/workflow/update/update/extension/test_overlap.py",
      "tests/module/lifecycle/workflow/update/update/extension/helpers.py",
      "tests/module/lifecycle/workflow/update/update/extension/conftest.py",
      "tests/module/lifecycle/workflow/preview/test_preview.py"
    ],
    "brief": "Write failing tests for criteria 5, 6 and 10 of REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) in `workflow update`. Also read BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) and the overlap line of S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md). tests/module/lifecycle/workflow/update/update/ is at the folder limit (5 of 5), so the new tests go in its sub-folder extension/. Import the existing helpers.py and conftest fixtures of update/update/ by full path, without changing them. Build a workflow base pack at two versions in a local Git source, pinned at the first, and a team extension of it. test_merge.py: the non-overlapping changes of the base and of the extension both survive the update, and the extension's `base` is the new version. test_overlap.py: an overlap is asked with \"keep-extension\" first and as the default; take-base drops the change from the extension; a declined confirmation keeps the old base pinned and the extension unchanged; with --yes, or with no terminal, an overlap writes nothing, returns FAILURE and keeps the old base. Drive the console as the existing update tests do. Run coroutines through asyncio.run. In test_preview.py, add the merge and overlap lines to TestWorkflowUpdatePreview. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.update.update.WorkflowUpdate keeps its constructor (root, engine_version=None, dry_run=False, assume_yes=False, console=None, source=None, logger=None) and adds self.extensions = WorkflowExtension(root, engine_version, source=self.source) and self.merger = ThreeWayPackMerge():\n  OVERLAP_QUESTION: ClassVar[str] = \"Overlap in {name}, {key} {setting}: which to keep?\"\n  async def plan(self) -> WorkflowUpdatePlan: as before, and plan.merges holds WorkflowExtension.merges(change) for every workflow change.\n  def settle(self, plan: WorkflowUpdatePlan) -> Optional[List[PackExtension]]: asks each overlap of each merge through a ChoicePrompt (hscaffold.core.terminal.prompt.choice.choice: console, question, answer_from, choices, default) whose choices are [OverlapChoice.KEEP_EXTENSION.value, OverlapChoice.TAKE_BASE.value], \"keep-extension\" first and the default. Returns ThreeWayPackMerge.settle(merge.merge, merge.extension, choices, merge.version) for each merge, or None, asking nothing, when an overlap cannot be asked (assume_yes, or no terminal).\n  def apply(self, plan: WorkflowUpdatePlan, extensions: Sequence[PackExtension] = ()) -> List[PackPin]: installs the pins as before, then writes each extension with WorkflowExtension.write. A failed write puts the lock, the store and the extension files back, and the error propagates.\n  async def update(self, rollback: Optional[str] = None) -> ExitCode: preview and confirmation as before. When the plan has an overlap and settle gives None, it prints that the overlaps wait for the person, writes nothing and returns ExitCode.FAILURE, so the old base stays pinned. A declined confirmation writes nothing. After the answers it calls apply(plan, extensions), where a clean merge's extension is merge.extension.with_base(merge.version).\nhscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview.display(plan) prints, after the packs, one line per merge f\"{extension.name} extends {extension.extends.name}: merged with {version}, {n} overlaps.\" and one line per overlap f\"? overlap   {extension.name} {key} {setting}: keep the extension's (recommended), take the base's\".\nModels: WorkflowUpdatePlan (changes, refusals, merges: List[ExtensionMerge], idle, overlaps -> int) of hscaffold.model.module.lifecycle.workflow.plan.plan; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) and PackOverlap (key, setting, base, extension, offered) of hscaffold.model.engine.managed.layer; PackExtension (with_base, without, base) of hscaffold.model.engine.managed.layer.extension.extension; OverlapChoice of hscaffold.model.engine.managed.layer.enums.",
    "done_when": "`uv run ruff check tests/module/lifecycle/workflow` passes, `uv run pytest tests/convention -n 2` passes, and `uv run pytest tests/module/lifecycle/workflow/update/update/extension tests/module/lifecycle/workflow/preview` fails only on the new cases, for want of the interface.",
    "interface": "hscaffold.module.lifecycle.workflow.update.update.WorkflowUpdate keeps its constructor (root, engine_version=None, dry_run=False, assume_yes=False, console=None, source=None, logger=None) and adds self.extensions = WorkflowExtension(root, engine_version, source=self.source) and self.merger = ThreeWayPackMerge():\n  OVERLAP_QUESTION: ClassVar[str] = \"Overlap in {name}, {key} {setting}: which to keep?\"\n  async def plan(self) -> WorkflowUpdatePlan: as before, and plan.merges holds WorkflowExtension.merges(change) for every workflow change.\n  def settle(self, plan: WorkflowUpdatePlan) -> Optional[List[PackExtension]]: asks each overlap of each merge through a ChoicePrompt (hscaffold.core.terminal.prompt.choice.choice: console, question, answer_from, choices, default) whose choices are [OverlapChoice.KEEP_EXTENSION.value, OverlapChoice.TAKE_BASE.value], \"keep-extension\" first and the default. Returns ThreeWayPackMerge.settle(merge.merge, merge.extension, choices, merge.version) for each merge, or None, asking nothing, when an overlap cannot be asked (assume_yes, or no terminal).\n  def apply(self, plan: WorkflowUpdatePlan, extensions: Sequence[PackExtension] = ()) -> List[PackPin]: installs the pins as before, then writes each extension with WorkflowExtension.write. A failed write puts the lock, the store and the extension files back, and the error propagates.\n  async def update(self, rollback: Optional[str] = None) -> ExitCode: preview and confirmation as before. When the plan has an overlap and settle gives None, it prints that the overlaps wait for the person, writes nothing and returns ExitCode.FAILURE, so the old base stays pinned. A declined confirmation writes nothing. After the answers it calls apply(plan, extensions), where a clean merge's extension is merge.extension.with_base(merge.version).\nhscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview.display(plan) prints, after the packs, one line per merge f\"{extension.name} extends {extension.extends.name}: merged with {version}, {n} overlaps.\" and one line per overlap f\"? overlap   {extension.name} {key} {setting}: keep the extension's (recommended), take the base's\".\nModels: WorkflowUpdatePlan (changes, refusals, merges: List[ExtensionMerge], idle, overlaps -> int) of hscaffold.model.module.lifecycle.workflow.plan.plan; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) and PackOverlap (key, setting, base, extension, offered) of hscaffold.model.engine.managed.layer; PackExtension (with_base, without, base) of hscaffold.model.engine.managed.layer.extension.extension; OverlapChoice of hscaffold.model.engine.managed.layer.enums.",
    "wave": 1
  },
  {
    "id": "K15",
    "title": "Tests: hscaffold workflow new --copy",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/workflow/test_workflow.py"
    ],
    "brief": "Extend the tests of WorkflowCommand: `hscaffold workflow new --from default` now writes an extension, and `--copy` writes the whole copy (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Through Typer's CliRunner, as the existing tests do, cover: `workflow new --from default --yes` writing a file holding `extends: default@`; `workflow new --from default --copy --yes` writing a file with `steps:` and no `extends`; the help of `new` listing `--copy`. Keep the existing cases.\n\nInterface (the tests and the code meet on it): hscaffold.command.workflow.WorkflowCommand (a command class: no logic, it calls a module):\n  COPY_HELP: ClassVar[str] = \"Write the whole copy of the pack instead of an extension of it.\"\n  NEW_HELP: ClassVar[str] = \"Write an extension of a shipped workflow pack into the project, to make your own.\"\n  def new(self, ctx: typer.Context, source: Annotated[str, typer.Option(\"--from\", help=WorkflowCommand.FROM_HELP)] = \"default\", name: Annotated[Optional[str], typer.Option(\"--name\", help=WorkflowCommand.NAME_HELP)] = None, copy: Annotated[bool, typer.Option(\"--copy\", help=WorkflowCommand.COPY_HELP)] = False, yes: Annotated[bool, typer.Option(\"--yes\", help=WorkflowCommand.YES_HELP)] = False) -> None: calls CustomWorkflow(self._roots().project, assume_yes=yes).new(source, name, copy) and leaves with its code.\nCustomWorkflow.new(source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode of hscaffold.module.lifecycle.workflow.custom.custom writes an extension of source (a YAML file with the key extends: \"<source>@<range>\") or, with copy=True, the whole copy (with steps and no extends), to .hscaffold/workflows/<name>.yaml.",
    "done_when": "`uv run ruff check tests/command/workflow` passes and `uv run pytest tests/command/workflow` fails only on the new cases, for want of the interface.",
    "interface": "hscaffold.command.workflow.WorkflowCommand (a command class: no logic, it calls a module):\n  COPY_HELP: ClassVar[str] = \"Write the whole copy of the pack instead of an extension of it.\"\n  NEW_HELP: ClassVar[str] = \"Write an extension of a shipped workflow pack into the project, to make your own.\"\n  def new(self, ctx: typer.Context, source: Annotated[str, typer.Option(\"--from\", help=WorkflowCommand.FROM_HELP)] = \"default\", name: Annotated[Optional[str], typer.Option(\"--name\", help=WorkflowCommand.NAME_HELP)] = None, copy: Annotated[bool, typer.Option(\"--copy\", help=WorkflowCommand.COPY_HELP)] = False, yes: Annotated[bool, typer.Option(\"--yes\", help=WorkflowCommand.YES_HELP)] = False) -> None: calls CustomWorkflow(self._roots().project, assume_yes=yes).new(source, name, copy) and leaves with its code.\nCustomWorkflow.new(source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode of hscaffold.module.lifecycle.workflow.custom.custom writes an extension of source (a YAML file with the key extends: \"<source>@<range>\") or, with copy=True, the whole copy (with steps and no extends), to .hscaffold/workflows/<name>.yaml.",
    "wave": 1
  },
  {
    "id": "K16",
    "title": "Build the extension file models: enums, PackBase, LayerChange, PackExtension",
    "agent": "implementer",
    "depends_on": [
      "K01"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/layer/__init__.py",
      "src/hscaffold/model/engine/managed/layer/enums.py",
      "src/hscaffold/model/engine/managed/layer/base/__init__.py",
      "src/hscaffold/model/engine/managed/layer/base/base.py",
      "src/hscaffold/model/engine/managed/layer/base/exception/__init__.py",
      "src/hscaffold/model/engine/managed/layer/base/exception/pack_base_exceptions.py",
      "src/hscaffold/model/engine/managed/layer/change/__init__.py",
      "src/hscaffold/model/engine/managed/layer/change/change.py",
      "src/hscaffold/model/engine/managed/layer/change/exception/__init__.py",
      "src/hscaffold/model/engine/managed/layer/change/exception/layer_change_exceptions.py",
      "src/hscaffold/model/engine/managed/layer/extension/__init__.py",
      "src/hscaffold/model/engine/managed/layer/extension/extension.py",
      "src/hscaffold/model/engine/managed/layer/extension/exception/__init__.py",
      "src/hscaffold/model/engine/managed/layer/extension/exception/pack_extension_exceptions.py"
    ],
    "brief": "Create the models of a layered pack's file in src/hscaffold/model/engine/managed/layer/, so that the tests of K01 pass. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md). Follow AGENT.md, Models (D37): Pydantic models that import only hscaffold.model and hscaffold.core.exception, never log, have no @classmethod, keep their exceptions in exception/<model>_exceptions.py re-exported by a sorted __all__, a Google docstring with Attributes listing every attribute, and messages per the exception-and-log-messages skill (\"Invalid <field>: {value!r}.\" then \"Must be ...\"). Copy the shape of hscaffold.model.extension.registry.source.manifest.manifest and its exceptions.\n\nInterface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators named validate_<field> with mode=\"before\" raising their own exception, built with (cause: str, action: str) as every SEInvalidModelException subclass (hscaffold.core.exception) is.\n\nModule hscaffold.model.engine.managed.layer.enums\n- @unique class LayerOperation(StrEnum): ADD = \"add\", APPEND = \"append\", CHANGE = \"change\", OFF = \"off\", REMOVE = \"remove\", REPLACE = \"replace\".\n- @unique class OverlapChoice(StrEnum): KEEP_EXTENSION = \"keep-extension\", TAKE_BASE = \"take-base\".\n\nModule hscaffold.model.engine.managed.layer.base.base\n- class PackBase(BaseModel): the base an extension names, written \"<name>@<range>\".\n  - SEPARATOR: ClassVar[str] = \"@\"; NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  - name: str (kebab-case, stripped; else SEPackBaseInvalidName)\n  - range: str (normalised as EngineRange(text=value).text of hscaffold.model.extension.registry.source.range.range; an invalid range raises SEPackBaseInvalidRange)\n  - @model_validator(mode=\"before\") validate_text: a str is split at its first \"@\" into name and range; a mapping or a PackBase passes; any other value, or a str with no \"@\", raises SEPackBaseInvalidText.\n  - @property text -> str: f\"{name}@{range}\".\n  - def contains(self, version: str) -> bool: EngineRange(text=self.range).contains(version).\nModule hscaffold.model.engine.managed.layer.base.exception (re-exports in a sorted __all__, from base/exception/pack_base_exceptions.py): SEInvalidPackBaseException(SEInvalidModelException), then SEPackBaseInvalidName, SEPackBaseInvalidRange, SEPackBaseInvalidText, each a subclass of SEInvalidPackBaseException.\n\nModule hscaffold.model.engine.managed.layer.change.change\n- class LayerChange(BaseModel): one change an extension makes to its base.\n  - operation: LayerOperation (a member or its value; else SELayerChangeInvalidOperation)\n  - key: str (the step name, agent kind or rule ID changed; stripped, non-empty; else SELayerChangeInvalidKey)\n  - after: Optional[str] = None (only for ADD: the key the new item follows, None for the end; set on another operation raises SELayerChangeInvalidAfter)\n  - fields: Dict[str, JsonValue] = {} (a mapping with str keys; non-empty for ADD, REPLACE, CHANGE and APPEND, empty for REMOVE and OFF; else SELayerChangeInvalidFields)\n  - reason: Optional[str] = None (stripped; required and non-empty for OFF, refused on any other operation: SELayerChangeInvalidReason)\n  - the rules across fields are checked in @model_validator(mode=\"after\").\nModule hscaffold.model.engine.managed.layer.change.exception (from change/exception/layer_change_exceptions.py): SEInvalidLayerChangeException(SEInvalidModelException), then SELayerChangeInvalidAfter, SELayerChangeInvalidFields, SELayerChangeInvalidKey, SELayerChangeInvalidOperation, SELayerChangeInvalidReason.\n\nModule hscaffold.model.engine.managed.layer.extension.extension\n- class PackExtension(BaseModel): a pack that extends another and holds only its changes (REQ-T06-26). model_config also has alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True.\n  - KEY: ClassVar[str] = \"extends\"; NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"; VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n  - name: str (kebab-case; else SEPackExtensionInvalidName)\n  - version: str (dotted numbers; else SEPackExtensionInvalidVersion)\n  - engine: str (normalised by EngineRange; else SEPackExtensionInvalidEngine)\n  - extends: PackBase (a text or a mapping; an invalid one raises SEPackExtensionInvalidExtends from the PackBase error)\n  - base: Optional[str] = None (the exact version of the base it was last merged with, VERSION_PATTERN; else SEPackExtensionInvalidBase)\n  - changes: List[LayerChange] = [] (a list; else SEPackExtensionInvalidChanges); @model_validator(mode=\"after\"): two changes with one key raise SEPackExtensionDuplicateChange\n  - @field_serializer(\"extends\") gives extends.text, so model_dump(mode=\"json\", by_alias=True) writes extends as \"<name>@<range>\" and validates back.\n  - def with_base(self, version: str) -> PackExtension: a copy whose base is version.\n  - def without(self, key: str, setting: Optional[str] = None) -> PackExtension: a copy without the change of key, or, when setting is given and that change is a CHANGE or an APPEND, without that one field (the change dropped once no field is left); an equal copy when no change has the key.\nModule hscaffold.model.engine.managed.layer.extension.exception (from extension/exception/pack_extension_exceptions.py): SEInvalidPackExtensionException(SEInvalidModelException), then SEPackExtensionDuplicateChange, SEPackExtensionInvalidBase, SEPackExtensionInvalidChanges, SEPackExtensionInvalidEngine, SEPackExtensionInvalidExtends, SEPackExtensionInvalidName, SEPackExtensionInvalidVersion.",
    "done_when": "`uv run pytest tests/model/engine/managed/layer/test_enums.py tests/model/engine/managed/layer/base tests/model/engine/managed/layer/change tests/model/engine/managed/layer/extension -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators named validate_<field> with mode=\"before\" raising their own exception, built with (cause: str, action: str) as every SEInvalidModelException subclass (hscaffold.core.exception) is.\n\nModule hscaffold.model.engine.managed.layer.enums\n- @unique class LayerOperation(StrEnum): ADD = \"add\", APPEND = \"append\", CHANGE = \"change\", OFF = \"off\", REMOVE = \"remove\", REPLACE = \"replace\".\n- @unique class OverlapChoice(StrEnum): KEEP_EXTENSION = \"keep-extension\", TAKE_BASE = \"take-base\".\n\nModule hscaffold.model.engine.managed.layer.base.base\n- class PackBase(BaseModel): the base an extension names, written \"<name>@<range>\".\n  - SEPARATOR: ClassVar[str] = \"@\"; NAME_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*$\"\n  - name: str (kebab-case, stripped; else SEPackBaseInvalidName)\n  - range: str (normalised as EngineRange(text=value).text of hscaffold.model.extension.registry.source.range.range; an invalid range raises SEPackBaseInvalidRange)\n  - @model_validator(mode=\"before\") validate_text: a str is split at its first \"@\" into name and range; a mapping or a PackBase passes; any other value, or a str with no \"@\", raises SEPackBaseInvalidText.\n  - @property text -> str: f\"{name}@{range}\".\n  - def contains(self, version: str) -> bool: EngineRange(text=self.range).contains(version).\nModule hscaffold.model.engine.managed.layer.base.exception (re-exports in a sorted __all__, from base/exception/pack_base_exceptions.py): SEInvalidPackBaseException(SEInvalidModelException), then SEPackBaseInvalidName, SEPackBaseInvalidRange, SEPackBaseInvalidText, each a subclass of SEInvalidPackBaseException.\n\nModule hscaffold.model.engine.managed.layer.change.change\n- class LayerChange(BaseModel): one change an extension makes to its base.\n  - operation: LayerOperation (a member or its value; else SELayerChangeInvalidOperation)\n  - key: str (the step name, agent kind or rule ID changed; stripped, non-empty; else SELayerChangeInvalidKey)\n  - after: Optional[str] = None (only for ADD: the key the new item follows, None for the end; set on another operation raises SELayerChangeInvalidAfter)\n  - fields: Dict[str, JsonValue] = {} (a mapping with str keys; non-empty for ADD, REPLACE, CHANGE and APPEND, empty for REMOVE and OFF; else SELayerChangeInvalidFields)\n  - reason: Optional[str] = None (stripped; required and non-empty for OFF, refused on any other operation: SELayerChangeInvalidReason)\n  - the rules across fields are checked in @model_validator(mode=\"after\").\nModule hscaffold.model.engine.managed.layer.change.exception (from change/exception/layer_change_exceptions.py): SEInvalidLayerChangeException(SEInvalidModelException), then SELayerChangeInvalidAfter, SELayerChangeInvalidFields, SELayerChangeInvalidKey, SELayerChangeInvalidOperation, SELayerChangeInvalidReason.\n\nModule hscaffold.model.engine.managed.layer.extension.extension\n- class PackExtension(BaseModel): a pack that extends another and holds only its changes (REQ-T06-26). model_config also has alias_generator=lambda name: name.replace(\"_\", \"-\"), validate_by_alias=True, validate_by_name=True, serialize_by_alias=True.\n  - KEY: ClassVar[str] = \"extends\"; NAME_PATTERN: ClassVar[str] = r\"[a-z0-9]+(-[a-z0-9]+)*\"; VERSION_PATTERN: ClassVar[str] = r\"\\d+(\\.\\d+)*\"\n  - name: str (kebab-case; else SEPackExtensionInvalidName)\n  - version: str (dotted numbers; else SEPackExtensionInvalidVersion)\n  - engine: str (normalised by EngineRange; else SEPackExtensionInvalidEngine)\n  - extends: PackBase (a text or a mapping; an invalid one raises SEPackExtensionInvalidExtends from the PackBase error)\n  - base: Optional[str] = None (the exact version of the base it was last merged with, VERSION_PATTERN; else SEPackExtensionInvalidBase)\n  - changes: List[LayerChange] = [] (a list; else SEPackExtensionInvalidChanges); @model_validator(mode=\"after\"): two changes with one key raise SEPackExtensionDuplicateChange\n  - @field_serializer(\"extends\") gives extends.text, so model_dump(mode=\"json\", by_alias=True) writes extends as \"<name>@<range>\" and validates back.\n  - def with_base(self, version: str) -> PackExtension: a copy whose base is version.\n  - def without(self, key: str, setting: Optional[str] = None) -> PackExtension: a copy without the change of key, or, when setting is given and that change is a CHANGE or an APPEND, without that one field (the change dropped once no field is left); an equal copy when no change has the key.\nModule hscaffold.model.engine.managed.layer.extension.exception (from extension/exception/pack_extension_exceptions.py): SEInvalidPackExtensionException(SEInvalidModelException), then SEPackExtensionDuplicateChange, SEPackExtensionInvalidBase, SEPackExtensionInvalidChanges, SEPackExtensionInvalidEngine, SEPackExtensionInvalidExtends, SEPackExtensionInvalidName, SEPackExtensionInvalidVersion.",
    "wave": 2
  },
  {
    "id": "K20",
    "title": "Build the layering errors and PackChain",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/engine/managed/layer/__init__.py",
      "src/hscaffold/engine/managed/layer/exception/__init__.py",
      "src/hscaffold/engine/managed/layer/exception/pack_layer_errors.py",
      "src/hscaffold/engine/managed/layer/chain/__init__.py",
      "src/hscaffold/engine/managed/layer/chain/chain.py"
    ],
    "brief": "Create the engine package src/hscaffold/engine/managed/layer/, with the SEPackLayerError family and PackChain, which orders a chain of extensions from the deepest base up and refuses a loop or a chain longer than three (REQ-T06-26 criterion 8, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; D61, docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). The package sits beside the engine's three-way merge of overrides (REQ-T07-07, docs/specs/03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md). Follow AGENT.md (Layers D54: engine imports only engine, extension, core and model; Logging; Messages; Exceptions; banners). The tests are K05's.\n\nInterface (the tests and the code meet on it): Module hscaffold.engine.managed.layer.exception (re-exports in a sorted __all__) from engine/managed/layer/exception/pack_layer_errors.py:\n  class SEPackLayerError(SEError) (SEError of hscaffold.core.exception), built with (cause: str, action: str); then its subclasses: SEPackLayerBaseMissingError (a base names no pack known), SEPackLayerBaseRangeError (the base's version is outside the range of extends), SEPackLayerChangeError (a change the kind does not allow, or that does not apply), SEPackLayerControlError (a change that removes or weakens a control of the person, BR-F5-12, or widens the read-only tools of the planner or the reviewer), SEPackLayerLoopError (a chain that comes back to a pack), SEPackLayerTooDeepError (a chain longer than three extensions), SEPackLayerUnreadableError (an extension file that cannot be read, is not UTF-8 or is not YAML).\nModule hscaffold.engine.managed.layer.chain.chain\n  class PackChain:\n    DEPTH_MAX: ClassVar[int] = 3\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]\n      bases maps each pack known to the key of the pack it extends, None for a full pack. Returns the keys from the deepest base (a full pack) up to name, [name] for a full pack. Raises SEPackLayerBaseMissingError when name or a base is no key of bases, SEPackLayerLoopError when a key comes back, SEPackLayerTooDeepError when more than DEPTH_MAX extensions lie above the full pack. Logs at ERROR before each raise and at DEBUG the chain found.",
    "done_when": "`uv run pytest tests/engine/managed/layer/exception tests/engine/managed/layer/chain -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.engine.managed.layer.exception (re-exports in a sorted __all__) from engine/managed/layer/exception/pack_layer_errors.py:\n  class SEPackLayerError(SEError) (SEError of hscaffold.core.exception), built with (cause: str, action: str); then its subclasses: SEPackLayerBaseMissingError (a base names no pack known), SEPackLayerBaseRangeError (the base's version is outside the range of extends), SEPackLayerChangeError (a change the kind does not allow, or that does not apply), SEPackLayerControlError (a change that removes or weakens a control of the person, BR-F5-12, or widens the read-only tools of the planner or the reviewer), SEPackLayerLoopError (a chain that comes back to a pack), SEPackLayerTooDeepError (a chain longer than three extensions), SEPackLayerUnreadableError (an extension file that cannot be read, is not UTF-8 or is not YAML).\nModule hscaffold.engine.managed.layer.chain.chain\n  class PackChain:\n    DEPTH_MAX: ClassVar[int] = 3\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def order(self, name: str, bases: Mapping[str, Optional[str]]) -> List[str]\n      bases maps each pack known to the key of the pack it extends, None for a full pack. Returns the keys from the deepest base (a full pack) up to name, [name] for a full pack. Raises SEPackLayerBaseMissingError when name or a base is no key of bases, SEPackLayerLoopError when a key comes back, SEPackLayerTooDeepError when more than DEPTH_MAX extensions lie above the full pack. Logs at ERROR before each raise and at DEBUG the chain found.",
    "wave": 2
  },
  {
    "id": "K17",
    "title": "Build the merge models: PackItem, PackOverlap, PackMerge, LayerPolicy",
    "agent": "implementer",
    "depends_on": [
      "K02",
      "K16"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/layer/item/__init__.py",
      "src/hscaffold/model/engine/managed/layer/item/item.py",
      "src/hscaffold/model/engine/managed/layer/item/exception/__init__.py",
      "src/hscaffold/model/engine/managed/layer/item/exception/pack_item_exceptions.py",
      "src/hscaffold/model/engine/managed/layer/overlap/__init__.py",
      "src/hscaffold/model/engine/managed/layer/overlap/overlap.py",
      "src/hscaffold/model/engine/managed/layer/overlap/exception/__init__.py",
      "src/hscaffold/model/engine/managed/layer/overlap/exception/pack_overlap_exceptions.py",
      "src/hscaffold/model/engine/managed/layer/merge/__init__.py",
      "src/hscaffold/model/engine/managed/layer/merge/merge.py",
      "src/hscaffold/model/engine/managed/layer/merge/exception/__init__.py",
      "src/hscaffold/model/engine/managed/layer/merge/exception/pack_merge_exceptions.py",
      "src/hscaffold/model/engine/managed/layer/policy/__init__.py",
      "src/hscaffold/model/engine/managed/layer/policy/policy.py",
      "src/hscaffold/model/engine/managed/layer/policy/exception/__init__.py",
      "src/hscaffold/model/engine/managed/layer/policy/exception/layer_policy_exceptions.py"
    ],
    "brief": "Create the models the layering works on in src/hscaffold/model/engine/managed/layer/ (item/, overlap/, merge/, policy/), so that the tests of K02 pass. K16 created the package's `__init__.py` and enums.py: leave them as they are. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Follow AGENT.md, Models (D37) and Exceptions: no logging, no @classmethod, grouped exception files with a sorted __all__, complete Google docstrings.\n\nInterface (the tests and the code meet on it): All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators validate_<field> with mode=\"before\" raising their own SEInvalidModelException subclass built with (cause: str, action: str). LayerOperation is the StrEnum of hscaffold.model.engine.managed.layer.enums (ADD \"add\", APPEND \"append\", CHANGE \"change\", OFF \"off\", REMOVE \"remove\", REPLACE \"replace\").\n\nModule hscaffold.model.engine.managed.layer.item.item\n- class PackItem(BaseModel): one keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.\n  - key: str (stripped, non-empty; else SEPackItemInvalidKey)\n  - fields: Dict[str, JsonValue] (a mapping with str keys; else SEPackItemInvalidFields)\n  - origin: str (the name of the pack that set the item, stripped, non-empty; else SEPackItemInvalidOrigin)\nModule hscaffold.model.engine.managed.layer.item.exception (from item/exception/pack_item_exceptions.py): SEInvalidPackItemException(SEInvalidModelException), then SEPackItemInvalidFields, SEPackItemInvalidKey, SEPackItemInvalidOrigin.\n\nModule hscaffold.model.engine.managed.layer.overlap.overlap\n- class PackOverlap(BaseModel): a change of the extension and a change of the base on one setting of one item.\n  - WHOLE: ClassVar[str] = \"*\" (the setting of an overlap on the whole item)\n  - key: str (stripped, non-empty; else SEPackOverlapInvalidKey)\n  - setting: str (a field name or WHOLE, stripped, non-empty; else SEPackOverlapInvalidSetting)\n  - base: JsonValue = None (the value in the base the extension was made against)\n  - extension: JsonValue = None (the extension's value)\n  - offered: JsonValue = None (the new base's value)\nModule hscaffold.model.engine.managed.layer.overlap.exception (from overlap/exception/pack_overlap_exceptions.py): SEInvalidPackOverlapException(SEInvalidModelException), then SEPackOverlapInvalidKey, SEPackOverlapInvalidSetting.\n\nModule hscaffold.model.engine.managed.layer.merge.merge\n- class PackMerge(BaseModel): the result of a three-way merge.\n  - items: List[PackItem] (a list; else SEPackMergeInvalidItems); @model_validator(mode=\"after\"): two items with one key raise SEPackMergeDuplicateItem\n  - overlaps: List[PackOverlap] = [] (a list; else SEPackMergeInvalidOverlaps)\n  - @property clean -> bool: True when overlaps is empty.\nModule hscaffold.model.engine.managed.layer.merge.exception (from merge/exception/pack_merge_exceptions.py): SEInvalidPackMergeException(SEInvalidModelException), then SEPackMergeDuplicateItem, SEPackMergeInvalidItems, SEPackMergeInvalidOverlaps.\n\nModule hscaffold.model.engine.managed.layer.policy.policy\n- class LayerPolicy(BaseModel): what an extension of one kind of pack may change.\n  - operations: List[LayerOperation] (a non-empty list of members or values; else SELayerPolicyInvalidOperations)\n  - settings: List[str] = [] (the fields a CHANGE may set, empty for any; a list of non-empty str, else SELayerPolicyInvalidSettings)\n  - appendable: List[str] = [] (the fields an APPEND may extend; else SELayerPolicyInvalidAppendable)\n  - protected: List[str] = [] (the keys no REMOVE, OFF or REPLACE may touch, the person's controls; else SELayerPolicyInvalidProtected)\n  - def allows(self, operation: LayerOperation) -> bool: whether operations holds it.\nModule hscaffold.model.engine.managed.layer.policy.exception (from policy/exception/layer_policy_exceptions.py): SEInvalidLayerPolicyException(SEInvalidModelException), then SELayerPolicyInvalidAppendable, SELayerPolicyInvalidOperations, SELayerPolicyInvalidProtected, SELayerPolicyInvalidSettings.",
    "done_when": "`uv run pytest tests/model/engine/managed/layer -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "All models: Pydantic v2 BaseModel with model_config = ConfigDict(extra=\"forbid\", frozen=True), every field with Field(description=...), validators validate_<field> with mode=\"before\" raising their own SEInvalidModelException subclass built with (cause: str, action: str). LayerOperation is the StrEnum of hscaffold.model.engine.managed.layer.enums (ADD \"add\", APPEND \"append\", CHANGE \"change\", OFF \"off\", REMOVE \"remove\", REPLACE \"replace\").\n\nModule hscaffold.model.engine.managed.layer.item.item\n- class PackItem(BaseModel): one keyed item of a pack (a workflow step, an agent definition, a rule), as the layering works on it.\n  - key: str (stripped, non-empty; else SEPackItemInvalidKey)\n  - fields: Dict[str, JsonValue] (a mapping with str keys; else SEPackItemInvalidFields)\n  - origin: str (the name of the pack that set the item, stripped, non-empty; else SEPackItemInvalidOrigin)\nModule hscaffold.model.engine.managed.layer.item.exception (from item/exception/pack_item_exceptions.py): SEInvalidPackItemException(SEInvalidModelException), then SEPackItemInvalidFields, SEPackItemInvalidKey, SEPackItemInvalidOrigin.\n\nModule hscaffold.model.engine.managed.layer.overlap.overlap\n- class PackOverlap(BaseModel): a change of the extension and a change of the base on one setting of one item.\n  - WHOLE: ClassVar[str] = \"*\" (the setting of an overlap on the whole item)\n  - key: str (stripped, non-empty; else SEPackOverlapInvalidKey)\n  - setting: str (a field name or WHOLE, stripped, non-empty; else SEPackOverlapInvalidSetting)\n  - base: JsonValue = None (the value in the base the extension was made against)\n  - extension: JsonValue = None (the extension's value)\n  - offered: JsonValue = None (the new base's value)\nModule hscaffold.model.engine.managed.layer.overlap.exception (from overlap/exception/pack_overlap_exceptions.py): SEInvalidPackOverlapException(SEInvalidModelException), then SEPackOverlapInvalidKey, SEPackOverlapInvalidSetting.\n\nModule hscaffold.model.engine.managed.layer.merge.merge\n- class PackMerge(BaseModel): the result of a three-way merge.\n  - items: List[PackItem] (a list; else SEPackMergeInvalidItems); @model_validator(mode=\"after\"): two items with one key raise SEPackMergeDuplicateItem\n  - overlaps: List[PackOverlap] = [] (a list; else SEPackMergeInvalidOverlaps)\n  - @property clean -> bool: True when overlaps is empty.\nModule hscaffold.model.engine.managed.layer.merge.exception (from merge/exception/pack_merge_exceptions.py): SEInvalidPackMergeException(SEInvalidModelException), then SEPackMergeDuplicateItem, SEPackMergeInvalidItems, SEPackMergeInvalidOverlaps.\n\nModule hscaffold.model.engine.managed.layer.policy.policy\n- class LayerPolicy(BaseModel): what an extension of one kind of pack may change.\n  - operations: List[LayerOperation] (a non-empty list of members or values; else SELayerPolicyInvalidOperations)\n  - settings: List[str] = [] (the fields a CHANGE may set, empty for any; a list of non-empty str, else SELayerPolicyInvalidSettings)\n  - appendable: List[str] = [] (the fields an APPEND may extend; else SELayerPolicyInvalidAppendable)\n  - protected: List[str] = [] (the keys no REMOVE, OFF or REPLACE may touch, the person's controls; else SELayerPolicyInvalidProtected)\n  - def allows(self, operation: LayerOperation) -> bool: whether operations holds it.\nModule hscaffold.model.engine.managed.layer.policy.exception (from policy/exception/layer_policy_exceptions.py): SEInvalidLayerPolicyException(SEInvalidModelException), then SELayerPolicyInvalidAppendable, SELayerPolicyInvalidOperations, SELayerPolicyInvalidProtected, SELayerPolicyInvalidSettings.",
    "wave": 3
  },
  {
    "id": "K18",
    "title": "Add base to PackPin and extends to PackManifest",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K16"
    ],
    "files": [
      "src/hscaffold/model/extension/registry/source/pin/pin.py",
      "src/hscaffold/model/extension/registry/source/pin/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/pin/exception/pack_pin_exceptions.py",
      "src/hscaffold/model/extension/registry/source/manifest/manifest.py",
      "src/hscaffold/model/extension/registry/source/manifest/exception/__init__.py",
      "src/hscaffold/model/extension/registry/source/manifest/exception/pack_manifest_exceptions.py"
    ],
    "brief": "Add the `base` field of E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md) to PackPin, and `extends` to PackManifest, so that a fetched pack can declare its base and its pin can record it (REQ-T06-26 criterion 5, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md). Keep every existing field and behaviour: a lock or a manifest written before stays valid (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Follow AGENT.md, Models and Exceptions: the new exception in its grouped file, sorted by name after the base class, re-exported in the sorted __all__. The tests are K03's.\n\nInterface (the tests and the code meet on it): hscaffold.model.extension.registry.source.pin.pin.PackPin keeps every field and behaviour of T9.41, plus:\n  - BASE_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$\"\n  - base: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): for a pack that extends another, \"<base name>@<exact version>\" it was merged with (E-F3-04), such as \"default@1.4.0\". validate_base (mode=\"before\"): None stays None; a str is stripped and must match BASE_PATTERN; any other value raises SEPackPinInvalidBase.\nhscaffold.model.extension.registry.source.pin.exception re-exports, in its sorted __all__, the new SEPackPinInvalidBase(SEInvalidPackPinException), defined in pin/exception/pack_pin_exceptions.py.\n\nhscaffold.model.extension.registry.source.manifest.manifest.PackManifest keeps every field and behaviour of T9.41, plus:\n  - extends: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): the base \"<name>@<range>\" of a pack that extends another. validate_extends (mode=\"before\"): None stays None; otherwise PackBase.model_validate(value).text (PackBase of hscaffold.model.engine.managed.layer.base.base, which splits \"<name>@<range>\" and normalises the range with EngineRange); an invalid value raises SEPackManifestInvalidExtends from the PackBase error.\n  - def base(self) -> Optional[PackBase]: the parsed base, None when extends is None.\nhscaffold.model.extension.registry.source.manifest.exception re-exports, in its sorted __all__, the new SEPackManifestInvalidExtends(SEInvalidPackManifestException), defined in manifest/exception/pack_manifest_exceptions.py.",
    "done_when": "`uv run pytest tests/model/extension/registry/source -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "hscaffold.model.extension.registry.source.pin.pin.PackPin keeps every field and behaviour of T9.41, plus:\n  - BASE_PATTERN: ClassVar[str] = r\"^[a-z0-9]+(-[a-z0-9]+)*@v?[0-9]+([.][0-9]+)*([-+][0-9A-Za-z.-]+)?$\"\n  - base: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): for a pack that extends another, \"<base name>@<exact version>\" it was merged with (E-F3-04), such as \"default@1.4.0\". validate_base (mode=\"before\"): None stays None; a str is stripped and must match BASE_PATTERN; any other value raises SEPackPinInvalidBase.\nhscaffold.model.extension.registry.source.pin.exception re-exports, in its sorted __all__, the new SEPackPinInvalidBase(SEInvalidPackPinException), defined in pin/exception/pack_pin_exceptions.py.\n\nhscaffold.model.extension.registry.source.manifest.manifest.PackManifest keeps every field and behaviour of T9.41, plus:\n  - extends: Optional[str] = Field(default=None, exclude_if=lambda value: value is None, description=...): the base \"<name>@<range>\" of a pack that extends another. validate_extends (mode=\"before\"): None stays None; otherwise PackBase.model_validate(value).text (PackBase of hscaffold.model.engine.managed.layer.base.base, which splits \"<name>@<range>\" and normalises the range with EngineRange); an invalid value raises SEPackManifestInvalidExtends from the PackBase error.\n  - def base(self) -> Optional[PackBase]: the parsed base, None when extends is None.\nhscaffold.model.extension.registry.source.manifest.exception re-exports, in its sorted __all__, the new SEPackManifestInvalidExtends(SEInvalidPackManifestException), defined in manifest/exception/pack_manifest_exceptions.py.",
    "wave": 3
  },
  {
    "id": "K19",
    "title": "PackSource records the base of a fetched extension in its pin",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K18"
    ],
    "files": [
      "src/hscaffold/extension/registry/source/source.py",
      "src/hscaffold/extension/registry/source/exception/__init__.py",
      "src/hscaffold/extension/registry/source/exception/pack_source_errors.py",
      "src/hscaffold/extension/registry/source/lock/lock.py"
    ],
    "brief": "Make PackSource set `pin.base` when the fetched pack's manifest declares `extends`, and refuse an extension whose base is not pinned or is pinned outside the range, so that the lock records the base beside the extension (REQ-T06-26 criterion 5, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; E-F3-04, docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md). The pin is built in `_describe`. Add SEPackSourceBaseError to the family in pack_source_errors.py and to the sorted __all__. PackLockFile should already round-trip the new field: change lock.py only if K04's test shows it does not. Log at ERROR before each raise, discard the checkout on a refusal, and never log a source. Follow AGENT.md (Logging, Messages, Exceptions). Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): hscaffold.extension.registry.source.exception.pack_source_errors adds class SEPackSourceBaseError(SEPackSourceError), built with (cause: str, action: str), re-exported by hscaffold.extension.registry.source.exception in its sorted __all__.\nhscaffold.extension.registry.source.source.PackSource keeps the signatures of T9.41:\n  - async def preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: when the checkout's manifest names a base (PackManifest.base() returns a PackBase with name and range, and contains(version) -> bool), preview.pin.base is f\"{base.name}@{pinned.version}\", where pinned is the lock's pin of the same kind and the base's name. It raises SEPackSourceBaseError, logged at ERROR with the checkout discarded, when the base is not pinned or base.contains(pinned.version) is False. A manifest with no extends gives pin.base None, as before.\n  - def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin: the pin written to hscaffold.lock keeps preview.pin.base.\nhscaffold.extension.registry.source.lock.lock.PackLockFile keeps its signatures: read(root: Path) -> PackLock and render(lock: PackLock) -> str round-trip a pin with base; render writes \"base: <name>@<version>\" among the sorted keys and leaves it out when it is None.\nPackPin (hscaffold.model.extension.registry.source.pin.pin) gains base: Optional[str] (\"<name>@<exact version>\", None by default), and PackManifest (hscaffold.model.extension.registry.source.manifest.manifest) gains extends: Optional[str] (\"<name>@<range>\") with def base(self) -> Optional[PackBase].",
    "done_when": "`uv run pytest tests/extension/registry/source -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "hscaffold.extension.registry.source.exception.pack_source_errors adds class SEPackSourceBaseError(SEPackSourceError), built with (cause: str, action: str), re-exported by hscaffold.extension.registry.source.exception in its sorted __all__.\nhscaffold.extension.registry.source.source.PackSource keeps the signatures of T9.41:\n  - async def preview(self, kind: PackKind, source: str, version: Optional[str] = None, indexes: Optional[Sequence[PackIndexConfig]] = None) -> PackPreview: when the checkout's manifest names a base (PackManifest.base() returns a PackBase with name and range, and contains(version) -> bool), preview.pin.base is f\"{base.name}@{pinned.version}\", where pinned is the lock's pin of the same kind and the base's name. It raises SEPackSourceBaseError, logged at ERROR with the checkout discarded, when the base is not pinned or base.contains(pinned.version) is False. A manifest with no extends gives pin.base None, as before.\n  - def install(self, preview: PackPreview, trusted_name: Optional[str] = None) -> PackPin: the pin written to hscaffold.lock keeps preview.pin.base.\nhscaffold.extension.registry.source.lock.lock.PackLockFile keeps its signatures: read(root: Path) -> PackLock and render(lock: PackLock) -> str round-trip a pin with base; render writes \"base: <name>@<version>\" among the sorted keys and leaves it out when it is None.\nPackPin (hscaffold.model.extension.registry.source.pin.pin) gains base: Optional[str] (\"<name>@<exact version>\", None by default), and PackManifest (hscaffold.model.extension.registry.source.manifest.manifest) gains extends: Optional[str] (\"<name>@<range>\") with def base(self) -> Optional[PackBase].",
    "wave": 4
  },
  {
    "id": "K21",
    "title": "Build LayerApplication and ThreeWayPackMerge",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K17",
      "K20"
    ],
    "files": [
      "src/hscaffold/engine/managed/layer/application/__init__.py",
      "src/hscaffold/engine/managed/layer/application/application.py",
      "src/hscaffold/engine/managed/layer/merge/__init__.py",
      "src/hscaffold/engine/managed/layer/merge/merge.py"
    ],
    "brief": "Build the generic application of an extension's changes and the three-way merge of the base the extension was made against, the extension and a newer base. Changes that do not overlap both survive, and an overlap is reported with \"keep the extension's\" first. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 to 5; BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md); BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md). Both classes are pure: they read and write no file. Branch on LayerOperation with match/case. Never log a field's value, only keys and operations. Follow AGENT.md (Logging, Messages, banners). The tests are K06's.\n\nInterface (the tests and the code meet on it): Uses, from hscaffold.model.engine.managed.layer: item.item.PackItem(key: str, fields: Dict[str, JsonValue], origin: str); merge.merge.PackMerge(items: List[PackItem], overlaps: List[PackOverlap] = [], property clean -> bool); overlap.overlap.PackOverlap(key: str, setting: str, base: JsonValue = None, extension: JsonValue = None, offered: JsonValue = None, WHOLE: ClassVar[str] = \"*\"); policy.policy.LayerPolicy(operations: List[LayerOperation], settings: List[str] = [], appendable: List[str] = [], protected: List[str] = [], allows(operation) -> bool); change.change.LayerChange(operation, key, after: Optional[str] = None, fields: Dict[str, JsonValue] = {}, reason: Optional[str] = None); extension.extension.PackExtension(name, version, engine, extends: PackBase given as \"<name>@<range>\", base: Optional[str] = None, changes: List[LayerChange] = [], with_base(version) -> PackExtension, without(key, setting=None) -> PackExtension); enums.LayerOperation (ADD, APPEND, CHANGE, OFF, REMOVE, REPLACE) and enums.OverlapChoice (KEEP_EXTENSION \"keep-extension\", TAKE_BASE \"take-base\"). Errors SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception (subclasses of SEPackLayerError(SEError)).\n\nModule hscaffold.engine.managed.layer.application.application\n  class LayerApplication:\n    APPEND_SEPARATOR: ClassVar[str] = \"\\n\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]\n      Applies extension.changes in order to a copy of base. Each item it adds or touches gets origin = extension.name, and the others keep theirs:\n      - ADD: a new PackItem(key, fields), right after the item `after`, or at the end when after is None.\n      - REPLACE: the item's fields become change.fields.\n      - CHANGE: the item's fields are updated with change.fields.\n      - APPEND: each field becomes the base's string + APPEND_SEPARATOR + the change's string.\n      - REMOVE and OFF: the item is dropped.\n      Raises SEPackLayerChangeError for: an operation policy does not allow; an ADD of a key base holds; another operation on a key base lacks; an `after` base lacks; a CHANGE field outside policy.settings (when settings is non-empty); an APPEND field outside policy.appendable, or whose base value is not a str. Raises SEPackLayerControlError for a REMOVE, OFF or REPLACE of a key in policy.protected.\nModule hscaffold.engine.managed.layer.merge.merge\n  class ThreeWayPackMerge:\n    def __init__(self, application: Optional[LayerApplication] = None, logger: Optional[Logger] = None) -> None\n    def merge(self, ancestor: Sequence[PackItem], extension: PackExtension, offered: Sequence[PackItem], policy: LayerPolicy) -> PackMerge\n      ancestor is the base the extension was made against, and offered is the new base. Overlaps come in the order of the changes:\n      - CHANGE or APPEND: one PackOverlap(key, setting=<field>, base=<ancestor value>, extension=<change value>, offered=<offered value>) per field whose value in ancestor differs from offered's, or when offered lacks the key.\n      - REPLACE, REMOVE or OFF: one PackOverlap(setting=PackOverlap.WHOLE) when the ancestor item's fields differ from the offered item's, or offered lacks it.\n      - ADD: one PackOverlap(setting=PackOverlap.WHOLE) when offered already holds the key, or lacks the `after`.\n      items: the extension applied on offered, every overlap kept as the extension's (\"keep the extension's\" comes first). A change that no longer applies (its key or `after` gone from offered) is left out of items. A change of the base and a change of the extension that do not overlap both survive; with no overlap, PackMerge.clean is True.\n    def settle(self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str) -> PackExtension\n      The extension to write after the person's answers, one choice per overlap, in order. KEEP_EXTENSION keeps the change. TAKE_BASE drops it: extension.without(key) for a WHOLE overlap, extension.without(key, setting) otherwise. The result's base is version (with_base). Raises SEPackLayerChangeError when len(choices) != len(merge.overlaps).",
    "done_when": "`uv run pytest tests/engine/managed/layer -n 2` passes, except tests/engine/managed/layer/test_base.py and the agent/, rule/ and workflow/ folders that later tasks build, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Uses, from hscaffold.model.engine.managed.layer: item.item.PackItem(key: str, fields: Dict[str, JsonValue], origin: str); merge.merge.PackMerge(items: List[PackItem], overlaps: List[PackOverlap] = [], property clean -> bool); overlap.overlap.PackOverlap(key: str, setting: str, base: JsonValue = None, extension: JsonValue = None, offered: JsonValue = None, WHOLE: ClassVar[str] = \"*\"); policy.policy.LayerPolicy(operations: List[LayerOperation], settings: List[str] = [], appendable: List[str] = [], protected: List[str] = [], allows(operation) -> bool); change.change.LayerChange(operation, key, after: Optional[str] = None, fields: Dict[str, JsonValue] = {}, reason: Optional[str] = None); extension.extension.PackExtension(name, version, engine, extends: PackBase given as \"<name>@<range>\", base: Optional[str] = None, changes: List[LayerChange] = [], with_base(version) -> PackExtension, without(key, setting=None) -> PackExtension); enums.LayerOperation (ADD, APPEND, CHANGE, OFF, REMOVE, REPLACE) and enums.OverlapChoice (KEEP_EXTENSION \"keep-extension\", TAKE_BASE \"take-base\"). Errors SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception (subclasses of SEPackLayerError(SEError)).\n\nModule hscaffold.engine.managed.layer.application.application\n  class LayerApplication:\n    APPEND_SEPARATOR: ClassVar[str] = \"\\n\\n\"\n    def __init__(self, logger: Optional[Logger] = None) -> None\n    def apply(self, base: Sequence[PackItem], extension: PackExtension, policy: LayerPolicy) -> List[PackItem]\n      Applies extension.changes in order to a copy of base. Each item it adds or touches gets origin = extension.name, and the others keep theirs:\n      - ADD: a new PackItem(key, fields), right after the item `after`, or at the end when after is None.\n      - REPLACE: the item's fields become change.fields.\n      - CHANGE: the item's fields are updated with change.fields.\n      - APPEND: each field becomes the base's string + APPEND_SEPARATOR + the change's string.\n      - REMOVE and OFF: the item is dropped.\n      Raises SEPackLayerChangeError for: an operation policy does not allow; an ADD of a key base holds; another operation on a key base lacks; an `after` base lacks; a CHANGE field outside policy.settings (when settings is non-empty); an APPEND field outside policy.appendable, or whose base value is not a str. Raises SEPackLayerControlError for a REMOVE, OFF or REPLACE of a key in policy.protected.\nModule hscaffold.engine.managed.layer.merge.merge\n  class ThreeWayPackMerge:\n    def __init__(self, application: Optional[LayerApplication] = None, logger: Optional[Logger] = None) -> None\n    def merge(self, ancestor: Sequence[PackItem], extension: PackExtension, offered: Sequence[PackItem], policy: LayerPolicy) -> PackMerge\n      ancestor is the base the extension was made against, and offered is the new base. Overlaps come in the order of the changes:\n      - CHANGE or APPEND: one PackOverlap(key, setting=<field>, base=<ancestor value>, extension=<change value>, offered=<offered value>) per field whose value in ancestor differs from offered's, or when offered lacks the key.\n      - REPLACE, REMOVE or OFF: one PackOverlap(setting=PackOverlap.WHOLE) when the ancestor item's fields differ from the offered item's, or offered lacks it.\n      - ADD: one PackOverlap(setting=PackOverlap.WHOLE) when offered already holds the key, or lacks the `after`.\n      items: the extension applied on offered, every overlap kept as the extension's (\"keep the extension's\" comes first). A change that no longer applies (its key or `after` gone from offered) is left out of items. A change of the base and a change of the extension that do not overlap both survive; with no overlap, PackMerge.clean is True.\n    def settle(self, merge: PackMerge, extension: PackExtension, choices: Sequence[OverlapChoice], version: str) -> PackExtension\n      The extension to write after the person's answers, one choice per overlap, in order. KEEP_EXTENSION keeps the change. TAKE_BASE drops it: extension.without(key) for a WHOLE overlap, extension.without(key, setting) otherwise. The result's base is version (with_base). Raises SEPackLayerChangeError when len(choices) != len(merge.overlaps).",
    "wave": 4
  },
  {
    "id": "K26",
    "title": "Build ResolvedWorkflowPack, ExtensionMerge and the plan's merges",
    "agent": "implementer",
    "depends_on": [
      "K11",
      "K17"
    ],
    "files": [
      "src/hscaffold/model/module/lifecycle/workflow/resolved/__init__.py",
      "src/hscaffold/model/module/lifecycle/workflow/resolved/resolved.py",
      "src/hscaffold/model/module/lifecycle/workflow/resolved/exception/__init__.py",
      "src/hscaffold/model/module/lifecycle/workflow/resolved/exception/resolved_workflow_pack_exceptions.py",
      "src/hscaffold/model/module/lifecycle/workflow/merge/__init__.py",
      "src/hscaffold/model/module/lifecycle/workflow/merge/merge.py",
      "src/hscaffold/model/module/lifecycle/workflow/merge/exception/__init__.py",
      "src/hscaffold/model/module/lifecycle/workflow/merge/exception/extension_merge_exceptions.py",
      "src/hscaffold/model/module/lifecycle/workflow/plan/plan.py",
      "src/hscaffold/model/module/lifecycle/workflow/plan/exception/__init__.py",
      "src/hscaffold/model/module/lifecycle/workflow/plan/exception/workflow_update_plan_exceptions.py"
    ],
    "brief": "Create the models of a resolved workflow pack and of one extension merge, and add `merges` and `overlaps` to WorkflowUpdatePlan. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 5, 7 and 8; UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Follow AGENT.md, Models (D37): imports only from hscaffold.model and hscaffold.core.exception, no logging, grouped exceptions with a sorted __all__. The tests are K11's.\n\nInterface (the tests and the code meet on it): Models: Pydantic v2 BaseModel with ConfigDict(extra=\"forbid\", frozen=True), Field(description=...) on every field, validate_<field> with mode=\"before\".\n\nModule hscaffold.model.module.lifecycle.workflow.resolved.resolved\n  class ResolvedWorkflowPack(BaseModel): a workflow pack as it runs, with the packs that made it.\n    pack: WorkflowPack (hscaffold.model.engine.orchestrator.pack.pack)\n    chain: List[str] (non-empty, each \"<name>@<version>\", from the deepest base up to the pack itself; else SEResolvedWorkflowPackInvalidChain)\n    origins: Dict[str, str] (each step name of pack -> the name of the pack that set it; a step missing or a key that is no step raises SEResolvedWorkflowPackInvalidOrigins in @model_validator(mode=\"after\"))\n    @property extends_nothing -> bool: len(chain) == 1.\n  hscaffold.model.module.lifecycle.workflow.resolved.exception (from resolved/exception/resolved_workflow_pack_exceptions.py): SEInvalidResolvedWorkflowPackException(SEInvalidModelException), then SEResolvedWorkflowPackInvalidChain, SEResolvedWorkflowPackInvalidOrigins.\nModule hscaffold.model.module.lifecycle.workflow.merge.merge\n  class ExtensionMerge(BaseModel): one team extension merged three ways with a newer base.\n    extension: PackExtension (hscaffold.model.engine.managed.layer.extension.extension; the team extension as it is now)\n    version: str (the base version offered, stripped, non-empty; else SEExtensionMergeInvalidVersion)\n    merge: PackMerge (hscaffold.model.engine.managed.layer.merge.merge: items, overlaps, clean)\n  hscaffold.model.module.lifecycle.workflow.merge.exception (from merge/exception/extension_merge_exceptions.py): SEInvalidExtensionMergeException(SEInvalidModelException), then SEExtensionMergeInvalidVersion.\nhscaffold.model.module.lifecycle.workflow.plan.plan.WorkflowUpdatePlan keeps changes, refusals and idle, plus:\n  merges: List[ExtensionMerge] = [] (a list; else SEWorkflowUpdatePlanInvalidMerges, added to plan/exception/workflow_update_plan_exceptions.py and the sorted __all__ of plan/exception/__init__.py)\n  @property overlaps -> int: the number of overlaps of every merge.",
    "done_when": "`uv run pytest tests/model/module/lifecycle/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Models: Pydantic v2 BaseModel with ConfigDict(extra=\"forbid\", frozen=True), Field(description=...) on every field, validate_<field> with mode=\"before\".\n\nModule hscaffold.model.module.lifecycle.workflow.resolved.resolved\n  class ResolvedWorkflowPack(BaseModel): a workflow pack as it runs, with the packs that made it.\n    pack: WorkflowPack (hscaffold.model.engine.orchestrator.pack.pack)\n    chain: List[str] (non-empty, each \"<name>@<version>\", from the deepest base up to the pack itself; else SEResolvedWorkflowPackInvalidChain)\n    origins: Dict[str, str] (each step name of pack -> the name of the pack that set it; a step missing or a key that is no step raises SEResolvedWorkflowPackInvalidOrigins in @model_validator(mode=\"after\"))\n    @property extends_nothing -> bool: len(chain) == 1.\n  hscaffold.model.module.lifecycle.workflow.resolved.exception (from resolved/exception/resolved_workflow_pack_exceptions.py): SEInvalidResolvedWorkflowPackException(SEInvalidModelException), then SEResolvedWorkflowPackInvalidChain, SEResolvedWorkflowPackInvalidOrigins.\nModule hscaffold.model.module.lifecycle.workflow.merge.merge\n  class ExtensionMerge(BaseModel): one team extension merged three ways with a newer base.\n    extension: PackExtension (hscaffold.model.engine.managed.layer.extension.extension; the team extension as it is now)\n    version: str (the base version offered, stripped, non-empty; else SEExtensionMergeInvalidVersion)\n    merge: PackMerge (hscaffold.model.engine.managed.layer.merge.merge: items, overlaps, clean)\n  hscaffold.model.module.lifecycle.workflow.merge.exception (from merge/exception/extension_merge_exceptions.py): SEInvalidExtensionMergeException(SEInvalidModelException), then SEExtensionMergeInvalidVersion.\nhscaffold.model.module.lifecycle.workflow.plan.plan.WorkflowUpdatePlan keeps changes, refusals and idle, plus:\n  merges: List[ExtensionMerge] = [] (a list; else SEWorkflowUpdatePlanInvalidMerges, added to plan/exception/workflow_update_plan_exceptions.py and the sorted __all__ of plan/exception/__init__.py)\n  @property overlaps -> int: the number of overlaps of every merge.",
    "wave": 4
  },
  {
    "id": "K32",
    "title": "README of src/hscaffold/model/engine/managed: the layer models",
    "agent": "doc-writer",
    "depends_on": [
      "K16",
      "K17"
    ],
    "files": [
      "src/hscaffold/model/engine/managed/README.md"
    ],
    "brief": "Update the README of src/hscaffold/model/engine/managed/ with the models of `layer/`: PackBase, LayerChange, PackExtension (the one file format of an extension of any kind, with a YAML example of a workflow extension holding `extends: default@>=1,<2`, `base` and its `changes`), PackItem, PackOverlap, PackMerge, LayerPolicy, and the enums LayerOperation and OverlapChoice. Extend its Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/engine/managed` prints nothing.",
    "interface": "",
    "wave": 4
  },
  {
    "id": "K22",
    "title": "Build the PackLayering base and WorkflowPackLayering",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K21"
    ],
    "files": [
      "src/hscaffold/engine/managed/layer/base.py",
      "src/hscaffold/engine/managed/layer/workflow/__init__.py",
      "src/hscaffold/engine/managed/layer/workflow/workflow.py"
    ],
    "brief": "Build the generic base of the three kinds of layering, PackLayering[PackT], written once (AGENT.md: similar logic in a generic base), and the workflow pack layering, which keeps every control of the person. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2 and 8; BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); REQ-T06-14 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), the resolved pack validated whole by WorkflowPack. The type variable PackT is the only module-level name besides the class. Follow AGENT.md (Layers, Logging, banners). The tests are K07's.\n\nInterface (the tests and the code meet on it): Built on: PackItem(key, fields: Dict[str, JsonValue], origin), PackMerge(items, overlaps, clean), LayerPolicy(operations, settings, appendable, protected), PackExtension(name, version, engine, extends, base, changes) and LayerOperation of hscaffold.model.engine.managed.layer (item.item, merge.merge, policy.policy, extension.extension, enums); LayerApplication.apply(base, extension, policy) -> List[PackItem] of hscaffold.engine.managed.layer.application.application; ThreeWayPackMerge.merge(ancestor, extension, offered, policy) -> PackMerge of hscaffold.engine.managed.layer.merge.merge; SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.base\n  PackT = TypeVar(\"PackT\")\n  class PackLayering(ABC, Generic[PackT]): the layering of one kind of pack.\n    def __init__(self, logger: Optional[Logger] = None) -> None: stores self.application = LayerApplication(), self.merger = ThreeWayPackMerge() and self.logger.\n    @abstractmethod def items(self, pack: PackT, origin: str) -> List[PackItem]\n    @abstractmethod def policy(self, base: Sequence[PackItem]) -> LayerPolicy\n    @abstractmethod def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT\n    def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]: applies each extension in order, from the deepest up, each with the policy of the items it applies to.\n    def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT: pack(extensions[-1], layered(items(base, origin), extensions)); raises SEPackLayerChangeError when extensions is empty.\n    def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge: self.merger.merge(items(ancestor, origin), extension, items(offered, origin), policy(items(offered, origin))).\nModule hscaffold.engine.managed.layer.workflow.workflow\n  class WorkflowPackLayering(PackLayering[WorkflowPack]) (WorkflowPack of hscaffold.model.engine.orchestrator.pack.pack, StepKind of hscaffold.model.engine.orchestrator.pack.enums):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.CHANGE, LayerOperation.REMOVE)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"agent-kind\", \"tier\", \"reasoning\", \"max-turns\", \"max-agents\", \"timeout-s\", \"lenses\", \"rounds\")\n    CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.STOP_FOR_PERSON, StepKind.RUN_GATE, StepKind.COMMIT_AND_PUBLISH)\n    def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]: key = step.name, fields = step.model_dump(mode=\"json\", by_alias=True, exclude_none=True), in step order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS and SETTINGS, no appendable field, and protected = the keys of the items whose \"kind\" field is the value of one of CONTROL_KINDS.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack: WorkflowPack.model_validate({\"name\": extension.name, \"version\": extension.version, \"engine\": extension.engine, \"steps\": [item.fields for item in items]}). A SEWorkflowPackRemovesControl (hscaffold.model.engine.orchestrator.pack.exception) raises SEPackLayerControlError from it; any other SEInvalidModelException or pydantic ValidationError raises SEPackLayerChangeError.",
    "done_when": "`uv run pytest tests/engine/managed/layer/test_base.py tests/engine/managed/layer/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Built on: PackItem(key, fields: Dict[str, JsonValue], origin), PackMerge(items, overlaps, clean), LayerPolicy(operations, settings, appendable, protected), PackExtension(name, version, engine, extends, base, changes) and LayerOperation of hscaffold.model.engine.managed.layer (item.item, merge.merge, policy.policy, extension.extension, enums); LayerApplication.apply(base, extension, policy) -> List[PackItem] of hscaffold.engine.managed.layer.application.application; ThreeWayPackMerge.merge(ancestor, extension, offered, policy) -> PackMerge of hscaffold.engine.managed.layer.merge.merge; SEPackLayerChangeError and SEPackLayerControlError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.base\n  PackT = TypeVar(\"PackT\")\n  class PackLayering(ABC, Generic[PackT]): the layering of one kind of pack.\n    def __init__(self, logger: Optional[Logger] = None) -> None: stores self.application = LayerApplication(), self.merger = ThreeWayPackMerge() and self.logger.\n    @abstractmethod def items(self, pack: PackT, origin: str) -> List[PackItem]\n    @abstractmethod def policy(self, base: Sequence[PackItem]) -> LayerPolicy\n    @abstractmethod def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> PackT\n    def layered(self, base: Sequence[PackItem], extensions: Sequence[PackExtension]) -> List[PackItem]: applies each extension in order, from the deepest up, each with the policy of the items it applies to.\n    def apply(self, base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT: pack(extensions[-1], layered(items(base, origin), extensions)); raises SEPackLayerChangeError when extensions is empty.\n    def merge(self, ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge: self.merger.merge(items(ancestor, origin), extension, items(offered, origin), policy(items(offered, origin))).\nModule hscaffold.engine.managed.layer.workflow.workflow\n  class WorkflowPackLayering(PackLayering[WorkflowPack]) (WorkflowPack of hscaffold.model.engine.orchestrator.pack.pack, StepKind of hscaffold.model.engine.orchestrator.pack.enums):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.CHANGE, LayerOperation.REMOVE)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"agent-kind\", \"tier\", \"reasoning\", \"max-turns\", \"max-agents\", \"timeout-s\", \"lenses\", \"rounds\")\n    CONTROL_KINDS: ClassVar[Tuple[StepKind, ...]] = (StepKind.STOP_FOR_PERSON, StepKind.RUN_GATE, StepKind.COMMIT_AND_PUBLISH)\n    def items(self, pack: WorkflowPack, origin: str) -> List[PackItem]: key = step.name, fields = step.model_dump(mode=\"json\", by_alias=True, exclude_none=True), in step order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS and SETTINGS, no appendable field, and protected = the keys of the items whose \"kind\" field is the value of one of CONTROL_KINDS.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> WorkflowPack: WorkflowPack.model_validate({\"name\": extension.name, \"version\": extension.version, \"engine\": extension.engine, \"steps\": [item.fields for item in items]}). A SEWorkflowPackRemovesControl (hscaffold.model.engine.orchestrator.pack.exception) raises SEPackLayerControlError from it; any other SEInvalidModelException or pydantic ValidationError raises SEPackLayerChangeError.",
    "wave": 5
  },
  {
    "id": "K34",
    "title": "README of src/hscaffold/model/module/lifecycle: the resolved pack and the extension merge",
    "agent": "doc-writer",
    "depends_on": [
      "K26"
    ],
    "files": [
      "src/hscaffold/model/module/lifecycle/README.md"
    ],
    "brief": "Update the README of src/hscaffold/model/module/lifecycle/ with ResolvedWorkflowPack (chain and origins, extends_nothing), ExtensionMerge, and the `merges` and `overlaps` of WorkflowUpdatePlan. Extend its Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/model/module/lifecycle` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K35",
    "title": "README of src/hscaffold/extension/registry: the base of an extension in the lock",
    "agent": "doc-writer",
    "depends_on": [
      "K19"
    ],
    "files": [
      "src/hscaffold/extension/registry/README.md"
    ],
    "brief": "Update the README of src/hscaffold/extension/registry/. Explain that a fetched pack may declare `extends: <pack>@<range>` in its `hscaffold-pack.yaml`, that PackSource refuses it when its base is not pinned or is pinned outside the range (SEPackSourceBaseError), and that the lock records `base: <name>@<version>` beside the extension (E-F3-04). Say that the pack store holds only fetched packs, as the lock lists them. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1 and 5, E-F3-04 (docs/specs/02-functional/f03-harness-lifecycle/data/e-f3-04-pack-pin-and-lock.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/extension/registry` prints nothing.",
    "interface": "",
    "wave": 5
  },
  {
    "id": "K23",
    "title": "Build AgentPackLayering",
    "agent": "implementer",
    "depends_on": [
      "K08",
      "K22"
    ],
    "files": [
      "src/hscaffold/engine/managed/layer/agent/__init__.py",
      "src/hscaffold/engine/managed/layer/agent/agent.py"
    ],
    "brief": "Build the agent pack layering (REQ-T06-26 criterion 3, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; REQ-T05-15, docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md). An extension may add a kind, or change a kind's description, tools, tier or instructions, replacing them or appending to them. The planner's and the reviewer's read-only tools cannot be widened. It subclasses PackLayering of hscaffold.engine.managed.layer.base. Follow AGENT.md (Layers, Logging, Messages). The tests are K08's.\n\nInterface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT (SEPackLayerChangeError when extensions is empty), merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge. Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange and LayerOperation of hscaffold.model.engine.managed.layer; LayerApplication joins an APPEND with \"\\n\\n\" and refuses an operation the policy does not allow, or an APPEND field outside policy.appendable, with SEPackLayerChangeError (hscaffold.engine.managed.layer.exception).\n\nModule hscaffold.engine.managed.layer.agent.agent\n  class AgentPackLayering(PackLayering[AgentPack]) (AgentPack of hscaffold.model.core.agent.pack.pack, AgentDefinition of hscaffold.model.core.agent.definition.definition):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.CHANGE, LayerOperation.APPEND)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"description\", \"tools\", \"tier\", \"instructions\")\n    APPENDABLE: ClassVar[Tuple[str, ...]] = (\"instructions\",)\n    def items(self, pack: AgentPack, origin: str) -> List[PackItem]: key = definition.kind.value, fields = definition.model_dump(mode=\"json\", by_alias=True), in pack order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS, SETTINGS, APPENDABLE, and no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack: AgentPack.model_validate({\"name\": extension.name, \"agents\": [item.fields for item in items]}). A definition of a kind in AgentDefinition.READ_ONLY_KINDS (planner, reviewer) whose tools hold one outside AgentDefinition.READING_TOOLS raises SEPackLayerControlError before the model is built; any other SEInvalidModelException or ValidationError raises SEPackLayerChangeError.",
    "done_when": "`uv run pytest tests/engine/managed/layer/agent -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT (SEPackLayerChangeError when extensions is empty), merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge. Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange and LayerOperation of hscaffold.model.engine.managed.layer; LayerApplication joins an APPEND with \"\\n\\n\" and refuses an operation the policy does not allow, or an APPEND field outside policy.appendable, with SEPackLayerChangeError (hscaffold.engine.managed.layer.exception).\n\nModule hscaffold.engine.managed.layer.agent.agent\n  class AgentPackLayering(PackLayering[AgentPack]) (AgentPack of hscaffold.model.core.agent.pack.pack, AgentDefinition of hscaffold.model.core.agent.definition.definition):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.CHANGE, LayerOperation.APPEND)\n    SETTINGS: ClassVar[Tuple[str, ...]] = (\"description\", \"tools\", \"tier\", \"instructions\")\n    APPENDABLE: ClassVar[Tuple[str, ...]] = (\"instructions\",)\n    def items(self, pack: AgentPack, origin: str) -> List[PackItem]: key = definition.kind.value, fields = definition.model_dump(mode=\"json\", by_alias=True), in pack order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS, SETTINGS, APPENDABLE, and no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> AgentPack: AgentPack.model_validate({\"name\": extension.name, \"agents\": [item.fields for item in items]}). A definition of a kind in AgentDefinition.READ_ONLY_KINDS (planner, reviewer) whose tools hold one outside AgentDefinition.READING_TOOLS raises SEPackLayerControlError before the model is built; any other SEInvalidModelException or ValidationError raises SEPackLayerChangeError.",
    "wave": 6
  },
  {
    "id": "K24",
    "title": "Build RulePackLayering",
    "agent": "implementer",
    "depends_on": [
      "K09",
      "K22"
    ],
    "files": [
      "src/hscaffold/engine/managed/layer/rule/__init__.py",
      "src/hscaffold/engine/managed/layer/rule/rule.py"
    ],
    "brief": "Build the rule pack layering (REQ-T06-26 criterion 4, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F7-09, docs/specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md; E-F7-04, docs/specs/02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md). An extension may add rules, replace a base rule by its ID, or turn a base rule off with its reason. It subclasses PackLayering of hscaffold.engine.managed.layer.base. It only reads the rule models of hscaffold.model.module.rule.pack and changes nothing under src/hscaffold/module/rule/ or src/hscaffold/model/module/rule/, whose READMEs other tickets hold. Follow AGENT.md. The tests are K09's.\n\nInterface (the tests and the code meet on it): Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT, merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge (overlap setting \"*\", PackOverlap.WHOLE, for a REPLACE or OFF whose base item changed). Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange (operation, key, fields, reason) and LayerOperation of hscaffold.model.engine.managed.layer; SEPackLayerChangeError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.rule.rule\n  class RulePackLayering(PackLayering[List[RulePackRule]]) (RulePackRule of hscaffold.model.module.rule.pack.rule.rule, with its property id; RuleOff(rule: str, reason: str) of hscaffold.model.module.rule.pack.off.off):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.OFF)\n    def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]: key = rule.id, fields = rule.model_dump(mode=\"json\", by_alias=True), in order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS only, no setting, no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]: RulePackRule.model_validate(item.fields) for each item. An invalid rule, or a rule whose id differs from its item's key, raises SEPackLayerChangeError.\n    def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]: each OFF change of the extensions, in order, as RuleOff(rule=change.key, reason=change.reason).",
    "done_when": "`uv run pytest tests/engine/managed/layer/rule -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Built on PackLayering[PackT] of hscaffold.engine.managed.layer.base: abstract items(pack, origin: str) -> List[PackItem], policy(base: Sequence[PackItem]) -> LayerPolicy, pack(extension: PackExtension, items: Sequence[PackItem]) -> PackT; inherited layered(base, extensions) -> List[PackItem], apply(base: PackT, origin: str, extensions: Sequence[PackExtension]) -> PackT, merge(ancestor: PackT, extension: PackExtension, offered: PackT, origin: str) -> PackMerge (overlap setting \"*\", PackOverlap.WHOLE, for a REPLACE or OFF whose base item changed). Models PackItem, LayerPolicy, PackExtension, PackMerge, LayerChange (operation, key, fields, reason) and LayerOperation of hscaffold.model.engine.managed.layer; SEPackLayerChangeError of hscaffold.engine.managed.layer.exception.\n\nModule hscaffold.engine.managed.layer.rule.rule\n  class RulePackLayering(PackLayering[List[RulePackRule]]) (RulePackRule of hscaffold.model.module.rule.pack.rule.rule, with its property id; RuleOff(rule: str, reason: str) of hscaffold.model.module.rule.pack.off.off):\n    OPERATIONS: ClassVar[Tuple[LayerOperation, ...]] = (LayerOperation.ADD, LayerOperation.REPLACE, LayerOperation.OFF)\n    def items(self, pack: List[RulePackRule], origin: str) -> List[PackItem]: key = rule.id, fields = rule.model_dump(mode=\"json\", by_alias=True), in order.\n    def policy(self, base: Sequence[PackItem]) -> LayerPolicy: OPERATIONS only, no setting, no protected key.\n    def pack(self, extension: PackExtension, items: Sequence[PackItem]) -> List[RulePackRule]: RulePackRule.model_validate(item.fields) for each item. An invalid rule, or a rule whose id differs from its item's key, raises SEPackLayerChangeError.\n    def off(self, extensions: Sequence[PackExtension]) -> List[RuleOff]: each OFF change of the extensions, in order, as RuleOff(rule=change.key, reason=change.reason).",
    "wave": 6
  },
  {
    "id": "K27",
    "title": "Build WorkflowExtension: read, resolve and merge the team's workflow extensions",
    "agent": "implementer",
    "depends_on": [
      "K12",
      "K22",
      "K26"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/workflow/extension/__init__.py",
      "src/hscaffold/module/lifecycle/workflow/extension/extension.py"
    ],
    "brief": "Build WorkflowExtension, the team's own workflow packs in `.hscaffold/workflows/`, which the project versions and changes by pull request (BR-F9-05, docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). A file with `extends` is an extension; a file without is a full copy, which runs unchanged (D47, docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md). Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 2, 5, 6, 7 and 8; UC-F3-08 A4 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md); BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md); BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md). Read pinned packs as WorkflowUpdate and PackDifference do (PackSource.pinned(), PackSource.store.folder(kind, name), WorkflowPackFile(folder=...)). Write through a temporary file and os.replace, as CustomWorkflow._write does. Never log a pack's content. Follow AGENT.md (Layers: module imports engine, extension, core and model; Logging; Messages). Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md). The tests are K12's.\n\nInterface (the tests and the code meet on it): Module hscaffold.module.lifecycle.workflow.extension.extension\n  class WorkflowExtension: the team's own workflow extensions (REQ-T06-26).\n    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"workflows\")\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, root: Path, engine_version: Optional[str] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None (source: PackSource(root, engine_version) of hscaffold.extension.registry.source.source when None)\n    def folder(self) -> Path: root / \".hscaffold\" / \"workflows\".\n    def path(self, name: str) -> Path: folder() / f\"{name}.yaml\".\n    def is_extension(self, name: str) -> bool: True when the team file exists and is a mapping holding the key PackExtension.KEY (\"extends\"); False for a full copy or a missing file.\n    def read(self, name: str) -> PackExtension: raises SEPackLayerUnreadableError (unreadable, not UTF-8, not YAML) and SEPackLayerChangeError (invalid, or a name other than the file's stem).\n    def blank(self, source: str, name: str) -> PackExtension: an extension of the shipped pack source (WorkflowPackFile(version=engine_version).read(source)) with no change: name, the shipped version and engine, extends f\"{source}@>={v},<{major + 1}\" (v the shipped version, major its first number), base v.\n    def render(self, extension: PackExtension) -> bytes: the YAML of extension.model_dump(mode=\"json\", by_alias=True, exclude_none=True), keys in model order, UTF-8 with LF line ends, the same bytes on every system.\n    def write(self, extension: PackExtension) -> None: writes path(extension.name) whole, through a temporary file beside it, creating the folder.\n    def resolve(self, name: str) -> ResolvedWorkflowPack: a full pack (a team copy, else the shipped pack) gives chain [f\"{name}@{version}\"] and every origin name. An extension is resolved from the deepest base up, with PackChain (hscaffold.engine.managed.layer.chain.chain) and WorkflowPackLayering (hscaffold.engine.managed.layer.workflow.workflow). The base of an extension is the team file of its name, but when the base has the extension's own name it is the workflow pack pinned in the lock (read from the PackSource store folder of kind workflow), and then the shipped pack. The base's version must lie inside extends (SEPackLayerBaseRangeError). The resolved WorkflowPack passes WorkflowPack's validation, every control included. Raises SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError, SEPackLayerControlError, SEPackLayerChangeError, SEPackLayerUnreadableError (hscaffold.engine.managed.layer.exception), and the WorkflowPackFile errors of a base (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded).\n    def extensions_of(self, base: str) -> List[PackExtension]: the team extensions whose extends.name is base, sorted by name.\n    def merges(self, change: PackChange) -> List[ExtensionMerge]: for an offered update of a pinned workflow pack (PackChange of hscaffold.model.module.lifecycle.workflow.change.change: preview, current, differences), one ExtensionMerge(extension, version=change.preview.pin.version, merge) per team extension of change.current.name whose extends holds the offered version. ancestor is the pack in the store at the pinned version; offered is WorkflowPackFile(folder=change.preview.checkout, version=engine_version).read(name); merge = WorkflowPackLayering().merge(ancestor, extension, offered, name). Returns [] for a catalogue.\nModels used: PackExtension (name, version, engine, extends: PackBase with name, range, text, contains(version), base, changes) of hscaffold.model.engine.managed.layer.extension.extension; ResolvedWorkflowPack (pack, chain, origins, extends_nothing) of hscaffold.model.module.lifecycle.workflow.resolved.resolved; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) of hscaffold.model.engine.managed.layer.merge.merge.",
    "done_when": "`uv run pytest tests/module/lifecycle/workflow/extension -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "Module hscaffold.module.lifecycle.workflow.extension.extension\n  class WorkflowExtension: the team's own workflow extensions (REQ-T06-26).\n    FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"workflows\")\n    SUFFIX: ClassVar[str] = \".yaml\"\n    def __init__(self, root: Path, engine_version: Optional[str] = None, source: Optional[PackSource] = None, logger: Optional[Logger] = None) -> None (source: PackSource(root, engine_version) of hscaffold.extension.registry.source.source when None)\n    def folder(self) -> Path: root / \".hscaffold\" / \"workflows\".\n    def path(self, name: str) -> Path: folder() / f\"{name}.yaml\".\n    def is_extension(self, name: str) -> bool: True when the team file exists and is a mapping holding the key PackExtension.KEY (\"extends\"); False for a full copy or a missing file.\n    def read(self, name: str) -> PackExtension: raises SEPackLayerUnreadableError (unreadable, not UTF-8, not YAML) and SEPackLayerChangeError (invalid, or a name other than the file's stem).\n    def blank(self, source: str, name: str) -> PackExtension: an extension of the shipped pack source (WorkflowPackFile(version=engine_version).read(source)) with no change: name, the shipped version and engine, extends f\"{source}@>={v},<{major + 1}\" (v the shipped version, major its first number), base v.\n    def render(self, extension: PackExtension) -> bytes: the YAML of extension.model_dump(mode=\"json\", by_alias=True, exclude_none=True), keys in model order, UTF-8 with LF line ends, the same bytes on every system.\n    def write(self, extension: PackExtension) -> None: writes path(extension.name) whole, through a temporary file beside it, creating the folder.\n    def resolve(self, name: str) -> ResolvedWorkflowPack: a full pack (a team copy, else the shipped pack) gives chain [f\"{name}@{version}\"] and every origin name. An extension is resolved from the deepest base up, with PackChain (hscaffold.engine.managed.layer.chain.chain) and WorkflowPackLayering (hscaffold.engine.managed.layer.workflow.workflow). The base of an extension is the team file of its name, but when the base has the extension's own name it is the workflow pack pinned in the lock (read from the PackSource store folder of kind workflow), and then the shipped pack. The base's version must lie inside extends (SEPackLayerBaseRangeError). The resolved WorkflowPack passes WorkflowPack's validation, every control included. Raises SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError, SEPackLayerControlError, SEPackLayerChangeError, SEPackLayerUnreadableError (hscaffold.engine.managed.layer.exception), and the WorkflowPackFile errors of a base (SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded).\n    def extensions_of(self, base: str) -> List[PackExtension]: the team extensions whose extends.name is base, sorted by name.\n    def merges(self, change: PackChange) -> List[ExtensionMerge]: for an offered update of a pinned workflow pack (PackChange of hscaffold.model.module.lifecycle.workflow.change.change: preview, current, differences), one ExtensionMerge(extension, version=change.preview.pin.version, merge) per team extension of change.current.name whose extends holds the offered version. ancestor is the pack in the store at the pinned version; offered is WorkflowPackFile(folder=change.preview.checkout, version=engine_version).read(name); merge = WorkflowPackLayering().merge(ancestor, extension, offered, name). Returns [] for a catalogue.\nModels used: PackExtension (name, version, engine, extends: PackBase with name, range, text, contains(version), base, changes) of hscaffold.model.engine.managed.layer.extension.extension; ResolvedWorkflowPack (pack, chain, origins, extends_nothing) of hscaffold.model.module.lifecycle.workflow.resolved.resolved; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) of hscaffold.model.engine.managed.layer.merge.merge.",
    "wave": 6
  },
  {
    "id": "K25",
    "title": "AgentPackResolver applies the team's agent pack extensions",
    "agent": "implementer",
    "depends_on": [
      "K10",
      "K20",
      "K23"
    ],
    "files": [
      "src/hscaffold/engine/managed/agent/agent.py"
    ],
    "brief": "Make AgentPackResolver read the team's agent packs from `.hscaffold/agent-packs/<name>.yaml` and apply them over the shipped and pinned packs, from the deepest base up. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 1, 3 and 8; REQ-T05-15 (docs/specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-15-the-neutral-agent-pack-is-rendered-into-every-adapter.md); BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md). Open files with encoding=\"utf-8\", parse YAML with yaml.safe_load, never log the content of a file, and log at ERROR before each raise. With no team folder, resolve() gives byte for byte what it gave before (D47). Follow AGENT.md. The tests are K10's, and the existing tests/engine/managed/agent/test_agent.py and tests/engine/managed/render/test_render.py keep passing.\n\nInterface (the tests and the code meet on it): hscaffold.engine.managed.agent.agent.AgentPackResolver keeps pinned() of T9.44. Its constructor adds engine_version before logger:\n  def __init__(self, root: Path, packs: Optional[AgentPackFile] = None, source: Optional[PackSource] = None, store: Optional[PackStore] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None (engine_version: the running engine's version, PackageVersion().read() of hscaffold.core.terminal.version.version when None)\n  TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"agent-packs\")\n  SUFFIX: ClassVar[str] = \".yaml\"\n  def team_folder(self) -> Path: root / \".hscaffold\" / \"agent-packs\".\n  def team(self) -> List[PackExtension]: every <name>.yaml of the team folder read as a PackExtension (hscaffold.model.engine.managed.layer.extension.extension), sorted by name; [] when the folder is missing. Raises SEPackLayerUnreadableError when a file cannot be read, or is not UTF-8 or YAML, and SEPackLayerChangeError when it does not validate or its name is not the file's stem.\n  def resolve(self) -> AgentPack: as before, the shipped pack replaced by the pinned ones; then the team extensions applied with AgentPackLayering (hscaffold.engine.managed.layer.agent.agent) apply(resolved, resolved.name, chain) from the deepest base up, ordered by PackChain.order (hscaffold.engine.managed.layer.chain.chain). A base named AgentPack.DEFAULT_NAME (\"default\") is the pack resolved so far; any other base must be a team extension. With no team extension the result is unchanged. Besides the existing errors it raises, all of hscaffold.engine.managed.layer.exception: SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError (more than three extensions), SEPackLayerControlError, SEPackLayerChangeError (also when the team extensions are not one chain, that is when more than one is extended by none), and SEPackLayerBaseRangeError when the extends range of an extension of default does not hold engine_version.",
    "done_when": "`uv run pytest tests/engine/managed/agent tests/engine/managed/render -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "hscaffold.engine.managed.agent.agent.AgentPackResolver keeps pinned() of T9.44. Its constructor adds engine_version before logger:\n  def __init__(self, root: Path, packs: Optional[AgentPackFile] = None, source: Optional[PackSource] = None, store: Optional[PackStore] = None, engine_version: Optional[str] = None, logger: Optional[Logger] = None) -> None (engine_version: the running engine's version, PackageVersion().read() of hscaffold.core.terminal.version.version when None)\n  TEAM_FOLDER_PARTS: ClassVar[Tuple[str, ...]] = (\".hscaffold\", \"agent-packs\")\n  SUFFIX: ClassVar[str] = \".yaml\"\n  def team_folder(self) -> Path: root / \".hscaffold\" / \"agent-packs\".\n  def team(self) -> List[PackExtension]: every <name>.yaml of the team folder read as a PackExtension (hscaffold.model.engine.managed.layer.extension.extension), sorted by name; [] when the folder is missing. Raises SEPackLayerUnreadableError when a file cannot be read, or is not UTF-8 or YAML, and SEPackLayerChangeError when it does not validate or its name is not the file's stem.\n  def resolve(self) -> AgentPack: as before, the shipped pack replaced by the pinned ones; then the team extensions applied with AgentPackLayering (hscaffold.engine.managed.layer.agent.agent) apply(resolved, resolved.name, chain) from the deepest base up, ordered by PackChain.order (hscaffold.engine.managed.layer.chain.chain). A base named AgentPack.DEFAULT_NAME (\"default\") is the pack resolved so far; any other base must be a team extension. With no team extension the result is unchanged. Besides the existing errors it raises, all of hscaffold.engine.managed.layer.exception: SEPackLayerBaseMissingError, SEPackLayerLoopError, SEPackLayerTooDeepError (more than three extensions), SEPackLayerControlError, SEPackLayerChangeError (also when the team extensions are not one chain, that is when more than one is extended by none), and SEPackLayerBaseRangeError when the extends range of an extension of default does not hold engine_version.",
    "wave": 7
  },
  {
    "id": "K28",
    "title": "workflow new writes an extension, --copy a copy; check and explain resolve it",
    "agent": "implementer",
    "depends_on": [
      "K13",
      "K27"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/workflow/custom/custom.py",
      "src/hscaffold/module/lifecycle/workflow/diagram/diagram.py"
    ],
    "brief": "Change CustomWorkflow and WorkflowDiagram. `new` now writes an extension with no change at the installed version, and `copy=True` writes the whole copy as before. `check` validates the resolved pack. `explain` says what a pack extends (\"Extends nothing.\" for a copied pack) and names the pack that set each step. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criteria 2, 6, 7 and 8; UC-F3-08 A4 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md); BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md); BR-F5-13, through WorkflowPackCheck; D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md): a diagram drawn without origins is byte for byte what it was. Use WorkflowExtension of hscaffold.module.lifecycle.workflow.extension.extension, and change nothing under src/hscaffold/engine/orchestrator/. Follow AGENT.md. The tests are K13's, and every other test under tests/module/lifecycle/workflow keeps passing.\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.custom.custom.CustomWorkflow (constructor unchanged: root, engine_version=None, assume_yes=False, console=None, logger=None):\n  def new(self, source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode: copy=True writes the whole copy, as before. Otherwise it writes WorkflowExtension.blank(source, name or source), rendered by WorkflowExtension.render, to WorkflowExtension.path(name), after the same approval (QUESTION, COMMAND). The same bytes already there print \"Already up to date.\" and return SUCCESS; a different file raises SEWorkflowPackExists. FAILURE with no terminal and no --yes.\n  def check(self, name: str = \"default\") -> ExitCode: for an extension (WorkflowExtension.is_extension), it validates the resolved pack (WorkflowExtension.resolve), refuses a provider's word in the extension file's text (WorkflowPackCheck().ensure_text(name, text)) and checks each full pack of the chain as before; a full pack is checked as before. Prints \"The workflow pack {name} is valid.\" and returns SUCCESS. Raises the SEPackLayer* errors of resolve (hscaffold.engine.managed.layer.exception), SEWorkflowPackCheckNotNeutral and the existing errors.\n  def explain(self, name: str = \"default\") -> ExitCode: writes \"Extends nothing.\" for a pack with no extends, else f\"Extends {bases}.\" where bases are the chain entries below the pack, deepest first, joined by \", \" (such as \"Extends default@1.4.0.\"); then the lines of WorkflowDiagram.draw(resolved.pack, resolved.origins) for an extension, or WorkflowDiagram.draw(pack) for a full pack.\nhscaffold.module.lifecycle.workflow.diagram.diagram.WorkflowDiagram:\n  def label(self, step: WorkflowStep, origin: Optional[str] = None) -> str: as before, plus the words f\"set by {origin}\" when origin is given.\n  def draw(self, pack: WorkflowPack, origins: Optional[Mapping[str, str]] = None) -> str: as before; with origins, each step's label names the pack that set it. Without origins the text is byte for byte what it was.\nUses WorkflowExtension (hscaffold.module.lifecycle.workflow.extension.extension): is_extension(name) -> bool, read(name) -> PackExtension, blank(source, name) -> PackExtension, render(extension) -> bytes, path(name) -> Path, resolve(name) -> ResolvedWorkflowPack (pack, chain of \"<name>@<version>\" deepest first, origins step -> pack name, extends_nothing).",
    "done_when": "`uv run pytest tests/module/lifecycle/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "hscaffold.module.lifecycle.workflow.custom.custom.CustomWorkflow (constructor unchanged: root, engine_version=None, assume_yes=False, console=None, logger=None):\n  def new(self, source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode: copy=True writes the whole copy, as before. Otherwise it writes WorkflowExtension.blank(source, name or source), rendered by WorkflowExtension.render, to WorkflowExtension.path(name), after the same approval (QUESTION, COMMAND). The same bytes already there print \"Already up to date.\" and return SUCCESS; a different file raises SEWorkflowPackExists. FAILURE with no terminal and no --yes.\n  def check(self, name: str = \"default\") -> ExitCode: for an extension (WorkflowExtension.is_extension), it validates the resolved pack (WorkflowExtension.resolve), refuses a provider's word in the extension file's text (WorkflowPackCheck().ensure_text(name, text)) and checks each full pack of the chain as before; a full pack is checked as before. Prints \"The workflow pack {name} is valid.\" and returns SUCCESS. Raises the SEPackLayer* errors of resolve (hscaffold.engine.managed.layer.exception), SEWorkflowPackCheckNotNeutral and the existing errors.\n  def explain(self, name: str = \"default\") -> ExitCode: writes \"Extends nothing.\" for a pack with no extends, else f\"Extends {bases}.\" where bases are the chain entries below the pack, deepest first, joined by \", \" (such as \"Extends default@1.4.0.\"); then the lines of WorkflowDiagram.draw(resolved.pack, resolved.origins) for an extension, or WorkflowDiagram.draw(pack) for a full pack.\nhscaffold.module.lifecycle.workflow.diagram.diagram.WorkflowDiagram:\n  def label(self, step: WorkflowStep, origin: Optional[str] = None) -> str: as before, plus the words f\"set by {origin}\" when origin is given.\n  def draw(self, pack: WorkflowPack, origins: Optional[Mapping[str, str]] = None) -> str: as before; with origins, each step's label names the pack that set it. Without origins the text is byte for byte what it was.\nUses WorkflowExtension (hscaffold.module.lifecycle.workflow.extension.extension): is_extension(name) -> bool, read(name) -> PackExtension, blank(source, name) -> PackExtension, render(extension) -> bytes, path(name) -> Path, resolve(name) -> ResolvedWorkflowPack (pack, chain of \"<name>@<version>\" deepest first, origins step -> pack name, extends_nothing).",
    "wave": 7
  },
  {
    "id": "K29",
    "title": "workflow update merges the team's extensions three ways and asks about overlaps",
    "agent": "implementer",
    "depends_on": [
      "K14",
      "K27"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/workflow/update/update.py",
      "src/hscaffold/module/lifecycle/workflow/preview/preview.py"
    ],
    "brief": "Extend `workflow update` to the team's extensions. When a newer version of a pinned workflow pack is offered, each team extension of it is merged three ways and shown in the preview. Each overlap is asked with \"keep the extension's\" first, and nothing is pinned or written until the person has confirmed and answered every overlap; with --yes or no terminal and an overlap, the old base stays pinned and the exit code is 1. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md) criterion 5; BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md); BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md); UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md) A5 and E4; S-F3-01 (docs/specs/02-functional/f03-harness-lifecycle/screens/s-f3-01-upgrade-preview.md), its overlap line. A failed write of an extension file restores the lock, the store and the extension files: extend the existing snapshot logic with the extension files' previous bytes. Follow AGENT.md: Logging (never a source or a pack's content), and async methods after the sync ones in each banner. The tests are K14's, and every existing test under tests/module/lifecycle/workflow keeps passing. Tests must pass on Windows, macOS and Linux (docs/specs/05-non-functional/platforms.md).\n\nInterface (the tests and the code meet on it): hscaffold.module.lifecycle.workflow.update.update.WorkflowUpdate keeps its constructor (root, engine_version=None, dry_run=False, assume_yes=False, console=None, source=None, logger=None) and adds self.extensions = WorkflowExtension(root, engine_version, source=self.source) and self.merger = ThreeWayPackMerge():\n  OVERLAP_QUESTION: ClassVar[str] = \"Overlap in {name}, {key} {setting}: which to keep?\"\n  async def plan(self) -> WorkflowUpdatePlan: as before, and plan.merges holds WorkflowExtension.merges(change) for every workflow change.\n  def settle(self, plan: WorkflowUpdatePlan) -> Optional[List[PackExtension]]: asks each overlap of each merge through a ChoicePrompt (hscaffold.core.terminal.prompt.choice.choice: console, question, answer_from, choices, default) whose choices are [OverlapChoice.KEEP_EXTENSION.value, OverlapChoice.TAKE_BASE.value], \"keep-extension\" first and the default. Returns ThreeWayPackMerge.settle(merge.merge, merge.extension, choices, merge.version) for each merge, or None, asking nothing, when an overlap cannot be asked (assume_yes, or no terminal).\n  def apply(self, plan: WorkflowUpdatePlan, extensions: Sequence[PackExtension] = ()) -> List[PackPin]: installs the pins as before, then writes each extension with WorkflowExtension.write. A failed write puts the lock, the store and the extension files back, and the error propagates.\n  async def update(self, rollback: Optional[str] = None) -> ExitCode: preview and confirmation as before. When the plan has an overlap and settle gives None, it prints that the overlaps wait for the person, writes nothing and returns ExitCode.FAILURE, so the old base stays pinned. A declined confirmation writes nothing. After the answers it calls apply(plan, extensions), where a clean merge's extension is merge.extension.with_base(merge.version).\nhscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview.display(plan) prints, after the packs, one line per merge f\"{extension.name} extends {extension.extends.name}: merged with {version}, {n} overlaps.\" and one line per overlap f\"? overlap   {extension.name} {key} {setting}: keep the extension's (recommended), take the base's\".\nModels: WorkflowUpdatePlan (changes, refusals, merges: List[ExtensionMerge], idle, overlaps -> int) of hscaffold.model.module.lifecycle.workflow.plan.plan; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) and PackOverlap (key, setting, base, extension, offered) of hscaffold.model.engine.managed.layer; PackExtension (with_base, without, base) of hscaffold.model.engine.managed.layer.extension.extension; OverlapChoice of hscaffold.model.engine.managed.layer.enums.",
    "done_when": "`uv run pytest tests/module/lifecycle/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "hscaffold.module.lifecycle.workflow.update.update.WorkflowUpdate keeps its constructor (root, engine_version=None, dry_run=False, assume_yes=False, console=None, source=None, logger=None) and adds self.extensions = WorkflowExtension(root, engine_version, source=self.source) and self.merger = ThreeWayPackMerge():\n  OVERLAP_QUESTION: ClassVar[str] = \"Overlap in {name}, {key} {setting}: which to keep?\"\n  async def plan(self) -> WorkflowUpdatePlan: as before, and plan.merges holds WorkflowExtension.merges(change) for every workflow change.\n  def settle(self, plan: WorkflowUpdatePlan) -> Optional[List[PackExtension]]: asks each overlap of each merge through a ChoicePrompt (hscaffold.core.terminal.prompt.choice.choice: console, question, answer_from, choices, default) whose choices are [OverlapChoice.KEEP_EXTENSION.value, OverlapChoice.TAKE_BASE.value], \"keep-extension\" first and the default. Returns ThreeWayPackMerge.settle(merge.merge, merge.extension, choices, merge.version) for each merge, or None, asking nothing, when an overlap cannot be asked (assume_yes, or no terminal).\n  def apply(self, plan: WorkflowUpdatePlan, extensions: Sequence[PackExtension] = ()) -> List[PackPin]: installs the pins as before, then writes each extension with WorkflowExtension.write. A failed write puts the lock, the store and the extension files back, and the error propagates.\n  async def update(self, rollback: Optional[str] = None) -> ExitCode: preview and confirmation as before. When the plan has an overlap and settle gives None, it prints that the overlaps wait for the person, writes nothing and returns ExitCode.FAILURE, so the old base stays pinned. A declined confirmation writes nothing. After the answers it calls apply(plan, extensions), where a clean merge's extension is merge.extension.with_base(merge.version).\nhscaffold.module.lifecycle.workflow.preview.preview.WorkflowUpdatePreview.display(plan) prints, after the packs, one line per merge f\"{extension.name} extends {extension.extends.name}: merged with {version}, {n} overlaps.\" and one line per overlap f\"? overlap   {extension.name} {key} {setting}: keep the extension's (recommended), take the base's\".\nModels: WorkflowUpdatePlan (changes, refusals, merges: List[ExtensionMerge], idle, overlaps -> int) of hscaffold.model.module.lifecycle.workflow.plan.plan; ExtensionMerge (extension, version, merge) of hscaffold.model.module.lifecycle.workflow.merge.merge; PackMerge (items, overlaps, clean) and PackOverlap (key, setting, base, extension, offered) of hscaffold.model.engine.managed.layer; PackExtension (with_base, without, base) of hscaffold.model.engine.managed.layer.extension.extension; OverlapChoice of hscaffold.model.engine.managed.layer.enums.",
    "wave": 7
  },
  {
    "id": "K30",
    "title": "Add --copy to hscaffold workflow new",
    "agent": "implementer",
    "depends_on": [
      "K15",
      "K28"
    ],
    "files": [
      "src/hscaffold/command/workflow.py"
    ],
    "brief": "Add the `--copy` option (Proposed) to `hscaffold workflow new`, and say in NEW_HELP that `new` now writes an extension (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). The command class holds no logic (AGENT.md, Reversed: no branch, loop, try, with or comprehension): it calls CustomWorkflow.new. Update the class's Attributes docstring. The tests are K15's.\n\nInterface (the tests and the code meet on it): hscaffold.command.workflow.WorkflowCommand (a command class: no logic, it calls a module):\n  COPY_HELP: ClassVar[str] = \"Write the whole copy of the pack instead of an extension of it.\"\n  NEW_HELP: ClassVar[str] = \"Write an extension of a shipped workflow pack into the project, to make your own.\"\n  def new(self, ctx: typer.Context, source: Annotated[str, typer.Option(\"--from\", help=WorkflowCommand.FROM_HELP)] = \"default\", name: Annotated[Optional[str], typer.Option(\"--name\", help=WorkflowCommand.NAME_HELP)] = None, copy: Annotated[bool, typer.Option(\"--copy\", help=WorkflowCommand.COPY_HELP)] = False, yes: Annotated[bool, typer.Option(\"--yes\", help=WorkflowCommand.YES_HELP)] = False) -> None: calls CustomWorkflow(self._roots().project, assume_yes=yes).new(source, name, copy) and leaves with its code.\nCustomWorkflow.new(source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode of hscaffold.module.lifecycle.workflow.custom.custom writes an extension of source (a YAML file with the key extends: \"<source>@<range>\") or, with copy=True, the whole copy (with steps and no extends), to .hscaffold/workflows/<name>.yaml.",
    "done_when": "`uv run pytest tests/command/workflow -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run mypy src` and `uv run ruff check src tests` pass.",
    "interface": "hscaffold.command.workflow.WorkflowCommand (a command class: no logic, it calls a module):\n  COPY_HELP: ClassVar[str] = \"Write the whole copy of the pack instead of an extension of it.\"\n  NEW_HELP: ClassVar[str] = \"Write an extension of a shipped workflow pack into the project, to make your own.\"\n  def new(self, ctx: typer.Context, source: Annotated[str, typer.Option(\"--from\", help=WorkflowCommand.FROM_HELP)] = \"default\", name: Annotated[Optional[str], typer.Option(\"--name\", help=WorkflowCommand.NAME_HELP)] = None, copy: Annotated[bool, typer.Option(\"--copy\", help=WorkflowCommand.COPY_HELP)] = False, yes: Annotated[bool, typer.Option(\"--yes\", help=WorkflowCommand.YES_HELP)] = False) -> None: calls CustomWorkflow(self._roots().project, assume_yes=yes).new(source, name, copy) and leaves with its code.\nCustomWorkflow.new(source: str = \"default\", name: Optional[str] = None, copy: bool = False) -> ExitCode of hscaffold.module.lifecycle.workflow.custom.custom writes an extension of source (a YAML file with the key extends: \"<source>@<range>\") or, with copy=True, the whole copy (with steps and no extends), to .hscaffold/workflows/<name>.yaml.",
    "wave": 8
  },
  {
    "id": "K31",
    "title": "README of src/hscaffold/engine/managed: the layered packs",
    "agent": "doc-writer",
    "depends_on": [
      "K20",
      "K21",
      "K22",
      "K23",
      "K24",
      "K25"
    ],
    "files": [
      "src/hscaffold/engine/managed/README.md"
    ],
    "brief": "Update the README of src/hscaffold/engine/managed/ to cover the new `layer/` package and the team's agent packs in AgentPackResolver. Explain how an extension of a workflow, agent or rule pack is applied (LayerApplication), how a chain is ordered and limited (PackChain), and how the three-way merge reports overlaps and settles them (ThreeWayPackMerge), with the PackLayering base and its three kinds. Extend the Mermaid diagram with the layering. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md): the root README's shape and prose on how it works. Draw no graph and touch no `.graphify/` folder. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), D61 (docs/specs/06-decisions/product/d61-extensible-at-every-level-team-owned-files-layered-packs-company-and-personal-levels.md). Say that the rule pack layering is not yet called by `rule pack add` or `rule pack update`.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/engine/managed` prints nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K33",
    "title": "README of src/hscaffold/module/lifecycle: team extensions, new, check, explain and update",
    "agent": "doc-writer",
    "depends_on": [
      "K27",
      "K28",
      "K29"
    ],
    "files": [
      "src/hscaffold/module/lifecycle/README.md"
    ],
    "brief": "Update the README of src/hscaffold/module/lifecycle/. Cover WorkflowExtension and the folders `.hscaffold/workflows/` and `.hscaffold/agent-packs/` (`rule-packs/` is not read yet). Explain that `workflow new` writes an extension and `--copy` the whole copy, that `workflow check` validates the resolved pack, that `workflow explain` says what a pack extends and who set each step, and how `workflow update` merges extensions three ways, asks about overlaps (\"keep the extension's\" first) and keeps the old base pinned until the person answers. Replace the sentence that says `new` copies the pack. Extend the Mermaid diagram. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph. Specifications: REQ-T06-26 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md), UC-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md), BR-F3-10 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-10-an-overridden-managed-file-is-merged-three-ways.md), BR-F3-08 (docs/specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-08-nothing-is-written-without-the-person-s-approval.md), BR-F9-05 (docs/specs/02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md).",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/lifecycle` prints nothing.",
    "interface": "",
    "wave": 8
  },
  {
    "id": "K36",
    "title": "README of src/hscaffold/command: workflow new --copy",
    "agent": "doc-writer",
    "depends_on": [
      "K30"
    ],
    "files": [
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update the README of src/hscaffold/command/ wherever it describes `hscaffold workflow new`: it now writes an extension of the shipped pack, and `--copy` (Proposed) writes the whole copy (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md). Change nothing else. Follow the `readme` skill (.claude/skills/readme/) and TKT-29 (docs/harness/rules/tkt-29.md); draw no graph.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 9
  },
  {
    "id": "K37",
    "title": "Manual page f03-harness-lifecycle: workflow new writes an extension, --copy a copy, explain names the base",
    "agent": "doc-writer",
    "depends_on": [
      "K28",
      "K30"
    ],
    "files": [
      "docs/manual/f03-harness-lifecycle.md"
    ],
    "brief": "Update the user manual page docs/manual/f03-harness-lifecycle.md where it shows `hscaffold workflow new` and `hscaffold workflow explain`, so that it matches what K28 and K30 built (REQ-T06-26 criterion 6, docs/specs/03-technical/t06-orchestrator/requirements/req-t06-26-layered-packs-that-extend-another-with-a-three-way-merge.md; UC-F3-08 A4, docs/specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-08-update-the-workflow-packs-and-model-catalogues.md): (1) the prose says that `new` now writes an extension of the shipped pack and that `--copy` writes the whole copy, and the page mentions the `--copy` option beside `hscaffold workflow new`, as tests/layout/documentation/manual/help/test_coverage.py requires; (2) every console block shows the real output of its command, run in this ticket's tree: the `$ hscaffold workflow explain` block starts with the line `Extends nothing.` before `flowchart TD`, as tests/layout/documentation/manual/run/test_run.py checks. Run each command shown to copy its output exactly; invent no output. Change nothing else on the page.",
    "done_when": "`uv run pytest tests/layout/documentation/manual -n 2` passes, with test_run.py[f03-harness-lifecycle] and test_coverage.py[hscaffold-workflow-new] among the passing tests.",
    "interface": "",
    "wave": 10
  }
]
```

</details>
