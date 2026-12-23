# 🎫 T5.18: The `quick` and `thorough` packs, chosen per ticket

**Plan:** 🟢 Approved

**Push:** 🟢 Approved

<!-- ticket:specs -->
## 📚 Specifications

The specification and design pages of [TICKET.md](TICKET.md), copied by `python3 .claude/scripts/tickets/ticket_refs.py sync`.

- [📌 REQ-T06-15](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)
- [📜 D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md)
- [📝 UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md)
- [📏 BR-F5-12 No workflow pack removes the person's controls](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)
- [📏 BR-F5-13 A workflow pack names no provider, tool or model](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)
- [📏 BR-F5-10 Each agent kind runs on its tier](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)
- [🔀 FL-F5-01 Plan a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-01-plan-a-ticket.md)
- [🔀 FL-F5-02 Run a ticket](../../specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md)
- [🗃️ E-F5-01 Ticket](../../specs/02-functional/f05-tickets/data/e-f5-01-ticket.md)
- [🗃️ E-F5-02 Plan and task](../../specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md)
- [📌 REQ-T06-17 Review lenses run in parallel](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md)
- [📜 D47 V2 keeps today's behaviour and asks when in doubt](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)
- [Configuration](../../technical/configuration.md#orchestrator)
- [🔌 I-T06-01 Agent run contract](../../specs/03-technical/t06-orchestrator/interfaces/i-t06-01-agent-run-contract.md)
- [🖥️ S-F5-02: Plan view](../../specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md)
- [Maintainability](../../specs/05-non-functional/maintainability.md#measure)
- [Platforms](../../specs/05-non-functional/platforms.md)
- [📌 REQ-T11-06](../../specs/03-technical/t11-documentation/requirements/req-t11-06-the-head-to-head-against-bmad-and-openspec.md)
<!-- /ticket:specs -->

## 📑 Summary

T5.18 ships the `quick` and `thorough` workflow packs as data beside `default` in the `workflow-pack` section of conf/app.yaml. It also adds a size-to-pack proposal catalogue (`workflow-proposal`) and a new package, src/hscaffold/module/ticket/pack/, with three parts: WorkflowPackProposal, which reads the ticket's size from ticket-graph.json through a new Roadmap.size; TicketPackSelection, which handles a named pack, the proposal with the recommended option first, the fallback with a warning when there is no terminal, and the refusals; and the SETicketPack* errors. TicketPlanFile records a non-default pack's name and version in PLAN.md and names it in the plan view. TicketPlanning and TicketGroupPlanning take the `--workflow` pack, and TicketCommand.plan_ticket exposes the option. Wave 1 has 8 test-writer tasks, one per behaviour: shipped packs, Roadmap.size, proposal, selection with its errors, the plan file, the planning flows, the command, and the sample small and risky tickets run through the stand-in recorder. Then 7 implementer tasks follow their tests: the data, Roadmap.size, the plan file, the errors and proposal, the selection, the planning and the command. The plan ends with 3 doc-writer tasks for src/hscaffold/module/ticket/README.md, src/hscaffold/conf/README.md and src/hscaffold/command/README.md. A plan where `default` is in force with no choice stays byte for byte today's.

## 🧐 Assumptions

- UC-F5-12 reads the ticket's size from the roadmap row and gives its thresholds as "Proposed", with no value. The roadmap rows show no size, while `phases/gantt/ticket-graph.json` holds a `size` per ticket. That size is taken as the source, a small one proposing `quick`. The owner is to confirm.
- No page says what makes a ticket "risky". The most conservative choice is taken: only the size read for the ticket proposes `thorough`, on its largest value, and every other ticket proposes `default`.
- The roadmap row says the person confirms the pack "with the plan", while UC-F5-12 asks before planning. UC-F5-12 is followed, and the plan that records the pack is then approved by the person.
- T5.15 keeps the shipped `default` pack in the `workflow-pack` section of `src/hscaffold/conf/app.yaml`, while the row's path is `engine/orchestrator/pack/shipped/`. The data of `quick` and `thorough` goes beside `default` in `conf/app.yaml` (D56).
- The row's paths name neither the `ticket plan` command, the plan writer and plan view, nor the pack models, which the `--workflow` option, the recording of the pack and the lenses of `thorough` may need to change.
- The schema of T5.15 has no key for review lenses. Which lenses `thorough` lists, what "a second planner's reading" does with its findings and which fix round becomes the third (done check or review) are not stated. The five lenses of REQ-T06-17 and a third round for each step that today has 2 are taken.
- REQ-T06-15 asks that a quick ticket's measured tokens and time be recorded. It is read as the timings and tokens every run already records (T5.12, T5.25), with no new record in this ticket.
- The tiers, reasoning levels and turn limits of `quick` and `thorough` are not stated. Those of `default` are reused.
- The `--workflow` option, `orchestrator.workflow` and the thresholds are marked "(Proposed)", and UC-F5-12, BR-F5-12, BR-F5-13, REQ-T06-15 and REQ-T06-17 are proposed, waiting for the owner's confirmation.
- UC-F5-12 reads the ticket's size from the roadmap row and gives its thresholds as "Proposed", with no value. The roadmap rows show no size, while `phases/gantt/ticket-graph.json` holds a `size` per ticket. That size is taken as the source, a small one proposing `quick`. The owner is to confirm.
- No page says what makes a ticket "risky". The most conservative choice is taken: only the size read for the ticket proposes `thorough`, on its largest value, and every other ticket proposes `default`.
- The roadmap row says the person confirms the pack "with the plan", while UC-F5-12 asks before planning. UC-F5-12 is followed, and the plan that records the pack is then approved by the person.
- T5.15 keeps the shipped `default` pack in the `workflow-pack` section of `src/hscaffold/conf/app.yaml`, while the row's path is `engine/orchestrator/pack/shipped/`. The data of `quick` and `thorough` goes beside `default` in `conf/app.yaml` (D56).
- The row's paths name neither the `ticket plan` command, the plan writer and plan view, nor the pack models, which the `--workflow` option, the recording of the pack and the lenses of `thorough` may need to change.
- The schema of T5.15 has no key for review lenses. Which lenses `thorough` lists, what "a second planner's reading" does with its findings and which fix round becomes the third (done check or review) are not stated. The five lenses of REQ-T06-17 and a third round for each step that today has 2 are taken.
- REQ-T06-15 asks that a quick ticket's measured tokens and time be recorded. It is read as the timings and tokens every run already records (T5.12, T5.25), with no new record in this ticket.
- The tiers, reasoning levels and turn limits of `quick` and `thorough` are not stated. Those of `default` are reused.
- The `--workflow` option, `orchestrator.workflow` and the thresholds are marked "(Proposed)", and UC-F5-12, BR-F5-12, BR-F5-13, REQ-T06-15 and REQ-T06-17 are proposed, waiting for the owner's confirmation.
- The schema of T5.15 has no key for review lenses, and adding one would change WorkflowStep and break tests/model/engine/orchestrator/pack/step/test_step.py, which must pass unchanged. So `thorough` lists the five lenses of REQ-T06-17 as five reviewer steps (`review-specifications`, `review-tests`, `review-security`, `review-performance`, `review-readability`), with no write tool. T5.21 adds the lens key to the step model and runs the lenses in parallel.
- "A second planner's reading of the plan" is a second planner step, `plan-reading` (tier strong, reasoning high, max-turns 40, no write tool), between `plan` and `plan-approval`. "A third fix round" is rounds 3 on `done-check` and on each review step, where `default` has 2.
- `quick` keeps the plan, the plan approval, the start gate, one implementing agent (agent-kind implementer, max-agents 1, tests-first), the integration, the done-check, the person's code review and the one commit. It drops the reviewer and explainer agents, which BR-F5-12 does not list among the person's controls. The owner is to confirm.
- The tiers, reasoning levels and turn limits of `default` are reused in both packs, and each pack has version "1" and engine ">=0.1", like `default`.
- The size scale is taken as S, M, L. A new `workflow-proposal` section of conf/app.yaml maps S to quick and L to thorough, and any other size proposes nothing. Every ticket of today's ticket-graph.json has size M, so no roadmap ticket of this repository is proposed another pack today.
- A pack is asked for only when the size proposes a pack other than the one the ticket would otherwise get (`orchestrator.workflow`, or `default`). An M ticket, or one whose proposal equals that pack, asks nothing, so today's runs are unchanged (D47).
- PLAN.md records the pack (`**Workflow:** `<name>` version <version>`) and the plan view prints `Workflow: <name> <version>` only for a pack other than `default`. A plan without the line is read as `default`, so a `default` plan and its view stay byte for byte today's (AC 10, NFR-MAINT-10).
- When several tickets are planned at once, no question is asked: a proposal not confirmed is a warning, and the ticket keeps its pack. A `--workflow` given with a group applies to each of its tickets.
- A plan already awaiting approval is shown as today and never replaced by `--workflow`; a warning says it keeps its pack. The `--replace` option of UC-F5-12, alternative 4, does not exist today and is left out of this ticket.
- The pack does not change the planner's prompt, so the plan stays today's. Its steps apply in the run: quick's one implementing agent is the work step's max-agents 1.
- `hscaffold ticket run` is not yet driven by WorkflowPackRun: T5.15 wired no step performers into it. This ticket records the pack in PLAN.md and adds `TicketPackSelection.recorded(plan)`, which gives the pack a run follows, and the tests run each shipped pack's steps from that plan through WorkflowPackRun with a stand-in performer. Swapping the run's own steps for performers of each step kind is left to a later ticket. The owner is to confirm.
- A proposed pack that fails its check (missing, invalid, or an engine range that excludes the engine) is not offered: a warning names it and the ticket keeps its pack. A named pack that fails is refused with SETicketPackRefused, naming the pack and the problem, and nothing is planned.
- The data of the packs lives in conf/app.yaml (D56, AGENT.md), so no Python file goes under src/hscaffold/engine/orchestrator/pack/shipped/. Only the tests go in tests/engine/orchestrator/pack/shipped/, which reuse the StandInRecorder of the default pack's tests.
- src/hscaffold/conf/README.md is held by the open ticket T6.16. But TKT-29 and check_plan.py require an owner for the README of every folder the plan changes, and conf/app.yaml must change. So K17 owns it, and this ticket waits for T6.16 on that one file under the start rule (TKT-16).
- src/hscaffold/command/README.md is held by T8.07 (committed on feature/tickets, not merged). check_plan.py requires an owner for it, since K15 changes src/hscaffold/command/ticket/ticket.py, so K18 owns it, and this ticket waits for T8.07 on that one file under the start rule (TKT-16). No other file held by another ticket is planned.
- docs/technical/configuration.md (held by T6.02) already documents `orchestrator.workflow` and is not changed.
- TICKET.md lists S-F5-02 as a terminal screen. The ticket changes no `frontend/`, so it has no Playwright task (TKT-21 is dormant here), and K05 tests the plan view's Workflow line instead.
- REQ-T06-15 asks that a quick ticket's tokens and time be recorded. This is taken to mean the timings every run already records, so this ticket adds no new record.

<!-- plan:graph -->

> [!NOTE]
> Generated from the json block at the end of this page by `python3 .claude/scripts/tickets/plan.py render`.
> To change a task, edit the json block, then render again: never edit this view by hand.

## 🌊 Waves

| Wave | Tasks | Agents running at once |
| --- | --- | --- |
| 1 | [K01](#k01), [K02](#k02), [K03](#k03), [K04](#k04), [K05](#k05), [K06](#k06), [K07](#k07), [K08](#k08) | 8 of 8 |
| 2 | [K09](#k09), [K10](#k10), [K11](#k11) | 3 of 3 |
| 3 | [K12](#k12), [K17](#k17) | 2 of 2 |
| 4 | [K13](#k13) | 1 of 1 |
| 5 | [K14](#k14) | 1 of 1 |
| 6 | [K15](#k15) | 1 of 1 |
| 7 | [K16](#k16), [K18](#k18) | 2 of 2 |

| Wave | Task | Agent | Depends on | Unblocks |
| --- | --- | --- | --- | --- |
| 1 | [K01](#k01) Tests of the shipped quick and thorough packs | 🧪 test-writer | none | [K09](#k09) |
| 1 | [K02](#k02) Tests of the size of a roadmap ticket | 🧪 test-writer | none | [K10](#k10) |
| 1 | [K03](#k03) Tests of the pack proposal from the ticket size | 🧪 test-writer | none | [K09](#k09), [K12](#k12) |
| 1 | [K04](#k04) Tests of the selection of a ticket's pack and its errors | 🧪 test-writer | none | [K12](#k12), [K13](#k13) |
| 1 | [K05](#k05) Tests of the pack recorded in PLAN.md and named by the plan view | 🧪 test-writer | none | [K11](#k11) |
| 1 | [K06](#k06) Tests of planning a ticket and a group with a workflow pack | 🧪 test-writer | none | [K14](#k14) |
| 1 | [K07](#k07) Tests of the --workflow option of ticket plan | 🧪 test-writer | none | [K15](#k15) |
| 1 | [K08](#k08) Tests of the packs run on a small and a risky sample ticket | 🧪 test-writer | none | [K13](#k13) |
| 2 | [K09](#k09) Ship the quick and thorough packs and the size proposal catalogue | 🐍 implementer | [K01](#k01), [K03](#k03) | [K12](#k12), [K17](#k17) |
| 2 | [K10](#k10) Read the size of a ticket from the ticket graph | 🐍 implementer | [K02](#k02) | [K12](#k12), [K16](#k16) |
| 2 | [K11](#k11) Record the pack in PLAN.md and name it in the plan view | 🐍 implementer | [K05](#k05) | [K13](#k13), [K16](#k16) |
| 3 | [K12](#k12) The ticket pack errors and the proposal from the size | 🐍 implementer | [K03](#k03), [K04](#k04), [K09](#k09), [K10](#k10) | [K13](#k13), [K16](#k16) |
| 3 | [K17](#k17) README of conf: the quick and thorough packs and the size proposal | 📝 doc-writer | [K09](#k09) | none |
| 4 | [K13](#k13) Select the pack of a ticket: named, proposed and confirmed, or kept | 🐍 implementer | [K04](#k04), [K08](#k08), [K11](#k11), [K12](#k12) | [K14](#k14), [K16](#k16) |
| 5 | [K14](#k14) Plan a ticket and a group with the selected pack | 🐍 implementer | [K06](#k06), [K13](#k13) | [K15](#k15), [K16](#k16) |
| 6 | [K15](#k15) The --workflow option of hscaffold ticket plan | 🐍 implementer | [K07](#k07), [K14](#k14) | [K16](#k16), [K18](#k18) |
| 7 | [K16](#k16) README of the ticket module: the workflow pack of a ticket | 📝 doc-writer | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |
| 7 | [K18](#k18) README of command: the --workflow option of ticket plan | 📝 doc-writer | [K15](#k15) | none |

## 🕸️ Dependency graph

```mermaid
flowchart LR
  subgraph W1["Wave 1"]
    direction TB
    K01["K01 · 🧪 test-writer<br/>Tests of the shipped quick and thorough packs"]:::test_writer
    K02["K02 · 🧪 test-writer<br/>Tests of the size of a roadmap ticket"]:::test_writer
    K03["K03 · 🧪 test-writer<br/>Tests of the pack proposal from the ticket size"]:::test_writer
    K04["K04 · 🧪 test-writer<br/>Tests of the selection of a ticket's pack and its errors"]:::test_writer
    K05["K05 · 🧪 test-writer<br/>Tests of the pack recorded in PLAN.md and named by the plan view"]:::test_writer
    K06["K06 · 🧪 test-writer<br/>Tests of planning a ticket and a group with a workflow pack"]:::test_writer
    K07["K07 · 🧪 test-writer<br/>Tests of the --workflow option of ticket plan"]:::test_writer
    K08["K08 · 🧪 test-writer<br/>Tests of the packs run on a small and a risky sample ticket"]:::test_writer
  end
  subgraph W2["Wave 2"]
    direction TB
    K09["K09 · 🐍 implementer<br/>Ship the quick and thorough packs and the size proposal catalogue"]:::implementer
    K10["K10 · 🐍 implementer<br/>Read the size of a ticket from the ticket graph"]:::implementer
    K11["K11 · 🐍 implementer<br/>Record the pack in PLAN.md and name it in the plan view"]:::implementer
  end
  subgraph W3["Wave 3"]
    direction TB
    K12["K12 · 🐍 implementer<br/>The ticket pack errors and the proposal from the size"]:::implementer
    K17["K17 · 📝 doc-writer<br/>README of conf: the quick and thorough packs and the size proposal"]:::doc_writer
  end
  subgraph W4["Wave 4"]
    direction TB
    K13["K13 · 🐍 implementer<br/>Select the pack of a ticket: named, proposed and confirmed, or kept"]:::implementer
  end
  subgraph W5["Wave 5"]
    direction TB
    K14["K14 · 🐍 implementer<br/>Plan a ticket and a group with the selected pack"]:::implementer
  end
  subgraph W6["Wave 6"]
    direction TB
    K15["K15 · 🐍 implementer<br/>The --workflow option of hscaffold ticket plan"]:::implementer
  end
  subgraph W7["Wave 7"]
    direction TB
    K16["K16 · 📝 doc-writer<br/>README of the ticket module: the workflow pack of a ticket"]:::doc_writer
    K18["K18 · 📝 doc-writer<br/>README of command: the --workflow option of ticket plan"]:::doc_writer
  end
  K01 --> K09
  K03 --> K09
  K02 --> K10
  K05 --> K11
  K03 --> K12
  K04 --> K12
  K09 --> K12
  K10 --> K12
  K09 --> K17
  K04 --> K13
  K08 --> K13
  K11 --> K13
  K12 --> K13
  K06 --> K14
  K13 --> K14
  K07 --> K15
  K14 --> K15
  K10 --> K16
  K11 --> K16
  K12 --> K16
  K13 --> K16
  K14 --> K16
  K15 --> K16
  K15 --> K18
  classDef doc_writer fill:#e5e7eb,stroke:#4b5563,color:#111827
  classDef implementer fill:#dbeafe,stroke:#1d4ed8,color:#0b1f4d
  classDef test_writer fill:#fff4d6,stroke:#b8860b,color:#3d2e00
```

## 🔧 Tasks

### <a id="k01"></a>K01: Tests of the shipped quick and thorough packs

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/shipped/test_quick.py`
- `tests/engine/orchestrator/pack/shipped/test_thorough.py`
- `tests/engine/orchestrator/pack/shipped/test_neutral.py`

**Done when:** `uv run pytest tests/engine/orchestrator/pack/shipped/test_quick.py tests/engine/orchestrator/pack/shipped/test_thorough.py tests/engine/orchestrator/pack/shipped/test_neutral.py --collect-only -q` collects the tests, they fail only with SEWorkflowPackMissing until the packs exist, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the two shipped packs `quick` and `thorough`, read from the `workflow-pack` section of src/hscaffold/conf/app.yaml with `WorkflowPackFile().read(name)`. The specifications are REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Model the tests on tests/engine/orchestrator/pack/default/test_flow.py and test_neutral.py, which you may read but not change. Reuse `tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder` by its full import path.

- test_quick.py, class `TestQuickPack`:
  - the pack reads, with name `quick`, version "1" and engine ">=0.1";
  - `pack.steps` equals the exact list of WorkflowStep of the interface;
  - run through `WorkflowPackRun(pack, {kind: recorder for kind in StepKind})` with `asyncio.run(run.execute())` (no async test, AGENT.md Tests), the recorder sees one implementing agent (agent-kind implementer, max-agents 1, tests-first true) and a run-gate after it (the project's checks);
  - a stop-for-person step comes after the planner and before the first work step (the plan's approval), and a stop-for-person step comes right before the one commit-and-publish step (the person's code review).
- test_thorough.py, class `TestThoroughPack`:
  - the exact step list of the interface;
  - every step name of `default` is in `thorough`, in the same relative order, except `review`, which becomes the five `review-<lens>` steps;
  - it adds the second planner step `plan-reading` before `plan-approval`;
  - done-check and the five review steps have rounds 3, where `default` has 2;
  - the five lenses of REQ-T06-17 (specifications, tests, security, performance, readability) are reviewer steps with no write tool.
- test_neutral.py, class `TestShippedNeutral`: for quick and thorough (parametrised), no word of the `vendor-words` section (providers, tools, models) and no model name of the `model-catalog` section is in the pack's YAML text (leave out the `name` key, as test_neutral.py of default does).

The tests fail now because the packs are not in app.yaml yet. Follow AGENT.md Tests: one Test class a file, names as sentences, no `__init__.py`, `pytest.mark.parametrize` for cases of the same behaviour.

Interface (the tests and the code meet on it): Data only, in src/hscaffold/conf/app.yaml (no Python module is created). It is read through the existing API of T5.15:
- hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile: __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); read(self, name: str) -> WorkflowPack; names(self) -> List[str]. Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded (all subclasses of SEWorkflowPackError).
- hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(AsyncRunnable): __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None); execute() runs every step, in order, through the performer of its kind.
- hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].
- hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.
- StepKind in hscaffold.model.engine.orchestrator.pack.enums; AgentKind, AgentTier, AgentTool in hscaffold.model.extension.adapter.ai.run.enums; ReasoningLevel in hscaffold.model.extension.catalog.enums.
- tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder(StepPerformer): `steps` holds (kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first) per step performed.

In app.yaml, the section `workflow-pack` keeps `default` unchanged and gains these two entries, after it:
  quick:
    name: quick
    version: "1"
    engine: ">=0.1"
    steps:
      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
      - {name: plan-approval, kind: stop-for-person}
      - {name: start-gate, kind: run-gate}
      - {name: implement, kind: run-agent, agent-kind: implementer, max-agents: 1, tests-first: true}
      - {name: integrate, kind: integrate-handoffs}
      - {name: done-check, kind: run-gate, rounds: 2}
      - {name: code-review, kind: stop-for-person}
      - {name: finish, kind: commit-and-publish}
  thorough:
    name: thorough
    version: "1"
    engine: ">=0.1"
    steps:
      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
      - {name: plan-reading, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
      - {name: plan-approval, kind: stop-for-person}
      - {name: start-gate, kind: run-gate}
      - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}
      - {name: integrate, kind: integrate-handoffs}
      - {name: done-check, kind: run-gate, rounds: 3}
      - {name: review-specifications, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-tests, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-security, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-performance, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-readability, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}
      - {name: code-review, kind: stop-for-person}
      - {name: finish, kind: commit-and-publish}
A new top-level section, right after `workflow-pack`, maps a ticket's `size` in docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json to the pack it proposes; any other size proposes none:
  workflow-proposal:
    S: quick
    L: thorough

### <a id="k02"></a>K02: Tests of the size of a roadmap ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K10](#k10) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/opening/roadmap/test_size.py`

**Done when:** `uv run pytest tests/module/ticket/opening/roadmap/test_size.py --collect-only -q` collects the tests, they fail only with AttributeError on `size` until it exists, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the new `Roadmap.size(ticket_id)`. It reads the `size` of a ticket's entry in the ticket graph `docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json`, the source the ticket's size is read from for UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md, step 2) and E-F5-01 (docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md).

In tests/module/ticket/opening/roadmap/test_size.py, write one class `TestRoadmapSize`. Build a project root in `tmp_path`, with a phase page and a ticket-graph.json. You may import tests/module/ticket/opening/roadmap/helpers.py by its full path, but do not change it.

Cases:
- a ticket of size "S" gives "S", and " L " gives "L";
- a ticket whose entry has no size, an empty size or a size that is not a string gives None;
- a ticket missing from the graph gives None;
- a missing graph, or a graph that is not JSON, raises SETicketRoadmapUnreadable;
- `find` of the same ticket keeps its prerequisites as before.

Use `pytest.mark.parametrize` for the cases of one behaviour. The tests fail now since `size` does not exist.

Interface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, the existing class, gains one public method under "Publicly Exposed Methods":
- def size(self, ticket_id: str) -> Optional[str]: the `size` of the ticket's entry in `tickets` of the ticket graph (root / PHASES_FOLDER / GRAPH_FILE, i.e. docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json), stripped. It is None when the graph has no entry for the ticket, or the entry's size is missing, is not a string or is empty once stripped. It logs at DEBUG.
- Raises SETicketRoadmapUnreadable (from hscaffold.module.ticket.exception) when the graph is missing or not JSON, as the existing _graph does.
- __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) is unchanged, and so are find, rows and ids.

### <a id="k03"></a>K03: Tests of the pack proposal from the ticket size

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K09](#k09), [K12](#k12) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/pack/proposal/test_proposal.py`

**Done when:** `uv run pytest tests/module/ticket/pack/proposal/test_proposal.py --collect-only -q` collects the tests, they fail only with ModuleNotFoundError until the package exists, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `WorkflowPackProposal`, which proposes a ticket's workflow pack from its size: `quick` for a small ticket, `thorough` for a risky one, none otherwise. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md, main flow step 2, and "Choosing a pack costs no AI call") and REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md, criterion 3).

In tests/module/ticket/pack/proposal/test_proposal.py, write one class `TestWorkflowPackProposal`. Build a root in `tmp_path` holding a phase page and a ticket-graph.json with tickets of sizes S, M, L, one with no size, and one missing from the graph. Look at tests/module/ticket/opening/roadmap/helpers.py for how a roadmap is built; import it by its full path, without changing it.

Cases:
- size S proposes "quick";
- size L proposes "thorough";
- size M, no size, and a ticket missing from the graph propose None;
- the mapping is the `workflow-proposal` section of the packaged conf/app.yaml (`AppConfigFile().section("workflow-proposal")` equals {"S": "quick", "L": "thorough"});
- a missing graph raises SETicketRoadmapUnreadable.

Use real files, no mocks. The tests fail now since the package does not exist.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).

hscaffold.module.ticket.pack.exception.ticket_pack_errors:
- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.
- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.
hscaffold.module.ticket.pack.exception (__init__.py): __all__ = ["SETicketPackError", "SETicketPackRefused"].
The constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.

hscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:
- SECTION: ClassVar[str] = "workflow-proposal", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).
- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.
- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.

Roadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.

hscaffold.module.ticket.pack.selection.selection.TicketPackSelection:
- ANSWER_FROM: ClassVar[str] = "--workflow".
- QUESTION: ClassVar[str], formatted with ticket and pack, such as "{ticket} is sized for {pack}. Plan it with {pack}?".
- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as "{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.".
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).
- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:
  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.
  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is "default" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).
  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.
  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.
  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.
  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.
  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.
- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT ("default") when it records none. Raises SETicketPackRefused as select does.

Console lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.
TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records "**Workflow:** `<name>` version &lt;version>", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.
WorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = "default"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.
The shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).

### <a id="k04"></a>K04: Tests of the selection of a ticket's pack and its errors

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K12](#k12), [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/pack/selection/selection/helpers.py`
- `tests/module/ticket/pack/selection/selection/test_named.py`
- `tests/module/ticket/pack/selection/selection/test_proposed.py`
- `tests/module/ticket/pack/selection/selection/test_unattended.py`
- `tests/module/ticket/pack/selection/selection/test_recorded.py`
- `tests/module/ticket/pack/exception/test_ticket_pack_errors.py`

**Done when:** `uv run pytest tests/module/ticket/pack/selection tests/module/ticket/pack/exception --collect-only -q` collects the tests, they fail only with ModuleNotFoundError until the package exists, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `TicketPackSelection` and of the `SETicketPack*` errors. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: main flow, alternatives 1 to 3, error flows 1 and 2, criteria 1 to 3), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md: no pack changes without the person's confirmation), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

selection.py needs several test classes, so they share the folder tests/module/ticket/pack/selection/selection/ (AGENT.md Tests). helpers.py holds the shared builders: a tmp root with a roadmap and a ticket-graph.json holding tickets of sizes S, M and L, and a folder of pack files for `WorkflowPackFile(folder=..., version=...)`. Find how existing tests drive a TerminalConsole with and without a terminal (for example the tests of ChoicePrompt under tests/core/terminal/prompt/, or of TicketAssignee) and reuse that way, with no mocks.

- test_named.py, `TestNamedPack`:
  - a named pack is used and nothing is asked, even for an S ticket;
  - a named pack that is missing, invalid, has an unknown step kind or an engine range excluding the version raises SETicketPackRefused whose cause names the pack.
- test_proposed.py, `TestProposedPack`:
  - with a terminal, an S ticket is asked with choices ["quick", "default"], quick being the default (recommended first);
  - Enter gives quick, and answering default gives default (not confirmed, so the pack is unchanged);
  - an L ticket is asked with thorough first;
  - an M ticket asks nothing and gives default;
  - with orchestrator.workflow = "thorough" (OrchestratorConfig(workflow="thorough")), an S ticket is asked ["quick", "thorough"];
  - a ticket whose proposal equals the pinned pack asks nothing.
- test_unattended.py, `TestUnattendedSelection`:
  - with no terminal, or with ask=False, an S ticket gets the current pack (default, or the pinned one) and one WARNING line naming quick;
  - a proposed pack that fails its check is not asked and gives a warning naming it.
- test_recorded.py, `TestRecordedPack`:
  - `recorded` of a TicketPlanFile written with pack quick gives quick;
  - one written without a pack gives default;
  - one recording a missing pack raises SETicketPackRefused.
- test_ticket_pack_errors.py, `TestTicketPackErrors`: SETicketPackRefused is an SETicketPackError and an SETicketError, keeps cause and action, and `hscaffold.module.ticket.pack.exception.__all__` is sorted and lists both.

The tests fail now since the package does not exist.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).

hscaffold.module.ticket.pack.exception.ticket_pack_errors:
- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.
- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.
hscaffold.module.ticket.pack.exception (__init__.py): __all__ = ["SETicketPackError", "SETicketPackRefused"].
The constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.

hscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:
- SECTION: ClassVar[str] = "workflow-proposal", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).
- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.
- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.

Roadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.

hscaffold.module.ticket.pack.selection.selection.TicketPackSelection:
- ANSWER_FROM: ClassVar[str] = "--workflow".
- QUESTION: ClassVar[str], formatted with ticket and pack, such as "{ticket} is sized for {pack}. Plan it with {pack}?".
- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as "{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.".
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).
- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:
  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.
  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is "default" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).
  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.
  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.
  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.
  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.
  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.
- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT ("default") when it records none. Raises SETicketPackRefused as select does.

Console lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.
TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records "**Workflow:** `<name>` version &lt;version>", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.
WorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = "default"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.
The shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).

### <a id="k05"></a>K05: Tests of the pack recorded in PLAN.md and named by the plan view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K11](#k11) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/document/workflow/test_record.py`
- `tests/module/ticket/plan/document/workflow/test_show.py`

**Done when:** `uv run pytest tests/module/ticket/plan/document/workflow --collect-only -q` collects the tests, they fail only on the missing `pack` argument and `workflow` method, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of the pack's name and version written in PLAN.md and named by the plan view. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: postcondition, files written, terminal screens), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

tests/module/ticket/plan/document/ already holds five Python files, so the new tests go in the sub-folder workflow/ (AGENT.md File shape). Read tests/module/ticket/plan/document/test_file.py and test_screen.py, and tests/module/ticket/plan/helpers.py, for how a plan and a console are built. Reuse them by import, without changing them.

- test_record.py, `TestPlanWorkflowRecord`:
  - write without a pack gives exactly the text written today (compare with a second write without the argument) and `workflow()` is None;
  - write with `WorkflowPackFile().read("quick")`, or a pack read from a tmp folder of pack files, writes the line "**Workflow:** `quick` version 1" after the H1 title and before the view marker;
  - `workflow()` gives ("quick", "1");
  - with the line present, approve(), write_push(...), current() and tasks() keep their behaviour, and the line survives approve and write_push;
  - a missing file gives None.
- test_show.py, `TestPlanWorkflowView`:
  - show of a plan written with a pack prints "Workflow: quick 1" right after the "Plan: ...   Push: ..." line;
  - show of a plan written without one prints no Workflow line, the output of today.

Use a pack you can build without the shipped data, from a tmp folder with WorkflowPackFile(folder=tmp, version="0.1"), so that the tests do not depend on app.yaml. The tests fail now since the argument and the method do not exist.

Interface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile (existing class):
- WORKFLOW_PREFIX: ClassVar[str] = "**Workflow:**", listed under Attributes.
- def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None. With pack None, the text written is byte for byte today's. With a pack, one more line "**Workflow:** `<name>` version &lt;version>" (for example "**Workflow:** `quick` version 1") and a blank line are written right after the H1 title line and its blank line, before the VIEW_START marker. Everything else is unchanged. WorkflowPack comes from hscaffold.model.engine.orchestrator.pack.pack, PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task.
- def workflow(self) -> Optional[Tuple[str, str]]: the (name, version) of the first line starting with WORKFLOW_PREFIX outside the view markers; None when the file does not exist or holds no such line. Raises SETicketPlanUnreadable when the file exists but cannot be read.
- show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None keeps its signature. When workflow() is not None, it prints one more text line, "Workflow: &lt;name> &lt;version>", right after the "Plan: &lt;status>   Push: &lt;push>" line. With no workflow line, the output is exactly today's.
- approve, void, write_push, current, digest, tasks and waves keep their behaviour with the workflow line present: it is outside the view, the fingerprint and the json block.

### <a id="k06"></a>K06: Tests of planning a ticket and a group with a workflow pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K14](#k14) |

**Files** (only this task may change them in its wave):

- `tests/module/ticket/plan/planning/test_workflow.py`
- `tests/module/ticket/group/planning/test_workflow.py`

**Done when:** `uv run pytest tests/module/ticket/plan/planning/test_workflow.py tests/module/ticket/group/planning/test_workflow.py --collect-only -q` collects the tests, they fail only on the missing `workflow` arguments, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `TicketPlanning.plan` and `TicketGroupPlanning.plan` with the workflow pack. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), FL-F5-01 (docs/specs/02-functional/f05-tickets/flows/fl-f5-01-plan-a-ticket.md: the ticket is planned with the pack the person chose, `default` otherwise), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

Reuse the stand-in planner, root and console of tests/module/ticket/plan/planning/helpers.py and tests/module/ticket/group/planning/helpers.py by import. Do not change them or any existing test: they must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md). Give your tickets a size by writing the ticket graph of your own tmp root.

- tests/module/ticket/plan/planning/test_workflow.py, `TestPlanningWorkflow`:
  - `--workflow quick` (plan(id, "quick")) writes a PLAN.md whose workflow() is ("quick", "1") and asks nothing;
  - no pack named on an M ticket writes a PLAN.md with no workflow line, the plan of today;
  - an S ticket with a terminal that answers Enter records quick, and one that answers default records no line;
  - with no terminal, an S ticket is planned with default and a warning naming quick is printed;
  - a named pack that does not exist raises SETicketPackRefused: no PLAN.md, no PROGRESS.md and no planner call (the stand-in planner records no call);
  - an existing plan awaiting approval is shown, not replaced, even with another --workflow, and a warning says it keeps its pack.
- tests/module/ticket/group/planning/test_workflow.py, `TestGroupPlanningWorkflow`:
  - one ref with workflow "quick" records quick;
  - several refs with workflow "thorough" record thorough in each plan;
  - several refs, no workflow and S tickets, ask nothing, plan with default, and print a warning per ticket.

The tests fail now since the `workflow` arguments do not exist.

Interface (the tests and the code meet on it): hscaffold.module.ticket.plan.planning.TicketPlanning (existing class):
- async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode
  - The order is today's up to and including the plan already there. An approved plan raises SETicketPlanApproved. A plan awaiting approval is shown and SUCCESS is returned with its pack unchanged; when `workflow` names another pack than the one TicketPlanFile.workflow() records ("default" when none), one WARNING console line says the plan keeps its pack, and the plan is not replaced.
  - Then, before PlannerFacts.write and the planner: pack = TicketPackSelection(self.root, self.console).select(identifier, config.orchestrator, workflow, ask).
  - plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None), so a `default` plan is today's text.
  - Also raises SETicketPackRefused (hscaffold.module.ticket.pack.exception), and then no facts file, no planner call, no PLAN.md and no PROGRESS.md are made.
hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning (existing class):
- async def plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode
  - One ticket: TicketPlanning(...).plan(ticket_id, workflow), which asks as above.
  - Several tickets: each is planned with TicketPlanning(...).plan(ticket_id, workflow, ask=False). No question is asked while tickets plan at once, and an unconfirmed proposal is a warning line. An SETicketPackRefused of one ticket is handled as the private _write handles the other errors of a ticket's plan today.
Used: hscaffold.module.ticket.pack.selection.selection.TicketPackSelection.select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack; WorkflowPackChoice.DEFAULT = "default" (hscaffold.engine.orchestrator.pack.choice.choice); TicketPlanFile.write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None and TicketPlanFile.workflow(self) -> Optional[Tuple[str, str]] (hscaffold.module.ticket.plan.document.document); the sizes S -> quick and L -> thorough of the workflow-proposal section of conf/app.yaml, read from the ticket's size in ticket-graph.json.

### <a id="k07"></a>K07: Tests of the --workflow option of ticket plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K15](#k15) |

**Files** (only this task may change them in its wave):

- `tests/command/ticket/test_workflow.py`

**Done when:** `uv run pytest tests/command/ticket/test_workflow.py --collect-only -q` collects the tests, they fail only on the missing option, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the tests of `hscaffold ticket plan <ID> --workflow <pack>`. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: trigger, alternative 1, error flow 1, "Commands and configuration") and BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).

Read tests/command/ticket/test_ticket.py, helpers.py and conftest.py for how the command runs against a tmp project with a stand-in planner, and reuse them without changing them.

In tests/command/ticket/test_workflow.py, write one class `TestTicketPlanWorkflow`:
- `ticket plan T1.01 --workflow quick` exits 0 and writes a PLAN.md with the line "**Workflow:** `quick` version 1";
- `--workflow nosuchpack` exits non-zero, prints a message naming nosuchpack, and writes no PLAN.md;
- `ticket plan --help` lists --workflow;
- `ticket plan T1.01` with no option on a ticket with no size behaves as today (PLAN.md with no Workflow line).

The tests fail now since the option does not exist.

Interface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand (existing class):
- WORKFLOW_HELP: ClassVar[str] = "Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given.", listed under Attributes.
- def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option("--workflow", help=TicketCommand.WORKFLOW_HELP)] = None) -> None: calls asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs, workflow)), then self._leave(ctx, code). It holds no logic.
- `hscaffold ticket plan <ID> --workflow <pack>`. An SETicketPackRefused ends the command as any SEError of the planning does today: its cause, naming the pack, and its action are printed, with a non-zero exit code.
hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning.plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode.

### <a id="k08"></a>K08: Tests of the packs run on a small and a risky sample ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🧪 test-writer | 1 | none | [K13](#k13) |

**Files** (only this task may change them in its wave):

- `tests/engine/orchestrator/pack/shipped/test_sample.py`

**Done when:** `uv run pytest tests/engine/orchestrator/pack/shipped/test_sample.py --collect-only -q` collects the tests, they fail only with ModuleNotFoundError or SEWorkflowPackMissing until the code and the packs exist, and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Write the end-to-end test the roadmap row asks for: each pack run through a stand-in runner on a small and on a risky sample ticket. The proposed pack is quick, or thorough, and it runs only once the person confirms it; with no choice the ticket runs default. The specifications are REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md, Tests and criteria 1 to 4), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md: the approved plan runs with the workflow pack read) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

In tests/engine/orchestrator/pack/shipped/test_sample.py, write one class `TestSampleTickets`. Build a tmp root with a phase page and a ticket-graph.json holding a small ticket (size S) and a risky one (size L); see tests/module/ticket/opening/roadmap/helpers.py, and import it by its full path. For each, select the pack with TicketPackSelection and a console that answers through a terminal, as existing prompt tests do, with no mocks. Write a TicketPlanFile in the ticket's tmp folder with one sample PlanTask, passing the pack when it is not default. Read it back with `recorded(plan)`, then run it through `WorkflowPackRun(pack, {kind: recorder for kind in StepKind})` with `asyncio.run(run.execute())` and `tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder`.

Use `pytest.mark.parametrize` for:
- the small ticket confirmed: the recorder's step names are quick's;
- the risky ticket confirmed: thorough's;
- the small ticket answered default: default's (no change without confirmation);
- no terminal: default's, with a warning naming the proposal.

Whatever the pack, the steps recorded include the stop-for-person `plan-approval` and `code-review` steps and end with commit-and-publish. The tests fail now since the package and the packs do not exist.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).

hscaffold.module.ticket.pack.exception.ticket_pack_errors:
- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.
- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.
hscaffold.module.ticket.pack.exception (__init__.py): __all__ = ["SETicketPackError", "SETicketPackRefused"].
The constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.

hscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:
- SECTION: ClassVar[str] = "workflow-proposal", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).
- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.
- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.

Roadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.

hscaffold.module.ticket.pack.selection.selection.TicketPackSelection:
- ANSWER_FROM: ClassVar[str] = "--workflow".
- QUESTION: ClassVar[str], formatted with ticket and pack, such as "{ticket} is sized for {pack}. Plan it with {pack}?".
- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as "{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.".
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).
- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:
  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.
  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is "default" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).
  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.
  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.
  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.
  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.
  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.
- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT ("default") when it records none. Raises SETicketPackRefused as select does.

Console lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.
TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records "**Workflow:** `<name>` version &lt;version>", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.
WorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = "default"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.
The shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).

### <a id="k09"></a>K09: Ship the quick and thorough packs and the size proposal catalogue

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K01](#k01), [K03](#k03) | [K12](#k12), [K17](#k17) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/app.yaml`

**Done when:** `uv run pytest tests/engine/orchestrator/pack -n 2` and `uv run pytest tests/module/ticket/pack/proposal -n 2` pass (the proposal tests once the package exists), and `uv run pytest tests/convention -n 2` passes.

**Brief:**

Add the data of the two packs and of the proposal, exactly as the interface gives it, to src/hscaffold/conf/app.yaml. The specifications are REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md: tiers, not models), REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md: the five lenses), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Add `quick` and `thorough` to the `workflow-pack` section, after `default`, which stays byte for byte unchanged. Use the flow-mapping style of `default`.
- Add the section `workflow-proposal` right after it, with a one-line comment like the section's: the pack a ticket's size in the ticket graph proposes (UC-F5-12, Proposed thresholds), any other size proposing none.
- Keys are kebab-case (D38), and no value names a provider, tool or model.
- Change nothing else in the file.

Interface (the tests and the code meet on it): Data only, in src/hscaffold/conf/app.yaml (no Python module is created). It is read through the existing API of T5.15:
- hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile: __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); read(self, name: str) -> WorkflowPack; names(self) -> List[str]. Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded (all subclasses of SEWorkflowPackError).
- hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(AsyncRunnable): __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None); execute() runs every step, in order, through the performer of its kind.
- hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].
- hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.
- StepKind in hscaffold.model.engine.orchestrator.pack.enums; AgentKind, AgentTier, AgentTool in hscaffold.model.extension.adapter.ai.run.enums; ReasoningLevel in hscaffold.model.extension.catalog.enums.
- tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder(StepPerformer): `steps` holds (kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first) per step performed.

In app.yaml, the section `workflow-pack` keeps `default` unchanged and gains these two entries, after it:
  quick:
    name: quick
    version: "1"
    engine: ">=0.1"
    steps:
      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
      - {name: plan-approval, kind: stop-for-person}
      - {name: start-gate, kind: run-gate}
      - {name: implement, kind: run-agent, agent-kind: implementer, max-agents: 1, tests-first: true}
      - {name: integrate, kind: integrate-handoffs}
      - {name: done-check, kind: run-gate, rounds: 2}
      - {name: code-review, kind: stop-for-person}
      - {name: finish, kind: commit-and-publish}
  thorough:
    name: thorough
    version: "1"
    engine: ">=0.1"
    steps:
      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
      - {name: plan-reading, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}
      - {name: plan-approval, kind: stop-for-person}
      - {name: start-gate, kind: run-gate}
      - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}
      - {name: integrate, kind: integrate-handoffs}
      - {name: done-check, kind: run-gate, rounds: 3}
      - {name: review-specifications, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-tests, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-security, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-performance, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: review-readability, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}
      - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}
      - {name: code-review, kind: stop-for-person}
      - {name: finish, kind: commit-and-publish}
A new top-level section, right after `workflow-pack`, maps a ticket's `size` in docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json to the pack it proposes; any other size proposes none:
  workflow-proposal:
    S: quick
    L: thorough

### <a id="k10"></a>K10: Read the size of a ticket from the ticket graph

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K02](#k02) | [K12](#k12), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/opening/roadmap/roadmap.py`

**Done when:** `uv run pytest tests/module/ticket/opening/roadmap -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and `uv run mypy src/hscaffold/module/ticket/opening/roadmap/roadmap.py` report nothing.

**Brief:**

Add `Roadmap.size(ticket_id)` to src/hscaffold/module/ticket/opening/roadmap/roadmap.py. It reads the ticket's `size` from the ticket graph, the source of a ticket's size for the pack proposal of UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md, main flow step 2) and E-F5-01 (docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md).

- Read the graph as `_graph` does: through `self.text_file`, with the same SETicketRoadmapUnreadable and its ERROR log. Factor a private helper that loads the JSON once, used by `_graph` and `size`, if that keeps `_graph`'s behaviour unchanged.
- Put `size` under "Publicly Exposed Methods", sync, with a Google docstring (Args, Returns, Raises) and DEBUG logs (lazy arguments).
- Follow AGENT.md: Optional from typing, no `|`, British English.
- Do not change find, rows or ids: tests/module/ticket/opening/roadmap/test_roadmap.py and test_rows.py must pass unchanged.

Interface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, the existing class, gains one public method under "Publicly Exposed Methods":
- def size(self, ticket_id: str) -> Optional[str]: the `size` of the ticket's entry in `tickets` of the ticket graph (root / PHASES_FOLDER / GRAPH_FILE, i.e. docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json), stripped. It is None when the graph has no entry for the ticket, or the entry's size is missing, is not a string or is empty once stripped. It logs at DEBUG.
- Raises SETicketRoadmapUnreadable (from hscaffold.module.ticket.exception) when the graph is missing or not JSON, as the existing _graph does.
- __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) is unchanged, and so are find, rows and ids.

### <a id="k11"></a>K11: Record the pack in PLAN.md and name it in the plan view

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 2 | [K05](#k05) | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/document/document.py`

**Done when:** `uv run pytest tests/module/ticket/plan -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/ticket/plan/document/document.py report nothing.

**Brief:**

Extend `TicketPlanFile` in src/hscaffold/module/ticket/plan/document/document.py so that a plan records its workflow pack's name and version and the plan view names it. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: postcondition, files written), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- `write` gains `pack: Optional[WorkflowPack] = None`. With None, the text is exactly today's.
- Add WORKFLOW_PREFIX, listed under Attributes, and `workflow()` under "Publicly Exposed Methods", sync.
- `show` prints "Workflow: &lt;name> &lt;version>" after the status line only when the plan records a pack.
- The line sits outside the view markers, so the fingerprint, `current()` and the json block are untouched. `approve`, `void` and `write_push` keep it, since they change only the first lines.
- Google docstrings with Args, Returns and Raises; lazy DEBUG and INFO logs; no `|` union.
- Every existing test in tests/module/ticket/plan/ must pass unchanged.

Interface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile (existing class):
- WORKFLOW_PREFIX: ClassVar[str] = "**Workflow:**", listed under Attributes.
- def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None. With pack None, the text written is byte for byte today's. With a pack, one more line "**Workflow:** `<name>` version &lt;version>" (for example "**Workflow:** `quick` version 1") and a blank line are written right after the H1 title line and its blank line, before the VIEW_START marker. Everything else is unchanged. WorkflowPack comes from hscaffold.model.engine.orchestrator.pack.pack, PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task.
- def workflow(self) -> Optional[Tuple[str, str]]: the (name, version) of the first line starting with WORKFLOW_PREFIX outside the view markers; None when the file does not exist or holds no such line. Raises SETicketPlanUnreadable when the file exists but cannot be read.
- show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None keeps its signature. When workflow() is not None, it prints one more text line, "Workflow: &lt;name> &lt;version>", right after the "Plan: &lt;status>   Push: &lt;push>" line. With no workflow line, the output is exactly today's.
- approve, void, write_push, current, digest, tasks and waves keep their behaviour with the workflow line present: it is outside the view, the fingerprint and the json block.

### <a id="k12"></a>K12: The ticket pack errors and the proposal from the size

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 3 | [K03](#k03), [K04](#k04), [K09](#k09), [K10](#k10) | [K13](#k13), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/pack/__init__.py`
- `src/hscaffold/module/ticket/pack/exception/__init__.py`
- `src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py`
- `src/hscaffold/module/ticket/pack/proposal/__init__.py`
- `src/hscaffold/module/ticket/pack/proposal/proposal.py`

**Done when:** `uv run pytest tests/module/ticket/pack/proposal tests/module/ticket/pack/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/ticket/pack` and `uv run mypy src/hscaffold/module/ticket/pack` report nothing.

**Brief:**

Create the package src/hscaffold/module/ticket/pack/ with its error family and `WorkflowPackProposal`. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: main flow step 2, error flows, "Choosing a pack costs no AI call") and REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md, criterion 3). The layout follows docs/specs/03-technical/repository-layout.md: module layer, a feature folder below `module/ticket/`, entity sub-folders.

- ticket_pack_errors.py holds `SETicketPackError(SETicketError)` first, then `SETicketPackRefused`, each with a "Raised when ..." docstring.
- exception/__init__.py re-exports both in a sorted `__all__`. The empty package `__init__.py` files hold nothing but what the convention tests allow.
- proposal.py: `WorkflowPackProposal` reads the size with `Roadmap.size` and the mapping with `AppConfigFile().section`/`find` of SECTION. A section that is not a mapping of strings gets a WARNING and proposes nothing.
- Loggers per AGENT.md: the logger is the last argument and stored by the class itself; never pass one when creating a class.
- Google docstrings on every class and method, lazy logs, `Optional`/`Dict` from typing, `from __future__ import annotations` first, import group comments.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).

hscaffold.module.ticket.pack.exception.ticket_pack_errors:
- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.
- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.
hscaffold.module.ticket.pack.exception (__init__.py): __all__ = ["SETicketPackError", "SETicketPackRefused"].
The constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.

hscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:
- SECTION: ClassVar[str] = "workflow-proposal", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).
- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.
- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.

Roadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.

hscaffold.module.ticket.pack.selection.selection.TicketPackSelection:
- ANSWER_FROM: ClassVar[str] = "--workflow".
- QUESTION: ClassVar[str], formatted with ticket and pack, such as "{ticket} is sized for {pack}. Plan it with {pack}?".
- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as "{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.".
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).
- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:
  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.
  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is "default" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).
  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.
  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.
  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.
  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.
  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.
- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT ("default") when it records none. Raises SETicketPackRefused as select does.

Console lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.
TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records "**Workflow:** `<name>` version &lt;version>", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.
WorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = "default"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.
The shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).

### <a id="k17"></a>K17: README of conf: the quick and thorough packs and the size proposal

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 3 | [K09](#k09) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/conf/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.

**Brief:**

Update src/hscaffold/conf/README.md for the two packs added to the `workflow-pack` section of app.yaml and the new `workflow-proposal` section. Describe:
- `quick`: one implementing agent, the tests first, the checks, the person's plan approval and code review;
- `thorough`: `default` plus a second planner's reading, five review lenses and a third round;
- the size-to-pack catalogue (S: quick, L: thorough, any other size proposing none);
- that no pack names a provider, tool or model and none removes a control of the person.

This file is held by the open ticket T6.16. TKT-29 and check_plan.py ask that the README of a folder the plan changes be owned, so this ticket waits for T6.16 on this file (TKT-16). Change only the parts about the workflow packs, and keep T6.16's text intact.

Follow the `readme` skill (.claude/skills/readme/), and do not draw or change any `.graphify/` folder. Link REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) by relative links. Write in plain British English, with no em dash.

### <a id="k13"></a>K13: Select the pack of a ticket: named, proposed and confirmed, or kept

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 4 | [K04](#k04), [K08](#k08), [K11](#k11), [K12](#k12) | [K14](#k14), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/pack/selection/__init__.py`
- `src/hscaffold/module/ticket/pack/selection/selection.py`

**Done when:** `uv run pytest tests/module/ticket/pack -n 2` and `uv run pytest tests/engine/orchestrator/pack/shipped -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/ticket/pack` and `uv run mypy src/hscaffold/module/ticket/pack` report nothing.

**Brief:**

Write `TicketPackSelection` in src/hscaffold/module/ticket/pack/selection/selection.py, following the steps of the interface. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: main flow, alternatives 1 to 3, error flows 1 and 2), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md: a ticket never changes pack without the person's confirmation), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md: the run reads the plan's pack) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: with no terminal, today's behaviour and a warning).

- Build on the T5.15 API without changing it: WorkflowPackFile.read, WorkflowPackChoice.name_for and WorkflowPackChoice.DEFAULT. Use the existing ChoicePrompt; catch only SEWorkflowPackError and SETerminalNonInteractiveError.
- Messages per AGENT.md Messages: one sentence per line, the first ending with `# noqa: E501`.
- Log at ERROR just before each raise, at WARNING for a proposal left unconfirmed, and at INFO for the pack chosen. Never log a ticket's text.
- Private helpers go under "Internal Helpers Methods", sync before async.
- Google docstrings throughout.

Interface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).

hscaffold.module.ticket.pack.exception.ticket_pack_errors:
- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.
- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.
hscaffold.module.ticket.pack.exception (__init__.py): __all__ = ["SETicketPackError", "SETicketPackRefused"].
The constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.

hscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:
- SECTION: ClassVar[str] = "workflow-proposal", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).
- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.
- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.

Roadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.

hscaffold.module.ticket.pack.selection.selection.TicketPackSelection:
- ANSWER_FROM: ClassVar[str] = "--workflow".
- QUESTION: ClassVar[str], formatted with ticket and pack, such as "{ticket} is sized for {pack}. Plan it with {pack}?".
- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as "{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.".
- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).
- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:
  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.
  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is "default" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).
  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.
  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.
  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.
  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.
  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.
- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT ("default") when it records none. Raises SETicketPackRefused as select does.

Console lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.
TicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records "**Workflow:** `<name>` version &lt;version>", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.
WorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = "default"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.
The shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).

### <a id="k14"></a>K14: Plan a ticket and a group with the selected pack

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 5 | [K06](#k06), [K13](#k13) | [K15](#k15), [K16](#k16) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/plan/planning.py`
- `src/hscaffold/module/ticket/group/planning/planning.py`
- `src/hscaffold/module/ticket/plan/question/review/review.py`
- `tests/module/ticket/plan/question/review/test_workflow.py`

**Done when:** `uv run pytest tests/module/ticket/plan -n 2`, `uv run pytest tests/module/ticket/group -n 2` and `uv run pytest tests/module/ticket/pack -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the two files report nothing.

**Brief:**

Wire the pack selection into `TicketPlanning.plan` (src/hscaffold/module/ticket/plan/planning.py) and `TicketGroupPlanning.plan` (src/hscaffold/module/ticket/group/planning/planning.py), as the interface says. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), FL-F5-01 (docs/specs/02-functional/f05-tickets/flows/fl-f5-01-plan-a-ticket.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).

- Select the pack after the check and the existing-plan branch, and before PlannerFacts.write and the planner, so that a refused pack writes nothing and costs no AI call.
- Pass the pack to TicketPlanFile.write only when its name is not WorkflowPackChoice.DEFAULT.
- Do not change the planner's prompt or its values.
- Add the new Raises entry and document `workflow` and `ask` in the docstrings, updating the `Notes:` of the order of TicketPlanning.
- In the group, plan several tickets with ask=False, and leave a refused pack to the existing per-ticket error handling.
- Every existing test in tests/module/ticket/plan/ and tests/module/ticket/group/ must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md).

Interface (the tests and the code meet on it): hscaffold.module.ticket.plan.planning.TicketPlanning (existing class):
- async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode
  - The order is today's up to and including the plan already there. An approved plan raises SETicketPlanApproved. A plan awaiting approval is shown and SUCCESS is returned with its pack unchanged; when `workflow` names another pack than the one TicketPlanFile.workflow() records ("default" when none), one WARNING console line says the plan keeps its pack, and the plan is not replaced.
  - Then, before PlannerFacts.write and the planner: pack = TicketPackSelection(self.root, self.console).select(identifier, config.orchestrator, workflow, ask).
  - plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None), so a `default` plan is today's text.
  - Also raises SETicketPackRefused (hscaffold.module.ticket.pack.exception), and then no facts file, no planner call, no PLAN.md and no PROGRESS.md are made.
hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning (existing class):
- async def plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode
  - One ticket: TicketPlanning(...).plan(ticket_id, workflow), which asks as above.
  - Several tickets: each is planned with TicketPlanning(...).plan(ticket_id, workflow, ask=False). No question is asked while tickets plan at once, and an unconfirmed proposal is a warning line. An SETicketPackRefused of one ticket is handled as the private _write handles the other errors of a ticket's plan today.
Used: hscaffold.module.ticket.pack.selection.selection.TicketPackSelection.select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack; WorkflowPackChoice.DEFAULT = "default" (hscaffold.engine.orchestrator.pack.choice.choice); TicketPlanFile.write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None and TicketPlanFile.workflow(self) -> Optional[Tuple[str, str]] (hscaffold.module.ticket.plan.document.document); the sizes S -> quick and L -> thorough of the workflow-proposal section of conf/app.yaml, read from the ticket's size in ticket-graph.json.

### <a id="k15"></a>K15: The --workflow option of hscaffold ticket plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 🐍 implementer | 6 | [K07](#k07), [K14](#k14) | [K16](#k16), [K18](#k18) |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/ticket/ticket.py`

**Done when:** `uv run pytest tests/command/ticket -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/command/ticket/ticket.py` and `uv run mypy src/hscaffold/command/ticket/ticket.py` report nothing.

**Brief:**

Add the `--workflow` option to `TicketCommand.plan_ticket` in src/hscaffold/command/ticket/ticket.py, as the interface says. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: trigger and "Commands and configuration", `hscaffold ticket plan <ID> [--workflow <pack>]`) and BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).

- The command holds no logic (no branch, loop, try, with or comprehension), per the Harness-Scaffold section of AGENT.md: it only passes `workflow` to TicketGroupPlanning.plan.
- Add WORKFLOW_HELP to the ClassVars and to the class docstring's Attributes, and `workflow` to the method's Args.
- Leave the other commands and their registration unchanged, apart from what typer needs for the new option.
- The tests in tests/command/ticket/ must pass unchanged.

Interface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand (existing class):
- WORKFLOW_HELP: ClassVar[str] = "Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given.", listed under Attributes.
- def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar="REFS", help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option("--workflow", help=TicketCommand.WORKFLOW_HELP)] = None) -> None: calls asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs, workflow)), then self._leave(ctx, code). It holds no logic.
- `hscaffold ticket plan <ID> --workflow <pack>`. An SETicketPackRefused ends the command as any SEError of the planning does today: its cause, naming the pack, and its action are printed, with a non-zero exit code.
hscaffold.module.ticket.group.planning.planning.TicketGroupPlanning.plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode.

### <a id="k16"></a>K16: README of the ticket module: the workflow pack of a ticket

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K10](#k10), [K11](#k11), [K12](#k12), [K13](#k13), [K14](#k14), [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/module/ticket/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.

**Brief:**

Update src/hscaffold/module/ticket/README.md for the new `pack/` package and the changes to the roadmap reader, the plan file and the planning. Cover:
- WorkflowPackProposal: the size from ticket-graph.json mapped by the `workflow-proposal` catalogue;
- TicketPackSelection: a named pack, a proposal asked with the recommended option first, the warning with no terminal, the refusals, and the pack recorded by a plan;
- the `**Workflow:**` line of PLAN.md and the line of the plan view;
- `--workflow` on `hscaffold ticket plan`;
- `default` staying today's plan.

Follow the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, and the Mermaid diagram, updated with the flowchart of UC-F5-12. Do not draw or change any `.graphify/` folder (TKT-29). Link UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) by relative links from the README. Write in plain British English, with no em dash.

### <a id="k18"></a>K18: README of command: the --workflow option of ticket plan

| Agent | Wave | Depends on | Unblocks |
| --- | --- | --- | --- |
| 📝 doc-writer | 7 | [K15](#k15) | none |

**Files** (only this task may change them in its wave):

- `src/hscaffold/command/README.md`

**Done when:** `python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.

**Brief:**

Update src/hscaffold/command/README.md for the new `--workflow <pack>` option of `hscaffold ticket plan <ID>` (src/hscaffold/command/ticket/ticket.py, K15). Describe:
- the option names the workflow pack the ticket is planned with, such as `quick` or `thorough`;
- without it, the pack is proposed from the ticket's size and asked for in a terminal, the recommended option first, and a ticket keeps `default` (or the pack `orchestrator.workflow` pins) unless the person confirms;
- a named pack that is missing or fails its check ends the command with a message naming the pack and a non-zero exit code, and nothing is planned;
- the command class holds no logic and only passes the option to TicketGroupPlanning.plan.

This file is held by T8.07 (committed on feature/tickets, not merged). TKT-29 and check_plan.py ask that the README of a folder the plan changes be owned, so this ticket waits for T8.07 on this file (TKT-16). Change only the parts about `ticket plan`, and keep T8.07's text intact.

Follow the `readme` skill (.claude/skills/readme/), and do not draw or change any `.graphify/` folder (TKT-29). Link UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md) by relative links. Write in plain British English, with no em dash.

<!-- /plan:graph -->

## 🕸️ Task graph

<details>
<summary>🤖 Task graph as read by <code>/ticket-run</code> (json)</summary>

```json
[
  {
    "id": "K01",
    "title": "Tests of the shipped quick and thorough packs",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/shipped/test_quick.py",
      "tests/engine/orchestrator/pack/shipped/test_thorough.py",
      "tests/engine/orchestrator/pack/shipped/test_neutral.py"
    ],
    "brief": "Write the tests of the two shipped packs `quick` and `thorough`, read from the `workflow-pack` section of src/hscaffold/conf/app.yaml with `WorkflowPackFile().read(name)`. The specifications are REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nModel the tests on tests/engine/orchestrator/pack/default/test_flow.py and test_neutral.py, which you may read but not change. Reuse `tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder` by its full import path.\n\n- test_quick.py, class `TestQuickPack`:\n  - the pack reads, with name `quick`, version \"1\" and engine \">=0.1\";\n  - `pack.steps` equals the exact list of WorkflowStep of the interface;\n  - run through `WorkflowPackRun(pack, {kind: recorder for kind in StepKind})` with `asyncio.run(run.execute())` (no async test, AGENT.md Tests), the recorder sees one implementing agent (agent-kind implementer, max-agents 1, tests-first true) and a run-gate after it (the project's checks);\n  - a stop-for-person step comes after the planner and before the first work step (the plan's approval), and a stop-for-person step comes right before the one commit-and-publish step (the person's code review).\n- test_thorough.py, class `TestThoroughPack`:\n  - the exact step list of the interface;\n  - every step name of `default` is in `thorough`, in the same relative order, except `review`, which becomes the five `review-<lens>` steps;\n  - it adds the second planner step `plan-reading` before `plan-approval`;\n  - done-check and the five review steps have rounds 3, where `default` has 2;\n  - the five lenses of REQ-T06-17 (specifications, tests, security, performance, readability) are reviewer steps with no write tool.\n- test_neutral.py, class `TestShippedNeutral`: for quick and thorough (parametrised), no word of the `vendor-words` section (providers, tools, models) and no model name of the `model-catalog` section is in the pack's YAML text (leave out the `name` key, as test_neutral.py of default does).\n\nThe tests fail now because the packs are not in app.yaml yet. Follow AGENT.md Tests: one Test class a file, names as sentences, no `__init__.py`, `pytest.mark.parametrize` for cases of the same behaviour.\n\nInterface (the tests and the code meet on it): Data only, in src/hscaffold/conf/app.yaml (no Python module is created). It is read through the existing API of T5.15:\n- hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile: __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); read(self, name: str) -> WorkflowPack; names(self) -> List[str]. Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded (all subclasses of SEWorkflowPackError).\n- hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(AsyncRunnable): __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None); execute() runs every step, in order, through the performer of its kind.\n- hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n- hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n- StepKind in hscaffold.model.engine.orchestrator.pack.enums; AgentKind, AgentTier, AgentTool in hscaffold.model.extension.adapter.ai.run.enums; ReasoningLevel in hscaffold.model.extension.catalog.enums.\n- tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder(StepPerformer): `steps` holds (kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first) per step performed.\n\nIn app.yaml, the section `workflow-pack` keeps `default` unchanged and gains these two entries, after it:\n  quick:\n    name: quick\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: implement, kind: run-agent, agent-kind: implementer, max-agents: 1, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 2}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\n  thorough:\n    name: thorough\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-reading, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 3}\n      - {name: review-specifications, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-tests, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-security, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-performance, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-readability, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\nA new top-level section, right after `workflow-pack`, maps a ticket's `size` in docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json to the pack it proposes; any other size proposes none:\n  workflow-proposal:\n    S: quick\n    L: thorough",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack/shipped/test_quick.py tests/engine/orchestrator/pack/shipped/test_thorough.py tests/engine/orchestrator/pack/shipped/test_neutral.py --collect-only -q` collects the tests, they fail only with SEWorkflowPackMissing until the packs exist, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Data only, in src/hscaffold/conf/app.yaml (no Python module is created). It is read through the existing API of T5.15:\n- hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile: __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); read(self, name: str) -> WorkflowPack; names(self) -> List[str]. Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded (all subclasses of SEWorkflowPackError).\n- hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(AsyncRunnable): __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None); execute() runs every step, in order, through the performer of its kind.\n- hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n- hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n- StepKind in hscaffold.model.engine.orchestrator.pack.enums; AgentKind, AgentTier, AgentTool in hscaffold.model.extension.adapter.ai.run.enums; ReasoningLevel in hscaffold.model.extension.catalog.enums.\n- tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder(StepPerformer): `steps` holds (kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first) per step performed.\n\nIn app.yaml, the section `workflow-pack` keeps `default` unchanged and gains these two entries, after it:\n  quick:\n    name: quick\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: implement, kind: run-agent, agent-kind: implementer, max-agents: 1, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 2}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\n  thorough:\n    name: thorough\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-reading, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 3}\n      - {name: review-specifications, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-tests, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-security, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-performance, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-readability, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\nA new top-level section, right after `workflow-pack`, maps a ticket's `size` in docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json to the pack it proposes; any other size proposes none:\n  workflow-proposal:\n    S: quick\n    L: thorough",
    "wave": 1
  },
  {
    "id": "K02",
    "title": "Tests of the size of a roadmap ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/opening/roadmap/test_size.py"
    ],
    "brief": "Write the tests of the new `Roadmap.size(ticket_id)`. It reads the `size` of a ticket's entry in the ticket graph `docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json`, the source the ticket's size is read from for UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md, step 2) and E-F5-01 (docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md).\n\nIn tests/module/ticket/opening/roadmap/test_size.py, write one class `TestRoadmapSize`. Build a project root in `tmp_path`, with a phase page and a ticket-graph.json. You may import tests/module/ticket/opening/roadmap/helpers.py by its full path, but do not change it.\n\nCases:\n- a ticket of size \"S\" gives \"S\", and \" L \" gives \"L\";\n- a ticket whose entry has no size, an empty size or a size that is not a string gives None;\n- a ticket missing from the graph gives None;\n- a missing graph, or a graph that is not JSON, raises SETicketRoadmapUnreadable;\n- `find` of the same ticket keeps its prerequisites as before.\n\nUse `pytest.mark.parametrize` for the cases of one behaviour. The tests fail now since `size` does not exist.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, the existing class, gains one public method under \"Publicly Exposed Methods\":\n- def size(self, ticket_id: str) -> Optional[str]: the `size` of the ticket's entry in `tickets` of the ticket graph (root / PHASES_FOLDER / GRAPH_FILE, i.e. docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json), stripped. It is None when the graph has no entry for the ticket, or the entry's size is missing, is not a string or is empty once stripped. It logs at DEBUG.\n- Raises SETicketRoadmapUnreadable (from hscaffold.module.ticket.exception) when the graph is missing or not JSON, as the existing _graph does.\n- __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) is unchanged, and so are find, rows and ids.",
    "done_when": "`uv run pytest tests/module/ticket/opening/roadmap/test_size.py --collect-only -q` collects the tests, they fail only with AttributeError on `size` until it exists, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, the existing class, gains one public method under \"Publicly Exposed Methods\":\n- def size(self, ticket_id: str) -> Optional[str]: the `size` of the ticket's entry in `tickets` of the ticket graph (root / PHASES_FOLDER / GRAPH_FILE, i.e. docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json), stripped. It is None when the graph has no entry for the ticket, or the entry's size is missing, is not a string or is empty once stripped. It logs at DEBUG.\n- Raises SETicketRoadmapUnreadable (from hscaffold.module.ticket.exception) when the graph is missing or not JSON, as the existing _graph does.\n- __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) is unchanged, and so are find, rows and ids.",
    "wave": 1
  },
  {
    "id": "K03",
    "title": "Tests of the pack proposal from the ticket size",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/pack/proposal/test_proposal.py"
    ],
    "brief": "Write the tests of `WorkflowPackProposal`, which proposes a ticket's workflow pack from its size: `quick` for a small ticket, `thorough` for a risky one, none otherwise. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md, main flow step 2, and \"Choosing a pack costs no AI call\") and REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md, criterion 3).\n\nIn tests/module/ticket/pack/proposal/test_proposal.py, write one class `TestWorkflowPackProposal`. Build a root in `tmp_path` holding a phase page and a ticket-graph.json with tickets of sizes S, M, L, one with no size, and one missing from the graph. Look at tests/module/ticket/opening/roadmap/helpers.py for how a roadmap is built; import it by its full path, without changing it.\n\nCases:\n- size S proposes \"quick\";\n- size L proposes \"thorough\";\n- size M, no size, and a ticket missing from the graph propose None;\n- the mapping is the `workflow-proposal` section of the packaged conf/app.yaml (`AppConfigFile().section(\"workflow-proposal\")` equals {\"S\": \"quick\", \"L\": \"thorough\"});\n- a missing graph raises SETicketRoadmapUnreadable.\n\nUse real files, no mocks. The tests fail now since the package does not exist.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "done_when": "`uv run pytest tests/module/ticket/pack/proposal/test_proposal.py --collect-only -q` collects the tests, they fail only with ModuleNotFoundError until the package exists, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "wave": 1
  },
  {
    "id": "K04",
    "title": "Tests of the selection of a ticket's pack and its errors",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/pack/selection/selection/helpers.py",
      "tests/module/ticket/pack/selection/selection/test_named.py",
      "tests/module/ticket/pack/selection/selection/test_proposed.py",
      "tests/module/ticket/pack/selection/selection/test_unattended.py",
      "tests/module/ticket/pack/selection/selection/test_recorded.py",
      "tests/module/ticket/pack/exception/test_ticket_pack_errors.py"
    ],
    "brief": "Write the tests of `TicketPackSelection` and of the `SETicketPack*` errors. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: main flow, alternatives 1 to 3, error flows 1 and 2, criteria 1 to 3), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md: no pack changes without the person's confirmation), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nselection.py needs several test classes, so they share the folder tests/module/ticket/pack/selection/selection/ (AGENT.md Tests). helpers.py holds the shared builders: a tmp root with a roadmap and a ticket-graph.json holding tickets of sizes S, M and L, and a folder of pack files for `WorkflowPackFile(folder=..., version=...)`. Find how existing tests drive a TerminalConsole with and without a terminal (for example the tests of ChoicePrompt under tests/core/terminal/prompt/, or of TicketAssignee) and reuse that way, with no mocks.\n\n- test_named.py, `TestNamedPack`:\n  - a named pack is used and nothing is asked, even for an S ticket;\n  - a named pack that is missing, invalid, has an unknown step kind or an engine range excluding the version raises SETicketPackRefused whose cause names the pack.\n- test_proposed.py, `TestProposedPack`:\n  - with a terminal, an S ticket is asked with choices [\"quick\", \"default\"], quick being the default (recommended first);\n  - Enter gives quick, and answering default gives default (not confirmed, so the pack is unchanged);\n  - an L ticket is asked with thorough first;\n  - an M ticket asks nothing and gives default;\n  - with orchestrator.workflow = \"thorough\" (OrchestratorConfig(workflow=\"thorough\")), an S ticket is asked [\"quick\", \"thorough\"];\n  - a ticket whose proposal equals the pinned pack asks nothing.\n- test_unattended.py, `TestUnattendedSelection`:\n  - with no terminal, or with ask=False, an S ticket gets the current pack (default, or the pinned one) and one WARNING line naming quick;\n  - a proposed pack that fails its check is not asked and gives a warning naming it.\n- test_recorded.py, `TestRecordedPack`:\n  - `recorded` of a TicketPlanFile written with pack quick gives quick;\n  - one written without a pack gives default;\n  - one recording a missing pack raises SETicketPackRefused.\n- test_ticket_pack_errors.py, `TestTicketPackErrors`: SETicketPackRefused is an SETicketPackError and an SETicketError, keeps cause and action, and `hscaffold.module.ticket.pack.exception.__all__` is sorted and lists both.\n\nThe tests fail now since the package does not exist.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "done_when": "`uv run pytest tests/module/ticket/pack/selection tests/module/ticket/pack/exception --collect-only -q` collects the tests, they fail only with ModuleNotFoundError until the package exists, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "wave": 1
  },
  {
    "id": "K05",
    "title": "Tests of the pack recorded in PLAN.md and named by the plan view",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/document/workflow/test_record.py",
      "tests/module/ticket/plan/document/workflow/test_show.py"
    ],
    "brief": "Write the tests of the pack's name and version written in PLAN.md and named by the plan view. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: postcondition, files written, terminal screens), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\ntests/module/ticket/plan/document/ already holds five Python files, so the new tests go in the sub-folder workflow/ (AGENT.md File shape). Read tests/module/ticket/plan/document/test_file.py and test_screen.py, and tests/module/ticket/plan/helpers.py, for how a plan and a console are built. Reuse them by import, without changing them.\n\n- test_record.py, `TestPlanWorkflowRecord`:\n  - write without a pack gives exactly the text written today (compare with a second write without the argument) and `workflow()` is None;\n  - write with `WorkflowPackFile().read(\"quick\")`, or a pack read from a tmp folder of pack files, writes the line \"**Workflow:** `quick` version 1\" after the H1 title and before the view marker;\n  - `workflow()` gives (\"quick\", \"1\");\n  - with the line present, approve(), write_push(...), current() and tasks() keep their behaviour, and the line survives approve and write_push;\n  - a missing file gives None.\n- test_show.py, `TestPlanWorkflowView`:\n  - show of a plan written with a pack prints \"Workflow: quick 1\" right after the \"Plan: ...   Push: ...\" line;\n  - show of a plan written without one prints no Workflow line, the output of today.\n\nUse a pack you can build without the shipped data, from a tmp folder with WorkflowPackFile(folder=tmp, version=\"0.1\"), so that the tests do not depend on app.yaml. The tests fail now since the argument and the method do not exist.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile (existing class):\n- WORKFLOW_PREFIX: ClassVar[str] = \"**Workflow:**\", listed under Attributes.\n- def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None. With pack None, the text written is byte for byte today's. With a pack, one more line \"**Workflow:** `<name>` version <version>\" (for example \"**Workflow:** `quick` version 1\") and a blank line are written right after the H1 title line and its blank line, before the VIEW_START marker. Everything else is unchanged. WorkflowPack comes from hscaffold.model.engine.orchestrator.pack.pack, PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task.\n- def workflow(self) -> Optional[Tuple[str, str]]: the (name, version) of the first line starting with WORKFLOW_PREFIX outside the view markers; None when the file does not exist or holds no such line. Raises SETicketPlanUnreadable when the file exists but cannot be read.\n- show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None keeps its signature. When workflow() is not None, it prints one more text line, \"Workflow: <name> <version>\", right after the \"Plan: <status>   Push: <push>\" line. With no workflow line, the output is exactly today's.\n- approve, void, write_push, current, digest, tasks and waves keep their behaviour with the workflow line present: it is outside the view, the fingerprint and the json block.",
    "done_when": "`uv run pytest tests/module/ticket/plan/document/workflow --collect-only -q` collects the tests, they fail only on the missing `pack` argument and `workflow` method, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.module.ticket.plan.document.document.TicketPlanFile (existing class):\n- WORKFLOW_PREFIX: ClassVar[str] = \"**Workflow:**\", listed under Attributes.\n- def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None. With pack None, the text written is byte for byte today's. With a pack, one more line \"**Workflow:** `<name>` version <version>\" (for example \"**Workflow:** `quick` version 1\") and a blank line are written right after the H1 title line and its blank line, before the VIEW_START marker. Everything else is unchanged. WorkflowPack comes from hscaffold.model.engine.orchestrator.pack.pack, PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task.\n- def workflow(self) -> Optional[Tuple[str, str]]: the (name, version) of the first line starting with WORKFLOW_PREFIX outside the view markers; None when the file does not exist or holds no such line. Raises SETicketPlanUnreadable when the file exists but cannot be read.\n- show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None keeps its signature. When workflow() is not None, it prints one more text line, \"Workflow: <name> <version>\", right after the \"Plan: <status>   Push: <push>\" line. With no workflow line, the output is exactly today's.\n- approve, void, write_push, current, digest, tasks and waves keep their behaviour with the workflow line present: it is outside the view, the fingerprint and the json block.",
    "wave": 1
  },
  {
    "id": "K06",
    "title": "Tests of planning a ticket and a group with a workflow pack",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/module/ticket/plan/planning/test_workflow.py",
      "tests/module/ticket/group/planning/test_workflow.py"
    ],
    "brief": "Write the tests of `TicketPlanning.plan` and `TicketGroupPlanning.plan` with the workflow pack. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), FL-F5-01 (docs/specs/02-functional/f05-tickets/flows/fl-f5-01-plan-a-ticket.md: the ticket is planned with the pack the person chose, `default` otherwise), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nReuse the stand-in planner, root and console of tests/module/ticket/plan/planning/helpers.py and tests/module/ticket/group/planning/helpers.py by import. Do not change them or any existing test: they must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md). Give your tickets a size by writing the ticket graph of your own tmp root.\n\n- tests/module/ticket/plan/planning/test_workflow.py, `TestPlanningWorkflow`:\n  - `--workflow quick` (plan(id, \"quick\")) writes a PLAN.md whose workflow() is (\"quick\", \"1\") and asks nothing;\n  - no pack named on an M ticket writes a PLAN.md with no workflow line, the plan of today;\n  - an S ticket with a terminal that answers Enter records quick, and one that answers default records no line;\n  - with no terminal, an S ticket is planned with default and a warning naming quick is printed;\n  - a named pack that does not exist raises SETicketPackRefused: no PLAN.md, no PROGRESS.md and no planner call (the stand-in planner records no call);\n  - an existing plan awaiting approval is shown, not replaced, even with another --workflow, and a warning says it keeps its pack.\n- tests/module/ticket/group/planning/test_workflow.py, `TestGroupPlanningWorkflow`:\n  - one ref with workflow \"quick\" records quick;\n  - several refs with workflow \"thorough\" record thorough in each plan;\n  - several refs, no workflow and S tickets, ask nothing, plan with default, and print a warning per ticket.\n\nThe tests fail now since the `workflow` arguments do not exist.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.plan.planning.TicketPlanning (existing class):\n- async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n  - The order is today's up to and including the plan already there. An approved plan raises SETicketPlanApproved. A plan awaiting approval is shown and SUCCESS is returned with its pack unchanged; when `workflow` names another pack than the one TicketPlanFile.workflow() records (\"default\" when none), one WARNING console line says the plan keeps its pack, and the plan is not replaced.\n  - Then, before PlannerFacts.write and the planner: pack = TicketPackSelection(self.root, self.console).select(identifier, config.orchestrator, workflow, ask).\n  - plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None), so a `default` plan is today's text.\n  - Also raises SETicketPackRefused (hscaffold.module.ticket.pack.exception), and then no facts file, no planner call, no PLAN.md and no PROGRESS.md are made.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning (existing class):\n- async def plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode\n  - One ticket: TicketPlanning(...).plan(ticket_id, workflow), which asks as above.\n  - Several tickets: each is planned with TicketPlanning(...).plan(ticket_id, workflow, ask=False). No question is asked while tickets plan at once, and an unconfirmed proposal is a warning line. An SETicketPackRefused of one ticket is handled as the private _write handles the other errors of a ticket's plan today.\nUsed: hscaffold.module.ticket.pack.selection.selection.TicketPackSelection.select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack; WorkflowPackChoice.DEFAULT = \"default\" (hscaffold.engine.orchestrator.pack.choice.choice); TicketPlanFile.write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None and TicketPlanFile.workflow(self) -> Optional[Tuple[str, str]] (hscaffold.module.ticket.plan.document.document); the sizes S -> quick and L -> thorough of the workflow-proposal section of conf/app.yaml, read from the ticket's size in ticket-graph.json.",
    "done_when": "`uv run pytest tests/module/ticket/plan/planning/test_workflow.py tests/module/ticket/group/planning/test_workflow.py --collect-only -q` collects the tests, they fail only on the missing `workflow` arguments, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.module.ticket.plan.planning.TicketPlanning (existing class):\n- async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n  - The order is today's up to and including the plan already there. An approved plan raises SETicketPlanApproved. A plan awaiting approval is shown and SUCCESS is returned with its pack unchanged; when `workflow` names another pack than the one TicketPlanFile.workflow() records (\"default\" when none), one WARNING console line says the plan keeps its pack, and the plan is not replaced.\n  - Then, before PlannerFacts.write and the planner: pack = TicketPackSelection(self.root, self.console).select(identifier, config.orchestrator, workflow, ask).\n  - plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None), so a `default` plan is today's text.\n  - Also raises SETicketPackRefused (hscaffold.module.ticket.pack.exception), and then no facts file, no planner call, no PLAN.md and no PROGRESS.md are made.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning (existing class):\n- async def plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode\n  - One ticket: TicketPlanning(...).plan(ticket_id, workflow), which asks as above.\n  - Several tickets: each is planned with TicketPlanning(...).plan(ticket_id, workflow, ask=False). No question is asked while tickets plan at once, and an unconfirmed proposal is a warning line. An SETicketPackRefused of one ticket is handled as the private _write handles the other errors of a ticket's plan today.\nUsed: hscaffold.module.ticket.pack.selection.selection.TicketPackSelection.select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack; WorkflowPackChoice.DEFAULT = \"default\" (hscaffold.engine.orchestrator.pack.choice.choice); TicketPlanFile.write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None and TicketPlanFile.workflow(self) -> Optional[Tuple[str, str]] (hscaffold.module.ticket.plan.document.document); the sizes S -> quick and L -> thorough of the workflow-proposal section of conf/app.yaml, read from the ticket's size in ticket-graph.json.",
    "wave": 1
  },
  {
    "id": "K07",
    "title": "Tests of the --workflow option of ticket plan",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/command/ticket/test_workflow.py"
    ],
    "brief": "Write the tests of `hscaffold ticket plan <ID> --workflow <pack>`. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: trigger, alternative 1, error flow 1, \"Commands and configuration\") and BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).\n\nRead tests/command/ticket/test_ticket.py, helpers.py and conftest.py for how the command runs against a tmp project with a stand-in planner, and reuse them without changing them.\n\nIn tests/command/ticket/test_workflow.py, write one class `TestTicketPlanWorkflow`:\n- `ticket plan T1.01 --workflow quick` exits 0 and writes a PLAN.md with the line \"**Workflow:** `quick` version 1\";\n- `--workflow nosuchpack` exits non-zero, prints a message naming nosuchpack, and writes no PLAN.md;\n- `ticket plan --help` lists --workflow;\n- `ticket plan T1.01` with no option on a ticket with no size behaves as today (PLAN.md with no Workflow line).\n\nThe tests fail now since the option does not exist.\n\nInterface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand (existing class):\n- WORKFLOW_HELP: ClassVar[str] = \"Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given.\", listed under Attributes.\n- def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option(\"--workflow\", help=TicketCommand.WORKFLOW_HELP)] = None) -> None: calls asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs, workflow)), then self._leave(ctx, code). It holds no logic.\n- `hscaffold ticket plan <ID> --workflow <pack>`. An SETicketPackRefused ends the command as any SEError of the planning does today: its cause, naming the pack, and its action are printed, with a non-zero exit code.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning.plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode.",
    "done_when": "`uv run pytest tests/command/ticket/test_workflow.py --collect-only -q` collects the tests, they fail only on the missing option, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "hscaffold.command.ticket.ticket.TicketCommand (existing class):\n- WORKFLOW_HELP: ClassVar[str] = \"Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given.\", listed under Attributes.\n- def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option(\"--workflow\", help=TicketCommand.WORKFLOW_HELP)] = None) -> None: calls asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs, workflow)), then self._leave(ctx, code). It holds no logic.\n- `hscaffold ticket plan <ID> --workflow <pack>`. An SETicketPackRefused ends the command as any SEError of the planning does today: its cause, naming the pack, and its action are printed, with a non-zero exit code.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning.plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode.",
    "wave": 1
  },
  {
    "id": "K08",
    "title": "Tests of the packs run on a small and a risky sample ticket",
    "agent": "test-writer",
    "depends_on": [],
    "files": [
      "tests/engine/orchestrator/pack/shipped/test_sample.py"
    ],
    "brief": "Write the end-to-end test the roadmap row asks for: each pack run through a stand-in runner on a small and on a risky sample ticket. The proposed pack is quick, or thorough, and it runs only once the person confirms it; with no choice the ticket runs default. The specifications are REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md, Tests and criteria 1 to 4), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md: the approved plan runs with the workflow pack read) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\nIn tests/engine/orchestrator/pack/shipped/test_sample.py, write one class `TestSampleTickets`. Build a tmp root with a phase page and a ticket-graph.json holding a small ticket (size S) and a risky one (size L); see tests/module/ticket/opening/roadmap/helpers.py, and import it by its full path. For each, select the pack with TicketPackSelection and a console that answers through a terminal, as existing prompt tests do, with no mocks. Write a TicketPlanFile in the ticket's tmp folder with one sample PlanTask, passing the pack when it is not default. Read it back with `recorded(plan)`, then run it through `WorkflowPackRun(pack, {kind: recorder for kind in StepKind})` with `asyncio.run(run.execute())` and `tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder`.\n\nUse `pytest.mark.parametrize` for:\n- the small ticket confirmed: the recorder's step names are quick's;\n- the risky ticket confirmed: thorough's;\n- the small ticket answered default: default's (no change without confirmation);\n- no terminal: default's, with a warning naming the proposal.\n\nWhatever the pack, the steps recorded include the stop-for-person `plan-approval` and `code-review` steps and end with commit-and-publish. The tests fail now since the package and the packs do not exist.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack/shipped/test_sample.py --collect-only -q` collects the tests, they fail only with ModuleNotFoundError or SEWorkflowPackMissing until the code and the packs exist, and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "wave": 1
  },
  {
    "id": "K09",
    "title": "Ship the quick and thorough packs and the size proposal catalogue",
    "agent": "implementer",
    "depends_on": [
      "K01",
      "K03"
    ],
    "files": [
      "src/hscaffold/conf/app.yaml"
    ],
    "brief": "Add the data of the two packs and of the proposal, exactly as the interface gives it, to src/hscaffold/conf/app.yaml. The specifications are REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), BR-F5-10 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md: tiers, not models), REQ-T06-17 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md: the five lenses), D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Add `quick` and `thorough` to the `workflow-pack` section, after `default`, which stays byte for byte unchanged. Use the flow-mapping style of `default`.\n- Add the section `workflow-proposal` right after it, with a one-line comment like the section's: the pack a ticket's size in the ticket graph proposes (UC-F5-12, Proposed thresholds), any other size proposing none.\n- Keys are kebab-case (D38), and no value names a provider, tool or model.\n- Change nothing else in the file.\n\nInterface (the tests and the code meet on it): Data only, in src/hscaffold/conf/app.yaml (no Python module is created). It is read through the existing API of T5.15:\n- hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile: __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); read(self, name: str) -> WorkflowPack; names(self) -> List[str]. Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded (all subclasses of SEWorkflowPackError).\n- hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(AsyncRunnable): __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None); execute() runs every step, in order, through the performer of its kind.\n- hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n- hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n- StepKind in hscaffold.model.engine.orchestrator.pack.enums; AgentKind, AgentTier, AgentTool in hscaffold.model.extension.adapter.ai.run.enums; ReasoningLevel in hscaffold.model.extension.catalog.enums.\n- tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder(StepPerformer): `steps` holds (kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first) per step performed.\n\nIn app.yaml, the section `workflow-pack` keeps `default` unchanged and gains these two entries, after it:\n  quick:\n    name: quick\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: implement, kind: run-agent, agent-kind: implementer, max-agents: 1, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 2}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\n  thorough:\n    name: thorough\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-reading, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 3}\n      - {name: review-specifications, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-tests, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-security, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-performance, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-readability, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\nA new top-level section, right after `workflow-pack`, maps a ticket's `size` in docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json to the pack it proposes; any other size proposes none:\n  workflow-proposal:\n    S: quick\n    L: thorough",
    "done_when": "`uv run pytest tests/engine/orchestrator/pack -n 2` and `uv run pytest tests/module/ticket/pack/proposal -n 2` pass (the proposal tests once the package exists), and `uv run pytest tests/convention -n 2` passes.",
    "interface": "Data only, in src/hscaffold/conf/app.yaml (no Python module is created). It is read through the existing API of T5.15:\n- hscaffold.engine.orchestrator.pack.file.file.WorkflowPackFile: __init__(self, folder: Optional[Path] = None, version: Optional[str] = None, logger: Optional[Logger] = None); read(self, name: str) -> WorkflowPack; names(self) -> List[str]. Errors from hscaffold.engine.orchestrator.pack.exception: SEWorkflowPackMissing, SEWorkflowPackUnreadable, SEWorkflowPackStepKindUnknown, SEWorkflowPackInvalid, SEWorkflowPackEngineExcluded (all subclasses of SEWorkflowPackError).\n- hscaffold.engine.orchestrator.pack.run.run.WorkflowPackRun(AsyncRunnable): __init__(self, pack: WorkflowPack, performers: Mapping[StepKind, StepPerformer], logger: Optional[Logger] = None); execute() runs every step, in order, through the performer of its kind.\n- hscaffold.model.engine.orchestrator.pack.pack.WorkflowPack: name, version, engine, steps: List[WorkflowStep]; kinds() -> List[StepKind].\n- hscaffold.model.engine.orchestrator.pack.step.step.WorkflowStep: name, kind, agent_kind, tier, reasoning, max_turns, max_agents, rounds, timeout_s, tests_first, tools, capabilities.\n- StepKind in hscaffold.model.engine.orchestrator.pack.enums; AgentKind, AgentTier, AgentTool in hscaffold.model.extension.adapter.ai.run.enums; ReasoningLevel in hscaffold.model.extension.catalog.enums.\n- tests.engine.orchestrator.pack.default.stand_in_recorder.StandInRecorder(StepPerformer): `steps` holds (kind, name, agent_kind, tier, reasoning, max_turns, max_agents, rounds, tests_first) per step performed.\n\nIn app.yaml, the section `workflow-pack` keeps `default` unchanged and gains these two entries, after it:\n  quick:\n    name: quick\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: implement, kind: run-agent, agent-kind: implementer, max-agents: 1, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 2}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\n  thorough:\n    name: thorough\n    version: \"1\"\n    engine: \">=0.1\"\n    steps:\n      - {name: plan, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-reading, kind: run-agent, agent-kind: planner, tier: strong, reasoning: high, max-turns: 40}\n      - {name: plan-approval, kind: stop-for-person}\n      - {name: start-gate, kind: run-gate}\n      - {name: waves, kind: run-agent, max-agents: 8, tests-first: true}\n      - {name: integrate, kind: integrate-handoffs}\n      - {name: done-check, kind: run-gate, rounds: 3}\n      - {name: review-specifications, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-tests, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-security, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-performance, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: review-readability, kind: run-agent, agent-kind: reviewer, tier: strong, rounds: 3}\n      - {name: explain, kind: run-agent, agent-kind: explainer, tier: mid}\n      - {name: code-review, kind: stop-for-person}\n      - {name: finish, kind: commit-and-publish}\nA new top-level section, right after `workflow-pack`, maps a ticket's `size` in docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json to the pack it proposes; any other size proposes none:\n  workflow-proposal:\n    S: quick\n    L: thorough",
    "wave": 2
  },
  {
    "id": "K10",
    "title": "Read the size of a ticket from the ticket graph",
    "agent": "implementer",
    "depends_on": [
      "K02"
    ],
    "files": [
      "src/hscaffold/module/ticket/opening/roadmap/roadmap.py"
    ],
    "brief": "Add `Roadmap.size(ticket_id)` to src/hscaffold/module/ticket/opening/roadmap/roadmap.py. It reads the ticket's `size` from the ticket graph, the source of a ticket's size for the pack proposal of UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md, main flow step 2) and E-F5-01 (docs/specs/02-functional/f05-tickets/data/e-f5-01-ticket.md).\n\n- Read the graph as `_graph` does: through `self.text_file`, with the same SETicketRoadmapUnreadable and its ERROR log. Factor a private helper that loads the JSON once, used by `_graph` and `size`, if that keeps `_graph`'s behaviour unchanged.\n- Put `size` under \"Publicly Exposed Methods\", sync, with a Google docstring (Args, Returns, Raises) and DEBUG logs (lazy arguments).\n- Follow AGENT.md: Optional from typing, no `|`, British English.\n- Do not change find, rows or ids: tests/module/ticket/opening/roadmap/test_roadmap.py and test_rows.py must pass unchanged.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, the existing class, gains one public method under \"Publicly Exposed Methods\":\n- def size(self, ticket_id: str) -> Optional[str]: the `size` of the ticket's entry in `tickets` of the ticket graph (root / PHASES_FOLDER / GRAPH_FILE, i.e. docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json), stripped. It is None when the graph has no entry for the ticket, or the entry's size is missing, is not a string or is empty once stripped. It logs at DEBUG.\n- Raises SETicketRoadmapUnreadable (from hscaffold.module.ticket.exception) when the graph is missing or not JSON, as the existing _graph does.\n- __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) is unchanged, and so are find, rows and ids.",
    "done_when": "`uv run pytest tests/module/ticket/opening/roadmap -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/ticket/opening/roadmap/roadmap.py` and `uv run mypy src/hscaffold/module/ticket/opening/roadmap/roadmap.py` report nothing.",
    "interface": "hscaffold.module.ticket.opening.roadmap.roadmap.Roadmap, the existing class, gains one public method under \"Publicly Exposed Methods\":\n- def size(self, ticket_id: str) -> Optional[str]: the `size` of the ticket's entry in `tickets` of the ticket graph (root / PHASES_FOLDER / GRAPH_FILE, i.e. docs/specs/00-vision/roadmap/phases/gantt/ticket-graph.json), stripped. It is None when the graph has no entry for the ticket, or the entry's size is missing, is not a string or is empty once stripped. It logs at DEBUG.\n- Raises SETicketRoadmapUnreadable (from hscaffold.module.ticket.exception) when the graph is missing or not JSON, as the existing _graph does.\n- __init__(self, root: Path, text_file: Optional[TextFile] = None, logger: Optional[Logger] = None) is unchanged, and so are find, rows and ids.",
    "wave": 2
  },
  {
    "id": "K11",
    "title": "Record the pack in PLAN.md and name it in the plan view",
    "agent": "implementer",
    "depends_on": [
      "K05"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/document/document.py"
    ],
    "brief": "Extend `TicketPlanFile` in src/hscaffold/module/ticket/plan/document/document.py so that a plan records its workflow pack's name and version and the plan view names it. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: postcondition, files written), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- `write` gains `pack: Optional[WorkflowPack] = None`. With None, the text is exactly today's.\n- Add WORKFLOW_PREFIX, listed under Attributes, and `workflow()` under \"Publicly Exposed Methods\", sync.\n- `show` prints \"Workflow: <name> <version>\" after the status line only when the plan records a pack.\n- The line sits outside the view markers, so the fingerprint, `current()` and the json block are untouched. `approve`, `void` and `write_push` keep it, since they change only the first lines.\n- Google docstrings with Args, Returns and Raises; lazy DEBUG and INFO logs; no `|` union.\n- Every existing test in tests/module/ticket/plan/ must pass unchanged.\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.plan.document.document.TicketPlanFile (existing class):\n- WORKFLOW_PREFIX: ClassVar[str] = \"**Workflow:**\", listed under Attributes.\n- def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None. With pack None, the text written is byte for byte today's. With a pack, one more line \"**Workflow:** `<name>` version <version>\" (for example \"**Workflow:** `quick` version 1\") and a blank line are written right after the H1 title line and its blank line, before the VIEW_START marker. Everything else is unchanged. WorkflowPack comes from hscaffold.model.engine.orchestrator.pack.pack, PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task.\n- def workflow(self) -> Optional[Tuple[str, str]]: the (name, version) of the first line starting with WORKFLOW_PREFIX outside the view markers; None when the file does not exist or holds no such line. Raises SETicketPlanUnreadable when the file exists but cannot be read.\n- show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None keeps its signature. When workflow() is not None, it prints one more text line, \"Workflow: <name> <version>\", right after the \"Plan: <status>   Push: <push>\" line. With no workflow line, the output is exactly today's.\n- approve, void, write_push, current, digest, tasks and waves keep their behaviour with the workflow line present: it is outside the view, the fingerprint and the json block.",
    "done_when": "`uv run pytest tests/module/ticket/plan -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on src/hscaffold/module/ticket/plan/document/document.py report nothing.",
    "interface": "hscaffold.module.ticket.plan.document.document.TicketPlanFile (existing class):\n- WORKFLOW_PREFIX: ClassVar[str] = \"**Workflow:**\", listed under Attributes.\n- def write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None. With pack None, the text written is byte for byte today's. With a pack, one more line \"**Workflow:** `<name>` version <version>\" (for example \"**Workflow:** `quick` version 1\") and a blank line are written right after the H1 title line and its blank line, before the VIEW_START marker. Everything else is unchanged. WorkflowPack comes from hscaffold.model.engine.orchestrator.pack.pack, PlanTask from hscaffold.model.engine.orchestrator.run.graph.task.task.\n- def workflow(self) -> Optional[Tuple[str, str]]: the (name, version) of the first line starting with WORKFLOW_PREFIX outside the view markers; None when the file does not exist or holds no such line. Raises SETicketPlanUnreadable when the file exists but cannot be read.\n- show(self, title: str, location: str, held_by: List[str], assumptions: List[str]) -> None keeps its signature. When workflow() is not None, it prints one more text line, \"Workflow: <name> <version>\", right after the \"Plan: <status>   Push: <push>\" line. With no workflow line, the output is exactly today's.\n- approve, void, write_push, current, digest, tasks and waves keep their behaviour with the workflow line present: it is outside the view, the fingerprint and the json block.",
    "wave": 2
  },
  {
    "id": "K12",
    "title": "The ticket pack errors and the proposal from the size",
    "agent": "implementer",
    "depends_on": [
      "K03",
      "K04",
      "K09",
      "K10"
    ],
    "files": [
      "src/hscaffold/module/ticket/pack/__init__.py",
      "src/hscaffold/module/ticket/pack/exception/__init__.py",
      "src/hscaffold/module/ticket/pack/exception/ticket_pack_errors.py",
      "src/hscaffold/module/ticket/pack/proposal/__init__.py",
      "src/hscaffold/module/ticket/pack/proposal/proposal.py"
    ],
    "brief": "Create the package src/hscaffold/module/ticket/pack/ with its error family and `WorkflowPackProposal`. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: main flow step 2, error flows, \"Choosing a pack costs no AI call\") and REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md, criterion 3). The layout follows docs/specs/03-technical/repository-layout.md: module layer, a feature folder below `module/ticket/`, entity sub-folders.\n\n- ticket_pack_errors.py holds `SETicketPackError(SETicketError)` first, then `SETicketPackRefused`, each with a \"Raised when ...\" docstring.\n- exception/__init__.py re-exports both in a sorted `__all__`. The empty package `__init__.py` files hold nothing but what the convention tests allow.\n- proposal.py: `WorkflowPackProposal` reads the size with `Roadmap.size` and the mapping with `AppConfigFile().section`/`find` of SECTION. A section that is not a mapping of strings gets a WARNING and proposes nothing.\n- Loggers per AGENT.md: the logger is the last argument and stored by the class itself; never pass one when creating a class.\n- Google docstrings on every class and method, lazy logs, `Optional`/`Dict` from typing, `from __future__ import annotations` first, import group comments.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "done_when": "`uv run pytest tests/module/ticket/pack/proposal tests/module/ticket/pack/exception -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/ticket/pack` and `uv run mypy src/hscaffold/module/ticket/pack` report nothing.",
    "interface": "Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "wave": 3
  },
  {
    "id": "K17",
    "title": "README of conf: the quick and thorough packs and the size proposal",
    "agent": "doc-writer",
    "depends_on": [
      "K09"
    ],
    "files": [
      "src/hscaffold/conf/README.md"
    ],
    "brief": "Update src/hscaffold/conf/README.md for the two packs added to the `workflow-pack` section of app.yaml and the new `workflow-proposal` section. Describe:\n- `quick`: one implementing agent, the tests first, the checks, the person's plan approval and code review;\n- `thorough`: `default` plus a second planner's reading, five review lenses and a third round;\n- the size-to-pack catalogue (S: quick, L: thorough, any other size proposing none);\n- that no pack names a provider, tool or model and none removes a control of the person.\n\nThis file is held by the open ticket T6.16. TKT-29 and check_plan.py ask that the README of a folder the plan changes be owned, so this ticket waits for T6.16 on this file (TKT-16). Change only the parts about the workflow packs, and keep T6.16's text intact.\n\nFollow the `readme` skill (.claude/skills/readme/), and do not draw or change any `.graphify/` folder. Link REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) by relative links. Write in plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/conf` prints nothing.",
    "interface": "",
    "wave": 3
  },
  {
    "id": "K13",
    "title": "Select the pack of a ticket: named, proposed and confirmed, or kept",
    "agent": "implementer",
    "depends_on": [
      "K04",
      "K08",
      "K11",
      "K12"
    ],
    "files": [
      "src/hscaffold/module/ticket/pack/selection/__init__.py",
      "src/hscaffold/module/ticket/pack/selection/selection.py"
    ],
    "brief": "Write `TicketPackSelection` in src/hscaffold/module/ticket/pack/selection/selection.py, following the steps of the interface. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: main flow, alternatives 1 to 3, error flows 1 and 2), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md: a ticket never changes pack without the person's confirmation), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md), FL-F5-02 (docs/specs/02-functional/f05-tickets/flows/fl-f5-02-run-a-ticket.md: the run reads the plan's pack) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md: with no terminal, today's behaviour and a warning).\n\n- Build on the T5.15 API without changing it: WorkflowPackFile.read, WorkflowPackChoice.name_for and WorkflowPackChoice.DEFAULT. Use the existing ChoicePrompt; catch only SEWorkflowPackError and SETerminalNonInteractiveError.\n- Messages per AGENT.md Messages: one sentence per line, the first ending with `# noqa: E501`.\n- Log at ERROR just before each raise, at WARNING for a proposal left unconfirmed, and at INFO for the pack chosen. Never log a ticket's text.\n- Private helpers go under \"Internal Helpers Methods\", sync before async.\n- Google docstrings throughout.\n\nInterface (the tests and the code meet on it): Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "done_when": "`uv run pytest tests/module/ticket/pack -n 2` and `uv run pytest tests/engine/orchestrator/pack/shipped -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/module/ticket/pack` and `uv run mypy src/hscaffold/module/ticket/pack` report nothing.",
    "interface": "Package hscaffold.module.ticket.pack (src/hscaffold/module/ticket/pack/) holds the choice of a ticket's workflow pack (UC-F5-12).\n\nhscaffold.module.ticket.pack.exception.ticket_pack_errors:\n- class SETicketPackError(SETicketError): the base of the family; SETicketError comes from hscaffold.module.ticket.exception.\n- class SETicketPackRefused(SETicketPackError): a pack that was named, set or confirmed cannot be used; its cause names the pack and the problem.\nhscaffold.module.ticket.pack.exception (__init__.py): __all__ = [\"SETicketPackError\", \"SETicketPackRefused\"].\nThe constructors are those of every SEError: (cause: str, action: str), read back as .cause and .action.\n\nhscaffold.module.ticket.pack.proposal.proposal.WorkflowPackProposal:\n- SECTION: ClassVar[str] = \"workflow-proposal\", the section of conf/app.yaml that maps a size to a pack name (S: quick, L: thorough).\n- def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None. roadmap defaults to Roadmap(root), from hscaffold.module.ticket.opening.roadmap.roadmap.\n- def propose(self, ticket_id: str) -> Optional[str]: the pack name that Roadmap.size(ticket_id) maps to in SECTION of AppConfigFile() (hscaffold.core.config.app.file). It is None when the size is None or maps to nothing, or when the section is not a mapping of strings to strings (WARNING logged). It costs no AI call. Raises SETicketRoadmapUnreadable as Roadmap.size does.\n\nRoadmap.size(self, ticket_id: str) -> Optional[str] is the size of the ticket's entry in ticket-graph.json, None without one.\n\nhscaffold.module.ticket.pack.selection.selection.TicketPackSelection:\n- ANSWER_FROM: ClassVar[str] = \"--workflow\".\n- QUESTION: ClassVar[str], formatted with ticket and pack, such as \"{ticket} is sized for {pack}. Plan it with {pack}?\".\n- PROPOSAL_WARNING: ClassVar[str], formatted with ticket, pack and current, such as \"{ticket} is sized for {pack}, but nobody confirmed it: it is planned with {current}.\".\n- def __init__(self, root: Path, console: Optional[TerminalConsole] = None, packs: Optional[WorkflowPackFile] = None, proposal: Optional[WorkflowPackProposal] = None, logger: Optional[Logger] = None) -> None. The defaults are TerminalConsole(), WorkflowPackFile() and WorkflowPackProposal(root).\n- def select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack:\n  1. named not None: packs.read(named.strip()). Nothing is asked and no proposal is read.\n  2. Otherwise current = WorkflowPackChoice(self.packs).name_for(config), which is \"default\" unless orchestrator.workflow pins a pack, and proposed = proposal.propose(ticket_id).\n  3. proposed is None or equals current: packs.read(current). Nothing is asked and nothing is printed.\n  4. packs.read(proposed) fails: one WARNING console line names the proposed pack and the problem (error.cause), and the current pack is used.\n  5. ask is False, or there is no terminal (ChoicePrompt.ask raises SETerminalNonInteractiveError, imported from where src/hscaffold/core/terminal/prompt/prompt.py imports it): one WARNING console line, PROPOSAL_WARNING, and the current pack is used.\n  6. Otherwise ChoicePrompt(self.console, QUESTION.format(...), ANSWER_FROM, choices=[proposed, current], default=proposed).ask() (hscaffold.core.terminal.prompt.choice.choice.ChoicePrompt), and the answer's pack is used. Only this confirmation makes the proposed pack the ticket's.\n  Raises SETicketPackRefused, its cause naming the pack and the error's cause, its action the error's action, raised `from error`, when the named, current or answered pack raises any SEWorkflowPackError (hscaffold.engine.orchestrator.pack.exception): missing, unreadable, unknown step kind, invalid, or engine excluded. ERROR is logged just before.\n- def recorded(self, plan: TicketPlanFile) -> WorkflowPack: the pack whose name plan.workflow() records, or WorkflowPackChoice.DEFAULT (\"default\") when it records none. Raises SETicketPackRefused as select does.\n\nConsole lines go through TerminalConsole.line(LineKind.WARNING, text) (hscaffold.core.terminal.output.console.console.TerminalConsole, hscaffold.core.terminal.output.theme.enums.LineKind). Tests assert that a line names the pack, not its exact wording.\nTicketPlanFile (hscaffold.module.ticket.plan.document.document): write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None records \"**Workflow:** `<name>` version <version>\", and workflow(self) -> Optional[Tuple[str, str]] reads back (name, version), or None when the plan records none.\nWorkflowPackChoice in hscaffold.engine.orchestrator.pack.choice.choice (DEFAULT = \"default\"), OrchestratorConfig in hscaffold.model.core.config.orchestrator.config, WorkflowPack in hscaffold.model.engine.orchestrator.pack.pack.\nThe shipped packs default, quick and thorough are in the workflow-pack section of conf/app.yaml and are read with WorkflowPackFile().read(name).",
    "wave": 4
  },
  {
    "id": "K14",
    "title": "Plan a ticket and a group with the selected pack",
    "agent": "implementer",
    "depends_on": [
      "K06",
      "K13"
    ],
    "files": [
      "src/hscaffold/module/ticket/plan/planning.py",
      "src/hscaffold/module/ticket/group/planning/planning.py",
      "src/hscaffold/module/ticket/plan/question/review/review.py",
      "tests/module/ticket/plan/question/review/test_workflow.py"
    ],
    "brief": "Wire the pack selection into `TicketPlanning.plan` (src/hscaffold/module/ticket/plan/planning.py) and `TicketGroupPlanning.plan` (src/hscaffold/module/ticket/group/planning/planning.py), as the interface says. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), FL-F5-01 (docs/specs/02-functional/f05-tickets/flows/fl-f5-01-plan-a-ticket.md), E-F5-02 (docs/specs/02-functional/f05-tickets/data/e-f5-02-plan-and-task.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) and D47 (docs/specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md).\n\n- Select the pack after the check and the existing-plan branch, and before PlannerFacts.write and the planner, so that a refused pack writes nothing and costs no AI call.\n- Pass the pack to TicketPlanFile.write only when its name is not WorkflowPackChoice.DEFAULT.\n- Do not change the planner's prompt or its values.\n- Add the new Raises entry and document `workflow` and `ask` in the docstrings, updating the `Notes:` of the order of TicketPlanning.\n- In the group, plan several tickets with ask=False, and leave a refused pack to the existing per-ticket error handling.\n- Every existing test in tests/module/ticket/plan/ and tests/module/ticket/group/ must pass unchanged (NFR-MAINT-10, docs/specs/05-non-functional/maintainability.md).\n\nInterface (the tests and the code meet on it): hscaffold.module.ticket.plan.planning.TicketPlanning (existing class):\n- async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n  - The order is today's up to and including the plan already there. An approved plan raises SETicketPlanApproved. A plan awaiting approval is shown and SUCCESS is returned with its pack unchanged; when `workflow` names another pack than the one TicketPlanFile.workflow() records (\"default\" when none), one WARNING console line says the plan keeps its pack, and the plan is not replaced.\n  - Then, before PlannerFacts.write and the planner: pack = TicketPackSelection(self.root, self.console).select(identifier, config.orchestrator, workflow, ask).\n  - plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None), so a `default` plan is today's text.\n  - Also raises SETicketPackRefused (hscaffold.module.ticket.pack.exception), and then no facts file, no planner call, no PLAN.md and no PROGRESS.md are made.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning (existing class):\n- async def plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode\n  - One ticket: TicketPlanning(...).plan(ticket_id, workflow), which asks as above.\n  - Several tickets: each is planned with TicketPlanning(...).plan(ticket_id, workflow, ask=False). No question is asked while tickets plan at once, and an unconfirmed proposal is a warning line. An SETicketPackRefused of one ticket is handled as the private _write handles the other errors of a ticket's plan today.\nUsed: hscaffold.module.ticket.pack.selection.selection.TicketPackSelection.select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack; WorkflowPackChoice.DEFAULT = \"default\" (hscaffold.engine.orchestrator.pack.choice.choice); TicketPlanFile.write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None and TicketPlanFile.workflow(self) -> Optional[Tuple[str, str]] (hscaffold.module.ticket.plan.document.document); the sizes S -> quick and L -> thorough of the workflow-proposal section of conf/app.yaml, read from the ticket's size in ticket-graph.json.",
    "done_when": "`uv run pytest tests/module/ticket/plan -n 2`, `uv run pytest tests/module/ticket/group -n 2` and `uv run pytest tests/module/ticket/pack -n 2` pass, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check` and `uv run mypy` on the two files report nothing.",
    "interface": "hscaffold.module.ticket.plan.planning.TicketPlanning (existing class):\n- async def plan(self, ticket_id: str, workflow: Optional[str] = None, ask: bool = True) -> ExitCode\n  - The order is today's up to and including the plan already there. An approved plan raises SETicketPlanApproved. A plan awaiting approval is shown and SUCCESS is returned with its pack unchanged; when `workflow` names another pack than the one TicketPlanFile.workflow() records (\"default\" when none), one WARNING console line says the plan keeps its pack, and the plan is not replaced.\n  - Then, before PlannerFacts.write and the planner: pack = TicketPackSelection(self.root, self.console).select(identifier, config.orchestrator, workflow, ask).\n  - plan.write(row.title, tasks, pack if pack.name != WorkflowPackChoice.DEFAULT else None), so a `default` plan is today's text.\n  - Also raises SETicketPackRefused (hscaffold.module.ticket.pack.exception), and then no facts file, no planner call, no PLAN.md and no PROGRESS.md are made.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning (existing class):\n- async def plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode\n  - One ticket: TicketPlanning(...).plan(ticket_id, workflow), which asks as above.\n  - Several tickets: each is planned with TicketPlanning(...).plan(ticket_id, workflow, ask=False). No question is asked while tickets plan at once, and an unconfirmed proposal is a warning line. An SETicketPackRefused of one ticket is handled as the private _write handles the other errors of a ticket's plan today.\nUsed: hscaffold.module.ticket.pack.selection.selection.TicketPackSelection.select(self, ticket_id: str, config: Optional[OrchestratorConfig], named: Optional[str] = None, ask: bool = True) -> WorkflowPack; WorkflowPackChoice.DEFAULT = \"default\" (hscaffold.engine.orchestrator.pack.choice.choice); TicketPlanFile.write(self, title: str, tasks: List[PlanTask], pack: Optional[WorkflowPack] = None) -> None and TicketPlanFile.workflow(self) -> Optional[Tuple[str, str]] (hscaffold.module.ticket.plan.document.document); the sizes S -> quick and L -> thorough of the workflow-proposal section of conf/app.yaml, read from the ticket's size in ticket-graph.json.",
    "wave": 5
  },
  {
    "id": "K15",
    "title": "The --workflow option of hscaffold ticket plan",
    "agent": "implementer",
    "depends_on": [
      "K07",
      "K14"
    ],
    "files": [
      "src/hscaffold/command/ticket/ticket.py"
    ],
    "brief": "Add the `--workflow` option to `TicketCommand.plan_ticket` in src/hscaffold/command/ticket/ticket.py, as the interface says. The specifications are UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md: trigger and \"Commands and configuration\", `hscaffold ticket plan <ID> [--workflow <pack>]`) and BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md).\n\n- The command holds no logic (no branch, loop, try, with or comprehension), per the Harness-Scaffold section of AGENT.md: it only passes `workflow` to TicketGroupPlanning.plan.\n- Add WORKFLOW_HELP to the ClassVars and to the class docstring's Attributes, and `workflow` to the method's Args.\n- Leave the other commands and their registration unchanged, apart from what typer needs for the new option.\n- The tests in tests/command/ticket/ must pass unchanged.\n\nInterface (the tests and the code meet on it): hscaffold.command.ticket.ticket.TicketCommand (existing class):\n- WORKFLOW_HELP: ClassVar[str] = \"Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given.\", listed under Attributes.\n- def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option(\"--workflow\", help=TicketCommand.WORKFLOW_HELP)] = None) -> None: calls asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs, workflow)), then self._leave(ctx, code). It holds no logic.\n- `hscaffold ticket plan <ID> --workflow <pack>`. An SETicketPackRefused ends the command as any SEError of the planning does today: its cause, naming the pack, and its action are printed, with a non-zero exit code.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning.plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode.",
    "done_when": "`uv run pytest tests/command/ticket -n 2` passes, `uv run pytest tests/convention -n 2` passes, and `uv run ruff check src/hscaffold/command/ticket/ticket.py` and `uv run mypy src/hscaffold/command/ticket/ticket.py` report nothing.",
    "interface": "hscaffold.command.ticket.ticket.TicketCommand (existing class):\n- WORKFLOW_HELP: ClassVar[str] = \"Workflow pack to plan with, such as quick or thorough, proposed from the ticket's size when not given.\", listed under Attributes.\n- def plan_ticket(self, ctx: typer.Context, refs: Annotated[List[str], typer.Argument(metavar=\"REFS\", help=TicketCommand.REFS_HELP)], workflow: Annotated[Optional[str], typer.Option(\"--workflow\", help=TicketCommand.WORKFLOW_HELP)] = None) -> None: calls asyncio.run(TicketGroupPlanning(self._roots().project).plan(refs, workflow)), then self._leave(ctx, code). It holds no logic.\n- `hscaffold ticket plan <ID> --workflow <pack>`. An SETicketPackRefused ends the command as any SEError of the planning does today: its cause, naming the pack, and its action are printed, with a non-zero exit code.\nhscaffold.module.ticket.group.planning.planning.TicketGroupPlanning.plan(self, refs: Sequence[str], workflow: Optional[str] = None) -> ExitCode.",
    "wave": 6
  },
  {
    "id": "K16",
    "title": "README of the ticket module: the workflow pack of a ticket",
    "agent": "doc-writer",
    "depends_on": [
      "K10",
      "K11",
      "K12",
      "K13",
      "K14",
      "K15"
    ],
    "files": [
      "src/hscaffold/module/ticket/README.md"
    ],
    "brief": "Update src/hscaffold/module/ticket/README.md for the new `pack/` package and the changes to the roadmap reader, the plan file and the planning. Cover:\n- WorkflowPackProposal: the size from ticket-graph.json mapped by the `workflow-proposal` catalogue;\n- TicketPackSelection: a named pack, a proposal asked with the recommended option first, the warning with no terminal, the refusals, and the pack recorded by a plan;\n- the `**Workflow:**` line of PLAN.md and the line of the plan view;\n- `--workflow` on `hscaffold ticket plan`;\n- `default` staying today's plan.\n\nFollow the `readme` skill (.claude/skills/readme/): the root README's shape, prose on how it works, and the Mermaid diagram, updated with the flowchart of UC-F5-12. Do not draw or change any `.graphify/` folder (TKT-29). Link UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), S-F5-02 (docs/specs/02-functional/f05-tickets/screens/s-f5-02-plan-view.md) and D43 (docs/specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) by relative links from the README. Write in plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/module/ticket` prints nothing.",
    "interface": "",
    "wave": 7
  },
  {
    "id": "K18",
    "title": "README of command: the --workflow option of ticket plan",
    "agent": "doc-writer",
    "depends_on": [
      "K15"
    ],
    "files": [
      "src/hscaffold/command/README.md"
    ],
    "brief": "Update src/hscaffold/command/README.md for the new `--workflow <pack>` option of `hscaffold ticket plan <ID>` (src/hscaffold/command/ticket/ticket.py, K15). Describe:\n- the option names the workflow pack the ticket is planned with, such as `quick` or `thorough`;\n- without it, the pack is proposed from the ticket's size and asked for in a terminal, the recommended option first, and a ticket keeps `default` (or the pack `orchestrator.workflow` pins) unless the person confirms;\n- a named pack that is missing or fails its check ends the command with a message naming the pack and a non-zero exit code, and nothing is planned;\n- the command class holds no logic and only passes the option to TicketGroupPlanning.plan.\n\nThis file is held by T8.07 (committed on feature/tickets, not merged). TKT-29 and check_plan.py ask that the README of a folder the plan changes be owned, so this ticket waits for T8.07 on this file (TKT-16). Change only the parts about `ticket plan`, and keep T8.07's text intact.\n\nFollow the `readme` skill (.claude/skills/readme/), and do not draw or change any `.graphify/` folder (TKT-29). Link UC-F5-12 (docs/specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md), BR-F5-12 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), BR-F5-13 (docs/specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md) and REQ-T06-15 (docs/specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md) by relative links. Write in plain British English, with no em dash.",
    "done_when": "`python3 .claude/scripts/docs/readmes.py check --folder src/hscaffold/command` prints nothing.",
    "interface": "",
    "wave": 7
  }
]
```

</details>
