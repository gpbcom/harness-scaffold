🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-01 Long-lived branches change only through pull requests

# 📏 BR-F6-01 Long-lived branches change only through pull requests

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

The main branch and the development branch change only through pull requests, merged by the host's automerge once CI passes, and never by an agent or by a direct push.

## 💭 Why

Pull requests give every merge its CI run, its review trail and its issue, and GitFlow keeps releases apart from the work in progress. Where a host's plan has no branch protection (a private repository on a free account, for example), the generated hooks and the automerge workflow hold the rule instead of the host. It generalises SimpleERP's TKT-15 and TKT-28.

## 🔎 Examples

| Case | Result |
| --- | --- |
| `hscaffold board publish` on `feature/billing` | Pushed, pull request to the development branch with automerge |
| `hscaffold board publish` on `hotfix/1.2.1-crash` | Pull request to the main branch |
| `hscaffold board publish` on the development branch | Refused before any push |
| `hscaffold board publish` on `wip/x` | Refused: outside `feature/`, `bugfix/`, `release/`, `hotfix/` |
| `git push origin develop` by a person | Refused by the generated pre-push hook, and by the host's protection where it has one |
| A commit on the main branch | Refused by the generated pre-commit hook |
| An agent runs `git push --no-verify` | Refused by the agent hook |
| A pull request of `feature/x` to the main branch | Refused by the pull request check (only `release/` and `hotfix/` go to the main branch) |
| A pull request whose title lacks its ticket ID | Refused by the pull request check |
| A release pull request merged by automerge | Allowed |

## 📍 Applies to

[UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md), [UC-F6-05](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-05-give-each-branch-its-verdict-and-prune.md), [UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md), [UC-F9-08](../../../02-functional/f09-team-collaboration/use-cases/uc-f9-08-change-the-shared-configuration-through-a-pull-request.md), [E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md).

## 🚧 Exceptions

- **The person's own bypass.** For one command typed in their own terminal: the first push of the long-lived branches to a new host, or a release tag pushed by hand. An agent never sets it ([REQ-T08-04](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)). The name of the variable is Proposed (`HSCAFFOLD_GITFLOW_BYPASS`, as SimpleERP's `ERP_GITFLOW_BYPASS`).
- **Plain Git.** There is no pull request: the hooks still refuse the direct commit and push, and a person merges the branch into the development branch by a local merge commit of their own. The tool reports that the host cannot enforce the rule ([REQ-T03-05](../../../03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)).
- **CI files.** A pull request that changes the host's pipeline files may be merged only by a person where the host's automation token cannot touch them. It is labelled and left to a person.
- **Draft pull requests** are never merged by the automation.

## 🎛️ Configurable

Partly. `git.main-branch`, `git.development-branch`, `git.branch-prefixes` and `git.automerge-label` name the branches, prefixes and label (all Proposed). A project may not switch the rule off: it may only choose the branch names. Which of the host's protections to also turn on is the team lead's choice, documented per host ([REQ-T08-05](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-05-least-privilege-tokens-documented-per-adapter.md)). Several people: the shared configuration itself changes through a pull request ([BR-F9-05](../../../02-functional/f09-team-collaboration/business-rules/br-f9-05-the-shared-configuration-changes-only-through-a-pull-request.md)).

## ❓ Open questions

[Q10 Hooks on Windows](../../../07-questions/q10-hooks-on-windows.md): how the generated hooks run on Windows.

---

⬆️ [Up](README.md) · ➡️ [BR-F6-02 Moving a card never changes a tracked file](br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
