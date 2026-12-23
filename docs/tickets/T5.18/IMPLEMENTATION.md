# 🎫 T5.18: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- No pack removes the person's controls, and a ticket never changes pack without confirmation ([BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md), [TICKET.md](TICKET.md) criteria 1, 2 and 5).
- A pack names no provider, tool or model ([BR-F5-13](../../specs/02-functional/f05-tickets/business-rules/br-f5-13-a-workflow-pack-names-no-provider-tool-or-model.md)).
- With none of the new keys, a ticket is planned and run as before ([NFR-MAINT-10](../../specs/05-non-functional/maintainability.md#measure), [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- Packs are provider-neutral data, the size proposes one and the person confirms ([D43](../../specs/06-decisions/technical/d43-workflows-as-provider-neutral-data.md), [REQ-T06-15](../../specs/03-technical/t06-orchestrator/requirements/req-t06-15-quick-and-thorough-packs-beside-the-default.md)).
- The engine's data lives in `conf/` ([D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md), [AGENT.md](../../../AGENT.md)).
- A command class holds no logic ([AGENT.md](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | Where the packs live | `app.yaml` | Files under `engine/.../shipped/` | A longer `app.yaml` |
| [📜 D2](#d2) | Source of the proposal | Graph `size`, mapped in data | Size on the roadmap row | Risk is read from size only |
| [📜 D3](#d3) | How the pack is recorded | A line, non-default only | Always write it | Absence means `default` |
| [📜 D4](#d4) | Following the pack at run time | Record and read back only | Drive the run by the pack | `run` ignores the pack for now |
| [📜 D5](#d5) | Moment of the question | Before planning | With the plan's approval | One more question |
| [📜 D6](#d6) | Unusable packs | Refuse chosen, warn on proposed | Refuse all | Two behaviours |
| [📜 D7](#d7) | An existing plan | Kept, with a warning | `--replace` | Alternative 4 missing |
| [📜 D8](#d8) | Questions in a group | None | Ask all first | Proposals are only warned |
| [📜 D9](#d9) | Answers that rewrite a plan | Keep the recorded pack | Write without it | Possible refusal |
| [📜 D10](#d10) | Shape of `thorough` | Five review steps | A lenses key | Longer pack |
| [📜 D11](#d11) | Reading the mapping | Inline check | A model | Weak validation |
| [📜 D12](#d12) | Wording of `quick` | Difference from `default` | Earlier wording | A longer cell |
| [📜 D13](#d13) | README on existing plans | Code's behaviour only | Mark as planned | Less complete |

## <a id="d1"></a>📜 D1: Where the two packs live

**Chosen:** data in the `workflow-pack` section of `app.yaml`, beside `default` · **Where:** [`src/hscaffold/conf/app.yaml:8019`](../../../src/hscaffold/conf/app.yaml#L8019) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Entries in `app.yaml` | [D56](../../specs/06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md) keeps the engine's data in one `conf/` folder, [AGENT.md](../../../AGENT.md) allows YAML only there, and T5.15's reader needs no change | `app.yaml` grows past 8000 lines |
| Files in `engine/orchestrator/pack/shipped/`, as the roadmap row's path says | Matches the row and keeps one file per pack | Breaks the rule that YAML lives only in `conf/`, and would need a second way of reading packs |

**Trade-off:** the path the roadmap row names holds tests only, so that the data rules stay whole.

**Revisit when:** packs are versioned and installed apart from the engine (T5.19).

## <a id="d2"></a>📜 D2: Where the size of a ticket comes from, and what it proposes

**Chosen:** the `size` of the ticket graph, mapped by a `workflow-proposal` section: `S` to `quick`, `L` to `thorough` · **Where:** [`src/hscaffold/module/ticket/opening/roadmap/roadmap.py:345`](../../../src/hscaffold/module/ticket/opening/roadmap/roadmap.py#L345) and [`src/hscaffold/conf/app.yaml:8054`](../../../src/hscaffold/conf/app.yaml#L8054) · **Source:** plan, tasks K09, K10 and K12

| Option | For | Against |
| --- | --- | --- |
| ✅ Graph size, mapping in data | The roadmap rows show no size while the graph has one, and [AGENT.md](../../../AGENT.md) keeps data out of Python. No AI call | [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) says the size comes from the roadmap row and gives no threshold values: the choice of `S` and `L` is not confirmed by the owner |
| Size written on the roadmap row | The literal reading of [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) | No row holds a size today |
| Thresholds written in Python | No new section to read | Breaks the data rule of [AGENT.md](../../../AGENT.md) |

**Trade-off:** only the size is used: no page says what makes a ticket "risky", so a risky ticket of another size gets no proposal. This is an open point.

**Revisit when:** the owner sets the thresholds or defines risk.

## <a id="d3"></a>📜 D3: Only a pack other than `default` is recorded, outside the view

**Chosen:** a `**Workflow:**` line above the view, written only for a non-default pack · **Where:** [`src/hscaffold/module/ticket/plan/document/document.py:416`](../../../src/hscaffold/module/ticket/plan/document/document.py#L416) and [`src/hscaffold/module/ticket/plan/planning.py:308`](../../../src/hscaffold/module/ticket/plan/planning.py#L308) · **Source:** plan, task K11

| Option | For | Against |
| --- | --- | --- |
| ✅ Line only for a non-default pack | A `default` plan stays as before, which [NFR-MAINT-10](../../specs/05-non-functional/maintainability.md#measure) and [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) ask. The fingerprint and json block are untouched | No line means `default`, so a plan cannot say "default was chosen over a pinned pack" |
| Always write the line | Every plan states its pack | Changes the text of every existing kind of plan |
| A key in the json block | Read with the tasks, covered by the fingerprint | The block is the list of tasks, and its shape would change for every reader |

**Trade-off:** a project that pins a pack and whose person confirms `default` leaves no line, and reading the plan back gives `default`, which is the right answer.

**Revisit when:** packs need their version recorded for every plan (T5.19).

## <a id="d4"></a>📜 D4: The run does not yet follow the recorded pack

**Chosen:** record the pack, offer `recorded()` to read it back, and leave the run's steps as they are · **Where:** [`src/hscaffold/module/ticket/pack/selection/selection.py:172`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L172) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Record and read back | T5.15 wired no step performers into the run, so the ticket stays at its size; the tests run each pack with a stand-in | Acceptance criterion 9 ("the run follows its steps") holds only in the tests, not for `hscaffold ticket run` |
| Drive `TicketRun` through `WorkflowPackRun` | Meets criterion 9 in the product | Needs a performer for each step kind, a rewrite of the run |

**Trade-off:** a `quick` or `thorough` plan is run today like any other. The plan states this and leaves it to a later ticket, the owner to confirm.

**Revisit when:** step performers are wired into `TicketRun`.

## <a id="d5"></a>📜 D5: When the person is asked

**Chosen:** before planning, with the proposed pack as the default answer · **Where:** [`src/hscaffold/module/ticket/pack/selection/selection.py:156-170`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L156-L170) · **Source:** plan

| Option | For | Against |
| --- | --- | --- |
| ✅ Ask before planning | Follows [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md); the person then approves the plan that records the pack | The roadmap row says the pack is confirmed "with the plan" |
| Confirm with the plan's approval | One stop fewer, as the row says | The plan would already be made with a pack nobody confirmed, against [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md) |

**Trade-off:** one more question for a sized ticket.

**Revisit when:** the owner prefers the roadmap row's wording.

## <a id="d6"></a>📜 D6: What an unconfirmed or unusable pack does

**Chosen:** a named, pinned or answered pack that cannot be used is refused; an unusable proposed pack only warns and keeps the current one · **Where:** [`src/hscaffold/module/ticket/pack/selection/selection.py:84-92`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L84-L92) and [`src/hscaffold/module/ticket/pack/selection/selection.py:148-155`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L148-L155) · **Source:** plan, task K13

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse what was chosen, warn on a proposal | The person asked for the named one, so failing is right. A proposal nobody asked for never stops the planning ([BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)) | Two behaviours for one kind of fault |
| Refuse every unusable pack | One rule | A broken shipped pack would block every ticket of its size |
| Fall back to the current pack everywhere | Never blocks | A named pack would be silently replaced |

**Trade-off:** a broken proposed pack is only a warning line.

**Revisit when:** projects can install their own packs.

## <a id="d7"></a>📜 D7: A plan that already exists keeps its pack

**Chosen:** show it unchanged, and warn when another pack is named · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:189-209`](../../../src/hscaffold/module/ticket/plan/planning.py#L189-L209) · **Source:** plan, task K14; wording fixed after review round 1

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep and warn | An existing plan is already never replaced by planning, and the person's edits stay | Alternative 4 of [UC-F5-12](../../specs/02-functional/f05-tickets/use-cases/uc-f5-12-choose-the-workflow-pack-of-a-ticket.md) (`--replace`) is not delivered |
| Add `--replace` | Delivers that alternative | Today no option replaces a plan; it is a new behaviour with its own risk |

**Trade-off:** to change the pack of a plan, the plan has to be made again by hand.

**Revisit when:** a ticket delivers `--replace`.

## <a id="d8"></a>📜 D8: Several tickets at once never ask

**Chosen:** `ask=False` for a group; the named pack applies to each ticket · **Where:** [`src/hscaffold/module/ticket/group/planning/planning.py:99-100`](../../../src/hscaffold/module/ticket/group/planning/planning.py#L99-L100) · **Source:** plan, task K14

| Option | For | Against |
| --- | --- | --- |
| ✅ No question in a group | The plans run concurrently, so prompts would interleave | A sized ticket in a group gets only a warning, never its proposed pack |
| Ask for all packs first, then plan | The person could still confirm each proposal | A new step in the group flow that no page asks for |

**Trade-off:** the person names the pack, or plans that ticket alone.

**Revisit when:** groups of sized tickets become common.

## <a id="d9"></a>📜 D9: Rewriting a plan from an answer keeps its pack

**Chosen:** read the recorded pack and pass it to the write; if it cannot be used, write nothing · **Where:** [`src/hscaffold/module/ticket/plan/question/review/review.py:250-256`](../../../src/hscaffold/module/ticket/plan/question/review/review.py#L250-L256) · **Source:** task K14 (the file was added to it during the run)

| Option | For | Against |
| --- | --- | --- |
| ✅ Read it back and keep it | Otherwise the rewrite would drop the line and change the pack without consent ([BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)) | An answer is refused when the recorded pack is broken |
| Write without the pack | No change to the question review | Silently turns a `quick` or `thorough` plan into a `default` one |
| Copy the old line's text | Never fails | Keeps a line naming a pack that cannot be used |

**Trade-off:** a rare refusal in exchange for never losing the pack.

**Revisit when:** the plan file gains a way to rewrite only its tasks.

## <a id="d10"></a>📜 D10: The shape of `thorough`

**Chosen:** a `plan-reading` planner step, five reviewer steps in sequence, and three rounds where `default` has two · **Where:** [`src/hscaffold/conf/app.yaml:8032`](../../../src/hscaffold/conf/app.yaml#L8032) · **Source:** plan, task K09

| Option | For | Against |
| --- | --- | --- |
| ✅ Five reviewer steps and a second planner step | The T5.15 schema has no key for lenses, so no model changes. The lenses are those of [REQ-T06-17](../../specs/03-technical/t06-orchestrator/requirements/req-t06-17-review-lenses-run-in-parallel.md) | What the second reading does with its findings is not stated (open point), and the lenses run one after another as far as this pack says |
| One review step with a list of lenses | Shorter, ready for parallel lenses | Needs a new key in the pack models; parallel lenses are T5.21 |

**Trade-off:** a longer pack in exchange for no schema change. Which rounds become the third was not stated: each step with two rounds today was taken.

**Revisit when:** T5.21 runs the lenses in parallel.

## <a id="d11"></a>📜 D11: How the size mapping is read

**Chosen:** as a raw mapping checked in place, with a warning when malformed · **Where:** [`src/hscaffold/module/ticket/pack/proposal/proposal.py:42-60`](../../../src/hscaffold/module/ticket/pack/proposal/proposal.py#L42-L60) · **Source:** read from the diff, raised as a follow-up by the reviewer

| Option | For | Against |
| --- | --- | --- |
| ✅ Inline check | A few lines, and a bad section never blocks planning | [AGENT.md](../../../AGENT.md) loads data through a model, and a bad entry proposes nothing silently for the person |
| A model of `model/` | Refuses a bad entry with its own `SE` exception | More files for a two-entry mapping |

**Trade-off:** weaker validation of the engine's own shipped data.

**Revisit when:** the follow-up is taken up.

## <a id="d12"></a>📜 D12: How the README words `quick`

**Chosen:** `quick` as a removal from `default`: no reviewer or explainer step, one implementer instead of the waves, two rounds of the done check kept · **Where:** [`src/hscaffold/conf/README.md:171`](../../../src/hscaffold/conf/README.md#L171) · **Source:** task K17

| Option | For | Against |
| --- | --- | --- |
| ✅ State the difference from `default` | Matches `app.yaml`, the source of truth | A longer table cell |
| Keep the earlier wording (no second planner, a single round of checks) | Shorter | Contradicts `app.yaml` |
| A step-by-step diff table | Complete | Rewrites the whole packs table |

**Trade-off:** a longer cell.

**Revisit when:** the packs change.

## <a id="d13"></a>📜 D13: What the README says about replacing a plan

**Chosen:** state only what the code does, and say `--replace` is not delivered · **Where:** [`src/hscaffold/module/ticket/README.md:456-459`](../../../src/hscaffold/module/ticket/README.md#L456-L459) · **Source:** task K16

| Option | For | Against |
| --- | --- | --- |
| ✅ State the code's behaviour and name the gap | A reader is not misled | Less complete picture of the feature |
| Keep the `--replace` description marked as planned | Shows the direction | Documents an option that does not exist |
| Drop the item | Shortest | Says nothing about an existing plan |

**Trade-off:** completeness for accuracy.

**Revisit when:** `--replace` is delivered.

## 🧐 Assumptions behind the choices

None.
