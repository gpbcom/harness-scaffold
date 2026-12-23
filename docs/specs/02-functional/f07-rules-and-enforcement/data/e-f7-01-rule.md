🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 🗃️ [Data](README.md) › 🗃️ E-F7-01 Rule

# 🗃️ E-F7-01 Rule

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 🧭 Purpose

A rule of the harness: its statement, its reason and its check, in an index entry that every session loads and a page that is read when the rule applies. The tool needs it to render the rules for each AI coding tool, to measure the byte budget, and to check that each rule is enforced.

## 🏷️ Fields

| Field | Type | Required | Rule | Example |
| --- | --- | --- | --- | --- |
| `id` | string | yes | The project's prefix and the next free number, never reused (`rules.id-prefix`, default `RULE`, Proposed) | `RULE-14` |
| `title` | string | yes | One line, the heading of the page | `Tests come first` |
| `statement` | string | yes | At most `rules.statement-lines-max` lines (default 3) | `Tasks write their tests before their code.` |
| `rule` | Markdown | yes | The page's **Rule** part: what must hold | A list of obligations |
| `why` | Markdown | yes | The page's **Why** part: the past failure or the choice behind it | `In phase P0, 17 runs stopped on ...` |
| `check` | Markdown | yes | The page's **Check** part: the tests and commands that prove it | `uv run pytest tests/rules` |
| `scope` | object | no | The `paths` (globs) and `languages` the rule applies to, default the whole project (Proposed) | `{"paths": ["src/**/controllers/**"], "languages": ["java"]}` |
| `severity` | enum | no | `error` or `warning`, default `error`. A rule added to existing code starts as `warning` with its backlog ([BR-F7-08](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)) | `warning` |
| `examples` | object | for a rule file of the new format | `broken` and `clean`, each a path to a file the enforcer is run on ([BR-F7-06](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)) | `rules/examples/RULE-12/broken/OrderController.java` |
| `anchor` | string | yes | The lower-case ID, the same in the index and the page heading | `rule-14` |
| `source` | enum | yes | `own`, `pack:<name>` (a [rule pack](../../../02-functional/f07-rules-and-enforcement/data/e-f7-04-rule-pack.md)) or `adopted` ([BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)) | `pack:python` |
| `status` | enum | yes | `proposed`, `confirmed` or `retired` | `confirmed` |
| `enforcers` | list of [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) | yes, one at least not an agent | [BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md) | See the enforcer |

## 🧬 Relations

A rule has one or more enforcers ([E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)). It is listed in the manifest of managed files through the files that render it ([E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md)). An adopted rule keeps its sources ([E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md), [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)).

## ♻️ Lifecycle

`proposed` (from adoption or an agent) becomes `confirmed` when a person confirms it ([UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md)); `confirmed` becomes `retired` when it no longer applies. A retired rule keeps its page and its ID. A rule changes its page, and its statement in the index only when the change is one the statement says.

## 📍 Where it is stored

- The index: `rules.index-path`, one entry for each rule, in the project scope.
- The page: `<rules.pages-dir>/<id>.md`, one for each rule, in the project scope.
- The enforcers: the registry, `rules.registry-path`.
- The rendered copy: the instruction file of each chosen tool, at the scope the adapter supports ([D24](../../../06-decisions/product/d24-project-or-global-scope.md)). Paths are Proposed.

## 🛂 Format and validation

- The index and the pages are Markdown. The page's first line is `# <a id="<anchor>"></a><ID>: <title>`, then **Rule**, **Why** and **Check** in this order.
- The index entry holds the ID linked to its page, the title and the statement, with the same anchor.
- A rule may also be one file of data, for example `rules/<name>.yaml` (the format is Proposed), beside its page ([BR-F7-07](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)).
- `hscaffold rule check` reports a missing part, a statement longer than its limit, an entry with no page, a page with no entry, and two rules with one ID, each with the file and the line ([S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)).

## 🔗 Used by

[UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [UC-F7-08](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-08-add-a-rule-from-the-chat.md), [UC-F7-09](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-09-choose-the-rule-packs-of-a-project.md), [UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md).

## ❓ Open questions

None.

---

⬆️ [Up](README.md) · ➡️ [E-F7-02 Enforcer](e-f7-02-enforcer.md)
