🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-02 Name the enforcers of a rule

# 📝 UC-F7-02 Name the enforcers of a rule

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A team lead or developer names, in the enforcement registry, what makes a rule hold: tests, scripts, hooks, workflows, CI jobs and agents, each with what it checks. The registry accepts the rule only when at least one enforcer is not an agent's reading and every path exists.

## 👤 Personas

[U01](../../../01-users/personas/u01-team-lead.md), [U02](../../../01-users/personas/u02-developer.md), [U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md).

## 🎯 Goal

Every rule has a registry entry whose enforcers exist, so that a rule is never a wish, and `hscaffold rule check` can prove it.

## ⚡ Trigger

The person runs `hscaffold rule enforce <id> --kind <kind> --path <path> --what "<text>"` (Proposed name), edits the registry file, or an agent adds the enforcer while closing a gap ([UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md)).

## ⏰ Frequency

Once for each rule, and again each time an enforcer is added, moved or removed. `hscaffold rule check` runs on every push in CI and before every ticket is done.

## 🛫 Preconditions

- The rule has its index entry and its page ([UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md)).
- The enforcer's file exists in the project: the test, the script, the hook, the workflow or the agent file.

## 🛬 Postconditions

- **Succeeded:** the registry (`rules.registry-path`, Proposed key, default a JSON file beside the index as SimpleERP's `enforcement.json`) lists the enforcer under the rule's ID, and `hscaffold rule check` passes for the rule.
- **Failed:** the registry is unchanged, and the check names the rule and the reason.

## 👣 Main flow

1. The person runs `hscaffold rule enforce <id>` with the enforcer's kind, path and what it checks.
2. The engine checks that the rule exists in the index and that the kind is one of `test`, `script`, `hook`, `workflow`, `ci` and `agent` ([E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md)).
3. The engine checks that the path exists in the project.
4. The engine adds the enforcer to the rule's list in the registry, sorted in the order added, and writes the registry.
5. The engine runs the check for this rule ([BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md)): at least one enforcer, and at least one that is not of kind `agent`.
6. The engine prints the rule with its enforcers, as [S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md) shows them.

## 🛤️ Alternative flows

- **1a. Several enforcers at once.** The person edits the registry file by hand, and runs `hscaffold rule check`, which reads the same file with the same checks.
- **2a. A hook enforcer.** For kind `hook`, the path is the hook's entry in the project, and the engine also checks that the hook is wired for each chosen AI coding tool that supports hooks ([REQ-T05-07](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-07-what-a-tool-lacks-is-degraded-and-reported-never-silently-dropped.md) covers the tools that lack them).
- **4a. An enforcer removed.** `hscaffold rule enforce <id> --remove <path>` removes it, and the check fails again if the rule has no enforcer left that is not an agent's reading.
- **4b. A rule that comes from a pack.** The pack ships its rule's enforcers, such as its convention tests ([UC-F7-03](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-03-run-the-convention-tests-of-the-language-packs.md)), and the engine registers them when the pack is installed ([BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).

## 🚨 Error flows

- **2b. An unknown rule ID or kind.** The command exits non-zero, names the ID or the kind, and lists the valid ones.
- **3a. The path does not exist.** The command refuses to register it and names the path. In `hscaffold rule check` the same finding fails the rule.
- **5a. Only agents enforce the rule.** The enforcer is written, because the next one may be on its way, and the command prints the rule as "reading only" and exits non-zero.
- **4c. The registry is not valid JSON, or has an entry for a rule not in the index.** The command refuses, names the line or the ID, and writes nothing.

## 📏 Business rules

[BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md).

## 🗃️ Entities

[E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) (read), [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) (created or removed).

## 🎛️ Commands and configuration

- `hscaffold rule enforce <id> --kind <kind> --path <path> --what "<text>" [--remove <path>]` (Proposed).
- `hscaffold rule check` ([S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md)).
- `harness.yaml`: `rules.registry-path` (Proposed).

## 📁 Files written

The registry file of the project (`rules.registry-path`). No other file.

## 🪛 Adapters involved

The AI coding tool adapters, only to check that a hook enforcer is wired ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)). The language packs, which register their own enforcers.

## 🤖 AI involvement

An agent may find the test or the script that already checks a rule and propose the entry. It never registers a path it has not seen exist, and it never claims a rule is enforced because it read the code: the check does.

## 🖥️ Terminal screens

[S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run hscaffold rule enforce"] --> B{"Rule in the index?"}
    B -->|"No"| E1["Error: unknown rule ID"]
    B -->|"Yes"| C{"Kind is valid?"}
    C -->|"No"| E2["Error: list the valid kinds"]
    C -->|"Yes"| D{"Path exists?"}
    D -->|"No"| E3["Error: name the missing path"]
    D -->|"Yes"| F{"Registry readable?"}
    F -->|"No"| E4["Error: name the line, write nothing"]
    F -->|"Yes"| G["Add the enforcer to the registry"]
    G --> H{"At least one enforcer that is not an agent?"}
    H -->|"No"| E5["Report: reading only, exit non-zero"]
    H -->|"Yes"| I["Print the rule with its enforcers"]
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Person
    participant CLI as hscaffold
    participant Engine as Rules module
    participant Pack as Language pack
    Person->>CLI: rule enforce RULE-3 --kind test --path tests/x.py
    CLI->>Engine: register the enforcer
    Engine->>Engine: check the rule, the kind and the path
    Engine->>Engine: write the registry
    Engine->>Pack: ask for the enforcers the pack ships (when it owns the rule)
    Pack-->>Engine: pack enforcers
    Engine-->>CLI: the rule, its enforcers, its verdict
    CLI-->>Person: print the rule check of this rule
```

## ☑️ Acceptance criteria

1. Given a rule `RULE-3` with no registry entry, when the person registers a `test` enforcer whose file exists, then `hscaffold rule check` passes for `RULE-3`.
2. Given a rule whose only enforcer is of kind `agent`, when the check runs, then it exits non-zero and names the rule as "reading only".
3. Given an enforcer whose path was deleted, when the check runs, then it exits non-zero and names the rule and the path, on Windows, macOS and Linux.
4. Given a path written with backslashes on Windows, when it is registered, then it is stored with forward slashes and resolves on the three systems.
5. Given a registry entry for a rule that is not in the index, when the check runs, then it names the entry.
6. Given an enforcer of kind `hook`, when its hook is not wired for a chosen tool that supports hooks, then the check names the tool.

## 🎚️ Non-functional notes

- The registry is a plain file in the repository, so a review sees every change to it.
- The check reads files only and runs no enforcer; a path is not run, only found.
- It stays fast: a project of 200 rules is checked in under 2 seconds (Proposed).

## 📝 Related use cases

Before: [UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md). After: [UC-F7-05](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-05-close-a-harness-gap.md), [UC-F7-07](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-07-keep-what-every-session-loads-under-its-byte-budget.md). Related: [UC-F2-06](../../../02-functional/f02-project-adoption/use-cases/uc-f2-06-review-and-confirm-the-proposed-rules.md) (adopted rules with no enforcer are listed as unenforced, [BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)).

## ❓ Open questions

None: the six kinds and the "not only an agent's reading" rule come from SimpleERP's TKT-22; the subcommand and the registry file names are Proposed in T3.01.

---

⬅️ [UC-F7-01 Write a rule with its page and index entry](uc-f7-01-write-a-rule-with-its-page-and-index-entry.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-03 Run the convention tests of the language packs](uc-f7-03-run-the-convention-tests-of-the-language-packs.md)
