🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 📄 T7 Templates and managed files

# 📄 T7 Templates and managed files

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P1 of the [roadmap](../../00-vision/roadmap/README.md).

## Summary

Every file the tool writes comes from a template rendered with the project's configuration, is listed in the manifest of its scope with its hash, and is rewritten by `upgrade`; a team's changes live in an overrides folder merged in at every generation; a managed file edited by hand is found by the drift check (D15).

## Used by

[F1 Project setup](../../02-functional/f01-project-setup/README.md), [F3 Harness lifecycle](../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../02-functional/f04-specifications/README.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md)

## Decisions

[D15](../../06-decisions/product/d15-managed-files-plus-overrides.md)

## Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |
| 🔌 |  | [Interfaces](interfaces/README.md) | 🔄 |

---

⬅️ [T6 Orchestrator](../t06-orchestrator/README.md) · ⬆️ [Up](../README.md) · ➡️ [T8 Credentials and safety](../t08-credentials-and-safety/README.md)
