---
name: tickets-check
description: Check the start rule for one ticket - it prints nothing when the ticket may start, and otherwise what holds it, prerequisites and area locks (TKT-16), by running `python3 .claude/scripts/tickets/tickets.py check --ticket <ID> [--force]` from the chat (D40, TKT-34). Use when the person types /tickets-check --ticket <ID> or asks whether a ticket may start now.
---

# tickets-check

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/tickets-check --ticket <ID> [--force]`. The arguments are `--ticket <ID>`, and `--force` when the person gives it.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/tickets/tickets.py check --ticket <ID> [--force]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
