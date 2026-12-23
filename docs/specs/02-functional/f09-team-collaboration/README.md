🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 👥 F9 Team collaboration

# 🧩 F9 Team collaboration

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P6 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

Several people work on one project with the tool at the same time, each on their own machine: the project names its people and who approves what; a person claims a ticket, seen by everyone through the board; the start rule holds across every person's open tickets, not only one checkout's; plans, pushes and releases are approved by the people named for them, each approval recorded with its author; everyone sees who works on what; the shared configuration changes only through a pull request, while each person keeps their own credentials and personal settings.

## 🧺 Scope

- **People and roles:** the people of the project, matched to their Git host accounts, and the roles that approve plans, code and releases.
- **Claims:** one person per ticket, the claim on the board item, released when the ticket is done, handed over or left idle.
- **Several machines:** each person runs tickets from their own clone; the start rule reads every person's open tickets and pull requests through the adapters.
- **Approvals:** given only by the people named for them, recorded with their name and time.
- **Shared and personal settings:** `harness.yaml` and the overrides are shared and changed by pull request; credentials, personal settings and the global scope stay with each person.
- **Joining:** a newcomer installs `hscaffold`, stores their credentials and is ready with `doctor`.

## 👤 Personas

[U01 Team lead](../../01-users/personas/u01-team-lead.md), [U02 Developer](../../01-users/personas/u02-developer.md), [U05 Product owner](../../01-users/personas/u05-product-owner.md), [U04 Platform engineer](../../01-users/personas/u04-platform-engineer.md).

## 🚫 Out of scope

- Running one ticket: F5.
- The board itself: F6.

## ⚙️ Technical capabilities used

- [⚙️ T3 Git host adapters](../../03-technical/t03-git-host-adapters/README.md)
- [⚙️ T4 Project-management adapters](../../03-technical/t04-project-management-adapters/README.md)
- [⚙️ T6 Orchestrator](../../03-technical/t06-orchestrator/README.md)
- [⚙️ T8 Credentials and safety](../../03-technical/t08-credentials-and-safety/README.md)

## 📜 Decisions

[D27](../../06-decisions/product/d27-several-people-work-with-the-tool.md), [D24](../../06-decisions/product/d24-project-or-global-scope.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬅️ [F8 QA persona fleet](../f08-qa-persona-fleet/README.md) · ⬆️ [Up](../README.md) · ➡️ [F10 UI mock-ups and screenshots](../f10-ui-mock-ups-and-screenshots/README.md)
