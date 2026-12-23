🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-01 Write a rule with its page and index entry

# 📝 UC-F7-01 Write a rule with its page and index entry

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A team lead or developer adds a rule to the project: one index entry that every session loads, and one page that holds the rule, its reason and its check. The rule gets the next free ID, and `hscaffold rule check` accepts it only once an enforcer is named ([UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)).

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The rule exists in the index and as a page, in the shape every other rule has, so that every agent session loads its statement and reads its page only when it applies the rule.

## ⚡ Trigger

The person runs `hscaffold rule new "<title>"` (Proposed name, set in ticket T3.01), or an agent proposes the rule while closing a gap ([UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).

## ⏰ Frequency

Once for each new rule: a few per week on a young project, a few per month on a mature one. `hscaffold init` and `hscaffold adopt` write the first rules, so a project starts with some.

## 🛫 Preconditions

- The `rules` module is switched on in `harness.yaml` ([D9](../../../06-decisions/product/d9-modules-of-the-first-release.md)).
- The project is a Git repository with the harness installed ([UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md)).
- The rule index and the pages folder exist: `rules.index-path` and `rules.pages-dir` (Proposed keys).

## 🛬 Postconditions

- **Succeeded:** the index holds one new entry (ID, title, statement of at most three lines, link to its page), the page `<pages-dir>/<id>.md` holds the headings Rule, Why and Check, and the next free ID is taken. No enforcer is registered yet, so `hscaffold rule check` reports the rule as unenforced until [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md) is done.
- **Failed:** no file is changed.

## 👣 Main flow

1. The person runs `hscaffold rule new "<title>"` with `--statement`, `--why` and `--check`, or answers the prompts of the command.
2. The engine reads the index and finds the highest ID of the project's prefix (`rules.id-prefix`, default `RULE`, Proposed). The new rule takes the next one. An ID is never reused, even after a rule is retired.
3. The engine checks that the statement fits in at most `rules.statement-lines-max` lines (default 3, from SimpleERP's TKT-22).
4. The engine writes the page from its template, a managed template that the project may override ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)), with the heading `# <a id="<id>"></a><ID>: <title>` and the three parts **Rule**, **Why** and **Check**.
5. The engine adds the entry to the index, at the end, with its anchor and its link to the page.
6. The engine measures the index against its byte budget ([BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)) and prints the new rule with its next step: name its enforcers.
7. The engine records the page and the index in the manifest, and renders the index again into each AI coding tool's instruction file ([BR-F7-04](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)).

## 🛤️ Alternative flows

- **4a. A rule from a language pack.** The rule comes from a pack ([BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)): the pack's template writes its page, and its entry carries the pack's prefix (Proposed).
- **4b. A rule from adoption.** [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) confirms a proposed rule: the same page and entry are written, and its sources are copied into **Why**.
- **1a. No terminal.** With `--non-interactive`, every field comes from options, and a missing one is an error, never a prompt.
- **2a. A retired rule.** A rule is retired by marking its page and its entry "retired", never by deleting the page: its ID stays taken.

## 🚨 Error flows

- **1b. A statement longer than three lines.** The command refuses, prints the number of lines and the limit, and writes nothing.
- **2b. The index is not in the expected shape** (an entry without anchor, two entries with one ID). The command refuses, names the line, and writes nothing.
- **4c. The page already exists.** The command refuses and names the page, so that an unlisted page is not overwritten.
- **6a. The index goes over its budget.** The rule is written, because the budget is checked by `hscaffold rule check`, and the command prints a warning that names the budget and the largest files ([UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)).
- **7a. A rendered file was edited by hand.** The drift check ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)) stops the render, and the rule files stay written.

## 📏 Business rules

[BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [BR-F7-04](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md).

## 🗃️ Entities

[E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) (created), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) (the manifest is updated).

## 🎛️ Commands and configuration

- `hscaffold rule new "<title>" [--statement ...] [--why ...] [--check ...] [--non-interactive]` (Proposed).
- `harness.yaml`: `rules.index-path`, `rules.pages-dir`, `rules.id-prefix`, `rules.statement-lines-max` (all Proposed keys of `rules`).

## 📁 Files written

- `<rules.pages-dir>/<id>.md`, the new page, and `<rules.index-path>`, the index, in the project.
- The instruction file of each chosen AI coding tool, rendered again from the index ([UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md) does not write them).
- The manifest of the project scope.

## 🪛 Adapters involved

The AI coding tool adapters render the index into their instruction file ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)). No Git host or project-management adapter is called.

## 🤖 AI involvement

An agent may draft the statement, the reason and the check from a gap it met, and run the command. It never marks a rule as enforced: the enforcer must exist and pass `hscaffold rule check`. A rule an agent proposes is created for a person to confirm (Proposed).

## 🖥️ Terminal screens

[S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) (when the new rule is still unenforced).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold rule new"] --> B["Read the index"]
    B --> C{"Index in the expected shape?"}
    C -->|"No"| E1["Error: name the line, write nothing"]
    C -->|"Yes"| D["Take the next free ID"]
    D --> F{"Statement within the line limit?"}
    F -->|"No"| E2["Error: print the limit, write nothing"]
    F -->|"Yes"| G{"Page already exists?"}
    G -->|"Yes"| E3["Error: name the page, write nothing"]
    G -->|"No"| H["Write the page from its template"]
    H --> I["Add the entry to the index"]
    I --> J["Measure the index against the budget"]
    J --> K{"Over the budget?"}
    K -->|"Yes"| W["Warn: name the largest files"]
    K -->|"No"| L["Render the instruction files"]
    W --> L
    L --> M{"A rendered file edited by hand?"}
    M -->|"Yes"| E4["Error: drift check stops the render"]
    M -->|"No"| N["Print the rule and its next step: name an enforcer"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant CLI as hscaffold
    participant Engine as Rules module
    participant Adapter as AI tool adapters
    Person->>CLI: rule new "title"
    CLI->>Engine: create the rule
    Engine->>Engine: read the index, take the next free ID
    Engine->>Engine: write the page and the index entry
    Engine->>Adapter: render the index into the instruction files
    Adapter-->>Engine: files written and listed in the manifest
    Engine-->>CLI: the rule and its budget
    CLI-->>Person: print the rule, its next step is an enforcer
```

## ☑️ Acceptance criteria

1. Given an index of 12 rules, when the person runs `hscaffold rule new "Tests come first"` with a one-line statement, then the index holds a thirteenth entry with the next free ID and a page exists with the headings Rule, Why and Check, on Windows, macOS and Linux.
2. Given a retired rule `RULE-5`, when a new rule is created, then it is not given the ID `RULE-5`.
3. Given a statement of four lines and a limit of three, when the command runs, then it exits non-zero, names the limit and writes no file.
4. Given a page `RULE-13.md` that no entry lists, when `rule new` would take the ID 13, then it refuses and names the page.
5. Given the new rule has no enforcer, when `hscaffold rule check` runs, then it exits non-zero and names the rule as unenforced.
6. Given a rendered instruction file edited by hand, when the rule is added, then the render stops on the drift check and the new page and entry are still written.
7. Given `--non-interactive` and no `--why`, when the command runs, then it exits non-zero and asks nothing.

## 🎚️ Non-functional notes

- Writes are atomic: a failure leaves the index and the pages as they were.
- Line endings and encodings follow [REQ-T07-05](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-05-line-endings-and-encodings-right-on-every-platform.md), so the page has the same bytes on the three systems.
- The command makes no network call.

## 📝 Related use cases

Before: [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) (an adopted rule) and [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md) (the first rules). After: [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md). Used by: [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md).

## ❓ Open questions

None: the shape of the index and of the pages is SimpleERP's; the names of the subcommands are Proposed in T3.01.

---

⬆️ [Up](README.md) · ➡️ [UC-F7-02 Name the enforcers of a rule](uc-f7-02-name-the-enforcers-of-a-rule.md)
