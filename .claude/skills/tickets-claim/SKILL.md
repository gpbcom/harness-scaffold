---
name: tickets-claim
description: Claim a ticket for the verified account on the tracker, so that it may be planned or run (TKT-36), by running `python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]` from the chat (D40, TKT-34). Use when a workflow stopped on "No verified assignee", or when the person asks to claim a ticket.
---

# tickets-claim

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/tickets-claim <ID>`. The argument is the ticket's ID, such as `T0.10`.

1. From the repository root (the top of the checkout the session works in), run the command with the ticket
   first, without `--yes`:

   ```bash
   python3 .claude/scripts/tickets/tickets.py claim --ticket <ID> [--yes]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

`--yes` is passed only when the person has confirmed, in the chat, the assignment the command proposed. The
confirmation is theirs: ask for it, never assume it. The command never takes over a ticket assigned to someone else.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
