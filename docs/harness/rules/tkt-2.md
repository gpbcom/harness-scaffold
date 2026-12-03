# <a id="tkt-2"></a>TKT-2: TICKET.md

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-2).

**Rule:** `TICKET.md` follows the template `.claude/skills/ticket/templates/TICKET.md`. It has, in order: title and
status; roadmap link (phase page, phase and ticket anchor), sprint, epic; the features, use cases, business rules,
entities and flows it delivers (links with IDs); the technical requirements, design pages and decisions it builds on; the screens it touches (`Screens touched`) and the
budgets it touches (`Budgets touched`: pages of `docs/specs/05-non-functional/`, or none); acceptance criteria (the
ticket's "done when" plus the Given/when/then criteria of the use cases and rules it closes); out of scope. It states nothing that the specifications or the roadmap do not state.

**`TICKET.md`, `PLAN.md` and `PROGRESS.md` always refer to the specification:** `TICKET.md` links at least one
specification page (a feature `F6`, a use case `UC-F6-01`, a screen `S-F6-01`, a business rule `BR-F6-01`, an entity
`E-F6-01`, a flow `FL-F6-01`, a technical requirement `REQ-T01-01`, a decision `D123`) or a design page of
`docs/technical/`, each link resolving. When the
roadmap row names none, the ticket-writer links the specification sections that settle what the ticket builds (its
paths, layers, tools and terms), each with one line quoting what that section says for the ticket. When no section
does, the ticket is not planned: the specification is written first. `python3 .claude/scripts/tickets/ticket_refs.py sync`
copies these links into a generated **📚 Specifications** section of `PLAN.md` and `PROGRESS.md`, and every task
brief links the pages it applies.

**Why:** the plan and the review are only as good as the ticket they start from.

**Check:** `python3 .claude/scripts/tickets/ticket_refs.py check --ticket <ID>` prints nothing (run by `/ticket-plan` and by
the verifier's `checks.py`). `python3 .claude/skills/ticket/scripts/check_ticket.py <ID>` prints nothing when every
specification ID resolves to its page (`.claude/skills/ticket/scripts/spec_ids.py`), every link resolves, and the
sections are in order; `/ticket-plan` runs it. A ticket
that fails goes back to the ticket-writer once, then the run stops. The reviewer compares the delivered work with
`TICKET.md`.
