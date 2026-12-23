🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 🔀 [Flows](README.md) › 🔀 FL-F7-01 From a gap to an enforced rule

# 🔀 FL-F7-01 From a gap to an enforced rule

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

From a gap found in the harness to an enforced rule: the failure is described, a test reproduces it, the fix is written, the rule is added or changed with its enforcers, the byte budget and the checks pass, and the rule is rendered into every AI coding tool's instructions.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Gap found: a failure the harness did not stop"] --> B["Write a test that reproduces it"]
    B --> C{"Does the test fail?"}
    C -->|"No"| E1["Error: test does not prove the gap"]
    C -->|"Yes"| D["Write the fix"]
    D --> E["Add or change the rule: page and index entry"]
    E --> F["Register its enforcers"]
    F --> G{"Check passes: enforcer not only an agent?"}
    G -->|"No"| E2["Error: rule is reading only"]
    G -->|"Yes"| H{"Within the byte budget?"}
    H -->|"No"| E3["Error: shorten, or raise the budget with a reason"]
    H -->|"Yes"| I["Render the rules for each AI coding tool"]
    I --> J{"A rendered file edited by hand?"}
    J -->|"Yes"| E4["Error: drift check stops the render"]
    J -->|"No"| K["Hooks and tests enforce the rule from now on"]
    E1 --> B
    E2 --> F
    E3 --> E
    E4 --> I
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant Agent
    participant CLI as hscaffold
    participant Engine as Rules module
    participant Adapter as AI tool adapters
    Person->>Agent: the gap
    Agent->>Agent: write the failing test, then the fix
    Agent->>CLI: rule new or edit the page
    CLI->>Engine: create the page and the entry
    Agent->>CLI: rule enforce
    CLI->>Engine: register enforcers
    Agent->>CLI: rule check
    Engine-->>Agent: enforcers, budget, pages
    CLI->>Adapter: render the instruction files
    Adapter-->>CLI: files written and in the manifest
    Person->>Person: review the change before it is pushed
```

## 👣 Steps

1. A gap is found and described ([UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).
2. A test reproduces it and fails, then the fix makes it pass ([UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).
3. The rule is written, with its page and its index entry ([UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
4. The enforcers are named, at least one not an agent's reading ([UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
5. The convention tests of the language pack still pass, and the rule's own test is among them ([UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)).
6. The byte budget holds ([UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md), [BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
7. The rules are rendered for each AI coding tool ([BR-F7-04](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).
8. From then on the hooks format and check the edits ([UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)), and a phase's efficiency report may name the gap again if it recurs ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)).

## 🚨 Errors

- **The test passes without the fix.** The flow goes back to the test: it does not prove the gap.
- **The rule has no enforcer but an agent's reading.** The check names it, and an enforcer is added.
- **The budget is passed.** The text is shortened or moved into the rule's page, or the budget is raised with its reason by a person.
- **A rendered file was edited by hand.** The drift check stops the render ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)), and the hand edit is moved to the overrides.
- **A missing tool.** The hooks continue ([BR-F7-03](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)), and the done check names the tool.

## ❓ Open questions

None.

---

⬆️ [Up](README.md)
