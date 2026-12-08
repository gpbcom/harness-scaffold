---
name: board-refresh
description: Bring the board's issues, links, labels and milestones up to date with the roadmap pages, the ticket graph and the specifications they cite (TKT-17); --dry-run shows the changes first, by running `python3 .claude/scripts/github/board.py refresh [--dry-run]` from the chat (D40, TKT-34). Use when the person types /board-refresh, or the roadmap or the specifications changed on develop and the person asks to update the board.
---

# board-refresh

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/board-refresh [--dry-run]`. The argument is `--dry-run` when the person gives it.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/github/board.py refresh [--dry-run]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
