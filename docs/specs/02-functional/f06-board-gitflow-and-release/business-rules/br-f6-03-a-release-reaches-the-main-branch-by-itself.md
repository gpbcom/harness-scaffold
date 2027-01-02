🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F6-03 A release reaches the main branch by itself

# 📏 BR-F6-03 A release reaches the main branch by itself

**Status:** ✅ specified

**Built:** ⬜ not yet: `release.first-version`, `release.groups`, `release.notes-dir`.

## 🗣️ Statement

A release reaches the main branch by itself: the person starts it once, every suite runs, the changelog, the release notes and the test reports are written, and the host merges it, tags it, publishes it and brings it back, with no commit and no merge by hand. No release reaches the main branch without its test reports.

## 💭 Why

When a release needs a person to branch, write the notes, merge, tag and merge back by hand, the main branch stays far behind the development branch, and the notes and reports are whatever someone remembers to write. It generalises the source project's TKT-26.

## 🔎 Examples

| Case | Result |
| --- | --- |
| Every suite passes | Files written, pull request merged, tag and release published, way back merged |
| One suite fails | No tag, no release branch, no merge |
| CI left no test report | The notes are not written, and nothing reaches the main branch |
| The release credential is missing | The command stops at once and says it is the person's to create |
| The person edits `CHANGELOG.md` on the release branch by hand | Refused by the branch rules |
| A `feature/` branch opens a pull request to the main branch | Refused: only `release/` and `hotfix/` go there |
| Plain Git | The files are written locally, the merge, tag and publication are listed as not done |

## 📍 Applies to

[UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [FL-F6-02](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md), [E-F6-03](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-03-release.md), [BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md).

## 🚧 Exceptions

- **Plain Git and hosts with no release feature.** The tool writes the files and lists the steps a person does. It never merges, tags or publishes for a person.
- **A hotfix** reaches the main branch the same way and is brought back to the development branch.
- **A person releasing by hand** after a failure of the automation uses their own bypass for one command ([BR-F6-01](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-01-long-lived-branches-change-only-through-pull-requests.md)).

## 🎛️ Configurable

The version scheme, the first version, the notes folder and the changelog's groups: `release.first-version`, `release.notes-dir`, `release.groups`. The rule itself, with its test reports, is not configurable. Who may start a release is a role ([BR-F9-02](../../../02-functional/f09-team-collaboration/business-rules/br-f9-02-only-the-people-named-for-an-approval-may-give-it.md)).

## ❓ Open questions

None.

---

⬅️ [BR-F6-02 Moving a card never changes a tracked file](br-f6-02-moving-a-card-never-changes-a-tracked-file.md) · ⬆️ [Up](README.md) · ➡️ [BR-F6-04 A branch is deleted only after a backup](br-f6-04-a-branch-is-deleted-only-after-a-backup.md)
