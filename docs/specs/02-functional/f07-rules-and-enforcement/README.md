🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › 📏 F7 Rules and enforcement

# 🧩 F7 Rules and enforcement

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P3 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

The harness's rules are an index every agent session loads and one page per rule (rule, why, check), each naming its enforcers: tests, scripts, hooks, workflows, CI, and agents' reading, at least one of them not an agent. The language packs bring their own rules and convention tests; hooks format and check each edited file; a gap found in the harness is closed with its fix, a failing test and a rule; a phase ends with an efficiency report.

## 🧺 Scope

- **Rules:** index and pages, rendered into each AI coding tool's instructions, within a byte budget.
- **Enforcement:** the registry of enforcers, the convention tests of the language packs, hooks on edit.
- **Gaps and efficiency:** the gap-to-rule loop; the efficiency report of a phase with its ranked levers.

## 👤 Personas

[U01 Team lead](../../01-users/personas/u01-team-lead.md), [U02 Developer](../../01-users/personas/u02-developer.md), [U03 Maintainer of an existing project](../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🚫 Out of scope

- Rules extracted from an existing project: F2.

## ⚙️ Technical capabilities used

- [⚙️ T2 Language packs](../../03-technical/t02-language-packs/README.md)
- [⚙️ T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)
- [⚙️ T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)

## 📜 Decisions

[D9](../../06-decisions/product/d9-modules-of-the-first-release.md), [D21](../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md), [D45](../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md), [D53](../../06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md), [D57](../../06-decisions/product/d57-code-graphs-are-drawn-only-when-a-phase-ends.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬅️ [F6 Board, GitFlow and release](../f06-board-gitflow-and-release/README.md) · ⬆️ [Up](../README.md) · ➡️ [F8 QA persona fleet](../f08-qa-persona-fleet/README.md)
