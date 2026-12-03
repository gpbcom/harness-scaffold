# <a id="tkt-31"></a>TKT-31: In the CI, each agent acts as its role

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-31).

**Rule:**

- The six roles of D567 are the records of E-F25-20 in `.claude/roles.json`: Architect, Backend Engineer, Frontend
  Engineer, Test Engineer, Code Reviewer (read only) and Release Engineer. They map onto the agents of `.claude/agents/`:
  planner as Architect, implementer as Backend Engineer, frontend-implementer as Frontend Engineer, test-writer and
  verifier as Test Engineer, reviewer as Code Reviewer, integrator as Release Engineer. No second set of agents is made,
  and `.claude/roles.json` changes only through a reviewed change.
- The CI mode is `.claude/ci/settings.json`. The workflow of the CI passes it with `--settings`, with
  `HS_HARNESS_MODE=ci` and the job's `HS_AGENT_ROLE`.
- Its PreToolUse hook `.claude/hooks/guard_role.py` refuses, for every role, a merge, `gh pr ready`, a move of a card,
  the removal of `needs-maintainer-approval` and a deployment (BR-F25-05). It also refuses a tool outside the role's
  record, a write for a role that does not write, and any Bash outside the Code Reviewer's read-only commands
  (E-F25-20). A call with no known role is refused.
- **The agents' gates on spec pull requests run on the agents' own spec pull requests only.** `spec-checks.yml` and
  the draft job of `specs-feature.yml` run when the pull request's author is the agents App (`vars.AGENTS_APP_LOGIN`):
  a spec branch of the person's work, published with `publish.py`, merges through CI and automerge like any other
  branch (TKT-28), and with no `AGENTS_APP_LOGIN` neither gate runs.
- The local harness is unchanged: `HS_HARNESS_MODE` and `HS_AGENT_ROLE` are unset there, so the hooks of these rules
  behave as before.

**Why:** the agents that run in the CI act on the repository without a person in the loop, so each one must hold only
the rights of its role, and no agent may merge or deploy (BR-F25-05, D435, the
[permissions page](../../specs/02-functional/f25-devops-agents/permissions.md)). A role that is refused by the
hook stays refused even when a prompt asks for more.

**Check:** the tests of `tests/harness/roles/`, `tests/harness/guard_role/` and `tests/harness/ci_mode/` pass, and
`grep -n 'tkt-31' .claude/rules/tickets.md docs/harness/rules/tkt-31.md` finds the index entry and the heading.
