🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🗂️ [F6 Board, GitFlow and release](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F6-03 Release

# 🗃️ E-F6-03 Release

**Status:** ✅ specified

## 🧭 Purpose

A release is the record of one version's passage from the development branch to the main branch: its version, its suites' results, the files written, the pull requests and the tag. The command reads it from the host to report, and the notes and the changelog are written from it ([BR-F6-03](../../../02-functional/f06-board-gitflow-and-release/business-rules/br-f6-03-a-release-reaches-the-main-branch-by-itself.md)).

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `version` | string | yes | `x.y.z`, above the last tag, not already tagged | `1.2.0` |
| `tag` | string | yes | `v<version>` | `v1.2.0` |
| `branch` | string | yes | `release/<version>` | `release/1.2.0` |
| `from-commit` | string | yes | The development branch's commit the suites ran on | `a1b2c3d` |
| `last-tag` | string | no | The previous release, none for the first | `v1.1.0` |
| `started-by` | person | yes | Who confirmed it ([E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md)) | `ana` |
| `suites` | list | yes | Per suite: name, passed, failed, skipped, time | `python: 412, 0, 3, 91 s` |
| `verdict` | `passed` or `failed` | yes | `passed` only when every suite passed | `passed` |
| `changelog-section` | text | yes | One line per pull request merged since the last tag, grouped by kind | |
| `notes-path` | path | yes | `docs/releases/v<version>/RELEASE_NOTES.md` | |
| `report-path` | path | yes | `docs/releases/v<version>/TEST_REPORT.md` | |
| `raw-reports-dir` | path | yes | `docs/releases/v<version>/tests/` | |
| `pull-requests` | list | yes | The release pull request and the way back, with state | `#230 merged, #231 merged` |
| `definition` | version | no | The release definition it makes, none for a release by hand ([E-F6-05](e-f6-05-release-definition.md)) | `1.2.0` |
| `artefacts` | list | no | Per artefact: name, kind, file, SHA-256, where it is published, state (`built`, `attached`, `published`, `failed`) ([BR-F6-11](../business-rules/br-f6-11-every-release-produces-its-artefacts-and-its-release-note.md), Proposed) | `wheel, package, hscaffold-1.2.0-py3-none-any.whl, 3a7b..., pypi, published` |
| `state` | see Lifecycle | yes | | `published` |

## 🧬 Relations

- The tickets delivered are the board items merged since the last tag ([E-F6-01](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-01-board-item.md)), and appear in the notes with the features, use cases and rules they deliver.
- The release branch has a verdict ([E-F6-02](../../../02-functional/f06-board-gitflow-and-release/data/e-f6-02-branch-verdict.md)) like any branch.
- It records the approval of the person who started it ([E-F9-04](../../../02-functional/f09-team-collaboration/data/e-f9-04-approval.md)).

## ♻️ Lifecycle

| State | Means |
| --- | --- |
| `requested` | The person confirmed, the workflow is started |
| `testing` | Every suite is running |
| `failed` | A suite failed: no tag, no branch, no merge. Terminal until a new run |
| `written` | The files are on the release branch |
| `merged` | The pull request is merged into the main branch |
| `tagged` | The tag exists |
| `published` | The host's release exists with the notes |
| `returned` | The way back is merged and the release branch is deleted. Terminal |

## 📍 Where it is stored

On the host: the workflow's run, the pull requests, the tag, the host's release. In the repository, only the files above. The tool keeps no state of its own, so the command can be run again on any machine.

## 🛂 Format and validation

The notes and report are Markdown, the raw reports are the language packs' own formats (for Python the JUnit XML of the tests, for TypeScript the reports of the test runner). The writing step refuses to write when a suite has no report, and a version that does not match `x.y.z` or is not above the last tag is refused with the tag it clashes with.

## 🔗 Used by

[UC-F6-06](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-06-release-a-version.md), [FL-F6-02](../../../02-functional/f06-board-gitflow-and-release/flows/fl-f6-02-release-a-version.md).

## ❓ Open questions

None.

---

⬅️ [E-F6-02 Branch verdict](e-f6-02-branch-verdict.md) · ⬆️ [Up](README.md) · ➡️ [E-F6-04 Pull request watch](e-f6-04-pull-request-watch.md)
