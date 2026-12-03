# <a id="tkt-1"></a>TKT-1: Roadmap tickets, one folder each

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-1).

**Rule:** the ID is the roadmap ticket ID (`T1.07`). The folder `docs/tickets/T1.07/` holds:

| File | Holds | Written by |
| --- | --- | --- |
| `TICKET.md` | What to deliver, links, acceptance criteria | ticket-writer |
| `PLAN.md` | The task graph, its waves, the approval status | planner (content), scribe (file) |
| `PROGRESS.md` | 📝 Events (decisions, merges, verdicts, stops) with their time, and ⏱️ Timings with the tokens consumed (TKT-10) | scribe, progress script |
| `EXPLAIN.md` | How the delivered work works, the files and lines changed, how to test it (TKT-14) | explainer |
| `IMPLEMENTATION.md` | Each implementation choice against its alternatives, with the trade-off (TKT-14) | explainer |
| `REVIEW.md` | The reviewer's short review note for the person (TKT-6) | scribe, from the reviewer's note |
| `tests-evidences/` | Outputs of the checks, test reports, Playwright reports | verifier, scribe |

**Why:** one place per ticket for the person and every agent, traceable to the roadmap.

**Check:** the folder exists with these files before a ticket is called done.
