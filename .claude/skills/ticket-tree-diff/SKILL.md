---
name: ticket-tree-diff
description: Show the uncommitted changes of one ticket only, in the main checkout, for the person's code review (TKT-18), by running `python3 .claude/scripts/tickets/ticket_tree.py diff --ticket <ID> [--from <tree>] [--name-only]` from the chat (D40, TKT-34). Use when the person types /ticket-tree-diff --ticket <ID> or asks to see the code of a ticket that awaits their review.
---

# ticket-tree-diff

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/ticket-tree-diff --ticket <ID> [--from <tree>] [--name-only]`. The arguments are `--ticket <ID>`, with `--from <tree>`
and `--name-only` when the person gives them.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/tickets/ticket_tree.py diff --ticket <ID> [--from <tree>] [--name-only]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
