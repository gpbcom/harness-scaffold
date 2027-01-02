🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F2-05 Specification profile

# 🗃️ E-F2-05 Specification profile

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

**Built:** ⬜ not yet

## 🧭 Purpose

A specification profile maps a layout of specifications onto the engine's pages: where its pages or its items are, which kind each one is, how its IDs are written, and which of its section headings fills which section of the engine's templates. With it, the import of [UC-F2-08](../use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) and the conversion of [UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) read any layout with no code of its own ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md), [BR-F2-10](../business-rules/br-f2-10-an-unknown-harness-or-specification-layout-is-read-only-through-a-profile-the-person-confirmed.md)).

## 🏷️ Fields

Every field name is Proposed.

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `name` | string | yes | Kebab-case, unique among the built-in and the project's profiles | `openspec` |
| `origin` | enum | yes | `built-in`, `drafted` or `written`; a drafted profile is never read before it is confirmed | `built-in` |
| `confirmed` | object | for `drafted` and `written` | Who confirmed it and when ([BR-F9-03](../../f09-team-collaboration/business-rules/br-f9-03-every-approval-records-who-gave-it-and-when.md)) | `alice, 2027-01-05T09:12:00Z` |
| `markers` | list of paths | yes | The files or folders whose presence identifies the layout; every one must exist for the profile to match | `openspec/specs/` |
| `mode` | enum | yes | `convert` when each page is one item with an ID the engine keeps ([UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md)); `import` when items get the engine's next free IDs, the source IDs kept as aliases ([UC-F2-08](../use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md)) | `convert` |
| `folder` | path | yes | The root of the specifications, relative to the project root | `docs/specs` |
| `kinds` | list | yes | One entry per kind of the layout: how its pages or files are found (a path pattern), the engine's page kind it becomes, or a kind of the project's own templates ([BR-F4-06](../../f04-specifications/business-rules/br-f4-06-a-project-may-override-the-templates.md)), and its ID pattern | `use-case: fNN-*/use-cases/*.md, UC-F<n>-<nn>` |
| `items` | list | for `import` | For a file that holds several items, the pattern of one item and the kind it becomes | `FR<n>: requirement line` |
| `sections` | list | yes | The section map: for each kind, each heading of the layout, without its icon and its case, and the template section it fills; a heading listed nowhere is kept whole and reported, never dropped | `Main flow: Main flow` |
| `links` | enum | yes | How the layout writes a link to another page, so that every link can be rewritten: `relative-markdown` or `id-only` (Proposed) | `relative-markdown` |
| `not-pages` | list of paths | no | What is read and never turned into a page, such as a roadmap or a brief, each with its reason for the report | `stories/: roadmap rows` |

## 🧬 Relations

Read by [UC-F2-08](../use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md) and [UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md) to write [E-F4-01](../../f04-specifications/data/e-f4-01-specification-page.md) pages with their [E-F4-02](../../f04-specifications/data/e-f4-02-specification-id.md) IDs. Drafted by [UC-F2-11](../use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md). Its markers are read by the scan of [UC-F2-01](../use-cases/uc-f2-01-scan-an-existing-project.md). Named in the adoption report [E-F2-03](e-f2-03-adoption-report.md).

## ♻️ Lifecycle

- **Built-in:** shipped with the engine (Proposed: `bmad` and `openspec`, the layouts the import of T7.11 reads, and `hscaffold`, the engine's own layout, one page per item with its ID), changed only by a new version of the engine.
- **Drafted:** written by the agent of [UC-F2-11](../use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md) after the person's approval of the write, and not read by the import or the conversion.
- **Confirmed:** the person read it, changed it if needed and confirmed it; it is then read as a built-in one is.
- **Checked:** before anything is written, every page or item the profile finds is matched with a kind, and every kind with a template; a page it cannot place stops the run ([UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), E1).
- **Kept:** the profile stays with the project, so that a branch begun before the conversion converts its pages with the same map ([UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), A4).

## 📍 Where it is stored

- Built-in: a catalogue section of the engine's configuration (Proposed: `spec-profiles`), never in the project.
- A project's own: `.hscaffold/profiles/specs/<name>.yaml` (Proposed), in the project, committed with the import or the conversion.

## 🛂 Format and validation

YAML, validated by a model of the engine with no unknown key. An ID pattern that is no valid regular expression, a kind with neither an engine kind nor a project template, two kinds whose patterns take the same file, or a path that leaves the project root is refused with its field and its line. Paths use forward slashes.

## 🔗 Used by

[UC-F2-01](../use-cases/uc-f2-01-scan-an-existing-project.md), [UC-F2-08](../use-cases/uc-f2-08-import-a-bmad-or-openspec-project.md), [UC-F2-09](../use-cases/uc-f2-09-convert-existing-specifications-to-the-engine-s-format.md), [UC-F2-11](../use-cases/uc-f2-11-draft-the-profile-of-an-unknown-harness-or-specification-layout.md).

## ❓ Open questions

None.

---

⬅️ [E-F2-04 Harness profile](e-f2-04-harness-profile.md) · ⬆️ [Up](README.md)
