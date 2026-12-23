🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📚 [F4 Specifications](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F4-03 Check the specifications

# 📝 UC-F4-03 Check the specifications

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A [U05](../../../01-users/personas/u05-product-owner.md), a [U02](../../../01-users/personas/u02-developer.md) or the CI checks the whole specifications folder: every page keeps its template's sections in order and none blank, every ID is unique and every ID cited resolves, every link opens, every page is in its folder's Contents, and every use case and flow has its flowcharts.

## 👤 Personas

[U05](../../../01-users/personas/u05-product-owner.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The persona knows in one command, with the page and the line of each breach, whether the specifications are complete and consistent. A clean tree prints nothing in plain mode.

## ⚡ Trigger

The command `hscaffold spec check` (Proposed name, as in the phase P3), run by hand, by a hook, by CI or by the done check of a ticket ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)).

## ⏰ Frequency

After every page edit, in every pull request, and in every ticket's done check.

## 🛫 Preconditions

- The specifications folder exists ([UC-F4-01](../../../02-functional/f04-specifications/use-cases/uc-f4-01-create-the-specifications-folder.md)) and its templates are present.

## 🛬 Postconditions

- **Success:** exit code 0 and, in plain mode, no output.
- **Failure:** exit code 1 and a report ([S-F4-01](../../../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)) with one finding per breach: page, line, check and message. Nothing is changed.

## 👣 Main flow

1. The persona runs `hscaffold spec check`.
2. `hscaffold` reads `specs.folder` and finds every page.
3. The sections check compares each page's `##` headings with its template's, in order, and refuses a blank one ([BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md)).
4. The IDs check reads every ID, refuses a duplicate, and resolves every ID a page cites ([E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md)).
5. The links check opens every relative link, and every heading anchor it names.
6. The navigation check refuses a page with no breadcrumb or no footer, and a page missing from the Contents of its folder.
7. The flowcharts check refuses a use case or a flow with no `flowchart` or no `sequenceDiagram` block ([BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md)).
8. The semantic checks read the changed pages: wording, quality words, glossary, drift and contradictions ([UC-F4-08](uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](uc-f4-09-find-contradictions-across-the-specifications.md)). Each finding is a clarification question and nothing else ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).
9. The engine prints the report, with the questions listed apart from the failures, and exits with 0 or 1 as the structural checks of steps 3 to 7 decide.

## 🛤️ Alternative flows

- **2a. One folder only.** `--path <folder>` checks that folder (Proposed).
- **2b. Changed pages only.** `--changed --base <ref>` checks the pages the change touches, still resolving IDs and links against the whole tree (Proposed).
- **8a. Machine-readable output.** `--format json` prints the findings as a list of objects, for CI and hooks (Proposed).
- **8c. Questions.** In a terminal the questions are asked after the report ([S-F4-02](../screens/s-f4-02-clarification-questions.md)). With no terminal, each is a warning line. `--format json` lists them apart from the findings.
- **8b. Summary.** `--summary` prints the count per check and the first 30 findings.

## 🚨 Error flows

- **2c. The folder does not exist.** The command says so, names `specs.folder`, and exits 2.
- **3a. A page has a kind the project has no template for.** The page is reported as "no template for its kind" and is not checked for sections.
- **5a. A link target is on a remote site.** It is not fetched: only relative links are checked, so the check needs no network.
- **7a. A flowchart block is present but empty.** It counts as missing.

## 📏 Business rules

[BR-F4-01](../../../02-functional/f04-specifications/business-rules/br-f4-01-one-page-per-item-with-its-id.md), [BR-F4-02](../../../02-functional/f04-specifications/business-rules/br-f4-02-ids-never-change-and-are-never-reused.md), [BR-F4-03](../../../02-functional/f04-specifications/business-rules/br-f4-03-a-page-keeps-its-template-s-sections-in-order-none-blank.md), [BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md), [BR-F4-07](../../../02-functional/f04-specifications/business-rules/br-f4-07-every-use-case-and-every-flow-has-its-flowchart.md), [BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md) (the semantic checks only ask).

## 🗃️ Entities

[E-F4-01](../../../02-functional/f04-specifications/data/e-f4-01-specification-page.md), [E-F4-02](../../../02-functional/f04-specifications/data/e-f4-02-specification-id.md), [E-F4-06](../data/e-f4-06-clarification-question.md) (written by the semantic checks).

## 🎛️ Commands and configuration

- `hscaffold spec check [--path <folder>] [--changed --base <ref>] [--format text|json] [--summary]` (Proposed).
- `harness.yaml`: `specs.folder`, `specs.templates`, `specs.checks` (the checks switched on, all by default, Proposed).

## 📁 Files written

None: the check only reads. It writes nothing to the project or to the user's scope.

## 🪛 Adapters involved

- None: the check is deterministic and makes no network call. Git is used only for `--changed`.

## 🤖 AI involvement

None for the structural checks: no agent judges a page there. An agent that wrote a page runs the command and fixes what it prints, until it prints nothing. The contradiction search may ask an agent to confirm a candidate pair ([UC-F4-09](uc-f4-09-find-contradictions-across-the-specifications.md)), and no agent ever answers a clarification question.

## 🖥️ Terminal screens

[S-F4-01](../../../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md), [S-F4-02](../screens/s-f4-02-clarification-questions.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold spec check"] --> B{"Folder exists?"}
    B -->|no| B1["Error: name specs.folder"]
    B1 --> X1["Exit code 2"]
    B -->|yes| C["Find every page and its kind"]
    C --> D{"Template for the kind?"}
    D -->|no| D1["Report: no template for its kind"]
    D -->|yes| E["Check sections in order, none blank"]
    D1 --> F
    E --> F["Check IDs: unique and every citation resolves"]
    F --> G["Check relative links and anchors"]
    G --> H["Check breadcrumb, footer and Contents row"]
    H --> I["Check flowchart and sequence diagram"]
    I --> I2["Semantic checks: findings are questions only"]
    I2 --> J{"Any breach?"}
    J -->|no| K["Print nothing, exit code 0"]
    J -->|yes| L["Print one finding per breach with page and line"]
    L --> M["Exit code 1"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Persona
    participant H as hscaffold
    participant E as Engine specs module
    participant F as Specifications folder
    Persona->>H: hscaffold spec check
    H->>E: run the checks
    E->>F: read pages and templates
    F-->>E: pages, headings, IDs, links
    E->>E: sections, IDs, links, navigation, flowcharts
    E->>E: wording, glossary, drift, contradictions: questions only
    E-->>H: findings
    H-->>Persona: report and exit code
```

## ☑️ Acceptance criteria

1. Given a tree whose pages all keep their template, when `hscaffold spec check` runs, then it prints nothing in plain mode and exits 0.
2. Given a page with a blank `## Why`, when the check runs, then it exits 1 and names the page and the line of that heading.
3. Given two pages with the same ID, when the check runs, then it reports both files.
4. Given a page that cites `BR-F9-99`, which no page holds, when the check runs, then it reports the line and the ID.
5. Given a link to a missing file, and a link to a missing anchor, when the check runs, then it reports both.
6. Given a use case with no `sequenceDiagram`, when the check runs, then it reports it under the flowcharts check.
7. Given a page absent from its folder's Contents, when the check runs, then it reports the folder README.
8. Given `--format json`, when the check runs, then the output is valid JSON with the same findings, on Windows, macOS and Linux.
9. Given the repository's own `docs/specs/`, when the check runs for the first time, then every finding is listed or fixed in its ticket ([UC-F4-03](../../../02-functional/f04-specifications/use-cases/uc-f4-03-check-the-specifications.md) is the first tree it meets).
10. Given a tree whose only findings are wording, glossary, drift, contradiction or measure findings, when the check runs, then it lists them as questions apart from the failures, changes no page and exits 0, and with no terminal each question is a warning ([BR-F4-08](../business-rules/br-f4-08-the-semantic-checks-ask-and-never-change-the-behaviour.md)).

## 🎚️ Non-functional notes

- Reads only: about 1 000 pages in under 10 seconds (Proposed).
- The report never colours alone: each line starts with a word ([S-F4-01](../../../02-functional/f04-specifications/screens/s-f4-01-specification-check-report.md)).
- Findings are sorted by page then line, so two runs print the same text.

## 📝 Related use cases

[UC-F4-02](../../../02-functional/f04-specifications/use-cases/uc-f4-02-create-a-page-with-its-next-free-id.md), [UC-F4-05](../../../02-functional/f04-specifications/use-cases/uc-f4-05-specify-existing-code-from-the-code.md), [UC-F4-06](../../../02-functional/f04-specifications/use-cases/uc-f4-06-gate-the-code-a-change-adds.md), [UC-F4-08](uc-f4-08-check-the-wording-and-terminology-of-a-change.md), [UC-F4-09](uc-f4-09-find-contradictions-across-the-specifications.md), [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md).

## ❓ Open questions

None.

---

⬅️ [UC-F4-02 Create a page with its next free ID](uc-f4-02-create-a-page-with-its-next-free-id.md) · ⬆️ [Up](README.md) · ➡️ [UC-F4-04 Generate the specifications from the interview record](uc-f4-04-generate-the-specifications-from-the-interview-record.md)
