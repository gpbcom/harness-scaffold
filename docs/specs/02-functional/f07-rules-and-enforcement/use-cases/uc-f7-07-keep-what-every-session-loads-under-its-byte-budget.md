🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-07 Keep what every session loads under its byte budget

# 📝 UC-F7-07 Keep what every session loads under its byte budget

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A team lead or developer keeps what every session loads, the index, the instruction files and the rules together, under a byte budget, so that the rules never cost more than they are worth. `hscaffold rule check` measures it and names the largest files when it goes over.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md).

## 🎯 Goal

Every agent session, the main one and each step of a run, loads a bounded amount of instructions, and a long text lives in a rule's page, read only when the rule applies.

## ⚡ Trigger

`hscaffold rule check` or `hscaffold rule budget` (Proposed name), in the done check, in CI, and after each rule is added ([UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).

## ⏰ Frequency

On every change to a file a session loads.

## 🛫 Preconditions

- The rules are rendered for the chosen AI coding tools ([BR-F7-04](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)).
- A budget is set in `harness.yaml`, or its default applies.

## 🛬 Postconditions

- **Succeeded:** the total and the index are within their budgets, and the measure is printed.
- **Failed:** the command exits non-zero and lists the largest files, so that the person knows what to shorten.

## 👣 Main flow

1. The engine lists the files every session loads: the rule index, the instruction file of each chosen tool (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, the always-applied Cursor rules) and the project's own rule files that those files load.
2. It counts their bytes as written to the disk, in UTF-8, with LF line ends so that the count is the same on the three systems.
3. It compares the sum with `rules.budget.session-bytes` and the index with `rules.budget.index-bytes`.
4. It prints the measure, as the last part of [S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).
5. When a limit is passed, the engine names the largest files, in order, so that the person shortens the text or moves it into a rule page.

## 🛤️ Alternative flows

- **1a. A tool the project does not use.** Its file is not counted.
- **3a. A raised budget.** The person raises a limit and records the reason in `rules.budget.reason` (Proposed); the check prints the reason with the measure.
- **3b. A budget kept per tool.** A file loaded by one tool only counts for that tool's session (Proposed).

## 🚨 Error flows

- **1b. A listed file is missing.** The check fails and names it, as a rendered file that was deleted.
- **3c. No budget set.** The default of the project's template applies, and the check prints that it is the default.
- **2a. A file cannot be read.** The check fails and names the file and the reason.

## 📏 Business rules

[BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [BR-F7-04](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md).

## 🗃️ Entities

[E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) (the index and the pages), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) (the manifest lists the rendered files).

## 🎛️ Commands and configuration

- `hscaffold rule check`, and `hscaffold rule budget` for the measure alone (Proposed).
- `harness.yaml`: `rules.budget.session-bytes`, `rules.budget.index-bytes`, `rules.budget.reason` (Proposed). The default values are recorded as an assumption in ticket T3.04; SimpleERP's are 48,500 and 12,000 bytes.

## 📁 Files written

None: the budget is read from the files and the configuration, and printed.

## 🪛 Adapters involved

The AI coding tool adapters, which say which files each tool loads at every session ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## 🤖 AI involvement

An agent that adds to a loaded file shortens the text or moves it into a page, and never raises the budget alone: raising it is a person's choice with its reason.

## 🖥️ Terminal screens

[S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run rule check or rule budget"] --> B["List the files every session loads"]
    B --> C{"A listed file missing or unreadable?"}
    C -->|"Yes"| E1["Fail: name the file"]
    C -->|"No"| D["Count bytes in UTF-8 with LF line ends"]
    D --> F{"Budget set?"}
    F -->|"No"| G["Use the default and say so"]
    F -->|"Yes"| H["Compare the total and the index"]
    G --> H
    H --> I{"Over a limit?"}
    I -->|"No"| J["Print the measure, exit 0"]
    I -->|"Yes"| K["Print the largest files, exit non-zero"]
    K --> L["Shorten, move text into a page, or raise the budget with a reason"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant CLI as hscaffold
    participant Engine as Rules module
    participant Adapter as AI tool adapters
    Person->>CLI: rule check
    CLI->>Engine: measure what every session loads
    Engine->>Adapter: which files does each tool load
    Adapter-->>Engine: the file list
    Engine->>Engine: count bytes, compare with the budget
    Engine-->>CLI: measure, verdict, largest files
    CLI-->>Person: print the measure
```

## ☑️ Acceptance criteria

1. Given a project under both limits, when `hscaffold rule check` runs, then the measure passes and prints the total and the index size.
2. Given a rule page of 60,000 bytes listed in the index, when the check runs, then the budget is not exceeded, because pages are not loaded by every session.
3. Given an instruction file that pushes the total over its limit, when the check runs, then it exits non-zero and names the three largest files with their sizes.
4. Given a file with CRLF line ends on Windows, when its bytes are counted, then the count equals the one on Linux for the same text.
5. Given a non-ASCII character in a rule, when the bytes are counted, then it counts as its UTF-8 bytes.
6. Given a raised budget with a reason, when the check runs, then it passes and prints the reason.

## 🎚️ Non-functional notes

- The measure reads a few files and runs in under 1 second.
- The count is the same on the three systems, so a budget that passes in CI passes on a laptop.
- Nothing is sent over the network.

## 📝 Related use cases

[UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md). The budget exists because a long loaded rule text was a measured cost in SimpleERP (its TKT-22).

## ❓ Open questions

None: the default values are recorded as an assumption in T3.04, and the owner confirms them (phase P3, risk "The byte budget has no agreed value").

---

⬅️ [UC-F7-06 Write the efficiency report of a phase](uc-f7-06-write-the-efficiency-report-of-a-phase.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-08 Add a rule from the chat](uc-f7-08-add-a-rule-from-the-chat.md)
