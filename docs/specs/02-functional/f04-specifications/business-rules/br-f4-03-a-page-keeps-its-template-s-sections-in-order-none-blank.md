🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📏 [Business rules](README.md) › 📏 BR-F4-03 A page keeps its template's sections, in order, none blank

# 📏 BR-F4-03 A page keeps its template's sections, in order, none blank

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🗣️ Statement

A page keeps the `##` sections of its template, with the template's headings and in its order, and no section is blank: a section with nothing to say reads "None" with a short reason, or links a question.

## 💭 Why

A page with a missing or blank section hides a point nobody thought about. The checks can only refuse what the template names, and agents and people write pages that read alike, so that a reader finds the same point in the same place on every page ([D25](../../../06-decisions/product/d25-spec-templates-adapted-to-a-developer-tool.md)).

## 🔎 Examples

| Case | Result |
| --- | --- |
| A use case with all 23 sections of its template, in order | Passes |
| `## Error flows` left empty | Fails: blank section |
| `## Error flows` reads "None: the command makes no network call." | Passes |
| `## Main flow` placed before `## Preconditions` | Fails: out of order |
| A `## Notes` section added after the last template section | Passes only if the template allows it (Proposed: extra sections are refused, as the generator writes the template's sections only) |
| A page whose kind has no template | Not checked for sections, and reported |

## 📍 Applies to

[UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md), [UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md).

## 🚧 Exceptions

- The title, the status line, the breadcrumb and the footer are not template sections: they are checked as navigation.
- A page drawn from the code keeps the same sections and is marked `🔄 drawn from the code` ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🎛️ Configurable

Yes, through the templates: a project that overrides a template ([BR-F4-06](../../../02-functional/f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)) changes its sections, and the check follows the project's template. It cannot switch the check off for a kind that has a template.

## ❓ Open questions

None.

---

⬅️ [BR-F4-02 IDs never change and are never reused](br-f4-02-ids-never-change-and-are-never-reused.md) · ⬆️ [Up](README.md) · ➡️ [BR-F4-04 Nothing is invented](br-f4-04-nothing-is-invented.md)
