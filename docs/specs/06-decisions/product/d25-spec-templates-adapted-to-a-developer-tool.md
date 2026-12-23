🏠 [Harness-Scaffold specifications](../../README.md) › 📜 [Decisions](../README.md) › 🧩 [Product](README.md) › 📜 D25 Specification templates adapted to a developer tool

# 📜 D25 Specification templates adapted to a developer tool

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗺️ Context

SimpleERP's templates are made for an ERP: notifications, audit events, permissions, MCP and A2A exposure, regulatory references, screens of a web application. Harness-Scaffold is a command line.

## ⚖️ Options

| Option | Trade-off |
|---|---|
| SimpleERP's templates unchanged | Identical format, but many sections empty or forced |
| **SimpleERP's templates adapted (Proposed)** | Same kinds, IDs and rules; the use case gains commands, files written and adapters, the screen becomes a terminal screen, an interface template is added, the ERP-only kinds (list view, journey, component, country rule) are left out |

## 🔑 Choice

Harness-Scaffold's specifications use SimpleERP's templates adapted to a developer tool (Proposed).

## 🖋️ Decided by

Proposed by Claude on 2026-12-03, waiting for the owner's confirmation.

## 🌱 Consequences

- The adapted templates are in [🧱 Templates](../../_templates/README.md).
- The specifications module of Harness-Scaffold ships templates a project may override ([BR-F4-06](../../02-functional/f04-specifications/README.md)).

## 🔗 Related

[Templates](../../_templates/README.md)

---

⬅️ [D24 Project or global scope for the AI coding tool](d24-project-or-global-scope.md) · ⬆️ [Up](README.md) · ➡️ [D27 Several people work on one project with the tool](d27-several-people-work-with-the-tool.md)
