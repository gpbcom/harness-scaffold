# <a id="tkt-23"></a>TKT-23: One definition of done, and commands that can run again

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-23).

**Rule:**

- **Done is defined once**, by `done_tickets()` of `DoneDefinition`
  (`.claude/scripts/bootstrap_harness/tickets/tree/state/done_definition.py`), which `DoneTickets` passes on: a ticket
  merged on `origin/develop` (its `EXPLAIN.md` is there) or whose issue is closed on GitHub. A ticket **finished** has
  its commit on `feature/tickets`, its pull request open. Every script that needs it (`tickets.py`, `board.py`,
  `efficiency.py`, `roadmap_gantt.py pilots`) uses that function, never a count of its own, and so do the open
  tickets: a done ticket is never open nor holds a file, whatever it left behind (TKT-16, L-106).
- **A ticket's commit is `<ID>: <title>`, and every reader finds it after an icon too** (L-155): `finish` leaves the
  icon of `TICKET.md`'s heading out of the subject, and `TicketPublisher.TICKET_SUBJECT` takes a subject's ticket after
  any icon. So the finished tickets of `TicketLedger` (in review for `resolve`, `next`, `watch` and `check`) and the
  shared pull request's title and `Closes` lines, which `finish` writes again on the open pull request, hold every
  ticket committed on `feature/tickets`.
- `/ticket-plan` (`tickets.py done`) and `/ticket-run` (`tickets.py check`) refuse a ticket done or finished, even with
  `--force`; `/issue-plan`, `/issue-run`, `tickets.py approve` and `tickets.py next` leave such tickets out.
- **Every harness command can run again on the same input** and does nothing twice: a resumed bootstrap counts what
  GitHub already holds as made, a re-run ticket continues where it stopped (TKT-11), a group skips what is done.
  Each such command has a test that runs it again, or on finished work.
- **`ticket_tree.py finish` picks up a push that failed.** It commits, then pushes: when the push fails, the commit
  stays on the shared branch and a second `finish` publishes it (push, pull request, card) instead of refusing with
  nothing to commit. A push refused once is tried again after `git fetch --prune`, so a remote branch that
  `automerge` deleted meanwhile is simply made again.

**Why:** on 2026-11-28 T1.06's push hit the moment `automerge` merged and deleted `feature/tickets`; the commit stayed
local, every `finish` after it refused, and the agents may not push by hand, so the ticket and the three tickets behind
its locks were stuck. On 2026-12-22 T9.05's commit took the icon of its `TICKET.md` heading
(`🎫 T9.05: Install scripts`): the shared pull request #463 kept the title `Tickets T8.05, T5.09`, and `watch` printed
`CAN START T9.05` for a ticket already pushed. Before that, groups knew only merged tickets, not closed ones; `approve` would have approved the plan of a finished
ticket; the bootstrap stopped on a link it had made just before a stop; and `/ticket-run` would have run a merged
ticket again. Each came from a command that assumed it ran once, on fresh input.

**Check:** the tests of `tests/harness/ticket_tree/test_ticket_tree.py` (`finish` run again after a failed push
publishes the commit it made, and still refuses once the ticket is published), the tests of
`tests/harness/tickets/test_groups.py` (done tickets never planned, approved or run again), of
`tests/harness/board/test_board.py` (resume) and of `tests/harness/roadmap_gantt/test_roadmap_gantt_pilots.py` (a
ticket done without an `EXPLAIN.md`, or behind a stale local `develop`, is no pilot), of
`tests/harness/tickets/done/test_done_ticket_holds_nothing.py` (a done ticket is no open ticket), of
`tests/harness/tickets/review/test_committed_review.py` (a ticket committed with an icon is in review and never starts
again), and of `tests/harness/ticket_tree/shared_title/test_shared_title.py` (the commit has no icon, and the shared
pull request's title lists every ticket committed) pass;
`grep -n 'done_tickets' .claude/scripts/github/board.py` finds the board using it.
