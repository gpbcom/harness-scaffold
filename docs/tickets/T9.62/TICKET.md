# 🎫 T9.62: Git hooks and agent hooks

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.62](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S27](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27), no fixed dates (sprints are ordering groups): one path for one-off agent calls, the HTTP exchange on httpx, the other runnables, the neutral agent pack, the blocker claims, Git calls and hooks, and no model field a dictionary
- **Epic:** [E9.7 The bootstrap harness's improvements in the engine](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): the improvements this repository's bootstrap harness made while building the engine, each with its requirement or rule, and the failing rows of the parity checklist

## 🔭 What it delivers

- A hand-back check that sends a worker back only for its own failures, as [UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) criterion 8 states.
- The Git hooks that refuse a direct commit and push to the long-lived branches, as [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md) states.
- The automerge workflow of each Git host that merges a labelled pull request once CI passes, as [UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md) states.
- The role guard of the agents in CI, as [REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md) states.
- The rows of the parity checklist for this work turned from `failing` to `carried`, as the [roadmap row](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27) states.

## 📚 Features, use cases and business rules

- [📝 UC-F7-04: Format and check edited files through hooks](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md): a worker with a failure only in another task's or another open ticket's files "is let go and the failure is left to the done check".
- [📏 BR-F6-01: Long-lived branches change only through pull requests](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md): "the generated hooks and the automerge workflow hold the rule instead of the host".
- [📝 UC-F6-04: Publish a branch with its automerge pull request](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md): "The host merges the pull request once every check of CI has passed".
- [📌 REQ-T13-05: Settings of the agents in CI](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md): "a separate settings file that adds the `guard-role` hook and a deny list".
- [📌 REQ-T13-01: One catalogue of hooks, run through hscaffold](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-01-one-catalogue-of-hooks-run-through-hscaffold.md): `guard-git`, `check-touched` and `guard-role`, each "run as `hscaffold hook <name>`".
- [📌 REQ-T08-04: Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md): the actions an agent in CI and the Git guard refuse.
- [📌 REQ-T06-19: The engine does everything the bootstrap does before replacing it](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md): the parity checklist whose rows the ticket turns to `carried`.
- [📜 D63: The bootstrap harness's improvements become the engine's](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md): it lists "the Git hooks, the automerge workflow and the role guard" among the failing rows built in P9.

## 🏗️ Technical pages it builds on

- [✅ Parity checklist](../../technical/parity.md#the-checklist): the rows of the Git hooks, the automerge workflow and the role guard are `failing`.
- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md#rules-of-the-layout): "Templates live in `conf/templates/<owner>/`".
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): the six layers, each using only the ones below it.

## 🖥️ Screens touched

- ➖ No screen: the ticket changes hooks and pipeline templates, no front end, and UC-F7-04 and UC-F6-04 give them no terminal screen.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): NFR-PERF-05, the default timeout of the check hook is 1,800 seconds.
- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): NFR-PLAT-06, hooks run through the `hscaffold` binary and never through a shell script (Proposed).

## ☑️ Acceptance criteria

1. **Given** a worker whose own changed files pass the check, with a failure only in another task's or another open ticket's files, **when** it stops, **then** it is let go and the failure is left to the done check. ([UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md))
2. **Given** a worker whose own change fails the lint check, **when** it stops, **then** the failures go back to the agent, and after two rounds the worker is let go. ([UC-F7-04](../../specs/02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md))
3. **Given** the generated hooks of a project, **when** a person runs `git push origin develop`, **then** the pre-push hook refuses it. ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md))
4. **Given** the generated hooks, **when** a commit is made on the main or the development branch, **then** the pre-commit hook refuses it, on plain Git too. ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md))
5. **Given** an agent, **when** it runs `git push --no-verify` or sets `HSCAFFOLD_GITFLOW_BYPASS`, **then** the agent hook refuses it, the bypass being for the person only. ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md), [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md))
6. **Given** a pull request of a `feature/` branch to the main branch, or one whose title lacks its ticket ID, **when** the pull request check runs, **then** it refuses it. ([BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md))
7. **Given** a pull request with the automerge label, **when** every check of CI has passed, each judged by its latest run only, **then** the host merges it, and the branch is deleted unless it moved since. ([UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md))
8. **Given** a draft pull request, or one that changes CI files the host's automation token cannot touch, **when** the automation runs, **then** it does not merge it, and leaves the second to a person with a label and a comment saying why. ([UC-F6-04](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [BR-F6-01](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md))
9. **Given** the CI pipeline, **when** it starts an agent, **then** the tool is started with the CI settings file, and a local session never loads it. ([REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md))
10. **Given** an agent role and its tools in `orchestrator.ci-roles`, **when** the agent calls a tool outside the list, **then** `guard-role` refuses and names the role and the tool. ([REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md))
11. **Given** any role, **when** an agent runs a command of the CI deny list, **then** it is refused. ([REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md))
12. **Given** a tool with no settings file for CI, **when** the pipeline is generated, **then** the lack is reported and the role's limits are passed on the command line where the tool allows it. ([REQ-T13-05](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-05-settings-of-the-agents-in-ci.md))
13. **Given** the built hooks and workflows, **when** the parity checklist is read, **then** its `failing` rows of the Git hooks, the automerge workflow and the role guard are `carried` and their `xfail` marks are removed. ([REQ-T06-19](../../specs/03-technical/t06-orchestrator/requirements/req-t06-19-the-engine-does-everything-the-bootstrap-does-before-replacing-it.md), [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md))

## 🚫 Out of scope

- Every Git call untranslated, the branch sync of a session and the board refresh, see [T9.61](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The blocker claims and the routing of a hand-off's other files, see [T9.56](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s27).
- The start rule and groups, see [T9.57](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s26).
- The removal of the bootstrap harness, a step of its own outside [D63](../../specs/06-decisions/technical/d63-the-bootstrap-harness-s-improvements-become-the-engine-s.md).

## 🧐 Assumptions

- The roadmap row does not list its parity rows. The most conservative reading is that they are `TKT-28`, `TKT-31`, `tickets-setup`, `.claude/hooks/guard_role.py`, `.claude/scripts/github/gitflow.py` and `.claude/scripts/github/tidy_staged.py`; the plan confirms each, and leaves the session sync rows to T9.61.
- No specification page states a commit hook that formats the staged files (row `tidy_staged.py`), a command `hscaffold ticket setup` that turns on the Git hooks of a clone (row `tickets-setup`) or a refusal of removing the `needs-maintainer-approval` label (rows `TKT-31` and `guard_role.py`): only the parity checklist and its tests ask for them. REQ-T13-05 denies twelve commands of the project the engine was extracted from, deleting a label among them, and does not name removing one from a pull request or an issue. The person confirms before these are built.
- The roadmap row puts templates in `src/hscaffold/extension/adapter/git/<host>/templates/`, which do not exist. The repository layout puts them in `src/hscaffold/conf/templates/adapter/git/<host>/`, and the ticket follows the layout.
- The roadmap row's paths are `module/rule/hook/`, the host templates and `tests/module/rule/hook/`. The parity tests, `docs/technical/parity.md`, and any command, configuration or adapter code the criteria need are outside them; the plan lists each file and checks the start rule.
- How the generated hooks run on Windows is open ([Q10](../../specs/07-questions/q10-hooks-on-windows.md)): the ticket assumes they call the `hscaffold` binary, as NFR-PLAT-06 proposes.
