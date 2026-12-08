# <a id="tkt-28"></a>TKT-28: Always push with automerge

A rule of the Harness-Scaffold bootstrap harness: [all the rules](README.md), and the index every session loads,
[`.claude/rules/tickets.md`](../../../.claude/rules/tickets.md#tkt-28).

**Rule:**

- Once committed, every branch of the person's work is pushed and its pull request opened with the `automerge` label,
  without asking the person first: the tickets' `feature/tickets` by `ticket_tree.py finish` (TKT-5, after the code
  review of TKT-18), every other `feature/`, `bugfix/` and `hotfix/` branch (harness fixes, dependency fixes) by
  `python3 .claude/scripts/github/publish.py --title "<title>" --body-file <file>`, run from the branch's checkout (the
  `publish-branch` skill, when the person asks for it, TKT-34). It opens the pull request to `develop` (`master` for a
  hotfix), or labels the open one.
- `automerge.yml` then merges it once every check has passed (TKT-15). Nobody merges by hand, except a pull request
  that changes `.github/workflows/`, which `automerge.yml` labels `needs-person`.
- `publish.py` refuses `develop`, `master`, `main`, `feature/tickets` and any branch outside GitFlow, before it pushes
  anything.
- Starting a release (TKT-26) and a push to `develop` or `master` still ask the person.

**Why:** the person asked on 2026-11-28: "Always push with auto merge." Asking before each push of a reviewed fix
held the tickets that waited for it (a dependency advisory held #888 and three tickets behind it).

**Check:** the tests of `tests/harness/publish/test_publish.py` pass (a branch is pushed and its pull request opened
with `automerge` to the right base, an open one is labelled, a protected, shared or non-GitFlow branch is refused before
any push); `grep -n 'tkt-28' .claude/rules/tickets.md docs/harness/rules/tkt-28.md` finds the index entry and the
heading.
