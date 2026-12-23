🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-10 Write the efficiency report of an epic

# 📝 UC-F7-10 Write the efficiency report of an epic

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

When an epic is done, the harness collects the facts of its tickets and an analyst agent writes the efficiency report of that epic, with its ranked levers. The levers feed the next epic. The report of a phase stays as it is.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

The team learns what the harness cost during an epic, and changes it before the next epic instead of waiting for the end of the phase.

## ⚡ Trigger

An epic is done: every ticket of the epic in the ticket graph is done. The person runs `hscaffold rule efficiency collect --epic <E>` (Proposed), or the group run starts it ([UC-F5-09](../../../02-functional/f05-tickets/use-cases/uc-f5-09-plan-and-run-a-group-of-tickets.md)).

## ⏰ Frequency

Once for each finished epic.

## 🛫 Preconditions

- The epic is done, by the one definition of done ([UC-F5-08](../../../02-functional/f05-tickets/use-cases/uc-f5-08-finish-a-ticket-with-one-commit-and-its-pull-request.md)).
- The tickets' progress files hold their timings and tokens ([UC-F5-10](../../../02-functional/f05-tickets/use-cases/uc-f5-10-follow-the-progress-of-the-runs.md)).

## 🛬 Postconditions

- **Succeeded:** `<rules.efficiency.dir>/EFFICIENCY-E<n>.<m>.md` (Proposed path) exists, passes `hscaffold rule efficiency check`, and is published like any harness change.
- **Failed:** no report is written. Nothing else is held, since the start rule keeps holding a later phase only for the phase report ([BR-F5-08](../../../02-functional/f05-tickets/business-rules/br-f5-08-the-start-rule.md)).

## 👣 Main flow

1. The engine collects the facts of the epic's tickets, deterministically, in the way [UC-F7-06](uc-f7-06-write-the-efficiency-report-of-a-phase.md) does for a phase.
2. The analyst agent reads the facts, the previous epic's report and the phase report of the phase before, and writes the report from the template ([E-F7-03](../data/e-f7-03-efficiency-report.md)).
3. Each lever gets an ID `LV-E<n>.<m>-<nn>` (Proposed), its evidence, its expected gain, its cost and its priority.
4. The engine checks the report as it checks a phase report.
5. The report is published on a harness branch with its pull request ([UC-F6-04](../../../02-functional/f06-board-gitflow-and-release/use-cases/uc-f6-04-publish-a-branch-with-its-automerge-pull-request.md)).
6. The levers become the first input of the next epic: the person turns them into harness changes ([UC-F7-05](uc-f7-05-close-a-harness-gap.md)), and the next epic's report says what each lever changed.

## 🛤️ Alternative flows

1. **The last epic of a phase.** Its report is written as any other, then the phase report of [UC-F7-06](uc-f7-06-write-the-efficiency-report-of-a-phase.md) draws on every epic report of the phase.
2. **Not on a Git host.** The pull-request figures are "not known".
3. **A project with no epics.** No epic report is asked for, and the phase report is the only one, as today.

## 🚨 Error flows

1. A ticket has no timings (step 1): it is listed as "not known", never guessed.
2. A figure is not in the facts, or a lever has no priority (step 4): the check fails and names the section and the line.
3. The agent call fails (step 2): the error is printed, nothing is written and the command can be run again.

## 📏 Business rules

- [📏 BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)
- [📏 BR-F5-10](../../../02-functional/f05-tickets/business-rules/br-f5-10-each-agent-kind-runs-on-its-tier.md)

## 🗃️ Entities

- [🗃️ E-F7-03](../data/e-f7-03-efficiency-report.md) (created)
- [🗃️ E-F5-03](../../../02-functional/f05-tickets/data/e-f5-03-run-journal.md) (read)

## 🎛️ Commands and configuration

- `hscaffold rule efficiency collect --epic <E>` and `hscaffold rule efficiency check --epic <E>` (Proposed).
- `harness.yaml`: `rules.efficiency.dir` (Proposed).

## 📁 Files written

- The report of the epic. Nothing else.

## 🪛 Adapters involved

- The Git host adapter, for pull requests and check runs. The AI coding tool adapter, for the analyst agent. The project-management adapter, for the epic's milestone where the tool has one.

## 🤖 AI involvement

- The analyst states a cause only when an event, a commit or a file says so, and writes "not known" otherwise ([BR-F4-04](../../../02-functional/f04-specifications/business-rules/br-f4-04-nothing-is-invented.md)).

## 🖥️ Terminal screens

None: the collector and the check print findings as plain lines.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Epic is done"] --> B["Collect the facts of its tickets"]
    B --> C["Analyst writes the report from the template"]
    C --> D["Rank the levers with their IDs"]
    D --> E{"Report check passes?"}
    E -->|"no"| X["Error: section and line named"]
    X --> C
    E -->|"yes"| F["Publish on a harness branch"]
    F --> G["Levers feed the next epic"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant CLI as hscaffold
    participant Engine as Rules module
    participant Analyst as Analyst agent
    Person->>CLI: rule efficiency collect --epic E3.1
    CLI->>Engine: collect the facts
    Engine-->>CLI: the facts
    CLI->>Analyst: write the report from the facts
    Analyst-->>CLI: the report with its levers
    CLI->>Engine: rule efficiency check
    Engine-->>Person: valid, or findings
```

## ☑️ Acceptance criteria

1. Given a done epic with recorded timings, when the facts are collected twice, then the output is identical.
2. Given a report with a figure not in the facts, when the check runs, then it fails and names the figure.
3. Given a done epic, when its report is missing, then no ticket is held by it.
4. Given the phase report, when it is written, then it is unchanged by the epic reports and may cite them.
5. Given a lever of an epic report, when the next epic's report is written, then it says what the lever changed.

## 🎚️ Non-functional notes

- An epic report costs one strongest-tier call, like a phase report.

## 📝 Related use cases

- [📝 UC-F7-06](uc-f7-06-write-the-efficiency-report-of-a-phase.md), [UC-F7-05](uc-f7-05-close-a-harness-gap.md)

## ❓ Open questions

None.

---

⬅️ [UC-F7-09 Choose the rule packs of a project](uc-f7-09-choose-the-rule-packs-of-a-project.md) · ⬆️ [Up](README.md)
