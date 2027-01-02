# 🎫 T9.83: Adoption reads the instructions, settings and hooks of every AI tool

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T9.83](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s36) in [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Phase:** [🛣️ P9: Distribution, documentation and 1.0](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md)
- **Sprint:** [S36](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s36), no fixed dates: every stage with every AI tool, any harness and any layout through a profile, and the whole tool on screen
- **Epic:** [E9.13 Every stage whatever the harness and the AI tool](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#epics): each stage with each supported AI tool, a lack reached another way, and adoption of every tool's files

## 🔭 What it delivers

- The instruction readers of Antigravity CLI and OpenCode, as [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- The settings and hook files of each tool read as instructions and enforcers, as [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md).
- The hook files of every tool recognised, and each tool's files listed by the scan, as [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md).
- The write-approval folders of every tool, as [📌 REQ-T05-16](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md) and [📌 REQ-T13-08](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md).

## 📚 Features, use cases and business rules

- [📝 UC-F2-01: Scan an existing project](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md): the engine asks each adapter "for the instruction, settings and hook files it owns" (steps 6 to 8).
- [📝 UC-F2-02: Extract the rules of the AI coding tool instructions](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md): a settings or hook file "gives one instruction per denied action and one per hook, the hook's command being its enforcer".
- [📏 BR-F2-02: Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md): each rule from these files carries its file and line.
- [📏 BR-F2-04: A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md): a hook file of any of the tools can be a rule's enforcer.
- [📏 BR-F2-05: The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md): the same instruction for several tools is one rule.
- [🗃️ E-F2-01: Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md): the rule the step creates.
- [🗃️ E-F2-02: Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md): a source's kind (`ai-instruction`, `hook`), lines and setting key path.
- [📌 REQ-T05-16: Every stage works with every supported AI tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md): for the write approval, "Every chosen tool's folder accepted, as `.claude/` is".
- [📌 REQ-T13-08: The whole AI tool folder is set up by the engine](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md): the tool folders `.claude/`, `.codex/`, `.gemini/`, `.cursor/`, `.grok/`, `.agents/` and `.opencode/`.
- [📌 REQ-T13-09: Every chosen AI coding tool is configured fully](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-09-every-chosen-ai-coding-tool-is-configured-fully.md): the table of each tool's instruction, settings and hook files.
- [📜 D70: Every stage works whatever the harness and the AI tool](../../specs/06-decisions/product/d70-every-stage-works-whatever-the-harness-and-the-ai-tool.md): "The scan and the extraction read the instructions, the settings and the hook files of every tool".

## 🏗️ Technical pages it builds on

- [🏗️ AI coding tool interface](../../technical/interfaces/ai-tool.md): `instruction_files` and `instruction_reader`, by which each adapter owns the reading of its files.
- [🏗️ Repository layout](../../specs/03-technical/repository-layout.md#tree): the folders of the layers and of each adapter.
- [🏗️ Architecture](../../technical/architecture.md#the-six-layers): each layer uses only the ones below it.

## 🖥️ Screens touched

- ➖ The ticket builds no screen: it changes what the scan and the extraction read, and no front end.

## 📊 Budgets touched

- [⏱️ Performance](../../specs/05-non-functional/performance.md#measure): the adoption scan of a repository of 10,000 files ends in a few seconds and reads file names and the known configuration files only (NFR-PERF-03).
- [⏱️ Platforms](../../specs/05-non-functional/platforms.md#measure): the same line numbers with `\r\n` and `\n` line ends, and paths printed with `/`, on Windows, macOS and Linux.
- [⏱️ Privacy](../../specs/05-non-functional/privacy.md#measure): reading the instruction files sends no instruction text off the machine (NFR-PRIV-02).
- [⏱️ Security](../../specs/05-non-functional/security.md#measure): a hook file that would do harm if run is read as text and never executed (NFR-SEC-06).

## ☑️ Acceptance criteria

1. **Given** one sample per supported AI tool, **when** the scan runs, **then** the instruction, settings and hook files of that tool are listed. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-01](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-01-scan-an-existing-project.md))
2. **Given** one sample per supported AI tool, each with one instruction, one denied action in its settings where the tool has a settings file, and one hook where it has hooks, **when** the extraction runs, **then** each gives its rules, each citing its file and line, and the hook is named as the enforcer of its rule. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
3. **Given** a rule index with an enforcers file that names each rule's enforcers, such as an `enforcement.json`, **when** the extraction runs, **then** each entry is one rule and each enforcer it names is linked. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
4. **Given** a settings or hook file that holds a secret, **when** the extraction runs, **then** no output, rule, report or log holds the secret. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
5. **Given** a settings or hook file the adapter cannot read, **when** the extraction runs, **then** the run continues and the file is listed as not read. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
6. **Given** a file that a rule or a pack requires in the folder of a chosen tool other than `.claude/`, **when** its write approval is asked for, **then** the folder is accepted as `.claude/` is. ([📌 REQ-T05-16](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-16-every-stage-works-with-every-supported-ai-tool.md), [📌 REQ-T13-08](../../specs/03-technical/t13-ai-tool-settings-and-hooks/requirements/req-t13-08-the-whole-ai-tool-folder-is-set-up-by-the-engine.md))

## 🚫 Out of scope

- Writing each tool's hooks, status line and role guard in CI, see [T9.84](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s36).
- The rule layout of Antigravity CLI and OpenCode and the other fallbacks of the adapters, see [T9.85](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s36).
- Harness profiles and specification profiles, see [T9.86 and T9.87](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s36).
- The scan's part for a ticket harness and its specifications, and the drafting of a profile, see [T9.88](../../specs/00-vision/roadmap/phases/10-p9-distribution-and-documentation.md#s37).

## 🧐 Assumptions

- The roadmap row names steps 6 to 8 of UC-F2-01, but steps 7 and 8 match harness and specification profiles, which T9.86 and T9.87 bring and which are not prerequisites, and the row of T9.88 names those steps: the ticket builds what step 6 says about the AI tools' files and no profile matching.
- The roadmap row's folders hold no `antigravity/` or `opencode/` folder of `src/hscaffold/extension/adapter/ai/` (T9.85's row holds them), while it asks for their instruction readers: the plan takes the smallest change that gives both readers and states where it puts them.
- The specifications give no list of write-approval folders: the ticket takes the tool folders of REQ-T13-08 and adds no file at a project's root, such as `opencode.json`.
- One instruction per denied action and per hook, the hook's command being its enforcer, is marked "(Proposed)" in UC-F2-02, as are the fallbacks of REQ-T05-16 and the status of both use cases: they are built as written and wait for the owner's confirmation.
- The specifications do not say how each tool's settings or hook file names a denied action: only what the tool's documented format, as its adapter writes it, states is read, and anything else gives no rule.
- The secret and unreadable-file criteria apply the error flows of UC-F2-02 to the settings and hook files the ticket newly reads.
