🏠 [Harness-Scaffold specifications](../../../README.md) › 🎯 [Vision](../../README.md) › 🛣️ [Roadmap](../README.md) › 🗓️ [Phases](README.md) › 🛣️ P10: SimpleERP on Harness-Scaffold

# 🛣️ P10: SimpleERP on Harness-Scaffold

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items. The seamless move, with SimpleERP's specifications and its open tickets, was decided by the owner on 2027-01-01 ([D69](../../../06-decisions/product/d69-a-seamless-move-of-simpleerp-onto-the-engine.md))

**Built:** ⬜ not yet: `specs.sync`, `specs.templates`

> [!NOTE]
> P10 moves SimpleERP onto Harness-Scaffold, as [D26](../../../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md) decides: its harness is described in `harness.yaml` and overrides, adopted and reviewed, `erp_harness` is replaced by the engine with its redundant code removed, its QA fleet moves onto [F8](../../../02-functional/f08-qa-persona-fleet/README.md), and a real SimpleERP ticket runs end to end on the engine.
> The move is seamless ([D69](../../../06-decisions/product/d69-a-seamless-move-of-simpleerp-onto-the-engine.md)): its open tickets go on from the step they reached, and its specifications become what they would have been had SimpleERP started with Harness-Scaffold, their IDs kept.
> It builds no new capability of the engine: a gap the migration finds is a ticket of an earlier phase, or a new ticket on the roadmap decided with the owner. This is the last phase.

## <a id="goal"></a>🎯 Goal

At the end of P10, a [team lead](../../../01-users/personas/u01-team-lead.md) of SimpleERP and its [developers](../../../01-users/personas/u02-developer.md) plan, run and merge tickets with `hscaffold` instead of `erp_harness`, and the repository holds no second copy of what the engine does:

- **SimpleERP's harness described by configuration.** What is generic is in the engine, what is SimpleERP's own (its TKT rules, its roadmap, its agents' instructions, its layout checks) is in `harness.yaml` and the overrides folder ([D1](../../../06-decisions/vision/d1-engine-plus-generated-configuration.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).
- **Adopted by its own command.** `hscaffold adopt` runs on SimpleERP and its proposed rules are reviewed, as a proof that the extraction reads a real, large harness ([F2](../../../02-functional/f02-project-adoption/README.md)).
- **`erp_harness` gone.** The generic Python of SimpleERP's harness is deleted, not kept beside the engine, and every check, hook and workflow that called it calls the engine ([D26](../../../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)).
- **Its open tickets carried over.** No ticket is closed, planned, approved or built again because of the move: only live runs end first, and new runs pause while the switch merges ([BR-F2-09](../../../02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md), [UC-F2-10](../../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)).
- **Its specifications in the engine's format.** Every page of `docs/specs/` has the folders, sections, icons and navigation the engine writes, with every ID and every sentence kept ([UC-F2-09](../../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md)).
- **Its QA fleet on the module.** `qa/` stops growing on its own, and its phases Q1 to Q11 are built on [F8](../../../02-functional/f08-qa-persona-fleet/README.md) ([D14](../../../06-decisions/product/d14-qa-fleet-module-built-with-it.md)).
- **A real ticket, end to end.** One ticket of SimpleERP's roadmap is opened, planned, approved, run in waves, verified, reviewed and committed with its pull request, by the engine ([F5](../../../02-functional/f05-tickets/README.md)).

## <a id="scope"></a>🧺 Scope

**Capabilities.** All of them, used on a real project: [F1](../../../02-functional/f01-project-setup/README.md) to [F8](../../../02-functional/f08-qa-persona-fleet/README.md), through [T1](../../../03-technical/t01-engine-core/README.md) to [T11](../../../03-technical/t11-documentation/README.md). P10 builds no capability of its own.

**SimpleERP's harness parts, by their real paths.** This is what P10 maps, replaces or keeps.

| Part | Path in SimpleERP | What P10 does with it |
| --- | --- | --- |
| The harness Python | `.claude/scripts/erp_harness/` (packages `checks`, `commands`, `contracts`, `docs`, `github`, `hooks`, `layout`, `markdown`, `models`, `plans`, `repair`, `reports`, `specs`, `team`, `tickets`, `verification`) | Replaced by the engine. What is not generic stays in SimpleERP as a pack or an override (Proposed) |
| Its command files | `.claude/scripts/{contracts,docs,github,layout,repair,reports,team,tickets,verification}/`, each a thin file that runs one command class | Removed, or kept as one-line calls to `hscaffold` where a hook, skill or CI job needs a stable path (Proposed) |
| The CI harness code | `.github/scripts/erp_ci/` and the scripts of `.github/scripts/` | Examined with the same rule. What is the engine's job (the CI pipeline per Git host, [T3](../../../03-technical/t03-git-host-adapters/README.md)) is replaced, what is SimpleERP's own (its images, contract and Helm checks) stays |
| The agents | `.claude/agents/` (13 files: `planner`, `reviewer`, `implementer`, `frontend-implementer`, `test-writer`, `doc-writer`, `explainer`, `scribe`, `runner`, `verifier`, `integrator`, `ticket-writer`, `efficiency-analyst`) | Generated by the Claude Code adapter ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)), with SimpleERP's instructions in overrides |
| The skills | `.claude/skills/` (`board`, `harness-efficiency`, `issue-plan`, `issue-run`, `readme`, `release`, `ticket`) | Generated, with SimpleERP's wording in overrides |
| The workflows | `.claude/workflows/` (`ticket-plan.js`, `ticket-run.js`) | Replaced by the engine's orchestrator ([D13](../../../06-decisions/technical/d13-engine-orchestrator.md)) |
| The hooks | `.claude/hooks/` (`check_touched.py`, `format_edited.py`, `guard_git.py`, `guard_ownership.py`, `guard_role.py`, `formatters.json`, `layer-checks.json`) | Replaced by the hooks of the language packs and the engine ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) |
| The rules | `.claude/rules/tickets.md`, `.claude/rules/enforcement.json` and `docs/harness/rules/tkt-<n>.md` | Kept as SimpleERP's rules, rendered by the engine ([T3.02 of P3](04-p3-rules-and-specifications.md)), each enforcer still existing |
| The harness settings | `.claude/harness.json`, `.claude/github.json`, `.claude/roles.json`, `.claude/settings.json`, `.claude/ci/` | `harness.json`, `github.json` and `roles.json` mapped to `harness.yaml`; `settings.json` and `ci/settings.json` generated as managed keys, SimpleERP's own keys kept beside them ([T13](../../../03-technical/t13-ai-tool-settings-and-hooks/README.md)) |
| The harness tests | `tests/harness/` and `tests/convention/` | The tests of generic behaviour move to the engine's own tests and are deleted here. The convention tests of `AGENT.md` stay, as SimpleERP's own enforcers (Proposed) |
| The specifications | `docs/specs/` (about 13,700 pages), its templates in `docs/specs/_templates/`, and every link to a page in `docs/tickets/`, the documentation and the code | Converted to the engine's format by `hscaffold adopt --specs`, the IDs kept. The kinds the engine has no template for (country rule, journey, component and the others T10.01 finds) get a project template in `specs.templates` ([UC-F2-09](../../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), [BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)) |
| The open tickets | `docs/tickets/<ID>/` and the run state in the Git directory | Carried over by `hscaffold adopt --tickets`, each at the step it reached ([UC-F2-10](../../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)) |
| The board and the pull requests | SimpleERP's GitHub project, its issues, its open pull requests and the checks its branch protection requires | Kept: the same issues and cards, none created twice, and the required checks under the same names, or changed in the branch protection in the same step |
| The QA fleet | `qa/` (`src/qa_orchestrator/`, `contracts/`, `personas/`, `scenarios/`, `catalogue/`, `config/`, `tools/`, `docker/`, `tests/`, `docs/SIMPLEERP-QA-FLEET.md`) | Moved onto the F8 module. What is SimpleERP's own (its personas, its test-environment contract client, its simulators) stays under `qa/` as data and tools |

| Item | What P10 builds | Closed in |
| --- | --- | --- |
| BR-F2-01 to BR-F2-06 ([F2](../../../02-functional/f02-project-adoption/README.md)) | Exercised by the adoption run on SimpleERP | P7, proved in P10 |
| FL-F5-01 to FL-F5-03 ([F5](../../../02-functional/f05-tickets/README.md)) | One real ticket planned and run, then a group of tickets | P5, proved in P10 |
| [📝 UC-F2-09](../../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), [UC-F2-10](../../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md), [BR-F2-09](../../../02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md) ([F2](../../../02-functional/f02-project-adoption/README.md)) | SimpleERP's specifications converted and its open tickets carried over | P9 (T9.79, T9.80), proved in P10 |
| UC-F3-01, UC-F3-02 ([F3](../../../02-functional/f03-harness-lifecycle/README.md)) | SimpleERP's own changes kept as overrides across an upgrade | P1, proved in P10 |
| BR-F7-01 ([F7](../../../02-functional/f07-rules-and-enforcement/README.md)) | Every SimpleERP rule keeps an enforcer that is not only an agent's reading | P3, proved in P10 |
| FL-F8-01 ([F8](../../../02-functional/f08-qa-persona-fleet/README.md)) | A QA run of a SimpleERP release on the module | P8, proved in P10 |
| REQ-T01-06 ([T1](../../../03-technical/t01-engine-core/README.md)) | The engine's code and SimpleERP's follow the same `AGENT.md` ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)) | P0, proved in P10 |

## <a id="epics"></a>🪜 Epics

| ID | Epic | Delivers | Where | Tickets | Parallel tasks for the agents |
| --- | --- | --- | --- | --- | --- |
| E10.1 | Migration | The seven steps that move SimpleERP onto the engine with no stop of its work, from the mapping to a real ticket | SimpleERP's `.claude/`, `docs/specs/`, `harness.yaml`, `docs/harness/rules/`, `.github/scripts/`, `tests/harness/`, `qa/` and `docs/tickets/<ID>/`, and `docs/migration/` and `tests/e2e/simpleerp/ticket/` of Harness-Scaffold (a gap found is a ticket of an earlier phase) | 7: T10.01 to T10.07 | The inventory of each harness part; the `harness.yaml` and overrides; the rehearsal on a copy; the deletion of what the engine replaces; the conversion of the specifications; the move of the QA fleet; the end-to-end run |

**Total: 1 epic, 7 tickets.**

## <a id="sprints"></a>🗓️ Sprint plan

A sprint groups tickets for reading, with no fixed length or dates. A ticket starts as soon as its own prerequisites (the ticket graph) are merged and the start rule allows it, as many at once as possible, under the team's cap ([D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md), [D33](../../../06-decisions/product/d33-as-many-tickets-at-once-as-allowed.md)). Sprint numbers continue across the whole roadmap: P10 holds S40.

| Sprint | Tickets | Sprint goal | What can be shown |
| --- | --- | --- | --- |
| [🗓️ S40](#s40) | T10.01 SimpleERP's harness mapped to `harness.yaml` and overrides · T10.02 Adoption run on SimpleERP and its review · T10.03 `erp_harness` replaced by the engine, its redundant code removed · T10.04 QA fleet of SimpleERP moved onto F8 · T10.05 A real SimpleERP ticket run end to end on the engine · T10.06 SimpleERP's specifications converted to the engine's format · T10.07 The switch rehearsed on a copy, every open ticket carried over | SimpleERP on the engine | The [demo](#demo) of this page |

**Total: 7 tickets** (S40 7). T10.01, T10.02 and T10.04 start together once 1.0.0 is published (T9.70). T10.07 waits for the first two, T10.03 for T10.07, T10.06 for T10.03, and T10.05 for T10.06, so that the real ticket proves the whole move (the prerequisites of the ticket graph, [D48](../../../06-decisions/product/d48-each-ticket-names-its-real-prerequisites.md)).

### <a id="s40"></a>S40: SimpleERP on the engine

| Ticket | Delivers | Where | Done when |
| --- | --- | --- | --- |
| T10.01 SimpleERP's harness mapped to `harness.yaml` and overrides | An inventory of every part of the table above, each marked generic (the engine does it), configuration (`harness.yaml`), override (SimpleERP's wording or rule) or SimpleERP's own (kept). The `harness.yaml` of SimpleERP and its overrides folder, written to reproduce today's harness, in the SimpleERP repository (the location is Proposed). The page kinds of `docs/specs/` and the section map of each, for T10.06, and the command each of today's commands becomes, are in the inventory too. A generic behaviour the engine lacks is a gap, listed, and raised with the owner as a ticket of an earlier phase before T10.03 starts. | SimpleERP: `.claude/harness.json`, `.claude/github.json`, `.claude/roles.json`, `.claude/settings.json`, `harness.yaml`. Harness-Scaffold: `docs/migration/` (Proposed) | `hscaffold init --config harness.yaml` in an empty folder generates files whose `hscaffold doctor` passes. Every part of the table has a verdict, and no verdict is "unknown". Every page kind of `docs/specs/` has a template, and each command a developer of SimpleERP types today has its engine command. The gap list is empty, or each gap has a ticket. |
| T10.02 Adoption run on SimpleERP and its review | `hscaffold adopt` run on SimpleERP as it is, its proposed rules reviewed against the TKT rules, `AGENT.md` and the convention tests, and the differences recorded ([F2](../../../02-functional/f02-project-adoption/README.md), [D11](../../../06-decisions/product/d11-adopt-extracts-from-four-sources.md)). SimpleERP's confirmed rules and enforcers are the reference the migration is checked against. | SimpleERP: `docs/harness/rules/`, `.claude/rules/`. A gap found is a ticket of an earlier phase | The adoption report lists every rule of `.claude/rules/tickets.md` with its source and its enforcer from `.claude/rules/enforcement.json`. A TKT rule the extraction missed is a gap with a ticket. No existing file is changed without a backup. |
| T10.03 `erp_harness` replaced by the engine, its redundant code removed | The engine installed in SimpleERP at a pinned version, the hooks, skills, agents and workflows regenerated by the adapter, the CI jobs and the `.github/scripts/` that duplicated the engine removed, and `.claude/scripts/erp_harness/` with its command files and `tests/harness/` deleted ([D26](../../../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md)). Nothing generic stays in two places. The switch follows the procedure T10.07 rehearsed: new runs pause, the live ones end, `hscaffold adopt --tickets` carries every open ticket over in the same pull request, and new runs start again once it is merged ([BR-F2-09](../../../02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)). The format checks of `specs.checks`, and `specs.sync`, stay off until T10.06, so that no ticket fails on a page it did not write. | SimpleERP: `.claude/scripts/`, `.claude/hooks/`, `.claude/workflows/`, `.claude/agents/`, `.claude/skills/`, `.github/scripts/`, `tests/harness/` | A search of SimpleERP for `erp_harness` and for `erp_ci` finds nothing outside the history. `hscaffold doctor` passes. `uv run pytest tests/convention -n 2` and the CI of SimpleERP pass. Every enforcer named in `.claude/rules/enforcement.json` still exists, checked by the engine's rules check ([BR-F7-01](../../../02-functional/f07-rules-and-enforcement/README.md)). Every ticket open before the switch is open after it, in the same state, and its next command succeeds. The board has the same issues and cards, and the open pull requests still merge. The length of the pause is recorded. |
| T10.04 QA fleet of SimpleERP moved onto F8 | SimpleERP's `qa/` rebuilt on the F8 module: its seven contracts replaced by the module's, its orchestrator, isolation and verdict code deleted from `qa/src/qa_orchestrator/`, and what is SimpleERP's own kept as data and tools: its personas, rules and scenarios, its test-environment contract client and its simulators. Its phases Q1 to Q11 continue on the module ([D14](../../../06-decisions/product/d14-qa-fleet-module-built-with-it.md)). | SimpleERP: `qa/`. A gap found in the module is a ticket of P8 | `hscaffold qa` runs SimpleERP's QA for one release against its test environment (or the stub of `qa/tools/qa_tools/`). The contracts of `qa/contracts/` that the module defines are gone from `qa/`. `qa/` holds no orchestrator, isolation or verdict code of its own. |
| T10.05 A real SimpleERP ticket run end to end on the engine | One ticket of SimpleERP's roadmap, chosen with the owner, opened, planned, approved by a person, run in waves in worktrees through the Claude Code adapter, verified by the done check, reviewed, its code reviewed by the person, then committed once with its pull request, all by the engine ([F5](../../../02-functional/f05-tickets/README.md), SimpleERP's TKT-18). The run's timings, tokens and efficiency report are compared with a ticket of the same size run by `erp_harness` (Proposed). A second ticket, planned and approved before the switch, is run to its merge, with no new plan and no new approval ([BR-F2-09](../../../02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)). | SimpleERP: `docs/tickets/<ID>/`. Harness-Scaffold: `tests/e2e/simpleerp/ticket/` (Proposed) | The pull request of the ticket is merged by `automerge` once CI passes, with one commit holding only the ticket's files. `PROGRESS.md` holds the timings and tokens of the run. No file of `erp_harness` was used, and no step was done by hand outside the person's approvals. The carried-over ticket is merged too, on the approval it had before the switch. |
| T10.06 SimpleERP's specifications converted to the engine's format | `hscaffold adopt --specs` run on `docs/specs/` ([UC-F2-09](../../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md)), in parts the person can review (Proposed: one folder at a time, in one branch), with the project templates and the section map of T10.01. Every link to a moved page rewritten, those of the open tickets' `TICKET.md` and `PLAN.md` included, their approvals kept. Then every check of `specs.checks`, and `specs.sync`, switched on. A ticket in flight that changed a page in the old format is converted when it finishes, by the same command, in its own change. A section the source does not fill is listed for the owner, never invented. | SimpleERP: `docs/specs/`, `harness.yaml`, and the links to its pages in `docs/`, the code and the tests | `hscaffold spec check` passes on the whole of `docs/specs/`. The set of IDs before and after is the same, and every sentence, table row and diagram is kept. No link of the repository leads to an old path. A page `hscaffold spec new` creates beside a converted one of its kind has the same sections, in the same order. No open ticket lost its approval. SimpleERP's CI passes. |
| T10.07 The switch rehearsed on a copy, every open ticket carried over | The whole switch run on a copy of the SimpleERP repository, with no effect on the real one: the install of T10.03, `hscaffold adopt --tickets` on every ticket open that day ([UC-F2-10](../../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)), the conversion of the specifications as a dry run, and the way back. The written procedure of the switch: who does what, when new runs pause and start again, what the team is told, and how to revert. The real board and pull requests are only read. | Harness-Scaffold: `docs/migration/` (Proposed). SimpleERP: none, the work is on a copy | The report lists every open ticket with its state before, its state after and its next command, and none is lost or sent back a step. In the copy, one ticket of each state present goes on with the engine. Reverting the switch in the copy gives back a working `erp_harness` with its tickets. The length of the pause is measured. The owner approved the procedure. |

## <a id="demo"></a>📽️ Demo

A [team lead](../../../01-users/personas/u01-team-lead.md) of SimpleERP shows, in its repository:

1. **The mapping.** `harness.yaml` and the overrides folder, and the table of the inventory with a verdict for each part.
2. **The adoption report.** `hscaffold adopt` lists SimpleERP's rules with their sources and enforcers, each TKT rule present.
3. **The tickets go on.** A ticket approved before the switch runs after it, with its plan and its approval, and the board shows the same cards.
4. **The specifications.** A use case, a country rule and a decision are shown before and after: the same ID and text, in the engine's format, and `hscaffold spec check` passes.
5. **Nothing left behind.** A search for `erp_harness` finds nothing, `.claude/scripts/erp_harness/` and `tests/harness/` are gone, and `hscaffold doctor` passes.
6. **The same rules.** `uv run pytest tests/convention -n 2` and the SimpleERP CI pass, and the rules check names every enforcer.
7. **The QA fleet.** `hscaffold qa` runs for one SimpleERP release and prints its verdicts and filed bugs.
8. **A real ticket.** A [developer](../../../01-users/personas/u02-developer.md) plans the chosen ticket, approves the plan, follows the two-minute progress reports, reviews the code, and the pull request merges after CI. The report shows the timings and tokens.

## <a id="exit"></a>🚪 Exit criteria

**Migration**

- [ ] Every part of SimpleERP's harness has a verdict, and `harness.yaml` with the overrides reproduces what is kept.
- [ ] `hscaffold doctor` passes in SimpleERP, and `hscaffold upgrade` keeps its overrides.
- [ ] SimpleERP's `.claude/` is entirely set up by the engine: every file in it is managed or a listed exception (`settings.local.json`, `worktrees/`), and `hscaffold doctor` lists none other ([REQ-T13-08](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md)).
- [ ] `hscaffold adopt` on SimpleERP lists every rule of `.claude/rules/tickets.md` with its enforcer.

**Ongoing tickets**

- [ ] Every ticket open before the switch went on from the step it had reached, and none was closed, planned, approved or built again because of the move ([BR-F2-09](../../../02-functional/f02-project-adoption/business-rules/br-f2-09-moving-onto-the-engine-never-restarts-a-ticket.md)).
- [ ] The only effect on the team was the pause in new runs, its length recorded, and the switch was rehearsed on a copy first, its way back included.
- [ ] The board has the same issues and cards as before, and the pull requests open at the switch were merged or are still mergeable.

**Specifications**

- [ ] `hscaffold spec check` passes on SimpleERP's whole `docs/specs/` with every check on ([UC-F2-09](../../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md)).
- [ ] Every ID and every sentence of the specifications is kept, no link leads to an old path, and the sections left to specify are listed for the owner.

**No redundancy**

- [ ] `.claude/scripts/erp_harness/`, its command files and `tests/harness/` are deleted, and a search for `erp_harness` and `erp_ci` finds nothing.
- [ ] No generic code of the harness is in SimpleERP and in the engine at once.
- [ ] `qa/` holds no orchestrator, isolation or verdict code of its own, and its phases Q1 to Q11 are built on F8.

**Rules and CI**

- [ ] Every enforcer named in `.claude/rules/enforcement.json` exists ([BR-F7-01](../../../02-functional/f07-rules-and-enforcement/README.md)).
- [ ] The SimpleERP CI passes on the migration commit, and its convention tests pass.

**A real ticket**

- [ ] One ticket approved before the switch was merged by the engine, with no new plan and no new approval.
- [ ] One SimpleERP ticket was planned, run, verified, reviewed and merged by the engine, with one commit and its `PROGRESS.md` timings.
- [ ] The migration leaves no open gap without a ticket.

## <a id="dependencies"></a>⛓️ Dependencies

**Previous phases.** P9: the 1.0 release SimpleERP installs, and, through it, P0 to P8. T10.02 needs P7, T10.04 needs P8, T10.06 needs the converter of T9.79, T10.07 and T10.03 need the carry-over of T9.80, and T10.05 needs P5 and P6. SimpleERP's harness and its specifications are read through profiles of their own, written in this phase for T10.07 and T10.06, since P9 ships only the engine's own formats and the public ones as built-in profiles ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md), Proposed). P9 proves the engine on neutral sample projects only: checking it on SimpleERP itself, its harness, its specifications and its tickets, is part of this phase.

**Decisions.** [D26](../../../06-decisions/vision/d26-simpleerp-moves-onto-the-engine.md), [D1](../../../06-decisions/vision/d1-engine-plus-generated-configuration.md), [D14](../../../06-decisions/product/d14-qa-fleet-module-built-with-it.md), [D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md), [D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D69](../../../06-decisions/product/d69-a-seamless-move-of-simpleerp-onto-the-engine.md).

**Decided:** [D34](../../../06-decisions/technical/d34-bootstrap-harness-copied-from-simpleerp.md) (the bootstrap harness of Harness-Scaffold, replaced by the engine after P5, so the same step is done on this repository). **Open questions.** [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (SimpleERP mixes Python and TypeScript), [Q10](../../../07-questions/q10-hooks-on-windows.md), [Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md).

**What P10 hands on.** Nothing: it is the last phase. What it leaves is the proof that the engine runs a real project, and the list of any gap found, as tickets for a later release.

## <a id="risks"></a>🎲 Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| The engine lacks something `erp_harness` does | Deleting `erp_harness` loses a behaviour | T10.01 lists the gaps before anything is deleted, and T10.03 starts only when each has a ticket done |
| The switch meets tickets in flight | Half-applied changes on `feature/tickets`, or work lost | No run is live during the switch, `hscaffold adopt --tickets` refuses otherwise, the uncommitted code of a ticket is never touched, and the switch is on its own branch, rehearsed on a copy by T10.07 ([UC-F2-10](../../../02-functional/f02-project-adoption/use-cases/uc-f2-10-carry-the-open-tickets-of-another-harness-over.md)) |
| A long run delays the switch | New runs pause for longer than planned | The pause starts only when the pull request of the switch is ready. A run may be stopped by the person and resumed by the engine at its next wave |
| The conversion loses or changes a specification | A ticket builds the wrong thing | A script converts, never an agent; it compares the source with the result and writes nothing if a sentence or an ID is missing ([UC-F2-09](../../../02-functional/f02-project-adoption/use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md)) |
| A branch brings a page in the old format after the conversion | The specification check fails on work that was right | The same command converts that page in the branch, with the same map |
| A required check of a pull request changes its name | Every open pull request waits for a check that never comes | The names are kept, or changed in the branch protection in the same step, and T10.07 lists them |
| The switch fails once merged | The team cannot run its tickets | It is one pull request, and its revert is rehearsed by T10.07. The backups of the tickets are kept until the first ticket of the engine is merged |
| A SimpleERP rule loses its enforcer | A rule becomes an agent's reading only | The rules check of [BR-F7-01](../../../02-functional/f07-rules-and-enforcement/README.md) runs before and after, and the adoption report is the reference |
| Redundant code stays in both places | Two copies drift, which the owner has refused | The search for `erp_harness` and `erp_ci`, and the exit criterion that no generic code is in both |
| SimpleERP's AGPL-3.0 meets the engine's Apache-2.0 | A licence mistake | The engine is a dependency under its own licence ([D8](../../../06-decisions/vision/d8-apache-2-licence.md)), and SimpleERP's code is not copied into the engine without a licence check (Proposed) |
| The QA fleet of SimpleERP is behind its design | The move has little to move | `qa/` is at its bootstrap phase, so the move is mostly deleting code the module now holds, and keeping SimpleERP's own data |
| The real ticket exposes a defect late | 1.0 is already out | The defect is a ticket of the next release, and the ticket chosen is small and agreed with the owner |

---

⬅️ [P9: Distribution, documentation and 1.0](10-p9-distribution-and-documentation.md) · ⬆️ [Up](README.md)
