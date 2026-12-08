---
name: tickets-list
description: Show every open ticket, the files it owns and its areas (TKT-16), by running `python3 .claude/scripts/tickets/tickets.py list` from the chat (D40, TKT-34). Use when the person types /tickets-list or asks which tickets are open and what each one holds.
---

# tickets-list

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/tickets-list`. It takes no argument.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/tickets/tickets.py list
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
