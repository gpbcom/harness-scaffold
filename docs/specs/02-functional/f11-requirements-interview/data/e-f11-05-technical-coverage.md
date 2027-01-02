🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F11-05 Technical coverage

# 🗃️ E-F11-05 Technical coverage

**Status:** ✅ specified

## 🧭 Purpose

The technical coverage maps every technical topic the project the engine was extracted from covers (in its technical capabilities and challenges, its
non-functional pages, its decisions, its design pages, and its coding rules, harness, CI, infrastructure and UX) to the
topics of the question catalogue that cover it. It is how the tool proves, and keeps proving, that the technical part of
the interview covers everything the source project covers, as the owner decided
([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)). The page
[technical coverage](../technical-coverage.md) is rendered from it.

## 🏷️ Fields

One row per topic of the source project:

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `topic` | Text | Yes | The source project's topic as its source names it; unique with its `source` | `REQ-T01-01 A database, bucket and vector collection per company` |
| `group` | `1` to `5` | Yes | 1 technical capabilities and challenges, 2 non-functional pages, 3 decisions, 4 design pages, 5 coding rules, harness, CI, infrastructure and UX | `1` |
| `source` | Text | Yes | The path of the file or folder in the source project's repository, from its root; written as text, never as a link | `docs/specs/03-technical/t01-companies-and-data-isolation/requirements/req-t01-01-company-stores.md` |
| `covered-by` | List of topic IDs | Yes | At least one; each a released `TT-nn` or `FT-nn` of [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md) | `[TT-29, TT-34]` |
| `gap` | Text | No | Set only for a topic judged out of a generic tool's scope, with its reason; then `covered-by` is empty | `None` |
| `checked-against` | Text | Yes, once per file | The source project's commit or date the list was last checked against | `2026-12-03` |

## 🧬 Relations

- Its `covered-by` IDs are topics of the question catalogue,
  [E-F11-02](../../../02-functional/f11-requirements-interview/data/e-f11-02-question-catalogue.md), each a
  [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md).
- It is the evidence of
  [BR-F11-02](../../../02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md).

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Covered | The row names at least one released catalogue topic | Written with the catalogue (P2) |
| Uncovered | The row names no topic, or a topic the catalogue no longer holds | A change to the catalogue; the test fails |
| Gap | The row is judged out of a generic tool's scope, with its reason, confirmed by the owner | The owner |
| Missing | A topic the source project covers has no row | A new topic in the source project; found when the list is re-checked |

The list is written with the catalogue and re-checked in phase P10, against the source project's specifications, design pages,
rules and harness of that day, before the source project moves onto the tool.

## 📍 Where it is stored

the section `interview-coverage.<project>` of `src/hscaffold/conf/app.yaml`, data shipped with the tool, beside the catalogue's section ([D56](../../../06-decisions/technical/d56-the-engine-s-data-and-templates-in-one-conf-folder.md)).
It is never copied into a project: a project's interview uses the catalogue, and the coverage only constrains how the
catalogue changes.

## 🛂 Format and validation

YAML, rendered to the Markdown tables of [technical coverage](../technical-coverage.md). A test of the tool:

- fails on a row whose `covered-by` is empty and whose `gap` is not set;
- fails on a `covered-by` ID the catalogue does not hold, or holds as deprecated;
- fails on a duplicate row, or a `group` outside 1 to 5;
- fails when the rendered page differs from the data.

Each failure names the row, the field and the reason.

## 🔗 Used by

The tool's own tests, and the re-check of phase P10. No use case of a project reads it: [UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md)
asks the catalogue that the coverage constrains.

## ❓ Open questions

None.

---

⬅️ [E-F11-04 Answer](e-f11-04-answer.md) · ⬆️ [Up](README.md)
