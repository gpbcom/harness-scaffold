🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-03 Extract the rules of the linter and formatter configuration

# 📝 UC-F2-03 Extract the rules of the linter and formatter configuration

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

`hscaffold adopt` reads the linter and formatter configuration of the project and proposes one rule per enforced setting, with the setting itself as the rule's enforcer.

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

What the toolchain already enforces (line length, strict typing, import order, lint rule families) is captured as rules whose enforcer is the real configuration, so the harness and the toolchain never disagree.

## ⚡ Trigger

The step after [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) in the same `hscaffold adopt` run.

## ⏰ Frequency

Once per adoption, per language pack found.

## 🛫 Preconditions

- The scan found at least one language pack ([UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md)).
- Each pack provides a reader for its tools: ruff, mypy and pytest for Python, ESLint, Prettier and `tsconfig` for TypeScript ([REQ-T02-02](../../../03-technical/t02-language-packs/requirements/req-t02-02-python-pack-uv-ruff-mypy-pytest.md), [REQ-T02-03](../../../03-technical/t02-language-packs/requirements/req-t02-03-typescript-pack-pnpm-vite-eslint-prettier-vitest-playwright.md)).

## 🛬 Postconditions

- On success: [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) rules with `extracted` status, each with a source on the configuration line and an enforcer that is the setting. Tools that were found but have no reader are listed.
- On failure: the settings already read are kept; the file that failed is listed.

## 👣 Main flow

1. The engine asks each language pack found for the configuration files its tools use: `pyproject.toml` sections, `ruff.toml`, `mypy.ini`, `setup.cfg`, `eslint.config.*` or `.eslintrc*`, `.prettierrc*`, `tsconfig*.json`.
2. The pack's reader parses each file in a way that keeps line numbers.
3. For each setting that enforces something, the reader proposes a rule. Examples: ruff `line-length = 120` gives "Lines are at most 120 characters"; ruff `select` gives one rule per selected family; mypy `strict = true` gives "Python code passes `mypy` in strict mode"; a `tsconfig` `strict: true` gives "TypeScript compiles in strict mode".
4. The rule's source is the file and the line of the setting ([BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)). Its enforcer is the setting, together with the command that runs it, which the pack knows (`uv run ruff check`).
5. The engine marks the rule enforced. The enforcer's kind is "configuration" and the CI job that runs the command, if [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md) finds one, is added there.
6. A setting that only tunes style detail with no stated effect (a path, a cache folder, a plugin load) is not a rule.
7. The engine continues with [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md).

## 🛤️ Alternative flows

1. **Settings in several places (step 1).** `pyproject.toml` and an `.editorconfig` both set line length. Both are sources of one rule ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)); if the values differ, both appear and the review marks the conflict.
2. **A tool with no reader (step 1).** The tool's file is listed as "found, not read", with the pack that could add a reader. Adding a reader needs no change to the engine ([REQ-T02-01](../../../03-technical/t02-language-packs/requirements/req-t02-01-a-language-is-added-by-a-pack-never-by-changing-the-engine.md)).
3. **Per-file overrides (step 3).** A `per-file-ignores` entry becomes a rule exception on the rule it relaxes, not a rule of its own (Proposed). A project may also have a large "backlog" of ignored files; they are counted in the report.
4. **A mixed repository (step 1).** Each pack reads the folders it owns ([Q7](../../../07-questions/q7-several-language-packs-in-one-project.md), [REQ-T02-04](../../../03-technical/t02-language-packs/requirements/req-t02-04-several-packs-in-one-repository.md)).

## 🚨 Error flows

1. **Syntax error in a configuration file (step 2).** The file is listed as not read with its line and error, and the settings of other files are kept.
2. **Unknown configuration format (step 1).** Listed as "found, not read".
3. **Setting names a tool that is not installed (step 4).** The rule is kept, with the enforcer marked "tool not installed" (Proposed) so the maintainer sees that the check cannot run yet.
4. **Secret in a configuration file.** A token in a configuration value is replaced in the rule by its key name ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📏 Business rules

[BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).

## 🗃️ Entities

Creates [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) in memory.

## 🎛️ Commands and configuration

`hscaffold adopt`. The toolchain commands come from the pack. Once installed, they are in `harness.yaml` under `languages` (Proposed).

## 📁 Files written

None: this step only reads.

## 🪛 Adapters involved

The language packs found, through [I-T02-01](../../../03-technical/t02-language-packs/interfaces/i-t02-01-language-pack-interface.md). The Python and TypeScript packs ship the first readers.

## 🤖 AI involvement

None: the reading is deterministic. A setting the reader cannot map is left to the inference of [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md) only if it shows up in the code (Proposed).

## 🖥️ Terminal screens

[S-F2-02](../../../02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md) shows the resulting rules, grouped by source.

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Ask each pack for its configuration files"] --> B{"Any file?"}
    B -- "No" --> Z["No rule, go to UC-F2-04"]
    B -- "Yes" --> C["Parse a file, keep line numbers"]
    C --> D{"Parses?"}
    D -- "No" --> E1["Error: list the file, line and error"]
    E1 --> M
    D -- "Yes" --> E{"Reader for this tool?"}
    E -- "No" --> E2["Alternative: list as found, not read"]
    E2 --> M
    E -- "Yes" --> F["Read an enforced setting"]
    F --> G{"Enforces something?"}
    G -- "No" --> F2["Skip the setting"]
    G -- "Yes" --> H["Create a rule, source is the line"]
    H --> I["Set the setting and its command as enforcer"]
    I --> J{"Tool installed?"}
    J -- "No" --> E3["Error path: mark the enforcer tool not installed"]
    J -- "Yes" --> K{"Same value elsewhere?"}
    E3 --> K
    K -- "Yes" --> L["Alternative: one rule, several sources"]
    K -- "No" --> N{"More settings?"}
    L --> N
    F2 --> N
    N -- "Yes" --> F
    N -- "No" --> M{"More files?"}
    M -- "Yes" --> C
    M -- "No" --> Z
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant P as Language pack
    M->>H: hscaffold adopt
    H->>E: extract(configuration)
    E->>P: configuration_files(project)
    P-->>E: files per tool
    loop each file
        E->>P: read(file)
        P-->>E: settings with line, enforcer and command
    end
    E-->>H: rules, files not read
    H-->>M: progress, then the next step
```

## ☑️ Acceptance criteria

1. Given a `pyproject.toml` that enables a ruff rule family, when the step runs, then a rule exists whose enforcer is that setting and whose citation is its line.
2. Given `strict = true` for mypy and a TypeScript `strict: true`, when the step runs, then two rules exist, one per pack, each with its own file and line.
3. Given a tool configuration file no pack can read, when the step runs, then the file is listed as found and not read, and no rule is invented from it.
4. Given a `pyproject.toml` with a syntax error, when the step runs, then the error names the file and line and the other files are still read.
5. Given a setting with a token in its value, when the step runs, then the token appears in no rule, report or log.
6. Given the same line length in `pyproject.toml` and `.editorconfig`, when the step runs, then one rule has both sources.

## 🎚️ Non-functional notes

- No tool of the project is run: only its files are read, so the step needs no installed toolchain and runs in under a second per file.
- Parsers handle TOML, INI, JSON, JSON with comments and YAML on every system.

## 📝 Related use cases

Before: [UC-F2-02](../../../02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md). Next: [UC-F2-04](../../../02-functional/f02-project-adoption/use-cases/uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md). Later conventions the toolchain does not state: [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md).

## ❓ Open questions

[Q7](../../../07-questions/q7-several-language-packs-in-one-project.md) (several language packs in one project).

---

⬅️ [UC-F2-02 Extract the rules of the AI coding tool instructions](uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-04 Extract what CI, hooks, CODEOWNERS and branch protection enforce](uc-f2-04-extract-what-ci-hooks-codeowners-and-branch-protection-enforce.md)
