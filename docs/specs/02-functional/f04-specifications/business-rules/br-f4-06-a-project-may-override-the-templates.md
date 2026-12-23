🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-06 A project may override the templates

# 📏 BR-F4-06 A project may override the templates

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A project may override the templates: a template placed in the project's overrides folder replaces the shipped template of the same kind, and the page creation and the checks use the project's template.

## 💭 Why

Harness-Scaffold's templates are adapted to a developer tool ([D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)), and a project, for example a web application with its own kinds of screen, needs other sections. Overrides are the one way a team changes a managed file without losing the change at the next upgrade ([D15](../../../06-decisions/product/d15-managed-files-plus-overrides.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| `specs.templates/use-case.md` adds a `## Permissions` section | New use cases have it, and the check requires it |
| An override of a kind that does not exist in the shipped templates | A new kind of page, created and checked from the override |
| An override removes a section that a shipped check relies on (the flowchart of [BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)) | Fails: the check for flowcharts of use cases and flows cannot be removed |
| `hscaffold upgrade` brings a new shipped template while an override exists | The override still wins, and the preview shows the difference |

## 📍 Applies to

[UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md), [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [E-F3-02](../../../02-functional/f03-harness-lifecycle/data/e-f3-02-override.md).

## 🚧 Exceptions

- The sections `## Flowchart` and `## Sequence diagram` of a use case and a flow cannot be removed by an override ([D29](../../../06-decisions/product/d29-flowcharts-are-mandatory.md)).
- A template with no section at all is refused.

## 🎛️ Configurable

Yes: `specs.templates` names the overrides folder (Proposed key), laid out as in [I-T07-01](../../../03-technical/t07-templates-and-managed-files/interfaces/i-t07-01-template-and-override-layout.md). A project's own kind needs an ID prefix, declared in the same place (Proposed).

## ❓ Open questions

None.

---

⬅️ [BR-F4-05 Every item the code adds is specified](br-f4-05-every-item-the-code-adds-is-specified.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-07 Every use case and every flow has its flowchart](br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)
