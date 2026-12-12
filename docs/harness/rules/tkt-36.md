# <a id="tkt-36"></a>TKT-36: A verified assignee before a ticket is planned or run

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-36).

**Rule:**

- **Before a ticket is planned or run, the person who starts it claims it**, with the `tickets-claim` skill
  (`.claude/skills/tickets-claim/`), the command the person calls from the chat (TKT-34). The skill names the
  account it found and says the ticket **will be assigned to you (@login)**; the assignment is written only once the
  person confirms it with `--yes`.
- **The account is verified**: it is the login that `gh api user` returns for the host's credentials. It is never
  read from `git config`, which any clone can set to anything.
- **A ticket assigned to someone else is not taken**: the skill names that person and leaves the ticket to them.
- **The claim gate comes first.** `.claude/workflows/ticket-plan.js` checks the claim before its first agent starts,
  and `.claude/workflows/ticket-run.js` checks it before its first agent starts, even when `--force` is given.
- `tickets.py check` is unchanged: it still checks the ticket's files and state, not the assignee.

**Why:** the owner asked that every ticket be assigned before it is planned or implemented, with no guessing, and that
the developer who starts a ticket be attributed to it automatically. A git name or email is a guess, so the account is
verified instead ([D44](../../specs/06-decisions/product/d44-a-verified-assignee-before-a-ticket-is-planned-or-run.md),
[BR-F5-11](../../specs/02-functional/f05-tickets/business-rules/br-f5-11-a-verified-assignee-before-a-ticket-is-planned-or-run.md)).
It is the one exception to [D47](../../specs/06-decisions/vision/d47-v2-keeps-today-s-behaviour-and-asks-when-in-doubt.md):
the harness asks the person once when it is in doubt, rather than guessing.

**Check:** the tests of `tests/harness/tickets/claims/` pass: `test_claim_rule.py`, `test_tickets_claim_command.py` and
`test_claim_workflows.py`, which check the claim, its confirmation, the refusal of another person's ticket and the gate
of both workflows, and `tests/harness/command_skills/test_command_skills.py` passes, so that the claim is a listed
skill.
