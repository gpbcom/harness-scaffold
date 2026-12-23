🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-05 Close a harness gap

# 📝 UC-F7-05 Close a harness gap

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

When a gap is found in the harness, a team lead or developer closes it with three things in one change: the fix, a test that fails without it, and the rule (new or changed) with its enforcers in the registry. The change is not done until `hscaffold rule check` passes and the test is shown to fail without the fix.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

A failure that happened once cannot happen again without a test failing, and the rule that names it is in the index every session loads.

## ⚡ Trigger

A gap is found: a ticket stopped on a check the worker never ran, a review finding that repeats, an efficiency lever ([UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md)), or a person's remark.

## ⏰ Frequency

A few times for each phase on a young harness, less as it matures.

## 🛫 Preconditions

- The gap is described: what failed, where, and what it cost.
- The rules module is on, and `hscaffold rule check` passes before the change, so that a new failure is the change's own.

## 🛬 Postconditions

- **Succeeded:** the fix, a test that fails without it, the rule's page and index entry, and its registry entry are in one change, and `hscaffold rule check` and the tests pass.
- **Failed:** the change is not committed, and the missing part is named.

## 👣 Main flow

1. The person states the gap and decides whether it needs a new rule or a change to an existing one.
2. A test is written first that reproduces the gap and fails ([BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md)).
3. The fix is written until the test passes.
4. The rule is written or changed: `hscaffold rule new` ([UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)) or an edit of its page and, when the change is one the statement says, of its statement.
5. The enforcers are registered, the new test among them ([UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)).
6. The person or the done check removes the fix in a scratch copy of the change and runs the test, to show it fails without it (Proposed).
7. `hscaffold rule check` and the pack's tests pass, and the byte budget holds ([UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)).
8. The change is committed as one unit, and the rendered instruction files are written again ([BR-F7-04](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)).

## 🛤️ Alternative flows

- **4a. The gap is already covered by a rule** that has no enforcer. Only the enforcer and its test are added.
- **2a. The gap cannot be tested** (a judgement). The rule is written with an agent enforcer and a second enforcer that is not a reading, for example a checklist test on the document. If none can exist, the rule is not accepted ([BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)).
- **1a. Several gaps in one run.** Each is closed in its own change, so that each test names its own fix.

## 🚨 Error flows

- **2b. The new test passes without the fix.** The change is refused: the test does not prove the gap.
- **5a. No enforcer that is not an agent's reading.** `hscaffold rule check` fails and names the rule.
- **7a. The budget is passed.** The change shortens what it adds, or raises the budget with its reason in the configuration ([BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
- **8a. A rendered file was edited by hand.** The drift check stops the render ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)).

## 📏 Business rules

[BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [BR-F7-02](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md), [BR-F7-04](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md), [BR-F5-02](../../../02-functional/f05-tickets/business-rules/br-f5-02-tests-come-first.md).

## 🗃️ Entities

[E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) (created or changed), [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) (created).

## 🎛️ Commands and configuration

`hscaffold rule new`, `hscaffold rule enforce`, `hscaffold rule check` (Proposed), and the pack's test command. `harness.yaml`: `rules.budget` (see [UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md)).

## 📁 Files written

The fix and the test in the project's own folders, the rule's page, the index, the registry, and the rendered instruction files.

## 🪛 Adapters involved

The language pack (the test command and its formatter), the AI coding tool adapters (the rendered files).

## 🤖 AI involvement

An agent may find the gap's cause, write the failing test, the fix and the rule's draft. It never closes the gap without the failing test, never marks the rule enforced by reading, and leaves the rule for a person to confirm (Proposed).

## 🖥️ Terminal screens

[S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["A gap is found"] --> B["Write a test that reproduces it"]
    B --> C{"Test fails?"}
    C -->|"No"| E1["Refused: the test does not prove the gap"]
    C -->|"Yes"| D["Write the fix"]
    D --> E["Write or change the rule"]
    E --> F["Register its enforcers"]
    F --> G{"An enforcer that is not an agent?"}
    G -->|"No"| E2["rule check fails, name the rule"]
    G -->|"Yes"| H{"Within the byte budget?"}
    H -->|"No"| E3["Shorten, or raise the budget with its reason"]
    H -->|"Yes"| I{"Test fails without the fix?"}
    I -->|"No"| E1
    I -->|"Yes"| J["Commit fix, test and rule as one change"]
    J --> K["Render the instruction files"]
    K --> L{"A rendered file edited by hand?"}
    L -->|"Yes"| E4["Drift check stops the render"]
    L -->|"No"| M["Gap closed"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant Agent
    participant CLI as hscaffold
    participant Pack as Language pack
    Person->>Agent: the gap and what it cost
    Agent->>Pack: run the new test
    Pack-->>Agent: fails
    Agent->>Agent: write the fix
    Agent->>Pack: run the test again
    Pack-->>Agent: passes
    Agent->>CLI: rule new, rule enforce
    CLI-->>Agent: page, entry and registry written
    Agent->>CLI: rule check
    CLI-->>Person: report, then the person reviews the change
```

## ☑️ Acceptance criteria

1. Given a gap, when the change holds a fix and a rule but no test, then the done check refuses it and names the missing test.
2. Given a new test that passes before the fix, when the change is checked, then it is refused as not proving the gap.
3. Given a closed gap, when `hscaffold rule check` runs, then the rule has its index entry, its page and an enforcer that is not an agent's reading.
4. Given the change raises the index over its budget, when the check runs, then it fails and names the largest files.
5. Given the same change on Windows, macOS and Linux, when the tests run, then they give the same result.
6. Given a rule's statement that does not change, when only its page changes, then the index entry is unchanged.

## 🎚️ Non-functional notes

- The loop adds one change, never several in a row, so that a revert takes the three parts together.
- The change is the person's to review before it is pushed ([UC-F5-07](../../../02-functional/f05-tickets/use-cases/uc-f5-07-review-the-code-and-approve-the-push.md)).

## 📝 Related use cases

[UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md), [UC-F7-06](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-06-write-the-efficiency-report-of-a-phase.md), [UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md). Flow: [FL-F7-01](../../../02-functional/f07-rules-and-enforcement/flows/fl-f7-01-from-a-gap-to-an-enforced-rule.md).

## ❓ Open questions

None: the three things of a closed gap come from SimpleERP's TKT-22; the check that the test fails without the fix is Proposed.

---

⬅️ [UC-F7-04 Format and check edited files through hooks](uc-f7-04-format-and-check-edited-files-through-hooks.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-06 Write the efficiency report of a phase](uc-f7-06-write-the-efficiency-report-of-a-phase.md)
