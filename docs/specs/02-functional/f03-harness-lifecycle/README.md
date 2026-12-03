🏠 [Harness-Scaffold specifications](../../README.md) › 🧩 [Functional capabilities](../README.md) › ♻️ F3 Harness lifecycle

# ♻️ F3 Harness lifecycle

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P1 of the [roadmap](../../00-vision/roadmap/README.md).

## Summary

After setup, the harness lives with the project: `hscaffold upgrade` rewrites the managed files from a newer engine, a team customises a generated file through an override that no upgrade loses, the AI coding tool files are installed at project or global scope, CI fails on a generated file edited by hand, `doctor` diagnoses an installation and `uninstall` removes it cleanly.

## Scope

- **Upgrade:** a preview of the changes, then the managed files rewritten, overrides merged.
- **Overrides:** a team's changes kept in an overrides folder, merged at every generation.
- **Scopes:** project scope in the repository, global scope in the user's configuration, the project winning over the global.
- **Drift:** a check, run in CI, that fails on a managed file edited by hand.
- **Doctor and uninstall:** a report of what is installed and healthy; a removal of exactly the managed files.
- **Change after setup:** add or remove a language, an adapter or a module.

## Personas

[U01 Team lead](../../01-users/personas/u01-team-lead.md), [U04 Platform engineer](../../01-users/personas/u04-platform-engineer.md), [U02 Developer](../../01-users/personas/u02-developer.md).

## Out of scope

- The first setup: F1.
- Upgrading `hscaffold` itself: T10.

## Technical capabilities used

- [T5 AI coding tool adapters](../../03-technical/t05-ai-coding-tool-adapters/README.md)
- [T7 Templates and managed files](../../03-technical/t07-templates-and-managed-files/README.md)
- [T9 Terminal experience](../../03-technical/t09-terminal-experience/README.md)

## Decisions

[D15](../../06-decisions/product/d15-managed-files-plus-overrides.md), [D24](../../06-decisions/product/d24-project-or-global-scope.md)

## Contents

| | ID | Page | Status |
|---|---|---|---|
| 📝 |  | [Use cases](use-cases/README.md) | 🔄 |
| 🔀 |  | [Flows](flows/README.md) | 🔄 |
| 📏 |  | [Business rules](business-rules/README.md) | 🔄 |
| 🗃️ |  | [Data](data/README.md) | 🔄 |
| 🖥️ |  | [Terminal screens](screens/README.md) | 🔄 |

---

⬅️ [F2 Project adoption](../f02-project-adoption/README.md) · ⬆️ [Up](../README.md) · ➡️ [F4 Specifications](../f04-specifications/README.md)
