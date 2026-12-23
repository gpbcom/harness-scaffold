🏠 [Harness-Scaffold specifications](../../README.md) › ⚙️ [Technical capabilities](../README.md) › 📄 T7 Templates and managed files

# ⚙️ T7 Templates and managed files

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

Phase: P1 of the [roadmap](../../00-vision/roadmap/README.md).

## 📑 Summary

Every file the tool writes comes from a template rendered with the project's configuration, is listed in the manifest of its scope with its hash, and is rewritten by `upgrade`; a team's changes live in an overrides folder merged in at every generation; a managed file edited by hand is found by the drift check (D15). An overridden file may be merged in three ways at upgrade ([REQ-T07-07](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-07-three-way-merge-of-an-overridden-managed-file.md)), and the changes a project needs come as one previewed change set ([REQ-T07-08](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-08-changes-a-project-needs-come-as-one-previewed-change-set.md)). Every document takes its icons from one list ([REQ-T07-09](../../03-technical/t07-templates-and-managed-files/requirements/req-t07-09-every-generated-document-takes-its-icons-from-one-list.md)).

## 🔗 Used by

[F1 Project setup](../../02-functional/f01-project-setup/README.md), [F3 Harness lifecycle](../../02-functional/f03-harness-lifecycle/README.md), [F4 Specifications](../../02-functional/f04-specifications/README.md), [F5 Tickets](../../02-functional/f05-tickets/README.md), [F7 Rules and enforcement](../../02-functional/f07-rules-and-enforcement/README.md)

## 📜 Decisions

[D15](../../06-decisions/product/d15-managed-files-plus-overrides.md), [D49](../../06-decisions/product/d49-nothing-written-without-the-person-s-approval.md), [D53](../../06-decisions/product/d53-one-rich-icon-list-for-every-specification-and-ticket-document.md)

## 🗂️ Contents

| | ID | Page | Status |
|---|---|---|---|
| 📌 |  | [Requirements](requirements/README.md) | 🔄 |
| 🔌 |  | [Interfaces](interfaces/README.md) | 🔄 |

---

⬅️ [T6 Orchestrator](../t06-orchestrator/README.md) · ⬆️ [Up](../README.md) · ➡️ [T8 Credentials and safety](../t08-credentials-and-safety/README.md)
