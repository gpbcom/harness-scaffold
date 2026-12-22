# 🎫 T6.07: Customer issue forms and the approval label

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.07](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed dates (sprints are ordering groups): branches, release, customer issues and teamwork
- **Epic:** [E6.2 GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): publishing, branch verdicts, the release and the customer issue forms

## 🔭 What it delivers

- The issue forms of each host that a customer fills to report a bug or ask a feature, generated as managed files with the host adapter's issue form call, as [UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md) states. The call is `issue_form_files` of the [Git host interface](../../technical/interfaces/git-host.md#operations). The code is in `src/hscaffold/module/board/issue/`, with the templates in `src/hscaffold/extension/adapter/git/github/templates/issue_forms/`, `.../gitlab/templates/issue_forms/` and `.../bitbucket/templates/issue_forms/`, and its tests in `tests/module/board/issue/`.
- An issue an agent creates carries an approval label and stays in the first column until a maintainer removes it, as [UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md) states.
- No agent removes the label: the adapter's role guard refuses the call and logs the refusal, as [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) states.
- The form files are listed in the manifest, as [UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F6-07 Report a customer issue](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md)
- [📏 BR-F6-05 One board item per phase, epic and ticket](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md)
- [📏 BR-F6-02 Moving a card never changes a tracked file](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md)
- [🗃️ E-F6-01 Board item](../../specs/02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📌 REQ-T03-01 One interface for every Git host](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-01-one-interface-for-every-git-host.md)
- [📌 REQ-T03-02 GitHub](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-02-github.md)
- [📌 REQ-T03-03 GitLab](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-03-gitlab.md)
- [📌 REQ-T03-04 Bitbucket](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-04-bitbucket.md)
- [📌 REQ-T03-05 Plain Git, with the hosting features off](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-05-plain-git-with-the-hosting-features-off.md)
- [🔌 I-T03-01 Git host adapter interface](../../specs/03-technical/t03-git-host-adapters/interfaces/i-t03-01-git-host-adapter-interface.md)
- [📝 UC-F3-04 Check for hand-edited managed files](../../specs/02-functional/f03-harness-lifecycle/use-cases/uc-f3-04-check-for-hand-edited-managed-files.md)

## 🏗️ Technical pages it builds on

- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): `issue_form_files` and `create_issue`, which belong to the `issue-forms` capability, `ensure_label`, and the reserved operations and degradations that refuse an agent and report a host with no issue form.
- [🏗️ GitLab adapter](../../technical/adapters/gitlab.md#what-the-adapter-does): its issue form is a Markdown issue template with no form fields.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the board module and the host templates sit.

## 🖥️ Screens touched

- ➖ No screen: the customer uses the host's own form, as UC-F6-07 says under "Terminal screens".

## 📊 Budgets touched

- [🔐 Security](../../specs/05-non-functional/security.md#measure): an agent's credential never holds the right to remove the approval label, and the refusal is logged (NFR-SEC-03).
- [🕶️ Privacy](../../specs/05-non-functional/privacy.md): the form asks for no personal data and says to mask logs and screenshots.

## ☑️ Acceptance criteria

1. **Given** a project on each of GitHub, GitLab and Bitbucket, **when** the forms are generated, **then** each host's form file is rendered and passes its schema. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
2. **Given** the generated forms, **when** the manifest is read, **then** the form files are listed in it. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
3. **Given** an issue created through the adapter by an agent, **when** it is read, **then** it carries the approval label and sits in the first column. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
4. **Given** the agent role, **when** it calls the removal of the approval label, **then** the call is refused and the refusal is logged. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
5. **Given** a maintainer removes the label, **when** the issue is read, **then** it may be planned. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
6. **Given** the bug form, **when** it is rendered, **then** it requires the description and two confirmations, and warns against secrets and personal data. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
7. **Given** the configuration of the forms, **when** it is rendered, **then** blank issues are off and the security policy is linked. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
8. **Given** `git.host: plain`, **when** the forms are generated, **then** none is written and the feature is listed as off. ([📏 BR-F6-05](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-05-one-board-item-per-phase-epic-and-ticket.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))
9. **Given** the board tool is down when an issue is created, **when** the issue is made, **then** it still exists on the host and the failure is reported. ([📏 BR-F6-02](../../specs/02-functional/f06-board-gitflow-and-release/business-rules/br-f6-02-moving-a-card-never-changes-a-tracked-file.md), [📝 UC-F6-07](../../specs/02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-07-report-a-customer-issue.md))

## 🚫 Out of scope

- The board created from the roadmap and the first column of the board, see [T6.01](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The moves of a card as a ticket progresses, see [T6.02](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The maintainers who may remove the label, as named by the project, see [T6.08](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17) and [T6.11](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Turning an issue into a ticket of the roadmap, see [UC-F5-01](../../specs/02-functional/f05-tickets/use-cases/uc-f5-01-open-a-ticket-from-the-roadmap.md).

## 🧐 Assumptions

- The configuration keys `board.approval-label` (`needs-maintainer-approval`), `board.issue-labels` (`USER-REPORTED-BUG`, `USER-FEATURE-REQUEST`) and `board.issue-forms` (`true`) are Proposed in UC-F6-07, and the Proposed values are followed as the most conservative option.
- The exact rendering of the forms per host is Proposed in UC-F6-07. GitHub gets YAML issue forms and a configuration, GitLab gets Markdown issue templates, and a host or tool that offers less is reported as a degradation.
- The roadmap row names Bitbucket templates, while REQ-T03-04 says Bitbucket cannot render an issue form. The ticket renders what the host offers and reports the rest as a degradation a test can read, never skipping it silently.
- The approval label's colour and description are not set by the specifications. The adapter creates the label at first use with the ones the ticket chooses, noted in its plan.
- Adding the issue to the board's first column is done by the host's automation or the adapter, and a failure is repaired by `hscaffold board sync`, which UC-F6-07 names but the roadmap does not assign to this ticket. This ticket reports the failure and does not build the sync.
- The roadmap row names no design page of `docs/technical/` for the issue forms. The Git host interface page and the GitLab adapter page are the closest, and the use case carries the behaviour.
