# 🎫 T5.15: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A pack must not be able to remove the person's controls ([BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)) and names no provider, tool or model ([BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
- Step kinds are code and a workflow pack is data ([D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md)).
- Every new key is optional and defaults to today's behaviour ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)), and tests that passed before pass unchanged ([NFR-MAINT-10](../../specs/05-non-functional/maintainability.md#measure)).
- Code is layered and models sit under `model/` mirroring the layers ([D54](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)); data lives in `conf/` ([D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
- Data names are kebab-case (D38), and models refuse unknown keys (the Pydantic rules of [`AGENT.md`](../../../AGENT.md)).
- Routing behaviour, further packs and the workflow commands are out of scope ([TICKET.md](TICKET.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How the schema keeps the person's controls | No key can turn a control off, and `validate_pack` checks the order of the steps | Refuse unknown keys only | The rules are positional and must be extended for each new way round them |
| [📜 D2](#d2) | How planner and reviewer steps stay read-only | Refuse the write tools on their steps; count an explainer with a write tool as a change | Count any agent step with a write tool as work | The rule judges only the tools a pack declares |
| [📜 D3](#d3) | Which step kinds exist | The six kinds of the specifications | The roadmap row's words: plan, claim, run, check, review, finish | The roadmap's words survive only as stages of the `default` pack |
| [📜 D4](#d4) | Where the shipped `default` pack lives | A `workflow-pack` section of `app.yaml`, with a folder of files as an option of the reader | A file of its own for the pack | A section in a file of about eight thousand lines |
| [📜 D5](#d5) | Which limits the `default` pack writes | Only limits that the specifications or today's code state | Write every field of every step | Unwritten fields leave their meaning to whoever performs the step |
| [📜 D6](#d6) | How a step is carried out | An abstract `StepPerformer` per kind, given to the run; no real performer yet | Turn the ticket flows of `module/ticket` into performers now | The pack does not yet drive any real ticket |
| [📜 D7](#d7) | How the two new keys are dumped | Leave `workflow` and `routing` out of a dump while they are `None` | Dump them as `null` | A custom serialiser in one section model |
| [📜 D8](#d8) | How far `routing` is checked | Shape only: agent kinds as keys, kebab-case tool names as values | Check each tool against `ai-tools` now | A routing to a tool the project does not have is accepted |
| [📜 D9](#d9) | Where an unknown kind is refused | The reader asks the registry before the model validates | Rely on the step model's own validator | The kind is checked twice |
| [📜 D10](#d10) | Where the pack models live | `model/engine/orchestrator/pack/` | `model/workflow/`, as the roadmap row says | A deeper path |
| [📜 D11](#d11) | How the models README states the controls | Item 6 mirrors `validate_pack`, refusal by refusal | Keep the older summary and add only the read-only rule | A longer item that must follow the code |

## <a id="d1"></a>📜 D1: How the schema keeps the person's controls

**Chosen:** No key can turn a control off, and `validate_pack` checks the order of the steps · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/pack.py:162`](../../../src/hscaffold/model/engine/orchestrator/pack/pack.py#L162) · **Source:** plan (K02, K11), tightened after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ No control key (`extra="forbid"`) and order rules in the model | Meets [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md): a pack can add a check but not drop a required step; refused at load, before any step runs | About sixty lines of positional rules; round 1 of the review found valid packs that still got round them |
| Refuse unknown keys only | Much smaller model | A pack could simply leave out the stop or gate steps, which fails acceptance criterion 6 of [TICKET.md](TICKET.md) |
| Keys such as `approve`, with `false` refused | Each control would be named in the pack | A key that may only hold one value expresses nothing, and [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) asks that the schema cannot express the removal |

**Trade-off:** The credit check, the machine's limits and the verified assignee have no step and no key: they stay in the engine's code, as the plan records. `max-agents` of a step has no upper bound in the model.

**Revisit when:** a new step kind or agent kind is added: each must be classed as work, change or neither.

## <a id="d2"></a>📜 D2: How planner and reviewer steps stay read-only

**Chosen:** Refuse the write tools on their steps; count an explainer with a write tool as a change · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/pack.py:188-194`](../../../src/hscaffold/model/engine/orchestrator/pack/pack.py#L188-L194) · **Source:** reviewer (round 1 finding), K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse `edit`, `write` and `shell` on planner and reviewer steps | Closes the loophole wherever the step sits, and keeps a reader unable to change a file ([BR-F5-10](../../specs/02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)) | An empty `tools` list passes, and nothing reads `tools` at run time yet |
| Count any agent step with write tools as work | One rule for every agent kind, named as an option by the review | Would accept a writing planner or reviewer provided the gates are placed well, so they would no longer be read-only |

**Trade-off:** For the explainer, which legitimately writes documents, a write tool is allowed but then needs a gate after it ([`src/hscaffold/model/engine/orchestrator/pack/pack.py:213-224`](../../../src/hscaffold/model/engine/orchestrator/pack/pack.py#L213-L224)).

**Revisit when:** the performers are wired to the real run: an empty list must then mean read-only tools.

## <a id="d3"></a>📜 D3: Which step kinds exist

**Chosen:** The six kinds of the specifications · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/enums.py:8`](../../../src/hscaffold/model/engine/orchestrator/pack/enums.py#L8) · **Source:** plan assumption (K01, K09)

| Option | For | Against |
| --- | --- | --- |
| ✅ run-agent, run-command, integrate-handoffs, run-gate, stop-for-person, commit-and-publish | Stated by [REQ-T06-14](../../specs/03-technical/t06-orchestrator/requirements/req-t06-14-the-engine-runs-versioned-workflow-packs.md), [D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md) and I-T06-01; each kind is a distinct thing the code does | Differs from the roadmap row |
| The roadmap's six words | Read as the flow of a ticket | They name stages, not mechanisms, and the specifications outrank the row |
| Commit and publish as two kinds | Finer control in a pack | Today's finish makes the commit and opens the pull request in one step, as the plan records |

**Trade-off:** The owner is still to confirm the reading of the roadmap row (stated in [TICKET.md](TICKET.md)).

**Revisit when:** the owner confirms otherwise, or a pack needs to publish apart from committing.

## <a id="d4"></a>📜 D4: Where the shipped `default` pack lives

**Chosen:** A `workflow-pack` section of `app.yaml`, with a folder of files as an option of the reader · **Where:** [`src/hscaffold/conf/app.yaml:8002-8018`](../../../src/hscaffold/conf/app.yaml#L8002-L8018) · **Source:** plan (K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ Section `workflow-pack.default` of `app.yaml` | [D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) keeps the engine's catalogues in one file | `app.yaml` grows with each pack, and other tickets that hold the file make this one wait |
| A separate `default.yaml` | Easier to read and to copy | Goes against [D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) |

**Trade-off:** The reader can also read `<name>.yaml` from a folder it is given ([`src/hscaffold/engine/orchestrator/pack/file/file.py:96`](../../../src/hscaffold/engine/orchestrator/pack/file/file.py#L96)). Nothing in `src/` passes a folder yet; the reason for building it now is an open point.

**Revisit when:** a later ticket ships more packs or lets a project write its own.

## <a id="d5"></a>📜 D5: Which limits the `default` pack writes

**Chosen:** Only limits that the specifications or today's code state · **Where:** [`src/hscaffold/conf/app.yaml:8009-8018`](../../../src/hscaffold/conf/app.yaml#L8009-L8018) · **Source:** plan (K16)

| Option | For | Against |
| --- | --- | --- |
| ✅ Planner strong, high, 40 turns; 8 agents; 2 rounds; today's tiers | Nothing invented (TKT-8) and behaviour stays today's ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)) | No `timeout-s`, `tools` or `capabilities` are written; the parity test still writes three values by hand ([`tests/engine/orchestrator/pack/default/test_parity.py:24-27`](../../../tests/engine/orchestrator/pack/default/test_parity.py#L24-L27)) |
| Fill in timeouts and tool lists | The read-only rule would have real lists to judge | No source states the values |

**Trade-off:** The pack's `engine` range is `>=0.1`, with no upper bound, since none is stated.

**Revisit when:** performers are wired and need tools and timeouts from the pack.

## <a id="d6"></a>📜 D6: How a step is carried out

**Chosen:** An abstract `StepPerformer` per kind, given to the run; no real performer yet · **Where:** [`src/hscaffold/engine/orchestrator/pack/run/run.py:25`](../../../src/hscaffold/engine/orchestrator/pack/run/run.py#L25) · **Source:** plan (K07, K15)

| Option | For | Against |
| --- | --- | --- |
| ✅ Performers injected into `WorkflowPackRun` | The module's ticket code is untouched, so its tests pass unchanged ([NFR-MAINT-10](../../specs/05-non-functional/maintainability.md#measure)); the engine does not import the module layer above it | Acceptance criteria 3 and 5 are shown with stand-ins only |
| Wire today's flows as performers | The `default` pack would be what actually runs | Changes the code of T5.06 to T5.10; the plan leaves it to a later ticket, for the owner to confirm |

**Trade-off:** The data and the run exist before anything uses them.

**Revisit when:** the ticket that runs a ticket through a pack is planned.

## <a id="d7"></a>📜 D7: How the two new keys are dumped

**Chosen:** Leave `workflow` and `routing` out of a dump while they are `None` · **Where:** [`src/hscaffold/model/core/config/orchestrator/config.py:254-265`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L254-L265) · **Source:** read from the diff, noted by the review

| Option | For | Against |
| --- | --- | --- |
| ✅ A wrap `model_serializer` that drops the two unset keys | Existing `harness.yaml` dumps stay as they were ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md), [NFR-MAINT-10](../../specs/05-non-functional/maintainability.md#measure)) | The names of the two keys are repeated in the serialiser |
| Plain dump | No extra code | Every project's dump would gain two keys it never wrote |

**Trade-off:** A little special code for unchanged output.

**Revisit when:** more optional keys need the same, so that the rule belongs in the base section class.

## <a id="d8"></a>📜 D8: How far `routing` is checked

**Chosen:** Shape only: agent kinds as keys, kebab-case tool names as values · **Where:** [`src/hscaffold/model/core/config/orchestrator/config.py:221-252`](../../../src/hscaffold/model/core/config/orchestrator/config.py#L221-L252) · **Source:** plan (K03, K10)

| Option | For | Against |
| --- | --- | --- |
| ✅ Shape only | The behaviour and that check belong to T5.20, which [TICKET.md](TICKET.md) puts out of scope | Such a mistake is found later |
| Cross-check with `ai-tools` | Fails early | Needs a rule between two sections that T5.20 is to define |

**Trade-off:** Early failure for staying within the ticket.

**Revisit when:** T5.20 is built.

## <a id="d9"></a>📜 D9: Where an unknown kind is refused

**Chosen:** The reader asks the registry before the model validates · **Where:** [`src/hscaffold/engine/orchestrator/pack/file/file.py:127`](../../../src/hscaffold/engine/orchestrator/pack/file/file.py#L127) · **Source:** plan (K05, K13), read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Registry check first | Raises `SEWorkflowPackStepKindUnknown`, which names the kind and the known ones, apart from other schema errors | Repeats what [`src/hscaffold/model/engine/orchestrator/pack/step/step.py:113`](../../../src/hscaffold/model/engine/orchestrator/pack/step/step.py#L113) already does |
| Model validator only | One place | The caller would get `SEWorkflowPackInvalid`, as for any other schema error |

**Trade-off:** Some duplication for a distinct error.

**Revisit when:** the kinds become something a plug-in can register.

## <a id="d10"></a>📜 D10: Where the pack models live

**Chosen:** `model/engine/orchestrator/pack/` · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/pack.py:26`](../../../src/hscaffold/model/engine/orchestrator/pack/pack.py#L26) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ `model/engine/orchestrator/pack/` | The folders of `model/` mirror the layers ([D54](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md)) | Longer import paths |
| `model/workflow/` | Matches the roadmap row | Not allowed by [D54](../../specs/06-decisions/technical/d54-the-engine-s-code-in-layers-and-one-class-per-entity-or-action.md) and the repository layout |

**Trade-off:** The specifications outrank the row.

**Revisit when:** the repository layout changes.

## <a id="d11"></a>📜 D11: How the models README states the controls

**Chosen:** Item 6 mirrors `validate_pack`, refusal by refusal · **Where:** [`src/hscaffold/model/engine/orchestrator/pack/README.md:113-128`](../../../src/hscaffold/model/engine/orchestrator/pack/README.md#L113-L128) · **Source:** K17

| Option | For | Against |
| --- | --- | --- |
| ✅ Mirror each refusal of the code | The README claims neither less nor more than the code does (TKT-29) | Its first bullet is checked third in the code, against its own 'in this order' (see the follow-ups of [EXPLAIN.md](EXPLAIN.md)) |
| Old list plus the read-only rule | Smaller edit | Would leave the definition of a work step and the gate exemption inexact |
| Refer to `pack.py` only | Cannot drift | A reader would have to read the code to learn the rules |

**Trade-off:** Upkeep for accuracy.

**Revisit when:** `validate_pack` changes.

## 🧐 Assumptions behind the choices

None.
