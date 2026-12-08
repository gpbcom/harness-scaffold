---
name: tickets-prune
description: Once the tickets are merged, put the main checkout back on develop, then delete every merged, integrated or superseded branch and worker worktree after a backup bundle (TKT-25); --dry-run shows them first, by running `python3 .claude/scripts/tickets/tickets.py prune [--dry-run]` from the chat (D40, TKT-34). Use when the person types /tickets-prune or asks to clean up the worktrees and branches of merged tickets.
---

# tickets-prune

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/tickets-prune [--dry-run]`. The argument is `--dry-run` when the person gives it.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/tickets/tickets.py prune [--dry-run]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
