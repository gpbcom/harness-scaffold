---
name: tickets-sync
description: Fetch, delete the local branches to delete after a backup, rebase the live ones onto develop, and fast-forward the main checkout's feature/tickets to develop when it has no commit of its own, as the session-start hook does in the background (TKT-25); --dry-run shows what it would do, by running `python3 .claude/scripts/tickets/tickets.py sync [--dry-run]` from the chat (D40, TKT-34). Use when the person types /tickets-sync or asks to tidy and rebase the local branches now.
---

# tickets-sync

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/tickets-sync [--dry-run]`. The argument is `--dry-run` when the person gives it.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/tickets/tickets.py sync [--dry-run]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
