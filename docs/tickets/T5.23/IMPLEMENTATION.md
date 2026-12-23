# 🎫 T5.23: Implementation choices

**Ticket:** [TICKET.md](TICKET.md) · **How it works:** [EXPLAIN.md](EXPLAIN.md) · **Review:** [REVIEW.md](REVIEW.md)

## ⛓️ Constraints

- The claim is confirmed and written before any agent starts, for a plan and for a run, for one ticket and for a group (acceptance criteria 1, 2 and 9 of [TICKET.md](TICKET.md), [BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md), [D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
- A ticket of someone else is asked about and never taken over, `git config` is never read, and an automation account never claims (acceptance criteria 4, 6 and 8).
- On plain Git the claim is not refused (acceptance criterion 7).
- `--force` never skips the assignee, and the rest of the start rule is unchanged (acceptance criteria 10 and 11, [BR-F5-08](../../specs/02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).
- The claim itself and the adapter operations belong to T6.09 and are reused, not rebuilt ([TICKET.md](TICKET.md), out of scope).
- A re-run continues and does nothing twice (TKT-11, TKT-23).
- At most five Python files in a folder, one class per file, one folder per entity ([`AGENT.md`](../../../AGENT.md)).

## 🔑 Choices at a glance

| # | Decision | Chosen | Main alternative | Trade-off accepted |
| --- | --- | --- | --- | --- |
| [📜 D1](#d1) | When the plan claims the ticket | Before the opening, line written after it | Read-only check before, claim after | The claim stands if the opening fails |
| [📜 D2](#d2) | Where a claim with no page waits | On the object and in the claims file | A stub ticket page | The claims file now counts as holding |
| [📜 D3](#d3) | A tool with no assignee field, or no item | Line in the ticket page | Report the lack and refuse | Two places hold an assignee |
| [📜 D4](#d4) | Who claims for one ticket and for a group | One flow object, called by each entry flow | Claim in each single-ticket flow | Shared state on one instance |
| [📜 D5](#d5) | How the start rule learns the assignee | An injected `StartAssignee` with a list | The rule calls the claim itself | Forced reasons are recognised by their text |
| [📜 D6](#d6) | A project with no team section | No claim | Refuse until a team is configured | No protection in such a project |

## <a id="d1"></a>📜 D1: When the plan claims the ticket

**Chosen:** `require` before the opening, then `write_line` after it · **Where:** [`src/hscaffold/module/ticket/plan/planning.py:254-258`](../../../src/hscaffold/module/ticket/plan/planning.py#L254-L258) · **Source:** worker decision (fix of the review, `TicketPlanning.plan`)

| Option | For | Against |
| --- | --- | --- |
| ✅ Claim before the opening, write the line after | No agent is called for a ticket held by someone else; the person is asked once; the page holds the line before the planner reads it | The claim stands even if the opening then fails |
| A read-only check for a held ticket before the opening, with the claim kept after it | A failed opening would leave no claim behind | Two steps read the assignee, and the claim would come after the opening's agent has started, while BR-F5-11 asks for the claim before any agent |
| Pass the login into `TicketOpening` so that it renders the line | One write of the page | The opening would have to know about claims; the change outside the ticket's folders grows |
| Claim after the opening (the plan's first choice) | The page exists when the line is written | The opening calls an agent for a ticket that may belong to someone else; the review changed it |

**Trade-off:** a claim can exist for a ticket whose page was never written. A later run finds it in the claims file and keeps it (see [D2](#d2)).

**Revisit when:** a failed opening should release its claim.

## <a id="d2"></a>📜 D2: Where a claim with no page yet waits

**Chosen:** `TicketAssignee.unwritten` plus the local claims file, written by `write_line` · **Where:** [`src/hscaffold/module/ticket/assignee/assignee.py:339-353`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L339-L353), [`src/hscaffold/module/ticket/assignee/assignee.py:417-432`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L417-L432) · **Source:** worker decision (fix of the review)

| Option | For | Against |
| --- | --- | --- |
| ✅ Keep it on the object and in the claims file | Group planning and group run no longer fail on unopened tickets; a later run keeps the claim without asking ([`src/hscaffold/module/ticket/assignee/assignee.py:243-245`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L243-L245)) | The claims file is now read to decide whether an unassigned ticket is already the person's |
| Create a stub ticket page at claim time | The line is written at once | The opening would judge the stub unsound and keep it as a rejected copy |
| Keep the pending claim in memory only | No extra read of the claims file | A later run would ask again (TKT-11, TKT-23) |

**Trade-off:** on a tool with no assignee field, a claim in the local file is enough to hold a ticket whose page has no line. The reviewer accepted this because it is the only local record.

**Revisit when:** the files-only board holds the assignee. A test of a released claim is a follow-up in [EXPLAIN.md](EXPLAIN.md).

## <a id="d3"></a>📜 D3: A tool that cannot hold an assignee, or a board with no item

**Chosen:** the `**Assignee:** @login` line of the ticket page, with the person's git account · **Where:** [`src/hscaffold/module/ticket/assignee/assignee.py:240-253`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L240-L253), [`src/hscaffold/module/ticket/assignee/page/page.py:99-130`](../../../src/hscaffold/module/ticket/assignee/page/page.py#L99-L130) · **Source:** plan (assumptions)

| Option | For | Against |
| --- | --- | --- |
| ✅ Line in the ticket page | BR-F5-11 and UC-F9-03 give it; the claim is not refused (acceptance criterion 7); the line is visible in the repository | A second place for the assignee, and the page path matches only the git account ([`src/hscaffold/module/ticket/assignee/assignee.py:248`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L248)) |
| Report the lack, as T6.09 does | No new write path | Refuses the claim on plain Git, against acceptance criterion 7 |
| Write the files-only board file | One record for plain Git | The plan states that this ticket does not write it |

**Trade-off:** the board item and the page can each carry an assignee. When the tool has one, the board item wins ([`src/hscaffold/module/ticket/assignee/assignee.py:254-259`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L254-L259)).

**Revisit when:** the files-only board stores assignees.

## <a id="d4"></a>📜 D4: Where the claim is called for one ticket and for a group

**Chosen:** one `TicketAssignee` with `ensure` for a list and `require` for one, called by the plan, group planning and group run flows · **Where:** [`src/hscaffold/module/ticket/group/planning/planning.py:139-143`](../../../src/hscaffold/module/ticket/group/planning/planning.py#L139-L143), [`src/hscaffold/module/ticket/group/run/run.py:150-164`](../../../src/hscaffold/module/ticket/group/run/run.py#L150-L164), [`src/hscaffold/module/ticket/plan/planning.py:254`](../../../src/hscaffold/module/ticket/plan/planning.py#L254) · **Source:** plan, and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ Claim the group once in the group flows | Every ticket is checked before the first question, and one confirmation covers the group (acceptance criterion 9) | A ticket held back by the start rule for another reason is claimed all the same ([`src/hscaffold/module/ticket/group/run/run.py:403`](../../../src/hscaffold/module/ticket/group/run/run.py#L403)); group planning shares the instance across concurrent plans |
| Claim in each single-ticket flow only | No shared state | One confirmation for each ticket, against acceptance criterion 9 |

**Trade-off:** the instance keeps the lists of the last call, which is safe only while `ensure` stays synchronous (follow-up in [EXPLAIN.md](EXPLAIN.md)). A run of one ticket claims it before judging whether it is done ([`src/hscaffold/module/ticket/group/run/run.py:391-396`](../../../src/hscaffold/module/ticket/group/run/run.py#L391-L396)).

**Revisit when:** `ensure` becomes asynchronous, or the claim of a ticket that cannot start is unwanted.

## <a id="d5"></a>📜 D5: How the start rule learns the assignee

**Chosen:** an optional `StartAssignee` that is given the tickets the person holds, with `unforceable` for forced runs · **Where:** [`src/hscaffold/module/ticket/start/rule/assignee/assignee.py:8-66`](../../../src/hscaffold/module/ticket/start/rule/assignee/assignee.py#L8-L66), [`src/hscaffold/module/ticket/start/rule/rule.py:217-231`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L217-L231), [`src/hscaffold/module/ticket/start/rule/rule.py:273-275`](../../../src/hscaffold/module/ticket/start/rule/rule.py#L273-L275) · **Source:** plan, and read from the diff

| Option | For | Against |
| --- | --- | --- |
| ✅ An injected condition with a list | It calls no adapter; the claim is made once before judging; with no condition the rule behaves as before (acceptance criterion 11); it has its own entity folder | `unforceable` recognises its reasons by comparing the text ([`src/hscaffold/module/ticket/start/rule/assignee/assignee.py:57-66`](../../../src/hscaffold/module/ticket/start/rule/assignee/assignee.py#L57-L66)), and nothing calls it yet |
| The start rule calls `TicketAssignee` itself | No list to pass | `judge` is called for each ticket, so the rule would ask questions while it judges |

**Trade-off:** matching on the reason text ties `is_reason` to `REASON`. The two sit in one class, so they change together.

**Revisit when:** `hscaffold ticket run` gets `--force`, which must use `unforceable`. A verdict that marks unforceable reasons itself would then be worth weighing.

## <a id="d6"></a>📜 D6: A project with no team section

**Chosen:** no claim: every ticket is kept, with a warning · **Where:** [`src/hscaffold/module/ticket/assignee/assignee.py:393-395`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L393-L395), [`src/hscaffold/module/ticket/assignee/assignee.py:362-368`](../../../src/hscaffold/module/ticket/assignee/assignee.py#L362-L368) · **Source:** plan (assumption)

| Option | For | Against |
| --- | --- | --- |
| ✅ No claim | Follows the approval guard of T6.11, which is active only with a team, and D47; existing tickets and command tests have no team section | Such a project has no assignee protection |
| Refuse until a team is configured | Every ticket would have a verified holder | Breaks every project without a team section; BR-F5-11 takes its people from `team.people` |

**Trade-off:** the rule protects only projects that declare their team.

**Revisit when:** a decision makes a team section compulsory.

## 🧐 Assumptions behind the choices

- A claim confirmed for a ticket with no page is recorded in the local claims file, and its line is written once the opening has written the page and before the planner starts: supports [D1](#d1) and [D2](#d2).
- A live, unreleased claim of the verified person in the local claims file counts as holding a ticket whose page has no line, when the tool has no assignee field: supports [D2](#d2) and [D3](#d3).
