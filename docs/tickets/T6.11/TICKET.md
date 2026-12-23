# 🎫 T6.11: Approvals by the people named for them

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T6.11](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18) in [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Phase:** [🛣️ P6: Board, GitFlow and release](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md)
- **Sprint:** [S18](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18), no fixed dates (sprints are ordering groups): branches, release, customer issues and teamwork
- **Epic:** [E6.3 Working as a team](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#epics): the people and their approval roles, the claim of a ticket, the start rule across every person's tickets, approvals by the people named for them, and everyone's work in progress

## 🔭 What it delivers

- Every approval of a plan, of code (the push) and of a release is given only by a person who holds a role named for it, as [BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md) states. The code is in `src/hscaffold/module/ticket/approval/`, `src/hscaffold/module/ticket/plan/`, `src/hscaffold/module/ticket/push/approval/` and `src/hscaffold/module/board/release/`, with tests in `tests/module/ticket/approval/`.
- Each approval is recorded with the name of the person and the time, kept with the ticket's other files and never rewritten, as [BR-F9-03](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md) and [E-F9-04](../../specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md) state.
- The person is found through the account of the Git host adapter, as [REQ-T03-07](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md) states.
- A release asks the person named for releases, as [UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md) states (alternative flow 1c).
- An agent never gives an approval, as [REQ-T08-04](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md) states.

## 📚 Features, use cases and business rules

- [📝 UC-F9-05 Approve as the person named for it](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md)
- [📏 BR-F9-02 Only the people named for an approval may give it](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)
- [📏 BR-F9-03 Every approval records who gave it and when](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)
- [🗃️ E-F9-04 Approval](../../specs/02-functional/f09-team-collaboration/data/e-f9-04-approval.md)
- [🗃️ E-F9-01 Person](../../specs/02-functional/f09-team-collaboration/data/e-f9-01-person.md)
- [🗃️ E-F9-02 Role](../../specs/02-functional/f09-team-collaboration/data/e-f9-02-role.md)
- [📌 REQ-T03-07 The person behind each account](../../specs/03-technical/t03-git-host-adapters/requirements/req-t03-07-the-person-behind-each-account.md)
- [📌 REQ-T08-04 Agents never take the actions reserved to a person](../../specs/03-technical/t08-credentials-and-safety/requirements/req-t08-04-agents-never-take-the-actions-reserved-to-a-person.md)
- [📜 D27 Several people work on one project with the tool](../../specs/06-decisions/product/d27-several-people-work-with-the-tool.md)

## 🏗️ Technical pages it builds on

- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md): the layers and folders of `src/hscaffold/` where the approval code sits.
- [🏗️ Git host interface](../../technical/interfaces/git-host.md#operations): its `accounts` capability (`current_account`, `find_account`, `approvals`), through which the person behind an approval is found.

## 🖥️ Screens touched

- ➖ No screen: the roadmap row names none, and the use case UC-F9-05 (linked above) says the command prints one line.

## 📊 Budgets touched

- [💻 Platforms](../../specs/05-non-functional/platforms.md#measure): the roadmap row asks the tests to pass on three systems.
- [🔐 Security](../../specs/05-non-functional/security.md#measure): an agent never approves, and the refusal message names people, never tokens.

## ☑️ Acceptance criteria

1. **Given** a person who holds only the `developer` role, **when** they approve a plan, **then** it is refused, the ticket does not move and the roles that may approve are listed. ([📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))
2. **Given** a person named for the approval, **when** they approve, **then** it is written with their name, their role and the time, and `PROGRESS.md` shows the event. ([📏 BR-F9-03](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))
3. **Given** a release, **when** the approval is asked, **then** it asks the person named for releases and refuses one who does not hold the role. ([📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))
4. **Given** an approval line written by hand by a person without the role, **when** the next run starts, **then** it is refused. ([📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))
5. **Given** an approval already recorded, **when** a second approval of the same subject is given, **then** a second record is added and the first is kept unchanged. ([📏 BR-F9-03](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))
6. **Given** a plan changed after it was shown, **when** it is approved, **then** it is refused. ([📏 BR-F9-03](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))
7. **Given** an agent, **when** it calls the approval, **then** the guard refuses it. ([📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))
8. **Given** the same project on Windows, macOS and Linux, **when** the tests run, **then** they pass on the three systems. ([📏 BR-F9-02](../../specs/02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md), [📝 UC-F9-05](../../specs/02-functional/f09-team-collaboration/use-cases/uc-f9-05-approve-as-the-person-named-for-it.md))

## 🚫 Out of scope

- The people, their roles and their Git host accounts, see [T6.08](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- Claiming a ticket, see [T6.09](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s17).
- The start rule across every person's tickets, see [T6.10](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- Everyone's work in progress on the terminal, see [T6.12](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).
- The release itself (changelog, notes, workflow), see [T6.06](../../specs/00-vision/roadmap/phases/07-p6-board-gitflow-and-release.md#s18).

## 🧐 Assumptions

- The key names `team.approvers.plan`, `team.approvers.push` and `team.approvers.release`, and the path `docs/tickets/<ID>/approvals.json`, are Proposed in the specifications; the ticket follows them as the most conservative option.
- The fall back to the Git user when the host is unreachable (`identity: git config`) is Proposed in BR-F9-03; it is built only as that page says, with the record stating it.
- The detection of an edited past record by its hash is Proposed in BR-F9-03; it is not a criterion here.
- No design page of `docs/technical/` describes the approval record; the Git host interface page and the specifications carry the rules.
