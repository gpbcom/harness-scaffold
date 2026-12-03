# <a id="tkt-32"></a>TKT-32: Agent-team workers commit on own branches

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-32).

**Rule:**

- The agent team (the CI mode of D567, TKT-31) gives each role that has tasks its own worktree and its own local branch
  `team/<ID>/<role>`, created from the starting commit of the approved work contract and never from the latest head
  (BR-F25-24, UC-F25-31). `.claude/scripts/team/worker_worktrees.py start` does it, and a second run changes nothing.
- A worker writes only the files its role owns (BR-F25-22). The PreToolUse hook `.claude/hooks/guard_ownership.py`
  refuses a write outside them and records it as a blocker in the role's `blockers.json`.
- Each check a worker runs goes through `.claude/scripts/team/worker_checks.py run`, which records its command, its exit
  code and the commit it ran on, a failed run included (BR-F25-25).
- The worker commits on its branch, then submits a handoff (E-F25-21) with `.claude/scripts/team/worker_handoff.py
  submit`. `worker_handoff.py check` judges it against the branch, the recorded runs and the ownership, and answers
  Accepted, Refused or Blocked (UC-F25-32). Only the Accepted handoffs are listed by `worker_handoff.py accepted` for
  integration: nothing of a refused or blocked one is integrated.
- A team branch is never pushed: `.claude/scripts/github/gitflow.py` accepts its commits and refuses its push. Any
  other branch keeps the rules of TKT-5 and TKT-15.

**Why:** a worker that commits on a shared branch, or hands off a result nobody can check, leaves the integrator to
trust a model's word. One branch per role from one starting commit makes each result reproducible, ownership keeps
roles apart, and recorded runs make "the checks passed" a fact (D567).

**Check:** the tests of `tests/harness/worker_record/`, `worker_contract/`, `worker_worktrees/`, `guard_ownership/`,
`worker_checks/`, `worker_handoff/`, `worker_handoff_evidence/` and `tests/harness/gitflow/` pass, and
`grep -n 'tkt-32' .claude/rules/tickets.md docs/harness/rules/tkt-32.md` finds the index entry and the heading.
