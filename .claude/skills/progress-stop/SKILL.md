---
name: progress-stop
description: Record that a run was stopped by hand, with an optional reason, by running `python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]` from the chat (REQ-T06-13, UC-F5-10, TKT-34). Use when the person says a run was stopped by hand, or types /progress-stop --run <run id>.
---

# progress-stop

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/progress-stop --run <run id> [--reason <text>]`. The arguments are `--run <run id>` and, optionally, `--reason <text>`.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/reports/progress.py stop --run <run id> [--reason <text>]
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
