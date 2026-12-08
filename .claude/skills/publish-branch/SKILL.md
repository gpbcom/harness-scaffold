---
name: publish-branch
description: Push the current branch, not feature/tickets, and open or update its pull request to develop labelled automerge, so that GitHub merges it once CI passes (TKT-28), by running `python3 .claude/scripts/github/publish.py --title "<title>" --body-file <file>` from the chat (D40, TKT-34). Use when the person types /publish-branch --title "<title>" --body-file <file>, or asks to publish the committed work of a branch that is not a ticket's.
---

# publish-branch

Run one harness command for the person, from the chat, so that they never type it in a terminal (D40, TKT-34):
`/publish-branch --title "<title>" --body-file <file>`. The arguments are `--title "<title>"` and `--body-file <file>`,
a file that holds the pull request's description.

1. From the repository root (the top of the checkout the session works in), run the command with the
   person's arguments passed through unchanged:

   ```bash
   python3 .claude/scripts/github/publish.py --title "<title>" --body-file <file>
   ```

2. Relay its output in full, standard output and standard error, in a code block, keeping its icons.
3. When its exit code is not 0, say so: the exit code, and what failed in the command's own words.

Add no behaviour of your own: no other command before or after it, no change to a file, no summary in place of
the output.
