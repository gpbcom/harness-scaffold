🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 📏 [F7 Rules and enforcement](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F7-03 Run the convention tests of the language packs

# 📝 UC-F7-03 Run the convention tests of the language packs

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

A developer runs the convention tests that the language packs ship, so that the coding rules of each language are enforced by tests and not by reading. The Python pack ships the rules of SimpleERP's `AGENT.md` and their tests ([D21](../../../06-decisions/vision/d21-own-rules-are-simpleerp-s-agent-md.md)); the TypeScript pack ships its own.

## 👤 Personas

[U02](../../../01-users/personas/u02-developer.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

The coding rules of the project's languages fail a test, with the file and the rule named, as soon as the code breaks one.

## ⚡ Trigger

The pack's test command runs the convention tests: by hand (`uv run pytest tests/convention` in the Python pack), in a hook ([UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md)), in the done check of a ticket ([UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md)) and in CI.

## ⏰ Frequency

On every change to the source for the hook and the done check, and on every push for CI.

## 🛫 Preconditions

- A language pack is chosen in `harness.yaml` (`languages`) and its rules are installed ([BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md)).
- The convention tests are generated in the project, in `tests/convention/`, as managed files ([REQ-T07-02](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-02-manifest-of-managed-files.md)).

## 🛬 Postconditions

- **Succeeded:** the tests pass, and each rule of the pack has its tests green.
- **Failed:** the failing test names the rule, the file and the line, and the done check does not pass.

## 👣 Main flow

1. `hscaffold init` or `hscaffold upgrade` writes the pack's convention tests into the project's test folder, and registers each as an enforcer of its rule ([UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md)).
2. The developer or the hook runs the pack's test command on the convention tests.
3. Each test scans the project's source with the pack's scanner (a syntax tree for Python, for example) and applies its rule.
4. The runner prints the findings, one line for each break, with its rule's ID.
5. The developer fixes the code, or, for a case the rule does not cover, adds the file to the project's exemption list, which lives in the overrides ([REQ-T07-03](../../../03-technical/t07-templates-and-managed-files/requirements/req-t07-03-overrides-merged-at-every-generation.md)).
6. The run passes, and `hscaffold rule check` still finds every pack rule enforced.
7. The same run covers every rule of the project: the packs' rules and the team's own rules, of every enforcer kind ([UC-F7-08](uc-f7-08-add-a-rule-from-the-chat.md), [UC-F7-09](uc-f7-09-choose-the-rule-packs-of-a-project.md)). A rule that is a warning is listed with its backlog and does not fail the run ([BR-F7-08](../business-rules/br-f7-08-a-new-rule-on-existing-code-starts-as-a-warning.md)).
## 🛤️ Alternative flows

- **2a. One rule only.** The developer runs a single test file, as `AGENT.md` asks for, for a faster loop.
- **3a. A project that holds two languages.** Each pack's tests scan only the folders of its language ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md), [Q7](../../../07-questions/q7-several-language-packs-in-one-project.md)).
- **5a. A pack's rule the team does not want.** The team turns the rule off in the overrides, with its reason, and its enforcer and its index entry are removed together, never one without the other.

## 🚨 Error flows

- **2b. The toolchain is missing.** The tests cannot run. The runner reports the missing tool by name and exits non-zero in the done check, as it does not in a hook ([BR-F7-03](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-03-a-hook-never-fails-on-a-missing-tool.md)).
- **3b. A source file cannot be parsed.** The scanner reports the file and the syntax error as a finding, never skips it silently.
- **1a. A convention test edited by hand.** The drift check ([BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md)) fails, as for any managed file.

## 📏 Business rules

[BR-F7-01](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-01-every-rule-has-an-enforcer-that-is-not-only-an-agent-s-reading.md), [BR-F7-05](../../../02-functional/f07-rules-and-enforcement/business-rules/br-f7-05-language-rules-come-from-the-language-packs.md), [BR-F3-03](../../../02-functional/f03-harness-lifecycle/business-rules/br-f3-03-a-hand-edited-managed-file-fails-the-drift-check-and-is-never-overwritten-silently.md).

## 🗃️ Entities

[E-F7-01](../../../02-functional/f07-rules-and-enforcement/data/e-f7-01-rule.md) (read), [E-F7-02](../../../02-functional/f07-rules-and-enforcement/data/e-f7-02-enforcer.md) (read), [E-F3-01](../../../02-functional/f03-harness-lifecycle/data/e-f3-01-manifest-of-managed-files.md) (the manifest lists the tests).

## 🎛️ Commands and configuration

- The pack's own test command: `uv run pytest tests/convention` for Python, the pack's Vitest or ESLint command for TypeScript (a pack's choice, [REQ-T02-02](../../../03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](../../../03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)).
- `hscaffold rule check`, which verifies that each pack rule still has its test.
- `harness.yaml`: `languages` and `rules.packs` (the pack rules switched on or off, Proposed).

## 📁 Files written

In the project, under the pack's test folder: the convention tests, the scanner helpers, and the exemption list as an override. In the registry: one enforcer for each pack rule.

## 🪛 Adapters involved

The language packs (the rules, the scanners and the test commands). No Git host, project-management or AI coding tool adapter.

## 🤖 AI involvement

Agents run the tests through their hook and the done check, and fix the code. An agent never edits a convention test, never extends the exemption list to make a test pass, and never turns a rule off: those are a person's decisions, written in the overrides.

## 🖥️ Terminal screens

None: the tests print the test runner's own output. `hscaffold rule check` shows [S-F7-01](../../../02-functional/f07-rules-and-enforcement/screens/s-f7-01-rules-check-report.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Run the convention tests"] --> B{"Toolchain installed?"}
    B -->|"No"| E1["Error: name the missing tool"]
    B -->|"Yes"| C["Scan the source with the pack scanner"]
    C --> D{"A file cannot be parsed?"}
    D -->|"Yes"| E2["Finding: file and syntax error"]
    D -->|"No"| F["Apply each rule of the project, the packs and the team's own"]
    F --> G{"A rule broken?"}
    G -->|"Yes"| H["Print rule ID, file and line"]
    G -->|"No"| I["All tests pass"]
    H --> J["Fix the code or add an exemption in the overrides"]
    J --> A
    E2 --> J
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor Developer
    participant CLI as hscaffold
    participant Pack as Python pack
    participant Runner as pytest
    Developer->>CLI: init or upgrade
    CLI->>Pack: write the convention tests and register their enforcers
    Developer->>Runner: uv run pytest tests/convention
    Runner->>Pack: scan the source, apply each rule of the project
    Pack-->>Runner: findings with rule, file and line
    Runner-->>Developer: tests pass or fail
    Developer->>CLI: rule check
    CLI-->>Developer: every pack rule has its enforcer
```

## ☑️ Acceptance criteria

1. Given a Python project generated by `hscaffold init`, when a file holds two classes, then the Python pack's convention test fails and names the file and the rule "one class per file".
2. Given a clean generated project, when the convention tests run, then they pass on Windows, macOS and Linux.
3. Given each convention test, when it runs on its broken fixture, then it fails, which proves it checks its rule (the rule of a test that fails without the fix).
4. Given a TypeScript-only project, when it is generated, then no Python convention test is written.
5. Given a convention test deleted by hand, when `hscaffold rule check` runs, then it names the rule whose enforcer path is missing.
6. Given the exemption list in the overrides, when `hscaffold upgrade` runs, then the list is kept and the tests are rewritten.
7. Given a project with no rule of its own and no rule pack, when the convention tests run, then they are those of the language packs and nothing more, as today.
8. Given a team's rule that is a warning with a backlog, when the tests run, then the warning is listed and the run does not fail.

## 🎚️ Non-functional notes

- The scanners read each file once, and the suite runs in parallel where the pack's runner allows it.
- A folder of 5,000 Python files is scanned in under 2 minutes (Proposed).
- The tests read the project's files only, and need no network.

## 📝 Related use cases

Before: [UC-F1-01](../../../02-functional/f01-project-setup/use-cases/uc-f1-01-start-the-setup-wizard.md), [UC-F7-02](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-02-name-the-enforcers-of-a-rule.md). After: [UC-F7-04](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-04-format-and-check-edited-files-through-hooks.md), [UC-F5-05](../../../02-functional/f05-tickets/use-cases/uc-f5-05-verify-a-ticket.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several language packs in one project).

---

⬅️ [UC-F7-02 Name the enforcers of a rule](uc-f7-02-name-the-enforcers-of-a-rule.md) · ⬆️ [Up](README.md) · ➡️ [UC-F7-04 Format and check edited files through hooks](uc-f7-04-format-and-check-edited-files-through-hooks.md)
