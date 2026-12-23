🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F2-03 Adoption report

# 🗃️ E-F2-03 Adoption report

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

The record of one adoption run: what was scanned, which rules were found and decided, what was backed up and written, and what could not be read. It is the maintainer's and the team's proof of what adoption did.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `run-id` | string | yes | Timestamp-based and unique (Proposed) | `2026-12-03T10-15-02Z` |
| `started-at`, `finished-at` | timestamp | yes | UTC | `2026-12-03T10:15:02Z` |
| `project-root` | string | yes | Absolute path | `/work/acme-api` |
| `tool-version` | string | yes | The `hscaffold` version | `0.8.0` |
| `scan` | object | yes | Languages, package managers, Git host, CI files, AI tool files, specifications, GUI found | `python, uv, github` |
| `rules` | list of [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) | yes | Every rule with its final status | |
| `counts` | object | yes | Rules per status and per origin | `confirmed: 18` |
| `unenforced` | list of ids | yes | Rules with no enforcer ([BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)) | `AR-04` |
| `not-read` | list | yes | Each file or setting not read, with the reason | `branch protection: no token` |
| `backups` | list | yes | Original path, backup path, SHA-256 | `CLAUDE.md -> .hscaffold/adoption/backups/.../CLAUDE.md` |
| `installed` | list | yes | Files written, from the manifest | `.claude/rules/index.md` |
| `inference` | object | no | AI tool, whether it ran, the folder-unchanged check, cost if known ([Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md)) | `ran, unchanged` |
| `doctor` | object | yes | Result of the doctor run | `passed` |

## 🧬 Relations

Holds many [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) (and through them [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)). Refers to the manifest [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) for the installed files.

## ♻️ Lifecycle

Created at the start of a run, updated as steps end, written at the end of [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md) (also after a cancelled or failed run, with its outcome). A later run writes a new report; the old ones are kept.

## 📍 Where it is stored

`.hscaffold/adoption/report.md` for people and `.hscaffold/adoption/report.json` for tools (Proposed), in the project. It holds no secret and is listed in the manifest.

## 🛂 Format and validation

Markdown from a JSON model. A report that holds a secret pattern is refused ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)). Paths use forward slashes.

## 🔗 Used by

[UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md), [UC-F2-07](../../../02-functional/f02-project-adoption/use-cases/uc-f2-07-install-the-harness-on-the-adopted-project.md), and the screen [S-F2-03](../../../02-functional/f02-project-adoption/screens/s-f2-03-adoption-report.md).

## ❓ Open questions

[Q11](../../../07-questions/q11-cost-limits-of-agent-runs.md) (cost limits of the inference run).

---

⬅️ [E-F2-02 Rule source](e-f2-02-rule-source.md) · ⬆️ [Up](README.md)
