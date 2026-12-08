---
name: progress-review
description: Time the person's code review of a ticket in its PROGRESS.md - --start when they start reading, --end when they are done (TKT-10, TKT-18), by running `python3 .claude/scripts/reports/progress.py review --ticket <ID> --start | --end` from the chat (D40, TKT-34). Use when the person types /progress-review --ticket <ID> --start or --end, or says they start or finish reviewing a ticket's code.
---

# progress-review

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/progress-review --ticket <ID> --start | --end`. The arguments are `--ticket <ID>` and either `--start` or `--end`.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/reports/progress.py review --ticket <ID> --start | --end
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
