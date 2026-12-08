---
name: board-bootstrap
description: Create the GitHub board of the roadmap once, resumable - one issue per phase, epic and ticket, the milestones, the Blocked by links and the labels (TKT-17); --dry-run counts them first, by running `python3 .claude/scripts/github/board.py bootstrap [--dry-run]` from the chat (D40, TKT-34). Use when the person types /board-bootstrap, or a report says a ticket is not on the board and board.py bootstrap adds it.
---

# board-bootstrap

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/board-bootstrap [--dry-run]`. The argument is `--dry-run` when the person gives it.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/github/board.py bootstrap [--dry-run]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
