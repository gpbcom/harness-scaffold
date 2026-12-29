🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 🗂️ F6 Board, GitFlow and release

# 🧩 F6 Board, GitFlow and release

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P6 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

The roadmap lives on the team's project-management tool as one item per phase, epic and ticket, moved between columns as the tickets progress; branches follow GitFlow on the team's Git host, published with automerge pull requests; a release reaches the main branch by itself with its changelog and notes; customers report issues through forms that wait for a maintainer's approval.

## 🧺 Scope

- **Board:** created from the roadmap, kept in step with the tickets, shown in the terminal.
- **GitFlow:** feature, bugfix, release and hotfix branches; long-lived branches changed only through pull requests; branch verdicts and pruning.
- **Release:** every suite run, changelog, notes and test reports written, merged, tagged and published; optional releases defined in the roadmap, each reached when its step is reached, with its artefacts built by the language packs and its release note ([D62](../../06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)).
- **Customer issues:** issue forms and the approval label.
- **Pull request watch:** every open pull request with its CI, review and merge status, babysat on a schedule the person sets in their desktop app, and the simple comments of the team fixed through the ticket flow ([UC-F6-08](use-cases/uc-f6-08-babysit-the-open-pull-requests-on-a-schedule.md), [D60](../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md)).

## 👤 Personas

[U01 Team lead](../../01-users/personas/u01-team-lead.md), [U05 Product owner](../../01-users/personas/u05-product-owner.md), [U02 Developer](../../01-users/personas/u02-developer.md).

## 🚫 Out of scope

- Running the tickets: F5.

## ⚙️ Technical capabilities used

- [⚙️ T3 Git host adapters](../../03-technical/t03-git-host-adapters/README.md)
- [⚙️ T4 Project-management adapters](../../03-technical/t04-project-management-adapters/README.md)
- [⚙️ T8 Credentials and safety](../../03-technical/t08-credentials-and-safety/README.md)

## 📜 Decisions

[D5](../../06-decisions/product/d5-git-hosts-of-the-first-release.md), [D6](../../06-decisions/product/d6-project-management-tools-of-the-first-release.md), [D60](../../06-decisions/product/d60-claude-desktop-and-chatgpt-desktop.md), [D62](../../06-decisions/product/d62-optional-releases-defined-in-the-roadmap.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | ✅ |

---

⬅️ [F5 Tickets](../f05-tickets/README.md) · ⬆️ [Up](../README.md) · ➡️ [F7 Rules and enforcement](../f07-rules-and-enforcement/README.md)
