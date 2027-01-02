🏠 [Harness-Scaffold specifications](../../../README.md) › 🧩 [Functional capabilities](../../README.md) › 🔍 [F2 Project adoption](../README.md) › 📝 [Use cases](README.md) › 📝 UC-F2-02 Extract the rules of the AI coding tool instructions

# 📝 UC-F2-02 Extract the rules of the AI coding tool instructions

**Status:** 🔄 proposed, waiting for the owner's confirmation of its "(Proposed)" items

## 📑 Summary

`hscaffold adopt` reads the instructions, the settings and the hook files written for every supported AI coding tool in the project and proposes one rule per instruction, denied action or hook, each citing its file and line ([D70](../../../06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md)).

## 👤 Personas

[U03](../../../01-users/personas/u03-maintainer-of-an-existing-project.md), [U01](../../../01-users/personas/u01-team-lead.md).

## 🎯 Goal

Every instruction a team already gave its AI coding tool becomes a proposed rule of the harness, so none is lost when the harness is installed.

## ⚡ Trigger

The step after the scan of [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md), in the same `hscaffold adopt` run.

## ⏰ Frequency

Once per adoption. Run again by `hscaffold adopt` whenever the maintainer wants the instruction files read anew.

## 🛫 Preconditions

- The scan of [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md) ended and found zero or more AI coding tool files.
- The AI coding tool adapters of the files found are registered ([REQ-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md)).

## 🛬 Postconditions

- On success: a list of [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) rules with their [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) sources, one per instruction, plus a list of files that could not be read. A project with no instruction file gives no rule and no error.
- On failure: the rules already found are kept for the run; the unreadable file is listed.

## 👣 Main flow

1. The engine takes, from the scan, the files of each AI coding tool adapter, the six and the common layer: the instructions (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.claude/rules/`, `.cursor/rules/`, `.grok/rules/`, `.agents/rules/`, `.codex/rules/`), the agents and skills of each tool's folder, and its settings and hook files (`.claude/settings.json`, `.codex/config.toml`, `.codex/hooks.json`, `.gemini/settings.json`, `.cursor/hooks.json`, `.grok/hooks/`, `.agents/hooks.json`, `opencode.json`), as [REQ-T13-09](../../../03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md) lists them.
2. For each file, the adapter of the tool that owns it reads it. An instruction file is split into instructions: one per bullet, numbered rule or heading-led paragraph that states what to do or never to do. A settings or hook file, in JSON or TOML, gives one instruction per denied action and one per hook, the hook's command being its enforcer (Proposed).
3. The adapter follows an include the tool understands (`@AGENT.md` in `CLAUDE.md`) and cites the included file, not the including one.
4. For each instruction, the engine creates a rule with a statement taken from the text, the file and the line (or line range) as its source ([BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)), and the status `extracted`.
5. The engine asks each adapter for the enforcers the file itself names (a hook command, a hook file of any of the tools, a script path, a test folder, a CI job) and links them to the rule. An instruction with none is marked unenforced ([BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)).
6. The engine adds the rules to the run's list. Rules found again in another source are merged later ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
7. The engine continues with [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md).

## 🛤️ Alternative flows

1. **Rule index already structured (step 2).** A file such as `.claude/rules/*.md` already has one entry per rule with its page and its enforcers file (as the source project's `enforcement.json` does). The adapter keeps that structure: one rule per entry, the enforcers it names become enforcers.
2. **Same instruction for several tools (step 2).** `CLAUDE.md` and `AGENTS.md` repeat a paragraph. Both are sources of one rule ([BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)).
3. **A file the tool does not know (step 1).** A Markdown file in a folder no adapter claims is listed as "found, not read", never parsed with a guess.
4. **Instruction that is not a rule (step 2).** A line that describes the project ("This is an ERP") and states no behaviour is kept out of the rules and listed under "context" in the report.

## 🚨 Error flows

1. **Unreadable file (step 2).** Permission, bad encoding or a binary file. The file is listed as not read with its reason and the run goes on.
2. **Include to a missing file (step 3).** The include is listed as unresolved, with the file and line that holds it.
3. **Very large file (step 2).** A file over the size limit (1 MiB) is listed as not read, with its size.
4. **Secret in an instruction file.** The instruction text holds what looks like a secret. The rule keeps its citation and a statement with the value removed ([REQ-T08-03](../../../03-technical/t08-credentials-and-safety/requirements/req-t08-03-no-credential-in-a-configuration-file-or-a-log.md)).

## 📏 Business rules

[BR-F2-02](../../../02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [BR-F2-04](../../../02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [BR-F2-05](../../../02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md).

## 🗃️ Entities

Creates [E-F2-01](../../../02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) and [E-F2-02](../../../02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) in memory.

## 🎛️ Commands and configuration

`hscaffold adopt`. Which adapters read the files follows the `ai-tools` key of `harness.yaml` once written; before that, the scan decides.

## 📁 Files written

None: this step only reads.

## 🪛 Adapters involved

The AI coding tool adapters of Claude Code, Codex, Gemini CLI, Cursor with Grok Build, Antigravity CLI and OpenCode, and the common layer for `AGENTS.md` ([I-T05-01](../../../03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md), [REQ-T05-02](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-02-claude-code.md) to [REQ-T05-05](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-05-cursor.md), [REQ-T05-08](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-08-antigravity-cli.md), [REQ-T05-11](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-11-a-common-layer-for-any-ai-coding-tool.md), [REQ-T05-12](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-12-an-adapter-for-an-open-multi-provider-coding-agent.md)). Each owns the reading of its own files ([REQ-T05-16](../../../03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md)).

## 🤖 AI involvement

None: the split into instructions is deterministic text processing. The convention inference by an agent is [UC-F2-05](../../../02-functional/f02-project-adoption/use-cases/uc-f2-05-infer-the-code-conventions-with-an-agent.md).

## 🖥️ Terminal screens

[S-F2-01](../../../02-functional/f02-project-adoption/screens/s-f2-01-scan-results.md) shows which instruction files will be read; the rules appear on [S-F2-02](../../../02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md).

## 🔀 Flowchart

```mermaid
flowchart TD
    A["Take the instruction files of the scan"] --> B{"Any file?"}
    B -- "No" --> Z["No rule, no error, go to UC-F2-03"]
    B -- "Yes" --> C["Adapter reads one file"]
    C --> D{"Readable?"}
    D -- "No" --> E1["Error: list it as not read"]
    E1 --> N
    D -- "Yes" --> E{"Structured rule index?"}
    E -- "Yes" --> F1["Alternative: one rule per index entry"]
    E -- "No" --> F["Split into instructions"]
    F1 --> G
    F --> I{"Include found?"}
    I -- "Yes, missing" --> E2["Error: list the unresolved include"]
    I -- "Yes, present" --> J["Cite the included file"]
    I -- "No" --> G["Create a rule with file and line"]
    E2 --> G
    J --> G
    G --> H{"Value looks like a secret?"}
    H -- "Yes" --> E3["Error path: remove the value, keep the citation"]
    H -- "No" --> K["Link the enforcers the file names"]
    E3 --> K
    K --> L{"Enforcer found?"}
    L -- "No" --> M["Mark unenforced"]
    L -- "Yes" --> N{"More files?"}
    M --> N
    N -- "Yes" --> C
    N -- "No" --> Z
```

## 🎬 Sequence diagram

```mermaid
sequenceDiagram
    actor M as Maintainer
    participant H as hscaffold
    participant E as Engine
    participant A as AI tool adapter
    M->>H: hscaffold adopt
    H->>E: extract(instruction files)
    loop each instruction file
        E->>A: read(file)
        A-->>E: instructions with file, line and named enforcers
    end
    E-->>H: rules, files not read
    H-->>M: progress, then the next step
```

## ☑️ Acceptance criteria

1. Given a sample with a `CLAUDE.md` of three instructions and a `.cursor/rules` file of two, when the step runs, then five rules exist and each cites its file and line.
2. Given a sample with none of the instruction files, when the step runs, then it gives no rule and no error.
3. Given `CLAUDE.md` that includes `AGENT.md`, when the step runs, then the rules from the included text cite `AGENT.md`.
4. Given an instruction with no hook, script, test or CI job behind it, when the step runs, then its rule is marked unenforced.
5. Given a file with a password in an instruction, when the step runs, then no output, rule, report or log holds the password.
6. Given a file the adapter cannot read, when the step runs, then the run continues and the file is listed as not read.
7. Given one sample per supported AI tool, each with one instruction, one denied action in its settings where the tool has a settings file, and one hook where it has hooks, when the step runs, then each gives its rules, each citing its file and line, and the hook is named as the enforcer of its rule.
8. Given a rule index with an enforcers file, such as an `enforcement.json` that names each rule's enforcers, when the step runs, then each entry is one rule and each enforcer it names is linked (Alternative flow 1).

## 🎚️ Non-functional notes

- Reading is read-only, offline and the same on Windows, macOS and Linux, with `\r\n` and `\n` line endings giving the same line numbers.
- Files are read as UTF-8, with a byte-order mark accepted.
- No instruction text leaves the machine in this use case.

## 📝 Related use cases

Before: [UC-F2-01](../../../02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md). Next: [UC-F2-03](../../../02-functional/f02-project-adoption/use-cases/uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md). The rules written to the harness later are [UC-F7-01](../../../02-functional/f07-rules-and-enforcement/use-cases/uc-f7-01-write-a-rule-with-its-page-and-index-entry.md).

## ❓ Open questions

None.

---

⬅️ [UC-F2-01 Scan an existing project](uc-f2-01-scan-an-existing-project.md) · ⬆️ [Up](README.md) · ➡️ [UC-F2-03 Extract the rules of the linter and formatter configuration](uc-f2-03-extract-the-rules-of-the-linter-and-formatter-configuration.md)
