# 🎫 T9.49: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- A personal level applies only to one's own tickets and accepts only the three `method` keys ([REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md), [TICKET.md](TICKET.md)).
- No level weakens a control, and no pack removes the person's controls ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md), [BR-F5-12](../../specs/02-functional/f05-tickets/business-rules/br-f5-12-no-workflow-pack-removes-the-person-s-controls.md)).
- Identity comes from a verified claim ([BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- No variant means the ticket runs as today ([D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md)).
- A shared file holds no user name or home path ([NFR-PRIV-07](../../specs/05-non-functional/privacy.md)).
- Models are Pydantic, one class per file, five Python files per folder at most, and `module` imports only lower layers ([AGENT.md](../../../AGENT.md)).
- The workers build their request themselves ([`src/hscaffold/module/ticket/run/worker/worker.py:184`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L184)), and the plan's fingerprint covers the task graph.

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | How a personal override changes a brief | Addition only, appended to the prompt | Replace or merge the brief | A person cannot reword or remove project text |
| [📜 D2](#d2) | Who may get a variant | A live claim verified by the host credential, held by the person at the machine | Accept a stated claim | A project without a team section never gets a variant |
| [📜 D3](#d3) | How a CI or scheduled run is recognised | The `CI` and `HSCAFFOLD_SCHEDULED` environment variables | Wait for the mark of T9.37 | The variable name is this ticket's proposal and may change |
| [📜 D4](#d4) | Where the variant is recorded and how a change is seen | A section of the plan outside the view, compared by digest at run time | Include it in the approved graph fingerprint | A hand edit of the head line passes without a new approval |
| [📜 D5](#d5) | Which parts of the variant are applied in this ticket | Briefs to the planner only; rules listed and hashed, not run | Apply briefs to run workers and run personal rules | An approver may believe an override or rule applies when it does not |
| [📜 D6](#d6) | A changed or handed-over variant at run time | Rewrite the section, void the approval, raise `SETicketPlanStale` | A new exception for a changed variant | The same exception covers two causes |
| [📜 D7](#d7) | What the plan writes about each part | Paths relative to the overrides folder, rule IDs, versions and hashes | The full path of each file | The reader cannot find the file from the plan alone |
| [📜 D8](#d8) | Which personal rule IDs are refused | Any ID of a project rule page or of a rule pack rule, on or off | Refuse only the IDs of rules that are on | A person cannot reuse the ID of a rule the project turned off |
| [📜 D9](#d9) | Which workflow pack wins, and how a run finds a personal one | `--workflow`, then the personal pack, then the usual selection; a hash on the workflow line marks a personal pack | A separate marker in the plan | The hash does two jobs |
| [📜 D10](#d10) | How an empty `method` section is written | Left out of the dump by a wrap serialiser | Always write the default section | A serialiser the pinned interface did not name |
| [📜 D11](#d11) | How a second write of the plan keeps the section | A `keeps_variant` flag on the plan file, set by the planning on the question review | Pass the variant or flag through the review's constructor | A public attribute is set from outside |

## <a id="d1"></a>📜 D1: How a personal override changes a brief

**Chosen:** Addition only, appended to the prompt · **Where:** [`src/hscaffold/engine/orchestrator/run/agent/request.py:244-259`](../../../src/hscaffold/engine/orchestrator/run/agent/request.py#L244-L259) · **Source:** plan assumption, approved by the person

| Option | For | Against |
| --- | --- | --- |
| ✅ Addition only | Cannot remove the text of a control, which [BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md) requires. Tools still come from the kind catalogue, so no person-only action opens ([REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)) | A person cannot replace a sentence they disagree with |
| Replace or merge, as the template override layout does | The merge of generated text and an override is already described in [I-T07-01](../../specs/03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md) | A replacement could weaken a control, and nothing here would detect that in prose |

**Trade-off:** Personal expression is given up for a guarantee that needs no reading of the text.

**Revisit when:** The specifications say which parts of a brief a person may replace, with a check that can tell.

## <a id="d2"></a>📜 D2: Who may get a variant

**Chosen:** A live claim verified by the host credential, held by the person at the machine · **Where:** [`src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py:74-107`](../../../src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py#L74-L107) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Host-credential claim and `team.me` | Matches [BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md) and [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md): the assignee is a verified account. Any doubt gives no variant | Someone with only a stated claim gets nothing, with the reason only logged at `INFO` |
| Accept a claim of any verification | Would work without a host credential | A stated claim proves nothing, so another person's variant could apply to a ticket |

**Trade-off:** Some honest people get no variant, which is the safe failure.

**Revisit when:** A second verified source of identity exists.

## <a id="d3"></a>📜 D3: How a CI or scheduled run is recognised

**Chosen:** The `CI` and `HSCAFFOLD_SCHEDULED` environment variables · **Where:** [`src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py:33-35`](../../../src/hscaffold/module/ticket/plan/variant/eligibility/eligibility.py#L33-L35) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Two environment variables | `CI` is already read by the terminal mode. It delivers acceptance criterion 3 now | A scheduler that does not set the variable is not recognised |
| Wait for T9.37 | One mark, owned by the ticket that delivers scheduled runs | T9.37 is in the same sprint and is not a prerequisite, so criterion 3 would be left undone |

**Trade-off:** A provisional name, held in one `ClassVar`, so T9.37 can change it in one place.

**Revisit when:** T9.37 adds its own mark for a scheduled run.

## <a id="d4"></a>📜 D4: Where the variant is recorded and how a change is seen

**Chosen:** A section of the plan outside the view, compared by digest at run time · **Where:** [`src/hscaffold/module/ticket/plan/variant/section/section.py:75-95`](../../../src/hscaffold/module/ticket/plan/variant/section/section.py#L75-L95) · **Source:** plan; reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Separate section with its own digest | Listed before the approval, without changing the task graph or its fingerprint, so older plans and hashing are untouched | The approval event does not record the variant digest (follow-up) |
| Put it in the fingerprint or the approval event | An edit of the section would void the approval | The fingerprint covers the task graph only today; the reviewer asks to add the digest to the event instead |

**Trade-off:** A gap that has no effect today, because nothing uses the variant after approval.

**Revisit when:** The run starts applying briefs or rules, which makes the gap matter.

## <a id="d5"></a>📜 D5: Which parts of the variant are applied in this ticket

**Chosen:** Briefs to the planner only; rules listed and hashed, not run · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:245-247`](../../../src/hscaffold/module/ticket/plan/planning.py#L245-L247) · **Source:** plan, flagged to the person and approved

| Option | For | Against |
| --- | --- | --- |
| ✅ Planner only | Stays inside the paths of the roadmap row. Criterion 9 tests a planner brief | The run's workers build their own builder ([`src/hscaffold/module/ticket/run/worker/worker.py:184`](../../../src/hscaffold/module/ticket/run/worker/worker.py#L184)) and get nothing |
| Apply to workers and gates | A variant that works end to end | Needs changes outside the row's paths, to the worker and the gates |

**Trade-off:** A partial delivery, documented as a follow-up.

**Revisit when:** The follow-up ticket is opened.

## <a id="d6"></a>📜 D6: A changed or handed-over variant at run time

**Chosen:** Rewrite the section, void the approval, raise `SETicketPlanStale` · **Where:** [`src/hscaffold/module/ticket/plan/approval/gate.py:140-154`](../../../src/hscaffold/module/ticket/plan/approval/gate.py#L140-L154) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Reuse `SETicketPlanStale` | Same meaning, the plan must be approved again, and no new public name | Only the message and the event tell the two causes apart |
| A new ticket exception | A caller could branch on it | No caller needs to today |

**Trade-off:** Less precision in the type.

**Revisit when:** A caller has to treat a changed variant differently from a changed graph.

## <a id="d7"></a>📜 D7: What the plan writes about each part

**Chosen:** Paths relative to the overrides folder, rule IDs, versions and hashes · **Where:** [`src/hscaffold/model/core/config/personal/variant/part/part.py:39`](../../../src/hscaffold/model/core/config/personal/variant/part/part.py#L39) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Relative names only | [NFR-PRIV-07](../../specs/05-non-functional/privacy.md) keeps personal data out of shared files, and the part model refuses absolute and home paths | Two rule files with the same ID cannot be told apart by place |
| Absolute or home path | [REQ-T01-14](../../specs/03-technical/t01-engine-core/requirements/req-t01-14-a-personal-level-for-the-method-on-one-s-own-tickets.md) asks for each override's path | Would put a user name or home folder into a committed file |

**Trade-off:** Traceability for privacy.

**Revisit when:** The specification defines what "path" means here.

## <a id="d8"></a>📜 D8: Which personal rule IDs are refused

**Chosen:** Any ID of a project rule page or of a rule pack rule, on or off · **Where:** [`src/hscaffold/module/ticket/plan/variant/guard/guard.py:88-104`](../../../src/hscaffold/module/ticket/plan/variant/guard/guard.py#L88-L104) · **Source:** plan assumption

| Option | For | Against |
| --- | --- | --- |
| ✅ Refuse every known ID | A personal rule only adds a check, so it cannot turn off or weaken one ([BR-F3-11](../../specs/02-functional/f03-harness-lifecycle/business-rules/br-f3-11-no-level-weakens-a-control-and-a-locked-key-stays-locked.md)) | Stricter than needed for rules that are off |
| Refuse only rules that are on | Frees the IDs of rules that are off | Turning such a rule on later would clash with the personal one |

**Trade-off:** A few free IDs for a simple and safe rule.

**Revisit when:** A person needs to override an off rule on purpose, which the specifications do not offer.

## <a id="d9"></a>📜 D9: Which workflow pack wins, and how a run finds a personal one

**Chosen:** `--workflow`, then the personal pack, then the usual selection; a hash on the workflow line marks a personal pack · **Where:** [`src/hscaffold/module/ticket/pack/selection/selection.py:258-259`](../../../src/hscaffold/module/ticket/pack/selection/selection.py#L258-L259) · **Source:** plan assumption; read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Precedence with a hash as the mark | An installed pack has no hash and a personal one always does, so no new line is needed | With `--workflow` the section still lists the personal pack part (follow-up) |
| A new marker line | Explicit about the source | One more line format to parse, when the hash already tells the two apart |

**Trade-off:** An implicit meaning, documented in the section class.

**Revisit when:** The workflow line and the section are written together, as the follow-up asks.

## <a id="d10"></a>📜 D10: How an empty `method` section is written

**Chosen:** Left out of the dump by a wrap serialiser · **Where:** [`src/hscaffold/model/core/config/personal/settings.py:77-88`](../../../src/hscaffold/model/core/config/personal/settings.py#L77-L88) · **Source:** read from the diff; the reviewer asked to record it

| Option | For | Against |
| --- | --- | --- |
| ✅ Omit when empty | Recording the person writes the same keys as before for someone who set nothing, in line with [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md) | Extra code on the model. Why it was chosen over alternatives is not recorded: open point |
| Always write it | No serialiser, and every field is visible | The settings file of every person would gain keys they never set |

**Trade-off:** A little machinery to leave existing files as they were.

**Revisit when:** The settings are expected to show every default.

## <a id="d11"></a>📜 D11: How a second write of the plan keeps the section

**Chosen:** A `keeps_variant` flag on the plan file, set by the planning on the question review · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:195-196`](../../../src/hscaffold/module/ticket/plan/planning.py#L195-L196) · **Source:** read from the diff; reviewer follow-up

| Option | For | Against |
| --- | --- | --- |
| ✅ Flag on the plan file | An answer to a question writes the plan again and keeps what is recorded, without changing the review's signature | The planning reaches into another object |
| Constructor parameter | No mutation from outside | Changes the review class, which the follow-up asks for |

**Trade-off:** A small design smell, listed as a follow-up.

**Revisit when:** The follow-up is taken.

## 🧐 Assumptions behind the choices

- The formats of the personal method folder are proposed by the plan and approved by the person, and an addition-only override is the conservative choice: supports [D1](#d1).
- Only a live `HOST_CREDENTIAL` claim by `team.me` counts as verified: supports [D2](#d2).
- A scheduled run is recognised by `HSCAFFOLD_SCHEDULED` until T9.37 adds its own mark, and CI by `CI`: supports [D3](#d3).
- Briefs reach only the planner and rules are not run, approved by the person with a follow-up: supports [D5](#d5).
- `SETicketPlanStale` is reused for a changed variant: supports [D6](#d6).
- The plan names overrides by relative path and rules by ID: supports [D7](#d7).
