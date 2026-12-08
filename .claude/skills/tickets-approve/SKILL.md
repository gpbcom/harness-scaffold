---
name: tickets-approve
description: Approve every plan of a group of tickets that awaits approval and passes check_plan.py, record it in each PROGRESS.md and move the cards (TKT-3, TKT-20), by running `python3 .claude/scripts/tickets/tickets.py approve <refs>` from the chat (D40, TKT-34). Use when the person types /tickets-approve with references such as E0.2, P1, T0.05 or an issue number, or asks to approve the plans of a group they have read. The hook asks the person to confirm, in the chat.
---

# tickets-approve

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/tickets-approve <refs>`. The arguments are the group's references, as `/issue-plan` takes them: `#12`, `T0.10`,
`E0.4`, `P1`, or several of them.

**The command asks the person first.** The PreToolUse hook (`.claude/hooks/guard_git.py`) asks the person to confirm
before it runs, and the question is asked in the chat: the approval stays theirs (TKT-3, TKT-20). Run it only when the
person asked for it; when they refuse, run nothing and say so.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/tickets/tickets.py approve <refs>
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
