🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-08 Add a rule from the chat

# 📝 UC-F7-08 Add a rule from the chat

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A developer says a rule in their own words and gives an example of code that breaks it. An agent drafts the rule file, its page, the simplest enforcer that can judge it and the broken and clean examples, runs the check on them, and the developer reads the preview and approves. Nothing is written before.

## 👤 Personas

[U02](../../../01-users/personas/u02-developer.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

A convention of the team, in any language, enforced in minutes and without writing a test framework ([D45](../../../06-decisions/product/d45-rules-in-any-language-and-rule-packs.md)).

## ⚡ Trigger

The skill `rule-add` in the chat ([D40](../../../06-decisions/product/d40-every-harness-command-is-a-skill.md)), which calls `hscaffold rule add` (Proposed name).

## ⏰ Frequency

A few times a month on a young project, less on a mature one.

## 🛫 Preconditions

- The `rules` module is on and the harness is installed ([UC-F7-01](uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
- An AI coding tool is set up, since an agent drafts the rule. Without one, the developer writes the rule file by hand and runs `hscaffold rule check`.

## 🛬 Postconditions

- **Succeeded:** the rule file, its page, its index entry, its enforcer and its two examples are written, the check proves the rule on them, and the rule joins what every session loads, within its byte budget.
- **Failed:** nothing is written.

## 👣 Main flow

1. The developer says the rule and gives an example of code that breaks it, for example "controllers never run SQL themselves".
2. The agent drafts the rule file (statement, why, scope of paths and languages, severity), its page, the enforcer of the simplest kind that can judge it ([BR-F7-07](../business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)), and a broken and a clean example.
3. The engine runs the enforcer on the broken example, which must fail and name the file, and on the clean example, which must pass ([BR-F7-06](../business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)).
4. The engine shows the preview: every file it would write and the rule's result on both examples ([BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)).
5. The developer reads it and approves, in the chat or with `--yes` typed by themselves.
6. The engine writes the files, adds the rule to the index every AI tool loads ([BR-F7-04](../business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)) and registers the enforcer. As the code of the project may already break the rule, the rule starts as a warning with its backlog ([BR-F7-08](../business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).
7. From then on the hooks run the rule on each edited file of its scope, and CI runs it on what a change touches.

## 🛤️ Alternative flows

1. At step 2, the simplest kind is a `pattern` or a `command` the team already uses: no code is written.
2. At step 3, the enforcer does not fail on the broken example: the agent changes the enforcer or the example and the engine checks again, up to three times, then stops and asks the developer.
3. At step 5, the developer asks for a change: the agent redrafts, and the steps from 3 are repeated.

## 🚨 Error flows

1. The enforcer passes on the broken example, or fails on the clean one, after the attempts (step 3): nothing is saved, and the engine says which example and which file.
2. There is no terminal and no `--yes` (step 5): the preview is printed, nothing is written and the exit code is 1 ([BR-F3-07](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-07-an-upgrade-shows-its-changes-before-it-writes.md)).
3. The index would pass its byte budget (step 6): the engine reports it and asks which rule to shorten ([BR-F7-02](../business-rules/br-f7-02-what-every-session-loads-stays-under-its-byte-budget.md)).
4. An agent tries to pass `--yes`: the engine refuses, since an agent never confirms a write for the person.

## 📏 Business rules

- [📏 BR-F7-01](../business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)
- [📏 BR-F7-04](../business-rules/br-f7-04-rules-are-rendered-for-each-ai-coding-tool.md)
- [📏 BR-F7-06](../business-rules/br-f7-06-every-rule-proves-itself-on-its-examples.md)
- [📏 BR-F7-07](../business-rules/br-f7-07-a-project-s-own-rules-come-in-any-language.md)
- [📏 BR-F7-08](../business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)

## 🗃️ Entities

- [🗃️ E-F7-01](../data/e-f7-01-rule.md) (created)
- [🗃️ E-F7-02](../data/e-f7-02-enforcer.md) (created)

## 🎛️ Commands and configuration

- The skill `rule-add`, and `hscaffold rule add` (Proposed).
- `harness.yaml`: `rules.dir` (where the rule files live, Proposed).

## 📁 Files written

- The rule file (for example `rules/no-direct-sql-in-controllers.yaml`, format Proposed), its page, its index entry, the registry entry of its enforcer, and the two examples (`rules/examples/<ID>/broken/` and `clean/`, Proposed).

## 🪛 Adapters involved

- The AI coding tool adapter, for the agent that drafts ([T5](../../../03-technical/t05-ai-coding-tool-adapters/README.md)).
- The language packs, for the test command of a `test` enforcer ([T2](../../../03-technical/t02-language-packs/README.md)).

## 🤖 AI involvement

- The agent drafts the rule, the enforcer and the examples. It never writes before the developer approves, and never confirms for them.
- The proof is the engine's run of the enforcer, never the agent's word.

## 🖥️ Terminal screens

- [🖥️ S-F7-01](../screens/s-f7-01-rules-check-report.md)

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Developer says the rule and a breaking example"] --> B["Agent drafts rule, page, enforcer, examples"]
    B --> C["Engine runs the enforcer on both examples"]
    C --> D{"Fails on broken and passes on clean?"}
    D -->|"no, attempts left"| B
    D -->|"no, none left"| X1["Error: nothing saved, example named"]
    D -->|"yes"| E["Show the preview"]
    E --> F{"Developer approves?"}
    F -->|"asks a change"| B
    F -->|"no terminal and no yes"| X2["Nothing written, exit 1"]
    F -->|"yes"| G["Write the files, index and registry"]
    G --> H["Rule starts as a warning with its backlog"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant SK as rule-add skill
    participant AG as Agent
    participant EN as Engine
    Dev->>SK: the rule and a breaking example
    SK->>AG: draft the rule, enforcer and examples
    AG-->>SK: draft
    SK->>EN: check the draft on its examples
    EN-->>SK: fails on broken, passes on clean
    SK-->>Dev: preview of the files and the result
    Dev->>SK: approve
    SK->>EN: write the files, register the enforcer
    EN-->>Dev: rule added as a warning, backlog counted
```

## ☑️ Acceptance criteria

1. Given a rule and a breaking example, when the draft is made, then the engine runs its enforcer on both examples before showing the preview.
2. Given an enforcer that passes on its broken example, when `rule-add` ends, then no file is written.
3. Given no approval, when the preview has been shown, then no file is written.
4. Given an approved rule, when it is written, then it is in the index, its enforcer is in the registry and `hscaffold rule check` passes.
5. Given an agent that passes `--yes`, when the command runs, then it is refused.
6. Given a project whose code already breaks the rule, when the rule is added, then it is a warning and its backlog lists the files.

## 🎚️ Non-functional notes

- The proof runs on two small examples, so it takes seconds and needs no network.
- The rule works on Windows, macOS and Linux.

## 📝 Related use cases

- Before: [UC-F7-01](uc-f7-01-write-a-rule-with-its-page-and-index-entry.md), [UC-F7-02](uc-f7-02-name-the-enforcers-of-a-rule.md)
- After: [UC-F7-03](uc-f7-03-run-the-convention-tests-of-the-language-packs.md), [UC-F7-04](uc-f7-04-format-and-check-edited-files-through-hooks.md)
- Rule packs: [UC-F7-09](uc-f7-09-choose-the-rule-packs-of-a-project.md)

## ❓ Open questions

[Q15](../../../07-questions/q15-syntax-tree-engine-of-structural-rules.md) (the syntax-tree engine of the `structure` kind).

---

⬅️ [UC-F7-07 Keep what every session loads under its byte budget](uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-09 Choose the rule packs of a project](uc-f7-09-choose-the-rule-packs-of-a-project.md)
