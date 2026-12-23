# 🎫 T7.02: Rules of the AI coding tool instructions

**Status:** ✅ Done

## 🛣️ Roadmap

- **Ticket:** [T7.02](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19) in [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Phase:** [🛣️ P7: Project adoption](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md)
- **Sprint:** [S19](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19), no fixed dates (sprints are ordering groups): the scan, three deterministic extractors and the screens found
- **Epic:** [E7.1 Extraction](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#epics): the scan, then one extractor per source of D11, all producing the same extracted-rule model with its sources

## 🔭 What it delivers

- One proposed rule per instruction found in `CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `.cursor/rules`, `.claude/` and `.codex/`, each with its file and line (or line range), as [UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md) states, in `src/hscaffold/module/adoption/instruction/`.
- The reading of each file through the AI coding tool adapter that owns it, in `src/hscaffold/extension/adapter/ai/claude/instruction/`, `.../codex/instruction/`, `.../gemini/instruction/` and `.../cursor/instruction/`, as [I-T05-01](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md) lists `instruction_files(root)` and the [repository layout](../../specs/03-technical/repository-layout.md) places adapters.
- The rules built as [E-F2-01](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md) with their [E-F2-02](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md) sources, which T7.01 builds.
- The tests in `tests/module/adoption/instruction/`.

## 📚 Features, use cases and business rules

- [📝 UC-F2-02 Extract the rules of the AI coding tool instructions](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md)
- [📏 BR-F2-02 Every extracted rule cites its source file and line](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md)
- [📏 BR-F2-04 A rule with no enforcer is listed as unenforced](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md)
- [📏 BR-F2-05 The same rule from several sources is one rule with all its sources](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md)
- [🗃️ E-F2-01 Extracted rule](../../specs/02-functional/f02-project-adoption/data/e-f2-01-extracted-rule.md)
- [🗃️ E-F2-02 Rule source](../../specs/02-functional/f02-project-adoption/data/e-f2-02-rule-source.md)

## 🏗️ Technical pages it builds on

- [🗂️ Repository layout](../../specs/03-technical/repository-layout.md): `module/` holds the step and `extension/adapter/ai/<tool>/` the reading of each tool's files.
- [🔌 I-T05-01 AI coding tool adapter interface](../../specs/03-technical/t05-ai-coding-tool-adapters/interfaces/i-t05-01-ai-coding-tool-adapter-interface.md): `instruction_files(root)` gives the paths of the instruction files each tool holds, read-only.
- [📌 REQ-T05-01 One interface for every AI coding tool](../../specs/03-technical/t05-ai-coding-tool-adapters/requirements/req-t05-01-one-interface-for-every-ai-coding-tool.md): the adapters of the files found are registered.

## 🖥️ Screens touched

- ➖ No screen: the ticket builds no front end, and the rules appear on [🖥️ S-F2-02 Rule review](../../specs/02-functional/f02-project-adoption/screens/s-f2-02-rule-review.md), which T7.06 builds.

## 📊 Budgets touched

- The ticket touches no budget: neither the roadmap row nor the specifications give it a measure.

## ☑️ Acceptance criteria

1. **Given** a sample with a `CLAUDE.md` of three instructions and a `.cursor/rules` file of two, **when** the step runs, **then** five rules exist and each cites its file and line. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
2. **Given** a sample with none of the instruction files, **when** the step runs, **then** it gives no rule and no error. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
3. **Given** a `CLAUDE.md` that includes `AGENT.md`, **when** the step runs, **then** the rules from the included text cite `AGENT.md`. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
4. **Given** an instruction with no hook, script, test or CI job behind it, **when** the step runs, **then** its rule is marked unenforced. ([📏 BR-F2-04](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-04-a-rule-with-no-enforcer-is-listed-as-unenforced.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
5. **Given** a file with a password in an instruction, **when** the step runs, **then** no output, rule, report or log holds the password, and the rule keeps its citation. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
6. **Given** a file the adapter cannot read, **when** the step runs, **then** the run continues and the file is listed as not read. ([📏 BR-F2-02](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-02-every-extracted-rule-cites-its-source-file-and-line.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))
7. **Given** `CLAUDE.md` and `AGENTS.md` that repeat a paragraph, **when** the step runs, **then** both are sources of one rule. ([📏 BR-F2-05](../../specs/02-functional/f02-project-adoption/business-rules/br-f2-05-the-same-rule-from-several-sources-is-one-rule-with-all-its-sources.md), [📝 UC-F2-02](../../specs/02-functional/f02-project-adoption/use-cases/uc-f2-02-extract-the-rules-of-the-ai-coding-tool-instructions.md))

## 🚫 Out of scope

- The scan, the rule and rule-source models and the registry of steps of `adopt`, see [T7.01](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of the linter and formatter configuration, see [T7.03](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The rules of CI, hooks and branch protection, see [T7.04](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s19).
- The conventions inferred by an agent, see [T7.05](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).
- The review and the merging of the same rule found in several sources, see [T7.06](../../specs/00-vision/roadmap/phases/08-p7-project-adoption.md#s20).

## 🧐 Assumptions

- The roadmap row names BR-F2-02 only; BR-F2-04 and BR-F2-05 are taken from the "Business rules" of UC-F2-02, and the merge itself of BR-F2-05 is left to the review ticket.
- The size limit of 1 MiB, the "context" listing of lines that state no behaviour and the choice of adapters before `harness.yaml` exists are Proposed in UC-F2-02; the ticket takes them as written there, to be confirmed by the owner.
- T7.01 is taken as merged, since the ticket graph names the sprint before this one for its prerequisites.
- The roadmap row lists adapters for Claude, Codex, Gemini and Cursor only; Antigravity (REQ-T05-08) is not read here.
