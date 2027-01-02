🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🎤 [F11 Requirements interview](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F11-02 Question catalogue

# 🗃️ E-F11-02 Question catalogue

**Status:** ✅ specified

**Built:** ⬜ not yet: `specs.interview.topics`, `src/hscaffold/module/interview/catalogue/`.

## 🧭 Purpose

The question catalogue holds every topic the requirements interview asks about, functional (`FT-nn`) and technical
(`TT-nn`), with each topic's questions, its proposed options, the recommended one first, the condition under which it is
asked, the `harness.yaml` keys its answer sets and what the answer becomes in the specifications. The interview skill
reads it to know what to ask and in which order; the specification generator reads it to know which pages an answer
gives. It is the data behind the page [question catalogue](../question-catalogue.md), and the target of the
[technical coverage](../technical-coverage.md) that proves the technical part covers every technical topic the source project
covers ([D30](../../../06-decisions/product/d30-requirements-interview-skill.md)).

## 🏷️ Fields

One entry per topic:

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | Text | Yes | `FT-nn` or `TT-nn`, unique, never changed and never reused once released | `TT-29` |
| `part` | `functional`, `technical` | Yes | Agrees with the ID's prefix | `technical` |
| `group` | Text | Technical topics only | One of the groups of the technical part: conventions, harness, architecture, data, interfaces, security, AI, operations, quality, front end | `architecture` |
| `title` | Text | Yes | 1 to 80 characters, unique in the catalogue | `Multi-tenancy and data isolation` |
| `condition` | List of conditions | Yes | Each one of `always`, `gui`, `module:<name>`, `language:<pack>`, `answer:<topic ID>`, `existing`, joined by `and` or `or`; `answer:` names an earlier topic | `[always]` |
| `questions` | List of questions | Yes | At least one; each with an `id` unique in its topic (`TT-29.1`), its `text`, its `options` and `own-answer` | See below |
| `questions[].options` | List of options | Yes | At least one; at most one `recommended: true`, and it comes first; each option a label of at most 200 characters | `[{label: "One per installation", recommended: true}]` |
| `questions[].own-answer` | Boolean | No | Default `true`: the person may answer in their own words ([BR-F11-04](../../../02-functional/f11-requirements-interview/business-rules/br-f11-04-one-question-at-a-time-with-its-options-and-the-recommended-one-first.md)) | `true` |
| `sets` | List of `harness.yaml` keys | No | Each under a top-level key of [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md); a product topic sets none | `[git.host]` |
| `becomes` | List of page kinds | Yes | Each one of `vision`, `persona`, `capability`, `item`, `requirement`, `non-functional`, `decision`, `rule`, `design`; `open-question` is implied for a topic left open | `[decision, capability, requirement]` |
| `version` | Text | Yes, once per catalogue | The catalogue's version, the tool's version that ships it | `1.0.0` |
| `added-by` | Text | No | The language pack that added a question or an option; empty for the catalogue's own | `python` |

## 🧬 Relations

- Holds the topics, [E-F11-03](../../../02-functional/f11-requirements-interview/data/e-f11-03-topic.md), one entry
  each.
- Its questions are answered by [E-F11-04](../../../02-functional/f11-requirements-interview/data/e-f11-04-answer.md)
  entries, written to the interview record,
  [E-F11-01](../../../02-functional/f11-requirements-interview/data/e-f11-01-interview-record.md), which keeps the
  catalogue version it was asked with.
- The technical coverage, [E-F11-05](../../../02-functional/f11-requirements-interview/data/e-f11-05-technical-coverage.md),
  maps the source project's technical topics onto its `TT` topics.
- Its `sets` keys are keys of `harness.yaml`,
  [E-F1-01](../../../02-functional/f01-project-setup/data/e-f1-01-harness-configuration-harness-yaml.md).
- A language pack ([I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md))
  adds questions and options to its topics through a fragment.

## ♻️ Lifecycle

| State | Meaning | Moved by |
| --- | --- | --- |
| Draft | A topic or an option being written in the tool's repository, not shipped | A change to the tool |
| Released | Shipped with a version of the tool; asked by the interview | A release of the tool |
| Deprecated | A topic no longer asked of new interviews; its ID kept, never reused, and still readable in old records | A release of the tool, with the reason in the changelog |

A released topic of the technical part is never removed while a row of the technical coverage maps to it only: the
coverage test fails first ([BR-F11-02](../../../02-functional/f11-requirements-interview/business-rules/br-f11-02-the-technical-catalogue-covers-every-technical-topic-simpleerp-covers.md)).

## 📍 Where it is stored

- **The catalogue:** the `interview-catalog` section of `src/hscaffold/conf/app.yaml`, read by the engine's interview
  module (`src/hscaffold/module/setup/interview/catalog/`), one part for the functional topics and one for the
  technical ones. It is the same for both scopes
  ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)): it ships with the tool, never in the project
  or the user's configuration.
- **A pack's fragment:** `pack.<pack>.interview` of `app.yaml` for a first-party pack, or `interview.yaml` in a
  third-party pack's own package.
- **In the project:** nothing but the record, which names the catalogue version, and `specs.interview.topics` in
  `harness.yaml`, the topics or parts a run asks, by default every topic whose condition holds.

## 🛂 Format and validation

YAML, validated when the engine loads it:

- An ID that does not match its part, a duplicate ID or title, a question with no option, two recommended options or a
  recommended option that is not first, an unknown condition, an `answer:` naming a later or unknown topic, a `sets`
  key under an unknown top-level key, or an unknown page kind is refused by the tool's own tests, so a catalogue that
  breaks a rule never ships.
- A pack fragment that names a topic the catalogue does not hold, removes or renames anything, or adds a topic is
  refused when the pack is loaded, with the pack, the file, the line and the reason.

## 🔗 Used by

[UC-F11-01](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-01-start-the-requirements-interview.md),
[UC-F11-02](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-02-define-the-functional-requirements.md),
[UC-F11-03](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-03-define-the-technical-requirements.md),
[UC-F11-06](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-06-revisit-a-topic-after-a-change.md),
[UC-F11-07](../../../02-functional/f11-requirements-interview/use-cases/uc-f11-07-interview-the-team-of-an-existing-project.md),
[UC-F4-04](../../../02-functional/f04-specifications/use-cases/uc-f4-04-generate-the-specifications-from-the-interview-record.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md): whether a project combines several language
packs, which decides whether a pack's questions are asked once per pack.

---

⬅️ [E-F11-01 Interview record](e-f11-01-interview-record.md) · ⬆️ [Up](README.md) · ➡️ [E-F11-03 Topic](e-f11-03-topic.md)
